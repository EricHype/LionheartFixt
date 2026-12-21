"""After the door knight's challenge the view pans back to the player.

The camera never follows the player (edge scrolling only), so after build_door_camera_068.py's scene the view stayed
on the knight's ground until the player scrolled back. Asked: "add the pan back to the player".

The relay every way out fires, `Fixt door scene ends`, now also adds a `CAIAttractCamera` to `Player1`, the follow
camera the herald's scene and the Crossroads standard put on a character (engine-notes, "Following a moving character
with the camera"; `Disable Self When Camera Arrives=0`, which on a person would deactivate him), and takes it off
PAN seconds later. The scene's End after each exit moves from 0.2 to PAN + 0.2 seconds, so the camera comes off inside
the sequence: outside one an attractor marks the player's own tracker (`0x4ab080`), and the Crossroads standard
removes its camera before its End for that reason. The 28 exits in the door ovals and the 7 in `UndeadTemplar` are
the ones that fire the relay; nothing else ends this scene.

Run after build_door_camera_068.py. Map edits: a save that has not entered the Doomed Plateau; the tree, every save.
A rerun is a no-op.

    python tools/build_door_pan_back_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, balanced, delay
import build_crypt_front as f
from build_shrine_druids import parts
from build_door_camera_068 import ENDS

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

PLAYER, PAN = "Player1", 2.0
CAMERA = ("CAIAttractCamera", [("Marked For Deletion", "0"), ("Publisher", ""), ("Camera Arrived Action", ""),
                               ("Disable Self When Camera Arrives", "0")])
ON = ("CAddAIAction", [("Target Name", PLAYER), ("AI", CAMERA), ("Delay Between Adds", "0")])
OFF = ("CRemoveAIAction", [("Target Name", PLAYER), ("AI", "CAIAttractCamera"), ("Delay Between Removes", "0")])
# an exit: the relay, then (within its multi) the knight's uncast, then the sibling delayed End
EXIT_END = re.compile(r"(Relay Name=" + re.escape(ENDS) + r"\r\n(?:(?!Relay Name=).){0,600}?"
                      r"Next Action=CEndNonInteractiveSequenceAction\r\n[\t ]*\{\r\n[\t ]*\}\r\n[\t ]*Delay=)0\.2(\r\n)", re.S)


def later_ends(t, expect):
    u, n = EXIT_END.subn(lambda m: m.group(1) + "%g" % (PAN + 0.2) + m.group(2), t)
    assert n == expect, (n, expect)
    return u


def build_map():
    z = lhbuild.read(f.MAP)
    p = [p for p in parts(z) if f.name_of(p) == ENDS]
    assert len(p) == 1
    p = p[0]
    if "Target Name=" + PLAYER + CR in p:
        return []
    i = p.index("Action=CMultipleActionsAction", p.index("Activity=CRelayAI")) + len("Action=")
    j = balanced(p, i)
    items = [p[i:j], B(*ON).rstrip(CR), B(*delay("%g" % PAN, OFF)).rstrip(CR)]
    q = p[:i] + CR.join(["CMultipleActionsAction", "{", "Action=Array", "{", "Item Count=3"] +
                        ["Action=" + x for x in items] + ["}", "}"]) + p[j:]
    z = later_ends(z.replace(p, q, 1), 28)
    lhbuild.write_map(f.MAP, z)
    return [f.MAP]


def build_tree():
    t = lhbuild.read(f.UT)
    if "Delay=%g" % (PAN + 0.2) + CR in t:
        return []
    u = later_ends(t, 7)
    assert dt.parse(u).to_text() == u and u.count("\n") == u.count(CR)
    (lhbuild.FX / f.UT).write_bytes(u.encode("latin-1"))
    return [f.UT]


def main():
    print("door pan back:", build_map() + build_tree())


if __name__ == "__main__":
    main()
