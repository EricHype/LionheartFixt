"""Scripting flags that the engine actually records. Reported: "it says 0.99.51 and the line still repeats".

A CAddCharacterModifierToCharacterAction on a Game Scripting Variable with `Modification is permanent=1` and
`Allow Accumulation=0` is never recorded. The user's QuickSave of 2026-11-28 held none of the ten flags set that way,
among them ones certainly fired (Met the Goblin Khan, Fixt Shylocke Dead, Esteban Dead, and Fixt DaVinci Inspected after
the ring line was said three times on 0.99.51), while every other combination records: permanent=1 with accumulation
(Fixt Relican Came, vanilla's Vodyanoi Skulls Sold) and permanent=0 without (Fixt Inquisition Hostile=1, Fixt Raphael
Dead=1). `set_var` and four other helpers wrote the broken form; they now write permanent=0.

This flips every such set in `files/` to permanent=0, which records and stays at 1 however often it fires. Stat
modifiers are left alone; only Game Scripting Variables are touched. validate.py's `flag-records` check keeps the form
out. A rerun is a no-op.

    python tools/build_flags_record.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild

BROKEN = re.compile(
    r"(Modification is permanent=)1(\r\n[ \t]*Character to modify=[^\r\n]*\r\n"
    r"(?:(?!Expression Context=)(?!CAddCharacterModifierToCharacterAction).)*?"
    r"Allow Accumulation=0\r\n[ \t]*Derived character attribute to modify=Derived Character Attributes/Game Scripting Variables/)",
    re.S)


def broken_sets(text):
    return [m for m in BROKEN.finditer(text)]


def main():
    done = []
    for p in sorted(lhbuild.FX.rglob("*")):
        if p.suffix.lower() not in (".can", ".dialogtree", ".zax"):
            continue
        rel = p.relative_to(lhbuild.FX).as_posix()
        t = lhbuild.read(rel)
        new, n = BROKEN.subn(r"\g<1>0\g<2>", t)
        if n:
            assert new.count("\r\n") == t.count("\r\n")
            p.write_bytes(new.encode("latin-1"))
            done.append((rel, n))
    for rel, n in done:
        print("  %d  %s" % (n, rel))
    print("flags record:", sum(n for _, n in done), "sets in", len(done), "files")


if __name__ == "__main__":
    main()
