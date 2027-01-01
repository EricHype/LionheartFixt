"""The freed Deadcaller seizes the horde, judges the player by their Raise Undead, and leaves the hill if he lives.

Asked after the CY14 runs (2026-12-31): "why would he turn on his own undead, that makes no sense. He's a lich", then
"he should sieze the horde and his undead become hostile to the others as he tries to conquer", "it should depend on
your necromancy skill, he respects strength and would want you as an ally. He had no room for a weak partener and would
betray them", and "if he survives he leaves the hill". Necromancy is the Raise Undead skill, at 80, vanilla's level
for every magic-skill dialogue check (`Tribal 80+`, `General Tribal Skills moreequal 80`).

Since 0.21.0 the stand-down turned him on his own horde: `Scripted Custom 2,Undead`, pointed at Enemy, so the dead
swarmed him and he usually fell within a minute or two of the turn (four bot runs). Now:

* **Node 20** says he takes the dead for himself, and the player asks "And what does that make me?". Two copies of that
  reply, gated on Raise Undead 80 and below it, lead to `20c peer` and `20d no use`.
* **`20c peer`** (Raise Undead 80+): "Then go to war." keeps him as he was before the talk, the horde's master
  (Scripted Custom 1, the knights his only target), keeps the truce, or starts one if none holds, and swaps his click to
  `20a unbound`, a new line. The truce no longer lapses at the knights' line once he has turned.
* **`20d no use`** (below 80): "Then come and try." marks him struck (so no "So. You are the first.") and fires
  `Fixt Bonecaller fights`: he takes the player as a target, the truce ends, and his dead turn on the player too.
* Both: tide -1 where it was +1 (the knights face a free lich), the same XP, `Fixt Deadcaller Unbound` 1 for the
  ally and 3 for the betrayal. Striking the ally later still makes it 2 (build_turned_struck_072.py).
* **He leaves.** Every way off the Plateau (seven relocates: three doors, their three fallback polys and the Retreat of
  Souls poly) first deactivates him if he has turned and lives, and sets `Fixt Deadcaller left`.
* **He can fall.** Once turned, a death not from the player's side (the knights now fight him) adds 10 to Unbound,
  unless he has left.
* **The slides.** Unbound 1 `unbound` (or `unbound freed` after the wish), 2 `unbound struck`, 3 `unbound betrayed`, 10 and up `unbound fell`; the
  destroyed slide still wins. The old three are rewritten: he no longer fights the horde.

The tree reaches every save that has not yet talked him down; the Plateau edits (exits, death slot, lapse) reach only a
save that has not yet entered the Plateau; the slides reach an ending not yet reached.
Run after build_turned_struck_072.py; then build_epilogue_stage.py and build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_deadcaller_seizes_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced, multi, activate, deactivate, relay, exists, if_action
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs
import build_stand_down_fixes_072 as sd
import build_unbound_click_072 as uc
import build_turned_struck_072 as ts
from build_crypt_front import flat, not_

PEER, NO_USE = "20c peer", "20d no use"
SKILL = "Skills/Magic Tribal/Offensive/Raise Undead"
LEVEL = "80"
LEFT = "Fixt Deadcaller left"
TRUCE = "Fixt undead truce"
FIGHTS = "Fixt Bonecaller fights"

SEIZE = ("Gone. After two centuries. Then no hand commands me, and every dead thing on this hill answers to mine. The "
         "knights held their door against an order. Now they can hold it against me.")
ASK = "And what does that make me?"
ALLY = ("You raise the dead, and you raise them well. I do not waste a thing like that. My dead will let you pass. Keep out "
        "of their way.")
WEAK = "You freed me, and you cannot raise a corpse. I have no use for that. My dead have new orders, and you are in them."
ALLY_GO = "Then go to war."
WEAK_GO = "Then come and try."
CLICK = "My hill now, and the door is next. Go where you like. My dead know you."

OPENING = ("On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years, and he took "
           "the hill's dead for his own. ")
GONE = "He was gone from the hill by the time anyone looked again, and nobody saw which way. "
GRAVES = "Graveyards a long way from Montaillou have started emptying in the night."
SLIDES = {
    "900 order crypt unbound":
        OPENING + "You raised the dead as well as he did, so he let you walk his hill, and went to war on the knights' door. "
        + GONE + GRAVES,
    "900 order crypt unbound struck":
        OPENING + "He judged you worth keeping, and then you struck him, and he set everything on the hill against you and "
        "the knights at once. He was gone from the hill by the time anyone looked again. He has a long memory, and you are in it.",
    "900 order crypt unbound betrayed":
        OPENING + "You could not raise a corpse, so he had no use for you, and he set his dead on you before you were out of "
        "earshot. " + GONE + GRAVES,
    "900 order crypt unbound freed":
        OPENING + "You raised the dead as well as he did, so he let you walk his hill. Then you spent your one wish on the "
        "knights, and they went out from a door he never got through. " + GONE + GRAVES,
    "900 order crypt unbound fell":
        OPENING + "He did not keep them long. He went for the knights' door himself, and the knights were there.",
}
OLD_SLIDES = {"900 order crypt unbound": rs.SLIDE_TEXT["900 order crypt unbound"], "900 order crypt unbound struck": ts.SLIDE_TEXT,
              "900 order crypt unbound freed": (
                  "On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years, and he "
                  "turned on the horde he had raised. Then you spent your one wish on the knights, and left him the hill to fight "
                  "for alone. The crypt was sealed again a generation later, from the outside, by men who would not say what "
                  "they had heard.")}


def skill(cmp):
    return (cmp, [("Operand1", ("CVariableSkill", [("Skill", SKILL)])), ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", LEVEL)]))])


def modify(attr, value, desc, ctx="$Instigator"):
    return ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", desc), ("Modification is permanent", "1"), ("Character to modify", "Player#1-9#"),
        ("Modifiers", [("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", ("CConstant", [("Constant Value", value)])), ("Modification amount is a percent", "0"),
            ("Allow Accumulation", "1"), ("Derived character attribute to modify", attr)]))]),
        ("OPTIONAL Duration", ""), ("Expression Context", ctx)])


def paid_once(unbound):
    """The tide, the XP and Unbound, once: the reply can come round again before the click swap lands."""
    tide = multi([modify(rs.TIDE, "-1", "Crypt war tide"),
                  lhbuild.delay("0.5", ("CUseCannedActionAction", [("Canned Object", "Common Objects and Scripts/Fixt Crypt Tide Report")]))])
    xp = ("CGiveExperiencePointsToAllPlayersAction", [("Get XP Frome", "Fixt Talked the Bonecaller Down XP"), ("Experience Points To Add", "1")])
    return if_action(not_(exists(sd.TURNED)), multi([tide, xp, modify(rs.UNBOUND, unbound, "The Deadcaller unbound")]))


def ally_action():
    return multi([if_action(not_(exists(TRUCE)), relay("Fixt truce begins")), paid_once("1"), activate(sd.TURNED),
                  ("CUseCannedActionAction", [("Canned Object", uc.CAN)])])


def weak_action():
    # struck first, so the fights relay skips its "So. You are the first." branch
    return multi([paid_once("3"), activate(ts.STRUCK), activate(sd.TURNED), relay(FIGHTS)])


# ---------------------------------------------------------------- the split's node list
def build_groups():
    s = uc.SPLIT.read_bytes().decode("latin-1")
    if '"' + PEER + '"' in s:
        return 0
    old_l = '"20a unbound", "20b struck"}'
    old_g = '"20 stands down", "20a unbound", "20b struck",'
    assert s.count(old_l) == 1 and s.count(old_g) == 1
    s = s.replace(old_l, '"20a unbound", "20b struck", "' + PEER + '", "' + NO_USE + '"}')
    s = s.replace(old_g, '"20 stands down", "' + PEER + '", "' + NO_USE + '", "20a unbound", "20b struck",')
    uc.SPLIT.write_bytes(s.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the tree
def reply(text, go, action="", req="!None", custom=None, icon="", default=True):
    out = "Requirement=" + req + CR
    if custom:
        out += "Custom Requirement=" + B(*custom)
    out += "Reply Text=" + text + CR + "Go to node ID=" + go + CR
    if action:
        out += "Custom Action=" + B(*action)
    if icon:
        out += "Icon=" + icon + CR
    if default:
        out += "Is Default Reply=1" + CR
    return out


def node(nid, text, replies):
    return "Node ID=" + nid + CR + "Text=" + text + CR + "Should Have Voiceover=0" + CR + CR + CR.join(replies)


def build_tree():
    t = lhbuild.read(tr.TREE)
    if CR + "Node ID=" + PEER + CR in t:
        return 0
    a, e = tr.span(t, "20 stands down")
    blk = t[a:e]
    assert blk.count(sd.NEW_LINE + CR) == 1 and blk.count("Reply Text=" + ALLY_GO + CR) == 1 and "Canned Object=" + uc.CAN in blk
    new20 = node("20 stands down", SEIZE, [
        reply(ASK, PEER, custom=skill("CIsGreaterThanOrEqual"), icon="Necromancer Icon"),
        reply(ASK, NO_USE, custom=skill("CIsLessThan"))])
    peer = node(PEER, ALLY, [reply(ALLY_GO, "", ally_action(), icon="Exit Icon")])
    no_use = node(NO_USE, WEAK, [reply(WEAK_GO, "", weak_action(), icon="Exit Icon")])
    t = t[:a] + new20 + bc.DASH + CR + peer + bc.DASH + CR + no_use + t[e:]
    old_click = "Text=" + uc.LINE + CR
    assert t.count(old_click) == 1
    t = t.replace(old_click, "Text=" + CLICK + CR)
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the slides
def build_slides():
    t = lhbuild.read(rs.SLIDES)
    n = 0
    for nid, old in OLD_SLIDES.items():
        if "Text=" + old + CR in t:
            t = t.replace("Text=" + old + CR, "Text=" + SLIDES[nid] + CR)
            n += 1
    for nid in ("900 order crypt unbound betrayed", "900 order crypt unbound fell"):
        if CR + "Node ID=" + nid + CR in t:
            continue
        a, e = tr.span(t, "900 order crypt unbound")
        src = t[a:e]
        new = src.replace("Node ID=900 order crypt unbound" + CR, "Node ID=" + nid + CR)
        new = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + SLIDES[nid], new, count=1)
        t = t[:e] + bc.DASH + CR + new + t[e:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
    z = lhbuild.read(rs.SIEGE)
    if "Node ID=900 order crypt unbound fell" + CR not in z:
        # only the struck branch (Unbound above 1) splits: 1 still goes to `unbound` or `unbound freed`
        i = z.index("Node ID=" + ts.SLIDE + CR)
        a = z.rindex("CDisplayDialogTreeAction", 0, i)
        e = balanced(z, z.index("{", a))
        e = z.index(CR, e - 1) + len(CR)
        assert z[a:e].count("Node ID=") == 1
        nest = rs.above(rs.UNBOUND, rs.show("900 order crypt unbound fell"),
                        rs.above(rs.UNBOUND, rs.show("900 order crypt unbound betrayed"), rs.show(ts.SLIDE), n=2), n=9)
        z = z[:a] + nest + z[e:]
        lhbuild.write_map(rs.SIEGE, z)
        n += 1
    return n


# ---------------------------------------------------------------- the Plateau
def leaves():
    return if_action(exists(sd.TURNED), if_action(("CIsAliveAction", [("Name To Check For", bc.BONECALLER), ("Desired Minimum Count", "1")]),
                                                  multi([activate(LEFT), deactivate(bc.BONECALLER)])))


def build_plateau():
    z = lhbuild.read(sd.PLATEAU)
    if "\t\t\tName=" + LEFT + CR in z:
        return 0
    # 1. every way off the hill
    n = 0
    k = 0
    while True:
        m = re.compile(r"\n(\t*)([A-Za-z][A-Za-z ]*)=CRelocateAction\r\n").search(z, k)
        if not m:
            break
        s = m.start() + 1 + len(m.group(1)) + len(m.group(2)) + 1
        e = balanced(z, z.index("{", s))
        body = CR.join(line.lstrip("\t") for line in z[s:e].split(CR))
        rep = flat(multi([leaves(), ("RAW", [])])).replace("RAW" + CR + "{" + CR + "}", body)
        z = z[:s] + rep + z[e:]
        k = s + len(rep)
        n += 1
    assert n == 7, n
    # 2. the death slot: a turned Deadcaller killed by anyone else fell, unless he left
    i = z.index("Node ID=1 the bonecaller" + CR)
    ga = z.rindex("\n\t\tLevel Part=", 0, i)
    ge = balanced(z, z.index("{", ga))
    g = z[ga:ge]
    d = g.index("New Destroyed Action=")
    hits = [m.start() for m in re.finditer(r"Modifier Description=Deadcaller destroyed\r\n", g)]
    assert len(hits) == 2 and hits[0] > d
    c = g.rindex("CAddCharacterModifierToCharacterAction", 0, hits[1])
    ce = balanced(g, g.index("{", c))
    m = re.compile(r"\r\n(\t*)Else=\r\n").match(g, ce)
    assert m and g.rindex("Category to check for=Player,Player Friend,Player Shot", 0, c) > hits[0]
    fell = if_action(not_(exists(LEFT)), modify(rs.UNBOUND, "10", "The Deadcaller fell", "Player1"))
    g2 = g[:ce] + CR + m.group(1) + "Else=" + flat(fell) + CR + g[m.end():]
    z = z[:ga] + g2 + z[ge:]
    # 3. the truce does not lapse for the ally
    i = z.index("\t\t\tName=Fixt truce lapses" + CR)
    pa = z.rindex("Level Part=", 0, i)
    pe = balanced(z, z.index("{", pa))
    p = z[pa:pe]
    a = p.index("Action=", p.index("CRelayAI")) + len("Action=")
    e = balanced(p, a)
    body = CR.join(line.lstrip("\t") for line in p[a:e].split(CR))
    q = p[:a] + flat(if_action(not_(exists(sd.TURNED)), ("RAW", []))).replace("RAW" + CR + "{" + CR + "}", body) + p[e:]
    z = z[:pa] + q + z[pe:]
    # 4. the checker, by the turned one
    t = z.index("\t\t\tName=" + sd.TURNED + CR)
    x = re.search(r"Position X=([-\d.]+)\r\n\t*Position Y=([-\d.]+)", z[t:]).groups()
    z = lhbuild.add_parts(z, [lhbuild.checker(LEFT, round(float(x[0])) + 20, round(float(x[1])))])
    lhbuild.write_map(sd.PLATEAU, z)
    return n


def main():
    g = build_groups()
    n = build_tree()
    print("groups:", g, "| tree:", n, "| slides:", build_slides(), "| plateau relocates:", build_plateau())
    if g or n:
        import importlib
        importlib.reload(bc)
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py and build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
