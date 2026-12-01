"""Find relays that many deaths fire at once, guarded only by "is anyone still alive". Reported on 0.99.54: Maury lost
his talk cursor after "all the enemies dying at the same time due to my wand", and a reload restored it.

The pattern (vanilla's, in `3 Montaillou/01 Hamlet Exterior`): five Vodyanoi share a death script that fires
`Give Shepherd his dialog tree`, and the relay acts only when no Vodyanoi is alive. Killed one by one, only the last
death passes that test. Killed in the same instant, every death sees none alive and the relay runs once per death:
five removals of Maury's talk specifier, five stacked temporary tasks, five re-added specifiers, and an AI tangled in
memory that a save writes out clean.

A relay is reported when all hold:

  * a death fires it: a `New Destroyed Action` in a map (a generator's or a script's, given to what it spawns or
    names), or a creature can's own `Destroyed Script Action` spawned in that map;
  * those deaths can be more than one creature: the generators' `Quantity to generate max` summed over every slot
    that fires it, two or more;
  * its action tests who is alive (`CIsAliveAction`), so it means to act once, on the last death;
  * nothing makes it act once: its `CRelayAI` is not `Trigger Only Once=1`, it does not deactivate or delete itself,
    and it does not both check and set a marker of its own.

`races(text, can_deaths)` serves validate.py's `death-race`; run alone, this surveys every map in the game, vanilla
and Fixt, through lhbuild.read.

    python tools/check_death_race.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild

CR = "\r\n"
PART = re.compile(r"\r\n\t\tLevel Part=")
DEATH = re.compile(r"(New Destroyed Action|Destroyed Script Action)=C")
RELAY_CALL = re.compile(r"Relay Name=([^\r\n]+)\r\n")


def parts(z):
    """(name, text) for every top-level level part."""
    bounds = [m.start() for m in PART.finditer(z)] + [len(z)]
    for a, b in zip(bounds, bounds[1:]):
        t = z[a:b]
        m = re.search(r"\n\t*Name=([^\r\n]*)\r\n", t)
        yield (m.group(1) if m else ""), t


def death_relays(text):
    """Relay names fired inside any death slot of `text`, with how many slots fire each."""
    out = {}
    for m in DEATH.finditer(text):
        v = m.end() - 1
        e = lhbuild.balanced(text, v)
        for r in RELAY_CALL.findall(text[v:e]):
            out[r] = out.get(r, 0) + 1
    return out


def quantity(part_text):
    q = [int(x) for x in re.findall(r"Quantity to generate max=(\d+)", part_text)]
    return max(q) if q else 1


def guarded(name, text):
    if re.search(r"Activity=CRelayAI\r\n(?:.*\r\n)*?\t*Trigger Only Once=1\r\n", text):
        # Trigger Only Once on the relay AI itself, the last such key in the part
        last = re.findall(r"\n\t*Trigger Only Once=(\d)\r\n", text)
        if last and last[-1] == "1":
            return True
    for act in ("CDeactivateAction", "CDeleteAction"):
        if re.search(act + r"\r\n\t*\{\r\n\t*Target Name=" + re.escape(name) + r"\r\n", text):
            return True
    checked = set(re.findall(r"Name To Check For=([^\r\n]+)\r\n", text))
    set_here = set(re.findall(r"C(?:Activate|Deactivate)Action\r\n\t*\{\r\n\t*Target Name=([^\r\n]+)\r\n", text))
    return bool(checked & set_here)


def races(z, can_deaths=None):
    """[(relay, sources, deaths)] in map text `z`. `can_deaths` maps a can path (as `Entity=` names it) to the relays
    its own death script fires."""
    relays = {}
    for name, t in parts(z):
        if "Activity=CRelayAI" in t and name:
            relays[name] = t
    sources = {}
    spawned = {}
    for name, t in parts(z):
        q = quantity(t)
        names = {n.strip().lower() for n in re.findall(r"New Name=([^\r\n]*)\r\n", t) if n.strip()}
        for r, slots in death_relays(t).items():
            sources.setdefault(r, []).append((name, q * slots))
            spawned.setdefault(r, set()).update(names or {"?"})
        if can_deaths:
            for ent in re.findall(r"Entity=([^\r\n]+)\r\n", t):
                for r in can_deaths.get(ent, ()):
                    sources.setdefault(r, []).append((name + " <" + ent.split("/")[-1] + ">", q))
                    spawned.setdefault(r, set()).update(names or {"?"})
    out = []
    for r, src in sorted(sources.items()):
        t = relays.get(r)
        if t is None:
            continue
        deaths = sum(n for _, n in src)
        if deaths < 2 or guarded(r, t):
            continue
        # the "anyone left?" test must ask after the creatures that are dying (a nameless spawn is assumed to)
        tested = {n.strip().lower() for m in re.finditer(r"CIsAliveAction\r\n\t*\{\r\n\t*Name To Check For=([^\r\n]*)", t)
                  for n in m.group(1).split(",")}
        if not tested or not (tested & spawned.get(r, set()) or "?" in spawned.get(r, set())):
            continue
        out.append((r, src, deaths))
    return out


def can_death_map(read, names):
    out = {}
    for n in names:
        if not n.endswith(".can"):
            continue
        rel = n[len("Resources/"):-len(".can")] if n.startswith("Resources/") else n[:-len(".can")]
        r = death_relays(read(n))
        if r:
            out[rel] = set(r)
    return out


def all_names():
    names = set(lhbuild.zf.namelist())
    for p in lhbuild.FX.rglob("*"):
        if p.is_file():
            names.add(p.relative_to(lhbuild.FX).as_posix())
    return sorted(names)


# Every relay this reports, by (map stem, relay). A new one fails the gate. The survey of 2026-11-30 found 11, nine of
# them harmless on a repeat run; the other two were guarded by tools/build_death_race_guards.py and no longer report.
IDEMPOTENT = {
    ("03 tourniquet of pain", "are english3 alive?2"): "removes an AI; a second removal finds nothing",
    ("03 tourniquet of pain", "are hujark3 alive?"): "removes an AI; a second removal finds nothing",
    ("crossroads", "esteban wasp quest trigger"): "a quest state and a marker",
    ("crossroads", "killing counter crossroads bandits"): "fires one relay that sets markers",
    ("crossroads", "goblin body count"): "a quest state, a marker and a delete",
    ("waterfall passage", "check for fish"): "quest states and markers",
    ("house of ilk map", "swap mach dialogue"): "removes one specifier and adds one, so repeats net out",
    ("04 hall of beggars", "are beggars dead"): "markers, and a quest updater that acts in one state and switches it off",
    ("darkwood cave", "are undead alive"): "its forced generate runs on every death by design; the last-death arm sets "
                                            "quest states and a marker",
}
# Open: a repeat run does something again. Each wants a run-once guard (docs/engine-notes.md, "A death script can run
# many times at once"); fix it and take its line out, and the gate then holds the fix.
OPEN = {}


def known(map_stem, relay):
    k = (map_stem.lower(), relay.lower())
    return k in IDEMPOTENT or k in OPEN


def main():
    names = all_names()
    cans = can_death_map(lhbuild.read, names)
    total = 0
    for n in names:
        if not n.endswith(".zax"):
            continue
        stem = Path(n).stem
        for r, src, deaths in races(lhbuild.read(n), cans):
            total += 1
            k = (stem.lower(), r.lower())
            tag = "idempotent" if k in IDEMPOTENT else "OPEN" if k in OPEN else "NEW"
            print("[%s] %s: %r, up to %d deaths at once, from %s" % (tag, n, r, deaths,
                                                                     ", ".join("%s x%d" % s for s in src)))
    print(total, "relay(s)")


if __name__ == "__main__":
    main()
