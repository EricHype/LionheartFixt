"""The Deadcaller's mastery line names the door, and counts the captains who are still standing. Found in play, 0.99.71.

`25 the new hand`, where a Necromancer becomes master of the horde, ended "Make each of them answer to you, and then we
will see about that door." Two faults:

1. **"That door" pointed at nothing, or at the wrong door.** The knights' door, with the spear behind it, is named only
   on the bargain's road (nodes 10, 15, 21). A Necromancer can go from the opening straight to "I raise the dead too...",
   through the craft (22 to 24) to node 25, and never hear of it, and the only door anyone has named by then is the
   herald's "the door you came down by". The line now says it: break the knights' line; they hold a door, and the spear
   behind it is his.
2. **"Two of my captains will not take you on my word" assumed both were alive.** Nothing stops a player killing the
   Sergeant, the Bonewright or both before swearing. Each captain's death activates `Fixt <captain> dealt with` (its
   generator's destroyed script), and before the mastery nothing else can (bound needs a master), so the flag means dead
   here. Node 25 is now four nodes, chosen by the reply that leads in: both standing, only the Sergeant, only the
   Bonewright, neither. The three new nodes carry node 25's "Then follow me." with one change: in place of the relay `Fixt the master's
   task`, whose combat text names both captains, each prints the task it leaves. With no captain left, nothing would
   ever run `Fixt the horde's captains` (it runs on a captain's death or binding), so 25c sets its once-guard `Fixt the
   horde pushes`, prints the push in its own words and runs `Fixt the line break check` itself.

Each of the three replies into node 25 (in 22, 23 and 24) becomes four, gated on the two flags, so exactly one shows.

Edits the old tree, then re-splits it (build_crypt_bonecaller_068.build_split), so the Deadcaller's own tree carries it.
Dialogue only, so every save. The three new node IDs are listed in build_crypt_bonecaller_068's GROUPS and LATER.
Run after build_captain_fixes_070.py. A rerun is a no-op.

    python tools/build_new_hand_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, exists, relay, activate, multi
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

TREE = tr.TREE
N25 = "25 the new hand"
OPEN = "One of the craft. Lead, then. My dead follow strength. When yours fails, they will return to me. So will you. "
DOOR = "Then break the knights' line. They hold a door, and behind it is a spear that is mine."
OLD_TEXT = (OPEN + "And two of my captains will not take you on my word: the Sergeant holds the north, the Bonewright the ground "
            "past her pillars. Make each of them answer to you, and then we will see about that door.")
S_DEAD, B_DEAD = "Fixt Sergeant dealt with", "Fixt Bonewright dealt with"
# node id, text, (sergeant dead, bonewright dead)
VARIANTS = [
    (N25, OPEN + "Two of my captains will not take you on my word: the Sergeant holds the north, the Bonewright the ground past "
               "her pillars. Make them answer to you. " + DOOR, (False, False)),
    ("25a the new hand sergeant left", OPEN + "The Bonewright is down. The Sergeant holds the north, and it will not take "
                                                   "you on my word. Make it answer to you. " + DOOR, (False, True)),
    ("25b the new hand bonewright left", OPEN + "The Sergeant is down. The Bonewright holds the ground past her pillars, and "
                                                     "it will not take you on my word. Make it answer to you. " + DOOR, (True, False)),
    ("25c the new hand no captains", OPEN + "My captains are down. Break the knights' line. They hold a door, and behind it is a spear that is mine.", (True, True)),
]
NEW_IDS = [v[0] for v in VARIANTS[1:]]


def print_(text):
    return ("CPrintCombatTextAction", [("Text to print", text), ("Character to show text to", "Player1"), ("Emphasize", "1"),
                                       ("Suppress Duplicates", "0")])


TASK = B(*relay("Fixt the master's task"))
TASKS = {
    NEW_IDS[0]: print_("The horde is yours. The Sergeant in the north must answer to you, by word or by force."),
    NEW_IDS[1]: print_("The horde is yours. The Bonewright past Jehanne's pillars must answer to you, by word or by force."),
    NEW_IDS[2]: multi([print_("The horde is yours, and no captain stands against it. The Deadcaller sends the whole horde at "
                              "what is left of the knights' line."),
                       activate("Fixt the horde pushes"), relay("Fixt the line break check")]),
}


def flag(name, dead):
    e = ("CActionExpression", [("Action", exists(name))])
    return e if dead else ("CExpressionNot", [("Operand1", e)])


def gate(s_dead, b_dead):
    return B("CAND", [("Operand1", flag(S_DEAD, s_dead)), ("Operator", ""), ("Operand2", flag(B_DEAD, b_dead))])


def split_replies(t):
    """Each reply into node 25 becomes four, one per captain state."""
    pat = re.compile(r"\r\n\r\nRequirement=(!None|[^\r\n]+)\r\nReply Text=([^\r\n]+)\r\nGo to node ID=" + re.escape(N25) +
                     r"\r\n((?:Icon=[^\r\n]*\r\n)?(?:Is Default Reply=1\r\n)?)")
    found = list(pat.finditer(t))
    assert len(found) == 3, len(found)
    for m in reversed(found):
        req, text, tail = m.groups()
        assert "Custom Requirement" not in m.group(0)
        out = ""
        for nid, _, (s, b) in VARIANTS:
            out += (CR + CR + "Requirement=" + req + CR + "Custom Requirement=" + gate(s, b) + "Reply Text=" + text + CR +
                    "Go to node ID=" + nid + CR + tail)
        t = t[:m.start()] + out + t[m.end():]
    return t


def build_tree():
    t = lhbuild.read(TREE)
    if CR + "Node ID=" + NEW_IDS[0] + CR in t:
        return 0
    crlf = t.count(CR)
    a, e = tr.span(t, N25)
    blk = t[a:e]
    assert blk.count("Text=" + OLD_TEXT + CR) == 1
    body = blk[blk.index(CR + "Should Have Voiceover="):]
    assert body.count("Reply Text=") == 1 and "Reply Text=Then follow me." in body
    assert blk.endswith(CR)
    assert body.count("Action=" + TASK) == 1
    new = [("Node ID=" + nid + CR + "Text=" + text + (body if nid == N25 else body.replace("Action=" + TASK, "Action=" + B(*TASKS[nid]))))
           for nid, text, _ in VARIANTS]
    t = t[:a] + new[0] + "".join(bc.DASH + CR + n for n in new[1:]) + t[e:]
    t = split_replies(t)
    assert t.count("\n") == t.count(CR)
    assert t.count(CR) > crlf
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return 1


def main():
    for nid in NEW_IDS:
        assert nid in bc.LATER and any(nid in ns for _, _, ns in bc.GROUPS), ("give it a speaker in build_crypt_bonecaller_068", nid)
    n = build_tree()
    print("new hand:", n, "tree changed")
    if n:
        print("re-split:", bc.build_split(), "trees")


if __name__ == "__main__":
    main()
