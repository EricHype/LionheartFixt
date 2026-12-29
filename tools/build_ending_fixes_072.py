"""Crypt end slides that are true in every state that shows them. Found in the crypt review.

1. `900 order crypt master` showed for `Fixt Crypt Line Broken` 1 and 2, saying "Its captains knelt to you, and you let them
   stand again", but 2 means one captain knelt and the other was put down. 2 now shows `900 order crypt master mixed`.
2. A wish that freed the knights vanished from the endings unless the hill was kept: the destroyed, church and unbound slides
   said nothing of it, and the unbound one said the knights "held their door that season" after they had gone. Each now
   has a freed version, chosen on `Release the Doomed Knights` completed, as the kept slide already had.
3. The destroyed and church slides said "The horde lost the only voice that had ever told it where to go", false for a
   Deadcaller already turned on his horde or one whose oath had broken. Both now say "Whatever he had been to the horde,
   nothing took his place", true either way.

The slides reach every save; the siege map an ending not yet reached.
Run after build_forced_fight_fixes_072.py; then build_epilogue_stage.py. A rerun is a no-op.

    python tools/build_ending_fixes_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr
import build_crypt_roads_slides_072 as rs

OLD_VOICE = "The horde lost the only voice that had ever told it where to go."
NEW_VOICE = "Whatever he had been to the horde, nothing took his place."
TEXT_FIX = {"900 order crypt destroyed": (OLD_VOICE, NEW_VOICE), "900 order crypt church": (OLD_VOICE, NEW_VOICE)}

NEW = {
    "900 order crypt master mixed":
        "On the Doomed Plateau you took the Deadcaller's horde as your own. One of its captains knelt to you and stood again; "
        "the other you put down. The knights' line broke under them, and Jehanne with it. The dead still keep that hill. "
        "Nobody climbs it now to find out whose.",
    "900 order crypt destroyed freed":
        "On the Doomed Plateau you destroyed the Deadcaller and spent your one wish on the knights. Two hundred years of "
        "holding a door ended in a season. Whatever he had been to the horde, nothing took his place. It went on climbing "
        "for a while out of habit, towards a door nobody held, and then, one season, nobody could say which, it stopped.",
    "900 order crypt church freed":
        "On the Doomed Plateau you destroyed the Deadcaller in the Holy Office's name, and spent your one wish on the knights. "
        "The Office filed him as a necromancer, burned, though there was nothing left to burn. Of the knights it filed "
        "nothing; no chapter roll records who made the wish. The file was closed as a victory, and nobody went back to check.",
    "900 order crypt unbound freed":
        "On the Doomed Plateau you cut the order that had held the Deadcaller to a spear for two hundred years, and he turned "
        "on the horde he had raised. Then you spent your one wish on the knights, and left him the hill to fight for alone. "
        "The crypt was sealed again a generation later, from the outside, by men who would not say what they had heard.",
}


def display_block(z, nid):
    i = z.index("Node ID=" + nid + CR)
    a = z.rindex("CDisplayDialogTreeAction", 0, i)
    e = balanced(z, z.index("{", a))
    return a, z.index(CR, e - 1) + len(CR)


def build_slides():
    t = lhbuild.read(rs.SLIDES)
    n = 0
    for nid, (old, new) in TEXT_FIX.items():
        a, e = tr.span(t, nid)
        if old in t[a:e]:
            t = t[:a] + t[a:e].replace(old, new) + t[e:]
            n += 1
    a, e = tr.span(t, rs.TEMPLATE_SLIDE)
    tmpl = t[a:e]
    for nid, text in NEW.items():
        if CR + "Node ID=" + nid + CR in t:
            continue
        blk = re.sub(r"(?m)^Text=[^\r\n]*", lambda m: "Text=" + text, tmpl.replace("Node ID=" + rs.TEMPLATE_SLIDE, "Node ID=" + nid), count=1)
        a2, e2 = tr.span(t, rs.TEMPLATE_SLIDE)
        t = t[:e2] + bc.DASH + CR + blk + t[e2:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / rs.SLIDES).write_bytes(t.encode("latin-1"))
    return n


def build_siege():
    z = lhbuild.read(rs.SIEGE)
    if "Node ID=900 order crypt master mixed" + CR in z:
        return 0
    swaps = [("900 order crypt master", rs.if_expr(rs.compare("CIsEqualTo", rs.LINE, 2), rs.show("900 order crypt master mixed"),
                                                   rs.show("900 order crypt master")))]
    for base in ("900 order crypt church", "900 order crypt destroyed", "900 order crypt unbound"):
        swaps.append((base, rs.freed(rs.show(base + " freed"), rs.show(base))))
    for nid, new in swaps:
        assert z.count("Node ID=" + nid + CR) == 1, nid
        a, e = display_block(z, nid)
        z = z[:a] + new + z[e:]
    lhbuild.write_map(rs.SIEGE, z)
    return len(swaps)


def main():
    print("slides:", build_slides(), "| siege swaps:", build_siege())
    print("now rerun build_epilogue_stage.py")


if __name__ == "__main__":
    main()
