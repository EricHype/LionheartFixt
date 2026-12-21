"""The camera goes to the door knight when he stops you.

Bot, 0.99.68: a sworn player coming back from the west into ring 13 got the challenge with the door knight 546 units
away and off screen. Walking him to the player failed (engine-notes, "A scripted walk ... is reliable only short and
straight"), so the view goes to him instead.

Vanilla's shape, as `Joan NIS spot top` and the 124 others frame their scenes: each of the seven door ovals
(build_crypt_playtest_fixes.py, build_door_ground_068.py) gets a camera marker, `Fixt door <oval> cam`, cloned from
`Joan NIS spot top` (`Disable Self When Camera Arrives=1`), and a fog pusher, `Fixt door <oval> fog`, cloned from
`Joan Fog Pusher` (radius 398). Both sit halfway between the knight's post and the oval's meeting marker (for the
arrival oval, halfway to the oval), so he is in frame whether his walk lands or not: the walk is unreliable, and in
one of three bot runs from the west he never left his post. The scene switches both on as it starts. The camera
switches itself off when it arrives, as 108 of the 115 attractors vanilla activates do. Every way out fires the relay
`Fixt door scene ends`, which switches off all seven of each, before the category comes off and the End 0.2 s later:
the replies of `300 the dead let you walk` and `310 the oath at the line`, the tree's cancel, and each oval's 20 second
safety.

Bot, real scenes, west (ring 13) and south (the knights' ground): the view goes to the camera point and the knight
is in frame while he speaks; from the west he walked to his marker, 562 from the player. After the reply the view
stays there, as it does after vanilla's scenes, because the camera never follows the player (edge scrolling only).
A follow camera on the knight (the herald's way) framed him too; this shape was kept as vanilla's. Without a fog
pusher the view showed black ground: ground the player has not walked is fogged, and a creature in the fog fades
out. The 0.99.59 herald failed the same way.

Run after build_door_ground_068.py. Map edits: a save that has not entered the Doomed Plateau; the tree, every save.
A rerun is a no-op.

    python tools/build_door_camera_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, activate, balanced, deactivate, multi, relay
import build_crypt_front as f
import build_crypt_playtest_fixes as d
from build_shrine_druids import parts

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

DOOR, ACTOR = f.DOOR, d.ACTOR
OVAL = re.compile(r"Fixt door (ring \d+|ring arrival|ground)")
ENDS = "Fixt door scene ends"
CAM_SRC, FOG_SRC = "Joan NIS spot top", "Joan Fog Pusher"

ADD_AT = re.compile(r"Action=CAddCategoryAction\r\n[\t ]*\{\r\n[\t ]*Target Name=" + re.escape(DOOR) + r"\r\n"
                    r"[\t ]*Categories to add=" + ACTOR + r"\r\n")
# an uncast whose next sibling is the delayed End: door_scene_ends(), not speak_once()'s uncast
END_AT = re.compile(r"Action=CRemoveCategoryAction\r\n[\t ]*\{\r\n[\t ]*Target Name=" + re.escape(DOOR) + r"\r\n"
                    r"[\t ]*Categories To Remove=" + ACTOR + r"\r\n[\t ]*\}\r\n[\t ]*Action=CDelayAction\r\n[\t ]*\{\r\n"
                    r"[\t ]*Next Action=CEndNonInteractiveSequenceAction\r\n")


def wrap(t, pattern, before, after, expect):
    """Each matched action becomes a CMultipleActionsAction of before + [itself] + after."""
    out, at, n = "", 0, 0
    for m in pattern.finditer(t):
        i = m.start() + len("Action=")
        j = balanced(t, i)                      # just past the action's closing brace
        items = [B(*a).rstrip(CR) for a in before] + [t[i:j]] + [B(*a).rstrip(CR) for a in after]
        out += t[at:i] + CR.join(["CMultipleActionsAction", "{", "Action=Array", "{", "Item Count=%d" % len(items)] +
                                 ["Action=" + x for x in items] + ["}", "}"])
        at = j
        n += 1
    assert n == expect, (n, expect)
    return out + t[at:]


def pos(p):
    return tuple(float(re.search(r"\n\t*Position %s=([-\d.]+)\r\n" % k, p).group(1)) for k in "XY")


def clone(src, name, x, y):
    """A copy of a placed part under a new name at (x, y), inactive."""
    q = src.replace("\t\t\tName=" + f.name_of(src) + CR, "\t\t\tName=" + name + CR, 1)
    q = re.sub(r"(\n\t+Object ID=)[^\r\n]*", r"\g<1>0", q)
    for k, v in (("X", x), ("Y", y)):
        q, n = re.subn(r"(\n\t+(?:Position|Home Pos) %s=)[-\d.]+\r\n" % k, lambda m: m.group(1) + "%d" % v + CR, q)
        assert n >= 1
    assert "\n\t\t\tActive=0\r\n" in q
    if "CAIAttractCamera" in q:
        # Joan's camera chains her scene on arrival (`MASTER NIS top`): ours chains nothing
        i = q.index("Camera Arrived Action=")
        if q[i:q.index(CR, i)] != "Camera Arrived Action=":
            q = q[:i] + "Camera Arrived Action=" + q[balanced(q, i):]
        assert "Relay Name=" not in q and q.count("\n\t\t\tCategory=" + CR) == 1
        q = q.replace("\n\t\t\tCategory=" + CR, "\n\t\t\tCategory=" + ACTOR + CR)     # as Calle Perdida's camera
    return q + CR                              # parts() stops before the closing brace's CRLF


def build_map():
    z = lhbuild.read(f.MAP)
    if "\t\t\tName=" + ENDS + CR in z:
        return []
    ps = parts(z)
    src = {f.name_of(p): p for p in ps if f.name_of(p) in (CAM_SRC, FOG_SRC)}
    assert "Disable Self When Camera Arrives=1" in src[CAM_SRC] and "Constant Value=398" in src[FOG_SRC]
    home = [pos(p) for p in ps if f.new_name(p) == DOOR]
    assert len(home) == 1, home
    home = home[0]
    names, new = [], []
    for p in ps:
        name = f.name_of(p)
        if not OVAL.fullmatch(name) or "CTouchingOvalTriggerAI" not in p:
            continue
        meet = [q for q in ps if f.name_of(q) == name + " meets you"]
        to = pos(meet[0]) if meet else pos(p)
        x, y = (home[0] + to[0]) / 2, (home[1] + to[1]) / 2
        assert 400 <= x <= 8512 - 400 and 300 <= y <= 6720 - 300, (name, x, y)
        cam, fog = name + " cam", name + " fog"
        new += [clone(src[CAM_SRC], cam, x, y), clone(src[FOG_SRC], fog, x, y)]
        names += [cam, fog]
        q = wrap(p, ADD_AT, [], [activate(cam), activate(fog)], 4)
        q = wrap(q, END_AT, [relay(ENDS)], [], 4)
        z = z.replace(p, q, 1)
        print("   %-24s camera and fog at (%d, %d)" % (name, x, y))
    assert len(names) == 14, names
    new.append(lhbuild.relay_part(ENDS, multi([deactivate(n) for n in names]), "%d" % home[0], "%d" % home[1], once="0"))
    z = lhbuild.add_parts(z, new)
    lhbuild.write_map(f.MAP, z)
    return [f.MAP]


def build_tree():
    t = lhbuild.read(f.UT)
    if "Relay Name=" + ENDS + CR in t:
        return []
    u = wrap(t, END_AT, [relay(ENDS)], [], 7)
    assert dt.parse(u).to_text() == u and u.count("\n") == u.count(CR)
    (lhbuild.FX / f.UT).write_bytes(u.encode("latin-1"))
    return [f.UT]


def main():
    print("door camera:", build_map() + build_tree())


if __name__ == "__main__":
    main()
