"""The Bonecaller's conversation, its captains and its speakers' names, from the 0.99.67 playtest. 0.99.68.

Reported: "The bonecaller's dialog was repeated every time we talked to him. His name was 'the crypt captains' in the
dialog box. I couldn't talk to the other undead captains to convince them even though the bonecaller told me to." The
QuickSave and `afterlance` showed all three:

1. **The oath could be sworn again.** Every click on the Bonecaller opens `1 the bonecaller`, and its "I raise the dead
   too" reply (and the instrument's way to `21 the bargain`) did not ask whether the player had already sworn. Each oath
   reran the swear's accumulating writes: `Fixt Sworn to the Bonecaller` and `Fixt Master of the Bonecaller` read 2 and
   the tide -6, two -3 steps. Now:
   * the three replies that lead to an oath ask `Sworn < 1`;
   * swearing moves the Bonecaller's click to a short return node, `28 the oath kept`;
   * node 1 gains a reply for a sworn player (`Sworn >= 1`) that leads there, for a save whose Bonecaller still opens
     node 1;
   * the return node's reply **repairs a doubled oath**: with Sworn at 2 or more, the tide goes back up 3 per extra
     oath (with the tide report), then Master (if 2 or more) and Sworn are written back to 1. Each write adds an
     expression, `1 - value`, permanent and accumulating, the form that records exactly;
   * the same reply fires each captain's `answers` relay a second later, for a master whose captain is not yet dealt
     with, so a save whose captains lost their challenge gets it back. Those relays are safe to fire again: each checks
     the captain is alive and not dueling, and the click it gives reads bound, knelt, master and sworn itself.
2. **The captains never got their challenge.** The cause was two names that each meant two parts; see
   build_crypt_captains_068.py, which runs first. Here, every `answers` relay fires through a 1 second delay (the truce's,
   the quiet hill's and each captain's generator), so a master's challenge replaces the dead's click the truce gives.
   Node 28's reply gives the challenge again while the truce holds, to a master, for a captain not dealt with: on a mended
   Plateau through the `answers` relays, on one entered before 0.99.68 by setting the challenge click itself, reading only
   `knelt` and `dealt with`, which never clashed. Once the line is broken, the reply moves the click to `29 the line
   broken` instead.
3. **Every speaker was "The Crypt Captains".** The dialog box and the log print the tree's own `Name=`, and vanilla has
   one speaker per tree (327 trees, 327 names; the Undead Templar's tree prints "Undead Templar"). Fixt's one tree held
   the Bonecaller, its herald, both captains and every dead bark. It is split by speaker into five trees, regenerated
   from the old one on every run, and every map reference moves to its speaker's tree. **The old tree stays, whole**: a
   save that entered a crypt map holds references to it, and those keep resolving (with the old name).
4. **The oath's break sets Sworn to 0** (`0 - value`), not `-1`, so a doubled oath does not leave the player sworn.

`COldBad_S_e_t__C_a_t_e_g_o_r_y_Action` in nodes 20, 21 and 25 was checked: vanilla uses that class 279 times, and the
`afterlance` save shows the Bonecaller's category set by it. Left alone.

What reaches an existing save: everything in the old tree (the gates, the return node, the repair, the captains'
challenge). The split names and the map changes reach only a crypt map not yet entered.

**Run last among the crypt builders** (after build_crypt_captains_068, build_crypt_front, _factions, _master, _tide, _oathbreaker, _qa66_fixes,
build_herald_exits, build_herald_quiet, build_bonecaller_voice, build_bonewright): the split copies the old tree as it
stands, and the retarget moves any reference an earlier builder wrote. A node added to the old tree later must be given a
speaker in GROUPS, or this stops. A rerun is a no-op.

    python tools/build_crypt_bonecaller_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH, multi, relay, exists, if_action, delay
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crossroads_standard import forget_specifier, specifier
from build_crypt_front import MAP, TREE, TREE_REF, TIDE, SWORN, MASTER, BONECALLER, name_of, not_
from build_crypt_master import alive
from build_crypt_tide import REPORT

DIALOG = "Resources/Levels/4 Crypt/Dialog/"
REF = "Levels/4 Crypt/Dialog/"
RETURN = "28 the oath kept"
CLOSING = "29 the line broken"
TRUCE = "Fixt undead truce"
MENDED = "Fixt captains mended"
BROKEN = "Fixt the line broken"
LINE_CAN = "Common Objects and Scripts/Fixt Bonecaller Line Broken"
MASTER_CK = "Fixt the horde's master"
BROKEN_OFF = "Fixt the oath is broken off"
CAPTAINS = {"Sergeant": "Revenant Sergeant", "Bonewright": "Bonewright"}
MAPS = ["Levels/4 Crypt/3 Misc Crypt 1.zax", "Levels/4 Crypt/4 Misc Crypt 2.zax", "Levels/4 Crypt/5 Misc Crypt 3.zax",
        "Levels/4 Crypt/6 Misc Crypt 4.zax", MAP, "Levels/4 Crypt/8 Ante Chamber.zax", "Levels/4 Crypt/9 Burial Chamber.zax"]

# file stem, the name the dialog box prints, the nodes
# added later, by build_necromancer_dialog_068.py: placed when present, so this builder runs before and after it
LATER = {"22 the craft", "23 the price", "24 the proof", "403 the sergeant waits", "423 the bonewright's price",
         "25a the new hand sergeant left", "25b the new hand bonewright left", "25c the new hand no captains",
         "1a the bonecaller sergeant down", "1b the bonecaller bonewright down", "1c the bonecaller captains down", "20a unbound", "20b struck", "20c peer", "20d no use"}
GROUPS = [
    ("The Bonecaller", "Bonecaller", ["1 the bonecaller", "1a the bonecaller sergeant down", "1b the bonecaller bonewright down", "1c the bonecaller captains down",
                                      "5 the answer", "10 bound", "15 the offer", "16 then go", "20 stands down", "20c peer", "20d no use", "20a unbound", "20b struck",
                                      "21 the bargain", "22 the craft", "23 the price", "24 the proof", "25 the new hand",
                                      "25a the new hand sergeant left", "25b the new hand bonewright left", "25c the new hand no captains", "26 keep it", "27 the church", RETURN, "29 the line broken",
                                      "120 the bonecaller calls"]),
    ("Herald of the Bonecaller", "Herald of the Bonecaller", ["200 the herald", "201 the herald steps aside", "202 the herald turns",
                                                              "203 the herald at the door", "204 the herald at the side crypt",
                                                              "205 the herald past the line", "210 the debt", "211 he can wait",
                                                              "212 a thing that breaks its word"]),
    ("Revenant Sergeant", "Revenant Sergeant", ["110 the sergeant", "111 the sergeant rallies", "112 the sergeant fixates",
                                                "400 the sergeant challenged", "401 the sergeant yields", "402 the sergeant draws", "403 the sergeant waits",
                                                "405 the sergeant kneels", "406 the sergeant bound", "407 the sergeant stands",
                                                "408 the sergeant answers", "430 not ours"]),
    ("Bonewright", "Bonewright", ["100 the bonewright", "101 the bonewright falls", "420 the bonewright challenged",
                                  "421 the bonewright yields", "422 the bonewright rises", "423 the bonewright's price", "425 the bonewright kneels",
                                  "426 the bonewright bound", "427 the bonewright stands", "428 the bonewright answers", "430 not ours"]),
    ("The Plateau Dead", "The Crypt's Dead", ["130 the dead not us", "131 the dead that way", "132 the dead told not to",
                                              "135 the dead his now", "136 the dead the door", "137 the dead with you",
                                              "140 the dead keep", "141 the dead the word", "142 the dead nothing climbs"]),
]
NEW_REF = {stem: REF + stem for stem, _, _ in GROUPS}
BC_REF = NEW_REF["The Bonecaller"]


def V(attr):
    return ("CVariableDerivedCharacterAttribute", [("Character Attribute", attr)])


def K(x):
    return ("CConstant", [("Constant Value", str(x))])


def op(cls, a, b):
    return (cls, [("Operand1", a), ("Operator", ""), ("Operand2", b)])


def write(attr, amount, why):
    """Permanent and accumulating, the amount evaluated on Player1: the form that records the value exactly."""
    return ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", why), ("Modification is permanent", "1"), ("Character to modify", "Player#1-9#"),
        ("Modifiers", ("Array", [("Item Count", "1"), ("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", amount), ("Modification amount is a percent", "0"), ("Allow Accumulation", "1"),
            ("Derived character attribute to modify", attr)]))])),
        ("OPTIONAL Duration", ""), ("Expression Context", "Player1")])


def if_expr(expr, then):
    return ("CIfExpressionAction", [("If Expression", expr), ("Character to get attributes from", "Player1"), ("Then", then), ("Else", "")])


SWAP_CAN = "Common Objects and Scripts/Fixt Bonecaller Oath Kept"


def inline_click():
    """Move the Bonecaller's click to the return node, a second after the reply, in its own tree. This names The Bonecaller
    tree, and a tree that names its own file hangs the loader, so the trees call it through SWAP_CAN (build_tank_stages)."""
    talk = ("CDisplayDialogTreeAction", [("Dialog Tree File", BC_REF), ("Node ID", RETURN), ("Speaker", "$trigger"),
                                         ("Player Being Spoken To", "$Instigator")])
    return delay("1", multi([forget_specifier(BONECALLER), specifier(BONECALLER, "GetCloseThenTalk", talk)]))


def bonecaller_click():
    return ("CUseCannedActionAction", [("Canned Object", SWAP_CAN)])


def build_swap_can():
    rel = "Resources/" + SWAP_CAN + ".can"
    if (lhbuild.FX / rel).exists():
        return 0
    lhbuild.write_map(rel, B("CCannedObject", [("Object", inline_click())]))
    register([rel])
    return 1


def migrate_inline_swap():
    """The first 0.99.68 build put the swap inline in the old tree; the split copied it into The Bonecaller, naming itself."""
    t = lhbuild.read(TREE)
    old = B(*inline_click())
    n = t.count(old)
    if not n:
        return 0
    assert n == 3, n
    t2 = t.replace(old, B(*bonecaller_click()))
    assert t2.count("\n") == t2.count(CR)
    (lhbuild.FX / TREE).write_bytes(t2.encode("latin-1"))
    return n


def captain_talk(s, node):
    who = CAPTAINS[s]
    return ("CDisplayDialogTreeAction", [("Dialog Tree File", NEW_REF[who]), ("Node ID", node), ("Speaker", "$trigger"),
                                         ("Player Being Spoken To", "$Instigator")])


def give_challenge(s):
    """For a Plateau entered before 0.99.68, whose duel and bound names still clash: the challenge click set directly, read
    only through names that never clashed (knelt, dealt with)."""
    who = CAPTAINS[s]
    low = s.lower()
    nodes = {"Sergeant": ("400 the sergeant challenged", "405 the sergeant kneels"),
             "Bonewright": ("420 the bonewright challenged", "425 the bonewright kneels")}[s]
    click = if_action(exists("Fixt %s knelt" % s), captain_talk(s, nodes[1]), captain_talk(s, nodes[0]))
    assert low in nodes[0]
    return if_action(not_(exists("Fixt %s dealt with" % s)), if_action(alive(who), multi([forget_specifier(who), specifier(who, "GetCloseThenTalk", click)])))


def repair():
    extra = op("CSubtract", V(SWORN), K(1))
    fix = multi([write(TIDE, op("CMultiply", K(3), extra), "Crypt war tide"),
                 if_expr(op("CIsGreaterThanOrEqual", V(MASTER), K(2)), write(MASTER, op("CSubtract", K(1), V(MASTER)), "Master of the Bonecaller")),
                 write(SWORN, op("CSubtract", K(1), V(SWORN)), "Sworn to the Bonecaller"),
                 delay("0.5", ("CUseCannedActionAction", [("Canned Object", REPORT)]))])
    mended = multi([if_action(not_(exists("Fixt %s dealt with" % s)), delay("1", relay("Fixt %s answers" % s))) for s in CAPTAINS])
    old_plateau = multi([give_challenge(s) for s in CAPTAINS])
    answers = if_action(exists(MASTER_CK), if_action(exists(TRUCE), if_action(exists(MENDED), mended, old_plateau)))
    click = if_action(exists(BROKEN), ("CUseCannedActionAction", [("Canned Object", LINE_CAN)]), bonecaller_click())
    return multi([if_expr(op("CIsGreaterThanOrEqual", V(SWORN), K(2)), fix), answers, click])


RETURN_TEXT = "You again. The line still stands, and my dead are waiting on you. Go and break it."
CLOSING_TEXT = "The line is broken. My dead go through the door, and nothing on this hill is waiting on you now. Go."


def sync_nodes():
    """Nodes 28 and 29, written from this file on every run, so a change here reaches the old tree and the split."""
    t = lhbuild.read(TREE)
    want = {RETURN: lhbuild.node(RETURN, RETURN_TEXT, [{"text": "I am going.", "go": "", "action": repair(), "default": True}]),
            CLOSING: lhbuild.node(CLOSING, CLOSING_TEXT, [{"text": "Then I am done here.", "go": "", "default": True}])}
    head, blocks = split_nodes(t)
    last = blocks[-1]
    assert last.endswith("}" + CR)
    blocks[-1] = last[:-len("}" + CR)]
    ids = [node_id(b) for b in blocks]
    for nid, text in want.items():
        if nid in ids:
            blocks[ids.index(nid)] = text
        else:
            blocks.append(text)
            ids.append(nid)
    t2 = head + "".join(DASH + CR + b for b in blocks) + "}" + CR
    if t2 == t:
        return 0
    assert t2.count("\n") == t2.count(CR)
    (lhbuild.FX / TREE).write_bytes(t2.encode("latin-1"))
    return 1


def creq(cmp, value):
    return B(cmp, [("Operand1", V(SWORN)), ("Operator", ""), ("Operand2", K(value))])


# ---------------------------------------------------------------- the old tree (reaches every save)
def split_nodes(t):
    blocks = t.split(DASH + CR)
    return blocks[0], blocks[1:]


def node_id(b):
    return re.match(r"Node ID=([^\r\n]*)\r\n", b).group(1)


def append_action(reply, action):
    """Add one action to the end of a reply's Custom Action=CMultipleActionsAction array."""
    k = reply.index("Custom Action=CMultipleActionsAction" + CR)
    a = reply.index("Action=Array" + CR, k)
    m = re.compile(r"Item Count=(\d+)\r\n").search(reply, a)
    close = lhbuild.balanced(reply, a) - 1
    assert reply[close] == "}"
    out = reply[:close] + "Action=" + B(*action) + reply[close:]
    return out[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + out[m.end():]


def gate_unsworn(reply):
    lt = creq("CIsLessThan", 1)
    if "Custom Requirement=" in reply:
        i = reply.index("Custom Requirement=")
        j = reply.index("Reply Text=", i)
        old = reply[i + len("Custom Requirement="):j]
        return reply[:i] + "Custom Requirement=CAND" + CR + "{" + CR + "Operand1=" + old + "Operator=" + CR + "Operand2=" + lt + "}" + CR + reply[j:]
    j = reply.index("Reply Text=")
    return reply[:j] + "Custom Requirement=" + lt + reply[j:]


def build_old_tree():
    t = lhbuild.read(TREE)
    if "Reply Text=I have come back." + CR in t:
        return 0
    n_cr = t.count(CR)
    head, blocks = split_nodes(t)
    out = []
    gated = swapped = 0
    for b in blocks:
        nid = node_id(b)
        replies = b.split(CR + CR)
        for i, r in enumerate(replies):
            if re.search(r"Go to node ID=(21 the bargain|25 the new hand)(\r\n|$)", r):
                replies[i] = r = gate_unsworn(r)
                gated += 1
            if nid in ("21 the bargain", "25 the new hand") and "Modifier Description=Sworn to the Bonecaller" + CR in r:
                replies[i] = r = append_action(r, bonecaller_click())
                swapped += 1
        if nid == "1 the bonecaller":
            k = next(i for i, r in enumerate(replies) if re.search(r"Go to node ID=25 the new hand(\r\n|$)", r))
            back = "Requirement=!None" + CR + "Custom Requirement=" + creq("CIsGreaterThanOrEqual", 1) + \
                   "Reply Text=I have come back." + CR + "Go to node ID=" + RETURN
            replies.insert(k + 1, back)
        out.append((CR + CR).join(replies))
    assert gated == 3 and swapped == 2, (gated, swapped)
    t2 = head + "".join(DASH + CR + b for b in out)
    assert t2.count("\n") == t2.count(CR) and t2.count(CR) > n_cr
    (lhbuild.FX / TREE).write_bytes(t2.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the split (regenerated every run)
def build_split():
    t = lhbuild.read(TREE)
    head, blocks = split_nodes(t)
    by_id = {node_id(b): b for b in blocks}
    last = blocks[-1]
    assert last.endswith("}" + CR)
    by_id[node_id(last)] = last[:-len("}" + CR)]
    by_id = {k: (v if v.endswith(CR + CR) or v.endswith(CR) else v + CR) for k, v in by_id.items()}
    placed = {n for _, _, ns in GROUPS for n in ns if n in by_id or n not in LATER}
    assert placed == set(by_id), ("nodes without a speaker", set(by_id) - placed, "unknown", placed - set(by_id))
    m = re.match(r"CDialogTree\r\n\{\r\nName=[^\r\n]*\r\n(Portrait=[^\r\n]*\r\nShould Have Voiceovers=[^\r\n]*\r\n)Default Canceled Node Action=", head)
    assert m, head[:200]
    herald_cancel = head[m.end():]
    changed = 0
    for stem, shown, ids in GROUPS:
        cancel = herald_cancel if stem == "Herald of the Bonecaller" else CR
        ids = [i for i in ids if i in by_id or i not in LATER]
        body = [by_id[i].rstrip(CR) + CR for i in ids]
        for b, i in zip(body, ids):
            for g in re.findall(r"Go to node ID=([^\r\n]+)\r\n", b):
                assert g in ids, (stem, i, "goes to", g)
        new = "CDialogTree" + CR + "{" + CR + "Name=" + shown + CR + m.group(1) + "Default Canceled Node Action=" + cancel + \
              DASH + CR + (DASH + CR).join(body) + "}" + CR
        assert new.count("\n") == new.count(CR)
        p = lhbuild.FX / (DIALOG + stem + ".DialogTree")
        if not p.exists() or p.read_bytes() != new.encode("latin-1"):
            p.write_bytes(new.encode("latin-1"))
            changed += 1
    register([DIALOG + stem + ".DialogTree" for stem, _, _ in GROUPS])
    return changed


# ---------------------------------------------------------------- the maps
OLD_LINE = re.compile(r"Dialog Tree File=" + re.escape(TREE_REF) + r"\r\n(\t*)Node ID=([^\r\n]+)\r\n")
CAPTAIN_NODE = re.compile(r"Node ID=(4[0-2]\d) the (sergeant|bonewright)")


def retarget(z):
    owner = {n: stem for stem, _, ns in GROUPS for n in ns if n != "430 not ours"}

    def sub(m):
        nid = m.group(2)
        if nid == "430 not ours":
            prev = list(CAPTAIN_NODE.finditer(z, 0, m.start()))
            assert prev and m.start() - prev[-1].start() < 6000, "430 with no captain before it"
            stem = "Revenant Sergeant" if prev[-1].group(2) == "sergeant" else "Bonewright"
        else:
            stem = owner[nid]
        return "Dialog Tree File=" + NEW_REF[stem] + CR + m.group(1) + "Node ID=" + nid + CR
    return OLD_LINE.subn(sub, z)


def build_plateau():
    z = lhbuild.read(MAP)
    n_parts = len(parts(z))
    done = 0
    # the quiet hill gives the captains their own click too, a second after the dead's (build_crypt_captains_068.py)
    p = [q for q in parts(z) if name_of(q) == "Fixt the hill goes quiet"][0]
    if "Relay Name=Fixt Sergeant answers" + CR not in p:
        a = p.index("Action=Array" + CR, p.index("CMultipleActionsAction"))
        mc = re.compile(r"Item Count=(\d+)\r\n").search(p, a)
        add = "".join("Action=" + B(*delay("1", relay("Fixt %s answers" % s))) for s in CAPTAINS)
        z = z.replace(p, p[:mc.start()] + "Item Count=" + str(int(mc.group(1)) + 2) + CR + add + p[mc.end():], 1)
        done += 1
    # every answers relay through a second's delay
    pat = re.compile(r"(\t*)(?!Next Action=)(\w[\w ]*)=CTriggerRelayAction\r\n\1\{\r\n\1\tRelay Name=Fixt (Sergeant|Bonewright) answers\r\n\1\}")
    z, n = pat.subn(lambda m: m.group(2) + "=" + B(*delay("1", relay("Fixt %s answers" % m.group(3)))).rstrip(CR), z)
    assert n in (0, 4), n
    done += n
    # the oath's break sets Sworn to 0
    p = [q for q in parts(z) if name_of(q) == BROKEN_OFF][0]
    # the name pass (build_deadcaller_name_068) renames this description once it has run; accept either
    i = max(p.find("Modifier Description=Sworn to the Bonecaller" + CR), p.find("Modifier Description=Sworn to the Deadcaller" + CR))
    assert i >= 0
    j = p.index("Expression Context=", i)
    seg = p[i:j]
    if "Constant Value=-1" + CR in seg:
        a = seg.index("Modification Amount=CConstant")
        b = lhbuild.balanced(seg, a)
        seg2 = seg[:a] + "Modification Amount=" + B(*op("CSubtract", K(0), V(SWORN))).rstrip(CR) + seg[b:]
        rest = p[j:]
        assert rest.startswith("Expression Context=$Instigator" + CR)
        p2 = p[:i] + seg2 + "Expression Context=Player1" + CR + rest[len("Expression Context=$Instigator" + CR):]
        z = z.replace(p, p2, 1)
        done += 1
    z, n = retarget(z)
    done += n
    if not done:
        return 0
    assert len(parts(z)) == n_parts
    lhbuild.write_map(MAP, z)
    z3 = lhbuild.read(MAP)
    assert not OLD_LINE.search(z3) and z3.count("\n") == z3.count(CR)
    return done


def build_other_maps():
    done = 0
    for rel in MAPS:
        if rel == MAP:
            continue
        raw = (lhbuild.FX / rel).read_bytes()
        z = raw.decode("latin-1")
        z2, n = retarget(z)
        if n:
            assert z2.count("\n") == z2.count(CR) and len(z2.splitlines()) == len(z.splitlines())
            (lhbuild.FX / rel).write_bytes(z2.encode("latin-1"))
            done += n
    return done


def main():
    print("swap can:", build_swap_can())
    print("old tree:", build_old_tree())
    print("inline swaps moved to the can:", migrate_inline_swap())
    print("nodes 28 and 29:", sync_nodes())
    print("split trees changed:", build_split())
    print("plateau edits:", build_plateau())
    print("other maps retargeted:", build_other_maps())
    # nodes 28 and 29 and the split write the "Bonecaller" names back; put the shown names right again, so a rerun ends
    # byte-identical (found by the 0.99.72 crypt review's worktree rerun)
    import build_deadcaller_name_068
    build_deadcaller_name_068.main()


if __name__ == "__main__":
    main()
