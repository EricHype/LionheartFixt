"""The crypt truce makes the companions stand down. 0.99.63, from the overnight bot run of 2026-12-12.

The truce takes the Enemy category off the dead so a companion's picker passes them over, but a companion already
fighting one keeps it as `Current Target`: the picker only looks for a new target when it has none. The `tprobe` save
showed Fang and Fernand on the same Plateau dead for four minutes after the player accepted, and once the 10 s grace
ran out a companion's hit broke the truce with the player's own "You struck one of the dead..." line.

So the truce's start now blanks each companion's `Valid Targets`, which drops the kept target, and gives the filter
back 2 seconds later unless the companion was told Only fight back (stance 2), whose filter is blank already. The
dead are not Enemy while the truce holds, so the restored picker cannot choose them again.

Probed on 2026-12-12. `tprobe2` gave Fang this method and Fernand `CSetTargetAction` with a blank target: both lost
their target at once and the truce held the four minutes measured. `tprobe3` then gave both the blank
`CSetTargetAction` alone: neither lost it, and the truce broke 6 s after the grace. So the blank `CSetTargetAction` is a
no-op, and Fernand in `tprobe2` dropped his target because Fang did.

Every companion who can be in the party on the Plateau is named, by the name their generator gives them (FB10's lesson:
six cans are not named after the companion). Jehanne is cleared only if she is in the party, since otherwise she is
the knights' captain and fights the dead on purpose.

Map changes reach a game that has not entered the map. A rerun is a no-op.

    python tools/build_truce_companions.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, multi, delay, exists, if_action
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, name_of, flat

MARK = "Fixt truce companions stand down"
# Fang and Fernand last: the probe party, so tprobe4 also shows the actions on absent companions do not stop the chain
COMPANIONS = ["Cortes", "Cortes with arm", "Cervantes", "Lost Knight", "Bishop Diego", "Goblin Grumdjum", "Goblin Grumdjum2",
              "Darsh", "Golem", "Golem 1", "Goblin Girl", "Fang", "Distressed Sailor"]
JOAN = "Joan of Arc"
STANCE = "Derived Character Attributes/Game Scripting Variables/Fixt Companion Stance"


def unless_holding_fire(who, action):
    """`action`, unless `who` has been told Only fight back (stance 2)."""
    return ("CIfExpressionAction", [
        ("If Expression", ("CIsEqualTo", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", STANCE)])),
                                          ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", "2")]))])),
        ("Character to get attributes from", who), ("Then", ""), ("Else", action)])


def filter_to(who, vt):
    return ("CSetTargetTypeAction", [("Entity Name", who), ("Name To Target", ""), ("Valid Targets", vt)])


def stand_down(who):
    return multi([filter_to(who, ""), delay("2", unless_holding_fire(who, filter_to(who, "Enemy")))])


def build():
    z = lhbuild.read(MAP)
    if "Name=" + MARK + CR in z:
        return 0
    begins = [q for q in parts(z) if name_of(q) == "Fixt truce begins"]
    assert len(begins) == 1
    for n in COMPANIONS:      # none of them is a Plateau entity in their own right
        assert "Name=" + n + CR not in z and "New Name=" + n + CR not in z, n
    b = begins[0]
    action = multi([stand_down(n) for n in COMPANIONS] + [if_action(exists("Joan is a companion"), stand_down(JOAN))])
    z = lhbuild.add_parts(z, [lhbuild.relay_part(MARK, action, 7340, 4100, once="0")])
    m = re.compile(r"Item Count=(\d+)\r\n").search(b, b.index("CMultipleActionsAction"))
    b2 = b[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + "Action=" + flat(lhbuild.relay(MARK)) + CR + b[m.end():]
    assert z.count(b) == 1
    z = z.replace(b, b2, 1)
    lhbuild.write_map(MAP, z)
    register([MAP])
    return 1


if __name__ == "__main__":
    print("truce companions:", build())
