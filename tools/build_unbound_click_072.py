"""After the Deadcaller is talked down, his click shows one line of his, not the whole opening.

Turning him changed nothing about his click, so the freed Deadcaller still opened "A living guest. How rare." with the
oath, the Necromancer's craft and the Holy Office's writ, none of which makes sense once he has thrown off every order.
The stand-down reply ("Then go to war.") now calls `Fixt Bonecaller Unbound Click`, which a second later swaps his talk
specifier, by his name, for a copy of the generator's, the corpse branch kept, whose talk shows `20a unbound` instead of the opening: a single line and a leave reply.

The reply is in the tree, so it reaches every save that has not yet talked him down; a save already past it keeps the old
click. The new node goes in the old tree and in build_crypt_bonecaller_068's GROUPS (and LATER, since this builder adds
it), so the split places it in The Bonecaller.
Run after build_stand_down_fixes_072.py; then build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_unbound_click_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_stand_down_fixes_072 as sd

NID = "20a unbound"
LINE = "Go, guest. I am taking back everything I raised, and it is a long count."
LEAVE = "<Leave him to it.>"
SPLIT = Path(__file__).parent / "build_crypt_bonecaller_068.py"
CAN = "Common Objects and Scripts/Fixt Bonecaller Unbound Click"


def build_groups():
    s = SPLIT.read_bytes().decode("latin-1")
    if '"' + NID + '"' in s:
        return 0
    old_l = '"1a the bonecaller sergeant down", "1b the bonecaller bonewright down", "1c the bonecaller captains down"}'
    old_g = '"15 the offer", "16 then go", "20 stands down",'
    assert s.count(old_l) == 1 and s.count(old_g) == 1
    s = s.replace(old_l, old_l[:-1] + ', "' + NID + '"}')
    s = s.replace(old_g, old_g + ' "' + NID + '",')
    SPLIT.write_bytes(s.encode("latin-1"))
    return 1


def click_ai():
    """The generator's talk specifier, flattened, on $Trigger, its talk branch showing NID."""
    z = lhbuild.read(sd.PLATEAU)
    i = z.index("Node ID=1 the bonecaller" + CR)
    a = z.rindex("Action=CAddAIAction", 0, z.rindex("Interaction Type=Interaction Specifiers/GetCloseThenTalk", 0, i))
    e = balanced(z, z.index("{", a))
    blk = "".join(l.lstrip("\t") + CR for l in z[a:e].split(CR) if l.strip())
    assert blk.count("Target Name=$Instigator" + CR) == 1  # the outer one; the corpse branch uses $trigger
    blk = blk.replace("Target Name=$Instigator" + CR, "Target Name=" + bc.BONECALLER + CR)
    k = blk.index("Else=CIfAction" + CR + "{" + CR + "If=CCheckExistenceAction" + CR + "{" + CR + "Name To Check For=Fixt Sergeant fallen")
    k2 = k + len("Else=")
    ke = balanced(blk, blk.index("{", k2))
    ke = blk.index(CR, ke - 1) + len(CR)
    assert "Node ID=1 the bonecaller" + CR in blk[k2:ke]
    show = B("CDisplayDialogTreeAction", [("Dialog Tree File", "Levels/4 Crypt/Dialog/The Bonecaller"), ("Node ID", NID),
                                          ("Speaker", "$trigger"), ("Player Being Spoken To", "$Instigator")])
    blk = blk[:k2] + show + blk[ke:]
    remove = B("CRemoveAIAction", [("Target Name", bc.BONECALLER), ("AI", "CAIInteractionSpecifier"), ("Delay Between Removes", "0")])
    return "Action=" + remove + blk


def build_can():
    """The swap names The Bonecaller tree, and a tree that names its own file hangs the loader, so the reply calls it
    through a can, a second late, as build_crypt_bonecaller_068's oath-kept swap does."""
    rel = "Resources/" + CAN + ".can"
    if (lhbuild.FX / rel).exists():
        return 0
    swap = "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR + click_ai() + "}" + CR + "}" + CR
    obj = ("CDelayAction" + CR + "{" + CR + "Next Action=" + swap + "Delay=1" + CR + "Plus or Minus=0" + CR + "Forget Trigger=0" + CR + "}" + CR)
    lhbuild.write_map(rel, "CCannedObject" + CR + "{" + CR + "Object=" + obj + "}" + CR)
    bc.register([rel])
    return 1


def build_tree():
    t = lhbuild.read(tr.TREE)
    n = 0
    if CR + "Node ID=" + NID + CR not in t:
        a, e = tr.span(t, "1a the bonecaller sergeant down")
        new = t[a:e]
        new = new.replace("Node ID=1a the bonecaller sergeant down", "Node ID=" + NID)
        new = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + LINE, new, count=1)
        new = new.replace("Reply Text=It has." + CR + "Go to node ID=1 the bonecaller" + CR,
                          "Reply Text=" + LEAVE + CR + "Go to node ID=" + CR)
        assert LEAVE in new and LINE in new
        a2, e2 = tr.span(t, "20 stands down")
        t = t[:e2] + bc.DASH + CR + new + t[e2:]
        n += 1
    r = t.index("Reply Text=Then go to war." + CR)
    # build_crypt_deaths_074.py wraps this reply's action in a struck check: the can is then inside the reply already
    done = "Canned Object=" + CAN + CR in t[r:t.find(CR + CR, r)]
    a = t.index("Custom Action=CMultipleActionsAction", r)
    end = balanced(t, t.index("{", a))
    if not done and "Canned Object=" + CAN + CR not in t[a:end]:
        its = sd.items(t, a)
        assert len(its) == 5 and sd.TURNED in t[its[4][0]:its[4][1]]
        c = t.rindex("Item Count=5" + CR, a, its[0][0])
        e4 = its[4][1]
        call = "Action=" + B("CUseCannedActionAction", [("Canned Object", CAN)])
        t = t[:c] + "Item Count=6" + CR + t[c + len("Item Count=5" + CR):e4] + call + t[e4:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return n


def main():
    g = build_groups()
    print("can:", build_can(), end=" | ")
    n = build_tree()
    print("groups:", g, "| tree edits:", n)
    if g or n:
        import importlib
        importlib.reload(bc)
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
