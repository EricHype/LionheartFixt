"""Each companion follows his own progression plan, and catches up to the player when he joins. Asked on 0.99.57,
after "neither fang or fernand is able to hit the enemies" on the Doomed Plateau: companions should "have a set
progression", "different for each companion", applied "as well as catch them up level wise when they join", with
"normal perks most of the time, but on important levels ... a custom one". The plan was reviewed as a page
(roles, rates, join levels, perk paths) before this build.

**What replaces what.** Fixt grew companions with two level-up watches on Player1: the first (`Fixt Companion Growth
Install`, +9 health, +8 armor, +3 skill a level; +5/+3/+1 for five late companions) saves its actions inline, so no
edit could reach an armed game; the second (`Fixt Companion Power Install`) calls `Fixt Companion Power Growth` by
name (damage floor and signature). Ernesto carries a copy of the first in his Joined can. Vanilla adds no
`CXRPGAITriggerWhenLevelUp` anywhere, so `Fixt Companion Power Install` now removes every one on Player1 and, a second
later, adds one watch that runs `Fixt Companion Progress/All`. The Growth Install becomes a no-op and Ernesto's
copy is cut, so nothing re-adds the old growth.

**One routine per companion** (`Fixt Companion Progress/<scripting name>`), run by that watch at each level-up, and
by the install whenever a companion joins or his orders are opened. Progress lives on Player1, one set of variables
per scripting name, so every comparison reads the player's level in the same context:

* `Fixt Progress <name>`: the player level his stats are paid up to. Each run pays
  `rate x (level - progress)` of health, armor, skill, damage floor and signature in one permanent grant, then moves
  progress to the level. A single level shows his growth balloon (`Levels/Fixt Companion Growth`, numbers updated).
* `Fixt Perk Level <name>`: the last perk level paid. Perks come every 3 player levels, his own path of 12, nine
  real player perks and his own three at 9, 21 and 33, granted with `CGiveCharacterPerkAction`, which has no player
  test (`0x50e4c0` -> `0x50dd50` adds the perk to the target's list and applies it to that character). That action
  skips rank limits, so the paths are written within them and each slot is paid once.
* `Fixt Progress Started <name>` and `Fixt Old Steps <name>`: the first run. A race's base stats already stand for
  the level the companion was meant to join at, so progress starts at `min(level, join + old steps)`. Old steps
  migrate a companion grown by the old watches (option a): his skill above his race's preset, over the old per-level
  skill, counts the levels he had. For those levels he is paid the difference to his new rate, never less than
  nothing, and his damage floor and signature count as paid.

Grants are `Modification is permanent=1` with accumulation, as the old growth's were, so an amount computed from the
player's level is fixed when given. The custom perks are new files in `Perks/!NPC or Event Given Perks`, beside the
twelve Fixt perks already there that never appear on the player's perk screen.

A can, tree and variable edit, so it reaches every save the next time a companion joins or his orders are opened.
A rerun is a no-op.

    python tools/build_companion_progression.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_companion_power_growth import LEVERS, SIGNATURE
from build_shrine_repairs import register

COS = "Common Objects and Scripts/"
VARS = "Derived Character Attributes/Game Scripting Variables/"
PERKDIR = "Perks/!NPC or Event Given Perks/"
GROWTH_TREE = "Levels/Fixt Companion Growth"
WATCH = "Fixt Companion Progress Watch"
DCA = "Derived Character Attributes/"
DR = DCA + "Damage Related/"
OFF = DR + "Offensive/"
SK = "Skills/Fighting/"
SMITE_SKILL = "Skills/Magic Divine/Offensive/Celestial Smite"

RATES = {"Tank": (12, 10, 4), "Balanced": (10, 8, 5), "Striker": (8, 6, 6), "Caster": (7, 6, 5)}
OLD = {"normal": (9, 8, 3), "late": (5, 3, 1)}
LEVELS = [3 * i for i in range(1, 13)]
MILESTONES = (9, 21, 33)

PERKS = {  # real player perk files
    "Damage Resistance": "Perks/Damage Resistance", "Tough Hide": "Perks/Tough Hide", "Hide of Scars": "Perks/Hide Of Scars",
    "Dodger": "Perks/Dodger", "Fire Evasion": "Perks/Fire Evasion", "Snake Eater": "Perks/Snake Eater",
    "Inherited Resistance": "Perks/Inherited Resistance", "Blademaster": "Perks/Blademaster", "Retribution": "Perks/Retribution",
    "Mark of Fire": "Perks/Mark of Fire", "Pyromaniac": "Perks/Pyromaniac", "Lightning Rod": "Perks/Lightning Rod",
    "Gain Strength": "Perks/Gain Strength", "Gain Endurance": "Perks/Gain Endurance", "Gain Agility": "Perks/Gain Agility",
    "Gain Luck": "Perks/Gain Luck", "Power from Beyond": "Perks/Power from Beyond", "Lifegiver": "Perks/Lifegiver",
    "Rejuvenation": "Perks/Rejuvenation", "More Criticals": "Perks/More Criticals",
    "Dervish of the Crescent": "Perks/!NPC or Event Given Perks/Dervish of the Crescent",
}
RANKS = {"Damage Resistance": 2, "Dodger": 2, "Snake Eater": 2, "Lifegiver": 2, "More Criticals": 3}

PHYS_RES = [DR + k + " Damage Resistance" for k in ("Slashing", "Crushing", "Piercing")]
ALL_RES = PHYS_RES + [DR + k + " Damage Resistance" for k in ("Fire", "Cold", "Electrical", "Acid", "Poison", "Disease")]
E = {  # effect vocabulary for the custom perks: key -> [(attribute or skill, is_skill)]
    "hp": [(DCA + "(HP) Hit Points", 0)], "ac": [(DCA + "(AC) Armor Class", 0)], "evasion": [(SK + "Evasion", 1)],
    "phys": [(a, 0) for a in PHYS_RES], "all": [(a, 0) for a in ALL_RES],
    "fire_res": [(DR + "Fire Damage Resistance", 0)], "elec_res": [(DR + "Electrical Damage Resistance", 0)],
    "poison_res": [(DR + "Poison Damage Resistance", 0)], "pd_res": [(DR + "Poison Damage Resistance", 0), (DR + "Disease Damage Resistance", 0)],
    "crit": [(DCA + "CriticalChance", 0)], "critdmg": [(DCA + "PhysicalCriticalResult", 0)], "heal": [(DCA + "HealingRate", 0)],
    "speed": [(DCA + "Speed/Attack Animation Speed Multiplier", 0)],
    "slash": [(OFF + "Slashing Damage Percent", 0)], "slashcrush": [(OFF + "Slashing Damage Percent", 0), (OFF + "Crushing Damage Percent", 0)],
    "fire": [(OFF + "Fire Damage Percent", 0)], "elec": [(OFF + "Electrical Damage Percent", 0)],
    "poison_min": [(DR + "Additional Poison Damage Minimum", 0)], "poison_max": [(DR + "Additional Poison Damage Maximum", 0)],
    "drain": [(DR + "Melee Damage Percentage Gives Health To Attacker Zero To One", 0)],
    "reflect": [(DR + "Physical Damage Percentage Given To Attacker Zero To One", 0)],
    "backlash": [(DR + "Should Give Backlash Fire Damage To Attacker Percentage", 0)],
    "backlash_dmg": [(DR + "Backlash Fire Damage To Give Attacker", 0)],
}

# scripting name: (player var, log name, role, skill, join, base skill, old tier, measured skill, path of 12, own perks)
# own perks: (name, [(effect key, amount)], log line), at MILESTONES.
PLANS = {
    "Distressed Sailor": ("Fixt Companion Distressed Sailor", "Fernand", "Striker", SK + "OneHandedMelee", 3, 35, "normal", SK + "OneHandedMelee",
        ["Dodger", "Retribution", None, "More Criticals", "Gain Agility", "Dodger", None, "More Criticals", "Blademaster", "Snake Eater", None, "More Criticals"],
        [("Sea Legs", [("evasion", 8), ("ac", 5)], "A man who fights on a pitching deck keeps his feet anywhere."),
         ("Boarding Cutlass", [("crit", 15), ("critdmg", 10)], "He waits for the roll of the ship, then strikes."),
         ("Old Salt", [("pd_res", 15), ("heal", 5)], "Scurvy, rot and bad water have all had their turn at him.")]),
    "Cervantes": ("Fixt Companion Cervantes", "Cervantes", "Balanced", SK + "OneHandedMelee", 4, 50, "normal", SK + "OneHandedMelee",
        ["Dodger", "Damage Resistance", None, "Blademaster", "Gain Agility", "Lifegiver", None, "Hide of Scars", "More Criticals", "Damage Resistance", None, "Gain Luck"],
        [("Lepanto Veteran", [("phys", 10), ("hp", 15)], "He was shot twice at Lepanto and still held the line."),
         ("The Author's Eye", [("crit", 15), ("critdmg", 10)], "He watches a fight the way he watches a scene, and knows where it turns."),
         ("Unfinished Chapter", [("heal", 5), ("all", 5)], "He refuses to die before the book is done.")]),
    "Lost Knight": ("Fixt Companion Lost Knight", "The Lost Knight", "Tank", SK + "OneHandedMelee", 5, 50, "normal", SK + "OneHandedMelee",
        ["Damage Resistance", "Hide of Scars", None, "Retribution", "Inherited Resistance", "Damage Resistance", None, "Lifegiver", "Fire Evasion", "Lifegiver", None, "Gain Strength"],
        [("Grave Patience", [("drain", 0.03), ("ac", 10)], "What he takes from the living keeps him standing."),
         ("Oath Beyond Death", [("all", 10), ("hp", 25)], "He has died once already. He does not mean to do it twice."),
         ("Hollow Vigil", [("drain", 0.05), ("heal", 5)], "He no longer tires, and he no longer bleeds the way a man does.")]),
    "Fang": ("Fixt Companion Fang", "Fang", "Balanced", SK + "OneHandedMelee", 5, 45, "normal", SK + "OneHandedMelee",
        ["Tough Hide", "Gain Endurance", None, "Retribution", "Lifegiver", "Damage Resistance", None, "Gain Strength", "Rejuvenation", "Lifegiver", None, "More Criticals"],
        [("Thickening Hide", [("hp", 20), ("phys", 5)], "He is no longer a cub you could carry."),
         ("Maul", [("speed", 0.05), ("slash", 10)], "He has learned to go for the throat."),
         ("Old Bear", [("heal", 5), ("all", 10)], "Nothing in the wild troubles him now.")]),
    "Bishop Diego": ("Fixt Companion Bishop Diego", "Diego", "Caster", SMITE_SKILL, 6, 30, "normal", SMITE_SKILL,
        ["Lightning Rod", "Hide of Scars", None, "Gain Endurance", "Lifegiver", "Damage Resistance", None, "Tough Hide", "Lifegiver", "Fire Evasion", None, "Gain Agility"],
        [("Sermon of Thunder", [("elec", 15)], "His prayers come down as lightning now."),
         ("Vestments of Faith", [("all", 10), ("ac", 5)], "The Lord keeps His own, and Diego intends to be kept."),
         ("Wrath of Heaven", [("elec", 20), ("fire", 10)], "The storm answers him before he finishes the verse.")]),
    "Goblin Girl": ("Fixt Companion Goblin Girl", "The goblin girl", "Striker", SK + "OneHandedMelee", 6, 15, "normal", SK + "OneHandedMelee",
        ["Snake Eater", "Dodger", None, "Gain Agility", "Retribution", "Snake Eater", None, "More Criticals", "Lifegiver", "Damage Resistance", None, "More Criticals"],
        [("Nasty Little Blade", [("poison_min", 1), ("poison_max", 2)], "She has started dipping it in things."),
         ("Underfoot", [("evasion", 10), ("speed", 0.04)], "Nothing that size should be that hard to hit."),
         ("Brewmistress", [("poison_min", 2), ("poison_max", 3), ("poison_res", 20)], "She tastes her own poisons now, for fun.")]),
    "Cortes": ("Fixt Companion Cortes", "Cortes", "Striker", SK + "OneHandedMelee", 7, 75, "normal", SK + "OneHandedMelee",
        ["Blademaster", "Damage Resistance", None, "Gain Strength", "Retribution", "Tough Hide", None, "More Criticals", "Lifegiver", "Hide of Scars", None, "Gain Endurance"],
        [("Toledo Steel", [("slash", 10), ("critdmg", 10)], "A good Spanish blade, and he knows exactly how to use it."),
         ("Jungle Hardened", [("phys", 10), ("pd_res", 10), ("hp", 20)], "Fever, swamp and arrows have all failed to kill him."),
         ("Gold Fever", [("slash", 15), ("crit", 15)], "He fights as if every enemy were carrying treasure.")]),
    "Trapped Conquistador": ("Fixt Companion Trapped Conquistador", "Ernesto", "Striker", SK + "TwoHandedMelee", 8, 75, "normal", SK + "TwoHandedMelee",
        ["Retribution", "Dodger", None, "Damage Resistance", "Blademaster", "Lifegiver", None, "More Criticals", "Hide of Scars", "Damage Resistance", None, "Lifegiver"],
        [("Great Swing", [("slashcrush", 10)], "Every blow is meant to end the fight."),
         ("Mad Courage", [("speed", 0.05), ("ac", 5)], "He laughs as he swings, and swings faster."),
         ("Spain Will Hear of This", [("slashcrush", 15), ("hp", 20)], "He fights for a ballad no one will ever write. It is enough.")]),
    "Darsh": ("Fixt Companion Darsh", "Darsh", "Caster", SMITE_SKILL, 10, 30, "normal", SMITE_SKILL,
        ["Mark of Fire", "Fire Evasion", None, "Hide of Scars", "Power from Beyond", "Lifegiver", None, "Damage Resistance", "Rejuvenation", "Lifegiver", None, "Damage Resistance"],
        [("Pyre Sermon", [("fire", 15)], "He has burned heretics. He has not forgotten how."),
         ("Ash and Iron", [("fire_res", 15), ("ac", 10), ("hp", 20)], "Old inquisitors do not fall easily."),
         ("Auto da Fe", [("fire", 20), ("elec", 10)], "His judgment arrives as flame.")]),
    "Golem": ("Fixt Companion Golem", "The War Golem", "Tank", SK + "OneHandedMelee", 12, 100, "normal", SK + "OneHandedMelee",
        ["Lightning Rod", "Tough Hide", None, "Hide of Scars", "Gain Strength", "Damage Resistance", None, "Fire Evasion", "Retribution", "Lifegiver", None, "Blademaster"],
        [("Grounded Plates", [("elec_res", 20), ("ac", 10)], "Its plates have learned to drink the lightning."),
         ("Overcharge", [("elec", 20)], "Its fists crackle when it moves."),
         ("Reforged", [("hp", 40), ("all", 5)], "Whatever breaks, it rebuilds.")]),
    "Joan of Arc": ("Fixt Companion Joan of Arc", "Jehanne", "Tank", SK + "OneHandedMelee", 18, 90, "late", SK + "OneHandedMelee",
        ["Fire Evasion", "Tough Hide", None, "Hide of Scars", "Damage Resistance", "Gain Endurance", None, "Damage Resistance", "Rejuvenation", "Lifegiver", None, "Retribution"],
        [("Flame of Rouen", [("backlash", 5), ("backlash_dmg", 2)], "Whoever strikes her feels the fire she walked out of."),
         ("The Maid's Banner", [("all", 10), ("hp", 25)], "She holds her ground, and her ground holds."),
         ("Saint's Wrath", [("backlash", 10), ("backlash_dmg", 3), ("fire", 10)], "Heaven burns those who raise a hand to her.")]),
    "Sir Roger Templeton": ("Fixt Companion Sir Roger Templeton", "Sir Roger", "Tank", SK + "OneHandedMelee", 22, 90, "late", SK + "OneHandedMelee",
        ["Damage Resistance", "Blademaster", None, "Gain Endurance", "Damage Resistance", "Hide of Scars", None, "Fire Evasion", "Retribution", "Lifegiver", None, "Rejuvenation"],
        [("Temple Drill", [("ac", 10), ("phys", 10)], "A Templar's drill, repeated until it is instinct."),
         ("Shield of the Order", [("all", 10), ("hp", 25)], "The Order's shield is his to carry now."),
         ("The Last Templar", [("slash", 15), ("hp", 20), ("heal", 5)], "He has outlived his order. He means to outlive this too.")]),
    "Grace": ("Fixt Companion Grace", "Grace", "Striker", SK + "OneHandedMelee", 22, 110, "late", SK + "OneHandedMelee",
        ["Dodger", "Fire Evasion", None, "Gain Agility", "Dodger", "More Criticals", None, "Blademaster", "Lifegiver", "Hide of Scars", None, "Gain Luck"],
        [("Pirate Queen's Guard", [("reflect", 0.03), ("ac", 5)], "Strike her and you will feel it."),
         ("Fair Winds", [("evasion", 10), ("speed", 0.04)], "She moves like a ship running before the wind."),
         ("Queen of the Sea", [("reflect", 0.05), ("crit", 15)], "England's queen spoke to her as an equal.")]),
    "Goblin Grumdjum": ("Fixt Companion Goblin Grumdjum", "Grumdjum", "Balanced", SK + "OneHandedMelee", 26, 35, "late", SK + "OneHandedMelee",
        ["Inherited Resistance", "Snake Eater", None, "Retribution", "Gain Endurance", "Snake Eater", None, "Hide of Scars", "Lifegiver", "Dodger", None, "Rejuvenation"],
        [("Heroic Couplet", [("poison_min", 1), ("poison_max", 2), ("hp", 15)], "The poets will need a longer verse for this."),
         ("Thick Skin, Thicker Verse", [("phys", 10), ("poison_res", 20)], "Insults, arrows and venom all bounce off him."),
         ("The Ballad of Grumdjum", [("poison_min", 2), ("poison_max", 3), ("slash", 10)], "The song is about him, and it is very long.")]),
    "Knight of Saladin": ("Fixt Companion Knight of Saladin", "The Knight of Saladin", "Striker", SK + "OneHandedMelee", 28, 200, "late", SK + "OneHandedMelee",
        ["Dervish of the Crescent", "Dodger", None, "Blademaster", "Damage Resistance", "Gain Agility", None, "More Criticals", "Hide of Scars", "Lifegiver", None, "More Criticals"],
        [("Scimitar Dance", [("evasion", 10), ("crit", 10)], "His blade moves the way a dervish turns."),
         ("Faith of the Crescent", [("all", 10), ("hp", 25)], "His faith is a wall, and he stands behind it."),
         ("Sword of Saladin", [("crit", 20), ("critdmg", 15)], "Saladin's own knights never needed a second stroke.")]),
}
# Cortes with arm is a separate spawn of the same man: his own progress, the same plan.
PLANS["Cortes with arm"] = PLANS["Cortes"]  # the old growth gated both on Fixt Companion Cortes
GROWTH_NODE = {"Cortes with arm": "Cortes"}  # balloon node per scripting name, where it differs


def V(name):
    return ("CVariableDerivedCharacterAttribute", [("Character Attribute", VARS + name)])


def K(x):
    return ("CConstant", [("Constant Value", fmt(x))])


def fmt(x):
    return ("%g" % x) if isinstance(x, float) else str(x)


def LEVEL():
    return ("CVariableCharacterLevel", [])


def op(cls, a, b):
    return (cls, [("Operand1", a), ("Operator", ""), ("Operand2", b)])


def if_expr(expr, who, then, els=""):
    return ("CIfExpressionAction", [("If Expression", expr), ("Character to get attributes from", who), ("Then", then), ("Else", els)])


def multi(items):
    return ("CMultipleActionsAction", [("Action", ("Array", [("Item Count", str(len(items)))] + [("Action", i) for i in items]))])


def mod(target, amount, skill=False):
    if skill:
        return ("Modifier", ("CCharacterModifierSkill", [("Modification Amount", amount), ("Modification amount is a percent", "0"),
                                                         ("Allow Accumulation", "1"), ("Skill to modify", target)]))
    return ("Modifier", ("CCharacterModifierDerivedAttribute", [("Modification Amount", amount), ("Modification amount is a percent", "0"),
                                                                ("Allow Accumulation", "1"), ("Derived character attribute to modify", target)]))


def grant(who, mods, desc, context="Player1"):
    return ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", desc), ("Modification is permanent", "1"), ("Character to modify", who),
        ("Modifiers", ("Array", [("Item Count", str(len(mods)))] + mods)), ("OPTIONAL Duration", ""), ("Expression Context", context)])


def bump(var, amount):
    """Add to a Player1 variable, permanently, with the amount evaluated on Player1."""
    return grant("Player1", [mod(DCA + "Game Scripting Variables/" + var, amount)], "")


def say(text):
    return ("CPrintCombatTextAction", [("Text to print", text), ("Character to show text to", "Player1"), ("Emphasize", "1"),
                                       ("Suppress Duplicates", "0")])


def perk_file(name):
    """The file name drops the apostrophes and commas the display name keeps."""
    return PERKDIR + "Fixt " + re.sub(r"[',]", "", name)


def custom_perk_text(log_name, perk):
    name, effects, line = perk
    mods = []
    for key, amt in effects:
        for attr, is_skill in E[key]:
            mods.append(mod(attr, K(amt), bool(is_skill)))
    plug = ("CPlugInBehaviorModifyCharacterWhenSelected", [
        ("Modifier Description", name), ("Modification is permanent", "1"),
        ("Modifiers", ("Array", [("Item Count", str(len(mods)))] + mods))])
    body = B("CCharacterPerk", [("PlugIn Behaviors", ("Array", [("Item Count", "1"), ("PlugIn Behavior", plug)])),
                                ("Display Name", name), ("Description", line),
                                ("Requirements", ("Array", [("Item Count", "0")])), ("Number of ranks", "1")])
    return body


def path(plan):
    out, mine = [], iter(plan[9])
    for lvl, p in zip(LEVELS, plan[8]):
        if lvl in MILESTONES:
            assert p is None
            out.append((lvl, next(mine)))
        else:
            out.append((lvl, p))
    return out


def check(plan, name):
    seen = {}
    for lvl, p in path(plan):
        if isinstance(p, str):
            seen[p] = seen.get(p, 0) + 1
            assert p in PERKS, (name, p)
            assert seen[p] <= RANKS.get(p, 1), (name, p)
    for n, eff, line in plan[9]:
        for k, _ in eff:
            assert k in E, (name, n, k)
        assert chr(8212) not in line and "--" not in line and not line.startswith("<"), (name, n)


def routine(name, plan):
    var, log, role, skill, join, base, tier, measured = plan[:8]
    hp, ac, sk = RATES[role]
    ohp, oac, osk = OLD[tier]
    prog, perkv, started, old = ("Fixt Progress " + name, "Fixt Perk Level " + name, "Fixt Progress Started " + name,
                                 "Fixt Old Steps " + name)
    n = op("CSubtract", LEVEL(), V(prog))  # levels owed, on Player1

    # first run: count the old growth's levels from his skill, pay the difference, start progress
    measure = [if_expr(op("CIsGreaterThanOrEqual", ("CVariableSkill", [("Skill", measured)]), K(base + osk * j)), name,
                       bump(old, K(1))) for j in range(1, 46)]
    diff = [(DCA + "(HP) Hit Points", hp - ohp, False), (DCA + "(AC) Armor Class", ac - oac, False), (skill, sk - osk, True)]
    diff_mods = [mod(a, op("CMultiply", K(d), V(old)), s) for a, d, s in diff if d > 0]
    first = [*measure]
    if diff_mods:
        first.append(grant(name, diff_mods, "Fixt companion progression"))
    first.append(if_expr(op("CIsGreaterThanOrEqual", LEVEL(), op("CAdd", K(join), V(old))), "Player1",
                         bump(prog, op("CAdd", K(join), V(old))), bump(prog, LEVEL())))
    first.append(bump(started, K(1)))
    init = if_expr(op("CIsEqualTo", V(started), K(0)), "Player1", multi(first))

    # stats owed
    sig, floor_attrs, floor, _ = SIGNATURE[name]
    stat_mods = [mod(DCA + "(HP) Hit Points", op("CMultiply", K(hp), n)), mod(DCA + "(AC) Armor Class", op("CMultiply", K(ac), n)),
                 mod(skill, op("CMultiply", K(sk), n), True)]
    stat_mods += [mod(a, op("CMultiply", ("CConstant", [("Constant Value", floor)]), n)) for a in floor_attrs]
    stat_mods += [mod(a, op("CMultiply", ("CConstant", [("Constant Value", v)]), n)) for a, v in LEVERS[sig]]
    balloon = ("CDisplayDialogBalloonAction", [("Dialog Tree File", GROWTH_TREE), ("Node ID", GROWTH_NODE.get(name, name)),
                                               ("Name of Position", name), ("Position Offset", "0.000000,-70.000000"),
                                               ("After Action", ""), ("Include In Log", "1")])
    stats = if_expr(op("CIsGreaterThan", LEVEL(), V(prog)), "Player1", multi([
        grant(name, stat_mods, "Fixt companion progression"),
        if_expr(op("CIsEqualTo", n, K(1)), "Player1", balloon),
        bump(prog, n)]))

    # perks owed
    perks = []
    for lvl, p in path(plan):
        if isinstance(p, str):
            text, file = "%s learns %s." % (log, p), PERKS[p]
        else:
            text, file = "%s learns %s. %s" % (log, p[0], p[2]), perk_file(p[0])
        give = ("CGiveCharacterPerkAction", [("Character to give perk to", name), ("Perk to give", file)])
        perks.append(if_expr(op("CIsEqualTo", V(perkv), K(lvl - 3)), "Player1",
                             if_expr(op("CIsGreaterThanOrEqual", LEVEL(), K(lvl)), "Player1",
                                     multi([say(text), give, bump(perkv, K(3))]))))
    body = multi([init, stats] + perks)
    gate = if_expr(op("CIsEqualTo", V(var), K(1)), "Player1",
                   ("CIfAction", [("If", ("CCheckExistenceAction", [("Name To Check For", name), ("Desired Minimum Count", "1")])),
                                  ("Then", body), ("Else", ""), ("Return failure if the If failes", "0")]))
    return "CCannedObject" + CR + "{" + CR + "Object=" + B(*gate) + "}" + CR


def all_routine():
    calls = [("CUseCannedActionAction", [("Canned Object", COS + "Fixt Companion Progress/" + n)]) for n in PLANS]
    return "CCannedObject" + CR + "{" + CR + "Object=" + B(*multi(calls)) + "}" + CR


def install():
    watch = ("CXRPGAITriggerWhenLevelUp", [("Marked For Deletion", "0"), ("Publisher", ""),
                                           ("Action", ("CUseCannedActionAction", [("Canned Object", COS + "Fixt Companion Progress/All")])),
                                           ("Last Level", "0"), ("Last Level Initialized", "0")])
    remove = ("CRemoveAIAction", [("Target Name", "Player1"), ("AI", "CXRPGAITriggerWhenLevelUp"), ("Delay Between Removes", "0")])
    add = ("CAddAIAction", [("Target Name", "Player1"), ("AI", watch), ("Delay Between Adds", "0")])
    flag = ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", ""), ("Modification is permanent", "0"), ("Character to modify", "Player1"),
        ("Modifiers", ("Array", [("Item Count", "1"), mod(DCA + "Game Scripting Variables/" + WATCH, K(1))])),
        ("OPTIONAL Duration", ""), ("Expression Context", "Player1")])
    first = if_expr(op("CIsEqualTo", V(WATCH), K(0)), "Player1", multi([
        remove, remove, remove,
        ("CDelayAction", [("Next Action", add), ("Delay", "1"), ("Plus or Minus", "0"), ("Forget Trigger", "0")]),
        flag]))
    run = ("CUseCannedActionAction", [("Canned Object", COS + "Fixt Companion Progress/All")])
    return "CCannedObject" + CR + "{" + CR + "Object=" + B(*multi([first, run])) + "}" + CR


def var_file(name, desc):
    return B("CDerivedCharacterAttribute", [
        ("Expression", K(0)), ("Short Name", name), ("Long Name", name), ("Description", desc), ("Minimum Value", "No Minimum"),
        ("Maximum Value", "No Maximum"), ("Allow Modification By Fractional Amounts", "1"), ("Display In Attributes Window", "0"),
        ("Position", "0,0"), ("Display In Character Creation Summary", "0"), ("Character Creation Summary Sort Order", "0"),
        ("Display Some Other Place", "0"), ("Include in character Import and Export", "1")])


def write(rel, text):
    p = lhbuild.FX / ("Resources/" + rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(lhbuild.resource_format.parse_resource_text(text).to_text().encode("latin-1"))
    return "Resources/" + rel


def growth_tree():
    """The level-up balloon names his new numbers."""
    rel = "Resources/" + GROWTH_TREE + ".DialogTree"
    t = lhbuild.read(rel)
    for name, plan in PLANS.items():
        if name in GROWTH_NODE:
            continue
        hp, ac, sk = RATES[plan[2]]
        what = "Celestial Smite" if plan[3] == SMITE_SKILL else "fighting skill"
        m = re.search(r"(Node ID=" + re.escape(name) + r"\r\nText=[^\r]*?)<\+\d+ health, \+\d+ armor, \+\d+ [A-Za-z ]+>\r\n", t)
        assert m, name
        t = t[:m.start()] + m.group(1) + "<+%d health, +%d armor, +%d %s>" % (hp, ac, sk, what) + CR + t[m.end():]
    (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
    return rel


def cut_old_growth():
    """The old Growth Install does nothing now, and Ernesto's Joined can no longer adds his own copy of it."""
    done = []
    rel = "Resources/" + COS + "Fixt Companion Growth Install.can"
    (lhbuild.FX / rel).write_bytes(lhbuild.resource_format.parse_resource_text(
        "CCannedObject" + CR + "{" + CR + "Object=" + B("CSucceedAction", [("Action", "")]) + "}" + CR).to_text().encode("latin-1"))
    done.append(rel)
    rel = "Resources/" + COS + "Fixt Companion Joined/Trapped Conquistador.can"
    t = lhbuild.read(rel)
    i = t.index("Fixt Companion Growth Watch Trapped Conquistador")
    k = t.rfind("Action=CIfExpressionAction\r\n", 0, i)
    e = lhbuild.balanced(t, k)
    # the guard tests his watch flag and its Then sets it: both uses sit inside the block
    assert t.count("Fixt Companion Growth Watch Trapped Conquistador") == t.count("Fixt Companion Growth Watch Trapped Conquistador", k, e) == 2
    assert "CXRPGAITriggerWhenLevelUp" in t[k:e]
    t = t[:k] + "Action=" + B("CSucceedAction", [("Action", "")]).rstrip(CR) + t[e:]
    (lhbuild.FX / rel).write_bytes(lhbuild.resource_format.parse_resource_text(t).to_text().encode("latin-1"))
    done.append(rel)
    return done


def main():
    marker = lhbuild.FX / ("Resources/" + COS + "Fixt Companion Progress/All.can")
    if marker.exists():
        print("companion progression: []")
        return
    for name, plan in PLANS.items():
        check(plan, name)
    out = []
    for name, plan in PLANS.items():
        if name != "Cortes with arm":
            for perk in plan[9]:
                out.append(write(perk_file(perk[0]) + ".Perk", custom_perk_text(plan[1], perk)))
        out.append(write(COS + "Fixt Companion Progress/" + name + ".can", routine(name, plan)))
        for v, d in (("Fixt Progress ", "Companion progression: the player level his stats are paid up to."),
                     ("Fixt Perk Level ", "Companion progression: the last player level whose perk he has."),
                     ("Fixt Progress Started ", "Companion progression: 1 once his first run has set his progress."),
                     ("Fixt Old Steps ", "Companion progression: levels of the old growth he had, measured from his skill.")):
            out.append(write(VARS + v + name + ".DerivedCharacterAttribute", var_file(v + name, d)))
    out.append(write(VARS + WATCH + ".DerivedCharacterAttribute", var_file(WATCH, "1 once the progression watch replaces the old growth watches.")))
    out.append(write(COS + "Fixt Companion Progress/All.can", all_routine()))
    out.append(write(COS + "Fixt Companion Power Install.can", install()))
    out.append(growth_tree())
    out += cut_old_growth()
    names = [p[0] for plan in PLANS.values() for p in plan[9]]
    assert len(set(names)) == len(set(map(perk_file, names))) == 45, "custom perk names must be unique"
    register(out)
    print("companion progression:", len(out), "files")


if __name__ == "__main__":
    main()
