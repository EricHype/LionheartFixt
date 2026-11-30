"""The Daeva of Pain says the debt is paid and leaves. Asked on 0.99.53: "when the shapeshifter is dead, if the daeva of pain
is still alive and he helped us, he should tell us the debt is paid. And then he should teleport away". Line approved
2026-11-30, the user's own: "She is done wearing a mask. My debt to you is paid. Pray we do not meet again."

Both true forms die through the same `Destroyed Script Action` (vanilla's `Shapeshifting Daeva.can` on the relic route,
`Fixt Shapeshifting Daeva bound.can` on the relic-less one). Each gains a sixth action: if `Daeva of Pain` is alive and
`Fixt Faust freed the Daeva of Pain` stands in the hamlet -- he came to fight, not to sit on the wall with a name -- then
a second later `13 debt paid` over him, and five seconds after that the summoning flash he arrived in plays on him, he
fades in it and is deleted. In Toulouse neither name exists, so nothing happens there.

Cans are read when a creature spawns, and the true form spawns when the fight starts, so this reaches every save whose
fight is still ahead. A rerun is a no-op.

    python tools/build_pain_farewell.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi
from build_shrine_repairs import register
from build_sahar_road_north import append_nodes

TREE_PATH = "Levels/3 Montaillou/Dialog/The Daeva of Pain"
TREE = "Resources/" + TREE_PATH + ".DialogTree"
CANS = ["Resources/Levels/3 Montaillou/Character Templates/Shapeshifting Daeva/Shapeshifting Daeva.can",
        "Resources/Levels/3 Montaillou/Character Templates/Shapeshifting Daeva/Fixt Shapeshifting Daeva bound.can"]
NODE = "13 debt paid"
TEXT = "She is done wearing a mask. My debt to you is paid. Pray we do not meet again."
PAIN = "Daeva of Pain"
FAUST = "Fixt Faust freed the Daeva of Pain"
SUMMON = "Spell Effects/Hits and Effects/Summoning/Monster Summoning"
assert chr(8212) not in TEXT and "--" not in TEXT


def later(action, delay):
    return ("CDelayAction", [("Next Action", action), ("Delay", delay), ("Plus or Minus", "0"), ("Forget Trigger", "0")])


def farewell():
    present = ("CAndAction", [("Action", ("Array", [("Item Count", "2"),
               ("Action", ("CIsAliveAction", [("Name To Check For", PAIN), ("Desired Minimum Count", "1")])),
               ("Action", ("CCheckExistenceAction", [("Name To Check For", FAUST), ("Desired Minimum Count", "1")]))])),
                              ("Early Exit", "0")])
    fx = ("CSpawnEffectAction", [("Explosion Model", SUMMON), ("Location Entity", PAIN),
                                 ("Make effect a child of the location entity", "0"), ("X Offset", "0"), ("Y Offset", "0"),
                                 ("Height Offset", "0"), ("Play Default Sound", "1"), ("Action to execute After Effect", "")])
    fade = ("CFadeToOpacityAction", [("Opacity To Fade To", "0"), ("Seconds To Fade", "0.5"), ("Part To Fade", PAIN)])
    gone = ("CDeleteAction", [("Target Name", PAIN)])
    leave = multi([fx, later(multi([fade, later(gone, "0.6")]), "0.3")])
    say = lhbuild.balloon(TREE_PATH, NODE, PAIN, "-80")
    return ("CIfAction", [("If", present), ("Then", later(multi([say, later(leave, "5")]), "1")), ("Else", ""),
                          ("Return failure if the If failes", "0")])


def build_tree():
    t = lhbuild.read(TREE)
    if "Node ID=" + NODE + CR in t:
        return []
    t = append_nodes(t, [lhbuild.node(NODE, TEXT, [])])
    assert t.count(CR) == t.count(chr(10)) and CR * 3 not in t
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return [TREE]


def build_can(rel):
    t = lhbuild.read(rel)
    if "Node ID=" + NODE + CR in t:
        return []
    i = t.index("Destroyed Script Action=CMultipleActionsAction" + CR)
    m = re.compile(r"Item Count=5\r\n").search(t, i)
    assert m and m.start() - i < 200
    e = lhbuild.balanced(t, i)
    tail = t.rindex("}", i, e)          # the action's own closing brace
    tail = t.rindex("}", i, tail)       # the array's
    assert t[i:tail].count("Relay Name=shapeshifter deactivator" + CR) == 1
    k = t.rindex(CR, i, tail) + len(CR)  # start of the array's closing line
    t = t[:m.start()] + "Item Count=6" + CR + t[m.end():k] + "Action=" + B(*farewell()) + t[k:]
    assert t.count(CR) == t.count(chr(10))
    lhbuild.write_map(rel, t)
    return [rel]


def main():
    done = build_tree()
    for rel in CANS:
        done += build_can(rel)
    if done:
        register(done)
    print("pain farewell:", done)


if __name__ == "__main__":
    main()
