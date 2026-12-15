"""The crypt's war tide, shown. 0.99.65.

Two gaps, from reading how the tide reaches the player:

1. **The Plateau showed one change each way.** The line holds at +1 and slips at -1, each once. A tide that slipped and
   then climbed back never showed on the Plateau again. Now a third event, **the line recovers**, fires once when the
   tide is +1 or more after a slip: the dead that came up behind the line fall, three relief knight groups come up (clones
   of the reserve's generators, since a one-shot generator that already spawned cannot spawn again), and a line prints.
   It runs first in each of the Plateau's eleven tide checks and marks the line held, so a hold and a recovery never
   both fire on one tide. It does not fire for a player sworn to the Bonecaller: those dead are on the player's side.
   The kill is CPainAction, the slip's own, so the dead drop no XP and no loot.

2. **Nothing showed the tide between events.** Every write to `Crypt War Tide` (thirteen: four corridor levers, five on
   the Plateau, three Bonecaller replies, the order's word) now runs `Fixt Crypt Tide Report` half a second later. The
   can prints where the line stands and sets a journal entry, **The Doomed Line**, under the crypt's quest: three states,
   forward, where it was, giving ground. It reads the tide off Player1, as 84 vanilla expressions do, so it works from a
   death script or a relay where $Instigator is not the player. It leaves a finished entry alone.

The entry is finished when the knights are freed (the Efreeti's `100 save inga`) and when the line breaks (0.99.64's
five outcome branches), each only if it was ever opened.

Map changes need a save that has not entered the map in question: the four Misc Crypts and the Plateau. The dialogue
changes reach any save. Run after build_crypt_front, build_crypt_factions and build_crypt_master. A rerun is a no-op.

    python tools/build_crypt_tide.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi, activate, relay, exists, if_action, delay, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, UT, TIDE, BREACH, RESERVE, TREE, name_of, rename_part, set_active, not_, say

REPORT = "Common Objects and Scripts/Fixt Crypt Tide Report"
QUEST = "Levels/4 Crypt/Quests/Fixt The Doomed Line"
PARENT = "Levels/4 Crypt/Quests/Release the Doomed Knights from their torment"
STATES = [  # id, journal text, combat line
    ("FXTIDE01", "The knights' line on the Doomed Plateau stands forward of where it has stood for two hundred years. The garrison "
                 "commander will know what changed.",
     "The knights' line stands forward of where it was."),
    ("FXTIDE02", "The knights' line on the Doomed Plateau stands where it has always stood: the dead push, the knights hold, and "
                 "nothing changes. What the crypt's corridors let through decides which way it moves.",
     "The knights' line stands where it has always stood."),
    ("FXTIDE03", "The knights' line on the Doomed Plateau is giving ground to the dead.",
     "The knights' line is giving ground."),
]
MISC = ["Levels/4 Crypt/3 Misc Crypt 1.zax", "Levels/4 Crypt/4 Misc Crypt 2.zax", "Levels/4 Crypt/5 Misc Crypt 3.zax",
        "Levels/4 Crypt/6 Misc Crypt 4.zax"]
EFREETI = "Resources/Levels/4 Crypt/Dialog/Efreeti.DialogTree"
RECOVERED = "Fixt line recovered"
RECOVERS = "Fixt the line recovers"
SWORN_CK = "Fixt sworn to the Bonecaller"
BROKEN = "Fixt the line broken"
# the tide write as every mover makes it: permanent, accumulating, on the tide
WRITE = re.compile(r"CAddCharacterModifierToCharacterAction\r\n\t*\{\r\n\t*Modifier Description=[^\r]*\r\n\t*Modification is permanent=1\r\n"
                   r"(?:(?!CAddCharacterModifierToCharacterAction).)*?Derived character attribute to modify=" + re.escape(TIDE) + r"\r\n", re.S)


def flat(action):
    return B(*action).rstrip(CR)


def tide_at(cmp, value):
    return ("CExpressionAction", [("Expression", (cmp, [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", TIDE)])),
                                                         ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", value)]))])),
                                  ("Character to get attributes from", "Player1")])


def call_report():
    return delay("0.5", ("CUseCannedActionAction", [("Canned Object", REPORT)]))


def finish_quest():
    return if_action(("CWasQuestEverActivatedAction", [("Quest", QUEST)]),
                     if_action(not_(("CIsQuestCompletedAction", [("Quest", QUEST)])), ("CSetQuestSatusToCompletedAction", [("Quest", QUEST)])))


def wrap(t, s, extra):
    """The block whose class name starts at s, replaced by a CMultipleActionsAction running it, then `extra`. Works in any
    slot (an array item, Then=, Custom Action=), since the slot's value is still one action."""
    e = balanced(t, s)
    block = t[s:e]
    m = "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR + "Action=" + block + CR + \
        "Action=" + flat(extra) + CR + "}" + CR + "}"
    return t[:s] + m + t[e:]


def wrap_writes(t):
    starts = [m.start() for m in WRITE.finditer(t)]
    for s in reversed(starts):
        t = wrap(t, s, call_report())
    return t, len(starts)


# ---------------------------------------------------------------- the can and the quest
def build_report():
    done = 0
    rel = "Resources/" + REPORT + ".can"
    if not (lhbuild.FX / rel).exists():
        show = [multi([say(line), ("CActivateQuestStateAction", [("Quest", QUEST), ("State", sid)])]) for sid, _, line in STATES]
        act = if_action(not_(("CIsQuestCompletedAction", [("Quest", QUEST)])),
                        if_action(tide_at("CIsGreaterThanOrEqual", "1"), show[0],
                                  if_action(tide_at("CIsLessThanOrEqual", "-1"), show[2], show[1])))
        lhbuild.write_map(rel, "CCannedObject" + CR + "{" + CR + "Object=" + B(*act) + "Use=Shared Global Instance" + CR + "}" + CR)
        register([rel])
        done += 1
    rel = "Resources/" + QUEST + ".Quest.txt"
    if not (lhbuild.FX / rel).exists():
        q = "CQuestDefinition" + CR + "{" + CR + "\tName=The Doomed Line" + CR + "\tStates=Array" + CR + "\t{" + CR + \
            "\t\tItem Count=" + str(len(STATES)) + CR
        for sid, text, _ in STATES:
            q += "\t\tState=CQuestStateDefinition" + CR + "\t\t{" + CR + "\t\t\tText=" + text + CR + "\t\t\tID=" + sid + CR + "\t\t}" + CR
        q += "\t}" + CR + "\tSub-Quest of=" + PARENT + CR + "}" + CR
        (lhbuild.FX / rel).parent.mkdir(parents=True, exist_ok=True)
        (lhbuild.FX / rel).write_bytes(q.encode("latin-1"))
        register([rel])
        done += 1
    return done


# ---------------------------------------------------------------- the maps
def build_misc():
    done = 0
    for rel in MISC:
        t = lhbuild.read(rel)
        if REPORT in t:
            continue
        t, n = wrap_writes(t)
        assert n == 1, (rel, n)
        lhbuild.write_map(rel, t)
        register([rel])
        done += 1
    return done


def recover_clause():
    return if_action(tide_at("CIsGreaterThanOrEqual", "1"),
                     if_action(exists("Fixt line slipped"),
                               if_action(not_(exists(RECOVERED)), if_action(not_(exists(SWORN_CK)), relay(RECOVERS)))))


def build_plateau():
    t = lhbuild.read(MAP)
    if RECOVERS in t:
        return 0
    # 1. every tide write runs the report
    t, n = wrap_writes(t)
    assert n == 5, n
    # 2. the line broken finishes the entry
    acts = [m.start() for m in re.finditer(r"CActivateAction\r\n\t*\{\r\n\t*Target Name=" + re.escape(BROKEN) + r"\r\n", t)]
    assert len(acts) == 5, len(acts)   # both bound, mixed (twice in the branching), by force, instrument
    for s in reversed(acts):
        t = wrap(t, s, finish_quest())
    # 3. the recovery runs first in each tide check: the hold/slip pair's Item Count=2 becomes 3
    holds = [m.start() for m in re.finditer(r"Relay Name=Fixt the line holds\r\n", t)]
    assert len(holds) == 11, len(holds)
    for p in reversed(holds):
        k = t.rindex("Item Count=2\r\n", 0, p)
        between = t[k:p]
        assert between.count("Crypt War Tide") == 1 and "CIsGreaterThanOrEqual" in between and "Fixt line held" in between, between[:400]
        e = k + len("Item Count=2\r\n")
        t = t[:k] + "Item Count=3" + CR + "Action=" + flat(recover_clause()) + CR + t[e:]
    # 4. the relief knights and the recovery relay
    reserve = [x for x in parts(t) if name_of(x).startswith("Fixt reserve knights ")]
    assert len(reserve) == 3, [name_of(x) for x in reserve]
    relief = []
    for x in reserve:
        n = name_of(x).rsplit(" ", 1)[1]
        relief.append(set_active(rename_part(x, "Fixt relief knights " + n), "0").replace("\t\tLevel Part=", "Level Part=", 1) + CR)
    hold = [x for x in parts(t) if name_of(x) == "Fixt the line holds"][0]
    hx = int(re.search(r"(?m)^\t\t\tPosition X=(-?\d+)", hold).group(1))
    hy = int(re.search(r"(?m)^\t\t\tPosition Y=(-?\d+)", hold).group(1))
    pain = ("CPainAction", [("Hit Points", "99999"), ("Damage Type", "Unavoidable"), ("Sound", "!None.wav"), ("Target", BREACH)])
    rec = multi([activate(RECOVERED), activate("Fixt line held"), pain] + [activate("Fixt relief knights " + str(i)) for i in (1, 2, 3)] +
                [say("Knights come back down the galleries behind the line and cut down the dead that came up through them. The line "
                     "steadies.")])
    new = [lhbuild.checker(RECOVERED, hx + 140, hy - 40), lhbuild.relay_part(RECOVERS, rec, hx + 40, hy)] + relief
    t = lhbuild.add_parts(t, new)
    lhbuild.write_map(MAP, t)
    register([MAP])
    return 1


# ---------------------------------------------------------------- the trees
def build_trees():
    done = 0
    for rel, expect in ((TREE, 3), (UT, 1)):
        t = lhbuild.read(rel)
        if REPORT in t:
            continue
        t, n = wrap_writes(t)
        assert n == expect, (rel, n)
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
        register([rel])
        done += 1
    t = lhbuild.read(EFREETI)
    if QUEST not in t:
        i = t.index("Node ID=100 save inga" + CR)
        k = t.index("Custom Action=CMultipleActionsAction", i)
        m = re.compile(r"Item Count=(\d+)\r\n").search(t, k)
        assert m.group(1) == "6", m.group(1)
        t = t[:m.start()] + "Item Count=7" + CR + "Action=" + flat(finish_quest()) + CR + t[m.end():]
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / EFREETI).write_bytes(t.encode("latin-1"))
        register([EFREETI])
        done += 1
    return done


def main():
    n = build_report() + build_misc() + build_plateau() + build_trees()
    print("build_crypt_tide: %d file(s) changed" % n)


if __name__ == "__main__":
    main()
