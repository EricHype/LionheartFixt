"""Five crypt defects from the 0.99.60 playtest, on the undead side (sworn to the Bonecaller).

  1. **The knights did not stop a sworn player.** "the knights didn't stop me when i returned to them after siding with
     the bonecaller. I needed to talk to them to force that interaction." The door knight's challenge (`300 the dead let
     you walk`, build_crypt_front.py) opened only on a click, only under the truce. Now crossing a ring round the door
     starts a short scene: the door knight walks into your path, to a marker between you and his line, and speaks --
     the truce's challenge, or for a sworn player a new one (`310 the oath at the line`). Every reply ends the scene;
     "I will go." is a warning, and coming back after it raises the alarm at once. With the door knight dead, a sworn
     player's return raises the alarm without words.
  2. **Fighting Jehanne left knights out.** "When i fought and killed jhenne, the other knights of the crypt weren't all
     made hostile. Some knights by jhenne still had talk interaction", and "the knights by the entrance didn't react to
     the death of jhenne". Vanilla's `All Knights near Joan pissed at player` sends only `Knight Joan` to combat; Fixt
     split two of those off as `Knight Joan Forward` and added `Knight Joan Reserve` and `Knight Claim`, and the door's
     `Knight Intro` were never in it. A combat order also leaves a knight its talk specifier, which a click reads
     first. The relay now turns every knight group on the Plateau, takes the talk away and gives the fight back, and
     again a second later for knights it has just spawned. Jehanne's death fires it when the player's side killed her,
     so a fight started by a sword rather than a reply turns the line too.
  3. **The oath stopped at the side crypts.** "when i went to the morgovian crypt side dungeon, the undead were hostile
     even though i was allied with them." The oath machinery (build_crypt_front.build_oath_map) covered the Ante
     Chamber and the Burial Chamber; the four Misc Crypts get it too. Nothing in them names their dead, so the spawns
     can take a group name.
  5. **The herald walked away mid-offer.** It walks in tagged as a scene actor so the pause does not hold it; when its
     walk task ends it returns to the Greater Skeleton's patrol, still tagged, and wanders off while the player reads.
     Every opening of its offer now takes the tag off first, so the pause holds it where it stands.
  6. **Disemboweled Ganglers exploded on an ally.** Their burst is a can's touch oval, triggered by players, that
     damages Player and Player Friend within 100 and deletes the Gangler; the truce's target and category changes do
     not reach it. In all five Gangler cans the oval now does nothing while a truce, an oath or the Wielder's quiet
     holds in the current map, and checks again on every approach (it was trigger-once), so a broken truce brings the
     burst back. Outside the crypt those flags never exist. The dead's burning auras (the Bonewright, Disedira and the
     Disedira Stalker) get the same guard on their repeating damage, checked on every pulse.

Reach: 1, 2, 3 and 5 are map changes (a map not yet entered; 1 and 2 also edit UndeadTemplar.DialogTree, which reaches
every save); 6 is a can edit (a Gangler spawned after install). Run after build_crypt_front.py, build_crypt_factions.py
and build_herald_exits.py. A rerun is a no-op.

    python tools/build_crypt_playtest_fixes.py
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
from build_crossroads_standard import forget_specifier, specifier, begin
from build_montserrat_speakers_approach import darsh_walk
import build_crypt_front as f
import build_herald_exits as h

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

MAP, UT, UT_REF, DOOR, ARMS = f.MAP, f.UT, f.UT_REF, f.DOOR, f.ARMS
ACTOR = h.ACTOR
STOPPED, WARNED = "Fixt door stopped you", "Fixt door warned you"
HOSTILE = "knights are frickin pissed at player"          # vanilla: activated when the knights turn on the player
PISSED = "All Knights near Joan pissed at player"
KNIGHT_GROUPS = ["Knight Joan", "Knight Joan Forward", "Knight Joan Reserve", "Knight fight with Joan", "Knight Claim",
                 "Knight Intro", "Knight Intro Talker"]
RING_R, RING_OVAL, RING_N, FALLBACK, SAFETY = 850, 300, 24, 10, 20

SWORN_NODES = [
    ("310 the oath at the line", "Stop there. They have stopped pretending with you. You knelt to the thing on the hill, and its dead walk "
                                 "behind you like hounds. This line does not part for its servants. Turn back, or draw.", "SWORN"),
    ("311 the servant at the line", "To arms! The Bonecaller's servant is at the line!", []),
    ("312 do not come back", "Then go, and do not come back. If I see you at this line again, I will not ask.", []),
    ("313 i told you", "I told you not to come back. To arms!", []),
]
for _, text, _ in SWORN_NODES:
    assert "<" not in text and "--" not in text and chr(8212) not in text


def sworn():
    return ("CExpressionAction", [("Expression", ("CIsGreaterThanOrEqual", [
        ("Operand1", ("CVariableDerivedCharacterAttribute", [("Character Attribute", f.SWORN)])), ("Operator", ""),
        ("Operand2", ("CConstant", [("Constant Value", "1")]))])), ("Character to get attributes from", "$Instigator")])


def door_alive():
    return ("CIsAliveAction", [("Name To Check For", DOOR), ("Desired Minimum Count", "1")])


def uncast(who):
    return ("CRemoveCategoryAction", [("Target Name", who), ("Categories To Remove", ACTOR)])


def door_scene_ends():
    return [uncast(DOOR), delay("0.2", ("CEndNonInteractiveSequenceAction", []))]


def ca(action):
    """A Custom Action entry for dialogtree_format from an action tuple."""
    lines = B(*action).rstrip(CR).split(CR)
    return dt.Entry("Custom Action", lines[0], lines[1:])


# ---------------------------------------------------------------- 1. the door knight steps into your path
def build_door_tree():
    t = lhbuild.read(UT)
    if "Node ID=" + SWORN_NODES[0][0] + CR in t:
        return []
    tree = dt.parse(t)
    # the truce's challenge: every reply ends the scene (a click outside one is harmless), "I will go." warns
    n300 = tree.node_by_id("300 the dead let you walk")
    assert n300 is not None and len(n300.replies) == 4
    for r in list(n300.replies):
        extra = door_scene_ends() + ([activate(WARNED)] if r.text == "I will go." else [])
        old = r.block_for("Custom Action")
        if old:
            cls = r._get("Custom Action")
            existing = cls + CR + CR.join(old)
            k = [i for i in range(r.start, r.end) if n300.entries[i].key == "Custom Action"][0]
            body = "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=%d" % (1 + len(extra)) + CR + \
                   "Action=" + existing + CR + "".join("Action=" + B(*a) for a in extra) + "}" + CR + "}"
            lines = body.split(CR)
            n300.entries[k] = dt.Entry("Custom Action", lines[0], lines[1:])
        else:
            k = [i for i in range(r.start, r.end) if n300.entries[i].key == "Go to node ID"][0]
            n300.entries.insert(k + 1, ca(multi(extra)))
    text = tree.to_text()
    nodes = []
    for nid, line, kind in SWORN_NODES:
        replies = []
        if kind == "SWORN":
            replies = [{"text": "Then I draw.", "go": "311 the servant at the line", "action": multi(door_scene_ends() + [relay(ARMS)])},
                       {"text": "I will go.", "go": "312 do not come back", "action": multi(door_scene_ends() + [activate(WARNED)]),
                        "default": True}]
        nodes.append(lhbuild.node(nid, line, replies))
    assert text.endswith("}" + CR)
    text = text[:-len("}" + CR)] + CR + DASH + CR + (CR + DASH + CR).join(nodes) + "}" + CR
    # Escape is not proven to fire the default reply: a cancelled conversation ends the door's scene from the root,
    # as the herald's tree does. An End outside a sequence is harmless.
    blank = "Default Canceled Node Action=" + CR + DASH
    assert text.count(blank) == 1
    text = text.replace(blank, "Default Canceled Node Action=" + B(*multi(door_scene_ends())) + DASH)
    assert dt.parse(text).to_text() == text and text.count("\n") == text.count(CR)
    (lhbuild.FX / UT).write_bytes(text.encode("latin-1"))
    return [UT]


def door_walk(node, dest):
    """Darsh's walk-off task, as the herald's (build_herald_exits.walk), for the door knight."""
    t = darsh_walk()
    t = re.sub(r"(\n\s*)Target=Darsh\r", lambda m: m.group(1) + "Target=" + DOOR + CR, t)
    assert t.count("Destination=Companion goto spot for deletion" + CR) == 1
    t = t.replace("Destination=Companion goto spot for deletion", "Destination=" + dest)
    a = t.index("Done action=CDeleteAction")
    done = multi([("CSendAIDoneMessage", [("Target", "$Trigger")]), if_action(door_alive(), speak_once(node))])
    t = t[:a] + "Done action=" + B(*done).rstrip(CR) + t[balanced(t, a):]
    t = t.replace("Suppress can't assign error=0", "Suppress can't assign error=1")
    assert t.count("Sequence=Run" + CR) == 1
    t = t.replace("Sequence=Run" + CR, "Sequence=Walk" + CR)
    assert "Darsh" not in t and "Original AI Type=CSkeletonAI" in t
    return re.sub(r"\r\n\t+", CR, re.sub(r"[\t ]*Object ID=[^\r\n]*\r\n", "", t))


SPOKE = "Fixt door spoke"


def speak_once(node):
    talk = ("CDisplayDialogTreeAction", [("Dialog Tree File", UT_REF), ("Node ID", node), ("Speaker", DOOR),
                                         ("Player Being Spoken To", "Player1")])
    return h.once(SPOKE, [uncast(DOOR), talk])


def scene(node, dest):
    """The door knight walks into your path and speaks: on arrival, or after FALLBACK; the scene ends on any reply."""
    acts = [activate(STOPPED), begin(), ("CAddCategoryAction", [("Target Name", DOOR), ("Categories to add", ACTOR)])]
    if dest:
        acts += [delay("0.5", door_walk(node, dest)),
                 delay(str(FALLBACK), if_action(door_alive(), multi([("CSendAIDoneMessage", [("Target", DOOR)]), speak_once(node)])))]
    else:
        acts += [delay("1", if_action(door_alive(), speak_once(node)))]
    acts += [delay(str(SAFETY), if_action(not_(exists(SPOKE)), multi(door_scene_ends())))]
    return multi(acts)


def not_(a):
    return ("CNotAction", [("Action", a)])


def approach(dest):
    """What crossing into the door's ground does, for a player the knights should stop."""
    warned_again = if_action(exists(WARNED), if_action(door_alive(), multi([
        lhbuild.balloon(UT_REF, "313 i told you", DOOR, "-75"), relay(ARMS)]), relay(ARMS)))
    first = if_action(door_alive(),
                      if_action(sworn(), scene("310 the oath at the line", dest), scene("300 the dead let you walk", dest)),
                      if_action(sworn(), multi([relay(ARMS), f.say("The knights at the door see who walks behind you, and take up arms.")])))
    body = if_action(exists(STOPPED), warned_again, first)
    # only while the knights are not already at war with the player, and not for the Wielder's quiet
    gate = if_action(not_(exists(HOSTILE)), if_action(not_(exists(f.QUIET)), body))
    return if_action(sworn(), gate, if_action(exists(f.TRUCE), gate))


def build_door_map():
    z = lhbuild.read(MAP)
    if "\t\t\tName=" + STOPPED + CR in z:
        return []
    ps = parts(z)
    door = [q for q in ps if f.new_name(q) == DOOR]
    assert len(door) == 1
    dpos = f.xy(door[0])
    ground = [(float(a), float(b)) for a, b in re.findall(r"\n\t\t\tPosition X=([-\d.]+)\r\n\t\t\tPosition Y=([-\d.]+)", z)]
    cand = h.spots(z)
    # a footprint he already stands in does not stop him: footprints overstate wide art (the door's frame), and with
    # them every walk from his spot read as blocked
    walls = [w for w in h.solid_footprints(z) if math.dist((w[0], w[1]), dpos) >= w[2]]

    def inside(q, c, r):
        return ((q[0] - c[0]) / r) ** 2 + ((q[1] - c[1]) / (r * 0.712766)) ** 2 <= 1

    def clear(a, c):
        L2 = (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2 or 1
        for px, py, r in walls:
            t = max(0.0, min(1.0, ((px - a[0]) * (c[0] - a[0]) + (py - a[1]) * (c[1] - a[1])) / L2))
            if math.dist((px, py), (a[0] + t * (c[0] - a[0]), a[1] + t * (c[1] - a[1]))) < r:
                return False
        return True

    def inner(c, r):
        dx, dy = f.ENTRY[0] - c[0], f.ENTRY[1] - c[1]
        d = math.hypot(dx, dy)
        k = 1 / math.sqrt((dx / d / r) ** 2 + (dy / d / (r * 0.712766)) ** 2)
        return (c[0] + dx / d * (k - 40), c[1] + dy / d * (k - 40))

    def marker_for(c):
        """Where the knight meets you: the oval's inner edge, or the farthest clear point toward it, on placed ground
        if there is some within 120; at least 150 from where he stands, or he has no walk to make."""
        goal = inner(c, RING_OVAL)
        best = None
        for s in range(20, 0, -1):
            p = (dpos[0] + (goal[0] - dpos[0]) * s / 20, dpos[1] + (goal[1] - dpos[1]) * s / 20)
            if clear(dpos, p) and all(math.dist(p, (px, py)) >= rr for px, py, rr in walls):
                best = p
                break
        if not best or math.dist(best, dpos) < 150:
            return None
        near = [q for q in cand if math.dist(q, best) <= 120 and clear(dpos, q)]
        q = min(near, key=lambda q: math.dist(q, best)) if near else best
        return (round(q[0]), round(q[1]))

    # The door stands in a walled room of the Crypt of Vika, open to the west and the east: the ring's other ovals lie
    # beyond its walls, where the knight can neither see nor reach the player, and a player there still has to come
    # round through an opening. So an oval is placed only where he has a clear walk to meet you.
    sites = []
    for n in range(RING_N):
        a = 2 * math.pi * n / RING_N
        c = (round(f.ENTRY[0] + RING_R * math.cos(a)), round(f.ENTRY[1] + RING_R * math.sin(a)))
        if any(inside(q, c, RING_OVAL) for q in ground):
            m = marker_for(c)
            if m:
                sites.append(("Fixt door ring " + str(n + 1), c, m))
    west = [s for s in sites if s[1][0] < f.ENTRY[0] - 400]
    east = [s for s in sites if s[1][0] > f.ENTRY[0] + 400]
    assert len(west) >= 2 and east, ("the door's openings are not both watched", sites)
    bx, by = dpos[0] - 200, dpos[1] + 120
    new = [lhbuild.checker(STOPPED, bx, by), lhbuild.checker(WARNED, bx + 20, by), lhbuild.checker(SPOKE, bx + 40, by)]
    for name, c, m in sites:
        dest = name + " meets you" if m else ""
        if m:
            new.append(lhbuild.marker(dest, m[0], m[1]))
        new.append(lhbuild.touch_oval(name, approach(dest), c[0], c[1], radius=str(RING_OVAL), once="0"))
        print("  ", name, "oval", c, "| marker", m, "| walk", round(math.dist(dpos, m)) if m else "-")
    # arriving at the door already sworn: he is beside the door, so no walk
    new.append(lhbuild.touch_oval("Fixt door ring arrival", approach(""), f.ENTRY[0], f.ENTRY[1], radius="220", once="0"))
    z = lhbuild.add_parts(z, new)
    lhbuild.write_map(MAP, z)
    return [MAP]


# ---------------------------------------------------------------- 2. every knight turns when you fight Jehanne
def turn(group):
    return [f.add_cat(group, "Enemy"), f.target(group, "Player,Player Friend"), forget_specifier(group),
            specifier(group, "GetCloseThenTriggerAndFight", ""), ("CGoToCombatAction", [("Enemy Name", group)])]


def build_knights_turn():
    z = lhbuild.read(MAP)
    ps = parts(z)
    p = [q for q in ps if f.name_of(q) == PISSED]
    assert len(p) == 1
    p = p[0]
    if "Enemy Name=Knight Claim" in p:
        return []
    acts = [a for g in KNIGHT_GROUPS for a in turn(g)] + [delay("1", multi([a for g in KNIGHT_GROUPS for a in turn(g)]))]
    m = re.compile(r"Item Count=(\d+)\r\n").search(p, p.index("CMultipleActionsAction"))
    p2 = p[:m.start()] + "Item Count=" + str(int(m.group(1)) + len(acts)) + CR + "".join("Action=" + B(*a) for a in acts) + p[m.end():]
    z = z.replace(p, p2, 1)
    # Jehanne's death, by the player's side, turns them too (a fight begun with a sword never fired the relay)
    j = [q for q in parts(z) if f.name_of(q) == "Joan of Arc Generator"][0]
    k = j.index("New Destroyed Action=CMultipleActionsAction")
    m = re.compile(r"Item Count=(\d+)\r\n").search(j, k)
    j2 = j[:m.start()] + "Item Count=" + str(int(m.group(1)) + 1) + CR + "Action=" + B(*if_action(f.by_player(), relay(PISSED))) + j[m.end():]
    z = z.replace(j, j2, 1)
    lhbuild.write_map(MAP, z)
    return [MAP]


# ---------------------------------------------------------------- 3. the oath in the side crypts
OATH_MAPS = [("Levels/4 Crypt/3 Misc Crypt 1.zax", "Crypt One Dead"), ("Levels/4 Crypt/4 Misc Crypt 2.zax", "Crypt Two Dead"),
             ("Levels/4 Crypt/5 Misc Crypt 3.zax", "Crypt Three Dead"), ("Levels/4 Crypt/6 Misc Crypt 4.zax", "Crypt Four Dead")]


def build_oath():
    done = []
    for rel, name in OATH_MAPS:
        if f.build_oath_map(rel, name, []):
            done.append(rel)
    return done


# ---------------------------------------------------------------- 5. the herald holds still while you read
def build_herald_hold():
    z = lhbuild.read(MAP)
    hold = B(*uncast(h.HERALD)).rstrip(CR)
    if "Target Name=" + h.HERALD + CR + "Categories To Remove=" + ACTOR + CR + "}" + CR + "Action=CDisplayDialogTreeAction" in \
            re.sub(r"\r\n\t+", CR, z):
        return []
    out, pos, n = [], 0, 0
    for m in re.finditer(r"CDisplayDialogTreeAction\r\n", z):
        s = m.start()
        if s < pos:
            continue
        e = balanced(z, s)
        blk = z[s:e]
        if "Speaker=" + h.HERALD + CR not in blk:
            continue
        out.append(z[pos:s])
        out.append("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR +
                   "Action=" + hold + CR + "Action=" + blk + CR + "}" + CR + "}")
        pos = e
        n += 1
    out.append(z[pos:])
    assert n >= 3, n          # each site's arrival, fallback and click open the offer
    lhbuild.write_map(MAP, "".join(out))
    print("   herald offers held:", n)
    return [MAP]


# ---------------------------------------------------------------- 6. the Ganglers keep the truce
GANGLERS = ["Resources/Monster Cans/Undead/Festering Undead Walk" + s + ".can" for s in ("", " Weak", " Fair", " Tough", " Super")]
# The same blind spot in the dead's auras: a touch oval, triggered by players, that burns every 2 seconds (the Bonewright's
# fire, radius 80; Disedira's cold and the Stalker's acid, radius 100). Found by the 0.99.61 QA: "Bonewright hit" 15 times
# while it targeted only the knights. Retreat of Souls' own Second Guardian is left alone.
AURAS = ["Resources/Monster Cans/Fixt Captains/Undead/Second Guardian" + s + ".can" for s in ("", " Tough", " Super")] + \
        ["Resources/Monster Cans/Undead/Disedira" + k + s + ".can" for k in ("", " Stalker") for s in ("", " Tough", " Super")]


def build_ganglers():
    calm = ("CAndAction", [("Action", ("Array", [("Item Count", "3"), ("Action", exists(f.TRUCE)), ("Action", exists("Fixt oath honoured")),
                                                 ("Action", exists(f.QUIET))])), ("Early Exit", "0")])
    done = []
    for rel in GANGLERS + AURAS:
        t = lhbuild.read(rel)
        if "Name To Check For=Fixt oath honoured" in t:
            continue
        assert t.count("Activity=CTouchingOvalTriggerAI") == 1, rel
        i = t.index("Activity=CTouchingOvalTriggerAI")
        j = balanced(t, i)
        ov = t[i:j]
        assert "Triggered By Players=1" in ov and "CActionDoDamage" in ov, rel
        slot = "Enter Action=" if rel in GANGLERS else "Repeat Action="
        if rel in GANGLERS:
            assert "Damage Types/Crushing" in ov
        else:
            assert "Enter Action=\r\n" in ov and "Repeat Every=2" in ov, rel
        k = ov.index(slot) + len(slot)
        e = balanced(ov, k)
        burst = ov[k:e]
        # none of the three: the burst; any one of them: nothing (the oval triggers again on the next approach)
        none_hold = ("CNotAction", [("Action", ("COrAction", [("Action", ("Array", [("Item Count", "3"), ("Action", exists(f.TRUCE)),
                                                                                   ("Action", exists("Fixt oath honoured")),
                                                                                   ("Action", exists(f.QUIET))])), ("Early Exit", "0")]))])
        guard = "CIfAction" + CR + "{" + CR + "If=" + B(*none_hold) + "Then=" + burst + CR + "Else=" + CR + \
                "Return failure if the If failes=0" + CR + "}"
        ov2 = ov[:k] + guard + ov[e:]
        if rel in GANGLERS:
            assert ov2.count("Trigger Only Once=1") >= 1
            ov2 = ov2.replace("Trigger Only Once=1", "Trigger Only Once=0", 1)
        t2 = t[:i] + ov2 + t[j:]
        t2 = lhbuild.resource_format.parse_resource_text(t2).to_text()
        (lhbuild.FX / rel).parent.mkdir(parents=True, exist_ok=True)
        (lhbuild.FX / rel).write_bytes(t2.encode("latin-1"))
        done.append(rel)
    del calm
    return done


def main():
    done = []
    done += build_door_tree()
    done += build_knights_turn()
    done += build_herald_hold()
    done += build_door_map()
    done += build_oath()
    done += build_ganglers()
    register(sorted(set(r if r.startswith("Resources/") else r for r in done)))
    for r in sorted(set(done)):
        print("wrote", r)
    print("%d change(s)" % len(done))


if __name__ == "__main__":
    main()
