"""Striking the Deadcaller after he has turned: the knights can answer, he says so, the slide knows, and his click stays a fight.

A hit from the player's side fires `Fixt Bonecaller fights`, which points him at Player and Scripted Custom 2 (the knights)
and tags him Enemy. After the stand-down he is still `Scripted Custom 2,Undead`, and the knights target only Scripted Custom 1
(the horde's tag), so he cut down knights who never fought back; it happened in silence, often from a companion's stray
spell; and the unbound slide still said he fought beside them.

Now, the first time he is struck after turning (before `Fixt Bonecaller struck` goes up), the relay
  - tags him Scripted Custom 1, so the knights fight him;
  - shows `20b struck` over him: "So. You are the first.";
  - adds 1 to `Fixt Deadcaller Unbound`, making it 2, and the crypt step shows `900 order crypt unbound struck` for 2.
And the unbound click can skips its swap if he is already struck, so a hit in the second after "Then go to war." no longer
puts the talk click back on a hostile Deadcaller.

The relay is in the Plateau map, so it reaches a Plateau not yet entered; the node, slide and can reach every save.
Run after build_unbound_click_072.py; then build_epilogue_stage.py and build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_turned_struck_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs
import build_stand_down_fixes_072 as sd
import build_unbound_click_072 as uc

NID = "20b struck"
LINE = "So. You are the first."
STRUCK = "Fixt Bonecaller struck"
SLIDE = "900 order crypt unbound struck"
SLIDE_TEXT = ("On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years, and he turned "
              "on the horde he had raised. Then you struck him, and he went to war on everything on the hill at once. The crypt was "
              "sealed again a generation later, from the outside, by men who would not say what they had heard.")


def exists(name):
    return B("CCheckExistenceAction", [("Name To Check For", name), ("Desired Minimum Count", "1")])


def not_exists(name):
    return "CNotAction" + CR + "{" + CR + "Action=" + exists(name) + "}" + CR


def if_raw(cond, then):
    return ("CIfAction" + CR + "{" + CR + "If=" + cond + "Then=" + then + "Else=" + CR +
            "Return failure if the If failes=0" + CR + "}" + CR)


def multi_raw(acts):
    return ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=" + str(len(acts)) + CR +
            "".join("Action=" + a for a in acts) + "}" + CR + "}" + CR)


# ---------------------------------------------------------------- the split's node list
def build_groups():
    s = uc.SPLIT.read_bytes().decode("latin-1")
    if '"' + NID + '"' in s:
        return 0
    old_l, old_g = ', "' + uc.NID + '"}', '"20 stands down", "' + uc.NID + '",'
    assert s.count(old_l) == 1 and s.count(old_g) == 1
    s = s.replace(old_l, ', "' + uc.NID + '", "' + NID + '"}').replace(old_g, old_g + ' "' + NID + '",')
    uc.SPLIT.write_bytes(s.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the balloon node
def build_tree():
    t = lhbuild.read(tr.TREE)
    if CR + "Node ID=" + NID + CR in t:
        return 0
    new = "Node ID=" + NID + CR + "Text=" + LINE + CR + "Should Have Voiceover=0" + CR + CR
    a, e = tr.span(t, uc.NID)
    t = t[:e] + bc.DASH + CR + new + t[e:]
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the relay
def build_relay():
    z = lhbuild.read(sd.PLATEAU)
    p = z.index(CR + "\t\t\tName=Fixt Bonecaller fights" + CR)
    first = "Action=CActivateAction" + CR
    k = z.index("Target Name=" + STRUCK + CR, p)
    a = z.rindex(first, p, k)
    a = z.rindex(CR, 0, a) + len(CR)  # the line start, tabs included
    if "Name of Position=Bonecaller" + CR in z[p:a + 200] or "Node ID=" + NID in z[p - 4000:k]:
        return 0
    c = z.rindex("Item Count=", p, a)
    ce = z.index(CR, c)
    n = int(z[c + len("Item Count="):ce])
    balloon = B("CDisplayDialogBalloonAction", [("Dialog Tree File", "Levels/4 Crypt/Dialog/The Bonecaller"), ("Node ID", NID),
                                                ("Name of Position", "Bonecaller"), ("Position Offset", "0.000000,-90.000000"),
                                                ("After Action", ""), ("Include In Log", "1")])
    tag = B("CAddCategoryAction", [("Target Name", "Bonecaller"), ("Categories to add", "Scripted Custom 1")])
    mark = B("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", "The Deadcaller struck after turning"), ("Modification is permanent", "1"),
        ("Character to modify", "Player#1-9#"),
        ("Modifiers", [("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", ("CConstant", [("Constant Value", "1")])), ("Modification amount is a percent", "0"),
            ("Allow Accumulation", "1"), ("Derived character attribute to modify", rs.UNBOUND)]))]),
        ("OPTIONAL Duration", ""), ("Expression Context", "Player1")])
    block = "Action=" + if_raw(exists(sd.TURNED), if_raw(not_exists(STRUCK), multi_raw([tag, balloon, mark])))
    z = z[:c] + "Item Count=" + str(n + 1) + z[ce:a] + block + z[a:]
    lhbuild.write_map(sd.PLATEAU, z)
    return 1


# ---------------------------------------------------------------- the slide
def build_slides():
    t = lhbuild.read(rs.SLIDES)
    n = 0
    if CR + "Node ID=" + SLIDE + CR not in t:
        a, e = tr.span(t, "900 order crypt unbound")
        blk = t[a:e]
        old = "Text=" + rs.SLIDE_TEXT["900 order crypt unbound"] + CR
        assert blk.count(old) == 1
        new = blk.replace("Node ID=900 order crypt unbound" + CR, "Node ID=" + SLIDE + CR).replace(old, "Text=" + SLIDE_TEXT + CR)
        t = t[:e] + bc.DASH + CR + new + t[e:]
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
        n += 1
    z = lhbuild.read(rs.SIEGE)
    if "Node ID=" + SLIDE + CR not in z:
        i = z.index("Node ID=900 order crypt unbound" + CR)
        a = z.rindex("CDisplayDialogTreeAction", 0, i)
        e = balanced(z, z.index("{", a))
        e = z.index(CR, e - 1) + len(CR)
        z = z[:a] + rs.above(rs.UNBOUND, rs.show(SLIDE), rs.show("900 order crypt unbound"), n=1) + z[e:]
        lhbuild.write_map(rs.SIEGE, z)
        n += 1
    return n


# ---------------------------------------------------------------- the click can
def build_can():
    rel = "Resources/" + uc.CAN + ".can"
    c = lhbuild.read(rel)
    if "Name To Check For=" + STRUCK in c:
        return 0
    k = c.index("Next Action=") + len("Next Action=")
    e = balanced(c, c.index("{", k))
    e = c.index(CR, e - 1) + len(CR)
    swap = "".join(l.lstrip("\t") + CR for l in c[k:e].split(CR) if l.strip())
    c = c[:k] + if_raw(not_exists(STRUCK), swap) + c[e:]
    lhbuild.write_map(rel, c)
    return 1


def main():
    g = build_groups()
    n = build_tree()
    print("groups:", g, "| node:", n, "| relay:", build_relay(), "| slides:", build_slides(), "| can:", build_can())
    if g or n:
        import importlib
        importlib.reload(bc)
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py, then build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
