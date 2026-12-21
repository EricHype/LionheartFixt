"""The door knights challenge a sworn player who walks into their ground by any way, not only past the outer ring.

Reported on 0.99.68: "I want my character to be challenged by the knights about making an alliance with the
bonecaller when we get here." The QuickSave stood sworn among the intro knights (6911,4153), 475 west of the door,
with `Fixt door stopped you` never set. build_crypt_playtest_fixes.py placed the challenge on ovals 850 out from the
door, and only where the door knight had a clear walk to meet the player, on the belief that the door room opens only
west and east: five were placed (13 to 16 to the west and north-west, 2 to the east). The south-west one (12), the
Bonecaller's side, was left out, and the player came in that way, past ring 13's edge.

One more oval, `Fixt door ground`, lies over the intro knights' own ground (radius 400, from just short of the door
to past their western file), with the same approach as the ring: the door knight steps into your path and gives the
sworn challenge (or the truce's), "I will go." warns, and coming back raises the alarm. His meeting marker stands in
the open ground among his knights, at most 260 from him on a line no wall crosses, so his walk is short; if he does
not arrive, the challenge opens anyway after 10 seconds, as on the ring. The outer ovals stay, so the watched ways in
still stop the player sooner.

Run after build_crypt_playtest_fixes.py. Map edits: a save that has not entered the Doomed Plateau. A rerun is a no-op.

    python tools/build_door_ground_068.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from build_shrine_druids import parts
from build_shrine_repairs import register
import build_crypt_front as f
import build_herald_exits as h
import build_crypt_playtest_fixes as d

NAME = "Fixt door ground"
DEST = NAME + " meets you"
CENTRE = (6980, 4080)       # the intro knights stand 6819-7211 by 3923-4198
RADIUS = 400
WALK_MIN, WALK_MAX = 150, 260


def build_map():
    z = lhbuild.read(f.MAP)
    if "\t\t\tName=" + NAME + "\r\n" in z:
        return []
    ps = parts(z)
    door = [q for q in ps if f.new_name(q) == d.DOOR]
    assert len(door) == 1
    dpos = f.xy(door[0])
    walls = [w for w in h.solid_footprints(z) if math.dist((w[0], w[1]), dpos) >= w[2]]

    def clear(a, c):
        L2 = (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2 or 1
        for px, py, r in walls:
            t = max(0.0, min(1.0, ((px - a[0]) * (c[0] - a[0]) + (py - a[1]) * (c[1] - a[1])) / L2))
            if math.dist((px, py), (a[0] + t * (c[0] - a[0]), a[1] + t * (c[1] - a[1]))) < r:
                return False
        return True

    # toward the middle of his knights, the farthest clear point within reach
    dx, dy = CENTRE[0] - dpos[0], CENTRE[1] - dpos[1]
    L = math.hypot(dx, dy)
    mark = None
    for s in range(WALK_MAX, WALK_MIN - 1, -10):
        p = (round(dpos[0] + dx / L * s), round(dpos[1] + dy / L * s))
        if clear(dpos, p) and all(math.dist(p, (px, py)) >= rr for px, py, rr in walls):
            mark = p
            break
    assert mark, "no clear walk for the door knight toward his knights"
    new = [lhbuild.marker(DEST, mark[0], mark[1]),
           lhbuild.touch_oval(NAME, d.approach(DEST), CENTRE[0], CENTRE[1], radius=str(RADIUS), once="0")]
    z = lhbuild.add_parts(z, new)
    lhbuild.write_map(f.MAP, z)
    print("   door knight at", dpos, "| oval", CENTRE, RADIUS, "| marker", mark, "| walk", round(math.dist(dpos, mark)))
    return [f.MAP]


def main():
    done = build_map()
    if done:
        register(done)
    print("door ground:", done)


if __name__ == "__main__":
    main()
