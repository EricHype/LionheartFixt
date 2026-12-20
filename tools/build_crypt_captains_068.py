"""The captains' challenge, mended: two names that meant two parts each. 0.99.68.

From the 0.99.67 playtest: "I couldn't talk to the other undead captains to convince them even though the bonecaller told
me to." 0.99.64 (build_crypt_master.py) named each captain's duel and bound **checkers** exactly as it named its duel and
bound **relays**: the Plateau held two parts called `Fixt Sergeant duel` (a checker, off, and a relay, on), and two called
`Fixt Sergeant bound`, and the same for the Bonewright. An existence check finds the relay, so:

* `Fixt Sergeant answers` asked "not dueling?" and always got no, so a captain never got its challenge. The truce's
  ordinary dead click stayed, which is what the player saw.
* A captain's click asked "bound?" and always got yes, so it would only ever have said its bound line (408 / 428).
* The line's break asked "bound?" of both and always got yes: every master ending would have read "both bound".
* Activating or deactivating the checker hit the relay too.

Now:

1. **The checkers are renamed** `Fixt <captain> is dueling` and `Fixt <captain> is bound`, and every reference that
   means a checker follows (existence checks; activate and deactivate, in the map and in the old tree's challenge
   replies). Relay fires keep the relay's name. `knelt` and `dealt with` never clashed. build_crypt_master.py now names
   the checkers this way, so a rebuild from scratch cannot bring the clash back and this step finds nothing to do.
2. **The truce's dead click comes back** on the two captains in `Fixt truce begins` and `Fixt the hill goes quiet` (the
   first 0.99.68 build took it off on a wrong diagnosis). A master's challenge replaces it a second later, when the
   delayed `answers` relays fire (build_crypt_bonecaller_068.py).
3. **When the line breaks**, each of the five outcomes in `Fixt the line break check` also moves the Bonecaller's click
   to its closing node, `29 the line broken` (through a canned action, so its tree never names itself).
4. **A marker, `Fixt captains mended`**, always on, tells the Bonecaller's return node that this Plateau has the mended
   names; a Plateau entered before 0.99.68 lacks it and gets the dialogue repair instead.

A map change: a Plateau not yet entered. The old tree's rename reaches every save but does nothing there (no checker of
the new name exists in an old Plateau). Run after build_crypt_master.py and build_crypt_tide.py, before
build_crypt_bonecaller_068.py. A rerun is a no-op.

    python tools/build_crypt_captains_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi, activate
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, TREE, name_of, talk_click, rename_part

SHORTS = {"Sergeant": "Revenant Sergeant", "Bonewright": "Bonewright"}
RENAME = {"duel": "is dueling", "bound": "is bound"}
MENDED = "Fixt captains mended"
BROKEN = "Fixt the line broken"
LINE_CAN = "Common Objects and Scripts/Fixt Bonecaller Line Broken"
CLOSING = "29 the line broken"
BC_REF = "Levels/4 Crypt/Dialog/The Bonecaller"


def closing_click():
    from build_crossroads_standard import forget_specifier, specifier
    talk = ("CDisplayDialogTreeAction", [("Dialog Tree File", BC_REF), ("Node ID", CLOSING), ("Speaker", "$trigger"),
                                         ("Player Being Spoken To", "$Instigator")])
    return multi([forget_specifier("Bonecaller"), specifier("Bonecaller", "GetCloseThenTalk", talk)])


def build_line_can():
    rel = "Resources/" + LINE_CAN + ".can"
    if (lhbuild.FX / rel).exists():
        return 0
    lhbuild.write_map(rel, B("CCannedObject", [("Object", closing_click())]))
    register([rel])
    return 1


def ref_pattern(old):
    """Existence checks and activate/deactivate of the checker; never a relay fire."""
    return re.compile(r"(Name To Check For=|(?:CActivateAction|CDeactivateAction)\r\n(\t*)\{\r\n\2\t?Target Name=)" + re.escape(old) + r"\r\n")


def rename_refs(t):
    n = 0
    for s in SHORTS:
        for k, v in RENAME.items():
            old, new = "Fixt %s %s" % (s, k), "Fixt %s %s" % (s, v)
            t, m = ref_pattern(old).subn(lambda x: x.group(1) + new + CR, t)
            n += m
    return t, n


def restore_dead_click(z, name):
    p = [q for q in parts(z) if name_of(q) == name][0]
    if re.search(r"CAddAIAction\r\n\t*\{\r\n\t*Target Name=Revenant Sergeant\r\n", p):
        return z, 0
    a = p.index("Action=Array" + CR, p.index("CMultipleActionsAction"))
    m = re.compile(r"Item Count=(\d+)\r\n").search(p, a)
    add = [x for who in SHORTS.values() for x in talk_click(who)]
    p2 = p[:m.start()] + "Item Count=" + str(int(m.group(1)) + len(add)) + CR + "".join("Action=" + B(*x) for x in add) + p[m.end():]
    return z.replace(p, p2, 1), 1


def build_map():
    z = lhbuild.read(MAP)
    n_parts = len(parts(z))
    done = 0
    # 1. the checkers' own parts
    for p in parts(z):
        nm = name_of(p)
        for s in SHORTS:
            for k, v in RENAME.items():
                if nm == "Fixt %s %s" % (s, k) and "Model=Editor/Checker" in p and "CRelayAI" not in p:
                    z = z.replace(p, rename_part(p, "Fixt %s %s" % (s, v)), 1)
                    done += 1
    z, n = rename_refs(z)
    done += n
    # 2. the truce's dead click back on the captains
    for name in ("Fixt truce begins", "Fixt the hill goes quiet"):
        z, n = restore_dead_click(z, name)
        done += n
    # 3. the line's break moves the Bonecaller's click
    if LINE_CAN not in z:
        pat = re.compile(r"(\r\n)(\t*)Action=CActivateAction\r\n\2\{\r\n\2\tTarget Name=" + re.escape(BROKEN) + r"\r\n")
        hits = list(pat.finditer(z))
        assert len(hits) == 5, len(hits)
        for m in reversed(hits):
            s = m.start() + 2
            e = lhbuild.balanced(z, s)
            z = z[:s] + "Action=" + B(*multi([activate(BROKEN), ("CUseCannedActionAction", [("Canned Object", LINE_CAN)])])).rstrip(CR) + z[e:]
            done += 1
    # 4. the marker
    if "\t\t\tName=" + MENDED + CR not in z:
        z = lhbuild.add_parts(z, [lhbuild.marker(MENDED, 7400, 4300)])
        n_parts += 1
        done += 1
    if not done:
        return 0
    lhbuild.write_map(MAP, z)
    z3 = lhbuild.read(MAP)
    assert z3.count("\n") == z3.count(CR)
    names = [name_of(p) for p in parts(z3)]
    assert len(names) == n_parts, (len(names), n_parts)
    for s in SHORTS:
        for k in RENAME:
            assert names.count("Fixt %s %s" % (s, k)) == 1 and names.count("Fixt %s %s" % (s, RENAME[k])) == 1, (s, k)
    return done


def build_tree():
    t = lhbuild.read(TREE)
    t2, n = rename_refs(t)
    if not n:
        return 0
    assert t2.count("\n") == t2.count(CR)
    (lhbuild.FX / TREE).write_bytes(t2.encode("latin-1"))
    return n


def main():
    print("line can:", build_line_can())
    print("plateau:", build_map())
    print("old tree renames:", build_tree())


if __name__ == "__main__":
    main()
