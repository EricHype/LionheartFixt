"""Inquisition guards and Cathedral knights pay XP for what they are. Asked, fighting them after Raphael's fight: "they are
quite difficult for their XP payout. Do they match up with other creatures?"

Both are vanilla figures for men nobody was meant to fight (the guards arrested, the knights never turned):

| can | HP | AC | skill | XP | now |
|---|---|---|---|---|---|
| Inquisition Guard Generic | 60 | 75 | two-handed 75 | 18 | 85, a Greater Skeleton's 86 (55-105 HP, 125-165 AC) |
| Cathedral knight Guard | 150 | 180 | one-handed 80 | 36 | 180, above a Soul Reaver's 136 for half again its HP |

The kill pays `Get XP Frome=$Trigger`, which reads the can's `Experience Points` (Dynamic Properties); that one field moves.
A can reaches creatures spawned after installing. A rerun is a no-op.

    python tools/build_guard_xp.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

TD = "Resources/Levels/1 Barcelona/Character Templates/Temple District/"
XP = {TD + "Inquisition Guard Generic.can": (18, 85), TD + "Cathedral knight Guard.can": (36, 180)}


def main():
    done = []
    for rel, (old, new) in XP.items():
        t = lhbuild.read(rel)
        i = t.index("Dynamic Properties=")
        j = t.index("}", i)
        block = t[i:j]
        want = "\t\t\tExperience Points=%d" % new + CR
        if want in block:
            continue
        have = "\t\t\tExperience Points=%d" % old + CR
        assert block.count(have) == 1, (rel, block)
        t = t[:i] + block.replace(have, want) + t[j:]
        (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
        done.append(rel)
    if done:
        register(done)
    print("guard xp:", done)


if __name__ == "__main__":
    main()
