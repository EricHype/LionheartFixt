"""The crypt review's small items.

1. Rouen. The Deadcaller's church line (`27 the church`) said "The last thing they judged on this hill still burns in the
   keep... You may burn beside her", but Jehanne says the Church judged her at Rouen, and she may already have fallen. It now
   names Rouen and is true whether she stands or not.
2. The Efreeti's goodwill wish needed Speech 95 at his greeting but 80 after "What are you?", which nearly every player asks
   first; both are 80 now, beside the Thought 80 way to the same true wish. And "I wish I was stronger." takes a point of
   Charisma (`202 stronger`), so 0.16.0 hid it at Charisma 1 in the greeting; the copy after "What are you?" lacked that guard.
3. Jehanne's "I will neep help" reads "need".
4. The Deadcaller is "he" in his own lines and the herald's; three lines called him "it": the oathbreaker's print, the
   instrument's task print, and the instrument's end slide.

The trees and slide reach every save; the two Plateau prints a Plateau not yet entered.
Run after build_garrison_bargain_072.py; then build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_small_items_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, balanced
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

DIALOG = "Resources/Levels/4 Crypt/Dialog/"
EFREETI = DIALOG + "Efreeti.DialogTree"
PLATEAU = "Levels/4 Crypt/7 Doomed Plateau.zax"
SLIDES = "Resources/Levels/8 Alamut/Dialog/Fixt Ending Slides.DialogTree"

TEXT = {
    tr.TREE: [("Text=A church court. The last thing they judged on this hill still burns in the keep. Serve your writ, then. You may burn beside her.",
               "Text=A church court. Your court judged the woman who held this hill once, at Rouen. It did not finish her. Serve your writ, then, and see whether it finishes you.")],
    DIALOG + "JoanofArc.DialogTree": [("the efreet is formidable and I will neep help to defeat him.",
                                       "the efreet is formidable and I will need help to defeat him.")],
    SLIDES: [("Its captains never answered to you, and it never thanked you. It remembered where you were, though, for as long as you lived.",
              "His captains never answered to you, and he never thanked you. He remembered where you were, though, for as long as you lived.")],
}
PRINTS = [
    ("Text to print=The Deadcaller falls, and the oath falls with it. Its dead have no master now,",
     "Text to print=The Deadcaller falls, and the oath falls with him. His dead have no master now,"),
    ("Jehanne and her knights must fall, and its captains will fight beside you, not for you.",
     "Jehanne and her knights must fall, and his captains will fight beside you, not for you."),
]


def node_span(t, nid):
    a = t.index("Node ID=" + nid + CR + "Text")
    e = t.find(CR + "------", a)
    return a, e


def build_efreeti():
    t = lhbuild.read(EFREETI)
    n = 0
    a, e = node_span(t, "01 Conversation Start")
    blk = t[a:e]
    if "Speech moreequal 95" in blk:
        assert blk.count("Canned Expression=Dialog/Requirements/Skills/Speech/Speech moreequal 95" + CR) == 1
        blk = blk.replace("Speech/Speech moreequal 95" + CR, "Speech/Speech moreequal 80" + CR)
        t = t[:a] + blk + t[e:]
        n += 1
    # the Charisma guard, copied from the greeting's "stronger" to the one after "What are you?"
    a, e = node_span(t, "01 Conversation Start")
    g = t[a:e]
    k = g.index(CR + "Reply Text=I wish I was stronger." + CR)
    c = g.rindex("Custom Requirement=", 0, k)
    guard = g[c:k + len(CR)]
    assert "(CH) Charisma" in guard and guard.count("Reply Text=") == 0
    a, e = node_span(t, "10 efreeti")
    blk = t[a:e]
    k = blk.index(CR + "Reply Text=I wish I was stronger." + CR)
    r = blk.rindex("Requirement=", 0, k)
    if "Custom Requirement=" not in blk[r - len("Custom "):k]:
        assert blk[r:k] == "Requirement=!None"
        blk = blk[:k + len(CR)] + guard + blk[k + len(CR):]
        t = t[:a] + blk + t[e:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / EFREETI).write_bytes(t.encode("latin-1"))
    return n


def build_text():
    n = 0
    for rel, edits in TEXT.items():
        t = lhbuild.read(rel)
        changed = False
        for old, new in edits:
            if old not in t:  # done (Jehanne's correct copy of the reply already exists elsewhere, so test the old text)
                continue
            assert t.count(old) == 1, (rel, old[:40])
            t = t.replace(old, new)
            changed = True
            n += 1
        if changed:
            assert t.count("\n") == t.count(CR)
            (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
    return n


def build_prints():
    z = lhbuild.read(PLATEAU)
    n = 0
    for old, new in PRINTS:
        if new in z:
            continue
        assert z.count(old) == 1, old[:50]
        z = z.replace(old, new)
        n += 1
    if n:
        lhbuild.write_map(PLATEAU, z)
    return n


def main():
    e = build_efreeti()
    t = build_text()
    print("efreeti:", e, "| text:", t, "| prints:", build_prints())
    if t:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
