"""Bernat's camp, from play on 0.99.52. Reported: "piere is buried in the rocks. The merchant also has stage directions in his
dialog you can already see, they aren't needed. The guard I can talk to doesn't sound right".

Reading the save behind that report turned up two more:

- **The wrong bottle.** The errand checked and removed `Inventory Items/Potion`, and the engine takes the first stack whose
  base is that item (`0x0042a7c0`, docs/engine-notes.md), so the user's Potion of Master Thievery went. No check can ask
  for a healing potion (docs/after-1.0.md, "Healing potions a script can ask for"). The reply now says what it costs: any
  potion. Two more ways in: a Divine skill of 50 mends the arm for nothing, and an evil one sells Bernat the potion for 200
  gold at -50 karma, for a colder answer (`31 Fixt peire sold`).
- **Paid twice.** The heal paid `Bernat gets out XP`, the 600 meant for his departure. The heal now pays nothing.

And the writing, approved 2026-11-29:

- Bernat's three stage directions come out; the player can see the coat, the fire and the man standing up.
- His thanks drops "Take something off my stock at what it cost me", which nothing implemented.
- Peire's wound is "no use to him" rather than "has not closed", since a wound open six weeks would have killed him.
- Guilhem's line is rewritten, and Peire's hurt balloon, a stage direction alone, gets a spoken line.

Peire's spawn point moves from (2175,555), between two stalagmites, to (2175,605): still north of the fire, as the camp is
laid out so nobody can be reached from the south.

The tree is dialogue, so every save. Peire's position is a map edit: only a cave not yet entered. A rerun is a no-op.

    python tools/build_bernat_camp.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH, multi, activate
from build_shrine_repairs import register
from build_sahar_road_north import cand

TREE = "Resources/Levels/Wilderness/Dialog/Bernat.DialogTree"
MAP = "Levels/Wilderness Maps/Abandoned Cave.zax"
TREATED = "peire has been treated"
OLD_REPLY = "Your man by the fire is hurt. I have a draught that will help him."
MARK = "Let me see the arm. I can mend it."

TEXTS = {
    "1 conversation start": (
        "Hold! Hold, Guilhem, it is on two legs. You are the first thing up that tunnel in six weeks that was not a wolf. "
        "Bernat Sicre, of Toulouse. Cloth."),
    "30 peire": (
        "...His name is Peire. A wolf had his arm the second week, and it has been no use to him since. That was decent of "
        "you, messire. We have had little cause to hope these last weeks."),
    "40 the road": (
        "Open? Guilhem! The road is open! ...I will not ask how you know. Six weeks paying two men and nothing to show the "
        "shepherds in the spring, and I am going before it shuts again. Here: gold, and a book I took in trade at Foix. I "
        "cannot read it, and you should not sell it for less than it is worth. Go carefully up there. I am going carefully "
        "down."),
    "50 guilhem": "Not me, friend. Bernat pays me to watch that tunnel, and he does the talking. Go on.",
    "51 peire": "Wolf. Second week. The arm is no use to me like this.",
    "52 peire healed": "The arm holds. My thanks.",
}
SOLD = ("31 Fixt peire sold",
        "Two hundred. For one flask, from a stranger who walked in out of the dark. ...Here. Give it to him, and do not ask "
        "me to call it decent.")
for v in list(TEXTS.values()) + [SOLD[1]]:
    assert chr(8212) not in v and "--" not in v and "<" not in v

POTION = "Inventory Items/Potion"


def expr(action):
    return B("CActionExpression", [("Action", action)])


HAS_POTION = expr(("CActionCheckForInventoryItem", [("Who to give check", "$instigator"), ("Inventory Item To Check For", POTION)]))
NOT_TREATED = B("CExpressionNot", [("Operand1", ("CActionExpression", [("Action", (
    "CCheckExistenceAction", [("Name To Check For", TREATED), ("Desired Minimum Count", "1")]))]))])
DIVINE = B("CIsGreaterThanOrEqual", [("Operand1", ("CVariableSkill", [("Skill", "Skills/Divine")])), ("Operator", ""),
                                     ("Operand2", ("CConstant", [("Constant Value", "50")]))])
REMOVE = ("CActionRemoveInventoryItem", [("Who to remove from", "$instigator"), ("Inventory Item To remove", POTION)])
HEAL_FX = ("CSpawnEffectAction", [
    ("Explosion Model", "Spell Effects/Hits and Effects/Heal/Heal"), ("Location Entity", "Peire"),
    ("Make effect a child of the location entity", "1"), ("X Offset", "0"), ("Y Offset", "0"), ("Height Offset", "0"),
    ("Play Default Sound", "1"), ("Action to execute After Effect", "")])
KARMA = ("CAddCharacterModifierToCharacterAction", [
    ("Modifier Description", ""), ("Modification is permanent", "0"), ("Character to modify", "$Instigator"),
    ("Modifiers", ("Array", [("Item Count", "1"), ("Modifier", ("CCharacterModifierDerivedAttribute", [
        ("Modification Amount", ("CConstant", [("Constant Value", "-50")])), ("Modification amount is a percent", "0"),
        ("Allow Accumulation", "1"), ("Derived character attribute to modify", "Derived Character Attributes/Karma")]))])),
    ("OPTIONAL Duration", ""), ("Expression Context", "$Instigator")])
PAY = ("CGiveMoneyToAllPlayersAction", [("Value to give", "200")])


def reply(text, creq, go, action, icon):
    return ("Requirement=!None" + CR + "Custom Requirement=" + creq + "Reply Text=" + text + CR + "Go to node ID=" + go + CR +
            "Custom Action=" + B(*action) + "Icon=" + icon)


NEW_REPLIES = (CR + CR).join([
    reply("Your man is hurt. He can have one of my potions.", cand(HAS_POTION, NOT_TREATED), "30 peire",
          multi([REMOVE, activate(TREATED)]), "Quest Icon"),
    reply(MARK, cand(DIVINE, NOT_TREATED), "30 peire", multi([HEAL_FX, activate(TREATED)]), "Attribute Icon"),
    reply("I have a potion. It will cost you two hundred gold.", cand(HAS_POTION, NOT_TREATED), SOLD[0],
          multi([REMOVE, PAY, KARMA, activate(TREATED)]), "Barter Skill Icon"),
])


def build_tree(t):
    for nid, text in TEXTS.items():
        m = re.search(r"Node ID=" + re.escape(nid) + r"\r\nText=([^\r\n]*)\r\n", t)
        assert m, nid
        t = t[:m.start(1)] + text + t[m.end(1):]
    blocks = t.split(CR + CR)
    hits = [i for i, b in enumerate(blocks) if "Reply Text=" + OLD_REPLY + CR in b]
    assert len(hits) == 7, len(hits)
    for i in hits:
        b = blocks[i]
        assert b.startswith("Requirement=!None" + CR + "Custom Requirement=CAND") and "Bernat gets out XP" in b, b[:200]
        assert b.endswith("Icon=Quest Icon") or b.endswith("Icon=Quest Icon" + CR), b[-60:]
        blocks[i] = NEW_REPLIES + (CR if b.endswith(CR) else "")
    t = (CR + CR).join(blocks)
    # 31 answers the sale and offers what 30 offers.
    m = re.search(r"Node ID=30 peire\r\nText=[^\r\n]*\r\nShould Have Voiceover=0\r\n(.*?)(?=" + DASH + ")", t, re.S)
    assert m
    sold = "Node ID=" + SOLD[0] + CR + "Text=" + SOLD[1] + CR + "Should Have Voiceover=0" + CR + m.group(1)
    t = t[:m.end()] + DASH + CR + sold + t[m.end():]
    return t


def main():
    done = []
    t = lhbuild.read(TREE)
    if MARK not in t:
        t = build_tree(t)
        assert "Bernat gets out XP" in t and t.count("Bernat gets out XP") == 1, t.count("Bernat gets out XP")
        assert t.count("Reply Text=" + MARK + CR) == 8 and OLD_REPLY not in t
        assert not re.search(r"Custom Action=\S+\r\nCustom Action=", t)
        assert t.count(CR) == t.count(chr(10)) and CR * 3 not in t
        (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
        done.append(TREE)
    z = lhbuild.read(MAP)
    old = "Model=Editor/Enemy Generator Spot" + CR
    m = re.search(r"New Name=Peire\r\n.*?Position X=2175\r\n(\t*)Position Y=(\d+)\r\n", z, re.S)
    assert m and m.group(0).count("Level Part=") == 0 and old in m.group(0)
    if m.group(2) == "555":
        z = z[:m.start(2)] + "605" + z[m.end(2):]
        lhbuild.write_map(MAP, z)
        done.append(MAP)
    else:
        assert m.group(2) == "605", m.group(2)
    if done:
        register(done)
    print("bernat camp:", done)


if __name__ == "__main__":
    main()
