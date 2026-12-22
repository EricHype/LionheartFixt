"""Gate 0: static validation for every file in the Lionheart Fixt mod tree.

The engine-rule checks live in LionheartModTools now, as `lhcheck.py`, so any Lionheart mod can
run them; that repo's docs/checks.md says what each one catches and the defect it came from. This
script runs them over `files/`, adds the checks that are about Fixt's own conventions, and prints
exactly what it always has.

Fixt's own:

  probes            a `PROBE ` display name marks a deploy-only experiment (check_no_probes, below)
  link-rot          no dead reply outside the 23 nobody can choose (check_link_rot, below)
  flag-records      no scripting flag set as permanent without accumulation, which never records (check_flag_records)
  death-race        no new relay that simultaneous deaths run once each, acting on the last (check_death_race)
  spawn-reach       no generator adds a skeleton AI reaching far past its creature's own (check_spawn_reach)
  pacified-auras    no peaceful spawn keeps a damage oval that still burns the player (check_pacified_auras)
  double-hyphen     no "--" in Fixt's own game text; vanilla's lines are left as they ship (check_double_hyphen)
  skill-icons       a Fixt reply gated on a stat or skill minimum, or the Necromancer perk, shows an icon (check_skill_icons)
  series-flow       the dead-step rule covers relays whose names start with "Fixt"
  nameless-spawns   leaves alone the maps tools/build_spawn_names.py deliberately skips, and does
                    not excuse a vanilla-inherited miss, because build_spawn_names repairs those
                    (both in tools/_modtools.py, shared with check_series_flow.py)

Usage:
    python tools/validate.py [--tools <LionheartModTools>] [--vanilla <data.dat.vanilla.bak>]
                             [--skip ID] [--only ID]

Both paths default to their usual locations; override them if your checkout differs.
`python <tools>/lhcheck.py --list` names the check ids. Exits non-zero on any problem, so it can
gate a build.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _modtools  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tools", default=str(_modtools.tools_dir()))
ap.add_argument("--vanilla", default=_modtools.vanilla())
ap.add_argument("--skip", action="append", metavar="ID")
ap.add_argument("--only", action="append", metavar="ID")
args = ap.parse_args()

sys.path.insert(0, args.tools)
try:
    import resource_format  # noqa: F401
except ImportError:
    sys.exit("cannot import resource_format from %r -- pass --tools" % args.tools)
try:
    import lhcheck
except ImportError:
    sys.exit("cannot import lhcheck from %r -- those mod tools predate it; pass --tools" % args.tools)

F = _modtools.FILES
if not Path(args.vanilla).exists():
    sys.exit("vanilla archive not found: %r -- pass --vanilla" % args.vanilla)


def check_no_probes(ctx):
    """Deploy-only experiments must never reach a release.

    The combat-AI probes are installed by hand on top of a release, live only in the working tree, and
    are untracked -- which means a `dist` build would happily package them, because the manifest globs
    `files/**`. A display name beginning `PROBE ` marks one, so this fails the gate while any is
    present and the release simply cannot be cut over them.
    """
    fails = []
    for f in ctx.files:
        if f.suffix.lower() not in (".can", ".dialogtree", ".zax"):
            continue
        text = f.read_bytes().decode("latin-1")
        for pat in (r"Display Name=(PROBE [^\r\n]*)", r"Text to print=(PROBE [^\r\n]*)"):
            for m in re.finditer(pat, text):
                fails.append(f.name + ": carries the deploy-only probe " + repr(m.group(1))
                             + " -- revert it and reinstall before cutting a release")
    return fails


def check_title_version(ctx):
    """The title screen's stamp must be mod.json's version, so a cut cannot ship a stale number.
    Rerun tools/build_title_version.py after the version bump to fix it."""
    import build_title_version
    return [f + " -- rerun tools/build_title_version.py" for f in build_title_version.stamped()]


def check_link_rot(ctx):
    """No shipped tree carries a dead reply except the 23 nobody can choose (docs/link-rot.md).

    lhcheck forgives vanilla's own dead targets, which is right for a mod that copies a tree to change
    one line, and is how 71 of vanilla's 84 outlived Phase 1 for 99 releases. Fixt repaired every one
    a player can reach, so here the forgiveness is an explicit list: a builder that rebuilds a tree
    from vanilla's copy, or a release that makes one of the 23 reachable, fails until it is dealt with."""
    import dialogtree_format as dt
    from build_link_rot import INERT
    fails = []
    for f in ctx.files:
        if f.suffix.lower() != ".dialogtree":
            continue
        tree = dt.parse(f.read_bytes().decode("latin-1"))
        ids = {dt.normalise_id(n.node_id) for n in tree.nodes}
        seen = {}
        for n in tree.nodes:
            for r in n.replies:
                g = dt.normalise_id(r.goto)
                if g and g not in ids:
                    seen[g] = seen.get(g, 0) + 1
        for g, count in seen.items():
            if count > INERT.get((f.stem.lower(), g), 0):
                fails.append("%s: %d repl%s go to %r, which is no node in the tree -- see docs/link-rot.md"
                             % (f.name, count, "y" if count == 1 else "ies", g))
    return fails


def check_flag_records(ctx):
    """A scripting flag set as permanent without accumulation is never recorded (docs/engine-notes.md).

    0.99.50 and 0.99.51 both shipped Leonardo's once-only ring line through that form, and so had nine other Fixt flags
    since 0.10.3, every one passing this gate; only a save showed none of them was ever set. Use permanent=0. Repair:
    tools/build_flags_record.py."""
    from build_flags_record import broken_sets
    fails = []
    for f in ctx.files:
        if f.suffix.lower() not in (".can", ".dialogtree", ".zax"):
            continue
        n = len(broken_sets(f.read_bytes().decode("latin-1")))
        if n:
            fails.append("%s: %d scripting-flag set%s permanent=1 with Allow Accumulation=0, which the engine never "
                         "records -- run tools/build_flags_record.py" % (f.name, n, " is" if n == 1 else "s are"))
    return fails


def check_death_race(ctx):
    """No new relay that many simultaneous deaths fire, guarded only by "is anyone alive" (tools/check_death_race.py).

    Maury lost his talk cursor when a wand killed all five Vodyanoi at once: each death saw none alive and the relay
    ran five times. The 13 such relays found on 2026-11-30 are listed there, as idempotent or open; anything else fails.
    Fix with a run-once guard, then take the relay off the open list."""
    import lhbuild
    from check_death_race import races, can_death_map, all_names, known
    cans = can_death_map(lhbuild.read, all_names())
    fails = []
    for f in ctx.files:
        if f.suffix.lower() != ".zax":
            continue
        for r, src, deaths in races(f.read_bytes().decode("latin-1"), cans):
            if not known(f.stem, r):
                fails.append("%s: relay %r runs once per death, up to %d at once, and acts on the last -- give it a "
                             "run-once guard (tools/check_death_race.py)" % (f.name, r, deaths))
    return fails


def check_spawn_reach(ctx):
    """No generator adds a CSkeletonAI whose Max Dist is more than 150 past the spawned creature's own (issue #17).

    Goblin War Leaders, melee hat goblins with a reach of 70, spawned with the band archers' added AI at 350 and struck from
    archer range. Vanilla's own spread stops at 150 over (200 on a 50). Repair the reach to the creature's own:
    tools/build_leader_reach.py."""
    from build_leader_reach import overreach
    fails = []
    for f in ctx.files:
        if f.suffix.lower() != ".zax":
            continue
        for name, added, own in overreach(f.read_bytes().decode("latin-1")):
            fails.append("%s: %r adds a skeleton AI with Max Dist=%d to a creature whose own is %d, so it attacks from that far "
                         "(tools/build_leader_reach.py)" % (f.name, name, added, own))
    return fails


def check_pacified_auras(ctx):
    """No generator pacifies a creature whose can has a player-triggered damage oval with no flag check (tools/check_pacified_auras.py).

    The truce's target and category changes never reach a touch oval: the Gangler burst (0.99.60 playtest) and the Bonewright's
    and Disedira's auras (0.99.61 QA) hurt a truce player. Guard the oval's damage as tools/build_crypt_playtest_fixes.py fix 6."""
    from check_pacified_auras import pacified_auras
    fails = []
    for f in ctx.files:
        if f.suffix.lower() != ".zax":
            continue
        for gen, can in sorted(set(pacified_auras(f.read_bytes().decode("latin-1")))):
            fails.append("%s: %r pacifies %s, whose damage oval still burns the player -- guard it on the truce's flags "
                         "(tools/check_pacified_auras.py)" % (f.name, gen, can))
    return fails


HYPHEN_FIELD = re.compile(r"^\s*([A-Za-z][A-Za-z ]*?)=(.*--.*)$")
HYPHEN_SKIP = {"Name", "Name To Check For", "Target Name", "Comment"}
BINARY = (".frm16", ".seq16", ".mdl16", ".wav", ".ogg", ".mp3", ".tga", ".bmp", ".png", ".gr2", ".dat", ".zip")


def check_double_hyphen(ctx):
    """No "--" in Fixt's own game text: the maintainer's rule for published words.

    A 0.99.69 sweep found 62 in 60 lines of Fixt's text and none in vanilla's (tools/build_no_double_hyphen_069.py
    rewrote them). A line identical to one in vanilla's copy of the same file is vanilla's and is left alone; a
    separator of dashes, a part name or a comment is not text.
    """
    import zipfile
    van = zipfile.ZipFile(args.vanilla)
    names = {n.lower(): n for n in van.namelist()}
    fails = []
    for f in ctx.files:
        if f.suffix.lower() in BINARY:
            continue
        text = f.read_bytes().decode("latin-1")
        if "--" not in text:
            continue
        rel = str(f.relative_to(F)).replace("\\", "/")
        v = names.get(rel.lower())
        vlines = set(van.read(v).decode("latin-1").replace("\r\n", "\n").split("\n")) if v else set()
        for line in text.replace("\r\n", "\n").split("\n"):
            m = HYPHEN_FIELD.match(line)
            if not m or line in vlines or m.group(1) in HYPHEN_SKIP or re.fullmatch(r"-{3,}", m.group(2).strip()):
                continue
            fails.append("%s: %s= has \"--\": %r -- use a comma, colon, full stop or \"...\"" % (f.name, m.group(1), m.group(2).strip()[:80]))
    return fails


SKILL_GATE = re.compile(r"(\+$|moreequal|greater)", re.I)
# a perk test and the two lines before it, so a test wrapped directly in a NOT (shown to those WITHOUT the perk) is told apart
PERK_TEST = re.compile(r"((?:[^\n]*\n){0,2}[^\n]*)=CHasPerkExpression\n\{\nPerks To Check For=Array\n\{\nItem Count=\d+\n((?:Perk To Check For=[^\n]*\n)+)")


def check_skill_icons(ctx):
    """A Fixt reply that only shows to a strong enough character says so with an icon.

    Vanilla marks its stat and skill checks: 182 of 207 Speech minimums carry the Speech icon, 79 of 81 Barter minimums
    the Barter icon, and most attribute minimums the Attribute icon. The crypt captains' Charisma, Speech and Tribal
    replies shipped in 0.99.68 with none, and nothing caught it until a playtest (fixed 0.99.70). A reply counts as a
    check when its Requirement= names a minimum can under Dialog/Requirements/Skills or Attributes ("CH 9+",
    "Speech moreequal 100", "Tribal 80+"), or its Custom Requirement tests for the Necromancer perk (Fixt's skull icon,
    0.99.69). A "less than" can is a weakness, not a check, and needs no icon. A reply whose text line is identical to
    one in vanilla's copy of the file is vanilla's and is left alone.
    """
    import zipfile
    van = zipfile.ZipFile(args.vanilla)
    names = {n.lower(): n for n in van.namelist()}
    cans = {n.rsplit("/", 1)[1][:-4]: n.split("/")[3] for n in van.namelist()
            if n.startswith("Resources/Dialog/Requirements/") and n.endswith(".can") and n.count("/") > 3}
    for p in (F / "Resources/Dialog/Requirements").rglob("*.can"):
        cans[p.stem] = p.parent.name
    fails = []
    for f in ctx.files:
        if f.suffix.lower() != ".dialogtree":
            continue
        rel = str(f.relative_to(F)).replace("\\", "/")
        v = names.get(rel.lower())
        vlines = set(van.read(v).decode("latin-1").replace("\r\n", "\n").split("\n")) if v else set()
        for blk in f.read_bytes().decode("latin-1").replace("\r\n", "\n").split("\n\n"):
            rt = re.search(r"^Reply Text=.*$", blk, re.M)
            if not rt or rt.group(0) in vlines or re.search(r"^Icon=\S", blk, re.M):
                continue
            req = re.search(r"^Requirement=(.+)$", blk, re.M)
            gate = req.group(1).strip() if req else ""
            why = gate if cans.get(gate) in ("Skills", "Attributes") and SKILL_GATE.search(gate) else None
            custom = blk.split("Custom Requirement=", 1)[1].split("Reply Text=", 1)[0] if "Custom Requirement=" in blk else ""
            for m in PERK_TEST.finditer(custom):
                if "/Necromancer\n" in m.group(2) and not re.search(r"=CExpressionNot\n\{\n[^\n]*$", m.group(1)):
                    why = "the Necromancer perk"
            if why:
                fails.append("%s: reply %r is gated on %s but has no Icon= (Attribute Icon, Speach Skill Icon, "
                             "Barter Skill Icon or Necromancer Icon)" % (f.name, rt.group(0)[len("Reply Text="):][:60], why))
    return fails


ctx = lhcheck.Context(F, args.vanilla, config=_modtools.fixt_config())
try:
    findings, stats = lhcheck.run(ctx, only=lhcheck.split_ids(args.only), skip=lhcheck.split_ids(args.skip),
                                  extra=[("probes", check_no_probes, "self-reference"),
                                         ("title-version", check_title_version, "probes"),
                                         ("link-rot", check_link_rot, "title-version"),
                                         ("flag-records", check_flag_records, "link-rot"),
                                         ("death-race", check_death_race, "flag-records"),
                                         ("spawn-reach", check_spawn_reach, "death-race"),
                                         ("pacified-auras", check_pacified_auras, "spawn-reach"),
                                         ("double-hyphen", check_double_hyphen, "pacified-auras"),
                                         ("skill-icons", check_skill_icons, "double-hyphen")])
except ValueError as e:
    sys.exit(str(e))
sys.exit(lhcheck.report(findings, stats, ctx.notes))
