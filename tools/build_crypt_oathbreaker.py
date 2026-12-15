"""Swear to the Bonecaller, then kill it. 0.99.66.

Until now this half-worked: striking it ended the truce and the death paid its XP and stopped the debt, but the player
stayed sworn (the garrison refused them for good), and breaking the line still paid out as the Bonecaller's master or
instrument, with its slide. The maintainer's calls: the knights forgive you but do not trust you, and when it dies all its
dead go berserk.

**The oath is broken off** when the Bonecaller dies, if the player was sworn and had struck it (`Fixt Bonecaller fights`
now marks `Fixt Bonecaller struck`, so a death to the knights is not a betrayal):

* The master and instrument roles close, so neither outcome, its XP nor its end slide can fire.
* The oath comes off the character (`Fixt Sworn to the Bonecaller` back to 0, by the swear's own accumulating write), and
  `Fixt Oathbreaker` goes on. Everything that read the oath reads it as gone: the door knight, the garrison, and the
  dead in the Ante and Burial Chambers, who no longer let you pass.
* The tide gets +1 back, with the tide report (build_crypt_tide.py).
* **Berserk.** The engine has no berserk state, so this is its nearest form: every kind of the Bonecaller's dead targets
  the player, the knights and **each other** (`Scripted Custom 1`, which the dead wear so the knights fight them), and
  goes to combat. Whether the engine lets a creature pick one of its own kind is unproven; if not, the dead still turn on
  the player and the knights together. Dead that spawn later come up as the truce's end left them.

**Forgiven, not trusted.** The garrison's three "let me join" replies (`10 relic`) now hide from an oathbreaker too, and
three copies of them lead instead to `45 the oathbreaker`: the knight takes you into the line, which still advances the
crypt's quest (`CRY1KNGT`), but node 40 and its *order's word* reply are never reached, so a Templar oathbreaker cannot
move the line forward with the order's word.

Map changes need a save that has not entered the Doomed Plateau; the dialogue reaches any save. Run after
build_crypt_tide.py. A rerun is a no-op.

    python tools/build_crypt_oathbreaker.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH, multi, activate, deactivate, relay, exists, if_action, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, UT, TIDE, VARS, SWORN, name_of, add_cat, target, say, modify
from build_crypt_master import flag_value, MASTER_CK, INSTRUMENT_CK
from build_crypt_tide import call_report

OATHBREAKER = VARS + "Fixt Oathbreaker"
SWORN_CK = "Fixt sworn to the Bonecaller"
STRUCK = "Fixt Bonecaller struck"
BROKEN_OFF = "Fixt the oath is broken off"
DEAD = ["Plateau Dead", "crypt undead", "Fixt breach dead", "Revenant Sergeant", "Bonewright", "Bonewright Risen"]
BERSERK = "Player,Player Friend,Scripted Custom 1,Scripted Custom 2"
NODE = "45 the oathbreaker"
NODE_TEXT = ("<He does not lower his blade.> You knelt to that thing, and then you cut it down. I do not know which of those you "
             "meant. Fight beside us if you will. Do not ask the order for anything more.")
JOIN_REPLIES = ["Yes, I am a Knight Templar.", "<Lie> Yes, I am a Knight Templar.", "No, but I must help you protect the relic. Let me pass."]
for s in (NODE_TEXT,):
    assert "--" not in s and chr(8212) not in s


def flat(action):
    return B(*action).rstrip(CR)


def at_least_one(attr):
    return ("CIsGreaterThanOrEqual", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", attr)])), ("Operator", ""),
                                      ("Operand2", ("CConstant", [("Constant Value", "1")]))])


# ---------------------------------------------------------------- the flag
def build_files():
    rel = "Resources/" + OATHBREAKER + ".DerivedCharacterAttribute"
    if (lhbuild.FX / rel).exists():
        return 0
    t = lhbuild.read("Resources/" + TIDE + ".DerivedCharacterAttribute")
    assert t.count("Crypt War Tide") == 2
    lhbuild.write_map(rel, t.replace("Crypt War Tide", "Fixt Oathbreaker"))
    register([rel])
    return 1


# ---------------------------------------------------------------- the Plateau
def build_plateau():
    t = lhbuild.read(MAP)
    if "Name=" + BROKEN_OFF + CR in t:
        return 0
    # 1. striking it is marked, so a death to the knights is not a betrayal
    fights = [q for q in parts(t) if name_of(q) == "Fixt Bonecaller fights"][0]
    m = re.compile(r"Item Count=(\d+)\r\n").search(fights, fights.index("CMultipleActionsAction"))
    t = t.replace(fights, fights[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + "Action=" + flat(activate(STRUCK)) + CR +
                  fights[m.end():], 1)
    # 2. its death breaks the oath off, when the player was sworn and struck it
    gen = [q for q in parts(t) if name_of(q) == "Fixt Bonecaller generator"][0]
    k = gen.index("New Destroyed Action=CMultipleActionsAction")
    m = re.compile(r"Item Count=(\d+)\r\n").search(gen, k)
    hook = if_action(exists(SWORN_CK), if_action(exists(STRUCK), relay(BROKEN_OFF)))
    t = t.replace(gen, gen[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + "Action=" + flat(hook) + CR + gen[m.end():], 1)
    # 3. the dead it held, every kind of them, as the truce's end names them
    ends = [q for q in parts(t) if name_of(q) == "Fixt truce ends"][0]
    named = set(re.findall(r"Entity Name=([^\r]*)", ends))
    assert set(DEAD) <= named, set(DEAD) - named
    berserk = [a for n in DEAD for a in (add_cat(n, "Enemy"), target(n, BERSERK), ("CGoToCombatAction", [("Enemy Name", n)]))]
    act = multi([deactivate(SWORN_CK), deactivate(MASTER_CK), deactivate(INSTRUMENT_CK),
                 modify(SWORN, "-1", "Sworn to the Bonecaller"), flag_value(OATHBREAKER, "1"),
                 modify(TIDE, "1", "Crypt war tide"), call_report()] + berserk +
                [say("The Bonecaller falls, and the oath falls with it. Its dead have no master now, and they turn on everything "
                     "that moves: the knights, you, and each other.")])
    x, y = (int(v) for v in re.search(r"(?m)^\t\t\tPosition X=(-?\d+)\r\n(?:.*\r\n)*?\t\t\tPosition Y=(-?\d+)", fights).groups())
    t = lhbuild.add_parts(t, [lhbuild.checker(STRUCK, x, y + 100), lhbuild.relay_part(BROKEN_OFF, act, x + 20, y + 100)])
    lhbuild.write_map(MAP, t)
    register([MAP])
    return 1


# ---------------------------------------------------------------- the garrison
def build_garrison():
    t = lhbuild.read(UT)
    if "Node ID=" + NODE + CR in t:
        return 0
    i = t.index("Node ID=10 relic" + CR)
    end = t.index(DASH, i)
    node = t[i:end]
    sworn_gate = flat(("CExpressionAction", [("Expression", at_least_one(SWORN)), ("Character to get attributes from", "$Instigator")]))
    assert node.count(sworn_gate) == 3, node.count(sworn_gate)
    either = flat(("CExpressionAction", [("Expression", ("COR", [("Operand1", at_least_one(SWORN)), ("Operator", ""),
                                                                  ("Operand2", at_least_one(OATHBREAKER))])),
                                         ("Character to get attributes from", "$Instigator")]))
    new_node = node.replace(sworn_gate, either)
    # copies of the three join replies, for the oathbreaker only, going to the new node
    copies = ""
    for text in JOIN_REPLIES:
        r = new_node.index("Reply Text=" + text + CR)
        s = new_node.rindex(CR + CR, 0, r) + 2 * len(CR)
        e = new_node.find(CR + CR, r)
        e = len(new_node) if e < 0 else e
        reply = new_node[s:e]
        assert reply.startswith("Requirement=") and "Go to node ID=40 knight" + CR in reply + CR, reply[:200]
        c = reply.index("Custom Requirement=")
        ce = balanced(reply, c)
        reply = reply[:c] + "Custom Requirement=" + B("CActionExpression", [("Action", ("CExpressionAction", [
            ("Expression", at_least_one(OATHBREAKER)), ("Character to get attributes from", "$Instigator")]))]).rstrip(CR) + reply[ce:]
        reply = reply.replace("Go to node ID=40 knight", "Go to node ID=" + NODE, 1)
        copies += reply.rstrip(CR) + CR + CR
    last = new_node.index("Reply Text=" + JOIN_REPLIES[-1] + CR)
    after = new_node.find(CR + CR, last)
    new_node = new_node[:after + 2 * len(CR)] + copies + new_node[after + 2 * len(CR):]
    t = t[:i] + new_node + t[end:]
    # the new node: into the line, the quest moves on, no order's word
    quest = ("CActivateQuestStateAction", [("Quest", "Levels/4 Crypt/Quests/Release the Doomed Knights from their torment"), ("State", "CRY1KNGT")])
    n45 = lhbuild.node(NODE, NODE_TEXT, [{"text": "Then I will fight where you can see me. Where is Jehanne?", "go": "", "action": quest,
                                          "default": True}])
    assert t.endswith("}" + CR)
    t = t[:-len("}" + CR)] + CR + DASH + CR + n45.rstrip(CR) + CR + "}" + CR
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / UT).write_bytes(t.encode("latin-1"))
    register([UT])
    return 1


def main():
    n = build_files() + build_plateau() + build_garrison()
    print("build_crypt_oathbreaker: %d file(s) changed" % n)


if __name__ == "__main__":
    main()
