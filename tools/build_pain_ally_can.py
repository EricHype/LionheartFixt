"""The Daeva of Pain can be hurt when he fights beside you. Reported on 0.99.54: "the daeva of pain appears to be immortal /
health bar doesn't go down when taking damage".

0.21's arrival (`Fixt Daeva of Pain arrives` in `3 Montaillou/01 Hamlet Exterior`) spawns Barcelona's jailed demon,
`Monster Cans/Extraplanar Inquisition Jail`, whose `Has Hit Points=0` made sense for a shackled quest NPC and leaves an
ally whose health bar never moves. The can is left alone, since Inquisition Pit3 spawns it twice and the wall seat
(`Fixt Daeva of Pain waits`) talks rather than fights; the arrival spawns `Monster Cans/Fixt Daeva of Pain Ally`, the
same can with `Has Hit Points=1`. His other locks were checked and are not there: no resistances, an empty death script,
and the generator already turns his `Category=Enemy` into `Player Friend`. His race keeps its armour class, so he is
hard to hit but no longer cannot be hurt, and `tools/build_pain_farewell.py`'s "if he is alive" can now be false.

A hamlet map edit: only a hamlet not yet entered. A rerun is a no-op.

    python tools/build_pain_ally_can.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

JAIL = "Resources/Monster Cans/Extraplanar Inquisition Jail.can"
ALLY_PATH = "Monster Cans/Fixt Daeva of Pain Ally"
ALLY = "Resources/" + ALLY_PATH + ".can"
HAMLET = "Levels/3 Montaillou/01 Hamlet Exterior.zax"
OLD = "Entity=Monster Cans/Extraplanar Inquisition Jail" + CR


def build_can():
    if (lhbuild.FX / ALLY).exists():
        return []
    t = lhbuild.read(JAIL)
    head = t.index("Activity=Array")
    assert t[:head].count("Has Hit Points=0" + CR) == 1
    t = t[:head].replace("Has Hit Points=0" + CR, "Has Hit Points=1" + CR) + t[head:]
    lhbuild.write_map(ALLY, t)
    return [ALLY]


def build_map():
    z = lhbuild.read(HAMLET)
    m = re.search(r"\n\t*Name=Fixt Daeva of Pain arrives\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    e = lhbuild.balanced(z, k)
    part = z[k:e]
    if "Entity=" + ALLY_PATH + CR in part:
        return []
    assert part.count(OLD) == 1, part.count(OLD)
    z = z[:k] + part.replace(OLD, "Entity=" + ALLY_PATH + CR) + z[e:]
    lhbuild.write_map(HAMLET, z)
    return [HAMLET]


def main():
    done = build_can() + build_map()
    if done:
        register(done)
    print("pain ally can:", done)


if __name__ == "__main__":
    main()
