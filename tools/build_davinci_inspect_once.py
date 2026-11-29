"""Leonardo hears about his ring once. Reported: "I can continue to tell leonardo 'your ring is on the shaft' repeatedly".

0.57.8 gave his workshop greetings (`300 Enter Workshop`, `3 Return Dialogue Workshop`) *"Your ring is on the shaft. I leaned
on it, as instructed."*, to `907 Fixt he inspects the work`, gated only on the gears quest being completed, which stays true.
Nothing marked it said. Saying it now sets `Fixt DaVinci Inspected`, and both copies need it unset. No reward rides on it,
so nothing is lost on a save that has already said it more than once.

0.99.50 set the flag on 907's exit reply instead, and the user could still say it again: leaving his answer by Escape or by
clicking away never takes that reply. The flag now rides on the ring line itself, so saying it is what marks it said.

Dialogue and a new variable, so every save. A rerun is a no-op.

    python tools/build_davinci_inspect_once.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH
from build_shrine_repairs import register
from build_sahar_road_north import var_is, set_var, cand

TREE = "Resources/Levels/1 Barcelona/Dialog/Gate District/DaVinciBarcelona.DialogTree"
VARS = "Resources/Derived Character Attributes/Game Scripting Variables/"
DONE = "Fixt DaVinci Inspected"
GEARS = "Levels/1 Barcelona/Quests/Gate District/Create Mechanical Gears for DaVinci's Siege Tank"
OLD_GATE = ("Custom Requirement=CActionExpression" + CR + "{" + CR + "Action=CIsQuestCompletedAction" + CR + "{" + CR +
            "Quest=" + GEARS + CR + "}" + CR + "}" + CR + "Reply Text=Your ring is on the shaft. I leaned on it, as instructed." + CR)
GOTO = "Go to node ID=907 Fixt he inspects the work" + CR


def main():
    done = []
    rel = VARS + DONE + ".DerivedCharacterAttribute"
    if not (lhbuild.FX / rel).exists():
        v = lhbuild.read(VARS + "Esteban Dead.DerivedCharacterAttribute").replace("Esteban Dead", DONE)
        v = v.replace("Description=" + CR, "Description=1 means Leonardo has heard that his ring is seated on the shaft." + CR)
        (lhbuild.FX / rel).write_bytes(v.encode("latin-1"))
        done.append(rel)
    t = lhbuild.read(TREE)
    if DONE not in t:
        assert t.count(OLD_GATE) == 2, t.count(OLD_GATE)
        quest = B("CActionExpression", [("Action", ("CIsQuestCompletedAction", [("Quest", GEARS)]))])
        assert t.count(OLD_GATE + GOTO) == 2
        new_gate = ("Custom Requirement=" + cand(quest, var_is(DONE, "0")) +
                    "Reply Text=Your ring is on the shaft. I leaned on it, as instructed." + CR + GOTO +
                    "Custom Action=" + B(*set_var(DONE)))
        t = t.replace(OLD_GATE + GOTO, new_gate)
        assert not re.search(r"Custom Action=\S+\r\nCustom Action=", t)
        assert t.count(CR) == t.count(chr(10))
        (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
        done.append(TREE)
    if done:
        register(done)
    print("davinci inspect once:", done)


if __name__ == "__main__":
    main()
