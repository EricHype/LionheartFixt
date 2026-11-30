"""The Ogre Tusk is a tusk on the ground. Reported: "the ogre tusk on the ground looks like the troll hide".

0.76.0 gave the tusk the Lava Troll Hide's ground model as a stand-in (`Items/PickUps/Special Items/LavaTrollHide_PU`),
and when `tools/build_display_name_leftovers.py` moved the Snakebreed Venom Sac off that same stand-in, the tusk stayed.
Its inventory icon is the Alamut Talisman's, an ivory tusk under a jewelled silver cap with the cap painted off
(docs/releases.md, "The art is two recolours"), so the ground model is the talisman's pickup too: a 15 x 13 RLE-16bpp
sprite, the tusk curving down from the cap. The cap is five pixels, two grey links of chain and three dark red jewels;
they take the dark brown of the tusk's root, the broken edge the icon leaves dark. `mdl16_format.recolor_icon_in_place`
changes colours only, leaving every control byte, run and length as they were. Saved as `OgreTusk_PU`, and the tusk's
`On the ground` points at it. The talisman keeps its own.

Reach: an item records its ground model when it is made, so tusks dropped from now on. A rerun is a no-op.

    python tools/build_ogre_tusk_ground.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LionheartModTools"))
import lhbuild
import mdl16_format as m
from lhbuild import CR
from build_shrine_repairs import register

TALISMAN = "Cache/Models/Items/PickUps/Special Items/Alamut Talisman_PU.mdl16"
TUSK_PU = "Cache/Models/Items/PickUps/Special Items/OgreTusk_PU.mdl16"
ITEM = "Resources/Inventory/Specific Item Cans/Quest Items/Ogre Tusk.InventoryItem"
OLD = "On the ground=Items/PickUps/Special Items/LavaTrollHide_PU" + CR
NEW = "On the ground=Items/PickUps/Special Items/OgreTusk_PU" + CR
ROOT = (66 >> 3 << 11) | (56 >> 2 << 5) | (49 >> 3)  # (66,56,49), the root's own brown


def rgb(v):
    return ((v >> 11) & 31) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3


def is_cap(v):
    r, g, b = rgb(v)
    jewel = r >= 64 and g * 3 < r and b * 3 < r
    chain = r >= 80 and abs(r - g) <= 8 and abs(g - b) <= 8
    return jewel or chain


def uncap(v):
    return ROOT if is_cap(v) else v


def main():
    done = []
    out = lhbuild.FX / TUSK_PU
    if not out.exists():
        src = lhbuild.zf.read(TALISMAN)
        h = m.find_header(src)
        assert h and h.flags & 6 == 4 and (h.width, h.height) == (15, 13), h
        rows = m.decode_icon(src, h)["rows"]
        caps = sum(1 for r in rows for px in r if px is not None and not (len(px) > 3 and px[3] == 0)
                   and is_cap(m._rgb888_to_rgb565(*px[:3])))
        assert caps == 5, caps
        new = m.recolor_icon_in_place(src, uncap)
        assert len(new) == len(src) and new != src
        m.verify_icon(new)
        after = m.decode_icon(new)["rows"]
        assert not any(px is not None and not (len(px) > 3 and px[3] == 0) and is_cap(m._rgb888_to_rgb565(*px[:3]))
                       for r in after for px in r)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(new)
        done.append(TUSK_PU)
    t = lhbuild.read(ITEM)
    if OLD in t:
        assert t.count(OLD) == 1
        (lhbuild.FX / ITEM).write_bytes(t.replace(OLD, NEW).encode("latin-1"))
        done.append(ITEM)
    if done:
        register(done)
    print("ogre tusk ground:", done)


if __name__ == "__main__":
    main()
