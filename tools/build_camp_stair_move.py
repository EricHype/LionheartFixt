"""The way down to the garrison's camp moves off the road to the crypt. Reported on 0.99.56: "i came to this map directly
from the entrance, which feels wrong. On exiting and re-entering the crypt entrance i went to a different map".

0.16.0 (docs/releases.md, "Tier 4 - the garrison's camp") set the camp's stairwell beside the sealed shrine door on
`4 Crypt/1 Crypt Entrance`, inside the ground every player crosses to reach that door, so that the act's "Are you a
Knight?" would land early. It did, too early: the stair's click area, (1296,440)-(1392,516), lies about 30 units from
the door's, and the door stays off until its seal opens, so the first opening a player reaches and clicks is the camp,
not the crypt.

The stairwell, its click area and the camp's arrival spawn move together, keeping their spacing (stair, spawn 35 units
south, click box -34..+62 by -30..+46 around the stair), to the west of the plateau at the inactive
`Brown Wolf generator FROM Crypt`, (515,648): ground the map proves walkable by spawning wolves on it, about 1000 units
from the door and off the line from the arrival at `Start Here` (624,1056) to the door (1505,396). The camp side is
untouched; its exit still names `From 10 Garrison Camp`.

A map edit: only a Crypt Entrance not yet entered. A rerun is a no-op.

    python tools/build_camp_stair_move.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

MAP = "Levels/4 Crypt/1 Crypt Entrance.zax"
ANCHOR = (515, 648)                      # the wolf generator spot
STAIR = (ANCHOR[0], ANCHOR[1] - 35)      # the stair stands 35 north of where the party arrives
SPAWN = (ANCHOR[0] + 3, ANCHOR[1])
BOX = (STAIR[0] - 34, STAIR[1] - 30, STAIR[0] + 62, STAIR[1] + 46)


def part_span(z, name):
    m = re.search(r"\n\t*Name=" + re.escape(name) + r"\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    return k, lhbuild.balanced(z, k)


def move(z, name, old, new):
    k, e = part_span(z, name)
    p = z[k:e]
    pat = re.compile(r"(\n\t*)Position X=" + re.escape(old[0]) + r"\r\n(\t*)Position Y=" + re.escape(old[1]) + r"\r\n")
    hits = pat.findall(p)
    assert len(hits) == 1, (name, len(hits))
    p = pat.sub(lambda m: m.group(1) + "Position X=%d" % new[0] + CR + m.group(2) + "Position Y=%d" % new[1] + CR, p)
    return z[:k] + p + z[e:]


DESCRIBE = {"way down to the camp": "Down to the garrison's camp",
            "Crypt entrance poly": "Into the crypt"}


def describe(z):
    """Each opening says where it goes on hover, as vanilla's own exits do ("Enters Khan's Tent", "Exits to Mongol
    Camp"), so the camp's stair can no longer be taken for the crypt door. Approved 2026-12-01."""
    changed = False
    for name, text in DESCRIBE.items():
        k, e = part_span(z, name)
        p = z[k:e]
        if "Interaction Description=" + text + CR in p:
            continue
        assert p.count("Interaction Description=" + CR) == 1, name
        z = z[:k] + p.replace("Interaction Description=" + CR, "Interaction Description=" + text + CR) + z[e:]
        changed = True
    # The stair showed the generic interact cursor ("the stairs dont have the green 'you can enter here' icon that other
    # transitions have"): it used GetCloseThenTrigger. Vanilla's map exits use GetCloseThen Enter Area.
    k, e = part_span(z, "way down to the camp")
    p = z[k:e]
    old = "Interaction Type=Interaction Specifiers/GetCloseThenTrigger" + CR
    if old in p:
        assert p.count(old) == 1
        z = z[:k] + p.replace(old, "Interaction Type=Interaction Specifiers/GetCloseThen Enter Area" + CR) + z[e:]
        changed = True
    return z, changed


def main():
    z = lhbuild.read(MAP)
    z, described = describe(z)
    k, e = part_span(z, "Stair to the garrison camp")
    if "Position X=%d" % STAIR[0] + CR in z[k:e]:
        if described:
            lhbuild.write_map(MAP, z)
            register([MAP])
        print("camp stair move:", [MAP] if described else [], "(descriptions only)" if described else "")
        return
    z = move(z, "Stair to the garrison camp", ("1330", "470"), STAIR)
    z = move(z, "From 10 Garrison Camp", ("1333", "505"), SPAWN)
    k, e = part_span(z, "way down to the camp")
    p = z[k:e]
    old = "Polygon=1296, 440, 1392, 440, 1392, 516, 1296, 516, 1296, 440" + CR
    assert p.count(old) == 1
    x0, y0, x1, y1 = BOX
    p = p.replace(old, "Polygon=%d, %d, %d, %d, %d, %d, %d, %d, %d, %d" % (x0, y0, x1, y0, x1, y1, x0, y1, x0, y0) + CR)
    z = z[:k] + p + z[e:]
    lhbuild.write_map(MAP, z)
    register([MAP])
    print("camp stair move:", [MAP], "stair", STAIR, "spawn", SPAWN, "box", BOX)


if __name__ == "__main__":
    main()
