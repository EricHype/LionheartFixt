"""The garrison's camp looks like a camp. Asked on 0.99.56: "why would they have a coffin? It feels like it should have
supplies scattered about and bones from when the knights were alive".

0.16.0 built `4 Crypt/10 Garrison Camp` as a copy of the unused `3 Misc Crypt 1` (docs/releases.md, "Tier 4 - the
garrison's camp") and stood its horde spawners down, but the copy kept vanilla's coffin encounter: `Crypt01`, a
`Coff D` that opens when clicked and activates `Enemy to Create Crypt01` ("Revenant inside", magical greater
skeletons), with its effects marker. In the knights' own camp, behind the line, a click woke the dead. All three go.

In their place, supplies and old bones, each a clone of a vanilla prop part carrying the same model (first one found
with no activity, so it is plain scenery with the game's own settings), placed on ground the camp already proves
walkable: the coffin's spot, and the inactive generator spots the copy inherited. The vanilla chest left behind the wall
pieces moves to the coffin's spot. Crates and barrels keep their
collision and sit against the corners; bedrolls and bones are flat and set `Collideable=0`, so nothing new can wall off
a path. Bedrolls go by the fire where the knight sits; bones lie where the dead were kept.

A map edit: only a camp not yet entered. A rerun is a no-op.

    python tools/build_camp_dressing.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

MAP = "Levels/4 Crypt/10 Garrison Camp.zax"
GONE = ["Crypt01", "Enemy to Create Crypt01", "position for effects opening Crypt01"]
HB = "Environments/Hamlet/General/"
PROPS = [  # (name, model, x, y, solid)
    ("Fixt camp crate", HB + "Boxes/Box3/Box3 A", 1645, 1128, True),
    ("Fixt camp crate small", HB + "Boxes/Box2/Box2 A", 1548, 1122, True),
    ("Fixt camp barrel", HB + "Boxes/Barrel1/Barrel1 A", 1600, 1120, True),
    ("Fixt camp barrel 2", HB + "Boxes/Barrel2/Barrel2 A", 1625, 1100, True),
    ("Fixt camp pot", HB + "Boxes/Pot1/Pot1 A", 1080, 1092, True),
    ("Fixt camp crate west", HB + "Boxes/Box4/Box4 A", 1055, 1075, True),
    ("Fixt camp bedroll", "Environments/Druid Grove/CampSiteStuff/Bedding/BedRoll1 F", 1395, 1172, False),
    ("Fixt camp bedroll 2", "Environments/Druid Grove/CampSiteStuff/Bedding/BedRoll1 C", 1360, 1150, False),
    ("Fixt camp bones", HB + "Bones/Bones1", 1165, 985, False),
    ("Fixt camp bones 2", HB + "Bones/Bones4", 1515, 880, False),
    ("Fixt camp bones 3", "Environments/Outpost/Dwarf Region/Misc Pieces/Bones 01 A", 1538, 975, False),
]


def template(model):
    """The first vanilla top-level part with this model and no activity, as text without its leading CRLF."""
    for n in lhbuild.zf.namelist():
        if not n.endswith(".zax"):
            continue
        z = lhbuild.zf.read(n).decode("latin-1")
        for m in re.finditer(r"\n\t\t\tModel=" + re.escape(model) + r"\r\n", z):
            k = z.rfind("\r\n\t\tLevel Part=", 0, m.start()) + 2
            e = lhbuild.balanced(z, k)
            p = z[k:e]
            if "Activity=C" not in p and p.startswith("\t\tLevel Part=CEntityBase"):
                return p
    raise SystemExit("no template for " + model)


def prop(name, model, x, y, solid):
    p = template(model)
    p = re.sub(r"(\n\t{3})Name=[^\r]*\r\n", lambda m: m.group(1) + "Name=" + name + CR, p, count=1)
    p = re.sub(r"(\n\t{3})Position X=[^\r]*\r\n(\t{3})Position Y=[^\r]*\r\n",
               lambda m: m.group(1) + "Position X=%d" % x + CR + m.group(2) + "Position Y=%d" % y + CR, p, count=1)
    if not solid:
        p = re.sub(r"(\n\t{3})Collideable=1\r\n", lambda m: m.group(1) + "Collideable=0" + CR, p, count=1)
    assert "Name=" + name + CR in p and "Position X=%d" % x + CR in p
    return p + CR


def drop(z, name):
    m = re.search(r"\n\t{3}Name=" + re.escape(name) + r"\r\n", z)
    assert m, name
    k = z.rfind("\r\n\t\tLevel Part=", 0, m.start())
    e = lhbuild.balanced(z, k + 2)
    return z[:k] + z[e:]


CHEST = (1525, 1110)


def move_chest(z):
    """The camp's `chest` (a `Chest2`, copied unchanged from `3 Misc Crypt 1`) stood at (1747,943) behind the wall
    pieces, where no one could reach it ("there's a chest behind pillars"). It moves to the coffin's old spot, which the
    player reached to click the coffin open, and the big crate that would have stood there goes to the barrels' corner."""
    m = re.search(r"\n\t{3}Name=chest\r\n", z)
    k = z.rfind("\r\n\t\tLevel Part=", 0, m.start())
    e = lhbuild.balanced(z, k + 2)
    p = z[k:e]
    old = "Position X=1747.25" + CR
    assert p.count(old) == 1 and p.count("Position Y=943.25" + CR) == 1
    p = p.replace(old, "Position X=%d" % CHEST[0] + CR).replace("Position Y=943.25" + CR, "Position Y=%d" % CHEST[1] + CR)
    return z[:k] + p + z[e:]


def main():
    z = lhbuild.read(MAP)
    if "Name=" + PROPS[0][0] + CR in z:
        print("camp dressing: []")
        return
    for name in GONE:
        z = drop(z, name)
    for name in GONE:
        assert "Target Name=" + name + CR not in z, name
    z = lhbuild.add_parts(z, [prop(*p) for p in PROPS])
    z = move_chest(z)
    lhbuild.write_map(MAP, z)
    register([MAP])
    print("camp dressing:", [MAP], len(PROPS), "props,", len(GONE), "parts removed")


if __name__ == "__main__":
    main()
