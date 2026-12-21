"""A Necromancer's talk with the Deadcaller goes deeper, and every Necromancer reply carries the Necromancer icon.

Asked: "can we give the necromancer dialog with the deadcaller more than just one level? Also, can we give it an icon
that looks like a necromancer?", then "give the icon to all necromancer responses".

**The craft.** A Necromancer Wielder's one reply at the Deadcaller's opening, *"I raise the dead too. You will follow
me."*, went straight to `25 the new hand`, the mastery. It now goes to `22 the craft`, where the Deadcaller asks what
the dead cost you:

  * *"A little of me, each night."* goes to `23 the price`, an honest answer it respects;
  * *"Nothing I cannot pay. Watch."*, for General Tribal Skills 80 (the school of Raise Undead, through vanilla's
    `General Tribal Skills moreequal 80` requirement), goes to `24 the proof`, where one of its dead turns to you;
  * *"Enough. Follow me."* goes to the mastery at once.

All three end at `25 the new hand`, untouched, so the oath, the captains' challenges and the tide are as they were. The
proof is flavour only, by choice: the captains' challenges are the master's path. The nodes go into `The Crypt Captains`
and the Deadcaller's own tree is re-split from it (build_crypt_bonecaller_068.build_split, whose `LATER` places the three new
nodes for the Deadcaller once they exist), so the two stay one conversation.

**The icon.** `Icon=Necromancer Icon` (build_necromancer_icon_068.py) goes on every reply whose requirement checks the
`Necromancer` title perk, not under a `CExpressionNot`: the Deadcaller's opening and the two craft answers, the trapped
spirit (2), Joan (4), the Montaillou inquisitor, Rhea and Nostradamus. Four of those carried `Speach Skill Icon` or
`Attribute Icon` for a check made alongside, and take the Necromancer icon instead. Replies that check the player is
NOT a Necromancer are left alone.

Run after build_necromancer_icon_068.py and before build_deadcaller_name_068.py, which renames the re-split tree's
title back to the Deadcaller. A tree change: every save. A rerun is a no-op.

    python tools/build_necromancer_dialog_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR, balanced
import build_crypt_bonecaller_068 as bc

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

ICON = "Necromancer Icon"
PERK = "Perk To Check For=Perks/!Event Title Perks/Necromancer"
SOURCE = "Resources/Levels/4 Crypt/Dialog/The Crypt Captains.DialogTree"
OPENING, MASTERY = "1 the bonecaller", "25 the new hand"
OPENING_LINE = "I raise the dead too. You will follow me."
CRAFT, PRICE, PROOF = "22 the craft", "23 the price", "24 the proof"
TRIBAL = "General Tribal Skills moreequal 80"
NODES = [
    (CRAFT, "Many raise the dead. Few keep them. What do yours cost you?", [
        {"text": "A little of me, each night.", "go": PRICE, "icon": ICON},
        {"req": TRIBAL, "text": "Nothing I cannot pay. Watch.", "go": PROOF, "icon": ICON},
        {"text": "Enough. Follow me.", "go": MASTERY, "default": True}]),
    (PRICE, "An honest answer. The liars say nothing. This hill will ask more of you, and you will pay it.", [
        {"text": "I know the price. Now follow me.", "go": MASTERY, "default": True}]),
    (PROOF, "Then take one of mine. It turns to you before it turns to me. That has not happened in a long age.", [
        {"text": "Then you know what I am.", "go": MASTERY, "default": True}]),
]
for _, line, rs in NODES:
    for s in [line] + [r["text"] for r in rs]:
        assert "<" not in s and "--" not in s and chr(8212) not in s and "Bonecaller" not in s


def is_necromancer_reply(r):
    """The reply's requirement checks the Necromancer perk outside any CExpressionNot."""
    req = CR.join(r.block_for("Custom Requirement"))
    if PERK not in req:
        return False
    nots = [(m.start(), balanced(req, m.start())) for m in re.finditer(r"CExpressionNot\r\n", req)]
    return any(not any(a <= p.start() < b for a, b in nots) for p in re.finditer(re.escape(PERK), req))


def set_icon(r):
    """Icon= where vanilla puts it: after the Custom Action if there is one, else after Go to node ID."""
    if r.icon == ICON:
        return False
    if not r._set("Icon", ICON):
        es = r.node.entries
        keys = [e.key for e in es[r.start:r.end]]
        after = "Custom Action" if "Custom Action" in keys else "Go to node ID"
        k = r.start + keys.index(after)
        es.insert(k + 1, dt.Entry("Icon", ICON, []))
    return True


def add_craft(text):
    if "Node ID=" + CRAFT + CR in text:
        return text, False
    tree = dt.parse(text)
    opening = tree.node_by_id(OPENING)
    r = [r for r in opening.replies if r.text == OPENING_LINE]
    assert len(r) == 1 and r[0].goto == MASTERY, [x.text for x in opening.replies]
    r[0].goto = CRAFT
    text = tree.to_text()
    assert text.endswith("}" + CR)
    body = "".join(bc.DASH + CR + lhbuild.node(nid, line, rs) for nid, line, rs in NODES)
    return text[:-len("}" + CR)] + body + "}" + CR, True


def build_trees():
    changed = []
    for p in sorted(lhbuild.FX.rglob("*.DialogTree")):
        rel = p.relative_to(lhbuild.FX).as_posix()
        text = p.read_bytes().decode("latin-1")
        added = False
        if rel == SOURCE:
            text, added = add_craft(text)
        if PERK not in text and not added:
            continue
        tree = dt.parse(text)
        n = sum(set_icon(r) for node in tree.nodes for r in node.replies if is_necromancer_reply(r) or r.icon == ICON)
        if not (n or added):
            continue
        out = tree.to_text()
        assert dt.parse(out).to_text() == out and out.count("\n") == out.count(CR)
        p.write_bytes(out.encode("latin-1"))
        changed.append("%s (%d icons%s)" % (p.stem, n, ", the craft" if added else ""))
    return changed


def main():
    changed = build_trees()
    if any("the craft" in c for c in changed):
        assert {CRAFT, PRICE, PROOF} == bc.LATER       # the split places them for the Deadcaller once they exist
        print("   re-split:", bc.build_split(), "trees")
    print("necromancer dialog:", changed)


if __name__ == "__main__":
    main()
