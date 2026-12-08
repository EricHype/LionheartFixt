"""One captain to each of the Doomed Plateau's three corridors (asked after the 0.99.60 playtest).

"there's essentially 3 corridors, north middle and south. What do you think about giving each captain one of them. The
middle one ends with Jhenne, so that captain would have to be after her." Before this the Bonewright (1180, 3253) and the
Revenant Sergeant (2060, 3323) both stood at the west end past Jehanne, and the Bonecaller at the head of the south
corridor, so the north had no captain.

  * **North:** the Revenant Sergeant, to the middle of the north arc, a horde spot. It commands a section; a long open
    corridor gives it the room.
  * **Middle, past Jehanne:** the Bonewright, into the Sergeant's old place just past her pillars, where the knights' line
    has left the most fallen for it to raise.
  * **South:** the Bonecaller, unmoved. The herald's three offers say its master waits "a short walk from this door,
    behind his dead, away from the knights' line", which stays true.

Each captain moves with everything placed round it, offsets kept: its generator, claim oval, claim knights and checkers,
and the Bonewright's raise relay. The two that spawn creatures -- the Bonewright's wave and the Sergeant's escort -- go to
the horde spawn spot nearest their offset, so they spawn on ground the map already uses. The truce relays name captains,
not places, so they follow by themselves. A map change: a save that has not entered the Plateau. A rerun is a no-op.

    python tools/build_captain_corridors.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
import build_crypt_front as f
from build_shrine_druids import parts
from build_shrine_repairs import register

MOVES = [  # (captain generator, its parts, the ones that spawn creatures, new spot) -- the Sergeant first, to free its spot
    ("Fixt Sergeant generator",
     ["Fixt Sergeant generator", "Fixt Sergeant fallen", "Fixt Sergeant claimed", "Fixt claim Sergeant",
      "Fixt claim knights Sergeant 1", "Fixt claim knights Sergeant 2", "Fixt Sergeant escort"],
     ["Fixt Sergeant escort"], (5115, 1965)),
    ("Fixt Bonewright generator",
     ["Fixt Bonewright generator", "Fixt Bonewright fallen", "Fixt Bonewright claimed", "Fixt claim Bonewright",
      "Fixt claim knights Bonewright 1", "Fixt claim knights Bonewright 2", "Fixt Bonewright raises", "Fixt Bonewright wave"],
     ["Fixt Bonewright wave"], (2060, 3323)),
]


def main():
    z = lhbuild.read(f.MAP)
    by = {f.name_of(q): q for q in parts(z)}
    if f.xy(by[MOVES[0][0]]) == MOVES[0][3]:
        print("0 change(s)")
        return
    spots = [f.xy(q) for q in parts(z) if f.is_dead_gen(q) and f.xy(q)]
    for gen, names, spawners, dest in MOVES:
        by = {f.name_of(q): q for q in parts(z)}
        anchor = f.xy(by[gen])
        dx, dy = dest[0] - anchor[0], dest[1] - anchor[1]
        for n in names:
            q = by[n]
            p = f.xy(q)
            to = (p[0] + dx, p[1] + dy)
            if n in spawners:
                near = [s for s in spots if math.dist(s, to) <= 500 and s != dest]
                assert near, "no horde spot near %s for %s" % (to, n)
                to = min(near, key=lambda s: math.dist(s, to))
            assert z.count(q) == 1, n
            z = z.replace(q, f.set_xy(q, to), 1)
            print("  ", n, p, "->", to)
    lhbuild.write_map(f.MAP, z)
    register([f.MAP])
    print("1 change(s)")


if __name__ == "__main__":
    main()
