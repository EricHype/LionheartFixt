"""The Bonecaller's offer meets the player on every way off the Doomed Plateau's arrival, as a cutscene, and says where
he is.

Reported on 0.99.58: "I've been in the crypts a while and still haven't been approached by the evil side yet." The
QuickSave was on the plateau with `Fixt herald met` never set. 0.99.14's herald came from one touch oval, radius 200,
825 units in from the Retreat of Souls door (`Fixt arrival watch`, build_crypt_front.py). It was placed by the spot
nearest the Bonecaller, which put it about 490 units off a walk west along the line, so a player who went to the
knights never crossed it. The maintainer's rule: no path off the arrival without the other side making an offer, and
the offer gives an idea of which way to head. And then: "it should be a cutscene".

* **A ring round the door.** Sixteen ovals (radius 400) on a circle 1,200 units round the Retreat of Souls door, so
  leaving the arrival area by any path crosses one, and only once the player is clear of the intro knights (they stand
  up to 600 out; the nearest oval is 275 from any of them, where 1,000 left 90). Ovals with no clear placed ground near
  them are left out (east of the door is the map's edge), and the build asserts that no placed ground in the ring's
  band lies outside every oval. The knight's challenge opens on arrival, before the player can walk, so the herald
  comes after it. First built at 650 with eight: the inner edge sat among the knights.
* **The old circle stands down.** 0.99.14's `Fixt arrival watch` (825 out) now lies inside the ring, so its herald
  branch is emptied and only its tide check runs; a save that entered the plateau before this keeps it as it was.
* **A herald at every other exit.** Misc Crypt 4, Misc Crypt 3 and the Ante Chamber gate each get an oval (radius 500)
  and a herald of their own, for a player who reaches them some other way.
* **The cutscene.** The oval begins a non-interactive sequence with `Pause Characters=1`, so only a
  `NonInteractiveSequence Actor` moves and nothing can hit the player. Each oval has a marker at its inner edge, the
  point a player leaving the door crosses, and a generator on placed ground 100 to 450 units from that marker and 400
  from every knight's spawn (the claim knights aside, who come only after a captain falls), on the dead's side of the
  marker where there is ground for it. The herald takes that category and walks to the oval's marker on Darsh's
  walk-off task; its `Done action` opens the offer, and after 12 seconds the offer opens anyway, if the herald stands.
  `Fixt herald spoke` lets only one of the two open it. The camera stays on the player, so the herald walks into view.
  Two play reports shaped this: "the emissary walked into the middle of the knights" (nearest-ground had put two
  heralds on the intro knights' own generator spots), and "it panned into the darkness of the unrevealed map, we never
  saw who we were talking to": the walk was aimed at `Player1`, as Relican's summons is, and the herald stopped after
  44 units while a `CAIAttractCamera` held the view on it, 590 units off in unexplored ground. Every vanilla walk goes
  to a named marker.
* **The way out.** Every reply of the three new nodes, the default one too, takes the camera and the actor category
  off the herald and ends the sequence 0.2 s later (the camera first, as build_crossroads_standard.py found), then
  fires the reply's own relay. The tree's `Default Canceled Node Action`, blank until now, ends the scene too, though
  the play bot found Escape does not close the offer, so a reply is the way out. A 20 second timer ends the scene only
  if the offer never opened (a herald dead before it spoke); a spare End is harmless (vanilla has 225 Ends to 200
  Begins). It first ended the scene at 45 seconds regardless, and the bot's run showed the fight resuming around a
  player still reading the offer.
* **Directions.** Three new nodes in `The Crypt Captains`, by where it meets you: at the door (`203`), at Misc Crypt
  4 (`204`) and past the knights' line (`205`). Each carries node 200's replies, the Templar's among them.
* **One offer.** Every oval checks `Fixt herald met` (shared with 0.99.14's oval, which stays), and makes no offer to a
  player who holds the Inquisition writ, is sworn, has quieted the hill, or whose Bonecaller has fallen or turned. A
  blow from the player's side after the scene refuses, on the first hit only (`Fixt herald struck`), and marks the offer
  spoken.
* **The lapse.** `Fixt truce lapses` ends a truce for a player who crosses the knights' line without answering the
  Bonecaller. An offer taken past the line has to cross it, so a western herald sets `Fixt herald met west`, and the
  lapse skips such a truce.

Run after build_crypt_front.py and build_crypt_factions.py. Map edits: a save that has not entered the Doomed Plateau.
The tree: every save. A rerun is a no-op.

    python tools/build_herald_exits.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH, balanced, multi, activate, relay, exists, if_action, delay
from build_shrine_druids import parts
from build_shrine_repairs import register
from build_crossroads_standard import forget_specifier, begin
from build_montserrat_speakers_approach import darsh_walk
from build_crypt_front import MAP, TREE, TREE_REF, HERALD, HERALD_CAN, QUIET, ENTRY, name_of, xy, flat, not_, say, damaged, by_player

MET, SPOKE, WEST, STRUCK = "Fixt herald met", "Fixt herald spoke", "Fixt herald met west", "Fixt herald struck"
WRIT, SWORN_FLAG = "Fixt Inquisition writ", "Fixt sworn to the Bonecaller"
ACTOR = "NonInteractiveSequence Actor"
ARRIVES = "One of the dead steps out of the horde and comes towards you, an empty hand raised."
FALLBACK, SAFETY = 12, 20
RING_R, RING_OVAL, RING_N = 1200, 400, 16
KNIGHT_CLEAR = 400
EXITS = [  # (name, door, node, west)
    ("Misc Crypt 4", (5047, 4455), "204 the herald at the side crypt", False),
    ("Misc Crypt 3", (1589, 1883), "205 the herald past the line", True),
    ("Ante Chamber gate", (816, 3200), "205 the herald past the line", True),
]
EXIT_OVAL = 500
NODES = [
    ("203 the herald at the door", "The knights have had their say. Now hear ours. The one who raises us waits a short walk from this door, "
                                   "behind his dead, away from the knights' line. Will you come? If you will, the dead will not lay a hand "
                                   "on you until you have heard him."),
    ("204 the herald at the side crypt", "The one who raises us would speak with you. He waits back toward the door you came down by, behind "
                                         "his dead. Will you come and hear him? If you will, the dead will not lay a hand on you until you have."),
    ("205 the herald past the line", "You have come a long way past him. The one who raises us waits at the far end of the plateau, near the "
                                     "door you came down by, behind his dead. Go back past the knights and he will hear you. Will you? The "
                                     "dead will not lay a hand on you until you have."),
]
for _, text in NODES:
    assert "<" not in text and "--" not in text and chr(8212) not in text

ALIVE = ("CIsAliveAction", [("Name To Check For", HERALD), ("Desired Minimum Count", "1")])
CAMERA = ("CAIAttractCamera", [("Marked For Deletion", "0"), ("Publisher", ""), ("Camera Arrived Action", ""), ("Disable Self When Camera Arrives", "0")])


def once(flag, actions):
    return if_action(not_(exists(flag)), multi([activate(flag)] + actions))


def talk(node):
    return ("CDisplayDialogTreeAction", [("Dialog Tree File", TREE_REF), ("Node ID", node), ("Speaker", HERALD),
                                         ("Player Being Spoken To", "Player1")])


def scene_ends():
    """The camera off the herald first (outside a sequence an attractor takes the player's own tracker), then the End."""
    return [("CRemoveAIAction", [("Target Name", HERALD), ("AI", "CAIAttractCamera"), ("Delay Between Removes", "0")]),
            ("CRemoveCategoryAction", [("Target Name", HERALD), ("Categories To Remove", ACTOR)]),
            delay("0.2", ("CEndNonInteractiveSequenceAction", []))]


# ---------------------------------------------------------------- the tree
def build_tree():
    t = lhbuild.read(TREE)
    if "Node ID=" + NODES[0][0] + CR in t:
        return []
    assert t.count("\n") == t.count(CR)
    s = t.index(CR + "Node ID=200 the herald" + CR) + len(CR)
    e = t.index(DASH, s)
    src = t[s:e]
    replies = src[src.index("Should Have Voiceover=0" + CR) + len("Should Have Voiceover=0" + CR):]
    assert replies.count("Reply Text=") == 3 and replies.count("Custom Action=CTriggerRelayAction") == 3

    def wrap(m):
        return "Custom Action=" + B(*multi(scene_ends() + [relay(m.group(1))]))
    new_replies, n = re.subn(r"Custom Action=CTriggerRelayAction\r\n\{\r\nRelay Name=([^\r\n]*)\r\n\}\r\n", wrap, replies)
    assert n == 3 and new_replies.count("CEndNonInteractiveSequenceAction") == 3 and "Is Default Reply=1" in new_replies
    nodes = ["Node ID=" + nid + CR + "Text=" + text + CR + "Should Have Voiceover=0" + CR + new_replies.rstrip(CR) + CR
             for nid, text in NODES]
    assert t.endswith("}" + CR)
    t2 = t[:-len("}" + CR)] + CR + DASH + CR + (CR + DASH + CR).join(nodes) + "}" + CR
    # Escape is not proven to fire the default reply, so a cancelled conversation ends the scene from the tree's root.
    # The tree had no cancel action; an End outside a sequence is harmless, and the camera removal names only the herald.
    blank = "Default Canceled Node Action=" + CR + DASH
    assert t2.count(blank) == 1
    t2 = t2.replace(blank, "Default Canceled Node Action=" + B(*multi(scene_ends())) + DASH)
    assert t2.count("\n") == t2.count(CR)
    (lhbuild.FX / TREE).write_bytes(t2.encode("latin-1"))
    return [TREE]


# ---------------------------------------------------------------- the map
def spots(z):
    """Positions of placed generators, spawn points and markers: ground a creature has been put on."""
    out = []
    for p in parts(z):
        if not re.search(r"(?m)^\t\t\tModel=Editor/(Enemy Generator Spot|Character Generator Point|Spawn Point|Position Marker)", p):
            continue
        q = xy(p)
        if q:
            out.append(q)
    return out


def knights(z):
    """Spawn spots of every knight generator on the map: the intro detachment, the line, Jehanne's. Not the claim
    knights, which come only when a captain has fallen, long after the offer."""
    out = []
    for p in parts(z):
        if "New Name=Knight Claim" in p:
            continue
        if "CGeneratorAI" in p and re.search(r"New Name=[^\r\n]*(Knight|Joan)|Entity=[^\r\n]*(Templar|Knight|Joan)", p):
            q = xy(p)
            if q:
                out.append(q)
    assert len(out) >= 10, len(out)
    return out


def solid_footprints(z, cap=110, margin=15):
    """(x, y, radius) of every collideable scenery part on the map, read from the sprite headers in the game's
    archive. The radius is half the sprite's width plus a margin, capped for wide art, whose width overstates what it
    covers on the ground (a well's art is 400 wide); small props keep their full size, so the stone doors the first
    herald stopped at still block its walk."""
    import zipfile
    import _modtools
    sys.path.insert(0, str(_modtools.tools_dir()))
    from mdl16_format import find_header
    zf = zipfile.ZipFile(_modtools.vanilla())
    names = set(zf.namelist())
    widths, out = {}, []
    for p in parts(z):
        if "\t\t\tCollideable=1\r" not in p:
            continue
        mm = re.search(r"(?m)^\t\t\tModel=([^\r\n]*)", p)
        q = xy(p)
        if not mm or not q or mm.group(1).startswith("Editor/"):
            continue
        model = mm.group(1)
        if model not in widths:
            rel = "Cache/Models/" + model + ".mdl16"
            h = find_header(zf.read(rel)) if rel in names else None
            widths[model] = h.width if h else 0
        if widths[model]:
            out.append((q[0], q[1], min(widths[model] / 2, cap) + margin))
    assert out, "no solid scenery found"
    return out


def nearest(cands, c, lo, hi, door, avoid):
    ok = [p for p in cands if math.dist(p, c) <= hi and math.dist(p, door) >= lo and
          all(math.dist(p, k) >= KNIGHT_CLEAR for k in avoid)]
    return min(ok, key=lambda p: math.dist(p, c)) if ok else None


def walk(node, dest):
    """Darsh's walk-off task, to a named marker: every vanilla walk goes to one. 0.99.59's first build aimed it at
    `Player1`, as Relican's summons does, and in play the herald stopped after 44 units."""
    t = darsh_walk()
    t = re.sub(r"(\n\s*)Target=Darsh\r", lambda m: m.group(1) + "Target=" + HERALD + CR, t)
    assert t.count("Destination=Companion goto spot for deletion" + CR) == 1
    t = t.replace("Destination=Companion goto spot for deletion", "Destination=" + dest)
    a = t.index("Done action=CDeleteAction")
    done = multi([("CSendAIDoneMessage", [("Target", "$Trigger")]), if_action(ALIVE, once(SPOKE, [talk(node)]))])
    t = t[:a] + "Done action=" + B(*done).rstrip(CR) + t[balanced(t, a):]
    t = t.replace("Suppress can't assign error=0", "Suppress can't assign error=1")
    assert t.count("Sequence=Run" + CR) == 1
    t = t.replace("Sequence=Run" + CR, "Sequence=Walk" + CR)
    assert "Darsh" not in t and "Original AI Type=CSkeletonAI" in t
    return re.sub(r"\r\n\t+", CR, re.sub(r"[\t ]*Object ID=[^\r\n]*\r\n", "", t))


def herald_after(node):
    spec = lhbuild.specifier("GetCloseThenTrigger", once(SPOKE, [talk(node)]), radius="120", once="1")
    return multi([("CSetTargetTypeAction", [("Entity Name", "$Instigator"), ("Name To Target", ""), ("Valid Targets", "")]),
                  ("CRemoveCategoryAction", [("Target Name", "$Instigator"), ("Categories To Remove", "Enemy")]),
                  forget_specifier("$Instigator"),
                  ("CAddAIAction", [("Target Name", "$Instigator"), ("AI", spec), ("Delay Between Adds", "0")]),
                  ("CAddCategoryAction", [("Target Name", "$Instigator"), ("Categories to add", ACTOR)]),
                  damaged("$Instigator", if_action(by_player(), once(STRUCK, [activate(SPOKE), relay("Fixt herald refused")])))])


def offer(gen, west, node, dest):
    """The scene: the herald spawns, then walks to this oval's own marker (a shared herald too), and the offer opens on
    arrival or after FALLBACK. The camera stays on the player, so the herald walks into view."""
    acts = [activate(MET)] + ([activate(WEST)] if west else []) + \
           [begin(), activate(gen), say(ARRIVES), delay("0.5", walk(node, dest)),
            delay(FALLBACK, if_action(ALIVE, once(SPOKE, [("CSendAIDoneMessage", [("Target", HERALD)]), talk(node)]))),
            # only for an offer that never opened (a herald dead before it spoke): once the offer is up, ending the
            # scene lets the fight resume around a player still reading it, and a reply ends it anyway
            delay(SAFETY, if_action(not_(exists(SPOKE)), multi(scene_ends())))]
    guard = multi(acts)
    for flag in (MET, WRIT, SWORN_FLAG, QUIET, "Fixt Bonecaller fallen", "Fixt Bonecaller has turned"):
        guard = if_action(not_(exists(flag)), guard)
    return guard


def build_map():
    z = lhbuild.read(MAP)
    if "\t\t\tName=" + SPOKE + CR in z:   # a checker every build places; ring 1 may be left out
        return []
    cand = spots(z)
    avoid = knights(z)
    new = []
    ground = [(float(a), float(b)) for a, b in re.findall(r"\n\t\t\tPosition X=([-\d.]+)\r\n\t\t\tPosition Y=([-\d.]+)", z)]

    def inside(q, c, r):
        return ((q[0] - c[0]) / r) ** 2 + ((q[1] - c[1]) / (r * 0.712766)) ** 2 <= 1
    def inner(c, r):
        """The point of the oval nearest the door along its radius, 40 inside: where a player leaving the door crosses."""
        dx, dy = ENTRY[0] - c[0], ENTRY[1] - c[1]
        d = math.hypot(dx, dy)
        k = 1 / math.sqrt((dx / d / r) ** 2 + (dy / d / (r * 0.712766)) ** 2)
        return (c[0] + dx / d * (k - 40), c[1] + dy / d * (k - 40))

    def footing(q):
        """Placed ground nearest q within 200, else q itself."""
        near = [s for s in cand if math.dist(s, q) <= 200]
        return min(near, key=lambda s: math.dist(s, q)) if near else (round(q[0]), round(q[1]))

    walls = solid_footprints(z)

    def clear_line(a, c):
        """No solid scenery across the straight walk from a to c (solid_footprints says how much each blocks)."""
        ax, ay, cx, cy = a[0], a[1], c[0], c[1]
        L2 = (cx - ax) ** 2 + (cy - ay) ** 2 or 1
        for px, py, r in walls:
            t = max(0.0, min(1.0, ((px - ax) * (cx - ax) + (py - ay) * (cy - ay)) / L2))
            if math.dist((px, py), (ax + t * (cx - ax), ay + t * (cy - ay))) < r:
                return False
        return True

    def herald_spot(m, door_far):
        """Clear placed ground 100 to 450 from the marker, no nearer the door than it, 400 from every knight, with a
        straight walk to the marker that no wall crosses. In play the first build's herald walked 220 units and stopped
        behind a wall section, 150 short of its marker."""
        # placed spots are few on this map, so points round the marker count too, if placed ground is near them and
        # no prop covers them
        ring_pts = [(round(m[0] + r * math.cos(k * math.pi / 12)), round(m[1] + r * math.sin(k * math.pi / 12)))
                    for r in (150, 200, 250, 300, 350, 400) for k in range(24)]
        near_ground = [q for q in ring_pts if any(math.dist(q, s) <= 180 for s in ground)
                       and all(math.dist(q, (px, py)) >= rr for px, py, rr in walls)]
        ok = [s for s in cand + near_ground if 100 <= math.dist(s, m) <= 450 and math.dist(s, ENTRY) >= door_far and
              all(math.dist(s, k) >= KNIGHT_CLEAR for k in avoid) and clear_line(s, m)]
        return min(ok, key=lambda s: math.dist(s, m)) if ok else None
    # each oval with ground in it: a marker at its inner edge, and a herald on clear ground near that marker, or the
    # nearest oval's herald where there is none
    ring = []
    for n in range(RING_N):
        a = 2 * math.pi * n / RING_N
        c = (round(ENTRY[0] + RING_R * math.cos(a)), round(ENTRY[1] + RING_R * math.sin(a)))
        if any(inside(q, c, RING_OVAL) for q in ground):
            m = footing(inner(c, RING_OVAL))
            # from the dead's side where there is ground for it; else clear ground on the door's side, which is still
            # 400 from every knight, rather than a herald shared from far away
            ring.append(("Fixt herald ring " + str(n + 1), c, m, herald_spot(m, math.dist(m, ENTRY)) or herald_spot(m, 0)))
    own = [x for x in ring if x[3]]
    assert own, "no ring herald found clear ground"
    sites = []   # (oval name, centre, radius, generator name, herald spot or None if shared, node, west, marker)
    for name, c, m, g in ring:
        host = (name, c, m, g) if g else min(own, key=lambda o: math.dist(o[2], m))
        sites.append((name, c, RING_OVAL, host[0] + " herald", g, "203 the herald at the door", False, m))
    for name, door, node, west in EXITS:
        m = footing(door)
        g = herald_spot(m, 0) or nearest(cand, door, 200, 450, door, avoid)
        assert g, name
        sites.append(("Fixt herald at " + name, door, EXIT_OVAL, "Fixt herald at " + name + " herald", g, node, west, m))
    # East of the door is the map's edge; what matters is that no placed ground in the ring's band can be walked to
    # without crossing an oval.
    band = [q for q in ground if RING_R - 200 <= math.dist(q, ENTRY) <= RING_R + 200]
    gaps = [q for q in band if not any(inside(q, s[1], s[2]) for s in sites if s[0].startswith("Fixt herald ring"))]
    assert band and not gaps, ("the ring has gaps", gaps)
    bx, by = 6509, 5344   # beside the plateau's own herald checkers
    new.append(lhbuild.checker(SPOKE, bx + 100, by + 20))
    new.append(lhbuild.checker(WEST, bx + 120, by + 20))
    new.append(lhbuild.checker(STRUCK, bx + 140, by + 20))
    for name, c, r, gen, g, node, west, m in sites:
        dest = name + " meets you"
        new.append(lhbuild.marker(dest, m[0], m[1]))
        if g:
            new.append(lhbuild.generator(gen, "0", HERALD_CAN, HERALD, herald_after(node), g[0], g[1]))
        new.append(lhbuild.touch_oval(name, offer(gen, west, node, dest), c[0], c[1], radius=str(r), once="0"))
        print("  ", name, "oval", c, "| marker", m, "| herald", g if g else "shared: " + gen,
              "| walk", round(math.dist(g, m)) if g else "-")
    # the old circle lies inside the ring now: its herald branch is emptied, its tide check stays
    ow = [p for p in parts(z) if name_of(p) == "Fixt arrival watch"]
    assert len(ow) == 1
    p = ow[0]
    k = p.index("Name To Check For=" + MET)
    v = p.index("Then=", k) + len("Then=")
    assert p[v:].startswith("CMultipleActionsAction") and "Target Name=Fixt herald generator" in p[v:balanced(p, v)]
    z = z.replace(p, p[:v] + p[balanced(p, v):], 1)
    # the lapse skips a truce taken past the line
    lp = [p for p in parts(z) if name_of(p) == "Fixt truce lapses"]
    assert len(lp) == 1
    p = lp[0]
    a = p.index("Action=", p.index("CRelayAI")) + len("Action=")
    e = balanced(p, a)
    body = CR.join(line.lstrip("\t") for line in p[a:e].split(CR))
    q = p[:a] + flat(if_action(not_(exists(WEST)), body)) + p[e:]
    z = z.replace(p, q, 1)
    z = lhbuild.add_parts(z, new)
    lhbuild.write_map(MAP, z)
    return [MAP]


def main():
    done = build_tree() + build_map()
    if done:
        register(done)
    print("herald exits:", done)


if __name__ == "__main__":
    main()
