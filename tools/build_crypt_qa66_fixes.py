"""Five crypt defects from the 0.99.66 overnight bot pass (LionheartModTools/docs/bot-qa-results-crypt66.md). 0.99.67.

  1. **The dead did not go berserk** (OB3). The oath relay sets every kind of the Bonecaller's dead to target
     `Player,Player Friend,Scripted Custom 1,Scripted Custom 2` and sends them to combat, and a moment later they are back
     on `Player,Player Friend`. Two bot probes set the same targets 6 and 8 seconds after the death; they stuck, and the
     dead fought each other ("Ghoulish Hag hit Skeleton"). The relay now sets them again 2 and 6 seconds after it runs.
  2. **The oath's break moved the tide two steps** (OB2), and printed "The knights' line is giving ground." twice. The
     relay switches the sworn checker off first, so the Bonecaller's own ground claim (build_crypt_front.build_claims)
     sees an unsworn player and pays its +1 and report as well. The relay's own +1 and report are gone; the claim's stand.
  3. **The instrument's line break recorded 3, not 4** (HO13). `Fixt Crypt Line Broken` was written in the
     non-permanent, non-accumulating form. A bot probe on the sworn instrument's save wrote that form: 4 recorded as 3,
     2 as 1. The tide's form (permanent, accumulating) recorded 4 as 4. So every ending was off by one, the master's
     too: "one of each" read as "both bound". All five writes now use the tide's form; a sweep found no other Fixt
     write of 2 or more in the old form. Each runs once, behind `Fixt the line broken`, so adding to 0 gives the exact value.
  4. **A sworn player was paid twice for the same door** (HO11, HO13). Jehanne's death paid 5,000 XP and "The door is
     open. Your side of the Bonecaller's bargain is kept.", then the line break paid 4,000 (master) or 2,000 (instrument)
     with its own line. The maintainer's call: on the master or instrument route the door pays nothing, and its 5,000
     moves into the route's award, now 9,000 and 7,000. A save sworn before 0.99.64, on neither route, still gets the door.
  5. **A sworn player at +1 got the garrison's hold** (TI10): "Knights come up from the rear of the keep and take the
     line forward." and the reserve knights. In each of the Plateau's 11 tide checks the hold's call now also needs the
     player not sworn, as the recovery already did. The call is gated, not the hold, since the hold fires only once.

Map changes need a save that has not entered the Doomed Plateau. Run after build_crypt_oathbreaker.py. A rerun is a
no-op.

    python tools/build_crypt_qa66_fixes.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, multi, relay, exists, if_action, delay, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, name_of, target, not_, flat, DOOR_XP
from build_crypt_master import LINE, MASTER_CK, INSTRUMENT_CK, MASTER_XP, INSTRUMENT_XP
from build_crypt_oathbreaker import BROKEN_OFF, DEAD, BERSERK, SWORN_CK
from build_crypt_tide import REPORT

RESETS = ("2", "6")
NEW_XP = {MASTER_XP[0]: (MASTER_XP[1], "9000"), INSTRUMENT_XP[0]: (INSTRUMENT_XP[1], "7000")}


def block_at(t, k):
    """The action block whose class name starts at k, as (start, end) of the `Action=` line through the closing brace."""
    s = t.rindex(CR, 0, k) + len(CR)
    return s, balanced(t, k)


def oath_relay(t):
    p = [q for q in parts(t) if name_of(q) == BROKEN_OFF]
    assert len(p) == 1
    old = p[0]
    q = old
    # 2. the relay's own tide step and report out
    cut = []
    for m in re.finditer(r"Action=CAddCharacterModifierToCharacterAction\r\n", q):
        k = m.start() + len("Action=")
        s, e = block_at(q, k)
        if "Game Scripting Variables/Crypt War Tide" + CR in q[s:e]:
            cut.append((s, e))
    for m in re.finditer(r"Action=CDelayAction\r\n", q):
        k = m.start() + len("Action=")
        s, e = block_at(q, k)
        if "Canned Object=" + REPORT + CR in q[s:e]:
            cut.append((s, e))
    assert len(cut) == 2, cut
    for s, e in sorted(cut, reverse=True):
        q = q[:s] + q[e + len(CR):]
    # 1. the berserk targets again, twice
    again = [delay(d, multi([target(n, BERSERK) for n in DEAD])) for d in RESETS]
    m = re.compile(r"Item Count=(\d+)\r\n").search(q, q.index("Action=CMultipleActionsAction"))
    n = int(m.group(1))
    assert n == 26, n
    q = q[:m.start()] + "Item Count=" + str(n - 2 + len(again)) + CR + "".join("Action=" + flat(a) + CR for a in again) + q[m.end():]
    return t.replace(old, q, 1)


def line_writes(t):
    """3. The five `Fixt Crypt Line Broken` writes, in the tide's form."""
    n = 0
    for m in reversed(list(re.finditer(r"CAddCharacterModifierToCharacterAction\r\n", t))):
        s = m.start()
        e = balanced(t, s)
        b = t[s:e]
        if "Derived character attribute to modify=" + LINE + CR not in b:
            continue
        nb, k = re.subn(r"Modifier Description=\r\n", "Modifier Description=Crypt line broken" + CR, b, count=1)
        nb, k2 = re.subn(r"Modification is permanent=0\r\n", "Modification is permanent=1" + CR, nb, count=1)
        nb, k3 = re.subn(r"Allow Accumulation=0\r\n", "Allow Accumulation=1" + CR, nb, count=1)
        assert (k, k2, k3) == (1, 1, 1), (k, k2, k3)
        t = t[:s] + nb + t[e:]
        n += 1
    assert n == 5, n
    return t


def door(t):
    """4. The door pays nothing on a route; the route's award takes its 5,000."""
    j = [q for q in parts(t) if name_of(q) == "Joan of Arc Generator"]
    assert len(j) == 1
    jp = j[0]
    k = jp.index("Get XP Frome=" + DOOR_XP[0] + CR)
    s = jp.rindex("Then=CMultipleActionsAction", 0, k) + len("Then=")
    e = balanced(jp, s)
    paid = jp[s:e]
    assert "The door is open." in paid
    gated = flat(if_action(not_(exists(MASTER_CK)), if_action(not_(exists(INSTRUMENT_CK)), "@@")))
    t = t.replace(jp, jp[:s] + gated.replace("@@", paid) + jp[e:], 1)
    for name, (old, new) in NEW_XP.items():
        a = [q for q in parts(t) if name_of(q) == name]
        assert len(a) == 1
        b, k = re.subn(r"Experience Points=" + old + r"\r\n", "Experience Points=" + new + CR, a[0], count=1)
        assert k == 1, name
        t = t.replace(a[0], b, 1)
    return t


def hold_calls(t):
    """5. The hold's call needs the player not sworn, at each of the 11 tide checks."""
    hits = [m.start() for m in re.finditer(r"CTriggerRelayAction\r\n\t*\{\r\n\t*Relay Name=Fixt the line holds\r\n", t)]
    assert len(hits) == 11, len(hits)
    for s in reversed(hits):
        e = balanced(t, s)
        t = t[:s] + flat(if_action(not_(exists(SWORN_CK)), relay("Fixt the line holds"))) + t[e:]
    return t


def main():
    t = lhbuild.read(MAP)
    if "Experience Points=" + NEW_XP[MASTER_XP[0]][1] + CR in [q for q in parts(t) if name_of(q) == MASTER_XP[0]][0]:
        print("build_crypt_qa66_fixes: 0 file(s) changed")
        return
    t = oath_relay(t)
    t = line_writes(t)
    t = door(t)
    t = hold_calls(t)
    lhbuild.write_map(MAP, t)
    register([MAP])
    print("build_crypt_qa66_fixes: 1 file(s) changed")


if __name__ == "__main__":
    main()
