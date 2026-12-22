"""Nine Fixt replies gated on a stat or skill minimum showed no icon.

validate.py's new `skill-icons` check (after the crypt captains shipped their Charisma, Speech and Tribal replies bare in
0.99.68) found nine more in four dialogues. Vanilla marks such checks: the Speech icon on Speech minimums, the Attribute
icon on attribute minimums. Each reply gets the icon vanilla would give it. Text only, so every save. Rerun is a no-op.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR

D = "Resources/Levels/"
FIXES = [  # (tree, reply text start, icon, copies)
    (D + "3 Montaillou/Dialog/Fixt Hamlet Raid.DialogTree", "Your hold on them is thin.", "Speach Skill Icon", 2),
    (D + "3 Montaillou/Dialog/Shapeshifting Daeva.DialogTree", "Nanghaithya. A demon in a Barcelona cell", "Speach Skill Icon", 3),
    (D + "4 Crypt/Dialog/UndeadTemplar.DialogTree", "<Lie> They took me for one of their own.", "Speach Skill Icon", 1),
    (D + "Sewers/Dialog/Warning Troll.DialogTree", "<Meet his eye, and do not be the first", "Attribute Icon", 1),
    (D + "Sewers/Dialog/Warning Troll.DialogTree", "<Look at how they are lying", "Attribute Icon", 1),
    (D + "Sewers/Dialog/Warning Troll.DialogTree", "<Wererats and thieves. In the same party.", "Attribute Icon", 1),
]


def reply_end(t, k):
    """End of the reply whose Reply Text line starts at k: the blank line or node separator after it, or the tree's end."""
    ends = [e for e in (t.find(CR + CR, k), t.find(CR + "-----", k)) if e >= 0]
    return min(ends) + len(CR) if ends else t.rindex("}" + CR)


def fix(t, start, icon, copies):
    key = CR + "Reply Text=" + start
    assert t.count(key) == copies, (start, t.count(key))
    done, k = 0, 0
    while True:
        k = t.find(key, k)
        if k < 0:
            return t, done
        k += len(CR)
        e = reply_end(t, k)
        if "\nIcon=" in t[k:e]:
            continue
        d = t.find(CR + "Is Default Reply=", k, e)
        at = d + len(CR) if d >= 0 else e
        t = t[:at] + "Icon=" + icon + CR + t[at:]
        done += 1


def main():
    changed = 0
    for tree in dict.fromkeys(f[0] for f in FIXES):
        t = lhbuild.read(tree)
        n = 0
        for _, start, icon, copies in (f for f in FIXES if f[0] == tree):
            t, d = fix(t, start, icon, copies)
            n += d
        if n:
            assert t.count("\n") == t.count(CR)
            (lhbuild.FX / tree).write_bytes(t.encode("latin-1"))
            changed += n
            print("%s: %d icon(s)" % (tree.rsplit("/", 1)[1], n))
    print("skill icons:", changed, "added")


if __name__ == "__main__":
    main()
