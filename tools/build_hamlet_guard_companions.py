"""A companion who hits a Montaillou guard stays a companion. Reported on 0.99.55: after the hostile route with Fournier,
"when i left the building, the war golem left my party and became hostile", and "i have also seen fernand turn hostile".

Vanilla's hamlet guards each get a damage script (`01 Hamlet Exterior`, the `Guard Near Church` and `Knight 1/2`
generators) that, when the attacker is `Player` or `Player Friend`, fires `Make unspawned guard in Montaillou pissed`,
whose one action is `CGoToCombatAction{Enemy Name=$Instigator}`. In a damage script `$Instigator` is the attacker. The
engine's go-to-combat (`0x447c40`, docs/engine-notes.md) skips the player, but a companion is a `Player Friend`: it is
released, given a fight specifier, aimed at `Player,Player Friend` and put in `Enemy`. The save behind the report: the
golem hit a Montaillou guard (log 264), Fernand struck the golem three lines later, and the golem carries
`Category=Companion,Enemy`. The log's earlier "A companion has left your party" was the Soul Reaver summon, which does
not cross maps.

The relay now goes to combat only when `$Instigator` is neither `Player Friend` nor `Companion`. Its only callers are
those damage scripts, already gated on `Player,Player Friend`, so it does nothing useful left as it was; the guards
still turn on the player by name through `Damage a guard in Montaillou`. A sweep of every map found no other relay a
damage script sends its attacker into combat with.

A hamlet map edit: only a hamlet not yet entered. A rerun is a no-op.

    python tools/build_hamlet_guard_companions.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR
from build_shrine_repairs import register

HAMLET = "Levels/3 Montaillou/01 Hamlet Exterior.zax"
RELAY = "Make unspawned guard in Montaillou pissed"
SPARE = "Player Friend,Companion"


def main():
    z = lhbuild.read(HAMLET)
    m = re.search(r"\n\t*Name=" + re.escape(RELAY) + r"\r\n", z)
    k = z.rfind("Level Part=", 0, m.start())
    e = lhbuild.balanced(z, k)
    p = z[k:e]
    if "Category to check for=" + SPARE + CR in p:
        print("hamlet guard companions: []")
        return
    g = re.search(r"Activity=CRelayAI\r\n(?:.*\r\n)*?\t*Action=(CGoToCombatAction\r\n\t*\{\r\n\t*Enemy Name=\$Instigator\r\n\t*\})\r\n", p)
    assert g, "relay shape"
    go = B("CGoToCombatAction", [("Enemy Name", "$Instigator")]).rstrip(CR)
    guarded = B("CConditionalAction", [
        ("Try Action", ("CCheckCategoryAction", [("Target Name", "$Instigator"), ("Category to check for", SPARE)])),
        ("Succeed Action", ""), ("Fail Action", ("CGoToCombatAction", [("Enemy Name", "$Instigator")])),
        ("Return failure if the TryAction failes", "0")]).rstrip(CR)
    assert go.startswith("CGoToCombatAction")
    p = p[:g.start(1)] + guarded + p[g.end(1):]
    lhbuild.write_map(HAMLET, z[:k] + p + z[e:])
    register([HAMLET])
    print("hamlet guard companions:", [HAMLET])


if __name__ == "__main__":
    main()
