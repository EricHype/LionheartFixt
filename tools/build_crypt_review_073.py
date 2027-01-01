"""The crypt review of 0.99.72 (2026-12-31): three static reviewers read the act's trees, maps and slides, and the user
chose to fix items 1 to 14 and to make the ally road "a series of skills, but they don't all need to be high checks".

The tree (The Crypt Captains, split afterwards; reaches every save):
* **A settled Deadcaller stays settled.** The replies that open a new road with him (the three into `10 bound` from his
  opening, "You want something. Say it.", "Because you were told to.", "There may be another way.") need Unbound, Sworn
  and `Fixt The Hill Is Quiet` all below 1. A sworn player could free him, and a keeper could keep again for 4,000 XP
  each time and then swear to him or free him.
* **The series.** Freeing him in `10 bound` needs Speech 70 (was 110) or Divine 60 (was 80), or a new Raise Undead 50
  reply with the skull; being judged his peer at node 20 still needs Raise Undead 80, the one high check.
* **Lines true in every state.** 120 no longer says he will not make the offer twice, and 16 no longer says he will not
  hold them back again (the offer reopens); node 20 no longer says the knights hold the door (the wish may have freed
  them); 20d no longer tells a Raise Undead 60 caster they cannot raise a corpse; the dead no longer tell his ally "He is
  waiting" or a master "You promised him the door".
The other trees (every save): the Garrison's "It was the doors." and "What would change it?" lead to answers for their
own question, and its Jehanne lines are gated on her being alive; three gendered lines are not; the Efreeti's
"freed in peace" needs the quiet unbroken.
The Plateau (a save that has not entered it): striking one of his dead as his ally turns him too (the fights relay);
breaking the quiet sets `Fixt The Quiet Broken`; the line-slip print names no galleries.
The slides (an ending not yet reached): Jehanne fallen has her own slide, a sworn player whose line held has one, the
kept hill that woke has one, and the struck and betrayed unbound slides have wish variants.

Run after build_deadcaller_seizes_072.py; then build_epilogue_stage.py and build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_crypt_review_073.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced, multi, deactivate, relay, exists, if_action
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs
import build_stand_down_fixes_072 as sd
import build_deadcaller_seizes_072 as sz
from build_crypt_front import flat
from build_shrine_repairs import register

VARS = rs.VARS
SWORN, QUIET = "Fixt Sworn to the Bonecaller", "Fixt The Hill Is Quiet"
BROKEN = "Fixt The Quiet Broken"
FALLEN = "Fixt Jehanne Fallen"
DIALOG = "Resources/Levels/4 Crypt/Dialog/"
GARRISON, JOAN, EFREETI = DIALOG + "Garrison Camp.DialogTree", DIALOG + "JoanofArc.DialogTree", DIALOG + "Efreeti.DialogTree"
DIVINE60 = "Resources/Dialog/Requirements/Skills/Magic Divine/General Divine Skills moreequal 60.can"
RAISE_FREE = "50"


def lt(var, n="1"):
    return B("CIsLessThan", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", VARS + var)])),
                             ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", n)]))])


def ge(var, n="1"):
    return B("CIsGreaterThanOrEqual", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", VARS + var)])),
                                       ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", n)]))])


def cand(a, b):
    return "CAND" + CR + "{" + CR + "Operand1=" + a + "Operator=" + CR + "Operand2=" + b + "}" + CR


UNSETTLED = cand(lt(rs.UNBOUND_NAME), cand(lt(SWORN), lt(QUIET)))


def sub1(t, old, new):
    assert t.count(old) == 1, (t.count(old), old[:90])
    return t.replace(old, new)


def reply_span(t, nid, text):
    """(start, end) of one reply: from its Requirement= line to the blank line after it."""
    a, e = tr.span(t, nid)
    i = t.index("Reply Text=" + text + CR, a)
    assert i < e, (nid, text)
    u = t.rindex(CR + "Requirement=", a, i) + len(CR)
    v = t.find(CR + CR, i)
    v = e if v < 0 or v > e else v + len(CR)
    return u, v


def set_custom(t, nid, text, custom):
    """Give a reply `custom` as its whole Custom Requirement, replacing any it had."""
    u, v = reply_span(t, nid, text)
    r = t[u:v]
    head = r[:r.index(CR) + len(CR)]
    rest = r[len(head):]
    if rest.startswith("Custom Requirement="):
        c = len("Custom Requirement=")
        end = balanced(rest, rest.index("{")) + len(CR)
        rest = rest[end:]
    return t[:u] + head + "Custom Requirement=" + custom + rest + t[v:]


# ---------------------------------------------------------------- the Deadcaller's tree (the split's source)
TEXTS = {
    "You. Breathing one. Come here. I have an offer, and I will not make it twice.":
        "You. Breathing one. Come here. I have an offer, and you will want to hear it.",
    "As you wish. I will not hold them back again.": "Then walk it among them.",
    sz.SEIZE: sz.SEIZE.replace("Now they can hold it against me.", "Whoever holds it now holds it against me."),
    sz.WEAK: ("You freed me, and you raise the dead like an apprentice, when you raise them at all. I have no use for that. "
              "My dead have new orders, and you are in them."),
    "Not us. Him. He is waiting.": "Not us. We answer to him.",
    "Go on. The one who raises us is that way.": "Go on. Walk where he lets you.",
    "You are his now. Walk.": "He knows you now. Walk.",
    "The door. You promised him the door.": "The door. He wants the door.",
}
RAISE_REPLY = "I know this binding. I have tied smaller ones. Let me loosen yours."


def build_tree():
    t = lhbuild.read(tr.TREE)
    if "Reply Text=" + RAISE_REPLY + CR in t:
        return 0
    for old, new in TEXTS.items():
        t = sub1(t, "Text=" + old + CR, "Text=" + new + CR)
    for nid, text in [("1 the bonecaller", "Something rides behind my eyes. It says you are bound too."),
                      ("1 the bonecaller", "I have unpicked bindings on lesser dead. Yours is still knotted."),
                      ("1 the bonecaller", "Who gave your order? Do they still live to lift it?"),
                      ("1 the bonecaller", "You want something. Say it."),
                      ("5 the answer", "Because you were told to."),
                      ("15 the offer", "There may be another way. Let me see what binds you.")]:
        t = set_custom(t, nid, text, UNSETTLED)
    # the series: moderate to free him, Raise Undead 80 to be his peer
    u, v = reply_span(t, "10 bound", "The hand is gone. Its order died with it. Take your will back.")
    t = t[:u] + sub1(t[u:v], "Requirement=Speech moreequal 110" + CR, "Requirement=Speech moreequal 70" + CR) + t[v:]
    u, v = reply_span(t, "10 bound", "It is a knot, not a chain. Hold still and I will cut it.")
    r = sub1(t[u:v], "Requirement=General Divine Skills moreequal 80" + CR, "Requirement=General Divine Skills moreequal 60" + CR)
    new = ("Requirement=!None" + CR + "Custom Requirement=" + B(*sz.skill("CIsGreaterThanOrEqual")).replace(
        "Constant Value=" + sz.LEVEL + CR, "Constant Value=" + RAISE_FREE + CR) + "Reply Text=" + RAISE_REPLY + CR +
        "Go to node ID=20 stands down" + CR + "Icon=Necromancer Icon" + CR)
    # r ends at its last line; t[v:] starts with the blank line before the next reply
    t = t[:u] + r + CR + new + t[v:]
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


def build_divine60():
    if (lhbuild.FX / DIVINE60).exists():
        return 0
    t = lhbuild.zf.read(DIVINE60.replace(" 60.can", " 80.can")).decode("latin-1")
    t = sub1(t, "Constant Value=80" + CR, "Constant Value=60" + CR)
    (lhbuild.FX / DIVINE60).parent.mkdir(parents=True, exist_ok=True)
    (lhbuild.FX / DIVINE60).write_bytes(t.encode("latin-1"))
    register([DIVINE60])
    return 1


def build_var():
    p = rs.VARDIR + BROKEN + ".DerivedCharacterAttribute"
    if (lhbuild.FX / p).exists():
        return 0
    t = lhbuild.read(rs.VARDIR + QUIET + ".DerivedCharacterAttribute")
    t = t.replace(QUIET, BROKEN)
    t = t.replace("\tDescription=" + CR, "\tDescription=1 once the kept hill's quiet broke (the Plateau's truce ended or broke); read by the end slides and the Efreeti." + CR)
    assert t.count(BROKEN) == 2 and "read by the end slides" in t
    (lhbuild.FX / p).write_bytes(t.encode("latin-1"))
    register([p])
    return 1


# ---------------------------------------------------------------- the other crypt trees
GARRISON_NEW = ("Node ID=64 what moved it" + CR + "Text=<He turns the pauldron over.> Something out on the plateau gave. I do not know "
                "what, and I will not guess at it in here. Whatever it was, it has not happened before." + CR +
                "Should Have Voiceover=0" + CR + CR + "Requirement=!None" + CR + "Reply Text=Keep counting." + CR +
                "Go to node ID=" + CR + "Icon=Exit Icon" + CR + "Is Default Reply=1" + CR + CR + bc.DASH + CR +
                "Node ID=63b it was me" + CR + "Text=Then you are the first living thing to make a difference in this crypt in "
                "either direction, and I am not going to thank you for the direction you chose." + CR +
                "Should Have Voiceover=0" + CR + CR + "Requirement=!None" + CR + "Reply Text=Keep counting." + CR +
                "Go to node ID=" + CR + "Icon=Exit Icon" + CR + "Is Default Reply=1" + CR + CR + bc.DASH + CR)


def build_garrison():
    t = lhbuild.read(GARRISON)
    if "Node ID=64 what moved it" + CR in t:
        return 0
    t = sub1(t, "Reply Text=It was the doors." + CR + "Go to node ID=10 the count" + CR,
             "Reply Text=What moved it?" + CR + "Go to node ID=64 what moved it" + CR)
    t = sub1(t, "Reply Text=What would change it?" + CR + "Go to node ID=11 why hold" + CR,
             "Reply Text=Then why hold at all?" + CR + "Go to node ID=11 why hold" + CR)
    t = sub1(t, "can wait for the man who comes with the order." + CR, "can wait for whoever comes with the order." + CR)
    t = sub1(t, "Reply Text=I may be him." + CR, "Reply Text=That may be me." + CR)
    # Jehanne alive
    t = sub1(t, "Requirement=!None" + CR + "Reply Text=Where is Jehanne?" + CR,
             "Requirement=!None" + CR + "Custom Requirement=" + lt(FALLEN) + "Reply Text=Where is Jehanne?" + CR)
    t = sub1(t, "Requirement=!None" + CR + "Reply Text=It was me." + CR + "Go to node ID=63 it was me" + CR,
             "Requirement=!None" + CR + "Custom Requirement=" + lt(FALLEN) + "Reply Text=It was me." + CR + "Go to node ID=63 it was me" + CR +
             CR + "Requirement=!None" + CR + "Custom Requirement=" + ge(FALLEN) + "Reply Text=It was me." + CR + "Go to node ID=63b it was me" + CR)
    old = ("Custom Requirement=CActionExpression" + CR + "{" + CR + "Action=CIsQuestStateTheCurrentStateAction" + CR + "{" + CR +
           "Quest=Levels/4 Crypt/Quests/Release the Doomed Knights from their torment" + CR + "State=CRY2CURS" + CR + "}" + CR + "}" + CR +
           "Reply Text=That may be me." + CR)
    i = t.index(old)
    cur = old[len("Custom Requirement="):old.index("Reply Text=")]
    t = t[:i] + "Custom Requirement=" + cand(cur, lt(FALLEN)) + "Reply Text=That may be me." + CR + t[i + len(old):]
    # the new nodes go before the tree's closing brace
    assert t.endswith("}" + CR)
    body = t[:-len("}" + CR)]
    if not body.endswith(CR + CR):
        body += CR
    t = body + bc.DASH + CR + GARRISON_NEW[:-len(CR + bc.DASH + CR)] + "}" + CR
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / GARRISON).write_bytes(t.encode("latin-1"))
    return 1


def build_joan_efreeti():
    n = 0
    t = lhbuild.read(JOAN)
    if "I cannot give you the Lance, brother." in t:
        t = sub1(t, "I cannot give you the Lance, brother.", "I cannot give you the Lance.")
        (lhbuild.FX / JOAN).write_bytes(t.encode("latin-1"))
        n += 1
    e = lhbuild.read(EFREETI)
    if "A son of the order that rubbed my lamp." in e:
        e = sub1(e, "A son of the order that rubbed my lamp.", "One of the order that rubbed my lamp.")
        n += 1
    if BROKEN not in e:
        old = "Expression=" + ge(QUIET) + "Character to get attributes from=$Instigator" + CR
        e = sub1(e, old, "Expression=" + cand(ge(QUIET), lt(BROKEN)) + "Character to get attributes from=$Instigator" + CR)
        n += 1
    if n:
        assert e.count("\n") == e.count(CR)
        (lhbuild.FX / EFREETI).write_bytes(e.encode("latin-1"))
    return n


# ---------------------------------------------------------------- the Plateau
SLIP_OLD = "Text to print=The dead come up through the galleries you opened, behind the knights, and the line bends."
SLIP_NEW = "Text to print=The dead come up behind the knights, further than they have in two hundred years, and the line bends."


def wrap(z, s, e, items):
    """Replace z[s:e] (one action block) by a multi of `items`, where "RAW" stands for the old block."""
    body = CR.join(line.lstrip("\t") for line in z[s:e].split(CR))
    rep = flat(multi(items)).replace("RAW" + CR + "{" + CR + "}", body)
    return z[:s] + rep + z[e:]


def build_plateau():
    z = lhbuild.read(sd.PLATEAU)
    if VARS + BROKEN in z:
        return 0
    # 1. striking one of his dead as his ally turns him as well
    i = z.index("\t\t\tName=Fixt truce breaks" + CR)
    j = z.index("CRelayAI", i)
    k = z.index("Action=CIfAction", j)
    th = z.index("Then=", k) + len("Then=")
    e = balanced(z, z.index("{", th))
    z = wrap(z, th, e, [("RAW", []), if_action(exists(sd.TURNED), relay(sz.FIGHTS))])
    # 2. the quiet, when it breaks, is recorded
    pat = re.compile(r"Action=CDeactivateAction\r\n\t*\{\r\n\t*Target Name=Fixt hill quiet\r\n\t*\}")
    hits = list(pat.finditer(z))
    assert len(hits) == 2, len(hits)
    for m in reversed(hits):
        s = m.start() + len("Action=")
        z = wrap(z, s, m.end(), [if_action(exists("Fixt hill quiet"), sz.modify(VARS + BROKEN, "1", "The quiet broken", "Player1")),
                                 ("RAW", [])])
    # 3. the line-slip print names no cause
    z = sub1(z, SLIP_OLD + CR, SLIP_NEW + CR)
    lhbuild.write_map(sd.PLATEAU, z)
    return 1


# ---------------------------------------------------------------- the slides
OPENING, GONE, GRAVES = sz.OPENING, sz.GONE, sz.GRAVES
WISH = "You also spent your one wish on the knights, and they went out from a door he never got through. "
WEAK_SLIDE = "You raised the dead like an apprentice, when you raised them at all, so he had no use for you, and he set his dead on you before you were out of earshot. "
STRUCK_PART = ("He judged you worth keeping, and then you struck him, and he set everything on the hill against you and the knights at "
               "once. He was gone from the hill by the time anyone looked again. He has a long memory, and you are in it.")
NEW_SLIDES = {
    # (node, clone from): text
    ("900 friend joan fell", "900 friend joan passed"):
        "Jehanne d'Arc fell on the Doomed Plateau, in the gallery she had held for two hundred years. The curse on her went "
        "wherever she went. Her Council never spoke of her again, and nobody else on that hill could.",
    ("900 friend joan fell freed", "900 friend joan passed"):
        "Jehanne d'Arc fell on the Doomed Plateau, in the gallery she had held for two hundred years. Your wish freed her "
        "knights after her. Whether it reached her too, the Spirit Council never said.",
    ("900 order crypt sworn", "900 order crypt unbound"):
        "On the Doomed Plateau you gave the Deadcaller your oath, and the knights' line still held when you left the hill. He "
        "had waited two hundred years for their door. He is waiting still, and now he is waiting for you.",
    ("900 order crypt kept woke", "900 order crypt unbound"):
        "On the Doomed Plateau you changed one word in a two-hundred-year-old order, and the Deadcaller kept his hill instead of "
        "taking a spear. The hill went quiet, then woke again, and his dead came for you. He had let the spear go. You went "
        "through the knights' door and took it anyway. The dead still keep the hill.",
    ("900 order crypt unbound struck freed", "900 order crypt unbound"):
        OPENING + STRUCK_PART.replace(" at once. He was gone", ". " + WISH + "He was gone").replace(
            "against you and the knights. ", "against you. "),
    ("900 order crypt unbound betrayed freed", "900 order crypt unbound"):
        OPENING + WEAK_SLIDE + WISH + GONE + GRAVES,
}
BETRAYED_OLD = ("You could not raise a corpse, so he had no use for you, and he set his dead on you before you were out of "
                "earshot. ")


def build_slides():
    t = lhbuild.read(rs.SLIDES)
    n = 0
    if BETRAYED_OLD in t:
        t = sub1(t, BETRAYED_OLD, WEAK_SLIDE)
        n += 1
    for (nid, src), text in NEW_SLIDES.items():
        if CR + "Node ID=" + nid + CR in t:
            continue
        a, e = tr.span(t, src)
        blk = t[a:e].replace("Node ID=" + src + CR, "Node ID=" + nid + CR)
        blk = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + text, blk, count=1)
        t = t[:e] + bc.DASH + CR + blk + t[e:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
    return n


def block_before(z, cls, nid):
    """(start, end) of the nearest `cls` block that opens before the show of `nid`."""
    i = z.index("Node ID=" + nid + CR)
    a = z.rindex(cls, 0, i)
    e = balanced(z, z.index("{", a))
    return a, e


def body_of(z, a, e):
    return CR.join(line.lstrip("\t") for line in z[a:e].split(CR)) + CR


def build_siege():
    z = lhbuild.read(rs.SIEGE)
    if "Node ID=900 friend joan fell" + CR in z:
        return 0
    fallen, sworn, broken = VARS + FALLEN, VARS + SWORN, VARS + BROKEN
    # Jehanne fallen, before released and passed
    a, e = block_before(z, "CIfAction", "900 friend joan released")
    assert "CIsQuestCompletedAction" in z[a:a + 200]
    z = z[:a] + rs.above(fallen, rs.freed(rs.show("900 friend joan fell freed"), rs.show("900 friend joan fell")), body_of(z, a, e)).rstrip(CR) + z[e:]
    # the sworn player whose line held, before the knights-held fallback
    a, e = block_before(z, "CIfExpressionAction", "900 order knights held")
    z = z[:a] + rs.above(sworn, rs.show("900 order crypt sworn"), body_of(z, a, e)).rstrip(CR) + z[e:]
    # the kept hill that woke
    a, e = block_before(z, "CIfAction", "900 order crypt kept freed")
    assert "CIsQuestCompletedAction" in z[a:a + 200]
    z = z[:a] + rs.above(broken, rs.show("900 order crypt kept woke"), body_of(z, a, e)).rstrip(CR) + z[e:]
    # the wish kept in the struck and betrayed slides
    for nid in ("900 order crypt unbound struck", "900 order crypt unbound betrayed"):
        a, e = block_before(z, "CDisplayDialogTreeAction", nid)
        assert z[a:e].count("Node ID=") == 1
        z = z[:a] + rs.freed(rs.show(nid + " freed"), rs.show(nid)).rstrip(CR) + z[e:]
    lhbuild.write_map(rs.SIEGE, z)
    return 1


def main():
    n = build_tree()
    print("tree:", n, "| divine 60:", build_divine60(), "| var:", build_var(), "| garrison:", build_garrison(),
          "| joan/efreeti:", build_joan_efreeti(), "| plateau:", build_plateau(), "| slides:", build_slides(),
          "| siege:", build_siege())
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py and build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
