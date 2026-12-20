"""The undead side gets a goal: a Necromancer masters the horde, anyone else who swears is its instrument. 0.99.64.

Asked after 0.99.63: "once I side with the undead as a necromancer - there isn't much left for me to do". The maintainer's
calls: only a Necromancer masters the horde; a non-Necromancer who swears needs an answer too; a bound captain keeps leading
its section; Jehanne's death is required; the Bonecaller counts as a captain, but the player allies with it first.

**The master** (sworn through `25 the new hand`, which only a Necromancer Wielder is offered):

1. Swearing is the first captain. The Bonecaller says the other two follow a living hand only once each has been dealt with.
2. Clicking the Revenant Sergeant or the Bonewright opens a challenge. The Sergeant yields to Charisma 9 or Speech 100, the
   Bonewright to Tribal 80 (Raise Undead's school). Otherwise the captain duels you alone: it squares up at full health, it
   and only it targets you, and striking it does not break the oath. At 25% health it kneels, the way vanilla's Farshad duel
   in the Gate District ends at 50%: its targets and the companions' are cleared, and the choice opens. A click on a
   kneeling captain reopens the choice, so a cancelled conversation cannot strand it.
3. Bind: it is healed and goes back to leading its section against the knights, with a line for you, and the tide moves 1
   toward the dead. Destroy: it stands up and fights to the end, and you finish it for its XP; the Bonewright's risen fall
   with it, as they always have. A captain that dies any other way, to the knights say, counts as dealt with too.
4. With both dealt with, the Bonecaller sends the whole horde at the line.
5. The line breaks when Jehanne and every knight on the Plateau are dead and both captains are dealt with: 4,000 XP, a line
   for how it was done (bound, by force, or both), and `Fixt Crypt Line Broken`, which the end slides read.

**The instrument** (sworn through `21 the bargain`): the captains brush you off ("You are the Bonecaller's, not ours."), the
Bonecaller sends you at the line, the debt still comes due in the Burial Chamber, and breaking the line pays 2,000 XP with
its own line and slide. Jehanne's death is required here too, or the route still has no goal.

The check that breaks the line runs a second after any knight dies, when Jehanne dies, and when a captain is dealt with; it
counts the living knights by their seven spawn names. Knight generators are one-shot, and the reserve and claim knights never
spawn for a sworn player, so "none alive" is reachable.

Map changes need a save that has not entered the Doomed Plateau; dialogue changes reach any save. The end slides need
build_epilogue_stage.py rerun afterwards (its FIGURES stands the Bonecaller in them). A rerun is a no-op.

    python tools/build_crypt_master.py
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH, FX, multi, activate, deactivate, relay, exists, if_action, delay, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
import build_crypt_front as f
from build_crypt_front import (MAP, TREE, TREE_REF, TIDE, VARS, TRUCE, KNIGHT_NAMES, BONECALLER, name_of, xy, flat, target, add_cat,
                               drop_enemy, damaged, say, not_, modify, dead_line, forget_specifier, specifier, append_after,
                               anchor_part, give_xp, tree_node)
from build_crypt_factions import write_tree, append_nodes, edit_node
from build_truce_companions import COMPANIONS, JOAN, stand_down
from build_inquisition_slides import ENDGAME, SLIDES, write_var, say as slide

LINE = VARS + "Fixt Crypt Line Broken"       # 1 master, both bound; 2 master, one of each; 3 master, by force; 4 instrument
MASTER_CK = "Fixt the horde's master"
INSTRUMENT_CK = "Fixt the Bonecaller's instrument"
SWORN_CK = "Fixt sworn to the Bonecaller"
PUSHED = "Fixt the horde pushes"
BROKEN = "Fixt the line broken"
CHECK = "Fixt the line break check"
JEHANNE_FALLEN = "Fixt Jehanne fallen"
MASTER_XP = ("Fixt The line broken XP", "4000")
INSTRUMENT_XP = ("Fixt The line broken for the Bonecaller XP", "2000")


class Captain:
    def __init__(self, short, name, gen, nodes):
        self.short, self.name, self.gen = short, name, gen
        self.challenge, self.yields, self.duel_line, self.kneels, self.bound_line, self.destroy_line, self.answers = nodes
        # the checkers. "duel" and "bound" once shared their relays' names, so an existence check found the relay (0.99.68)
        self.duel, self.knelt, self.bound, self.dealt = ("Fixt %s %s" % (short, s) for s in ("is dueling", "knelt", "is bound", "dealt with"))


SERGEANT = Captain("Sergeant", "Revenant Sergeant", "Fixt Sergeant generator",
                   ["400 the sergeant challenged", "401 the sergeant yields", "402 the sergeant draws", "405 the sergeant kneels",
                    "406 the sergeant bound", "407 the sergeant stands", "408 the sergeant answers"])
BONEWRIGHT = Captain("Bonewright", "Bonewright", "Fixt Bonewright generator",
                     ["420 the bonewright challenged", "421 the bonewright yields", "422 the bonewright rises", "425 the bonewright kneels",
                      "426 the bonewright bound", "427 the bonewright stands", "428 the bonewright answers"])
CAPTAINS = [SERGEANT, BONEWRIGHT]
BRUSH_OFF = "430 not ours"


# ---------------------------------------------------------------- small pieces
def heal(who):
    """Vanilla's full heal, from the Gate District duel's end."""
    return ("CGiveHealthToCharacterAction", [
        ("Character to give health to", who),
        ("Amount of health to give", ("CSubtract", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", "Derived Character Attributes/(HP) Hit Points")])),
                                                    ("Operator", ""), ("Operand2", ("CExpressionHitPointsRemaining", []))])),
        ("Expression Context", who)])


def health_at_most(who, pct):
    return ("CExpressionAction", [("Expression", ("CIsLessThanOrEqual", [("Operand1", ("CExpressionHealthPercent", [])), ("Operator", ""),
                                                                         ("Operand2", ("CConstant", [("Constant Value", pct)]))])),
                                  ("Character to get attributes from", who)])


def alive(name):
    return ("CIsAliveAction", [("Name To Check For", name), ("Desired Minimum Count", "1")])


def all_of(conds, then):
    for c in reversed(conds):
        then = if_action(c, then)
    return then


def flag_value(path, value):
    """The end slides' flag, in the form that is recorded (permanent=0; see the permanent non-accumulating trap)."""
    return ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", ""), ("Modification is permanent", "0"), ("Character to modify", "Player#1-9#"),
        ("Modifiers", ("Array", [("Item Count", "1"), ("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", ("CConstant", [("Constant Value", value)])), ("Modification amount is a percent", "0"),
            ("Allow Accumulation", "0"), ("Derived character attribute to modify", path)]))])),
        ("OPTIONAL Duration", ""), ("Expression Context", "$Instigator")])


def talk(c, node, speaker="$trigger", player="$Instigator"):
    return ("CDisplayDialogTreeAction", [("Dialog Tree File", TREE_REF), ("Node ID", node), ("Speaker", speaker), ("Player Being Spoken To", player)])


def captain_click(c):
    """What clicking a captain does while the truce holds: its own line once bound, the choice while it kneels, the challenge
    for the master, a brush-off for the instrument, and the ordinary dead's lines for a player who has not sworn."""
    return if_action(exists(c.bound), lhbuild.balloon(TREE_REF, c.answers, "$trigger", "-90"),
                     if_action(exists(c.knelt), talk(c, c.kneels),
                               if_action(exists(MASTER_CK), talk(c, c.challenge),
                                         if_action(exists(SWORN_CK), lhbuild.balloon(TREE_REF, BRUSH_OFF, "$trigger", "-90"), dead_line()))))


def answers(c):
    """Give the captain its own click, unless it is dueling the player."""
    return if_action(not_(exists(c.duel)), if_action(alive(c.name), multi([forget_specifier(c.name), specifier(c.name, "GetCloseThenTalk", captain_click(c))])))


def kneel_check(c):
    return if_action(health_at_most(c.name, "25"), if_action(not_(exists(c.knelt)), relay("Fixt %s kneels" % c.short)))


def companions_stand_down():
    return [stand_down(n) for n in COMPANIONS] + [if_action(exists("Joan is a companion"), stand_down(JOAN))]


def original_damaged(gen_text):
    """The captain's own damaged script, as its spawn sets it (the truce's strike check), so binding can give it back."""
    k = gen_text.index("Action=CSetDamagedScriptActionAction")
    i = gen_text.index("New Damaged Action=", k) + len("New Damaged Action=")
    return gen_text[i:balanced(gen_text, i)]


def append_destroyed(p, action):
    """Add `action` to the front of the generator's death script, whatever shape it has."""
    k = p.index("New Destroyed Action=") + len("New Destroyed Action=")
    end = balanced(p, k)
    cur = p[k:end]
    new = "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR + "Action=" + flat(action) + CR + \
        "Action=" + cur + CR + "}" + CR + "}"
    return p[:k] + new + p[end:]


# ---------------------------------------------------------------- dialogue
def captain_nodes():
    s, b = SERGEANT, BONEWRIGHT

    def choice(c, bind_text, destroy_text):
        return [{"text": bind_text, "go": c.bound_line, "action": relay("Fixt %s bound" % c.short), "default": True},
                {"text": destroy_text, "go": c.destroy_line, "action": multi([relay("Fixt %s destroyed" % c.short),
                                                                               ("CGoToCombatAction", [("Enemy Name", "$Trigger")])]), "icon": "Fight Icon"}]
    s_choice = choice(s, "Hold your section. Fight the knights for me.", "No. You end here.")
    b_choice = choice(b, "Raise them for me.", "No. You end here, and they end with you.")
    duel_s = multi([activate(s.duel), relay("Fixt %s duel" % s.short)])
    duel_b = multi([activate(b.duel), relay("Fixt %s duel" % b.short)])
    return [
        tree_node(s.challenge, "<The Revenant Sergeant turns its skull towards you and does not lower its blade.> The Bonecaller says you lead "
                  "now. The Bonecaller says a great many things. I have held this section for two hundred years, and a living hand does not "
                  "take it by being pointed at me.", [
                      {"req": "CH 9+", "text": "Your section dies at that line every night and gets up every morning. I am the first thing in two "
                                               "hundred years that can end it. Kneel.", "go": s.yields, "action": activate(s.knelt)},
                      {"req": "Speech moreequal 100", "text": "You know a soldier's sums. Their dead stay dead. Yours get up. Which side of that "
                                                              "do you want to be on when it ends?", "go": s.yields, "action": activate(s.knelt)},
                      {"text": "Then I will put you on your knees.", "go": s.duel_line, "action": duel_s, "icon": "Fight Icon"},
                      {"text": "Not yet.", "go": "", "default": True}]),
        tree_node(s.yields, "<It is quiet for a long moment. Then the blade goes down, point first, into the shale.> Two hundred years, and "
                  "nobody ever put it to me like that. Say what I am to be.", s_choice),
        tree_node(s.duel_line, "Good. That, I understand. <It whistles once, and the dead around it step back to give you room.>", []),
        tree_node(s.kneels, "<The Sergeant goes down on one knee in the shale, its blade across its thighs.> Enough. You have the arm for it. "
                  "Say what I am to be.", s_choice),
        tree_node(s.bound_line, "Then the section is yours, and so am I. Point us at the knights.", []),
        tree_node(s.destroy_line, "<It gets back to its feet and raises the blade.> Then do it properly.", []),
        tree_node(s.answers, "The section holds. Point, and we go.", []),
        tree_node(b.challenge, "<The Bonewright does not stop working. Behind it, something half-made pulls itself up out of the shale.> You "
                  "raise them too. I can smell it on you. But I raise them here, from this ground, and the ground has never once asked me "
                  "whom I follow.", [
                      {"req": "Tribal 80+", "text": "<Reach into the ground beside it and raise one of its fallen yourself.> Ask it now.",
                       "go": b.yields, "action": activate(b.knelt)},
                      {"text": "Then I will take this ground from you.", "go": b.duel_line, "action": duel_b, "icon": "Fight Icon"},
                      {"text": "Not yet.", "go": "", "default": True}]),
        tree_node(b.yields, "<The half-made thing turns its head away from the Bonewright, towards you, and waits.> It answers you before it "
                  "answers me. Then I am yours, or I am nothing. Choose.", b_choice),
        tree_node(b.duel_line, "Then take it. <It straightens, and the half-made things around it settle back into the shale to watch.>", []),
        tree_node(b.kneels, "<The Bonewright sinks down among its own fallen and stops.> The ground is still mine, for a little while. Say "
                  "what I am to be.", b_choice),
        tree_node(b.bound_line, "Then I raise them for you. There is a great deal of ground between here and that door.", []),
        tree_node(b.destroy_line, "<It stands up out of its fallen.> Then they come down with me.", []),
        tree_node(b.answers, "Every one that falls, I raise for you.", []),
        tree_node(BRUSH_OFF, "You are the Bonecaller's, not ours. Go and do what you were sold for.", []),
    ]


NEW_HAND = ("One of the craft. Lead, then. My dead follow strength. When yours fails, they will return to me. So will you. And two of my "
            "captains will not take you on my word: the Sergeant holds the north, the Bonewright the ground past her pillars. Make each "
            "of them answer to you, and then we will see about that door.")


def build_tree():
    t = lhbuild.read(TREE)
    if "Node ID=" + SERGEANT.challenge + CR in t:
        return 0

    def add_actions(b, acts):
        k = b.index("Custom Action=CMultipleActionsAction")
        m = re.compile(r"Item Count=(\d+)\r\n").search(b, k)
        return b[:m.start()] + "Item Count=" + str(int(m.group(1)) + len(acts)) + CR + "".join("Action=" + B(*a) for a in acts) + b[m.end():]

    def n25(b):
        b, n = re.subn(r"(Node ID=25 the new hand\r\nText=)[^\r\n]*", lambda m: m.group(1) + NEW_HAND, b, count=1)
        assert n == 1
        return add_actions(b, [activate(MASTER_CK), relay("Fixt the master's task")])

    t = edit_node(t, "25 the new hand", n25)
    t = edit_node(t, "21 the bargain", lambda b: add_actions(b, [activate(INSTRUMENT_CK), relay("Fixt the instrument's task")]))
    write_tree(TREE, append_nodes(t, captain_nodes()))
    return 1


# ---------------------------------------------------------------- the Plateau
def build_map():
    z = lhbuild.read(MAP)
    if "Name=" + MASTER_CK + CR in z:
        return 0
    by = {name_of(p): p for p in parts(z)}
    new = z
    x0, y0 = xy(by["Fixt Sworn to the Bonecaller XP"])
    x0, y0 = x0, y0 + 120
    np_ = []

    def put(old, rep):
        nonlocal new
        assert new.count(old) == 1, name_of(old)
        new = new.replace(old, rep, 1)

    # --- each captain: the challenge's click at spawn, the duel, the kneel, bind or destroy, and its death
    for n, c in enumerate(CAPTAINS):
        g = by[c.gen]
        own = original_damaged(g)
        q = append_after(g, if_action(exists(TRUCE), relay("Fixt %s answers" % c.short)))
        q = append_destroyed(q, multi([activate(c.dealt), deactivate(c.duel), delay("1", relay("Fixt the horde's captains"))]))
        put(g, q)
        duel = multi([heal(c.name), target(c.name, "Player,Player Friend"), add_cat(c.name, "Enemy"), forget_specifier(c.name),
                      specifier(c.name, "GetCloseThenTriggerAndFight", ""), damaged(c.name, kneel_check(c)),
                      say("The %s squares up to you. The dead around it stand back." % c.name)])
        kneels = multi([activate(c.knelt), target(c.name, ""), drop_enemy(c.name), damaged(c.name, multi([]))] + companions_stand_down() +
                       [forget_specifier(c.name), specifier(c.name, "GetCloseThenTalk", captain_click(c)),
                        talk(c, c.kneels, c.name, "Player1")])
        bound = multi([activate(c.bound), activate(c.dealt), deactivate(c.duel), heal(c.name), target(c.name, "Scripted Custom 2"), drop_enemy(c.name),
                       ("CSetDamagedScriptActionAction", [("New Damaged Action", own), ("Target Name", c.name)]),
                       forget_specifier(c.name), specifier(c.name, "GetCloseThenTalk", captain_click(c)),
                       modify(TIDE, "-1", "Crypt war tide"), delay("1", relay("Fixt the horde's captains"))])
        destroyed = multi([activate(c.duel), target(c.name, "Player,Player Friend"), add_cat(c.name, "Enemy"), forget_specifier(c.name),
                           specifier(c.name, "GetCloseThenTriggerAndFight", ""), damaged(c.name, multi([]))])
        x, y = x0 + 120 * n, y0
        np_ += [lhbuild.checker(c.duel, x, y), lhbuild.checker(c.knelt, x + 20, y), lhbuild.checker(c.bound, x + 40, y),
                lhbuild.checker(c.dealt, x + 60, y),
                lhbuild.relay_part("Fixt %s answers" % c.short, answers(c), x, y + 20, once="0"),
                lhbuild.relay_part("Fixt %s duel" % c.short, duel, x + 20, y + 20, once="0"),
                lhbuild.relay_part("Fixt %s kneels" % c.short, kneels, x + 40, y + 20),
                lhbuild.relay_part("Fixt %s bound" % c.short, bound, x + 60, y + 20),
                lhbuild.relay_part("Fixt %s destroyed" % c.short, destroyed, x + 80, y + 20)]

    # --- the truce, whenever it begins, gives the captains their own click (last, so it overrides the dead's)
    tb = [p for p in parts(new) if name_of(p) == "Fixt truce begins"][0]
    k = tb.index("CMultipleActionsAction")
    a = tb.index("Action=Array", k)
    close = balanced(tb, a) - 1
    assert tb[close] == "}"
    line = tb.rindex("\n", 0, close) + 1
    tb2 = tb[:line] + "Action=" + flat(multi([relay("Fixt %s answers" % c.short) for c in CAPTAINS])) + CR + tb[line:]
    m = re.compile(r"Item Count=(\d+)\r\n").search(tb2, a)
    tb2 = tb2[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + tb2[m.end():]
    put(tb, tb2)

    # --- every knight's death, and Jehanne's, looks for the broken line
    look = delay("1", relay(CHECK))
    for p in [q for q in parts(new) if "Character Templates/Undead Templar" in q]:
        if "CSetDestroyedScriptActionAction" in p:
            put(p, append_destroyed(p, look))
        else:
            put(p, append_after(p, ("CSetDestroyedScriptActionAction", [("New Destroyed Action", look), ("Target Name", "$Instigator")])))
    j = [p for p in parts(new) if name_of(p) == "Joan of Arc Generator"][0]
    put(j, append_destroyed(j, look))

    # --- the tasks, the push, the break
    s, b = SERGEANT, BONEWRIGHT
    dealt_both = [exists(s.dealt), exists(b.dealt)]
    captains = if_action(exists(MASTER_CK), multi([
        all_of(dealt_both + [not_(exists(PUSHED))], multi([activate(PUSHED), say(
            "Both captains answer to you now. The Bonecaller sends the whole horde at the line: Jehanne and her knights are all that stand.")])),
        relay(CHECK)]))
    no_knights = [not_(alive(k)) for k in KNIGHT_NAMES]

    def outcome(value, xp, text):
        return multi([activate(BROKEN), flag_value(LINE, value), give_xp(xp), say(text)])
    master = if_action(exists(s.bound), if_action(exists(b.bound),
                                                  outcome("1", MASTER_XP[0], "The line breaks. Your captains lead the dead through the door, and "
                                                                             "every one of them was yours by its own word."),
                                                  outcome("2", MASTER_XP[0], "The line breaks. The horde goes through the door behind you.")),
                       if_action(exists(b.bound), outcome("2", MASTER_XP[0], "The line breaks. The horde goes through the door behind you."),
                                 outcome("3", MASTER_XP[0], "The line breaks. You took the Bonecaller's army by force, and it goes through the "
                                                            "door behind you.")))
    instrument = outcome("4", INSTRUMENT_XP[0], "The line breaks, and the dead go through the door. The Bonecaller owes you nothing.")
    check = all_of([not_(exists(BROKEN)), exists(JEHANNE_FALLEN)] + no_knights,
                   if_action(exists(MASTER_CK), all_of(dealt_both, master), if_action(exists(INSTRUMENT_CK), instrument)))
    tasks = [
        lhbuild.relay_part("Fixt the master's task", say("The horde is yours. The Sergeant in the north and the Bonewright past Jehanne's "
                                                         "pillars must each answer to you, by word or by force."), x0, y0 + 60),
        lhbuild.relay_part("Fixt the instrument's task", say("The Bonecaller sends you at the knights' line. Jehanne and her knights must "
                                                             "fall, and its captains will fight beside you, not for you."), x0 + 20, y0 + 60),
        lhbuild.relay_part("Fixt the horde's captains", captains, x0 + 40, y0 + 60, once="0"),
        lhbuild.relay_part(CHECK, check, x0 + 60, y0 + 60, once="0"),
        lhbuild.checker(MASTER_CK, x0, y0 + 80), lhbuild.checker(INSTRUMENT_CK, x0 + 20, y0 + 80),
        lhbuild.checker(PUSHED, x0 + 40, y0 + 80), lhbuild.checker(BROKEN, x0 + 60, y0 + 80),
        anchor_part(new, MASTER_XP[0], MASTER_XP[1], x0 + 80, y0 + 80),
        anchor_part(new, INSTRUMENT_XP[0], INSTRUMENT_XP[1], x0 + 100, y0 + 80),
    ]
    new = lhbuild.add_parts(new, np_ + tasks)
    lhbuild.write_map(MAP, new)
    register([MAP])
    return 1


# ---------------------------------------------------------------- the end slides
SLIDE_TEXT = {
    "900 order crypt master": (
        "On the Doomed Plateau you took the Bonecaller's horde as your own. Its captains knelt to you, and you let them stand "
        "again. The knights' line broke under them, and Jehanne with it. The dead still keep that hill. Nobody climbs it now "
        "to find out whose."),
    "900 order crypt force": (
        "On the Doomed Plateau you took the Bonecaller's horde by force. Its captains would not follow a living hand, so you put "
        "them down and led the rest yourself. The knights' line broke, and Jehanne with it. What was left of the horde went "
        "back into the ground when you were gone, the way a tool goes back on its hook."),
    "900 order crypt instrument": (
        "On the Doomed Plateau you broke the knights' line for the Bonecaller. Jehanne fell, and the dead went through the "
        "door. Its captains never answered to you, and it never thanked you. It remembered where you were, though, for as "
        "long as you lived."),
}


def line_is(value, then, els):
    return ("CIfExpressionAction", [
        ("If Expression", ("CIsEqualTo", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", LINE)])),
                                          ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", value)]))])),
        ("Character to get attributes from", "Player1"), ("Then", then), ("Else", els)])


def build_slides():
    done = 0
    z = lhbuild.read(SLIDES)
    if "Node ID=900 order crypt master" + CR not in z:
        add = ""
        for nid, text in SLIDE_TEXT.items():
            add += ("Node ID=" + nid + CR + "Text=" + text + CR + "Should Have Voiceover=1" + CR + CR +
                    "Requirement=!None" + CR + "Reply Text=" + CR + "Go to node ID=" + CR +
                    "Custom Action=" + B(*relay("Fixt order epilogue relay")) + "Is Default Reply=1" + CR + "-" * 60 + CR)
        key = "Node ID=900 order inquisition exposer" + CR
        assert z.count(key) == 1
        z = z.replace(key, add + key)
        assert z.count(CR) == z.count("\n")
        (FX / SLIDES).write_bytes(z.encode("latin-1"))
        register([SLIDES])
        done += 1
    e = lhbuild.read(ENDGAME)
    if "900 order crypt master" not in e:
        skip = delay("0.1", relay("Fixt order epilogue relay"))     # inline, the series would recurse
        step = line_is("4", slide("900 order crypt instrument"), line_is("3", slide("900 order crypt force"),
                                                                         ("CIfExpressionAction", [
                                                                             ("If Expression", ("CIsGreaterThan", [
                                                                                 ("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", LINE)])),
                                                                                 ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", "0")]))])),
                                                                             ("Character to get attributes from", "Player1"),
                                                                             ("Then", slide("900 order crypt master")), ("Else", skip)])))
        a = e.index("\t\t\tName=Fixt order epilogue relay" + CR)
        m = re.compile(r"Item Count=(\d+)\r\n").search(e, e.index("Action=CSeriesAction", a))
        assert m.start() - a < 1200
        # after the Templar shield's step, the last of the Templar slides
        k = e.index("900 order templar relic", a)
        s = e.rindex("Action=CIfExpressionAction", a, k)
        assert e[s:k].count("Action=CIfExpressionAction") == 1
        end = balanced(e, s)
        e = e[:end] + CR + "Action=" + B(*step).rstrip(CR) + e[end:]
        e = e[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + e[m.end():]
        lhbuild.write_map(ENDGAME, e)
        register([ENDGAME])
        done += 1
    return done


def main():
    if not (FX / ("Resources/" + LINE + ".DerivedCharacterAttribute")).exists():
        write_var(LINE, "Fixt Crypt Line Broken", "1 to 3 means a Necromancer broke the Doomed Plateau's line as the horde's master "
                                                  "(1 bound both captains, 2 one of each, 3 by force); 4 means it was broken for the Bonecaller.")
        register(["Resources/" + LINE + ".DerivedCharacterAttribute"])
        print("var: 1")
    print("tree:", build_tree(), "| map:", build_map(), "| slides:", build_slides())


if __name__ == "__main__":
    main()
