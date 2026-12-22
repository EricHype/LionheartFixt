"""The crypt captains' check icons, and the line the Plateau prints once both answer to you.

Asked after 0.99.69: "the journal line says 'jhenne and her knights are now all that stand' - we've had to kill jhenne to
get to the bonewright. Also, the conversations with the revenant sergeant and bonewright don't have icons for skill
checks".

* **Icons.** build_crypt_master.py wrote the captains before the icon pass, so only their fight replies carry one. The
  Sergeant's Charisma 9 reply takes Attribute Icon (vanilla's choice for its CH checks), its Speech 100 reply Speach
  Skill Icon, and the Bonewright's Tribal 80 reply the Necromancer Icon (build_necromancer_icon_068.py), as the
  Deadcaller's own Tribal 80 reply does. Set in The Crypt Captains, then re-split into each speaker's tree.
* **The captains' lines** lose their stage directions (LINES). Its Tribal 80 reply had the player raise one of its
  fallen, and its answer had a half-made thing turn to the player; neither happens on screen. Now a claim and a reply.
* **The line.** The Bonewright holds the ground past Jehanne's pillars, so she is usually dead by the time both
  captains are dealt with, and the trigger never asked. The new line is true either way.

Runs after build_necromancer_dialog_068.py and before build_deadcaller_name_068.py (the re-split resets tree Names).
Rerun is a no-op.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR
import build_crypt_bonecaller_068 as bc
import dialogtree_format as dt

TREE = "Resources/Levels/4 Crypt/Dialog/The Crypt Captains.DialogTree"
# The Bonewright without stage directions: two of them described things the scene never shows (a half-made thing rising,
# the player raising one of its fallen). Whole lines, old to new.
LINES = {
    "Text=<The Bonewright does not stop working. Behind it, something half-made pulls itself up out of the shale.> You raise "
    "them too. I can smell it on you. But I raise them here, from this ground, and the ground has never once asked me whom I "
    "follow.":
        "Text=You raise them too. I can smell it on you. But I raise them here, from this ground, and the ground has never asked "
        "me whom I follow.",
    "Reply Text=<Reach into the ground beside it and raise one of its fallen yourself.> Ask it now.":
        "Reply Text=This ground answers the better hand. That is mine now.",
    "Text=<The half-made thing turns its head away from the Bonewright, towards you, and waits.> It answers you before it "
    "answers me. Then I am yours, or I am nothing. Choose.":
        "Text=It might. I would rather not learn which of us it chooses. I am yours, or I am nothing. Choose.",
    "Text=Then take it. <It straightens, and the half-made things around it settle back into the shale to watch.>":
        "Text=Then take it.",
    "Text=<The Bonewright sinks down among its own fallen and stops.> The ground is still mine, for a little while. Say what "
    "I am to be.":
        "Text=Enough. The ground is still mine, for a little while. Say what I am to be.",
    "Text=<It stands up out of its fallen.> Then they come down with me.":
        "Text=Then they come down with me.",
    # the Sergeant's, the same way
    "Text=<The Revenant Sergeant turns its skull towards you and does not lower its blade.> The Deadcaller says you lead now. "
    "The Deadcaller says a great many things. I have held this section for two hundred years, and a living hand does not take it "
    "by being pointed at me.":
        "Text=The Deadcaller says you lead now. The Deadcaller says a great many things. I have held this section for two hundred "
        "years, and a living hand does not take it by being pointed at me.",
    "Text=<It is quiet for a long moment. Then the blade goes down, point first, into the shale.> Two hundred years, and nobody "
    "ever put it to me like that. Say what I am to be.":
        "Text=Two hundred years, and nobody ever put it to me like that. Say what I am to be.",
    "Text=Good. That, I understand. <It whistles once, and the dead around it step back to give you room.>":
        "Text=Good. That, I understand.",
    "Text=<The Sergeant goes down on one knee in the shale, its blade across its thighs.> Enough. You have the arm for it. Say "
    "what I am to be.":
        "Text=Enough. You have the arm for it. Say what I am to be.",
    "Text=<It gets back to its feet and raises the blade.> Then do it properly.":
        "Text=Then do it properly.",
}
MAP = "Levels/4 Crypt/7 Doomed Plateau.zax"
ICONS = {("400 the sergeant challenged", "CH 9+"): "Attribute Icon",
         ("400 the sergeant challenged", "Speech moreequal 100"): "Speach Skill Icon",
         ("420 the bonewright challenged", "Tribal 80+"): "Necromancer Icon"}
OLD_LINE = ("Text to print=Both captains answer to you now. The Deadcaller sends the whole horde at the line: Jehanne and her "
            "knights are all that stand.")
NEW_LINE = "Text to print=Both captains answer to you now. The Deadcaller sends the whole horde at what is left of the knights' line."


def set_icon(r, icon):
    """Icon= where vanilla puts it: after the Custom Action if there is one, else after Go to node ID."""
    if r.icon == icon:
        return False
    if not r._set("Icon", icon):
        es = r.node.entries
        keys = [e.key for e in es[r.start:r.end]]
        after = "Custom Action" if "Custom Action" in keys else "Go to node ID"
        es.insert(r.start + keys.index(after) + 1, dt.Entry("Icon", icon, []))
    return True


def build_lines():
    t = lhbuild.read(TREE)
    changed = 0
    for a, b in LINES.items():
        if (CR + a + CR) not in t:      # done, or rewritten again later (build_captain_trials_069.py takes the yield line)
            continue
        assert t.count(CR + a + CR) == 1, a[:60]
        t = t.replace(CR + a + CR, CR + b + CR)
        changed += 1
    if changed:
        (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    return changed


def build_tree():
    t = lhbuild.read(TREE)
    tree = dt.parse(t)
    changed = 0
    for (nid, req), icon in ICONS.items():
        rs = [r for r in tree.node_by_id(nid).replies if r.requirement == req]
        assert len(rs) == 1, (nid, req, len(rs))
        changed += set_icon(rs[0], icon)
    if changed:
        new = tree.to_text()
        assert new.count("\n") == new.count(CR) and len(new.splitlines()) == len(t.splitlines()) + changed
        (lhbuild.FX / TREE).write_bytes(new.encode("latin-1"))
    return changed


def build_map():
    z = lhbuild.read(MAP)
    # build_crypt_master.py writes the new line itself now, with the old name that build_deadcaller_name_068.py fixes last
    if "sends the whole horde at what is left of the knights' line." in z:
        return 0
    assert z.count(OLD_LINE) == 1
    z = z.replace(OLD_LINE, NEW_LINE)
    (lhbuild.FX / MAP).write_bytes(z.encode("latin-1"))
    return 1


def main():
    lines = build_lines()
    print("captain lines:", lines, "rewritten")
    icons = build_tree()
    print("captain icons:", icons, "set")
    if lines or icons:      # only then: the split resets the tree Names that build_deadcaller_name_068.py fixes
        print("re-split:", bc.build_split(), "trees")
    print("both-captains line:", build_map(), "changed")


if __name__ == "__main__":
    main()
