"""The Daeva of Pain's debt reaches Montaillou, and the shapeshifter stops seeing relics nobody carries. Reported on 0.99.53:
"fighting the shapeshifter, it claims i have the relic that stops it from shifting - i do not. Second, the daeva of
pain didn't show up to help me".

**The debt never crossed the map.** 0.21's debt (docs/releases.md, "The Daeva of Pain collects on a debt the game already
promised") records how he was freed on two checkers in `1 Barcelona/Inquisition Pit3`, and the hamlet's `Form Relay` and
`Daeva Top scene relay` look for them by name in `3 Montaillou/01 Hamlet Exterior`, where they never existed. A name
check sees only the current map, so neither route ever ran: the clone loop never broke, he never arrived, and he never
sat on the wall. The user's save shows the Faust checker on in Pit3 and the loop running in the hamlet.

- **The hamlet gets both checkers** (`Active=0`), and the two Pit3 relays switch them on there too, through
  `COtherMapAction`. That serves a game that has not reached Pit3's freeing yet.
- **A save already past it, on the Faust route.** `A Hell of An Offer` completes only in `Wielder released from cell`,
  and only while the demon's offer stands, which is the lure; the teleport's later fail does not undo a completion (the
  user's save: `Compleated`). So every shapeshifter reply that starts the fight (30 per tree) first creates the Faust
  checker in the hamlet when that quest is complete and the checker is not there, with `CCreateCustomEntityAction`. The
  fight's `Form Relay` then finds it. The crosses route has no such global record, so a save past Pit3 keeps the loop.
- **With a relic too.** Played on the fix: the user carried the Amulet (filed under Quest Items), so the Prophet Polygon
  ran the relic fight, which has no loop and never calls the debt in. "Build option 2": on the Faust route, a fight
  started while carrying a relic brings him in as it starts, by the same generator and barbs.

**The relic that was not there** is vanilla's: `3 hungry`'s Speech 95 reply, *"The item I possess has revealed a weakness"*,
tests for `Inventory Items/!None` twice, a placeholder that passes, and leads to *"Though you wield a relic of
Zarathusthra"*. It now tests the Amulet and the Ring, as every other relic reply does.

Trees reach every save; the hamlet's checkers only a hamlet not yet entered; the Pit3 relays only a Pit3 not yet
entered. A rerun is a no-op.

    python tools/build_pain_debt.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi
from build_shrine_repairs import register

TREES = ["Resources/Levels/3 Montaillou/Dialog/Shapeshifting Daeva.DialogTree",
         "Resources/Levels/3 Montaillou/Dialog/Shapeshifting Daeva Trueform.DialogTree"]
HAMLET = "Levels/3 Montaillou/01 Hamlet Exterior.zax"
HAMLET_NAME = "3 Montaillou/01 Hamlet Exterior"
PIT = "Levels/1 Barcelona/Inquisition Pit3.zax"
FAUST = "Fixt Faust freed the Daeva of Pain"
ALONE = "Fixt freed the Daeva of Pain alone"
PAIN = "Daeva of Pain"
OFFER = "Levels/1 Barcelona/Quests/Temple District/A Hell of An Offer"
AMULET = "Inventory/Specific Item Cans/Misc Items/Amulet of the Prophet"
RING = "Inventory/Specific Item Cans/Misc Items/Ring of the Prophet"
NONE = "Inventory Item To Check For=Inventory Items/!None" + CR
TEMPLATE = "Fixt knows Nanghaithyas name"
COMBAT = "Relay Name=First Form goes to combat" + CR


def checker_block(z):
    """The hamlet's own checker part, as `CEntityBase{...}` (no trailing CRLF)."""
    m = re.search(r"Level Part=(CEntityBase\r\n\t*\{\r\n(?:\t*Object ID=[^\r]*\r\n)?\t*Name=" + re.escape(TEMPLATE) + r"\r\n)", z)
    assert m, TEMPLATE
    s = m.start(1)
    return s, z[s:lhbuild.balanced(z, s)]


def renamed(block, name, active):
    b = block.replace("Name=" + TEMPLATE + CR, "Name=" + name + CR, 1)
    assert re.search(r"\n\t*Active=0\r\n", b)
    return re.sub(r"(\n\t*)Active=0\r\n", r"\g<1>Active=" + active + CR, b, count=1)


def creates_faust(block):
    entity = renamed(block, FAUST, "1")
    entity = re.sub(r"\r\n\t+", CR, entity)
    create = ("CCreateCustomEntityAction" + CR + "{" + CR + "New Location=Demon camera attractor" + CR + "Copy Height=0" + CR +
              "Random Location Delta=0" + CR + "Warp Behavior=" + CR + "Entity=" + entity + CR + "}" + CR)
    cond = B("CAndAction", [("Action", ("Array", [("Item Count", "2"),
             ("Action", ("CIsQuestCompletedAction", [("Quest", OFFER)])),
             ("Action", ("CNotAction", [("Action", ("CCheckExistenceAction", [("Name To Check For", FAUST),
                                                                                ("Desired Minimum Count", "1")]))]))])),
                           ("Early Exit", "0")])
    return ("CIfAction" + CR + "{" + CR + "If=" + cond + "Then=" + create + "Else=" + CR +
            "Return failure if the If failes=0" + CR + "}" + CR)


def has(item):
    return ("CActionCheckForInventoryItem", [("Who to give check", "$Instigator"), ("Inventory Item To Check For", item)])


SUMMON = "Spell Effects/Hits and Effects/Summoning/Monster Summoning"
ARRIVES = "Fixt Daeva of Pain arrives"


def appears():
    """He came in with no effect at all ("the daeva of pain just pops in, can we have a teleport effect?"). The effect is
    the one he left Barcelona's pit by (`Demon Teleports Away`), on `From Giants Cave`, the active spawn point at his generator's (280,260), since the generator is still off when it plays; he appears
    0.3 s into it, and the barbs follow half a second after him, as before."""
    fx = ("CSpawnEffectAction", [("Explosion Model", SUMMON), ("Location Entity", "From Giants Cave"),
                                 ("Make effect a child of the location entity", "0"), ("X Offset", "0"), ("Y Offset", "0"),
                                 ("Height Offset", "0"), ("Play Default Sound", "1"), ("Action to execute After Effect", "")])
    def later(action, delay):
        return ("CDelayAction", [("Next Action", action), ("Delay", delay), ("Plus or Minus", "0"), ("Forget Trigger", "0")])
    return multi([fx, later(lhbuild.activate(ARRIVES), "0.3"),
                  later(lhbuild.relay("Fixt Pain and Nanghaithya trade barbs"), "0.8")])


def build_debt_relay(z):
    """The relic-less route's arrival is the hamlet's `Fixt the debt is called in`: its activate and half-second barbs
    become `appears()`, so both routes arrive the same way."""
    m = re.search(r"\n\t*Name=Fixt the debt is called in\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    e = lhbuild.balanced(z, k)
    part = z[k:e]
    if SUMMON in part:
        return z, False
    pat = re.compile(r"Succeed Action=CMultipleActionsAction\r\n\t*\{\r\n\t*Action=Array\r\n\t*\{\r\n\t*Item Count=2\r\n\t*"
                     r"Action=CActivateAction\r\n\t*\{\r\n\t*Target Name=" + ARRIVES + r"\r\n")
    h = pat.search(part)
    assert h, "debt relay shape"
    v = h.start() + len("Succeed Action=")
    ve = lhbuild.balanced(part, v)
    assert "Relay Name=Fixt Pain and Nanghaithya trade barbs" in part[v:ve]
    part = part[:v] + B(*appears()).rstrip(CR) + part[ve:]
    return z[:k] + part + z[e:], True


def arrives(fight):
    """With a relic there is no loop to break and `Form Relay` never calls the debt in, so a lured Faust's ally came only
    to a relic-less player. He promised the debt either way: on the relic route he arrives as the fight starts, by the
    same generator and the same barbs. The reply's own fight (`fight`, which ends the scene and sets the true form on
    `Player,Player Friend`) waits until the barbs are over at 13 s; played first, the true form went for him mid-scene and
    the balloons collided. Once he is there, a second reply fights at once."""
    owed = ("COrAction", [("Action", ("Array", [("Item Count", "2"), ("Action", ("CIsQuestCompletedAction", [("Quest", OFFER)])),
                                                ("Action", ("CCheckExistenceAction", [("Name To Check For", FAUST),
                                                                                      ("Desired Minimum Count", "1")]))])),
                          ("Early Exit", "0")])
    relic = ("COrAction", [("Action", ("Array", [("Item Count", "2"), ("Action", has(AMULET)), ("Action", has(RING))])),
                           ("Early Exit", "0")])
    absent = ("CNotAction", [("Action", ("CCheckExistenceAction", [("Name To Check For", PAIN), ("Desired Minimum Count", "1")]))])
    cond = B("CAndAction", [("Action", ("Array", [("Item Count", "3"), ("Action", relic), ("Action", owed), ("Action", absent)])),
                            ("Early Exit", "0")])
    later = ("CDelayAction" + CR + "{" + CR + "Next Action=" + fight + CR + "Delay=13.5" + CR + "Plus or Minus=0" + CR +
             "Forget Trigger=0" + CR + "}" + CR)
    go = ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR +
          "Action=" + B(*appears()) + "Action=" + later + "}" + CR + "}" + CR)
    return ("CIfAction" + CR + "{" + CR + "If=" + cond + "Then=" + go + "Else=" + fight + CR +
            "Return failure if the If failes=0" + CR + "}")


def build_trees(block):
    done = []
    pre = creates_faust(block)
    for rel in TREES:
        t = lhbuild.read(rel)
        if "Name To Check For=" + FAUST + CR in t:
            continue
        # the relic the reply speaks of
        assert t.count(NONE) == 2, rel
        t = t.replace(NONE, "Inventory Item To Check For=" + AMULET + CR, 1).replace(NONE, "Inventory Item To Check For=" + RING + CR, 1)
        # every reply that starts the fight first records a lured Faust
        out, pos, n = [], 0, 0
        for m in re.finditer(r"Custom Action=", t):
            v = m.end()
            if v < pos:
                continue
            e = lhbuild.balanced(t, v)
            val = t[v:e]
            if COMBAT not in val + CR:
                continue
            out.append(t[pos:v])
            out.append("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR +
                       "Action=" + pre + "Action=" + arrives(val) + CR + "}" + CR + "}")
            pos = e
            n += 1
        out.append(t[pos:])
        t = "".join(out)
        assert n == 30, (rel, n)
        assert t.count(CR) == t.count(chr(10)) and CR * 3 not in t
        (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
        done.append(rel)
    return done


def build_hamlet(z, s, block):
    z, relay = build_debt_relay(z)
    if re.search(r"\n\t*Name=" + re.escape(FAUST) + r"\r\n", z):
        if relay:
            lhbuild.write_map(HAMLET, z)
            return [HAMLET]
        return []
    e = s + len(block)
    assert z[e:e + 2] == CR
    indent = re.search(r"\n(\t*)Level Part=$", z[:s]).group(1)
    add = "".join(CR + indent + "Level Part=" + renamed(block, name, "0") for name in (FAUST, ALONE))
    z = z[:e] + add + z[e:]
    lhbuild.write_map(HAMLET, z)
    return [HAMLET]


def build_pit():
    z = lhbuild.read(PIT)
    for name in (FAUST, ALONE):
        pat = re.compile(r"(\n\t*Action=)(CActivateAction\r\n\t*\{\r\n\t*Target Name=" + re.escape(name) + r"\r\n)")
        hits = list(pat.finditer(z))
        assert len(hits) == 1, (name, len(hits))
        v = hits[0].start(2)
        e = lhbuild.balanced(z, v)
        local = z[v:e]
        there = B(*lhbuild.other_map(HAMLET_NAME, lhbuild.activate(name)))
        z = z[:v] + "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR + "Action=" + local + CR + \
            "Action=" + there + "}" + CR + "}" + z[e:]
    lhbuild.write_map(PIT, z)
    return [PIT]


def main():
    z = lhbuild.read(HAMLET)
    s, block = checker_block(z)
    done = build_trees(block) + build_hamlet(z, s, block)
    if "Other Map Name=" + HAMLET_NAME + CR not in lhbuild.read(PIT):
        done += build_pit()
    if done:
        register(done)
    print("pain debt:", done)


if __name__ == "__main__":
    main()
