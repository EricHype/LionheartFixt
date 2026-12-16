"""The Slave Pits captives, penned, and a buyer who speaks. 0.99.67.

0.97.0 (build_slave_pens.py) stood the five captives on marks the opening's actors used: Don Alfonso on the auction
stage, where the slaver stood to sell you, and the rest loose across the yard. Nothing held them. The buyer was the
opening's own Inquisitor can on its own mark, who never spoke or moved: "<Call the Inquisition's buyer over.>" gave the
captive one line, the gold appeared, and the captive vanished on the spot. A freed one vanished too.

**The pen.** The captives now stand in a row in the strip between the slave wagon's cage and the fence north-east of
it, which is open at its north-west end. The spots were checked against an in-game shot (the bot stood there) and the
map render, which agree.

**The buyer** is the man who came to buy you in the opening (SlaveMaster: he wanted proof, saw the spirit come out of
you, promised you to the Inquisition by morning, and lost you to Leonardo). He is a mercenary the Inquisition uses, not
one of them, now his own can (`Fixt Slave Buyer`, shown as *Slave Buyer*, not the opening's scene actor), standing at
the pen's mouth. Gold is gold to him, so he is there for every character, the hunted included (0.97.0 left him out for
them). The first time you deal with him, by a click or a sale, he says he knows you. A sale is his scene: he names a
price, and with Barter 30 you can haggle it up about a quarter. Then the captive has their last word.

**His hired hand** (`Fixt Buyer's Man`, the buyer's passive can on the slavers' thug model) stands beside him and walks
each sold captive to the yard's entrance, then comes back. While he is out the buyer will not close another sale.

**Mercy.** Killing a Sylvant or a goblin is now the lesser sin than selling them to the pyre: -25 karma for a Sylvant
(selling is -100), -10 for a goblin (selling is -25). The reply says so. Don Alfonso is unchanged: his family pays.

**They walk out.** A freed or sold captive walks to the yard's entrance (`From Slave Pit Exterior`) and is removed
there, or after 30 seconds if the path fails. Their talk click goes as they start walking, and every payout checks the
captive's Gone flag, so nobody is freed or sold twice (0.97.0's instant delete made that impossible; a walk does not).

New game only, as 0.97.0: the Slave Pits are in every save from the first minute. The dialogue reaches any save, but
there is nobody in an old save to speak it. A tree naming its own file hangs the loader, and so do two trees naming
each other, so the buyer's tree reaches the captives' last lines through canned objects. Run after
build_slave_pens.py. A rerun is a no-op.

    python tools/build_slave_pits_buyer.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, FX, activate, deactivate, balanced, delay, exists, multi
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import name_of, set_xy, not_
from build_crossroads_standard import forget_specifier
from build_montserrat_speakers_approach import darsh_walk
from build_inquisition_slides import VARS, flag, var_if, write_var
from build_inquisition_turns import HOSTILE
from build_slave_pens import MAP, TREE, TREE_PATH, GEN, BUYER, FOLDER, CAPTIVES, SOLD, gone_var, karma, pay

OLD_CAN = "Levels/Start Game/Character Templates/Inquisitor Buying Player"
CAN = FOLDER + "Fixt Slave Buyer"
HAND = "Fixt Buyer's Man"
HAND_CAN = FOLDER + "Fixt Buyer's Man"
HAND_MODEL = "Characters/Monsters/Thugs/Thug03Mace"
HAND_POST = "Fixt buyer's man post"
AWAY = "Fixt buyer's man away"
MET = VARS + "Fixt Slave Buyer Met"
EXIT = "From Slave Pit Exterior"
BUYER_TREE_PATH = "Levels/Wilderness/Dialog/Fixt Slave Buyer"
BUYER_TREE = "Resources/" + BUYER_TREE_PATH + ".DialogTree"
OLD_SALE = "<Call the Inquisition's buyer over.>"
SALE = "<Call the buyer over.>"
# the pen: the strip between the wagon's cage and the fence, noble nearest the mouth (pits_0.png, 2026-12-16)
SPOTS = {"noble": (740, 1271), "sylvant1": (774, 1286), "sylvant2": (807, 1301), "goblin1": (841, 1316), "goblin2": (875, 1331)}
BUYER_SPOT = (705, 1240)
HAND_SPOT = (680, 1222)
HAGGLE_REQ = "Barter moreequal 30"
HAGGLED = {"noble": 950, "sylvant": 250, "goblin": 95}
MERCY = {"sylvant": ("-125", "-25"), "goblin": ("-25", "-10")}

KNOWS = ("<He looks at you for a long moment.> I know that face. The one the spirit came out of. You cost me a fat purse "
         "that night. No matter. You carry a sword now, and I have a living to make. Gold is gold.")
PRICE = {
    "noble": "A Cardona. The priests will call him a heretic, his family will call it a ransom, and somebody gets paid twice. Seven hundred and fifty.",
    "sylvant": "Tainted. The priests take those by the head and never ask a second question. Two hundred.",
    "goblin": "A goblin. The priests burn them for practice. Seventy-five, and that is generous.",
}
HAGGLE = {
    "noble": "<Haggle.> His family will pay ten times that to whoever holds him. You know it, and so do I.",
    "sylvant": "<Haggle.> A Sylvant with the fire still in her blood. The priests will pay you double for the show.",
    "goblin": "<Haggle.> Seventy-five buys a goblin. This one talks. The priests will want to hear it.",
}
HAGGLE_SYLVANT_HIM = "<Haggle.> A Sylvant with the fire still in his blood. The priests will pay you double for the show."
CONCEDE = {
    "noble": "<He laughs.> You learned something on that stage. Nine hundred and fifty, and not a coin more.",
    "sylvant": "<He shrugs.> Two hundred and fifty. Do not make a habit of it.",
    "goblin": "<He spits.> Ninety-five. For a goblin. I must be getting old.",
}
HELLO = "Bring me something worth the walk. I pay on the spot, and I never ask where it came from."
BUSY = "<He nods toward the gate.> My man is still out with the last one. Wait."
OLD_GOBLIN = "Now a priest has come to name my price."
NEW_GOBLIN = "Now a buyer comes to name my price."
LINE_FIXES = [("and he is gone.>", "and he makes for the gate.>"),
              ("Do you know what they will do to--", "Do you know what they will do to me?")]
for s in [KNOWS, HELLO, BUSY, NEW_GOBLIN, HAGGLE_SYLVANT_HIM] + list(PRICE.values()) + list(HAGGLE.values()) + list(CONCEDE.values()):
    assert "--" not in s and chr(8212) not in s


def kind(key):
    return key.rstrip("12")


def him(key):
    return "her" if key == "sylvant2" else "him"


def talk(node, speaker):
    """A captive's node. Only canned objects may name it from the buyer's tree."""
    return lhbuild.dialog(TREE_PATH, node, speaker)


def bargain(node, speaker):
    """The buyer's node, named from the captives' tree and the map."""
    return lhbuild.dialog(BUYER_TREE_PATH, node, speaker)


def canned_path(key):
    return "Common Objects and Scripts/Fixt Captive " + key.capitalize() + " Sold"


def last_word(key):
    """The buyer's tree may not name the captives' tree (two trees naming each other hang the loader), so the captive's
    sold line opens through a canned object, as the crypt's tide report does."""
    return ("CUseCannedActionAction", [("Canned Object", canned_path(key))])


def walk(name, dest, done):
    """Darsh's walk-off task to a named marker, with `done` (raw action text) run on arrival."""
    t = darsh_walk()
    t = re.sub(r"(\n\s*)Target=Darsh\r", lambda m: m.group(1) + "Target=" + name + chr(13), t)
    assert t.count("Destination=Companion goto spot for deletion" + CR) == 1
    t = t.replace("Destination=Companion goto spot for deletion", "Destination=" + dest)
    a = t.index("Done action=CDeleteAction")
    t = t[:a] + "Done action=" + done.rstrip(CR) + t[balanced(t, a):]
    t = t.replace("Suppress can't assign error=0", "Suppress can't assign error=1")
    assert t.count("Sequence=Run" + CR) == 1
    t = t.replace("Sequence=Run" + CR, "Sequence=Walk" + CR)
    assert "Darsh" not in t and "Original AI Type=CSkeletonAI" in t
    return re.sub(r"\r\n\t+", CR, re.sub(r"[\t ]*Object ID=[^\r\n]*\r\n", "", t)) + CR


def raw_multi(items):
    return ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=" + str(len(items)) + CR +
            "".join("Action=" + i.rstrip(CR) + CR for i in items) + "}" + CR + "}" + CR)


def raw_delay(secs, nxt):
    return ("CDelayAction" + CR + "{" + CR + "Next Action=" + nxt.rstrip(CR) + CR + "Delay=" + secs + CR +
            "Plus or Minus=0" + CR + "Forget Trigger=0" + CR + "}" + CR)


def walk_off(name):
    """A freed or sold captive: no more talk, walk to the yard's entrance, removed there or after 30 s."""
    gone = B(*("CDeleteAction", [("Target Name", name)]))
    return raw_multi([B(*forget_specifier(name)), walk(name, EXIT, gone), raw_delay("30", gone)])


def escort():
    """The hired hand walks to the yard's entrance and back to his post. Out for 45 s at most, if a path fails."""
    back = walk(HAND, HAND_POST, B(*multi([("CSendAIDoneMessage", [("Target", "$Trigger")]), deactivate(AWAY)])))
    out = walk(HAND, EXIT, raw_multi([B(*("CSendAIDoneMessage", [("Target", "$Trigger")])), raw_delay("0.5", back)]))
    return raw_multi([B(*activate(AWAY)), out, raw_delay("45", B(*deactivate(AWAY)))])


def sold_actions(key, gold=None):
    name, _, _, _, _, kar, golds = CAPTIVES[key]
    left = ("CForEachPlayerAction", [("Action", flag(gone_var(key)))])
    return [left, karma(kar[1]), pay(golds[1] if gold is None else gold)] + ([flag(SOLD)] if key == "noble" else [])


def sale(key, gold=None):
    """Paid once: the whole sale is skipped if the captive is already gone."""
    inner = raw_multi([B(*a) for a in sold_actions(key, gold)] + [B(*last_word(key)), escort()])
    return B(*var_if(gone_var(key), "", "@@")).replace("Else=@@", "Else=" + inner.rstrip(CR))


def action_expr(action):
    return "CActionExpression" + CR + "{" + CR + "Action=" + B(*action) + "}" + CR


# ---------------------------------------------------------------- the cans
def build_cans():
    done = 0
    rel = "Resources/" + CAN + ".can"
    if not (FX / rel).exists():
        z = lhbuild.read("Resources/" + OLD_CAN + ".can")
        z, n = re.subn(r"(User Assigned Name=)[^\r\n]*", lambda m: m.group(1) + "Slave Buyer", z, count=1)
        assert n == 1
        z, n = re.subn(r"\r\n(\t*)Category=NonInteractiveSequence Actor\r\n", lambda m: CR + m.group(1) + "Category=" + CR, z)
        assert n == 1
        lhbuild.write_map(rel, z)
        h = z.replace("User Assigned Name=Slave Buyer", "User Assigned Name=Buyer's Man", 1)
        h, n = re.subn(r"(\tModel=)[^\r\n]*", lambda m: m.group(1) + HAND_MODEL, h, count=1)
        assert n == 1
        lhbuild.write_map("Resources/" + HAND_CAN + ".can", h)
        write_var(MET, "Fixt Slave Buyer Met", "1 means the Slave Pits buyer has told the player he knows them from the opening.")
        register([rel, "Resources/" + HAND_CAN + ".can", "Resources/" + MET + ".DerivedCharacterAttribute"])
        done = 1
    for key, (name, *_rest) in CAPTIVES.items():
        rel = "Resources/" + canned_path(key) + ".can"
        if (FX / rel).exists():
            continue
        act = ("CDisplayDialogTreeAction", [("Dialog Tree File", TREE_PATH), ("Node ID", key + " sold"), ("Speaker", name),
                                            ("Player Being Spoken To", "Player1")])
        lhbuild.write_map(rel, "CCannedObject" + CR + "{" + CR + "Object=" + B(*act) + "Use=Shared Global Instance" + CR + "}" + CR)
        register([rel])
        done = 1
    # mercy: a quick death is the lesser sin than the pyre, for the Sylvants and goblins
    for key, (name, *_rest) in CAPTIVES.items():
        if kind(key) not in MERCY:
            continue
        rel = "Resources/" + FOLDER + name + ".can"
        old, new = MERCY[kind(key)]
        z = lhbuild.read(rel)
        i = z.index("Destroyed Script Action=")
        seg = z[i:balanced(z, i + len("Destroyed Script Action="))]
        if "Constant Value=" + new + CR in seg:
            continue
        assert seg.count("Constant Value=" + old + CR) == 1, key
        z = z.replace(seg, seg.replace("Constant Value=" + old + CR, "Constant Value=" + new + CR), 1)
        lhbuild.write_map(rel, z)
        done = 1
    return done


# ---------------------------------------------------------------- the trees
def build_trees():
    t = lhbuild.read(TREE)
    if (FX / BUYER_TREE).exists():
        return 0
    assert t.count(OLD_SALE) == len(CAPTIVES)
    for key, (name, *_rest) in CAPTIVES.items():
        # the sale reply opens the buyer's scene; the sale itself moves to his "take the gold"
        r = t.index("Reply Text=" + OLD_SALE + CR + "Go to node ID=" + key + " sold" + CR)
        a = t.index("Custom Action=", r) + len("Custom Action=")
        e = balanced(t, a)
        assert t[a:e].rstrip(CR) == B(*multi(sold_actions(key))).rstrip(CR), key + ": the shipped sale is not the one rebuilt here"
        sell = var_if(MET, bargain(key + " price", BUYER), bargain(key + " buyer knows you", BUYER))
        t = t[:r] + "Reply Text=" + SALE + CR + "Go to node ID=" + CR + "Custom Action=" + B(*sell).rstrip(CR) + t[e:]
        # free: paid once
        h = t.index("Node ID=" + key + " hello" + CR)
        r = t.index("Reply Text=<Break the chain.> Go." + CR, h)
        a = t.index("Custom Action=", r) + len("Custom Action=")
        e = balanced(t, a)
        t = t[:a] + B(*var_if(gone_var(key), "", "@@")).replace("Else=@@", "Else=" + t[a:e].rstrip(CR)).rstrip(CR) + t[e:]
        # mercy
        if kind(key) in MERCY:
            old = "Reply Text=<Kill %s where %s stands.>" % (him(key), "she" if him(key) == "her" else "he")
            r = t.index(old + CR, h)
            t = t[:r] + "Reply Text=<Kill %s quickly, before the priests can have %s.>" % (him(key), him(key)) + t[r + len(old):]
        # freed and sold: walk out instead of vanishing
        for end in ("freed", "sold"):
            i = t.index("Node ID=" + key + " " + end + CR)
            gone = "Custom Action=CDeleteAction" + CR + "{" + CR + "Target Name=" + name + CR + "}" + CR
            j = t.index(gone, i)
            assert j - i < 600
            t = t[:j] + "Custom Action=" + walk_off(name) + t[j + len(gone):]
        i = t.index("Node ID=" + key + " sold" + CR + "Text=")
        k = t.index(CR, i + len("Node ID=" + key + " sold" + CR))
        t = t[:k] + " <The buyer's man takes the chain and leads %s toward the gate.>" % him(key) + t[k:]
    assert t.count(OLD_GOBLIN) == 1
    t = t.replace(OLD_GOBLIN, NEW_GOBLIN)
    for old, new in LINE_FIXES:
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    assert t.count(CR) == t.count("\n") and TREE_PATH not in t and "--" not in t.replace("-" * 60, "")
    (FX / TREE).write_bytes(t.encode("latin-1"))

    here = action_expr(not_(exists(AWAY)))
    out = action_expr(exists(AWAY))
    nodes = [
        lhbuild.node("buyer first", KNOWS + " " + HELLO, [{"text": "<Leave.>", "icon": "Exit Icon", "action": flag(MET), "default": True}]),
        lhbuild.node("buyer hello", HELLO, [{"text": "<Leave.>", "icon": "Exit Icon", "default": True}]),
        lhbuild.node("buyer busy", BUSY, [{"text": "<Leave.>", "icon": "Exit Icon", "default": True}]),
    ]
    raws = {}

    def raw(text):
        """lhbuild.node takes action tuples; a placeholder relay stands in for raw action text until the tree is built."""
        ph = ("CTriggerRelayAction", [("Relay Name", "@@raw %d" % len(raws))])
        raws[B(*ph)] = text.rstrip(CR) + CR
        return ph

    for key, (name, *_rest) in CAPTIVES.items():
        k = kind(key)
        haggle = HAGGLE_SYLVANT_HIM if key == "sylvant1" else HAGGLE[k]
        nodes.append(lhbuild.node(key + " buyer knows you", KNOWS, [{"text": "<Go on.>", "go": key + " price", "action": flag(MET), "default": True}]))
        nodes.append(lhbuild.node(key + " price", PRICE[k], [
            {"creq": here, "text": "<Take the gold.>", "action": raw(sale(key)), "default": True},
            {"req": HAGGLE_REQ, "creq": here, "text": haggle, "go": key + " haggled", "icon": "Barter Skill Icon"},
            {"creq": out, "text": "<He is waiting on his man.>", "go": "buyer busy"},
            {"text": "<Not today.>", "icon": "Exit Icon"}]))
        nodes.append(lhbuild.node(key + " haggled", CONCEDE[k], [
            {"creq": here, "text": "<Take the gold.>", "action": raw(sale(key, HAGGLED[k])), "default": True},
            {"creq": out, "text": "<He is waiting on his man.>", "go": "buyer busy"},
            {"text": "<Not today.>", "icon": "Exit Icon"}]))
    b = lhbuild.tree("Slave Buyer", nodes)
    for ph, text in raws.items():
        assert b.count(ph) == 1
        b = b.replace(ph, text)
    assert b.count(CR) == b.count("\n") and BUYER_TREE_PATH not in b and TREE_PATH not in b
    (FX / BUYER_TREE).parent.mkdir(parents=True, exist_ok=True)
    (FX / BUYER_TREE).write_bytes(b.encode("latin-1"))
    register([BUYER_TREE])
    return 1


# ---------------------------------------------------------------- the map
def build_map():
    z = lhbuild.read(MAP)
    if "Entity=" + CAN + CR in z:
        return 0
    P = parts(z)
    for key, (name, *_rest) in CAPTIVES.items():
        g = [q for q in P if name_of(q) == GEN and "New Name=" + name + CR in q]
        assert len(g) == 1, (key, len(g))
        z = z.replace(g[0], set_xy(g[0], SPOTS[key]), 1)
    g = [q for q in parts(z) if name_of(q) == BUYER + " generator"]
    assert len(g) == 1
    b = set_xy(g[0], BUYER_SPOT)
    assert b.count("Entity=" + OLD_CAN + CR) == 1
    b = b.replace("Entity=" + OLD_CAN + CR, "Entity=" + CAN + CR)
    k = b.index("AIs to Add=Array")
    m = re.compile(r"Item Count=0\r\n").search(b, k)
    assert m and m.start() - k < 80
    spec = lhbuild.specifier("GetCloseThenTalk", var_if(MET, bargain("buyer hello", "$trigger"), bargain("buyer first", "$trigger")), radius="100")
    b = b[:m.start()] + "Item Count=1" + CR + "AI=" + B(*spec) + b[m.end():]
    z = z.replace(g[0], b, 1)
    # gold is gold: he comes for the hunted too, with his man
    s = z.index("\t\t\tName=" + EXIT + CR)
    k = z.index("Target Name=" + BUYER + " generator" + CR, s)
    c = z.rindex("CIfExpressionAction", s, k)
    e = balanced(z, c)
    assert HOSTILE.split("/")[-1] in z[c:e] and z[c:e].count("Target Name=") == 1
    z = z[:c] + B(*multi([activate(BUYER + " generator"), activate(HAND + " generator")])).rstrip(CR) + z[e:]
    z = lhbuild.add_parts(z, [lhbuild.generator(HAND + " generator", "0", HAND_CAN, HAND, "", HAND_SPOT[0], HAND_SPOT[1]),
                              lhbuild.marker(HAND_POST, HAND_SPOT[0], HAND_SPOT[1]),
                              lhbuild.checker(AWAY, HAND_SPOT[0], HAND_SPOT[1] - 30)])
    lhbuild.write_map(MAP, z)
    register([MAP])
    return 1


def main():
    n = build_cans() + build_trees() + build_map()
    print("build_slave_pits_buyer: %d stage(s) changed" % n)


if __name__ == "__main__":
    main()
