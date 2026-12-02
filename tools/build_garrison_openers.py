"""Each garrison knight greets you as himself, and none of them challenges you twice. Reported on 0.99.56: "the knight
in the garrison, the one at the crypt entrance and the one you meet at the start of the second floor all have the same
dialog tree".

0.16.0 posted two knights early in the act (docs/releases.md, "Tier 3 - placing the garrison" and "Tier 4 - the
garrison's camp"): `Knight of the forward post` on `2 Retreat of Souls` and `Camp sentry` on `10 Garrison Camp`. Both
open `UndeadTemplar` at `01 Conversation Start`, the vanilla challenge the plateau's arrival spawns (`Start Here`,
`From Retreat of Souls`) already open. Nothing remembers an answer, so all three challenge you from scratch, and each
offers the Jehanne quest again.

The shared replies also fire relays that exist only on `7 Doomed Plateau`. On the other two maps the fight replies
did nothing, the Inquisitor's writ turned nobody, and a Templar who gave the order's word there set
`Fixt Templar Word Given` while the plateau's reserve knights never came up.

* **Openers.** Two new nodes, `02 forward post` and `04 camp sentry`, each with its own line and 01's four replies.
* **Memory.** Each knight's talk, and the plateau's arrival, now tests `CWasQuestEverActivatedAction` on
  `Release the Doomed Knights from their torment`, which only a knight's oath activates (state `CRY1KNGT`, here
  and in `UndeadTemplar2`). Once you hold it, a short line that knows you: `06 forward post again`,
  `07 camp sentry again`, `08 plateau again`. The plateau's reply fires `Adds Dialog knight beginning`, as the vanilla
  goodbye does.
* **Exits.** On each map, the relays the shared replies call are created there:
  `Make Knights at Level Start attack` sends that map's knights into combat with the garrison's `20 monster` line;
  `Fixt garrison takes up arms` does that and, on the plateau, raises the alarm and activates `Fixt Inquisition writ`;
  `Fixt the line holds` activates the plateau's `Fixt line held` and its three reserve generators, without the
  plateau's emphasized line, which belongs where the knights come up.

Tree edit: every save. Map edits: a Retreat of Souls, camp or plateau not yet entered. A rerun is a no-op.

    python tools/build_garrison_openers.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, DASH
from build_shrine_repairs import register

TREE_REL = "Resources/Levels/4 Crypt/Dialog/UndeadTemplar.DialogTree"
TREE = "Levels/4 Crypt/Dialog/UndeadTemplar"
QUEST = "Levels/4 Crypt/Quests/Release the Doomed Knights from their torment"
PLATEAU = "4 Crypt/7 Doomed Plateau"
ROS = "Levels/4 Crypt/2 Retreat of Souls.zax"
CAMP = "Levels/4 Crypt/10 Garrison Camp.zax"
PLATEAU_MAP = "Levels/4 Crypt/7 Doomed Plateau.zax"

OPENERS = {
    "02 forward post": "Halt there. Something comes down from the door on its own two feet. Speak before I take you for one of them.",
    "04 camp sentry": "No one comes to this camp who was not carried here. What are you?",
}
AGAIN = [
    ("06 forward post again", "Still walking? Good. Jehanne is below, on the plateau. Keep to the wall and do not stop.",
     "I am going.", None),
    ("07 camp sentry again", "You have your orders. Rest by the fire if you must, then go down to the Lady.", "I will.", None),
    ("08 plateau again", "Word came down the line of you. Jehanne is ahead, where the fighting is thickest.",
     "I will find her.", "Adds Dialog knight beginning"),
]
CAMP_KNIGHTS = ["Camp sentry", "Camp knight at the fire", "Camp knight on the wall", "Camp patrol 1", "Camp patrol 2"]


def block(t, nid):
    i = t.index("Node ID=" + nid + CR)
    e = t.find(DASH, i)
    return t[i:e if e >= 0 else t.rindex("}")]


def build_tree():
    t = lhbuild.read(TREE_REL)
    if "Node ID=02 forward post" + CR in t:
        return False
    one = block(t, "01 Conversation Start")
    head = "Node ID=01 Conversation Start" + CR + "Text=Another monster seeking to capture the holy relic? You too will be destroyed!" + CR
    assert one.startswith(head)
    nodes = [one.replace(head, "Node ID=" + nid + CR + "Text=" + text + CR, 1) for nid, text in OPENERS.items()]
    for nid, text, reply, rel in AGAIN:
        r = {"text": reply, "icon": "Exit Icon", "default": True}
        if rel:
            r["action"] = lhbuild.relay(rel)
        nodes.append(lhbuild.node(nid, text, [r]))
    k = t.rindex("}")
    assert t[:k].endswith("Should Have Voiceover=0" + CR)
    t = t[:k] + "".join(DASH + CR + n for n in nodes) + t[k:]
    for nid in list(OPENERS) + [a[0] for a in AGAIN]:
        assert t.count("Node ID=" + nid + CR) == 1, nid
    (lhbuild.FX / TREE_REL).write_bytes(t.encode("latin-1"))
    return True


def part_span(z, name):
    m = re.search(r"\n\t{3}Name=" + re.escape(name) + r"\r\n", z)
    k = z.rfind("\r\n\t\tLevel Part=", 0, m.start()) + 2
    return k, lhbuild.balanced(z, k)


OPEN01 = re.compile(r"CDisplayDialogTreeAction\r\n\t*\{\r\n\t*Dialog Tree File=Levels/4 Crypt/Dialog/UndeadTemplar\r\n"
                    r"\t*Node ID=01 Conversation Start\r\n\t*Speaker=([^\r]*)\r\n\t*Player Being Spoken To=([^\r]*)\r\n\t*\}")


def choose(z, part, known, first):
    """Replace the part's one opening of 01 with: known node if the oath quest was ever activated, else `first`."""
    k, e = part_span(z, part)
    p = z[k:e]
    hits = OPEN01.findall(p)
    assert len(hits) == 1, (part, len(hits))
    spk, who = hits[0]

    def show(nid):
        return ("CDisplayDialogTreeAction", [("Dialog Tree File", TREE), ("Node ID", nid), ("Speaker", spk),
                                             ("Player Being Spoken To", who)])
    new = B(*lhbuild.if_action(("CWasQuestEverActivatedAction", [("Quest", QUEST)]), show(known), show(first))).rstrip(CR)
    p = OPEN01.sub(lambda m: new, p, count=1)
    return z[:k] + p + z[e:]


def go_to_combat(name):
    return ("CGoToCombatAction", [("Enemy Name", name)])


def local_relays(knights, anchor, x, y):
    attack = lhbuild.multi([go_to_combat(n) for n in knights] + [lhbuild.balloon(TREE, "20 monster", anchor, "-75")])
    arms = lhbuild.multi([lhbuild.relay("Make Knights at Level Start attack"),
                          lhbuild.other_map(PLATEAU, lhbuild.relay("Fixt garrison takes up arms")),
                          lhbuild.other_map(PLATEAU, lhbuild.activate("Fixt Inquisition writ"))])
    line = lhbuild.multi([lhbuild.other_map(PLATEAU, lhbuild.activate(n)) for n in
                          ("Fixt line held", "Fixt reserve knights 1", "Fixt reserve knights 2", "Fixt reserve knights 3")])
    return [lhbuild.relay_part("Make Knights at Level Start attack", B(*attack).rstrip(CR), x, y),
            lhbuild.relay_part("Fixt garrison takes up arms", B(*arms).rstrip(CR), x + 20, y),
            lhbuild.relay_part("Fixt the line holds", B(*line).rstrip(CR), x + 40, y)]


def build_map(rel, part, known, first, knights, anchor, x, y):
    z = lhbuild.read(rel)
    if "Name=Fixt the line holds" + CR in z:
        return False
    z = choose(z, part, known, first)
    z = lhbuild.add_parts(z, local_relays(knights, anchor, x, y))
    lhbuild.write_map(rel, z)
    return True


def build_plateau():
    z = lhbuild.read(PLATEAU_MAP)
    if "Node ID=08 plateau again" in z:
        return False
    for part in ("Start Here", "From Retreat of Souls"):
        z = choose(z, part, "08 plateau again", "01 Conversation Start")
    lhbuild.write_map(PLATEAU_MAP, z)
    return True


def main():
    done = []
    if build_tree():
        done.append(TREE_REL)
    if build_map(ROS, "Knight of the forward post", "06 forward post again", "02 forward post",
                 ["Knight of the forward post"], "Knight of the forward post", 3060, 2180):
        done.append(ROS)
    if build_map(CAMP, "Camp sentry", "07 camp sentry again", "04 camp sentry", CAMP_KNIGHTS, "Camp sentry", 1120, 1100):
        done.append(CAMP)
    if build_plateau():
        done.append(PLATEAU_MAP)
    maps = [d for d in done if d.endswith(".zax")]
    if maps:
        register(maps)
    print("garrison openers:", done)


if __name__ == "__main__":
    main()
