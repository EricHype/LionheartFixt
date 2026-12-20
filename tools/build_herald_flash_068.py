"""The Bonecaller's herald appears beside the player in a flash, the way a summons does, instead of walking there.

Reported on 0.99.68: "the herald not appearing ... why didn't he walk to me?" In that save and in the QuickSave before
it, the herald stood on its spawn spot (6801,5175, ring 6's, which ring 7 shares) and had never moved; the offer opened
anyway from 12 seconds or the walk's own end, with the speaker 430 units off. The 0.99.59 bot walked heralds out of
rings 9 and 12 only.

* **Made where you stand.** Vanilla's summons are not teleported: `CCreateEntityFromCanAction` builds the creature from
  its can at `$Trigger` (73 vanilla uses). Each scene does that with the herald's can at `Player1`, a little off, so
  it lands a step or two away wherever in the oval the scene fires: on entry, or after the 8 second wait mid-fight,
  when the player can be anywhere in it. A first build spawned it on each oval's marker instead; the bot found it 220
  units off at the screen's edge after the wait. `CTeleportAction` on a creature took the player out of the map.
* **The same setup.** The oval's generator applied it on spawn (`$Instigator`); a created creature gets none, so the
  generator's own After Action runs right after the creation with the herald's name in place of `$Instigator`, except
  inside its damaged handler, where `$Instigator` is the attacker.
* **The flash and the offer.** Vanilla's `Summoning/Raise Undead` effect plays on the herald (20 vanilla uses), and the
  offer opens 1.5 seconds later in place of the walk. The 12 second fallback and the 20 second safety end stay as they
  were (`Fixt herald spoke` lets one open it).
* **Gone:** the 12 ovals' herald generators and meeting markers, which nothing else names.

Run after build_herald_exits.py and the other crypt builders. Map edits: a save that has not entered the Doomed
Plateau. A rerun is a no-op.

    python tools/build_herald_flash_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crypt_front import MAP, HERALD, HERALD_CAN, name_of, flat, say, gen_after

OLD_TEXT = "One of the dead steps out of the horde and comes towards you, an empty hand raised."
NEW_TEXT = "Bone-light flares, and one of the dead stands before you, an empty hand raised."
EFFECT = "Spell Effects/Hits and Effects/Summoning/Raise Undead"
OFFSET = "60"
SITE = re.compile(r"Fixt herald (ring \d+|at (Misc Crypt 4|Misc Crypt 3|Ante Chamber gate))")


def effect(at):
    return ("CSpawnEffectAction", [("Explosion Model", EFFECT), ("Location Entity", at),
                                   ("Make effect a child of the location entity", "0"), ("X Offset", "0"), ("Y Offset", "0"),
                                   ("Height Offset", "0"), ("Play Default Sound", "1"), ("Action to execute After Effect", "")])


def create():
    return ("CCreateEntityFromCanAction", [("New Location", "Player1"), ("Copy Height", "0"), ("Random Location Delta", OFFSET),
                                           ("Warp Behavior", ""), ("Canned Entity to Create", HERALD_CAN), ("New Name", HERALD)])


def by_name(after):
    """The generator's After Action, aimed at the herald by name; its damaged handler keeps $Instigator (the attacker)."""
    k = after.index("New Damaged Action=")
    e = balanced(after, k)
    fix = lambda s: re.sub(r"((?:Target|Entity) Name=)\$Instigator\r", lambda m: m.group(1) + HERALD + CR, s)
    head, tail = fix(after[:k]), fix(after[e:])
    assert "$Instigator" not in head + tail, head + tail
    return head + after[k:e] + tail


def unwalk(p):
    """Each CAssignTemporaryTaskAction (the walk, 0.5 s after the spawn) becomes its own Done action's offer, 1.5 s
    after the spawn, so the flash shows before the conversation covers it."""
    out, n = p, 0
    while True:
        s = out.find("CAssignTemporaryTaskAction" + CR)
        if s < 0:
            return out, n
        e = balanced(out, s)
        task = out[s:e]
        d = task.index("Done action=CMultipleActionsAction")
        k = task.index("CIfAction" + CR, d)
        offer = task[k:balanced(task, k)]
        assert "Name To Check For=" + HERALD in offer and "CDisplayDialogTreeAction" in offer
        rest = out[e:]
        assert re.match(r"\r\n\t*Delay=0\.5\r\n", rest), rest[:80]
        out = out[:s] + offer + rest.replace("Delay=0.5", "Delay=1.5", 1)
        n += 1


def replace_blocks(p, cls, test, make):
    """Replace every `cls` block in p that passes test with make(block); returns (text, count)."""
    out, n, at = p, 0, 0
    while True:
        i = out.find(cls + CR, at)
        if i < 0:
            return out, n
        j = balanced(out, i)
        if test(out[i:j]):
            rep = make(out[i:j]).rstrip(CR)
            out = out[:i] + rep + out[j:]
            at = i + len(rep)
            n += 1
        else:
            at = j


def build_map():
    z = lhbuild.read(MAP)
    if NEW_TEXT in z:
        return []
    ps = parts(z)
    named = {}
    for p in ps:
        named.setdefault(name_of(p), []).append(p)
    sites = [p for p in ps if SITE.fullmatch(name_of(p)) and "CTouchingOvalTriggerAI" in p]
    assert len(sites) == 12, [name_of(p) for p in sites]
    gone = set()
    for p in sites:
        name = name_of(p)
        gens = set(re.findall(r"Target Name=(Fixt herald [^\r\n]* herald)\r", p))
        assert len(gens) == 1, (name, gens)
        gen = gens.pop()
        (g,) = named[gen]
        a, b = gen_after(g)
        # create, then the generator's setup by name, then the flash on him: one array item in place of the activation
        arrive = ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=3" + CR +
                  "Action=" + flat(create()) + CR + "Action=" + by_name(g[a:b]).rstrip(CR) + CR +
                  "Action=" + flat(effect(HERALD)) + CR + "}" + CR + "}")
        q, n = replace_blocks(p, "CActivateAction", lambda blk: "Target Name=" + gen + CR in blk, lambda blk: arrive)
        assert n == 4, (name, n)
        q, walks = unwalk(q)
        assert walks == 4 == p.count(OLD_TEXT), (name, walks)   # enter and repeat, each calm and waited
        q, n = replace_blocks(q, "CPrintCombatTextAction", lambda blk: OLD_TEXT in blk, lambda blk: flat(say(NEW_TEXT)))
        assert n == 4
        assert "CAssignTemporaryTaskAction" not in q and gen + CR not in q and name + " meets you" not in q
        z = z.replace(p, q, 1)
        gone |= {gen, name + " meets you"}
        print("  ", name, "-> created at Player1, setup from", gen)
    for nm in sorted(gone):
        (part,) = named[nm]
        k = z.index(part + CR)
        z = z[:k] + z[k + len(part) + len(CR):]
    for nm in gone:
        assert "=" + nm + CR not in z, nm
    lhbuild.write_map(MAP, z)
    print("   removed", len(gone), "generators and markers")
    return [MAP]


def main():
    done = build_map()
    if done:
        register(done)
    print("herald flash:", done)


if __name__ == "__main__":
    main()
