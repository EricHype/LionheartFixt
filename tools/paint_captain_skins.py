"""Paint the two crypt captains their own skins, the art step behind build_captain_models.py.

The Bonewright and the Revenant Sergeant wore exactly what the creatures round them wear: the Bonewright the large
ghouls' `Ghoul Male HUGE` (12 on the Doomed Plateau), the Sergeant the Revenants' `GreaterSkeleton` (21, and the
Bonecaller's herald). Asked after the 0.99.60 playtest: "are these characters visually distinct?" They were not.

Each keeps its own mesh and animations and gets one sheet repainted, keeping the source's shading by luminance:

  * **Bonewright** -- the ghoul's one skin, `Ghoul_male_01.tga`: the grey-green flesh goes pale bone, ash in the creases,
    so it reads as a thing that handles the dead rather than one more ghoul. The blood stays, darkened.
  * **Revenant Sergeant** -- the skeleton's body sheet, `SK_skin_spearhead.tga`: the red tabard and pauldrons go dark
    iron with a rust edge, and the teal glow goes old gold, a rank kept. The bone is left as it was.

Writes RGB PNGs to tools/art/captains/ and a side-by-side preview of each, before and after. Encoding needs the 32-bit
interpreter (granny2.dll is 32-bit):

    python tools/paint_captain_skins.py
    %LOCALAPPDATA%\\Programs\\Python\\Python312-32\\python.exe <modtools>/binktc0_encode.py \\
        tools/art/captains/bonewright-skin.png tools/art/captains/bonewright-skin.binktc0
    (and the same for sergeant-skin)
"""
import colorsys
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lhbuild
import gr2_format as gf
import gr2_to_gltf
from binktc0_decode import decode_binktc0

ART = HERE / "art" / "captains"
NAMES = {n.lower(): n for n in lhbuild.zf.namelist()}
JOBS = [  # (art name, mesh, texture index, source file name, painter)
    ("bonewright-skin", "Resources/Models3D/Enemies/Ghoul Male HUGE/GoulMale", 0, "Ghoul_male_01.tga", "bone"),
    ("sergeant-skin", "Resources/Models3D/Enemies/Skeleton/Models/Greater Skeleton/SkeletonGreater", 3, "SK_skin_spearhead.tga", "iron"),
]


def one(e, n):
    return gr2_to_gltf.field(e if isinstance(e, list) else [e], n)


def source(mesh, idx, name):
    g = gf.GrannyFile.load_from_bytes(lhbuild.zf.read(NAMES[(mesh + ".MODEL.gr2").lower()]))
    tex = one(g.root_elements, "Textures").value[idx]
    assert one(tex, "FromFileName").value.lower().endswith(name.lower()), one(tex, "FromFileName").value
    w, h = one(tex, "Width").value, one(tex, "Height").value
    px = one(one(one(tex, "Images").value, "MIPLevels").value, "Pixels")
    return w, h, bytes(decode_binktc0(w, h, bytes(e.value for e in px.value), has_alpha=False))


def lum(r, g, b):
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def tone(target, l, base):
    """target colour at the source's lightness: l relative to the class's typical lightness `base`."""
    k = max(0.0, min(2.2, l / base))
    return tuple(max(0, min(255, int(c * k))) for c in target)


def bone(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    l = lum(r, g, b)
    if s > 0.35 and 0.68 < h < 0.9:                  # the purple glow of the eyes: kept, its tell
        return (r, g, b)
    if s > 0.45 and (h < 0.06 or h > 0.92):          # blood: keep, darker
        return tuple(int(c * 0.7) for c in (r, g, b))
    if l < 0.12:                                      # deep creases and holes: ash
        return tone((70, 66, 60), l, 0.10)
    return tone((222, 214, 196), l, 0.55)             # flesh: pale bone


def iron(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    l = lum(r, g, b)
    if s > 0.35 and (h < 0.05 or h > 0.93) and v > 0.25:      # the red tabard and pauldrons: dark iron, rust where bright
        return tone((150, 92, 60), l, 0.32) if v > 0.75 else tone((98, 102, 110), l, 0.28)
    if s > 0.3 and 0.42 < h < 0.56:                            # the teal glow: old gold
        return tone((214, 170, 70), l, 0.55)
    return (r, g, b)                                           # bone, leather and the rest as they were


def write_rgb_png(path, w, h, rgb):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    ART.mkdir(parents=True, exist_ok=True)
    for art, mesh, idx, name, how in JOBS:
        w, h, rgb = source(mesh, idx, name)
        paint = {"bone": bone, "iron": iron}[how]
        out = bytearray()
        for k in range(w * h):
            out += bytes(paint(*rgb[k * 3:k * 3 + 3]))
        write_rgb_png(ART / (art + ".png"), w, h, bytes(out))
        # before | after, for review
        pv = bytearray()
        for y in range(h):
            pv += rgb[y * w * 3:(y + 1) * w * 3] + b"\x00\x00\x00" * 8 + bytes(out[y * w * 3:(y + 1) * w * 3])
        write_rgb_png(ART / (art + "-preview.png"), w * 2 + 8, h, bytes(pv))
        print("painted", art, w, "x", h)


if __name__ == "__main__":
    main()
