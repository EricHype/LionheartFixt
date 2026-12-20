"""Kills move the crypt's war tide, and the herald comes in a fight. 0.99.68.

From the 0.99.67 playtest (a Necromancer with raised dead and three companions): "The herald of the bonecaller never
appeared" and "When i killed a bunch of the knights or jhenne, the war tide didn't change." The save had every herald
oval still armed and `Fixt herald met` off: `Fixt the hill is calm` (build_herald_quiet.py) went off whenever anyone on
the player's side hit one of the dead, and a party with summons hits them all the way across the ring, so no oval ever
asked during a calm tick. Once the player swore, the sworn veto closed them for good.

1. **Calm is the player's own blow.** Only a hit whose `$Instigator` is `Player` or `Player Shot` (Player1 or its
   spells and missiles; companions and summons are `Player Friend`) clears `Fixt the hill is calm`.
2. **The herald comes anyway after about 8 seconds.** Each herald oval keeps every other veto (sworn, writ, met, turned,
   fallen, quiet: they sit inside the oval's body), but a player who stays in it 8 seconds while it is not calm gets the
   herald. Two checkers per oval: `<oval> waits` starts the timer, `<oval> waited` lets the body run; leaving the oval
   clears both.
3. **A knight group wiped out moves the tide 1 toward the dead.** A group is a spawn name in KNIGHT_NAMES (seven; the
   relief knights share the reserve's name). Every knight generator's death script asks, a second later, whether any of
   its name still lives; the first time none does, the tide moves -1 and the report runs. Each group once.
4. **Jehanne's death moves it 2**, once, and sets the player variable `Fixt Jehanne Fallen` to 1 (permanent and
   accumulating, the form that records; written once).

Sworn players only, the maintainer's call: a wipe or Jehanne's death moves the tide only while `Fixt Sworn to the
Bonecaller` is 1 or more on Player1 at that moment. An oathbreaker reads 0 (the break takes the oath's 1 back) and
does not count. Jehanne's death sets `Fixt Jehanne Fallen` on every route, since the relic guards read it, and a
group wiped while unsworn is still used up. **The slip's pain does not count:** `Fixt the line slips` kills the
Forward and Reserve knights outright, so it raises `Fixt slip pain window` first and lowers it 3 seconds later,
and the group checks skip while it is up. Otherwise the slip cost a second step and the recovery (TI7) could not
climb back to +1. The kills write the tide and run the report only; they do not call the Plateau's hold
or slip checks, which keep their own triggers. **A floor of -10**, a bound and nothing more: every reader of the tide
is a threshold (the report, the Efreeti, the commander and the Plateau's checks read >= 1, >= 0, <= 0 or <= -1), so a
lower value reads as "giving ground" and misbehaves nowhere. A sworn player starts at -3 from the oath, and the user's
report was a sworn player whose kills moved nothing, so the floor must sit well below that. Every move runs the report,
which prints the standing line. The captains' claims and the oath move the tide on their own events, so nothing is
counted twice.

Map changes: a save that has not entered the Doomed Plateau. Run after build_crypt_qa66_fixes.py and before
build_crypt_captains_068.py and build_crypt_bonecaller_068.py, in that order (bonecaller stays last). A rerun is a no-op.

    python tools/build_crypt_tide_kills_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, multi, activate, deactivate, exists, if_action, relay, delay
from build_shrine_druids import parts
from build_shrine_repairs import register
import build_crypt_front as f
from build_crypt_front import MAP, TIDE, VARS, KNIGHT_NAMES, name_of, xy, not_, modify
from build_crypt_master import alive, append_destroyed
from build_crypt_tide import call_report
from build_herald_quiet import STRUCK, CALM, tabbed, field_value

WAIT_S = "8"
FLOOR = "-10"
JEHANNE_TIDE = "Fixt Jehanne fall moved the line"
JEHANNE_VAR = VARS + "Fixt Jehanne Fallen"
GROUP_GONE = "Fixt knights gone %s"
GROUP_CHECK = "Fixt knights fall %s"
SLIP_PAIN = "Fixt slip pain window"
SWORN_VAR = VARS + "Fixt Sworn to the Bonecaller"
HERALD_OVAL = re.compile(r"Fixt herald (ring \d+|at .+)$")


def tide_p(cmp, value):
    """The tide read off Player1: in a death script $Instigator is the killer."""
    return ("CExpressionAction", [("Expression", (cmp, [("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", TIDE)])),
                                                         ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", value)]))])),
                                  ("Character to get attributes from", "Player1")])


def toward_dead(step):
    """Move the tide `step` (1 or 2) toward the dead, no lower than FLOOR, with the report when it moved."""
    one = multi([modify(TIDE, "-1", "Crypt war tide"), call_report()])
    two = multi([modify(TIDE, "-2", "Crypt war tide"), call_report()])
    floor = int(FLOOR)
    if step == 1:
        return if_action(tide_p("CIsGreaterThanOrEqual", str(floor + 1)), one)
    return if_action(tide_p("CIsGreaterThanOrEqual", str(floor + 2)), two,
                     if_action(tide_p("CIsGreaterThanOrEqual", str(floor + 1)), one))


def own_blow():
    """The player's own hit or spell. Companions and summons are Player Friend; Player Shot is the player's projectiles."""
    return ("CCheckCategoryAction", [("Target Name", "$Instigator"), ("Category to check for", "Player,Player Shot")])


def calm_is_own(z):
    old = f.flat(if_action(f.by_player(), activate(STRUCK)))
    new = f.flat(if_action(own_blow(), activate(STRUCK)))
    z, n = re.subn(tabbed(old), lambda m: new, z)
    assert n >= 100, n
    print("   calm: %d damaged scripts now count only the player's own blow" % n)
    return z


def herald_backstop(z):
    ovals = [p for p in parts(z) if HERALD_OVAL.match(name_of(p)) and "CTouchingOvalTriggerAI" in p]
    assert len(ovals) >= 12, len(ovals)
    calm_gate = re.compile(r"CIfAction\r\n\{\r\nIf=CCheckExistenceAction\r\n\{\r\nName To Check For=" + re.escape(CALM) + r"\r\n")
    new_parts = []
    for p in ovals:
        n = name_of(p)
        wait, ready = n + " waits", n + " waited"
        start = if_action(not_(exists(wait)), multi([activate(wait), delay(WAIT_S, if_action(exists(wait), activate(ready)))]))
        q = p
        for key in ("Enter Action", "Repeat Action"):
            v, e = field_value(q, key)
            gated = CR.join(line.lstrip("\t") for line in q[v:e].split(CR))
            assert calm_gate.match(gated), (n, key)
            k = gated.index("Then=") + len("Then=")
            body = gated[k:lhbuild.balanced(gated, k)]
            assert "Fixt herald met" in body, n
            q = q[:v] + f.flat(if_action(exists(CALM), body, if_action(exists(ready), body, start))) + q[e:]
        v, e = field_value(q, "Exit Action")
        assert not q[v:e].strip(), n
        q = q[:v] + f.flat(multi([deactivate(wait), deactivate(ready)])) + q[e:]
        assert z.count(p) == 1, n
        z = z.replace(p, q, 1)
        x, y = xy(p)
        new_parts += [lhbuild.checker(wait, x + 20, y + 20), lhbuild.checker(ready, x + 40, y + 20)]
    print("   herald: %d ovals offer after %s s in a fight" % (len(ovals), WAIT_S))
    return lhbuild.add_parts(z, new_parts)


def sworn_now():
    """Sworn at the moment of the wipe, read off Player1. An oathbreaker reads 0 here: the oath's break takes the 1 back."""
    return ("CExpressionAction", [("Expression", ("CIsGreaterThanOrEqual", [
        ("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", SWORN_VAR)])),
        ("Operator", ""), ("Operand2", ("CConstant", [("Constant Value", "1")]))])),
        ("Character to get attributes from", "Player1")])


def slip_window(z):
    """The slip's pain kills the Forward and Reserve knights. Its relay raises SLIP_PAIN first and lowers it 3 seconds
    later, after the group checks (1 second after each death) have run, so those deaths move nothing. The groups are not
    marked gone: relief knights carry the Reserve name, and a later wipe of them still counts."""
    p = [q for q in parts(z) if name_of(q) == "Fixt the line slips"]
    assert len(p) == 1
    p = p[0]
    assert p.count("CPainAction") >= 1
    a = p.index("Action=Array", p.index("CRelayAI"))
    m = re.compile(r"Item Count=(\d+)\r\n").search(p, a)
    ind = re.search(r"\n(\t*)Action=", p[m.end() - 2:]).group(1)
    q = p[:m.start()] + "Item Count=" + str(int(m.group(1)) + 2) + CR + ind + "Action=" + f.flat(activate(SLIP_PAIN)) + CR + \
        ind + "Action=" + f.flat(delay("3", deactivate(SLIP_PAIN))) + CR + p[m.end():]
    assert z.count(p) == 1
    return z.replace(p, q, 1)


def kills(z):
    gens = [p for p in parts(z) if "Character Templates/Undead Templar" in p and "CGeneratorAI" in p]
    by_name = {}
    for p in gens:
        m = re.search(r"\n\t*New Name=([^\r\n]*)", p)
        if m and m.group(1) in KNIGHT_NAMES:
            by_name.setdefault(m.group(1), []).append(p)
    assert set(by_name) == set(KNIGHT_NAMES), sorted(by_name)
    for k, ps in by_name.items():
        for p in ps:
            assert "New Destroyed Action=" in p, k
            assert z.count(p) == 1, k
            z = z.replace(p, append_destroyed(p, delay("1", relay(GROUP_CHECK % k))), 1)
    j = [p for p in parts(z) if name_of(p) == "Joan of Arc Generator"]
    assert len(j) == 1
    fall = if_action(not_(exists(JEHANNE_TIDE)), multi([activate(JEHANNE_TIDE), modify(JEHANNE_VAR, "1", "Jehanne fallen"),
                                                        if_action(sworn_now(), toward_dead(2))]))
    z = z.replace(j[0], append_destroyed(j[0], fall), 1)
    z = slip_window(z)
    x0, y0 = xy([p for p in parts(z) if name_of(p) == "Fixt the line break check"][0])
    new_parts = [lhbuild.checker(JEHANNE_TIDE, x0, y0 + 120), lhbuild.checker(SLIP_PAIN, x0 + 20, y0 + 120)]
    for i, k in enumerate(KNIGHT_NAMES):
        gone = GROUP_GONE % k
        check = if_action(not_(exists(gone)), if_action(not_(exists(SLIP_PAIN)), if_action(
            not_(alive(k)), multi([activate(gone), if_action(sworn_now(), toward_dead(1))]))))
        new_parts += [lhbuild.relay_part(GROUP_CHECK % k, check, x0 + 20 * i, y0 + 140, once="0"),
                      lhbuild.checker(gone, x0 + 20 * i, y0 + 160)]
    print("   kills: %d knight generators in %d groups, and Jehanne" % (sum(len(v) for v in by_name.values()), len(by_name)))
    return lhbuild.add_parts(z, new_parts)


def main():
    z = lhbuild.read(MAP)
    if "\t\t\tName=" + JEHANNE_TIDE + CR in z:
        print("0 change(s)")
        return
    # stale-builder guard: the herald ovals and the tide report must already be in place
    assert "Name=Fixt herald ring 5" + CR in z and "Fixt Crypt Tide Report" in z and "Name=Fixt the line break check" + CR in z
    z = calm_is_own(z)
    z = herald_backstop(z)
    z = kills(z)
    lhbuild.write_map(MAP, z)
    register([MAP])
    print("1 change(s)")


if __name__ == "__main__":
    main()
