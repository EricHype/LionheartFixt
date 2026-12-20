"""The relic's guards do not let a hostile player walk away. 0.99.68.

Reported on 0.99.67: "The knights when I went to get the lance in the lower levels gave me the option to leave peacefully.
If I've already become hostile their challenge should only end in combat." The player had sworn to the Bonecaller as its
master and killed Jehanne and her knights on the Plateau, then the Burial Chamber's `UndeadTemplar2` challenge (vanilla
nodes `01 Conversation Start` and `03 Return Dialogue`) still offered *"I mean no harm to the relic."* (on to the join
offer) and *"I will leave. Goodbye."*.

Both replies now ask that the player is not hostile. Requirement cans do not cross levels, so the gate is inline, in the
shape the garrison tree (`UndeadTemplar.DialogTree`, node 10) already uses, read off the player:

    hostile = (Fixt Sworn to the Bonecaller >= 1 and Fixt Oathbreaker < 1)
              or Fixt Crypt Line Broken >= 1
              or Fixt Jehanne Fallen >= 1

`>= 1`, never `== 1`: swearing twice leaves Sworn at 2, and the oath's break takes off only 1. An oathbreaker is not
hostile here, since the garrison takes them back. `Fixt Jehanne Fallen` is a new player variable; the Plateau sets it when
Jehanne dies (another builder). The fight reply stays the default, so a hostile player has only that.

Dialogue only: reaches every save. A rerun is a no-op.

    python tools/build_relic_guard_hostile.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH
from build_shrine_repairs import register
from build_crypt_front import VARS, SWORN, TIDE

TREE = "Resources/Levels/4 Crypt/Dialog/UndeadTemplar2.DialogTree"
OATHBREAKER = VARS + "Fixt Oathbreaker"
LINE = VARS + "Fixt Crypt Line Broken"
JEHANNE = VARS + "Fixt Jehanne Fallen"
NODES = ["01 Conversation Start", "03 Return Dialogue"]
PEACEFUL = ["I mean no harm to the relic.", "I will leave. Goodbye."]


def compare(cls, attr):
    return (cls, [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", attr)])), ("Operator", ""),
                  ("Operand2", ("CConstant", [("Constant Value", "1")]))])


def either(a, b):
    return ("COR", [("Operand1", a), ("Operator", ""), ("Operand2", b)])


HOSTILE = either(either(("CAND", [("Operand1", compare("CIsGreaterThanOrEqual", SWORN)), ("Operator", ""),
                                  ("Operand2", compare("CIsLessThan", OATHBREAKER))]),
                        compare("CIsGreaterThanOrEqual", LINE)),
                 compare("CIsGreaterThanOrEqual", JEHANNE))
GATE = "Custom Requirement=" + B("CActionExpression", [("Action", ("CNotAction", [("Action", ("CExpressionAction", [
    ("Expression", HOSTILE), ("Character to get attributes from", "$Instigator")]))]))]).rstrip(CR)


def build_files():
    rel = "Resources/" + JEHANNE + ".DerivedCharacterAttribute"
    if (lhbuild.FX / rel).exists():
        return 0
    t = lhbuild.read("Resources/" + TIDE + ".DerivedCharacterAttribute")
    assert t.count("Crypt War Tide") == 2
    lhbuild.write_map(rel, t.replace("Crypt War Tide", "Fixt Jehanne Fallen"))
    register([rel])
    return 1


def build_tree():
    t = lhbuild.read(TREE)
    if "Fixt Jehanne Fallen" in t:
        return 0
    lines_before = t.count("\n")
    assert lines_before == t.count(CR), "tree is not CRLF"
    for nid in NODES:
        i = t.index("Node ID=" + nid + CR)
        end = t.find(DASH, i)
        end = len(t) if end < 0 else end
        node = t[i:end]
        for text in PEACEFUL:
            key = "Requirement=!None" + CR + "Reply Text=" + text + CR
            assert node.count(key) == 1, (nid, text, node.count(key))
            node = node.replace(key, "Requirement=!None" + CR + GATE + CR + "Reply Text=" + text + CR, 1)
        assert node.count(GATE) == 2
        t = t[:i] + node + t[end:]
    assert t.count("\n") == t.count(CR)
    assert t.count(GATE) == 4
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    register([TREE])
    return 1


def main():
    n = build_files() + build_tree()
    print("build_relic_guard_hostile: %d file(s) changed" % n)


if __name__ == "__main__":
    main()
