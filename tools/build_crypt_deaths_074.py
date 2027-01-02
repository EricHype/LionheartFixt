"""Item 15 of the 0.99.72 crypt review: who the Deadcaller's death is credited to, and a blow during the ally reply.

* **A blow inside the talk.** The world runs during a conversation, so a player-side hit (a burn ticking, a companion's
  spell) can land while `20 stands down` or `20c peer` is open. `Fixt Bonecaller fights` then runs first: he is not yet
  turned, so it marks him struck and hostile and ends the truce. "Then go to war." then restarted the truce and paid
  Unbound 1: a hostile lich beside a passive horde, and the slide "he let you walk his hill". Now, if he was struck,
  the reply pays Unbound 2 (the struck ally) and marks him turned, and starts no truce and swaps no click.
* **The knights' kill is not yours.** The generator tags him `Scripted Custom 1` from spawn and the knights target it,
  so a breach or a forward tide can let them reach him before you talk; his death wrote `Fixt Bonecaller Destroyed`
  whoever killed him, and the ending said "you destroyed the Deadcaller". Now the bound Deadcaller's death counts as
  yours when the killer is on the player's side or the player's side ever damaged him (`CWasDamagedByPlayerAction`,
  vanilla's death test on 648 creatures); otherwise it sets `Fixt Deadcaller Cut Down`, with its own slide. The same
  damage test now also backs the turned Deadcaller's killer check, so a burn of yours that finishes him with no
  instigator no longer reads as the knights.

The tree reaches every save; the death slot a save that has not entered the Plateau; the slides an ending not yet reached.
Run after build_crypt_review_073.py; then build_epilogue_stage.py and build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_crypt_deaths_074.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced, multi, activate, exists, if_action
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs
import build_stand_down_fixes_072 as sd
import build_turned_struck_072 as ts
import build_deadcaller_seizes_072 as sz
import build_crypt_review_073 as rv
from build_crypt_front import flat, not_
from build_shrine_repairs import register

CUT = "Fixt Deadcaller Cut Down"
DAMAGED = ("CWasDamagedByPlayerAction", [("Entity To Check For Damage", "$Trigger")])
PLAYER_SIDE = ("CCheckCategoryAction", [("Target Name", "$Instigator"), ("Category to check for", "Player,Player Friend,Player Shot")])
SLIDE, SLIDE_FREED = "900 order crypt cut down", "900 order crypt cut down freed"
CUT_TEXT = ("On the Doomed Plateau the knights cut the Deadcaller down themselves, with his order still on him. Whatever he "
            "had been to the horde, nothing took his place.")
SLIDES = {SLIDE: CUT_TEXT + " The knights went back to holding their door, which was all they had ever been told to do.",
          SLIDE_FREED: CUT_TEXT + " Then you spent your one wish on the knights, and they went out from a door nothing was "
                                  "pressing any more."}


def fill(action, body):
    """flat(action) with each RAW placeholder replaced by `body` (an action block, any indentation)."""
    b = CR.join(line.lstrip("\t") for line in body.split(CR))
    return flat(action).replace("RAW" + CR + "{" + CR + "}", b)


# ---------------------------------------------------------------- the ally reply
def build_tree():
    t = lhbuild.read(tr.TREE)
    a, e = tr.span(t, sz.PEER)
    blk = t[a:e]
    if "Fixt Bonecaller struck" in blk:
        return 0
    i = blk.index("Reply Text=" + sz.ALLY_GO + CR)
    c = blk.index("Custom Action=", i) + len("Custom Action=")
    ce = balanced(blk, blk.index("{", c))
    struck = multi([sz.paid_once("2"), activate(sd.TURNED)])
    new = fill(if_action(not_(exists(ts.STRUCK)), ("RAW", []), struck), blk[c:ce])
    blk = blk[:c] + new + blk[ce:]
    t = t[:a] + blk + t[e:]
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


def build_var():
    p = rs.VARDIR + CUT + ".DerivedCharacterAttribute"
    if (lhbuild.FX / p).exists():
        return 0
    t = lhbuild.read(rs.VARDIR + rv.QUIET + ".DerivedCharacterAttribute")
    t = t.replace(rv.QUIET, CUT)
    t = t.replace("\tDescription=" + CR, "\tDescription=1 once the knights killed the Deadcaller while his order still held him, with no help from the player's side; read by the end slides." + CR)
    assert t.count(CUT) == 2 and "read by the end slides" in t
    (lhbuild.FX / p).write_bytes(t.encode("latin-1"))
    register([p])
    return 1


# ---------------------------------------------------------------- the death slot
def build_plateau():
    z = lhbuild.read(sd.PLATEAU)
    if rs.VARS + CUT in z:
        return 0
    i = z.index("Node ID=1 the bonecaller" + CR)
    ga = z.rindex("\n\t\tLevel Part=", 0, i)
    ge = balanced(z, z.index("{", ga))
    g = z[ga:ge]
    d = g.index("New Destroyed Action=")
    hits = [m.start() for m in re.finditer(r"Modifier Description=Deadcaller destroyed\r\n", g)]
    assert len(hits) == 2 and hits[0] > d
    # the turned branch first (later in the text), so the first edit does not move it
    c2 = g.rindex("CAddCharacterModifierToCharacterAction", 0, hits[1])
    c2e = balanced(g, g.index("{", c2))
    destroyed = g[c2:c2e]
    m = re.compile(r"\r\n(\t*)Else=").match(g, c2e)
    assert m and g.rindex("Category to check for=Player,Player Friend,Player Shot", 0, c2) > hits[0]
    fa = m.end()
    assert g.startswith("CIfAction", fa) and "The Deadcaller fell" in g[fa:balanced(g, g.index("{", fa))]
    fe = balanced(g, g.index("{", fa))
    fell = g[fa:fe]
    rep = flat(if_action(DAMAGED, ("DESTROYED", []), ("FELL", [])))
    rep = rep.replace("DESTROYED" + CR + "{" + CR + "}", CR.join(l.lstrip("\t") for l in destroyed.split(CR)))
    rep = rep.replace("FELL" + CR + "{" + CR + "}", CR.join(l.lstrip("\t") for l in fell.split(CR)))
    g = g[:fa] + rep + g[fe:]
    # the bound Deadcaller: his death is yours only if your side killed or hurt him
    c1 = g.rindex("CAddCharacterModifierToCharacterAction", 0, hits[0])
    c1e = balanced(g, g.index("{", c1))
    body = CR.join(l.lstrip("\t") for l in g[c1:c1e].split(CR))
    cut = sz.modify(rs.VARS + CUT, "1", "The Deadcaller cut down", "Player1")
    rep = flat(if_action(PLAYER_SIDE, ("RAW", []), if_action(DAMAGED, ("RAW", []), cut)))
    assert rep.count("RAW" + CR + "{" + CR + "}") == 2
    rep = rep.replace("RAW" + CR + "{" + CR + "}", body)
    g = g[:c1] + rep + g[c1e:]
    z = z[:ga] + g + z[ge:]
    lhbuild.write_map(sd.PLATEAU, z)
    return 1


# ---------------------------------------------------------------- the slides
def build_slides():
    t = lhbuild.read(rs.SLIDES)
    n = 0
    for nid, text in SLIDES.items():
        if CR + "Node ID=" + nid + CR in t:
            continue
        a, e = tr.span(t, "900 order crypt destroyed")
        blk = t[a:e].replace("Node ID=900 order crypt destroyed" + CR, "Node ID=" + nid + CR)
        blk = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + text, blk, count=1)
        t = t[:e] + bc.DASH + CR + blk + t[e:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
    return n


def build_siege():
    z = lhbuild.read(rs.SIEGE)
    if "Node ID=" + SLIDE + CR in z:
        return 0
    cut = rs.VARS + CUT
    # the crypt step: after destroyed, before the kept hill
    k = z.index("Node ID=900 order crypt kept woke" + CR)
    q = z.rindex("Character Attribute=" + rs.QUIET + CR, 0, k)
    a = z.rindex("CIfExpressionAction", 0, q)
    e = balanced(z, z.index("{", a))
    z = z[:a] + rs.above(cut, rs.freed(rs.show(SLIDE_FREED), rs.show(SLIDE)), rv.body_of(z, a, e)).rstrip(CR) + z[e:]
    # the knights step skips a cut-down Deadcaller, as it skips a destroyed one
    k = z.index("Node ID=900 order crypt unbound" + CR)
    q = z.index("Character Attribute=" + rs.DESTROYED + CR, k)
    a = z.rindex("CIfExpressionAction", 0, q)
    e = balanced(z, z.index("{", a))
    assert "Relay Name=Fixt order epilogue relay" in z[a:e]
    z = z[:a] + rs.above(cut, rs.RELAY_ELSE, rv.body_of(z, a, e)).rstrip(CR) + z[e:]
    lhbuild.write_map(rs.SIEGE, z)
    return 1


def main():
    n = build_tree()
    print("tree:", n, "| var:", build_var(), "| plateau:", build_plateau(), "| slides:", build_slides(), "| siege:", build_siege())
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py and build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
