"""The shapeshifter's escape line plays when it escapes, not when it dies. Reported on 0.99.53: "i killed the shapeshifter
and he had a long dialog where he called me an apertif - is this meant for his final defeat?"

0.21 (docs/releases.md, "`3 Undefeated` is the Montaillou escape, and nothing fired it") appended `3 Undefeated` --
*"this exertion has left me ravenous... You are, in fact, an excellent and unusual aperitif. Adieu."* -- to the hamlet's
`shapeshifter deactivator`, reading that relay as the creature breaking off. It is the clean-up: it deletes the Toulouse
copies on `Titan Village`, and it has two callers, the true form's own `Destroyed Script Action`
(`Character Templates/Shapeshifting Daeva/Shapeshifting Daeva.can`) and `speech victory`. So every kill ended on the
creature saying goodbye. 0.21's search for callers read maps and trees, not cans.

The balloon leaves the deactivator (Item Count 7 to 6) and opens `speech victory` (17 to 18), the one ending where it
does leave -- `2000 using speech 3`, *"we will wait another day to find out"*. Anchored on `True Form`, since `$trigger`
resolves to nothing in a relay a reply fires.

A hamlet map edit: only a hamlet not yet entered. A rerun is a no-op.

    python tools/build_shapeshifter_farewell.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_shrine_repairs import register

HAMLET = "Levels/3 Montaillou/01 Hamlet Exterior.zax"
TREE = "Levels/3 Montaillou/Dialog/Shapeshifting Daeva"
NODE = "3 Undefeated"


def part_span(z, name):
    m = re.search(r"\n\t*Name=" + re.escape(name) + r"\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    return k, lhbuild.balanced(z, k)


def main():
    z = lhbuild.read(HAMLET)
    s, e = part_span(z, "shapeshifter deactivator")
    part = z[s:e]
    if "Node ID=" + NODE + CR not in part:
        print("shapeshifter farewell: []")
        return
    m = re.search(r"Item Count=7\r\n(\t*)Action=CDisplayDialogBalloonAction\r\n", part)
    assert m, "deactivator shape"
    b = m.end() - len("CDisplayDialogBalloonAction" + CR)
    be = lhbuild.balanced(part, b)
    assert "Node ID=" + NODE + CR in part[b:be] and part[be:be + 2] == CR
    after = part[be + 2:]
    lead = re.match(r"\t*", after).group(0)
    part = part[:m.start()] + "Item Count=6" + CR + m.group(1) + after[len(lead):]
    z = z[:s] + part + z[e:]
    assert "Node ID=" + NODE + CR not in z[s:s + len(part)]

    s, e = part_span(z, "speech victory")
    part = z[s:e]
    m = re.search(r"Item Count=17\r\n(\t*)Action=CTriggerRelayAction\r\n", part)
    assert m, "speech victory shape"
    say = B("CDisplayDialogBalloonAction", [("Dialog Tree File", TREE), ("Node ID", NODE), ("Name of Position", "True Form"),
                                           ("Position Offset", "0.000000,-70.000000"), ("After Action", ""), ("Include In Log", "1")])
    part = part[:m.start()] + "Item Count=18" + CR + m.group(1) + "Action=" + say + part[m.start() + len("Item Count=17" + CR):]
    z = z[:s] + part + z[e:]
    assert z.count("Node ID=" + NODE + CR) == 1
    lhbuild.write_map(HAMLET, z)
    register([HAMLET])
    print("shapeshifter farewell:", [HAMLET])


if __name__ == "__main__":
    main()
