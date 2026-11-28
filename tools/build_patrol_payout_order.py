"""The goblin patrol's payout for Esteban runs its consequences. Found by the Gate 2 audit (X8c): a save that finished
*Kill Guard Esteban for the Goblin Patrol* had no `Esteban Dead`, which Javier's refusal of an Esteban killer reads.

The only reply that pays the contract, `3 Return Dialogue`'s *"He does not breathe. I saw to that myself. Count it out."*,
had its `Custom Action` (the `Esteban Death Consequences` can, which sets `Esteban Dead`) after its `Icon`. No reply in
vanilla's dialogue puts an action after the icon, and it is the only one in Fixt that did; a reply's fields are read in
order, so the action is not trusted to run. It now comes before the icon, as everywhere else.

Dialogue only, so every save. A rerun is a no-op.

    python tools/build_patrol_payout_order.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

TREE = "Resources/Levels/Wilderness/Dialog/Goblin Patrol Leader.DialogTree"
ICON = "Icon=Quest Icon" + CR
ACTION = ("Custom Action=CUseCannedActionAction" + CR + "{" + CR +
          "Canned Object=Levels/Wilderness/Quests/Esteban Death Consequences" + CR + "}" + CR)
WRONG = "Go to node ID=40 paid" + CR + ICON + ACTION
RIGHT = "Go to node ID=40 paid" + CR + ACTION + ICON


def main():
    t = lhbuild.read(TREE)
    if RIGHT in t:
        print("patrol payout order: []")
        return
    assert t.count(WRONG) == 1
    t = t.replace(WRONG, RIGHT)
    assert t.count(CR) == t.count(chr(10))
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    register([TREE])
    print("patrol payout order:", [TREE])


if __name__ == "__main__":
    main()
