"""A reply icon for the Necromancer: a bone skull with green eyes, on the reply icons' own dark tile.

Asked: "can we give it an icon that looks like a necromancer?", then "give the icon to all necromancer responses".
build_necromancer_dialog_068.py puts `Icon=Necromancer Icon` on them.

**A seventh icon is data, not code.** A reply's `Icon=` names a pair in the reply-icon folder: a
`Resources/Dialog/Reply Icons/<name>.txt` (the frame's load settings) and the art, `Cache/Resources/Dialog/Reply
Icons/<name>.frm16`. The exe holds the folder's path ("Dialog/Reply Icon...") and none of the six vanilla names, so
the name is looked up in the folder.

The art is 15x15, as all six are. The tile is `Exit Icon`'s: its frame, and behind the glyph the darkest of the six
icons at each pixel, so the background keeps their texture. The skull is drawn here pixel by pixel in bone, lit from
the upper left as the vanilla glyphs are, with green eyes and a faint green halo. The vanilla frames keep a soft edge in
alpha layers (buffers 4 and 5) that `mdl16_format.encode_icon_rle16` does not write, so those edge pixels are blended
over the dialog panel's dark brown and made solid, and the four corner pixels (alpha 50 or less) are left out. A
single-layer `.frm16` is the encoder's output exactly (header, rows, row table), as vanilla's `Thumb.frm16` is.

A rerun is a no-op.

    python tools/build_necromancer_icon_068.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import FX, zf
from build_shrine_repairs import register

sys.path.insert(0, str(lhbuild.MODTOOLS))
import mdl16_format as m

NAME = "Necromancer Icon"
ART = "Cache/Resources/Dialog/Reply Icons/%s.frm16"
TXT = "Resources/Dialog/Reply Icons/%s.txt"
VANILLA = ["Attribute Icon", "Speach Skill Icon", "Barter Skill Icon", "Fight Icon", "Quest Icon", "Exit Icon"]
PANEL = (40, 30, 25)        # the dialog panel's brown, under the frame's soft edge

SKULL = [                   # 11 wide, set at x 2, y 2: # bone, e eye, n nose, t tooth gap
    "..#######..",
    ".#########.",
    ".#########.",
    ".##ee#ee##.",
    ".##ee#ee##.",
    ".####n####.",
    "..#######..",
    "...#####...",
    "...#t#t#...",
    "....###....",
]
BONE, LIT, SHADE = (206, 198, 164), (236, 230, 200), (140, 130, 104)
EYE, EYE_HOT, NOSE, GAP, HALO = (70, 150, 60), (140, 235, 100), (46, 44, 38), (34, 32, 30), (38, 70, 34)


def tile():
    icons = [m.decode_icon_composite(zf.read(ART % n))["rows"] for n in VANILLA]
    base = [list(r) for r in icons[VANILLA.index("Exit Icon")]]
    out = []
    for y in range(15):
        row = []
        for x in range(15):
            r, g, b, a = base[y][x]
            if 1 <= x <= 13 and 1 <= y <= 13:           # inside the frame: the darkest of the six
                r, g, b, a = min((ic[y][x] for ic in icons), key=lambda p: sum(p[:3]))
            if a < 64:
                row.append((0, 0, 0, 0))
                continue
            if a < 255:
                k = a / 255
                r, g, b = (round(c * k + p * (1 - k)) for c, p in zip((r, g, b), PANEL))
            row.append((r, g, b, 255))
        out.append(row)
    return out


def paint(rows):
    ox, oy = 2, 2
    on = {(ox + x, oy + y): c for y, line in enumerate(SKULL) for x, c in enumerate(line) if c != "."}
    for (x, y), c in on.items():
        if c == "#":
            left, up = (x - 1, y) not in on, (x, y - 1) not in on
            right, down = (x + 1, y) not in on, (x, y + 1) not in on
            col = LIT if (left or up) and not (right or down) else SHADE if (right or down) and not (left or up) else BONE
        elif c == "e":
            col = EYE_HOT if (x, y - 1) in on and on[(x, y - 1)] == "e" else EYE
        else:
            col = NOSE if c == "n" else GAP
        rows[y][x] = col + (255,)
    for (x, y) in list(on):                              # a faint halo where the skull meets the tile
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            q = (x + dx, y + dy)
            if q not in on and 1 <= q[0] <= 13 and 1 <= q[1] <= 13:
                r, g, b, _ = rows[q[1]][q[0]]
                rows[q[1]][q[0]] = (max(r, HALO[0]), max(g, HALO[1]), max(b, HALO[2]), 255)
    return rows


def main():
    art = m.encode_icon_rle16(15, 15, paint(tile()))
    m.verify_icon(art + b"\x00" * 8)              # its size check counts .mdl16's 8-byte tail; a .frm16 has none
    back = m.decode_icon(art)
    assert back["width"] == back["height"] == 15
    txt = zf.read(TXT % "Exit Icon")
    changed = []
    for rel, data in ((ART % NAME, art), (TXT % NAME, txt)):
        p = FX / rel
        if not p.exists() or p.read_bytes() != data:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            changed.append(rel)
    register([ART % NAME, TXT % NAME])
    print("necromancer icon:", changed)


if __name__ == "__main__":
    main()
