"""End slides for the crypt roads that had none, and a knights' step for the war the player tipped their way.

Before this, the crypt's end slide came only from `Fixt Crypt Line Broken` (1 to 5: the horde roads). Every other road
ended at the Plateau. Now, in the crypt step's "line never broken" branch:

    the Deadcaller destroyed (Fixt Bonecaller Destroyed)  -> `900 order crypt church` for an Inquisitor, else `destroyed`
    the hill kept (Fixt The Hill Is Quiet)               -> `kept freed` if the wish freed the knights, else `kept`
    him freed (Fixt Deadcaller Unbound, new)             -> `unbound`

and a new series step straight after it, with a Templar on the stage, when none of those and the line never broke:

    the wish freed the knights (Release the Doomed Knights completed) -> `knights freed forward/ruin/still` by the tide
    the tide 1 or more (the quest log's "stands forward")             -> `knights held`

`Release the Doomed Knights` completes only in the Efreeti's node 100, which every freeing wish goes through (the
Saladin debt and the true wish included). The spear is always taken in any ending (its pickup completes the crypt quest
and lights both exit portals; Montaillou burns only through them), so `kept` may say so.

`Fixt Deadcaller Unbound` is set by the stand-down reply, "Then go to war.", in the old tree; the split carries it to
The Bonecaller. The tree reaches every save; the siege map an ending not yet reached.

Run after build_captains_fallen_072.py; then build_epilogue_stage.py (its FIGURES gain `900 order knights`) and
build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_crypt_roads_slides_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

SIEGE = "Levels/8 Alamut/END GAME Siege Map.zax"
SLIDES = "Resources/Levels/8 Alamut/Dialog/Fixt Ending Slides.DialogTree"
VARS = "Derived Character Attributes/Game Scripting Variables/"
VARDIR = "Resources/" + VARS
LINE = VARS + "Fixt Crypt Line Broken"
DESTROYED, QUIET, TIDE = VARS + "Fixt Bonecaller Destroyed", VARS + "Fixt The Hill Is Quiet", VARS + "Crypt War Tide"
UNBOUND_NAME = "Fixt Deadcaller Unbound"
UNBOUND = VARS + UNBOUND_NAME
RELEASE = "Levels/4 Crypt/Quests/Release the Doomed Knights from their torment"
TEMPLATE_SLIDE = "900 order crypt force"
RELAY_ELSE = ("CDelayAction" + CR + "{" + CR + "Next Action=CTriggerRelayAction" + CR + "{" + CR +
              "Relay Name=Fixt order epilogue relay" + CR + "}" + CR + "Delay=0.1" + CR + "Plus or Minus=0" + CR +
              "Forget Trigger=0" + CR + "}" + CR)

SLIDE_TEXT = {
    "900 order crypt destroyed":
        "On the Doomed Plateau you destroyed the Deadcaller. Whatever he had been to the horde, nothing took his place. "
        "It went on climbing for a while out of habit, and then, one season, nobody could say which, it stopped.",
    "900 order crypt church":
        "On the Doomed Plateau you destroyed the Deadcaller in the Holy Office's name. The Office filed him as a necromancer, "
        "burned, though there was nothing left to burn. Whatever he had been to the horde, nothing took his place. The "
        "file was closed as a victory, and nobody went back to check.",
    "900 order crypt kept":
        "On the Doomed Plateau you changed one word in a two-hundred-year-old order, and the Deadcaller kept his hill instead "
        "of taking a spear. Nothing climbed after that, and nothing held. He had let the spear go. You went through the "
        "knights' door and took it anyway, and he never came to ask for it back. The dead still keep the hill. Nobody has "
        "told them to do anything else.",
    "900 order crypt kept freed":
        "On the Doomed Plateau you changed one word in a two-hundred-year-old order, and the Deadcaller kept his hill instead "
        "of taking a spear. Nothing climbed after that, and nothing held. He had let the spear go. You went through the "
        "knights' door and took it anyway, and he never came to ask for it back. Then you spent your one wish on the "
        "knights, and they went out on a hill where nothing was climbing towards them any more. The Deadcaller kept it "
        "after that with nobody to keep it from.",
    "900 order crypt unbound":
        "On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years, and he turned "
        "on the horde he had raised. He had raised every one of them, and he knew where the joints were. The knights held "
        "their door that season with something on the hill fighting beside them, and never asked what it was.",
    "900 order knights freed forward":
        "On the Doomed Plateau you spent your one wish on the knights, and two hundred years of holding a door ended between "
        "one step and the next. They went out from a line that was moving forward. No chapter roll records who made the wish.",
    "900 order knights freed ruin":
        "On the Doomed Plateau you spent your one wish on the knights, and two hundred years of holding a door ended between "
        "one step and the next. What they left behind was a crypt you had made worse, and the dead had it to themselves. No "
        "chapter roll records who made the wish.",
    "900 order knights freed still":
        "On the Doomed Plateau you spent your one wish on the knights, and two hundred years of holding a door ended between "
        "one step and the next. The horde in the galleries had nothing left to push against. No chapter roll records who "
        "made the wish.",
    "900 order knights held":
        "On the Doomed Plateau the knights' line stood forward of where it had stood for two hundred years when you left it. "
        "You had turned the war their way. It did not end anything: the knights were still dead, and still holding. But the "
        "knight at the fire who kept the count started, for the first time, to count forward.",
}

STAND_DOWN_REPLY = "Reply Text=Then go to war."
UNBOUND_MOD = B("CAddCharacterModifierToCharacterAction", [
    ("Modifier Description", "The Deadcaller unbound"), ("Modification is permanent", "1"), ("Character to modify", "Player#1-9#"),
    ("Modifiers", [("Modifier", ("CCharacterModifierDerivedAttribute", [
        ("Modification Amount", ("CConstant", [("Constant Value", "1")])), ("Modification amount is a percent", "0"),
        ("Allow Accumulation", "1"), ("Derived character attribute to modify", UNBOUND)]))]),
    ("OPTIONAL Duration", ""), ("Expression Context", "$Instigator")])


def flat(block):
    return "".join(l.lstrip("\t") + CR for l in block.split(CR) if l.strip())


# ---------------------------------------------------------------- expressions
def compare(cls, attr, value):
    return (cls, [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", attr)])), ("Operator", ""),
                  ("Operand2", ("CConstant", [("Constant Value", str(value))]))])


def if_expr(expr, then, els):
    """CIfExpressionAction with raw Then/Else text (either a block or the relay)."""
    return ("CIfExpressionAction" + CR + "{" + CR + "If Expression=" + B(*expr) + "Character to get attributes from=Player1" + CR +
            "Then=" + then + "Else=" + els + "}" + CR)


def above(attr, then, els, n=0):
    return if_expr(compare("CIsGreaterThan", attr, n), then, els)


def below(attr, then, els, n=0):
    return if_expr(compare("CIsLessThan", attr, n), then, els)


def inquisitor(then, els):
    return if_expr(("CUseCannedExpressionExpression", [("Canned Expression", "Dialog/Requirements/Faction/Inquisitor IS")]), then, els)


def freed(then, els):
    return ("CIfAction" + CR + "{" + CR + "If=" + B("CIsQuestCompletedAction", [("Quest", RELEASE)]) + "Then=" + then +
            "Else=" + els + "Return failure if the If failes=0" + CR + "}" + CR)


def show(nid):
    return B("CDisplayDialogTreeAction", [("Dialog Tree File", "Levels/8 Alamut/Dialog/Fixt Ending Slides"), ("Node ID", nid),
                                          ("Speaker", "Fake Talker for NIS"), ("Player Being Spoken To", "Player1")])


def deadcaller_roads():
    """The crypt step's "line never broken" branch."""
    return above(DESTROYED, inquisitor(show("900 order crypt church"), show("900 order crypt destroyed")),
                 above(QUIET, freed(show("900 order crypt kept freed"), show("900 order crypt kept")),
                       above(UNBOUND, show("900 order crypt unbound"), RELAY_ELSE)))


def knights_step():
    """A step of its own, so the stage shows a Templar: only when the line never broke and no Deadcaller road had a slide."""
    knights = freed(above(TIDE, show("900 order knights freed forward"),
                          below(TIDE, show("900 order knights freed ruin"), show("900 order knights freed still"))),
                    above(TIDE, show("900 order knights held"), RELAY_ELSE))
    return above(LINE, RELAY_ELSE, above(DESTROYED, RELAY_ELSE, above(QUIET, RELAY_ELSE, above(UNBOUND, RELAY_ELSE, knights))))


# ---------------------------------------------------------------- the siege map
def build_siege():
    z = lhbuild.read(SIEGE)
    if "Node ID=900 order knights held" + CR in z:
        return 0
    m = re.search(r"Action=(CIfExpressionAction\r\n\t*\{\r\n\t*If Expression=CIsEqualTo\r\n\t*\{\r\n\t*Operand1="
                  r"CVariableDerivedCharacterAttribute\r\n\t*\{\r\n\t*Character Attribute=" + re.escape(LINE) + r"\r\n)", z)
    k = m.start(1)
    e = balanced(z, k)
    e = z.index(CR, e) + len(CR)
    step = flat(z[k:e])
    old = "Node ID=900 order crypt master" + CR + "Speaker=Fake Talker for NIS" + CR + "Player Being Spoken To=Player1" + CR + "}" + CR + "Else=" + RELAY_ELSE
    assert step.count(old) == 1, "the crypt step's last Else"
    step = step.replace(old, old[:-len(RELAY_ELSE)] + deadcaller_roads())
    new = step + "Action=" + knights_step()
    # the series' item count
    s = z.rfind("Action=CSeriesAction", 0, k)
    c = z.index("Item Count=", s)
    ce = z.index(CR, c)
    n = int(z[c + len("Item Count="):ce])
    z = z[:c] + "Item Count=" + str(n + 1) + z[ce:k] + new + z[e:]
    lhbuild.write_map(SIEGE, z)
    return 1


# ---------------------------------------------------------------- the slides
def build_slides():
    t = lhbuild.read(SLIDES)
    a, e = tr.span(t, TEMPLATE_SLIDE)
    blk = t[a:e]
    assert blk.count("Text=") == 1 or blk.count(CR + "Text=") == 1
    added = 0
    for nid, text in SLIDE_TEXT.items():
        if CR + "Node ID=" + nid + CR in t:
            continue
        new = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + text, blk.replace("Node ID=" + TEMPLATE_SLIDE, "Node ID=" + nid), count=1)
        a2, e2 = tr.span(t, TEMPLATE_SLIDE)
        t = t[:e2] + bc.DASH + CR + new + t[e2:]
        added += 1
    if added:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / SLIDES).write_bytes(t.encode("latin-1"))
    return added


# ---------------------------------------------------------------- the variable and its setter
def build_var():
    p = VARDIR + UNBOUND_NAME + ".DerivedCharacterAttribute"
    if (lhbuild.FX / p).exists():
        return 0
    t = lhbuild.read(VARDIR + "Fixt The Hill Is Quiet.DerivedCharacterAttribute")
    t = t.replace("Fixt The Hill Is Quiet", UNBOUND_NAME)
    t = t.replace("\tDescription=" + CR, "\tDescription=1 once the player cut the Deadcaller's order (stand down, node 20); read by the end slides." + CR)
    assert t.count(UNBOUND_NAME) == 2 and "read by the end slides" in t
    (lhbuild.FX / p).write_bytes(t.encode("latin-1"))
    return 1


def build_tree():
    t = lhbuild.read(tr.TREE)
    a, e = tr.span(t, "20 stands down")
    blk = t[a:e]
    if UNBOUND in blk or CR + "Node ID=20c peer" + CR in t:   # build_deadcaller_seizes_072.py moved the reply to 20c
        return 0
    assert blk.count(STAND_DOWN_REPLY + CR) == 1
    k = blk.index(STAND_DOWN_REPLY)
    c = blk.index("Item Count=6" + CR, k)
    anchor = "Target Name=Fixt Bonecaller has turned" + CR + "Play Activate Sound=0" + CR + "Delay Between Activations=0" + CR + "Warp Behavior=" + CR + "}" + CR
    assert blk.count(anchor) == 1
    blk = blk[:c] + "Item Count=7" + blk[c + len("Item Count=6"):]
    blk = blk.replace(anchor, anchor + "Action=" + UNBOUND_MOD)
    t = t[:a] + blk + t[e:]
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


def main():
    print("var:", build_var(), "| slides:", build_slides(), "| siege:", build_siege(), "| tree:", end=" ")
    n = build_tree()
    print(n)
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py, then build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
