"""The Garrison's count, the freed knights' balloon and the instrument's bargain, made true in every state. Found in the crypt review.

1. The Garrison's tide lines are gated only on `Crypt War Tide`, which the order's word, a captain's death, the stand-down
   or the oath can each move, but they named a cause: 60 (tide 1 or more) "The corridors behind us are shut", 61 (-1 or
   less) "Something is loose in the lower galleries... the room where we kept our dead is open". Both now report the line
   itself. The Fronts' "4 freed in good order" said the knights went out "from the corridors you shut first"; it now says
   from the front of a line that had begun to move.
2. The instrument's bargain was told three ways. Node 21 said only "open the door, and the spear is mine"; the task print
   then said Jehanne and her knights must fall; and the line break printed "Your side of the Deadcaller's bargain is kept",
   though the spear was still owed and the herald comes for it in the Burial Chamber. Node 21 now names both halves, and the
   line break says the door is open and he will come for the spear. The two bargain prints call him "he", as his lines do.

The trees reach every save; the Plateau's prints a Plateau not yet entered.
Run after build_ending_fixes_072.py; then build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_garrison_bargain_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

DIALOG = "Resources/Levels/4 Crypt/Dialog/"
PLATEAU = "Levels/4 Crypt/7 Doomed Plateau.zax"

TREES = {
    DIALOG + "Garrison Camp.DialogTree": [
        ("The corridors behind us are shut, and a shut corridor is a corridor we do not have to stand in. Whatever you did down "
         "there, the count moved for the first time since the seals closed.",
         "The line stands a little forward of where it has always stood. Whatever you did out there, the count moved for the "
         "first time since the seals closed."),
        ("Worse. Something is loose in the lower galleries that was not loose last week, and the room where we kept our dead is "
         "open to the corridor now. I will not ask whether that was you.",
         "Worse. The line stands behind where it has stood for two hundred years. I will not ask whether that was you."),
    ],
    DIALOG + "The Fronts.DialogTree": [
        ("The knights go out like lamps, in order, from the corridors you shut first.",
         "The knights go out like lamps, in order, from the front of a line that had begun to move."),
    ],
    tr.TREE: [
        ("Owe? I owe nothing to a thing that will be dust in fifty years. But open the door, and the spear is mine, and you may "
         "leave this hill alive. Consider it a courtesy.",
         "Owe? I owe nothing to a thing that will be dust in fifty years. Break the knights' line, Jehanne and all, and the door "
         "behind it is open. The spear beyond it is mine. Bring it, and you may leave this hill alive. Consider it a courtesy."),
    ],
}
PRINTS = [
    ("Text to print=The door is open. Your side of the Deadcaller's bargain is kept.",
     "Text to print=The door is open. The Deadcaller will come for the spear."),
    ("Text to print=The Deadcaller keeps its side of the bargain. Its dead come up behind the knights, and the line bends.",
     "Text to print=The Deadcaller keeps his side of the bargain. His dead come up behind the knights, and the line bends."),
]


def build_trees():
    n = 0
    for rel, edits in TREES.items():
        t = lhbuild.read(rel)
        changed = False
        for old, new in edits:
            if new in t:
                continue
            assert t.count(old) == 1, (rel, old[:40])
            t = t.replace(old, new)
            changed = True
            n += 1
        if changed:
            assert t.count("\n") == t.count(CR)
            (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
    return n


def build_prints():
    z = lhbuild.read(PLATEAU)
    n = 0
    for old, new in PRINTS:
        if new + CR in z:
            continue
        assert z.count(old + CR) == 1, old[:50]
        z = z.replace(old + CR, new + CR)
        n += 1
    if n:
        lhbuild.write_map(PLATEAU, z)
    return n


def main():
    n = build_trees()
    print("tree edits:", n, "| prints:", build_prints())
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
