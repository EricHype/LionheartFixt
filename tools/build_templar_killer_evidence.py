"""The Templars know an Esteban killer by more than one variable. Found by the Gate 2 audit (X8c).

0.99.39 (`build_templar_killer_refused.py`) refuses initiation to the Templar Killer title, or to `Esteban Dead` with the
goblin contract ever taken. The maintainer's save killed Esteban for the goblin patrol and was paid (his corpse is in the
Crossroads, `Seek out Guard Esteban` failed, `Kill Guard Esteban for the Goblin Patrol` completed) yet holds neither the
title nor `Esteban Dead`, so Javier would still have knighted him. The payout reply's action stood after its icon, which
`build_patrol_payout_order.py` corrects for saves from now on; this reaches a save already past it.

The contract half of the gate (`CONTRACT_KILL`, 32 replies in Javier's tree and 11 in Auric's) now also passes on the
contract taken with `Seek out Guard Esteban` failed, which only Esteban's death fails, or on the contract completed, which
only his death pays. The title half is unchanged.

Dialogue only, so every save. A rerun is a no-op.

    python tools/build_templar_killer_evidence.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_shrine_repairs import register
import build_templar_killer_refused as k

SEEK = "Levels/1 Barcelona/Quests/Temple District/Knights Templar Initiation/Seek out Guard Esteban"
TREES = ["Resources/Levels/1 Barcelona/Dialog/Temple District/LordJavier.DialogTree",
         "Resources/Levels/1 Barcelona/Dialog/Temple District/SirAuric.DialogTree"]


def cor(a, b):
    return "COR" + CR + "{" + CR + "Operand1=" + a + "Operator=" + CR + "Operand2=" + b + "}" + CR


def act(cls, quest):
    return B("CActionExpression", [("Action", (cls, [("Quest", quest)]))])


def wider():
    took = act("CWasQuestEverActivatedAction", k.CONTRACT)
    seek_failed = k.cand(took, act("CIsQuestFailedAction", SEEK))
    paid = act("CIsQuestCompletedAction", k.CONTRACT)
    return cor(k.CONTRACT_KILL, cor(seek_failed, paid))


def main():
    new = wider()
    done = []
    for rel in TREES:
        t = lhbuild.read(rel)
        if SEEK + CR in t and "CIsQuestFailedAction" in t and new in t:
            continue
        n = t.count(k.CONTRACT_KILL)
        assert n > 0 and new not in t, (rel, n)
        t = t.replace(k.CONTRACT_KILL, new)
        assert t.count(CR) == t.count(chr(10))
        (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
        done.append(rel)
        print("  ", rel.split("/")[-1], n, "gates widened")
    if done:
        register(done)
    print("templar killer evidence:", done)


if __name__ == "__main__":
    main()
