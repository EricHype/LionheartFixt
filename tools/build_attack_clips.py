"""Point creature weapons at clips their models have. Issue #15: "Bonewalker" flickering into GRANNY MODEL on the
Doomed Plateau, "the one that looks human ... while he is attacking".

A weapon's `CPlugInBehaviorPlaySequence{Sequence Name=X}` plays the model's clips whose `Short Name` starts with X:
vanilla's `Attack` plays `Attack01`/`Attack02`, its `AttackOneHanded` plays `AttackOneHanded01`/`02`. Name no clip and
the engine draws its "GRANNY MODEL" placeholder for the swing. The strike itself is a trigger inside the clip
(`Strike Current Target` in `OneHandedSwing_01.ANIMATION.TXT`), so a swing with no clip may land no hit either.

  * **The Bonecaller** (`Monster Cans/Undead/Boss Lich*.can`, three tiers, Fixt 0.21.0) wears the vanilla `Boss Lich`
    model, which no vanilla creature ever used and whose swings alone in the game are named `OneHandedSwing_01`/`_02`.
    The can was given the ghouls' `Attack`. Now `OneHandedSwing`, both swings at random as the can already asks.
    **Corrected 2026-12-30:** `OneHandedSwing` did not reach `OneHandedSwing_01`/`_02`. The bot watched him show GRANNY
    MODEL for as long as he fought after the turn. Vanilla's `Attack` reaches `Attack01` with no underscore, and these
    are the only underscore clips in the game, so the prefix rule above is unproven across `_`. Now the exact clip
    name `OneHandedSwing_01`, the form vanilla proves (`Attack01` on Vodyanoi Cave Super's weapon). One swing, not two.
  * **The Hujark General** (`5 Nostrodomus/Character Templates/Hujark General.can`, vanilla) wears `ShamanGreater`,
    which has no melee clip at all, under a melee weapon playing `AttackOneHanded`. Now `SpellCast`, the model's only
    attacking clip. It carries no strike trigger, so whether his blow lands is no worse than before; the placeholder
    is gone. Vanilla's own `Spellcast` weapons (the Wielders) are gestures with no damage, so there is no precedent
    for which way that goes.

`seq_sweep` over every Fixt can found these four and no others. Can edits, so they reach creatures spawned after
install. A rerun is a no-op.

    python tools/build_attack_clips.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, T
from build_shrine_repairs import register

LICH = [f"Resources/Monster Cans/Undead/Boss Lich{t}.can" for t in ("", " Tough", " Super")]
GENERAL = "Resources/Levels/5 Nostrodomus/Character Templates/Hujark General.can"
# the Lich went Attack -> OneHandedSwing (0.99.35) -> OneHandedSwing_01 (2026-12-30); either earlier name is replaced
EDITS = [(rel, ("Attack", "OneHandedSwing"), "OneHandedSwing_01") for rel in LICH] + [(GENERAL, ("AttackOneHanded",), "SpellCast")]


def build():
    done = []
    for rel, olds, new in EDITS:
        t = lhbuild.read(rel)
        n = T + "Sequence Name=" + new + CR
        found = [T + "Sequence Name=" + x + CR for x in olds if T + "Sequence Name=" + x + CR in t]
        if t.count(n) == 1 and not found:
            continue
        assert len(found) == 1 and t.count(found[0]) == 1, "%s: expected one weapon sequence of %s" % (rel, olds)
        o = found[0]
        i = t.index(o)
        assert "CPlugInBehaviorPlaySequence" in t[i - 300:i], "%s: %s is not a weapon sequence" % (rel, old)
        (lhbuild.FX / rel).write_bytes(t.replace(o, n, 1).encode("latin-1"))
        done.append(rel)
    if done:
        register(done)
    return len(done)


def main():
    print("attack clips:", build())


if __name__ == "__main__":
    main()
