"""Two more Templars walk the garrison's camp, with hover text only. Asked on 0.99.56: "can we add more templars to the
garrison, maybe 2 more who are walking around with hover text only?"

Each is a clone of `Camp knight on the wall`'s generator (`4 Crypt/10 Garrison Camp`): the same `Undead Templar 1`
can, the same fade to a ghost's opacity, the same side (`Scripted Custom 2`, aimed at `Scripted Custom 1`), and the same
damage script, pointed at the clone's own name, so a hit still makes him fight. What differs:

* **No conversation.** The can carries its own specifier, a talk that plays its nine `Random Knight` lines
  (`UndeadTemplar`, `100`-`180`) in a shuffled series; the clone adds none at spawn, then removes that one and adds a
  `Hover Text Information` specifier with the same shuffled lines (docs/engine-notes.md, "A click reads the first
  specifier": remove, then add). Hovering shows a line; nothing opens.
* **He walks.** A temporary `CSkeletonAI` task whose patrol is vanilla's `CPatrolAreaAI` (lifted whole from the Port
  District's ambush thug), radius 150 about his spawn, with a blank `Attack AI` -- he moves without fighting -- and
  `Valid Targets=Scripted Custom 1` like his brothers.

One stands by the arrival in the middle of the camp, one on the east side near the second fire; both spots are ground
the camp proves walkable (`Start Here`, and the stood-down `Festering Undead Generator`).

A map edit: only a camp not yet entered. A rerun is a no-op.

    python tools/build_camp_patrol.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_shrine_repairs import register

MAP = "Levels/4 Crypt/10 Garrison Camp.zax"
CAN = "Resources/Levels/4 Crypt/Character Templates/Undead Templar 1.can"
SOURCE = "Camp knight on the wall"
PATROL = [("Fixt camp patrol 1", "Camp patrol 1", 1266, 910),
          ("Fixt camp patrol 2", "Camp patrol 2", 1533, 979)]
RADIUS = 150


def part(z, name):
    m = re.search(r"\n\t{3}Name=" + re.escape(name) + r"\r\n", z)
    k = z.rfind("\r\n\t\tLevel Part=", 0, m.start()) + 2
    return z[k:lhbuild.balanced(z, k)]


def flat(text):
    return re.sub(r"\r\n\t+", CR, text)


def shuffled_lines():
    """The can's own nine Random Knight balloons, as the value of its specifier's Action."""
    c = lhbuild.read(CAN)
    i = c.index("Activity=CAIInteractionSpecifier")
    e = lhbuild.balanced(c, i)
    spec = c[i:e]
    a = spec.index("Action=CShuffledSeriesAction") + len("Action=")
    val = flat(spec[a:lhbuild.balanced(spec, a)])
    assert val.count("Node ID=") == 9 and "Random Knight" in val
    return val


def patrol_skeleton():
    """Vanilla's patrolling CSkeletonAI (Port District's `Ambush Thug`), radius RADIUS, no attack, our side's targets."""
    t = lhbuild.zf.read("Levels/1 Barcelona/Port District.zax").decode("latin-1")
    m = re.search(r"Temporary Task AI=(CSkeletonAI\r\n)(?=(?:.*\r\n){0,8}?\t*Patrol AI=CPatrolAreaAI)", t)
    assert m
    k = m.start(1)
    sk = flat(t[k:lhbuild.balanced(t, k)])
    assert sk.count("Patrol AI=CPatrolAreaAI" + CR) == 1
    sk = sk.replace("Radius=200" + CR, "Radius=%d" % RADIUS + CR, 1)
    sk = sk.replace("Valid Targets=Player" + CR, "Valid Targets=Scripted Custom 1" + CR, 1)
    a = sk.index("Attack AI=CNormalAttackAI" + CR)
    v = a + len("Attack AI=")
    sk = sk[:a] + "Attack AI=" + sk[lhbuild.balanced(sk, v):]
    assert "CNormalAttackAI" not in sk
    return sk


def hover_specifier(lines):
    return ("CAIInteractionSpecifier" + CR + "{" + CR + "Marked For Deletion=0" + CR + "Publisher=" + CR +
            "Trigger Only Once=0" + CR + "Was Triggered=0" + CR + "Auto-Flip Switch=1" + CR + "Trigge Must Have HP=0" + CR +
            "Triggered By Anything=0" + CR + "Triggered By Players=1" + CR + "Triggered By Player Friends=0" + CR +
            "Triggered By Enemies=0" + CR + "Triggered By Projectiles=0" + CR + "Triggered By Companions=0" + CR +
            "Triggered By Name=" + CR + "Interaction Description=" + CR +
            "Interaction Type=Interaction Specifiers/Hover Text Information" + CR + "Action=" + lines + CR +
            "X Radius=75" + CR + "Attacker Range Modifier=0" + CR + "YX Ratio=0.712766" + CR + "Highlight Self Time=0" + CR +
            "Highlight Until Clicked=0" + CR + "Is Locked=0" + CR + "Allow Interact If Has Target=1" + CR +
            "Lock Pick Adjustment=0" + CR + "Inventory item to use as key=Inventory Items/!None" + CR +
            "Is Bussy Talking=0" + CR + "}")


def clone(src, gen_name, spawn_name, x, y, lines, skel):
    p = src
    p = p.replace("Name=" + SOURCE + CR, "Name=" + gen_name + CR, 1)
    p = p.replace("New Name=" + SOURCE + CR, "New Name=" + spawn_name + CR, 1)
    p = p.replace("Enemy Name=" + SOURCE + CR, "Enemy Name=" + spawn_name + CR)
    assert SOURCE not in p, "a reference to the wall knight is left"
    # no specifier at spawn
    m = re.search(r"AIs to Add=Array\r\n(\t*)\{\r\n", p)
    a = m.end()
    e = lhbuild.balanced(p, m.end() - len("{" + CR) - 1)
    p = p[:m.start()] + "AIs to Add=Array" + CR + m.group(1) + "{" + CR + m.group(1) + "\tItem Count=0" + CR + m.group(1) + "}" + p[e:]
    # after spawning: forget the can's talk, hover instead, walk
    extra = ("Action=" + B("CRemoveAIAction", [("Target Name", "$Instigator"), ("AI", "CAIInteractionSpecifier"),
                                               ("Delay Between Removes", "0")]) +
             "Action=CAddAIAction" + CR + "{" + CR + "Target Name=$Instigator" + CR + "AI=" + hover_specifier(lines) + CR +
             "Delay Between Adds=0" + CR + "}" + CR +
             "Action=CAssignTemporaryTaskAction" + CR + "{" + CR + "Target=$Instigator" + CR + "Temporary Task AI=" + skel + CR +
             "Original AI Type=CSkeletonAI" + CR + "Completion Message to wait for=AI Done" + CR +
             "Suppress can't assign error=0" + CR + "}" + CR)
    m = re.search(r"After Action=CMultipleActionsAction\r\n\t*\{\r\n\t*Action=Array\r\n\t*\{\r\n(\t*)Item Count=6\r\n", p)
    assert m
    p = p[:m.start(1)] + m.group(1) + "Item Count=9" + CR + extra + p[m.end():]
    p = re.sub(r"(\n\t{3})Position X=[^\r]*\r\n(\t{3})Position Y=[^\r]*\r\n",
               lambda mm: mm.group(1) + "Position X=%d" % x + CR + mm.group(2) + "Position Y=%d" % y + CR, p, count=1)
    return p + CR


def main():
    z = lhbuild.read(MAP)
    if "Name=" + PATROL[0][0] + CR in z:
        print("camp patrol: []")
        return
    src = part(z, SOURCE)
    lines, skel = shuffled_lines(), patrol_skeleton()
    z = lhbuild.add_parts(z, [clone(src, g, n, x, y, lines, skel) for g, n, x, y in PATROL])
    lhbuild.write_map(MAP, z)
    register([MAP])
    print("camp patrol:", [MAP], [n for _, n, _, _ in PATROL])


if __name__ == "__main__":
    main()
