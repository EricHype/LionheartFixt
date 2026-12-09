"""The herald waits for a quiet moment (after the 0.99.60 playtest).

The bot's run on 0.99.61 accepted the herald's offer while Fang and Fernand were in melee with the dead, and the save
right after "I will hear him." already had the truce off. The truce turns the dead off the player and takes their Enemy
category, but a companion's blow already under way still lands, and any hit on the dead from the player's side breaks
the truce. Asked: "Can we only have the bonecaller show when we're not in combat?"

The engine has no in-combat test: no condition or expression the game uses reads combat state or nearby enemies. This
builds the one that matters, since it is exactly what breaks the truce: has anyone on the player's side hit one of the
dead lately.

  * **A hit marks it.** Every damaged script on the Plateau's dead (142 of them, the truce's own `breaks()`) also
    activates `Fixt dead struck` when the blow came from the player's side.
  * **A watch reads it.** One oval covering the whole map repeats every 2 seconds: a hit since the last tick clears
    `Fixt the hill is calm`, no hit sets it. So it reads calm after one full tick (2 to 4 seconds) without a blow.
  * **The herald waits for it.** Every herald oval (the ring round the door and the three exits) offers only when calm,
    and now asks again every second while the player stands in it, so a fight that ends inside an oval brings the
    herald then. Nothing is printed while it waits: the herald has not stepped out yet.

A map change: a save that has not entered the Doomed Plateau. Run after build_herald_exits.py and
build_crypt_playtest_fixes.py. A rerun is a no-op.

    python tools/build_herald_quiet.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, balanced, multi, activate, deactivate, exists, if_action, relay, delay
from build_shrine_druids import parts
from build_shrine_repairs import register
import build_crypt_front as f

STRUCK, CALM, WATCH, GRACE = "Fixt dead struck", "Fixt the hill is calm", "Fixt fighting watch", "Fixt truce grace"
TICK, ASK, GRACE_S = "2", "1", "10"


def tabbed(text):
    """A regex for `text` as it sits in the map, at any indentation."""
    return r"\r\n\t*".join(re.escape(line) for line in text.split(CR))


def field_value(p, key):
    """(start, end) of a one-level field's value inside part p: a nested block or the rest of the line."""
    m = re.search(r"\n\t*" + re.escape(key) + "=", p)
    assert m, key
    v = m.end()
    line_end = p.index(CR, v)
    return (v, balanced(p, v)) if p[v:line_end].strip() and p[line_end + 2:].lstrip("\t").startswith("{") else (v, line_end)


def own_hit():
    return ("CCheckCategoryAction", [("Target Name", "$Instigator"), ("Category to check for", "Player")])


def grace(z):
    """The second play run: the herald came only when calm and the truce began, then a companion's blow broke it within
    10 seconds. A companion can hold one of the dead as its target without swinging at it, and the truce takes the
    Enemy category away but not a target already held; the engine has no action that clears one. So for the truce's
    first GRACE_S seconds only the player's own blow breaks it, and a companion finishes what it started."""
    if "\t\t\tName=" + GRACE + CR in z:
        return z, False
    old = f.flat(f.breaks())
    new = f.flat(if_action(f.by_player(), if_action(exists(f.TRUCE), if_action(
        f.not_(exists(GRACE)), relay("Fixt truce breaks"), if_action(own_hit(), relay("Fixt truce breaks"))))))
    z, n = re.subn(tabbed(old), lambda m: new, z)
    assert n >= 100, n
    p = [q for q in parts(z) if f.name_of(q) == "Fixt truce begins"]
    assert len(p) == 1
    p = p[0]
    m = re.compile(r"Item Count=(\d+)\r\n").search(p, p.index("CRelayAI"))
    q = p[:m.start()] + "Item Count=" + str(int(m.group(1)) + 2) + CR + "Action=" + B(*activate(GRACE)) + \
        "Action=" + B(*delay(GRACE_S, deactivate(GRACE))) + p[m.end():]
    z = z.replace(p, q, 1)
    z = lhbuild.add_parts(z, [lhbuild.checker(GRACE, 6509 + 140, 5384)])
    print("   grace: %d damaged scripts, %s s from the truce's start" % (n, GRACE_S))
    return z, True


def main():
    z = lhbuild.read(f.MAP)
    if "\t\t\tName=" + WATCH + CR in z:
        z, did = grace(z)
        if did:
            lhbuild.write_map(f.MAP, z)
        print("%d change(s)" % did)
        return
    # 1. every blow from the player's side on the dead marks it
    old = f.flat(f.breaks())
    new = f.flat(multi([if_action(f.by_player(), activate(STRUCK)), f.breaks()]))
    z, n = re.subn(tabbed(old), lambda m: new, z)
    assert n >= 100, n
    print("   damaged scripts marked:", n)
    # 2. the herald ovals ask only when calm, and ask again each second inside
    ovals = [p for p in parts(z) if re.match(r"Fixt herald (ring \d+|at .+)$", f.name_of(p)) and "CTouchingOvalTriggerAI" in p]
    assert len(ovals) >= 12, len(ovals)
    for p in ovals:
        v, e = field_value(p, "Enter Action")
        body = CR.join(line.lstrip("\t") for line in p[v:e].split(CR))
        assert body.startswith("CIfAction") and "Fixt herald met" in body, f.name_of(p)
        gated = f.flat(if_action(exists(CALM), body))
        q = p[:v] + gated + p[e:]
        rv, re_ = field_value(q, "Repeat Action")
        assert not q[rv:re_].strip(), f.name_of(p)
        q = q[:rv] + gated + q[re_:]
        q, k = re.subn(r"(\n\t*Repeat Every=)0\r\n", lambda m: m.group(1) + ASK + CR, q, count=1)
        assert k == 1
        assert z.count(p) == 1
        z = z.replace(p, q, 1)
    print("   herald ovals gated:", len(ovals))
    # 3. the watch: the whole map, every TICK seconds
    xs = [float(a) for a in re.findall(r"\n\t\t\tPosition X=([-\d.]+)", z)]
    ys = [float(a) for a in re.findall(r"\n\t\t\tPosition Y=([-\d.]+)", z)]
    cx, cy = round((min(xs) + max(xs)) / 2), round((min(ys) + max(ys)) / 2)
    half_w, half_h = (max(xs) - min(xs)) / 2 + 400, (max(ys) - min(ys)) / 2 + 400
    radius = round(max(half_w, half_h / 0.712766) * 1.5)          # the corners too
    tick = if_action(exists(STRUCK), multi([deactivate(STRUCK), deactivate(CALM)]), activate(CALM))
    bx, by = 6509, 5384
    z = lhbuild.add_parts(z, [lhbuild.checker(STRUCK, bx + 100, by), lhbuild.checker(CALM, bx + 120, by),
                              lhbuild.touch_oval(WATCH, tick, cx, cy, radius=str(radius), once="0",
                                                 repeat_action=tick, repeat_every=TICK)])
    print("   watch at", (cx, cy), "radius", radius)
    z, _ = grace(z)
    lhbuild.write_map(f.MAP, z)
    register([f.MAP])
    print("1 change(s)")


if __name__ == "__main__":
    main()
