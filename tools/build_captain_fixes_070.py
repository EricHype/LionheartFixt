"""Three fixes to 0.99.70's captains' trials, from a review of how they play.

* **"Hear me out." keeps its promise.** It showed to every sworn master while the tide was above -5 and answered "Break
  some of it, and I will listen." A master without Charisma 9 or Speech 100 broke the line, came back and found only the
  duel. It now also needs Charisma 9 or Speech 100 (a COR of the two canned requirements the word replies use), so a
  master who cannot talk him down sees the duel, as before the trials.
* **The duel road binds free.** Beating the Bonewright and choosing "Raise them for me." in `425 the bonewright kneels`
  took half your mana and stopped regeneration, a price the fighter was never told and had already paid with the fight.
  That reply fires only the bound relay again. The talker's road (`421 the bonewright yields`) keeps the cost.
* **The price is named.** `423 the bonewright's price` now says what it takes before the player agrees.

Dialogue only, so every save. Runs after build_no_double_hyphen_069.py and before build_deadcaller_name_068.py (the
re-split resets the tree Names). Rerun is a no-op.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, relay
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

TREE = tr.TREE
CANNED = "Dialog/Requirements/"
PRICE_OLD = "Text=It might. The ground answers whoever feeds it. If I raise for you, I raise with what is yours."
PRICE_NEW = ("Text=It might. The ground answers whoever feeds it. If I raise for you, I raise with yours: half of what you "
             "carry, and none comes back for a while.")
BOUND = "Reply Text=Raise them for me." + CR + "Go to node ID=426 the bonewright bound" + CR + "Custom Action="


def canned(path):
    return ("CUseCannedExpressionExpression", [("Canned Expression", CANNED + path)])


def hear_gate():
    words = ("COR", [("Operand1", canned("Attributes/CH 9+")), ("Operator", ""),
                     ("Operand2", canned("Skills/Speech/Speech moreequal 100"))])
    above = ("CIsGreaterThan", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", tr.TIDE)])),
                                ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", tr.DEED)]))])
    assert B(*above) == tr.tide("CIsGreaterThan", tr.DEED)
    return B("CAND", [("Operand1", above), ("Operator", ""),
                      ("Operand2", words)])


def build_tree():
    t = lhbuild.read(TREE)
    if CR + PRICE_NEW + CR in t:
        return 0
    old = "Custom Requirement=" + tr.tide("CIsGreaterThan", tr.DEED) + "Reply Text=Hear me out." + CR
    assert t.count(old) == 1
    t = t.replace(old, "Custom Requirement=" + hear_gate() + "Reply Text=Hear me out." + CR)
    a, e = tr.span(t, "425 the bonewright kneels")
    blk = t[a:e]
    paid = BOUND + B(*tr.bind_cost())
    assert blk.count(paid) == 1, "the kneel's bind reply carries the cost"
    blk = blk.replace(paid, BOUND + B(*relay("Fixt Bonewright bound")))
    t = t[:a] + blk + t[e:]
    assert t.count(B(*tr.bind_cost())) == 1, "the yield's bind reply keeps the cost"
    assert t.count(CR + PRICE_OLD + CR) == 1
    t = t.replace(CR + PRICE_OLD + CR, CR + PRICE_NEW + CR)
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return 1


def main():
    n = build_tree()
    print("captain fixes:", n, "tree changed")
    if n:
        print("re-split:", bc.build_split(), "trees")


if __name__ == "__main__":
    main()
