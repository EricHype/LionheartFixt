"""The end-slide stage's figures stand in Idle, not GRANNY MODEL.

The stage (`8 Alamut/Fixt Epilogue Stage`, build_epilogue_stage.py) spawns each slide's figure with
`Remove Default AIs=1`, so nothing on the figure ever sets its animation: it keeps the `Cur Sequence` its can was saved
with. Every figure's can says `Idle` except two, saved as `Snapshot`, a sequence neither model has:

  * Brother Pau (`2 Montserrat/.../Brother Pau.can`, the Inquisition monk model), the cult slide;
  * Cervantes (`1 Barcelona/.../Temple District/Cervantes.can`), his friend slide.

Both stood on the stage as the purple GRANNY MODEL placeholder (bot, 2026-12-30: the cult slide in every cyslides pass
and in cyendings). Now `Idle`, which both models have. Every other spawn of these cans keeps its AI, which sets the
animation at once, so nothing else changes. build_epilogue_stage.py now refuses a figure whose can does not start
in Idle. A rerun is a no-op.

    python tools/build_stage_figure_idle_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR

CANS = ["Resources/Levels/2 Montserrat/Character Templates/Brother Pau.can",
        "Resources/Levels/1 Barcelona/Character Templates/Temple District/Cervantes.can"]
OLD = CR + "\t\tCur Sequence=Snapshot" + CR
NEW = CR + "\t\tCur Sequence=Idle" + CR


def build():
    done = 0
    for rel in CANS:
        t = lhbuild.read(rel)
        if OLD not in t and t.count(NEW) == 1:
            continue
        assert t.count(OLD) == 1, "%s: expected one top-level Cur Sequence=Snapshot" % rel
        (lhbuild.FX / rel).write_bytes(t.replace(OLD, NEW, 1).encode("latin-1"))
        done += 1
    return done


def main():
    print("stage figures set to Idle:", build())


if __name__ == "__main__":
    main()
