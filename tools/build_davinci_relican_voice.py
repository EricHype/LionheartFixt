"""Leonardo answers Relican's errand in his own voice. Reported: "the relican sends us to talk to leonardo quest - leo's
dialog doesn't fit him".

0.40.0 wrote his three lines for Relican's task (`800 Fixt Relican Offer`, `801 Fixt DaVinci Joins`, `802 Fixt DaVinci
Refuses`) as stern sermons ("I have never had patience for a man who talks around a thing"). Vanilla Leonardo is warm,
chatty and self-deprecating, salted with Italian ("Si, si", "Grazie!", "Per favore"), and even his disapproval is gentle
("It pains me to see a dark nature growing within you"). The same facts and outcomes, in his register and shorter; the
replies and actions are untouched. Approved 2026-11-28; after an audit of the replies, the refusal asks you to
turn back (your report to Relican says he did) and the agreement no longer leans on the well (one of its three replies
never mentions it). Left unvoiced.

Dialogue only, so every save. A rerun is a no-op.

    python tools/build_davinci_relican_voice.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

TREE = "Resources/Levels/1 Barcelona/Dialog/Gate District/DaVinciBarcelona.DialogTree"
LINES = {
    "800 Fixt Relican Offer": (
        "Relican! <He sets his tools down, slowly.> Ah. I know the name, and I know what he has made of himself, more's "
        "the pity. So he sends you instead of coming himself. Va bene, va bene. Say what he gave you to say, my friend, and "
        "let us not circle it like two clockwork figures."),
    "801 Fixt DaVinci Joins": (
        "<He is quiet a long while, then sighs.> You have the right of it, and I have no clever answer, which is a rare thing "
        "for me. We knew, and we did nothing, because doing anything would have cost us something. Very well. Tell Relican that "
        "Leonardo will not stand in his way. But tell him it is your argument I bow to, not his charm. He has none."),
    "802 Fixt DaVinci Refuses": (
        "No, no, no. <He shakes his head, gently.> I am not angry, and I am not surprised. You are not the first to look down "
        "that road. But hear an old man: Relican does not want an apprentice. He wants an instrument, and instruments go back "
        "in the drawer when the work is done. Go where you will; I would not stop you if I could. Only remember that someone "
        "told you so. Turn back while you still can, my friend. My door stays open."),
}
for v in LINES.values():
    assert "—" not in v and "--" not in v


def main():
    t = lhbuild.read(TREE)
    changed = False
    for nid, text in LINES.items():
        m = re.search(r"Node ID=" + re.escape(nid) + r"\r\nText=([^\r\n]*)\r\n", t)
        assert m, nid
        if m.group(1) == text:
            continue
        t = t[:m.start(1)] + text + t[m.end(1):]
        changed = True
    if changed:
        assert t.count(CR) == t.count(chr(10))
        (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
        register([TREE])
    print("davinci relican voice:", [TREE] if changed else [])


if __name__ == "__main__":
    main()
