"""Goblin War Leaders and the Mine Foreman strike from their own reach, not an archer's. Issue #17.

Reported on 0.99.50 (issue #17, with the cause and the fix): "the Goblin War Leader of a band damages the player from long
range without closing the distance". The leader's template is the hat goblin, a melee fighter whose weapon has `Max
Attack Range=35` and whose own `CSkeletonAI` has `Max Dist=70`. Its spawner adds a `CSkeletonAI` of its own, and that one
replaces the template's: `tools/build_goblin_leaders.py` made each leader's spawner by copying a Horde band generator and
swapping its groups, so the added AI kept the band's archer block, `Max Dist=350` with `Check Range When Firing=0`. He
enters his attack at archer range and the swing lands. The Mine Foreman (`Ravine Cave West`, 0.39's hand-built post) was
copied the same way.

`Max Dist` is the only attack field that differs from the template (`Minimum Attack Distance=100` and `Check Range When
Firing=0` are the template's own), so each of the eight added AIs takes the spawned template's own value, 70, and keeps
the band's `CScanAreaAI` patrol. Swapping in the template's whole skeleton would have dropped that patrol too.

A game-wide sweep of every generator that adds a `CSkeletonAI` found 267 adding more reach than the creature's own, all
but these eight within vanilla's own spread (widest: 200 over 50, on vanilla's own generators). `overreach()` here is
the gate's test (validate.py, `spawn-reach`): more than `SLACK` over the creature's own reach fails.
`build_goblin_leaders.py` now sets the reach itself, so a rebuild from a clean base agrees.

Map edits: a map not yet visited, as the report notes. A rerun is a no-op.

    python tools/build_leader_reach.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import balanced
from build_shrine_repairs import register

SLACK = 150
SITES = {
    "Woodcutter Forest": ["Fixt Woodcutter Band 1 war leader", "Fixt Woodcutter Band 2 war leader"],
    "Lake": ["Fixt Lake Band 1 war leader", "Fixt Lake Band 2 war leader"],
    "Plains": ["Fixt Plains Band 1 war leader", "Fixt Plains Band 2 war leader"],
    "Barcelona Coast": ["Fixt Coast Band 1 war leader"],
    "Ravine Cave West": ["Mine Foreman Generator"],
}
_reach = {}


def own_reach(entity, read=lhbuild.read):
    """The spawned can's own `Max Dist`, or None for a can without one."""
    if entity not in _reach:
        try:
            m = re.search(r"Max Dist=(\d+)", read("Resources/" + entity + ".can"))
        except KeyError:
            m = None
        _reach[entity] = int(m.group(1)) if m else None
    return _reach[entity]


def generators(z):
    return re.findall(r"(?ms)^\t\tLevel Part=\w+\r\n\t\t\{\r\n.*?^\t\t\}", z)


def added_span(p):
    """(start, end) of a generator's `AIs to Add` array, or None."""
    a = p.find("AIs to Add=Array")
    return (a, balanced(p, a)) if a >= 0 else None


def overreach(z, read=lhbuild.read):
    """(generator name, added Max Dist, smallest own reach) for each generator whose added CSkeletonAI reaches more than
    SLACK beyond a creature it spawns."""
    out = []
    for p in generators(z):
        if "CGeneratorAI" not in p:
            continue
        span = added_span(p)
        if not span or "CSkeletonAI" not in p[span[0]:span[1]]:
            continue
        added = [int(x) for x in re.findall(r"Max Dist=(\d+)", p[span[0]:span[1]])]
        own = [r for r in (own_reach(e, read) for e in set(re.findall(r"Entity=((?:Monster Cans|Levels)/[^\r\n]*)", p))) if r]
        if added and own and max(added) > min(own) + SLACK:
            out.append((re.search(r"\n\t\t\tName=([^\r\n]*)", p).group(1), max(added), min(own)))
    return out


def fit_reach(p):
    """The generator part with its added CSkeletonAI's Max Dist set to the spawned template's own."""
    span = added_span(p)
    assert span, "no AIs to Add"
    block = p[span[0]:span[1]]
    assert block.count("Max Dist=") == 1, block.count("Max Dist=")
    own = {own_reach(e) for e in set(re.findall(r"Entity=((?:Monster Cans|Levels)/[^\r\n]*)", p))}
    assert len(own) == 1 and None not in own, own
    block = re.sub(r"Max Dist=\d+", "Max Dist=" + str(own.pop()), block)
    return p[:span[0]] + block + p[span[1]:]


def main():
    done = []
    for m, names in SITES.items():
        rel = "Levels/Wilderness Maps/" + m + ".zax"
        z = lhbuild.read(rel)
        new = z
        for name in names:
            hits = [p for p in generators(z) if re.search(r"\n\t\t\tName=" + re.escape(name) + r"\r", p)]
            assert len(hits) == 1, (m, name, len(hits))
            p = hits[0]
            q = fit_reach(p)
            if q != p:
                new = new.replace(p, q, 1)
                print("  ", m, "|", name, "-> Max Dist", re.search(r"Max Dist=(\d+)", q[added_span(q)[0]:]).group(1))
        if new != z:
            assert not overreach(new), overreach(new)
            lhbuild.write_map(rel, new)
            done.append(rel)
    if done:
        register(done)
    print("leader reach:", done)


if __name__ == "__main__":
    main()
