"""The crypt captains test the master: the Sergeant wants a deed, the Bonewright takes a price.

Asked after 0.99.69: "for the other captains after the deadcaller - what actually challenges the player. It feels like
if we're a necromancer we just talk to them and everything is ok." It did: Tribal 80 knelt the Bonewright in one click, and
Charisma 9 or Speech 100 knelt the Sergeant, so a Necromancer with the stats never fought or paid for either. The
maintainer's call: "do the deeds and price".

* **The Sergeant wants a deed.** Its Charisma and Speech replies now also need the war tide at -5 or lower: the oath's -3
  and two more steps toward the dead, from a knight group wiped (-1 each), Jehanne's fall (-2) or the Bonewright bound
  (-1). Until then a new reply, "Hear me out.", gets `403 the sergeant waits`: break some of the line first, or duel now.
  The tide is a player variable, so the gate reads on any save.
* **The Bonewright takes a price.** Its Tribal 80 reply no longer kneels it. It names the price
  (`423 the bonewright's price`): it raises with your mana. Take it and you get the choice as before; or duel; or leave.
  Binding it, by either road, takes half your current mana and stops mana regeneration for ten minutes (a timed -100%
  Mana Replenishment Rate). The bot showed a timed modifier survives a reload, follows you across maps and clears itself.
  It replaced a permanent tenth of Mana Capacity, which made no sense for a captain that serves you. The take is
  CMultiply(0.5, CExpressionManaRemaining), so it never asks for more than you have (an amount above current takes
  nothing), and the cost is printed so the player sees it.

Dialogue only, so every save. Runs after build_captain_icons_069.py and before build_deadcaller_name_068.py (the re-split
resets the tree Names). Rerun is a no-op.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, multi, activate, relay, balanced
import build_crypt_bonecaller_068 as bc

TREE = "Resources/Levels/4 Crypt/Dialog/The Crypt Captains.DialogTree"
TIDE = "Derived Character Attributes/Game Scripting Variables/Crypt War Tide"
REGEN = "Derived Character Attributes/Mana Replenishment Rate"
REGEN_STOP = "600"
DEED = "-5"
S_CHALLENGE, S_WAITS = "400 the sergeant challenged", "403 the sergeant waits"
B_CHALLENGE, B_YIELDS, B_PRICE = "420 the bonewright challenged", "421 the bonewright yields", "423 the bonewright's price"
B_KNELT = "Fixt Bonewright knelt"
TRIBAL_REPLY = "Reply Text=This ground answers the better hand. That is mine now."
S_DUEL_REPLY = "Reply Text=Then I will put you on your knees."
B_DUEL_REPLY = "Reply Text=Then I will take this ground from you."
YIELDS_OLD = "Text=It might. I would rather not learn which of us it chooses. I am yours, or I am nothing. Choose."
YIELDS_NEW = "Text=Then I am yours, or I am nothing. Choose."
BOUND_OLD = "Reply Text=Raise them for me." + CR + "Go to node ID=426 the bonewright bound" + CR + "Custom Action=" + B(*relay("Fixt Bonewright bound"))


def tide(op, value):
    return B(op, [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", TIDE)])), ("Operator", ""),
                  ("Operand2", ("CConstant", [("Constant Value", value)]))])


def bind_cost():
    """Binding the Bonewright: half your current mana now, and no regeneration for ten minutes. Both roads pay it."""
    take = ("CTakeManaFromCharacterAction", [
        ("Character to take mana from", "$instigator"),
        ("Amount of mana to take", ("CMultiply", [("Operand1", ("CConstant", [("Constant Value", "0.5")])), ("Operator", ""),
                                                  ("Operand2", ("CExpressionManaRemaining", []))])),
        ("Expression Context", "$Instigator")])
    stop = ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", "The Bonewright's share"), ("Modification is permanent", "0"), ("Character to modify", "Player#1-9#"),
        ("Modifiers", ("Array", [("Item Count", "1"), ("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", ("CConstant", [("Constant Value", "-100")])), ("Modification amount is a percent", "1"),
            ("Allow Accumulation", "1"), ("Derived character attribute to modify", REGEN)]))])),
        ("OPTIONAL Duration", ("CConstant", [("Constant Value", REGEN_STOP)])), ("Expression Context", "$Instigator")])
    told = ("CPrintCombatTextAction", [("Text to print", "The Bonewright raises with your mana: half of it is gone, and none returns for ten minutes."),
                                       ("Character to show text to", "Player1"), ("Emphasize", "1"), ("Suppress Duplicates", "0")])
    return multi([relay("Fixt Bonewright bound"), take, stop, told])


def span(t, nid):
    """(start, end) of a node's block: from its Node ID line to the next separator or the tree's end."""
    a = t.index(CR + "Node ID=" + nid + CR) + len(CR)
    e = t.find(CR + bc.DASH + CR, a)
    return a, (e + len(CR) if e >= 0 else t.rindex("}" + CR))


def reply_action(block, reply_line):
    """The Custom Action block of the reply whose text line is `reply_line`, verbatim."""
    k = block.index(reply_line + CR)
    a = block.index("Custom Action=", k) + len("Custom Action=")
    assert block.index("Custom Action=", k) < block.find(CR + CR, k)
    return block[a:balanced(block, a)] + CR


def sergeant(t):
    a, e = span(t, S_CHALLENGE)
    blk = t[a:e]
    for req in ("CH 9+", "Speech moreequal 100"):
        old = "Requirement=" + req + CR + "Reply Text="
        assert blk.count(old) == 1, req
        blk = blk.replace(old, "Requirement=" + req + CR + "Custom Requirement=" + tide("CIsLessThanOrEqual", DEED) + "Reply Text=")
    duel = reply_action(blk, S_DUEL_REPLY)
    hear = (CR + "Requirement=!None" + CR + "Custom Requirement=" + tide("CIsGreaterThan", DEED) + "Reply Text=Hear me out." + CR +
            "Go to node ID=" + S_WAITS + CR)
    k = blk.index("Requirement=!None" + CR + S_DUEL_REPLY)
    blk = blk[:k - len(CR)] + hear + blk[k - len(CR):]
    t = t[:a] + blk + t[e:]
    waits = build_node(S_WAITS, "Not while that line holds. Break some of it, and I will listen. Or put me on my knees now.", [
        {"text": "Then I will put you on your knees.", "go": "402 the sergeant draws", "raw_action": duel, "icon": "Fight Icon"},
        {"text": "I will be back.", "go": "", "default": True}])
    return t, waits


def bonewright(t):
    a, e = span(t, B_CHALLENGE)
    blk = t[a:e]
    k = blk.index(TRIBAL_REPLY + CR)
    old_go = "Go to node ID=" + B_YIELDS + CR
    g = blk.index(old_go, k)
    c = g + len(old_go)
    assert blk.startswith("Custom Action=", c)
    end = balanced(blk, c + len("Custom Action=")) + len(CR)
    assert "Fixt Bonewright knelt" in blk[c:end]
    blk = blk[:g] + "Go to node ID=" + B_PRICE + CR + blk[end:]
    duel = reply_action(blk, B_DUEL_REPLY)
    t = t[:a] + blk + t[e:]
    assert t.count(CR + YIELDS_OLD + CR) == 1
    t = t.replace(CR + YIELDS_OLD + CR, CR + YIELDS_NEW + CR)
    assert t.count(BOUND_OLD) == 2, "the two Raise them for me replies (421 yields, 425 kneels)"
    t = t.replace(BOUND_OLD, BOUND_OLD[:-len("Custom Action=" + B(*relay("Fixt Bonewright bound")))] + "Custom Action=" + B(*bind_cost()))
    node = build_node(B_PRICE, "It might. The ground answers whoever feeds it. If I raise for you, I raise with what is "
                                 "yours.", [
        {"text": "Take it.", "go": B_YIELDS, "action": activate(B_KNELT)},
        {"text": "Then I will take this ground from you.", "go": "422 the bonewright rises", "raw_action": duel, "icon": "Fight Icon"},
        {"text": "Not yet.", "go": "", "default": True}])
    return t, node


def build_node(nid, text, replies):
    """lhbuild.node, plus `raw_action`: a Custom Action block copied verbatim from another reply."""
    out = "Node ID=" + nid + CR + "Text=" + text + CR + "Should Have Voiceover=0" + CR
    for r in replies:
        out += CR + "Requirement=!None" + CR + "Reply Text=" + r["text"] + CR + "Go to node ID=" + r.get("go", "") + CR
        if "action" in r:
            out += "Custom Action=" + B(*r["action"])
        if "raw_action" in r:
            out += "Custom Action=" + r["raw_action"]
        if "icon" in r:
            out += "Icon=" + r["icon"] + CR
        if r.get("default"):
            out += "Is Default Reply=1" + CR
    return out


def build_tree():
    t = lhbuild.read(TREE)
    if CR + "Node ID=" + S_WAITS + CR in t:
        return 0
    t, waits = sergeant(t)
    t, price_node = bonewright(t)
    assert t.endswith("}" + CR)
    t = t[:-len("}" + CR)] + bc.DASH + CR + waits + bc.DASH + CR + price_node + "}" + CR
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return 1


def main():
    n = build_tree()
    print("captain trials:", n, "tree changed")
    if n:
        print("re-split:", bc.build_split(), "trees")


if __name__ == "__main__":
    main()
