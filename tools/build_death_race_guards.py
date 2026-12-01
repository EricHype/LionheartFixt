"""Two relays that a wand ran once per death now act once. Reported on 0.99.54: Maury had no talk cursor after "all the
enemies dying at the same time due to my wand", and a reload cured it. tools/check_death_race.py found the pattern
twice where a repeat does harm (docs/engine-notes.md, "A death script can run many times at once"):

- `3 Montaillou/01 Hamlet Exterior`, `Give Shepherd his dialog tree`: five Vodyanoi deaths, each seeing none alive,
  ran Maury's hand-back five times -- five specifier swaps and five stacked temporary tasks. Its own last action
  switches on `alive` (which Henri's greeting also reads), so the acting branch now asks that `alive` is not yet on.
- `3 Montaillou/02 Hamlet Burned`, `knight shows portal trigger`: five attacker deaths stacked five `CGoToAI` tasks on
  the knight and five balloons. Vanilla already switches this relay off from `Spaniards Attack Player`, so it now
  switches itself off as it acts, last, as vanilla's self-deactivating relays do.

Map edits: only maps not yet entered. A rerun is a no-op.

    python tools/build_death_race_guards.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_shrine_repairs import register
from check_death_race import races

HAMLET = "Levels/3 Montaillou/01 Hamlet Exterior.zax"
BURNED = "Levels/3 Montaillou/02 Hamlet Burned.zax"


def part_span(z, name):
    m = re.search(r"\n\t*Name=" + re.escape(name) + r"\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    return k, lhbuild.balanced(z, k)


def guard_maury(z):
    s, e = part_span(z, "Give Shepherd his dialog tree")
    p = z[s:e]
    if "Name To Check For=alive" + CR in p:
        return z, False
    m = re.search(r"Else=CIfAction\r\n(\t*)\{\r\n(\t*)If=(CIsAliveAction\r\n\t*\{\r\n\t*Name To Check For=Maury the Shepherd\r\n"
                  r"\t*Desired Minimum Count=1\r\n\t*\})\r\n", p)
    assert m, "maury relay shape"
    alive_maury = re.sub(r"\r\n\t*", CR, m.group(3))
    cond = ("CAndAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR + "Action=" + alive_maury + CR +
            "Action=" + B("CNotAction", [("Action", ("CCheckExistenceAction", [("Name To Check For", "alive"),
                                                                               ("Desired Minimum Count", "1")]))]) +
            "}" + CR + "Early Exit=0" + CR + "}")
    p = p[:m.start(3)] + cond + p[m.end(3):]
    assert "Target Name=alive" + CR in p
    return z[:s] + p + z[e:], True


def guard_knight(z):
    name = "knight shows portal trigger"
    s, e = part_span(z, name)
    p = z[s:e]
    if re.search(r"CDeactivateAction\r\n\t*\{\r\n\t*Target Name=" + re.escape(name) + r"\r\n", p):
        return z, False
    m = re.search(r"\r\n\t*Else=(CAssignTemporaryTaskAction\r\n)", p)
    assert m, "knight relay shape"
    v = m.start(1)
    ve = lhbuild.balanced(p, v)
    task = p[v:ve]
    assert "Target=knight near portal" + CR in task
    wrapped = ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR +
               "Action=" + task + CR + "Action=" + B(*lhbuild.deactivate(name)) + "}" + CR + "}")
    return z[:s] + p[:v] + wrapped + p[ve:] + z[e:], True


def main():
    done = []
    for rel, fn, relay in ((HAMLET, guard_maury, "Give Shepherd his dialog tree"),
                           (BURNED, guard_knight, "knight shows portal trigger")):
        z, changed = fn(lhbuild.read(rel))
        if changed:
            assert relay not in [r for r, _, _ in races(z)], relay
            lhbuild.write_map(rel, z)
            done.append(rel)
    if done:
        register(done)
    print("death race guards:", done)


if __name__ == "__main__":
    main()
