"""The freed ogres talk. Asked of a save past Aka Manah: "the ogres near me in the quicksave only have an attack cursor
and are not hostile, did we intend them to be freed after banishing the daeva?", then "they should have 10 short lines
to pick from".

0.10's `the charm lifts` (docs/releases.md, "Tier 7 - the charm has an end") stands the Mountain Pass, Ogre Sprawl and
Ogre Cave ogres down by name, and the 43 ogre generators pacify what they spawn once `ogre charm broken` stands. They
kept their can's `GetCloseThenTriggerAndFight`, and a click reads only the first specifier (`0x46b0f0`), so the cursor
still offered a fight. Now, on the relay (every entry after the charm breaks) and in each generator's pacify arm:

  * the fight specifier is removed and a `GetCloseThenTalk` one added, a `CRandomAction` over ten balloons in the new
    `Fixt Freed Ogre` tree anchored on the ogre clicked, the Crossroads soldiers' shape (`tools/build_crossroads_standard.py`);
  * a hit makes him fight: the damaged script (empty on all nine ogre cans) is `fights_back`, which puts the fight
    specifier back, re-arms Enemy and his targets and goes to combat. The next sweep calms him again.

The death slots are untouched, so XP and the Ogre Tusk drop stand. Lines approved 2026-11-29, in vanilla's ogre
register ("Mutton again.").

The tree reaches every save; the maps only ones not yet entered, and only ogres spawned or swept after. A rerun is a
no-op.

    python tools/build_freed_ogre_talk.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, balloon
from build_shrine_repairs import register, into_relay
from build_crossroads_standard import fights_back, forget_specifier, specifier

TREE_PATH = "Levels/Wilderness/Dialog/Fixt Freed Ogre"
TREE = "Resources/" + TREE_PATH + ".DialogTree"
MAPS = ["Levels/Wilderness Maps/Mountain Pass.zax", "Levels/Wilderness Maps/Ogre Sprawl.zax",
        "Levels/Wilderness Maps/Ogre Cave.zax"]
NAMES = ["Ogre", "Brutish Ogre", "Ogre Hurler"]
GENERATORS = 43
LINES = [
    "Head quiet now.",
    "No more voice. Ogre think own thoughts now. Hurts.",
    "Demon gone? Good. Demon tasted bad in head.",
    "Why we fight rock men so long? Nobody remember.",
    "Many ogre dead for demon. Why?",
    "Go on, little one. Ogre busy. Ogre thinking.",
    "Hungry. Not for you. Maybe.",
    "You free us? Ogre not forget.",
    "Ogre smash many things for demon. Ogre sorry. Little bit.",
    "Ogre go home now. Long walk.",
]
NODES = ["%d freed %d" % (i + 1, i + 1) for i in range(len(LINES))]
MARK = "Dialog Tree File=" + TREE_PATH + CR
for v in LINES:
    assert chr(8212) not in v and "--" not in v and "<" not in v


def talk():
    return ("CRandomAction", [("Action", ("Array", [("Item Count", str(len(NODES)))] +
                                          [("Action", balloon(TREE_PATH, n, "$trigger", "-90")) for n in NODES]))])


def freed(target):
    """The three steps for one name, or for the spawn ($Instigator in a generator's After Action)."""
    return [("CSetDamagedScriptActionAction", [("New Damaged Action", fights_back()), ("Target Name", target)]),
            forget_specifier(target),
            specifier(target, "GetCloseThenTalk", talk())]


def build_tree():
    if (lhbuild.FX / TREE).exists():
        return 0
    t = lhbuild.tree("Fixt Freed Ogre", [lhbuild.node(n, line, []) for n, line in zip(NODES, LINES)])
    assert t.count(CR) == t.count(chr(10))
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return 1


GEN_THEN = re.compile(
    r"(After Action=CIfAction\r\n\t*\{\r\n\t*If=CCheckExistenceAction\r\n\t*\{\r\n\t*Name To Check For=ogre charm broken\r\n"
    r"\t*Desired Minimum Count=1\r\n\t*\}\r\n\t*Then=CMultipleActionsAction\r\n\t*\{\r\n\t*Action=Array\r\n\t*\{\r\n\t*)"
    r"Item Count=2\r\n")


def build_map(rel):
    z = lhbuild.read(rel)
    if MARK in z:
        return 0
    acts = [a for n in NAMES for a in freed(n)]
    z = into_relay(z, "the charm lifts", "".join("Action=" + B(*a) for a in acts), len(acts))
    gen = "".join("Action=" + B(*a) for a in freed("$Instigator"))
    z, n = GEN_THEN.subn(lambda m: m.group(1) + "Item Count=5" + CR + gen, z)
    assert n, rel
    lhbuild.write_map(rel, z)
    return n


def main():
    done = []
    if build_tree():
        done.append(TREE)
    gens = 0
    for rel in MAPS:
        n = build_map(rel)
        if n:
            gens += n
            done.append(rel)
    assert gens in (0, GENERATORS), gens
    if done:
        register(done)
    print("freed ogre talk:", done, "generators", gens)


if __name__ == "__main__":
    main()
