"""Give the Bonewright and the Revenant Sergeant bodies of their own (after the 0.99.60 playtest).

They wore the large ghouls' and the Revenants' models, so on the Doomed Plateau a captain looked like the 12 or 21
creatures round it, and the Sergeant like the Bonecaller's herald too. Each now has its own copy of its mesh, with the
sheet tools/paint_captain_skins.py repainted spliced in, a larger `Render Scaling`, and a manifest of its own; its three
cans (normal, Tough, Super) name the new model. The ghouls, Revenants and herald keep the shared art.

The splice is build_priestess_model.py's (0.81.0 Sahar's method): each payload is appended to the sector holding its
texture's pixels, the `Pixels` count and fixup repointed, and the file reloaded and checked. The manifest names the mesh
twice -- its length-prefixed path, and the `Character Slot Types/Body` slot by file leaf -- and both follow the copy.

Art is read when a creature is drawn, but the can's `Model=` is read when it spawns: a captain spawned after install.
Run tools/paint_captain_skins.py and the two encodes first (its docstring). A rerun is a no-op.

    python tools/build_captain_models.py
"""
import dataclasses
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lhbuild
from lhbuild import FX, zf, CR
import gr2_format as gf
import gr2_to_gltf
from gltf_to_gr2 import repack
from binktc0_decode import decode_binktc0
from build_shrine_repairs import register

ART = HERE / "art" / "captains"
NAMES = {n.lower(): n for n in zf.namelist()}
CAPTAINS = [
    {"name": "Bonewright", "art": "bonewright-skin", "tex": 0, "tex_name": "Ghoul_male_01.tga", "scale": "1.5",
     "src": "Resources/Models3D/Enemies/Ghoul Male HUGE/GoulMale",
     "leaf": "Models3D/Enemies/Fixt Bonewright/Bonewright",
     "manifest_src": "Cache/Models/Characters/Monsters/Undead/Ghoul Male HUGE.mdl16",
     "model_ref_old": "Characters/Monsters/Undead/Ghoul Male HUGE",
     "model_ref": "Characters/Monsters/Undead/Fixt Bonewright",
     "cans": ["Monster Cans/Fixt Captains/Undead/Second Guardian" + s for s in ("", " Tough", " Super")]},
    {"name": "Revenant Sergeant", "art": "sergeant-skin", "tex": 3, "tex_name": "SK_skin_spearhead.tga", "scale": "1.2",
     "src": "Resources/Models3D/Enemies/Skeleton/Models/Greater Skeleton/SkeletonGreater",
     "leaf": "Models3D/Enemies/Fixt Revenant Sergeant/RevenantSergeant",
     "manifest_src": "Cache/Models/Characters/Monsters/Undead/GreaterSkeleton.mdl16",
     "model_ref_old": "Characters/Monsters/Undead/GreaterSkeleton",
     "model_ref": "Characters/Monsters/Undead/Fixt Revenant Sergeant",
     "cans": ["Monster Cans/Fixt Captains/Undead/Magical Greater Skeleton" + s for s in ("", " Tough", " Super")]},
]


def zread(rel):
    return zf.read(NAMES[rel.lower()])


def one(e, n):
    return gr2_to_gltf.field(e if isinstance(e, list) else [e], n)


def build_mesh(c):
    dest = FX / ("Resources/" + c["leaf"] + ".MODEL.gr2")
    if dest.exists():
        return []
    raw = zread(c["src"] + ".MODEL.gr2")
    header, off = gf.parse_header(raw)
    endian = ">" if header.big_endian else "<"
    file_info, off = gf.parse_file_info(raw, off, endian)
    infos, sectors = [], []
    for _ in range(file_info.sector_count):
        info, off = gf.parse_sector_info(raw, off, endian)
        infos.append(info)
        sectors.append(gf.load_sector(raw, endian, info))
    roots, _ = gf.parse_element(sectors, file_info.root_ref.sector, file_info.type_ref.sector,
                                file_info.root_ref.position, file_info.type_ref.position, header.bits_64, endian)
    data = [bytearray(s.data) for s in sectors]
    payload = (ART / (c["art"] + ".binktc0")).read_bytes()
    tex = one(roots, "Textures").value[c["tex"]]
    assert one(tex, "FromFileName").value.lower().endswith(c["tex_name"].lower()), one(tex, "FromFileName").value
    w, h = one(tex, "Width").value, one(tex, "Height").value
    px = one(one(one(tex, "Images").value, "MIPLevels").value, "Pixels")
    old_n = len(px.value)
    ptr = sectors[px.data_sector_id].pointer_table.get(px.offset + 4)
    assert ptr is not None
    assert struct.unpack_from("<I", data[px.data_sector_id], px.offset)[0] == old_n
    assert bytes(data[ptr.dst_sector][ptr.dst_offset:ptr.dst_offset + old_n]) == bytes(e.value for e in px.value)
    blk = data[ptr.dst_sector]
    while len(blk) % 4:
        blk.append(0)
    at = len(blk)
    blk += payload
    sectors[px.data_sector_id].pointer_table[px.offset + 4] = dataclasses.replace(ptr, dst_offset=at)
    struct.pack_into("<I", data[px.data_sector_id], px.offset, len(payload))
    dest.parent.mkdir(parents=True, exist_ok=True)
    repack(raw, header, file_info, infos, sectors, data, {ptr.dst_sector, px.data_sector_id}, str(dest))
    # reload: the same structure, and the texture decodes from the new payload
    g = gf.GrannyFile.load_from_bytes(dest.read_bytes())
    ref = gf.GrannyFile.load_from_bytes(raw)
    for k in ("Textures", "Materials", "Skeletons", "VertexDatas", "TriTopologies", "Meshes", "Models"):
        assert len(one(g.root_elements, k).value) == len(one(ref.root_elements, k).value), k
    t2 = one(g.root_elements, "Textures").value[c["tex"]]
    got = bytes(e.value for e in one(one(one(t2, "Images").value, "MIPLevels").value, "Pixels").value)
    assert got == payload and len(decode_binktc0(w, h, got, has_alpha=False)) == w * h * 3
    print("   %s mesh: %d -> %d bytes of skin, reloads clean" % (c["name"], old_n, len(payload)))
    # its own Short Name and scale
    txt = zread(c["src"] + ".MODEL.TXT").decode("latin-1")
    old_short = c["src"].rsplit("/", 1)[-1]
    new_short = c["leaf"].rsplit("/", 1)[-1]
    assert txt.count("Short Name=" + old_short + CR) == 1
    txt = txt.replace("Short Name=" + old_short + CR, "Short Name=" + new_short + CR)
    m = re.search(r"Render Scaling=([^\r\n]*)\r\n", txt)
    assert m, "no Render Scaling"
    txt = txt.replace(m.group(0), "Render Scaling=" + c["scale"] + CR, 1)
    (FX / ("Resources/" + c["leaf"] + ".MODEL.TXT")).write_bytes(txt.encode("latin-1"))
    return ["Resources/" + c["leaf"] + ".MODEL.gr2", "Resources/" + c["leaf"] + ".MODEL.TXT"]


def build_manifest(c):
    rel = "Cache/Models/" + c["model_ref"] + ".mdl16"
    if (FX / rel).exists():
        return []
    m = bytearray(zread(c["manifest_src"]))
    old = c["src"][len("Resources/"):].encode("latin-1")
    leaf = c["leaf"].encode("latin-1")
    at = m.find(old)
    assert m.count(old) == 1 and at >= 4 and struct.unpack_from("<I", m, at - 4)[0] == len(old)
    m[at - 4:at + len(old)] = struct.pack("<I", len(leaf)) + leaf
    slot = b"Character Slot Types/Body"
    oldname, newname = old.split(b"/")[-1], leaf.split(b"/")[-1]
    hits = [i for i in range(len(m)) if m.startswith(slot, i)]
    named = [i + len(slot) for i in hits if struct.unpack_from("<I", m, i + len(slot))[0] == len(oldname)
             and m[i + len(slot) + 4:i + len(slot) + 4 + len(oldname)].lower() == oldname.lower()]
    assert len(named) == 1, (c["name"], len(named))
    j = named[0]
    m[j:j + 4 + len(oldname)] = struct.pack("<I", len(newname)) + newname
    (FX / rel).parent.mkdir(parents=True, exist_ok=True)
    (FX / rel).write_bytes(bytes(m))
    print("   %s manifest -> %s" % (c["name"], c["leaf"]))
    return [rel]


def point_cans(c):
    done = []
    for can in c["cans"]:
        rel = "Resources/" + can + ".can"
        t = lhbuild.read(rel)
        old = "Model=" + c["model_ref_old"] + CR
        if old not in t:
            assert "Model=" + c["model_ref"] + CR in t, rel
            continue
        assert t.count(old) == 1, (rel, t.count(old))
        (FX / rel).write_bytes(t.replace(old, "Model=" + c["model_ref"] + CR).encode("latin-1"))
        done.append(rel)
    return done


def main():
    new, changed = [], []
    for c in CAPTAINS:
        new += build_mesh(c)
        new += build_manifest(c)
        changed += point_cans(c)
    if new:
        register(new)
    for r in new + changed:
        print("wrote", r)
    print("%d file(s)" % len(new + changed))


if __name__ == "__main__":
    main()
