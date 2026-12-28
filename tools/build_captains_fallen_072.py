"""Captains killed before the oath: the Deadcaller notices, and the master's ending stops claiming he put them down.

Both captains' deaths activate `Fixt <captain> fallen` only while the player is not sworn, so the flag means "died before
the oath". Two things ignored it:

1. **The line break and the end slide.** A master whose captains were neither bound got "You took the Deadcaller's army by
   force" and `Fixt Crypt Line Broken`=3, the slide "Its captains would not follow a living hand, so you put them down".
   With a captain already dead before the oath, neither is true. That branch now checks the two flags first: if either
   captain fell before the oath, it prints the wording the mixed result uses, "The line breaks. The horde goes through
   the door behind you.", and writes 5, a new slide, `900 order crypt fallen`, that says only what happened in every such
   state. The rest of that branch (the line, the quest, the XP) is unchanged. The siege map's crypt step shows it for 5;
   build_epilogue_stage.py lifts the series again, and its figure prefix `900 order crypt` already covers the new node.
2. **The Deadcaller said nothing.** His click opened `1 the bonecaller` whatever had happened to his captains. It now opens
   a short reaction first, `1a`/`1b`/`1c` by which have fallen, whose one reply leads to node 1. It names no killer: the
   knights or a companion may have done it.

The map changes reach a Plateau not yet entered, and the slide one an ending not yet reached; the trees reach every save.
Run after build_knights_rearm_072.py and before build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_captains_fallen_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, exists, if_action, balanced
from build_shrine_druids import parts
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

MAP = "Levels/4 Crypt/7 Doomed Plateau.zax"
SIEGE = "Levels/8 Alamut/END GAME Siege Map.zax"
SLIDES = "Resources/Levels/8 Alamut/Dialog/Fixt Ending Slides.DialogTree"
VAR = "Resources/Derived Character Attributes/Game Scripting Variables/Fixt Crypt Line Broken.DerivedCharacterAttribute"
LINE_VAR = "Derived Character Attributes/Game Scripting Variables/Fixt Crypt Line Broken"
S_FALLEN, B_FALLEN = "Fixt Sergeant fallen", "Fixt Bonewright fallen"
FORCE_TEXT = "Text to print=The line breaks. You took the Deadcaller's army by force, and it goes through the door behind you."
MIXED_TEXT = "Text to print=The line breaks. The horde goes through the door behind you."
FORCE_SLIDE, FALLEN_SLIDE = "900 order crypt force", "900 order crypt fallen"
FALLEN_SLIDE_TEXT = ("On the Doomed Plateau you took the Deadcaller's horde as its captains fell, and led the rest yourself. The "
                     "knights' line broke, and Jehanne with it. When you were gone, the dead went back into the ground, the way a "
                     "tool goes back on its hook.")
OPENER = "1 the bonecaller"
REACTIONS = [  # node id, text, (sergeant fallen, bonewright fallen)
    ("1c the bonecaller captains down", "Both my captains are down. I felt each one go. The hill has changed since you came.", (True, True)),
    ("1a the bonecaller sergeant down", "My Sergeant is down. I felt it go. The hill has changed since you came.", (True, False)),
    ("1b the bonecaller bonewright down", "My Bonewright is down. I felt it go. The hill has changed since you came.", (False, True)),
]
REACTION_REPLY = "It has."
VAR_DESC_OLD = "3 by force); 4 means it was broken for the Bonecaller."
VAR_DESC_NEW = "3 by force); 4 means it was broken for the Bonecaller; 5 as the master, with a captain dead before the oath."


def flat(block):
    return "".join(l.lstrip("\t") + CR for l in block.split(CR) if l.strip())


def name_of(x):
    m = re.search(r"(?m)^\t\t\tName=([^\r\n]*)", x)
    return m.group(1) if m else ""


def either_fallen(then, els):
    return if_action(exists(S_FALLEN), then, if_action(exists(B_FALLEN), then, els))


def raw_if(cond, then_raw, else_raw):
    return ("CIfAction" + CR + "{" + CR + "If=" + B(*cond) + "Then=" + then_raw + "Else=" + else_raw +
            "Return failure if the If failes=0" + CR + "}" + CR)


# ---------------------------------------------------------------- the Plateau
def line_break(x):
    """The by-force branch of `Fixt the line break check`, split on the fallen flags."""
    i = x.index(FORCE_TEXT)
    k = x.rfind("Else=CMultipleActionsAction", 0, i) + len("Else=")
    e = balanced(x, k)
    e = x.index(CR, e) + len(CR)
    force = flat(x[k:e])
    assert force.count("Constant Value=3" + CR) == 1 and force.count(FORCE_TEXT) == 1
    assert LINE_VAR in force
    fallen = force.replace("Constant Value=3" + CR, "Constant Value=5" + CR).replace(FORCE_TEXT, MIXED_TEXT)
    new = raw_if(exists(S_FALLEN), fallen, raw_if(exists(B_FALLEN), fallen, force))
    return x[:k] + new + x[e:]


def deadcaller_click(x):
    old = ("Else=CDisplayDialogTreeAction" + CR + "{" + CR + "Dialog Tree File=Levels/4 Crypt/Dialog/The Bonecaller" + CR +
           "Node ID=" + OPENER + CR + "Speaker=$trigger" + CR + "Player Being Spoken To=$Instigator" + CR + "}" + CR)
    f = flat(x)
    assert f.count(old) == 1

    def show(nid):
        return ("CDisplayDialogTreeAction", [("Dialog Tree File", "Levels/4 Crypt/Dialog/The Bonecaller"), ("Node ID", nid),
                                             ("Speaker", "$trigger"), ("Player Being Spoken To", "$Instigator")])
    both, s_only, b_only = (r[0] for r in REACTIONS)
    chain = if_action(exists(S_FALLEN), if_action(exists(B_FALLEN), show(both), show(s_only)),
                      if_action(exists(B_FALLEN), show(b_only), show(OPENER)))
    return f.replace(old, "Else=" + B(*chain))


def build_plateau():
    z = lhbuild.read(MAP)
    if "Node ID=" + REACTIONS[0][0] + "\r\n" in z:
        return 0
    new = z
    for p in parts(z):
        n = name_of(p)
        if n == "Fixt the line break check":
            new = new.replace(p, line_break(p), 1)
        elif n == "Fixt Bonecaller generator":
            new = new.replace(p, deadcaller_click(p), 1)
    assert new.count("Node ID=" + REACTIONS[0][0] + CR) == 1, "the Deadcaller's click"
    lhbuild.write_map(MAP, new)
    return 1


# ---------------------------------------------------------------- the trees
def build_reactions():
    t = lhbuild.read(tr.TREE)
    if CR + "Node ID=" + REACTIONS[0][0] + CR in t:
        return 0
    assert t.endswith("}" + CR)
    nodes = "".join(bc.DASH + CR + lhbuild.node(nid, text, [{"text": REACTION_REPLY, "go": OPENER, "default": True}])
                    for nid, text, _ in REACTIONS)
    t = t[:-len("}" + CR)] + nodes + "}" + CR
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


def build_slide():
    t = lhbuild.read(SLIDES)
    if CR + "Node ID=" + FALLEN_SLIDE + CR in t:
        return 0
    a, e = tr.span(t, FORCE_SLIDE)
    blk = t[a:e]
    new = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + FALLEN_SLIDE_TEXT, blk.replace("Node ID=" + FORCE_SLIDE, "Node ID=" + FALLEN_SLIDE), count=1)
    t = t[:e] + bc.DASH + CR + new + t[e:]
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / SLIDES).write_bytes(t.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- the ending
def build_siege():
    z = lhbuild.read(SIEGE)
    if "Node ID=" + FALLEN_SLIDE + CR in z:
        return 0
    m = re.search(r"Action=(CIfExpressionAction\r\n\t*\{\r\n\t*If Expression=CIsEqualTo\r\n\t*\{\r\n\t*Operand1="
                  r"CVariableDerivedCharacterAttribute\r\n\t*\{\r\n\t*Character Attribute=" + re.escape(LINE_VAR) + r"\r\n)", z)
    k = m.start(1)
    e = balanced(z, k)
    e = z.index(CR, e) + len(CR)
    old = flat(z[k:e])
    assert "Node ID=900 order crypt instrument" + CR in old and "Constant Value=4" + CR in old
    five = ("CIfExpressionAction" + CR + "{" + CR + "If Expression=" +
            B("CIsEqualTo", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", LINE_VAR)])),
                             ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", "5")]))]) +
            "Character to get attributes from=Player1" + CR +
            "Then=" + B("CDisplayDialogTreeAction", [("Dialog Tree File", "Levels/8 Alamut/Dialog/Fixt Ending Slides"),
                                                     ("Node ID", FALLEN_SLIDE), ("Speaker", "Fake Talker for NIS"),
                                                     ("Player Being Spoken To", "Player1")]) +
            "Else=" + old + "}" + CR)
    lhbuild.write_map(SIEGE, z[:k] + five + z[e:])
    return 1


def build_var():
    t = lhbuild.read(VAR)
    if VAR_DESC_NEW in t:
        return 0
    assert t.count(VAR_DESC_OLD) == 1
    (lhbuild.FX / VAR).write_bytes(t.replace(VAR_DESC_OLD, VAR_DESC_NEW).encode("latin-1"))
    return 1


def main():
    for nid, _, _ in REACTIONS:
        assert nid in bc.LATER and any(nid in ns for _, _, ns in bc.GROUPS), ("give it a speaker in build_crypt_bonecaller_068", nid)
    print("plateau:", build_plateau(), "| slide:", build_slide(), "| siege:", build_siege(), "| var:", build_var(), "| reactions:", end=" ")
    n = build_reactions()
    print(n)
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_epilogue_stage.py, then build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
