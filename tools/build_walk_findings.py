"""Six defects the dialogue walk checks found (docs/qa-walks.txt, tools/qa_walk.py). All tree edits: every save.

  * **Sir Roger's doubled clause.** 0.99.1 turned "She has kept them since before she had a throne" into "She has
    taken them in" and left the clause after it twice: "...she does not ask twice about., and what they bring her she
    does not ask twice about." (`60 the queens favour`).
  * **Sir Tomas's journal fragment.** The same review left "...beside the abbey's own knights., and the abbey's own
    brothers within." It keeps the patrol's count, "Twelve of us", which the line had before.
  * **The Sceptre XP, paid twice.** Relican's return-dialogue turn-ins -- vanilla's "I have recovered the Sceptre of
    Bone." and Fixt's "dead thing" bind -- pay `Find Scepter of Bone Relican XP` and then lead (through `45` or `47`)
    into `40 dark wielder task 2`, whose replies pay it again. build_relican_sceptre_at_ask.py noted vanilla's double
    payment and left it; RX2 and RX7 say it is paid once. The turn-ins stop paying, so every route pays once, in task
    2, as the ask already does.
  * **Javier's refusal could be escaped.** The flag `Fixt Templar Order Refused` and the failing of every open
    initiation quest sat on the refusal's "Then I will go.", so Escape left the refusal on offer and the quests open.
    They move onto the six replies that open it (two on each greeting), the shape 0.99.51 gave Leonardo (LS3).
  * **Cortes's "Not yet..." had an empty gate.** Vanilla's `CExpressionNot` with no operand, the only one in the game.
    If the engine hides it, a player without the arm meets his question with no reply at all. It now negates the
    "Yes, I have the arm." reply's own condition, so exactly one of the two shows.
  * **The mayor's blackmail continuation.** `91 Fixt blackmail` hands on through a blank reply without
    `Is Default Reply=1`, unlike vanilla's race checks and Fixt's other blank continuations. build_montaillou_karma.py
    now writes it with the flag; this adds it where that builder already ran.

A rerun is a no-op.

    python tools/build_walk_findings.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, DASH

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

ROGER = "Resources/Levels/7 English Shrine/Dialog/SirRoger.DialogTree"
TOMAS = "Resources/Levels/2 Montserrat/Dialog/Sir Tomas de Vilanova.DialogTree"
RELICAN = "Resources/Levels/1 Barcelona/Dialog/La Calle Perdida/Lord Relican.DialogTree"
JAVIER = "Resources/Levels/1 Barcelona/Dialog/Temple District/LordJavier.DialogTree"
CORTES = "Resources/Levels/1 Barcelona/Dialog/Port District/cortes.dialogtree"
MAYOR = "Resources/Levels/3 Montaillou/Dialog/mayor.DialogTree"

TEXT = [
    (ROGER, "she does not ask twice about., and what they bring her she does not ask twice about.",
     "she does not ask twice about."),
    (TOMAS, "beside the abbey's own knights., and the abbey's own brothers within.",
     "beside the abbey's own knights. Twelve of us, and his brothers within."),
]

XP = ("Action=CGiveExperiencePointsToAllPlayersAction" + CR + "{" + CR + "Get XP Frome=Find Scepter of Bone Relican XP" + CR +
      "Experience Points To Add=1" + CR + "}" + CR)
TURN_INS = ["Reply Text=I have recovered the Sceptre of Bone." + CR + "Go to node ID=45 Rod Bone Returned" + CR,
            "Reply Text=I have the Sceptre, but it is a dead thing - fashioned darkwood with no spirit set in it at all." + CR +
            "Go to node ID=47 Fixt Relican Binds Shell" + CR]

REFUSALS = ["1 Fixt refuses Esteban's killer", "1 Fixt refuses a Templar killer"]
EXIT = "Reply Text=Then I will go." + CR + "Go to node ID=" + CR + "Custom Action="

EMPTY_NOT = "Custom Requirement=CExpressionNot" + CR + "{" + CR + "Operand1=" + CR + "}" + CR + \
            "Reply Text=Not yet, I'll let you know when it's complete." + CR
YES = "Reply Text=Yes, I have the arm." + CR

MAYOR_REPLY = "Go to node ID=100 Task 7" + CR


def write(rel, t, before):
    if t == before:
        return False
    tree = dt.parse(t)                        # still a DialogTree, and round-trips
    assert tree.to_text() == t, rel
    (lhbuild.FX / rel).parent.mkdir(parents=True, exist_ok=True)
    (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
    return True


def reply_span(t, at):
    """(start, end) of the reply holding offset `at`: from its Requirement= line to the blank line or separator after."""
    s = t.rfind(CR + CR + "Requirement=", 0, at) + 2 * len(CR)
    # a reply ends at a blank line, the next node's separator, or the tree's own closing brace -- never at a brace
    # inside its action, which is also alone on its line
    last = t.rstrip(CR).rfind(CR + "}")
    ends = [x for x in (t.find(CR + CR, at), t.find(CR + DASH, at), last) if x >= at]
    return s, min(ends) + len(CR)


def node_span(t, nid):
    i = t.index("Node ID=" + nid + CR)
    e = t.find(DASH, i)
    return i, (e if e >= 0 else len(t))


def text_fixes():
    done = []
    for rel, old, new in TEXT:
        t = before = lhbuild.read(rel)
        if new in t and old not in t:
            continue
        assert t.count(old) == 1, (rel, t.count(old))
        t = t.replace(old, new)
        done += [rel] if write(rel, t, before) else []
    return done


def relican_xp():
    t = before = lhbuild.read(RELICAN)
    for key in TURN_INS:
        assert t.count(key) == 1, key[:40]
        s, e = reply_span(t, t.index(key))
        r = t[s:e]
        if XP not in r:
            continue
        assert r.count(XP) == 1
        n = int(r.split("Item Count=", 1)[1].split(CR, 1)[0])
        r2 = r.replace(XP, "").replace("Item Count=%d" % n, "Item Count=%d" % (n - 1), 1)
        t = t[:s] + r2 + t[e:]
    assert t.count("Get XP Frome=Find Scepter of Bone Relican XP") == 2       # task 2's two replies, nothing else
    return [RELICAN] if write(RELICAN, t, before) else []


def javier():
    t = before = lhbuild.read(JAVIER)
    i, e = node_span(t, REFUSALS[0])
    k = t.index(EXIT, i, e) if EXIT in t[i:e] else -1
    if k < 0:
        return []                                         # already moved
    # the exit's action, verbatim: from "Custom Action=" to the line before Icon=
    a0 = k + len(EXIT) - len("Custom Action=")
    a1 = t.index("Icon=Exit Icon", a0)
    action = t[a0:a1]
    assert "Fixt Templar Order Refused" in action and action.count("CSetQuestSatusToFailedIfActiveAction") == 9
    # both refusals' exits carry the same action; strip it from each
    for nid in REFUSALS:
        i, e = node_span(t, nid)
        seg = t[i:e]
        assert seg.count(action) == 1, nid
        t = t[:i] + seg.replace(action, "") + t[e:]
    # and give it to every reply that opens a refusal
    n = 0
    for nid in REFUSALS:
        go = "Go to node ID=" + nid + CR
        pos = 0
        while True:
            j = t.find(go, pos)
            if j < 0:
                break
            s, e2 = reply_span(t, j)
            assert "Custom Action=" not in t[s:e2], nid
            t = t[:j + len(go)] + action + t[j + len(go):]
            n += 1
            pos = j + len(go) + len(action)
    assert n == 6, n
    return [JAVIER] if write(JAVIER, t, before) else []


def cortes():
    t = before = lhbuild.read(CORTES)
    if EMPTY_NOT not in t:
        return []
    assert t.count(EMPTY_NOT) == 1 and t.count(YES) == 1
    s, e = reply_span(t, t.index(YES))
    r = t[s:e]
    c0 = r.index("Custom Requirement=") + len("Custom Requirement=")
    cond = r[c0:r.index(YES)]                             # "CAND{...}" with its closing CR
    assert cond.startswith("CAND" + CR + "{") and cond.endswith("}" + CR)
    fixed = "Custom Requirement=CExpressionNot" + CR + "{" + CR + "Operand1=" + cond + "}" + CR + \
            "Reply Text=Not yet, I'll let you know when it's complete." + CR
    t = t.replace(EMPTY_NOT, fixed)
    return [CORTES] if write(CORTES, t, before) else []


def mayor():
    t = before = lhbuild.read(MAYOR)
    i, e = node_span(t, "91 Fixt blackmail")
    seg = t[i:e]
    assert seg.count(MAYOR_REPLY) == 1
    if MAYOR_REPLY + "Is Default Reply=1" + CR in seg:
        return []
    t = t[:i] + seg.replace(MAYOR_REPLY, MAYOR_REPLY + "Is Default Reply=1" + CR) + t[e:]
    return [MAYOR] if write(MAYOR, t, before) else []


def main():
    done = text_fixes() + relican_xp() + javier() + cortes() + mayor()
    for rel in done:
        print("wrote", rel)
    print("%d file(s) changed" % len(done))


if __name__ == "__main__":
    main()
