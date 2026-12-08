"""Montaillou's informers pay in karma. Asked of the shepherd and the church: "there doesn't appear to be much evil roleplay
here", then "yes, witch report costs karma too, build it".

Vanilla planned this and left it as notes: `Action work in progress=(Negative Karma once only plus Inquisitor Faction
bonuses maybe)` on taking the mayor task, and faction notes on every report. Nothing implemented them, and the one cruel
reply the shepherd has, taking his last coin, cost nothing.

- **The shepherd's coin.** "Just give me the gold and spare me the sob story." is -50 karma, Bernat's sale's scale.
- **The reports.** Every completion of `Find the Witch for the Inquisitor` and `Talk with The Mayor for the Inquisitor` in
  Fournier's tree (11, all of them in the game) is -50 karma first, guarded by the quest not being complete, since three
  of the reply shapes are gated by a requirement alone and could be taken again. Charged on the report rather than on
  accepting the mayor task, as the note asked: a player who takes the task and never reports has betrayed nobody.
- **Selling Maury.** He confides twice, `131 careful` (the clerk hears only the weather) and `250 Maury Confides` (the
  Cathars are wise); either sets `Fixt Maury Confided`. Fournier's three hubs then offer him up, once (`Fixt Maury Sold`),
  for `41 Fixt maury`: the mayor report's 250 XP marker, -100 karma, and Maury taken. The hamlet is another map, so the
  arrest is `COtherMapAction`s: Maury deleted, and his son Henri's click swapped from his tree to a balloon,
  `2 Fixt father taken`, since his talk lives in a generator a map edit would not reach.

Then "What about evil that doesn't benefit the inquisition?", and "build both":

- **Blackmailing the mayor.** `90 Task 6` offers magic items for Beatrice; the blackmail takes 300 gold at -75 karma
  (`91 Fixt blackmail`), once (`Fixt Mayor Blackmailed`), and still starts the quest, so the reward can be had as well.
- **Blackmailing Na Roqua.** `300 confront the weird woman 3`, reached once the seer has named her Druj, gets an
  ungated sibling of the Speech 80 confession: one random miscellaneous item at her shop's level, -75 karma, and
  `witch hates you`, her own hostile greeting. Her apology is closed to a blackmailer (`Fixt Druj Blackmailed`), and so
  are all nine replies that open her shop, the burned hamlet's included.

Lines approved 2026-11-29. All of it is dialogue, so every save, with the confidence heard after install. A rerun is a
no-op.

    python tools/build_montaillou_karma.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi
from build_shrine_repairs import register
from build_sahar_road_north import cand, var_is, set_var, node_span, append_nodes, VARS
from build_crossroads_standard import forget_specifier, specifier

DLG = "Resources/Levels/3 Montaillou/Dialog/"
SHEPHERD = DLG + "shepherd.DialogTree"
FOURNIER = DLG + "MontailluInquisitor.DialogTree"
SON_PATH = "Levels/3 Montaillou/Dialog/Shepherd's Son"
SON = "Resources/" + SON_PATH + ".DialogTree"
HAMLET = "3 Montaillou/01 Hamlet Exterior"
QUESTS = "Levels/3 Montaillou/Quests/"
WITCH = QUESTS + "Find the Witch for the Inquisitor"
MAYOR = QUESTS + "Talk with The Mayor for the Inquisitor"
CONFIDED = "Fixt Maury Confided"
SOLD = "Fixt Maury Sold"
NEW_VARS = {CONFIDED: "Maury the shepherd has confided his Cathar sympathies to the player.",
            SOLD: "the player has named Maury the shepherd to Fournier."}

EXTORT = "Reply Text=Just give me the gold and spare me the sob story." + CR
CONFIDES = ["Reply Text=You look at the church door every time you say the Bishop's name." + CR,
            "Reply Text=Sounds like a wise doctrine." + CR]
HUBS = {"20 Audience": "Reply Text=I must be going. Goodbye." + CR,
        "200 Pleasant Audience": "Reply Text=I must be going. Goodbye." + CR,
        "02 Return Dialogue": "Reply Text=I must go. Goodbye." + CR}
REPORT = "The shepherd, Pierre Maury. He tells your clerk the weather, and he tells strangers the Cathars are wise."
NODE = "41 Fixt maury"
TEXT = ("Maury. He is already written down, under the weather. He will be written down again. The Church does not pay "
        "for souls, child, but it remembers who brings them in.")
MAYOR_TREE = DLG + "mayor.DialogTree"
WITCH_TREE = DLG + "weirdwoman.DialogTree"
MAYOR_PAID = "Fixt Mayor Blackmailed"
DRUJ_PAID = "Fixt Druj Blackmailed"
NEW_VARS.update({MAYOR_PAID: "the player has blackmailed the mayor over Beatrice.",
                 DRUJ_PAID: "the player has blackmailed Na Roqua over her past as Druj."})
BLACKMAIL = "Keep your magic. Pay me, or the Bishop hears this story before supper."
MAYOR_NODE = "91 Fixt blackmail"
MAYOR_TEXT = ("Three hundred, and it is all I keep in the house. Take it, and for pity's sake find her anyway. You cannot "
              "sell my secret twice if the Inquisition burns her first.")
DRUJ = "Your flock thinks you a saint. I wonder what they would think of Druj."
DRUJ_NODE = "300 Fixt druj blackmailed"
DRUJ_TEXT = "They would think what you told them, and you would tell it well. Very well. Take it, and do not come back to my fire."
APOLOGY = "Reply Text=I apologize for my previous remarks, words spoken that I would take back if I could." + CR
SON_NODE = "2 Fixt father taken"
SON_TEXT = "They took my father to the church. He only ever talked about sheep."
MARK = "Reply Text=" + REPORT + CR
for v in (REPORT, TEXT, SON_TEXT, BLACKMAIL, MAYOR_TEXT, DRUJ, DRUJ_TEXT):
    assert chr(8212) not in v and "--" not in v and "<" not in v


def karma(amount):
    return ("CAddCharacterModifierToCharacterAction", [
        ("Modifier Description", ""), ("Modification is permanent", "0"), ("Character to modify", "$Instigator"),
        ("Modifiers", ("Array", [("Item Count", "1"), ("Modifier", ("CCharacterModifierDerivedAttribute", [
            ("Modification Amount", ("CConstant", [("Constant Value", str(amount))])), ("Modification amount is a percent", "0"),
            ("Allow Accumulation", "1"), ("Derived character attribute to modify", "Derived Character Attributes/Karma")]))])),
        ("OPTIONAL Duration", ""), ("Expression Context", "$Instigator")])


def add_action(t, anchor, action):
    """Give a reply with no Custom Action one, after its Go to line."""
    assert t.count(anchor) == 1, anchor
    i = t.index(anchor) + len(anchor)
    go = t.index(CR, i) + len(CR)
    assert t[i:].startswith("Go to node ID=") and not t[go:].startswith("Custom Action="), t[i:i + 200]
    return t[:go] + "Custom Action=" + B(*action) + t[go:]


def build_shepherd():
    t = lhbuild.read(SHEPHERD)
    if "Game Scripting Variables/" + CONFIDED in t:
        return []
    i = t.index(EXTORT)
    k = t.index("Custom Action=CMultipleActionsAction" + CR, i)
    m = re.compile(r"Item Count=2\r\n(\t*)Action=CGiveMoneyToAllPlayersAction").search(t, k)
    assert m and m.start() - k < 200
    t = t[:m.start()] + "Item Count=3" + CR + m.group(1) + "Action=" + B(*karma(-50)) + t[m.start() + len("Item Count=2" + CR):]
    for a in CONFIDES:
        t = add_action(t, a, set_var(CONFIDED))
    return [SHEPHERD] if write(SHEPHERD, t) else []


COMPLETE = re.compile(r"CSetQuestSatusToCompletedAction\r\n\t*\{\r\n\t*Quest=(" + re.escape(WITCH) + "|" + re.escape(MAYOR) +
                      r")\r\n\t*\}\r\n")


def charged(m):
    q = m.group(1)
    guard = ("CIfAction", [("If", ("CNotAction", [("Action", ("CIsQuestCompletedAction", [("Quest", q)]))])),
                           ("Then", karma(-50)), ("Else", ""), ("Return failure if the If failes", "0")])
    return B(*multi([guard, ("CSetQuestSatusToCompletedAction", [("Quest", q)])]))


def build_fournier():
    t = lhbuild.read(FOURNIER)
    if MARK in t:
        return []
    t, n = COMPLETE.subn(charged, t)
    assert n == 11, n
    gate = cand(var_is(CONFIDED, "1"), var_is(SOLD, "0"))
    arrest = multi([
        ("CGiveExperiencePointsToAllPlayersAction", [("Get XP Frome", "Mayor"), ("Experience Points To Add", "1")]),
        karma(-100), set_var(SOLD),
        lhbuild.other_map(HAMLET, ("CDeleteAction", [("Target Name", "Maury the shepherd")])),
        lhbuild.other_map(HAMLET, forget_specifier("Henri")),
        lhbuild.other_map(HAMLET, specifier("Henri", "GetCloseThenTalk", lhbuild.balloon(SON_PATH, SON_NODE, "$trigger"))),
    ])
    reply = ("Requirement=!None" + CR + "Custom Requirement=" + gate + MARK + "Go to node ID=" + NODE + CR +
             "Custom Action=" + B(*arrest) + "Icon=Quest Icon" + CR + CR)
    for hub, goodbye in HUBS.items():
        s, e = node_span(t, hub)
        k = t.index(goodbye, s, e)
        k = t.rindex("Requirement=", s, k)
        t = t[:k] + reply + t[k:]
    t = append_nodes(t, [lhbuild.node(NODE, TEXT, [
        {"text": "I had some other questions.", "go": "20 Audience"},
        {"text": "I must be going. Goodbye.", "go": "10 Goodbye", "icon": "Exit Icon", "default": True}])])
    assert t.count(MARK) == 3
    return [FOURNIER] if write(FOURNIER, t) else []


def build_son():
    t = lhbuild.read(SON)
    if "Node ID=" + SON_NODE + CR in t:
        return []
    t = append_nodes(t, [lhbuild.node(SON_NODE, SON_TEXT, [])])
    return [SON] if write(SON, t) else []


def build_mayor():
    """`90 Task 6` asks for help in exchange for magic items. The blackmail is a sibling of "I will see what I can do.",
    with its gate and its quest activation, then pays and hands on to `100 Task 7`, which says where Beatrice is."""
    t = lhbuild.read(MAYOR_TREE)
    if "Reply Text=" + BLACKMAIL + CR in t:
        return []
    s, e = node_span(t, "90 Task 6")
    anchor = "Reply Text=I will see what I can do." + CR
    k = t.index(anchor, s, e)
    r = t.rindex("Requirement=!None" + CR, s, k)
    end = t.index(CR + CR, k) + len(CR + CR)
    block = t[r:end]
    m = re.search(r"Custom Requirement=(.*?)Reply Text=", block, re.S)
    a = re.search(r"Custom Action=CActivateQuestStateAction\r\n\{\r\nQuest=([^\r]*)\r\nState=([^\r]*)\r\n\}\r\n", block)
    assert m and a and "Beatrice checker" in m.group(1), block
    gate = cand(var_is(MAYOR_PAID, "0"), m.group(1))
    act = lhbuild.multi([("CGiveMoneyToAllPlayersAction", [("Value to give", "300")]), karma(-75), set_var(MAYOR_PAID),
                         ("CActivateQuestStateAction", [("Quest", a.group(1)), ("State", a.group(2))])])
    new = ("Requirement=!None" + CR + "Custom Requirement=" + gate + "Reply Text=" + BLACKMAIL + CR + "Go to node ID=" +
           MAYOR_NODE + CR + "Custom Action=" + B(*act) + "Icon=Quest Icon" + CR + CR)
    t = t[:end] + new + t[end:]
    t = append_nodes(t, [lhbuild.node(MAYOR_NODE, MAYOR_TEXT, [{"text": "", "go": "100 Task 7", "default": True}])])
    return [MAYOR_TREE] if write(MAYOR_TREE, t) else []


def druj_item():
    return ("CGenerateInventoryItemAction", [
        ("Number of items to generate", "1"),
        ("Level of item to generate", ("CUseCannedExpressionExpression", [
            ("Canned Expression", "Common Objects and Scripts/Generate Magic Item Level Cans/Shopkeeper Generation 1 to Mojo")])),
        ("Location", "$Instigator"), ("Location Offset", "0,0"), ("Generate Within Radius", "32.5"), ("Aspect Ratio", "0.712766"),
        ("Item List", ("CInventoryItemGeneratorMixedList", [("Items", ("Array", [("Array Count", "1"), ("Array Item", (
            "CInventoryItemGeneratorMixedListItem", [("Weighting", "1"), ("Item", ("CInventoryItemGeneratorCannedList", [
                ("Canned Item List", "Inventory/Creating Random Magic Items/All Miscellaneous Items")]))]))]))]))])


def build_druj():
    """`300 confront the weird woman 3` gets an ungated evil sibling of the Speech 80 confession. She pays one miscellaneous
    item of her shop's kind and level, and `witch hates you` puts her on `100 Weird Woman pissed return`; the shop marker
    goes off, and that node's apology is closed to a blackmailer, so the shop stays shut."""
    t = lhbuild.read(WITCH_TREE)
    if "Reply Text=" + DRUJ + CR in t:
        return []
    s, e = node_span(t, "300 confront the weird woman 3")
    k = t.index("Reply Text=What is a perfecti?" + CR, s, e)
    r = t.rindex("Requirement=!None" + CR, s, k)
    act = lhbuild.multi([druj_item(), karma(-75), set_var(DRUJ_PAID), lhbuild.activate("witch hates you"),
                         lhbuild.deactivate("have access to weird woman store")])
    new = ("Requirement=!None" + CR + "Custom Requirement=" + var_is(DRUJ_PAID, "0") + "Reply Text=" + DRUJ + CR +
           "Go to node ID=" + DRUJ_NODE + CR + "Custom Action=" + B(*act) + CR)
    t = t[:r] + new + t[r:]
    s, e = node_span(t, "100 Weird Woman pissed return")
    k = t.index(APOLOGY, s, e)
    r = t.rindex("Requirement=!None" + CR, s, k)
    assert not t[r:k].count("Custom Requirement="), t[r:k]
    t = t[:r] + "Requirement=!None" + CR + "Custom Requirement=" + var_is(DRUJ_PAID, "0") + t[r + len("Requirement=!None" + CR):]
    t = append_nodes(t, [lhbuild.node(DRUJ_NODE, DRUJ_TEXT, [])])
    # Every reply that opens her shop, in the hut and in the burned hamlet, is closed to a blackmailer.
    blocks = t.split(CR + CR)
    shut = 0
    for i, b in enumerate(blocks):
        if "Reply Text=" not in b or "CDisplayMerchantWindowAction" not in b.split("Reply Text=", 1)[1]:
            continue
        head, rest = b.split("Reply Text=", 1)
        if "Custom Requirement=" in head:
            pre, old = head.split("Custom Requirement=", 1)
            head = pre + "Custom Requirement=" + cand(var_is(DRUJ_PAID, "0"), old)
        else:
            head = head + "Custom Requirement=" + var_is(DRUJ_PAID, "0")
        blocks[i] = head + "Reply Text=" + rest
        shut += 1
    assert shut == 9, shut
    t = (CR + CR).join(blocks)
    return [WITCH_TREE] if write(WITCH_TREE, t) else []


def build_vars():
    done = []
    for name, what in NEW_VARS.items():
        rel = VARS + name + ".DerivedCharacterAttribute"
        if (lhbuild.FX / rel).exists():
            continue
        v = lhbuild.read(VARS + "Esteban Dead.DerivedCharacterAttribute").replace("Esteban Dead", name)
        v = v.replace("Description=" + CR, "Description=1 means " + what + CR)
        (lhbuild.FX / rel).write_bytes(v.encode("latin-1"))
        done.append(rel)
    return done


def write(rel, t):
    assert t.count(CR) == t.count(chr(10)) and CR * 3 not in t, rel
    assert not re.search(r"Custom Action=\S+\r\nCustom Action=", t)
    (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
    return True


def main():
    done = build_vars() + build_shepherd() + build_fournier() + build_son() + build_mayor() + build_druj()
    if done:
        register(done)
    print("montaillou karma:", done)


if __name__ == "__main__":
    main()
