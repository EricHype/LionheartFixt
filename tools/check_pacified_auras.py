"""Pacified spawns whose can still burns the player.

A spawn made peaceful (its generator's After Action takes it out of `Enemy`) still carries whatever touch ovals its can
gives it, and target, category and specifier changes never reach those. Twice in the crypt a truce creature hurt a truce
player this way: the Gangler's burst (0.99.60 playtest) and the Bonewright's and Disedira's burning auras (0.99.61 QA).
The repair wraps the oval's damage in a check of the truce's flags (tools/build_crypt_playtest_fixes.py, fix 6), so an
oval that is triggered by players and does damage with no flag check (CCheckExistenceAction) in it fails. Any condition is
not enough: vanilla's Gangler burst has its own category check, and it is exactly the case to catch.

Scope: generators only. A creature pacified by a relay naming its group is not followed.

    python tools/check_pacified_auras.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import balanced
from build_shrine_druids import parts

_cache = {}


def unguarded(can):
    """How many player-triggered damage ovals in `can` (a Monster Cans/... path) do damage with no flag check."""
    if can not in _cache:
        try:
            t = lhbuild.read("Resources/" + can + ".can")
        except (KeyError, FileNotFoundError):
            _cache[can] = 0
            return 0
        n = 0
        for m in re.finditer(r"Activity=CTouchingOvalTriggerAI\r\n", t):
            ov = t[m.start():balanced(t, m.start())]
            if "Triggered By Players=1" in ov and "CActionDoDamage" in ov and "CCheckExistenceAction" not in ov:
                n += 1
        _cache[can] = n
    return _cache[can]


def pacified_auras(z):
    """[(generator name, can)] for each generator in map text `z` that pacifies a can with an unguarded damage oval."""
    out = []
    for p in parts(z):
        if "CSpawnableCannedEntity" not in p or "Categories To Remove=Enemy" not in p:
            continue
        nm = re.search(r"\n\t*Name=([^\r\n]*)", p)
        for can in sorted(set(re.findall(r"\n\t*Entity=(Monster Cans/[^\r\n]+)", p))):
            if unguarded(can.strip()):
                out.append((nm.group(1) if nm else "?", can.strip()))
    return out


def main():
    bad = 0
    for f in sorted((lhbuild.FX / "Levels").rglob("*.zax")):
        for gen, can in pacified_auras(f.read_bytes().decode("latin-1")):
            print("%s: %s pacifies %s, whose damage oval still burns the player" % (f.name, gen, can))
            bad += 1
    print("%d pacified spawn(s) with an unguarded damage oval" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
