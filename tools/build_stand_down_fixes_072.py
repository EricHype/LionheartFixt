"""The stand-down road, made to agree with itself. Found reviewing the road after the crypt end slides.

1. His line. 0.21.0 designed the turn as "the horde turns on it and it turns on the horde", and the reply does exactly
   that (Scripted Custom 2, pointed at Enemy, tide +1). The voice rewrite (2136ce3) gave node 20 "The knights first. The
   rest of this hill after...", the opposite. It now says what he does.
2. The slide. `900 order crypt unbound` quoted that line; it now says he turned on the horde, true whether he lived.
3. His death. The death slot wrote `Fixt Bonecaller Destroyed` whoever killed him, and a turned Deadcaller has the whole
   horde on him: dying to it showed "you destroyed the Deadcaller". Once turned, only a kill by the player's side writes it.
4. Repeats. Turning him changed nothing about his click, so the opening came back and Speech led to "Then go to war."
   again, for 2,000 XP (the marker is never spent) and tide +1 each time. The tide, XP and `Fixt Deadcaller Unbound`
   now pay only if `Fixt Bonecaller has turned` is not yet up, and the five replies into `10 bound` need Unbound below 1.

Edits the old tree (then re-splits) and the slide tree, which reach every save, and the Plateau's Deadcaller generator,
whose death slot is attached at spawn: a Deadcaller already spawned in a save keeps the old one.
Run after build_crypt_roads_slides_072.py; then build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_stand_down_fixes_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs

PLATEAU = "Levels/4 Crypt/7 Doomed Plateau.zax"
TURNED = "Fixt Bonecaller has turned"
OLD_LINE = "Text=Gone. After two centuries. No hand commands me now. The knights first. The rest of this hill after, and then whatever lies beneath it."
NEW_LINE = ("Text=Gone. After two centuries. No hand commands me now. They will come for me the moment they notice. Let them. "
            "I raised every one of them, and I know where the joints are.")
OLD_SLIDE = ("Text=On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years. He told you "
             "what he would do with his will: the knights first, then the hill, then whatever lay beneath it. You never learned "
             "how far down he got. The crypt was sealed again a generation later, from the outside, by men who would not say "
             "what they had heard.")
NEW_SLIDE = "Text=" + rs.SLIDE_TEXT["900 order crypt unbound"]
UNBOUND_LT1 = B("CIsLessThan", [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", rs.UNBOUND)])),
                                ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", "1")]))])
PLAYER_SIDE = "Player,Player Friend,Player Shot"


def items(t, a):
    """The (start, end) of each Action= item in the Action=Array whose `{` follows index a."""
    k = t.index("Action=Array" + CR + "{" + CR, a) + len("Action=Array" + CR + "{" + CR)
    k = t.index(CR, k) + len(CR)  # past Item Count
    out = []
    while t.startswith("Action=C", k):
        e = balanced(t, t.index("{", k))
        e = t.index(CR, e - 1) + len(CR)
        out.append((k, e))
        k = e
    assert t.startswith("}", k), "the array ends"
    return out


# ---------------------------------------------------------------- 1 and 4: the old tree
def gate_reply(blk):
    """Add Unbound < 1 to a reply block (from Requirement= to its blank line)."""
    if rs.UNBOUND in blk:
        return blk
    if "Custom Requirement=" not in blk:
        r = blk.index(CR) + len(CR)
        return blk[:r] + "Custom Requirement=" + UNBOUND_LT1 + blk[r:]
    a = blk.index("Custom Requirement=") + len("Custom Requirement=")
    e = balanced(blk, blk.index("{", a))
    e = blk.index(CR, e - 1) + len(CR)
    return blk[:a] + "CAND" + CR + "{" + CR + "Operand1=" + blk[a:e] + "Operator=" + CR + "Operand2=" + UNBOUND_LT1 + "}" + CR + blk[e:]


def build_tree():
    t = lhbuild.read(tr.TREE)
    n = 0
    if OLD_LINE + CR in t:
        assert t.count(OLD_LINE + CR) == 1
        t = t.replace(OLD_LINE + CR, NEW_LINE + CR)
        n += 1
    # the five replies into 10 bound
    parts = t.split(CR + CR)
    for i, p in enumerate(parts):
        if (CR + "Go to node ID=10 bound" + CR) in (CR + p + CR) and p.startswith("Requirement=") and rs.UNBOUND not in p:
            parts[i] = gate_reply(p + CR)[:-len(CR)]
            n += 1
    t = (CR + CR).join(parts)
    # the stand-down reply: pay once
    r = t.index("Reply Text=Then go to war." + CR)
    a = t.index("Custom Action=CMultipleActionsAction", r)
    if "Name To Check For=" + TURNED not in t[a:balanced(t, t.index("{", a))]:
        its = items(t, a)
        assert len(its) == 7, len(its)
        body = [t[s:e] for s, e in its]
        assert body[0].startswith("Action=CTriggerRelayAction") and "Crypt War Tide" in body[1]
        assert "Get XP Frome=Fixt Talked the Bonecaller Down XP" in body[2] and TURNED in body[5] and rs.UNBOUND in body[6]
        pay = [b[len("Action="):] for b in (body[1], body[2], body[6])]
        guard = ("Action=CIfAction" + CR + "{" + CR + "If=CNotAction" + CR + "{" + CR + "Action=" +
                 B("CCheckExistenceAction", [("Name To Check For", TURNED), ("Desired Minimum Count", "1")]) + "}" + CR +
                 "Then=CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=3" + CR +
                 "".join("Action=" + p for p in pay) + "}" + CR + "}" + CR + "Else=" + CR +
                 "Return failure if the If failes=0" + CR + "}" + CR)
        new = body[0] + guard + body[3] + body[4] + body[5]
        s0, e0 = its[0][0], its[-1][1]
        c = t.rindex("Item Count=7" + CR, a, s0)
        t = t[:c] + "Item Count=5" + CR + t[c + len("Item Count=7" + CR):s0] + new + t[e0:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return n


# ---------------------------------------------------------------- 2: the slide
def build_slide():
    t = lhbuild.read(rs.SLIDES)
    if NEW_SLIDE + CR in t or "Node ID=900 order crypt unbound betrayed" + CR in t:   # rewritten by build_deadcaller_seizes_072.py
        return 0
    assert t.count(OLD_SLIDE + CR) == 1
    t = t.replace(OLD_SLIDE + CR, NEW_SLIDE + CR)
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
    return 1


# ---------------------------------------------------------------- 3: the death slot
def build_death():
    z = lhbuild.read(PLATEAU)
    if z.count("Derived character attribute to modify=" + rs.DESTROYED) >= 2:  # wrapped: once per branch (twice since build_crypt_deaths_074.py)
        return 0
    assert z.count("Derived character attribute to modify=" + rs.DESTROYED) == 1
    d = z.index("Derived character attribute to modify=" + rs.DESTROYED)
    a = z.rindex("Action=CAddCharacterModifierToCharacterAction", 0, d)
    e = balanced(z, z.index("{", a))
    e = z.index(CR, e - 1) + len(CR)
    mod = "".join(l.lstrip("\t") + CR for l in z[a + len("Action="):e].split(CR) if l.strip())
    wrapped = ("Action=CIfAction" + CR + "{" + CR + "If=CNotAction" + CR + "{" + CR + "Action=" +
               B("CCheckExistenceAction", [("Name To Check For", TURNED), ("Desired Minimum Count", "1")]) + "}" + CR +
               "Then=" + mod + "Else=CIfAction" + CR + "{" + CR + "If=" +
               B("CCheckCategoryAction", [("Target Name", "$Instigator"), ("Category to check for", PLAYER_SIDE)]) +
               "Then=" + mod + "Else=" + CR + "Return failure if the If failes=0" + CR + "}" + CR +
               "Return failure if the If failes=0" + CR + "}" + CR)
    z = z[:a] + wrapped + z[e:]
    lhbuild.write_map(PLATEAU, z)
    return 1


def main():
    s = build_slide()
    d = build_death()
    n = build_tree()
    print("slide:", s, "| death slot:", d, "| tree edits:", n)
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
