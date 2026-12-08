"""The Bonecaller and its herald, rewritten in one voice (after the 0.99.60 playtest).

Asked: "the bonecaller's dialog and our responses are bad. We also are missing icons for the skill checks. Think more
about how a lich would speak and use less run ons and stage directions." Then: "it is too passive ... he wants to be in
charge", and "let's use a combo of larloch and vecna": courteous, unhurried and brief; it speaks in certainties, hints at
more than it says, and never explains itself. Mortals are weather to it. The herald speaks for it in the same register.

  * **Every line rewritten**, no stage directions, no run-ons. Node IDs, replies, gates and actions are unchanged, so
    nothing that opens or answers these nodes changes. Three player replies are reworded to match.
  * **Skill checks get their icons.** Speech checks take the `Speach Skill Icon`, as vanilla's do. The game has no
    magic-skill icon (its six reply icons are Speech, Barter, Attribute, Quest, Fight and Exit), so the General Divine
    Skills checks take the `Attribute Icon`.

A tree change: every save. A rerun is a no-op.

    python tools/build_bonecaller_voice.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import CR
from build_shrine_repairs import register

sys.path.insert(0, str(lhbuild.MODTOOLS))
import dialogtree_format as dt

TREE = "Resources/Levels/4 Crypt/Dialog/The Crypt Captains.DialogTree"

LINES = {
    "1 the bonecaller": "A living guest. How rare. The knights have not killed you, and I have not troubled to. Speak. I have time. "
                        "You do not.",
    "5 the answer": "The Bonecaller. Everything that falls on this hill rises for me. The knights cut it down. I raise it again. "
                    "They grow old. I do not.",
    "10 bound": "You see the chain. Few have. A hand long since dust set me on the spear behind that door. Its order still pulls. "
                "That is an insult, and I keep a long account of insults.",
    "15 the offer": "My terms, then. Open the knights' door. My dead will part for you while you walk this hill. Refuse, and you "
                    "will walk it among them.",
    "16 then go": "As you wish. I will not hold them back again.",
    "20 stands down": "Gone. After two centuries. No hand commands me now. The knights first. The rest of this hill after, and "
                      "then whatever lies beneath it.",
    "21 the bargain": "Owe? I owe nothing to a thing that will be dust in fifty years. But open the door, and the spear is mine, "
                      "and you may leave this hill alive. Consider it a courtesy.",
    "25 the new hand": "One of the craft. Lead, then. My dead follow strength. When yours fails, they will return to me. So will you.",
    "26 keep it": "Keep. One word, and two centuries change. The spear stays where it lies. The knights may guard their door. "
                  "The hill is mine.",
    "27 the church": "A church court. The last thing they judged on this hill still burns in the keep. Serve your writ, then. "
                     "You may burn beside her.",
    "120 the bonecaller calls": "You. Breathing one. Come here. I have an offer, and I will not make it twice.",
    # the herald
    "200 the herald": "My master would speak with you. He waits close by, behind his dead. Come and hear him, and no dead hand "
                      "will touch you until you have.",
    "201 the herald steps aside": "Walk, then. They will not touch you. Do not touch them.",
    "202 the herald turns": "Then you will meet him another way.",
    "203 the herald at the door": "The knights have spoken. Now my master. He waits a short walk from this door, behind his dead, "
                                  "away from the knights' line. Come, and no dead hand will touch you until you have heard him.",
    "204 the herald at the side crypt": "My master would speak with you. He waits back toward the door you came down by, behind "
                                        "his dead. Come, and no dead hand will touch you until you have heard him.",
    "205 the herald past the line": "You have walked far past him. My master waits at the far end of this hill, near the door you "
                                    "came down by, behind his dead. Go back past the knights. No dead hand will touch you until "
                                    "you have heard him.",
    "210 the debt": "My master kept his word. Not one of his dead lifted a hand to you on that hill. Now the spear.",
    "211 he can wait": "He has waited two centuries. He can wait for you. He will always know where you are.",
    "212 a thing that breaks its word": "Then you break your word. My master does not forget. Carry it out, if you can.",
}
REPLIES = {  # (node, old reply) -> new reply
    ("10 bound", "Then hear a new order, from the only mouth still here to give one: stop."):
        "The hand is gone. Its order died with it. Take your will back.",
    ("10 bound", "It is a knot, not a chain. Hold still and I will take it off you."):
        "It is a knot, not a chain. Hold still and I will cut it.",
    ("20 stands down", "Fight well."): "Then go to war.",
    ("1 the bonecaller", "Something rides behind my eyes. It says you are not free either."):
        "Something rides behind my eyes. It says you are bound too.",
    ("1 the bonecaller", "I have read the bindings on lesser things than you. Yours is still knotted."):
        "I have unpicked bindings on lesser dead. Yours is still knotted.",
    ("1 the bonecaller", "Two hundred years of the same order. Who gave it, and are they still alive to lift it?"):
        "Who gave your order? Do they still live to lift it?",
    ("1 the bonecaller", "You said something that is not a sword. Name it."): "You want something. Say it.",
    ("1 the bonecaller", "I raise the dead too. I will not owe you. You will follow me."): "I raise the dead too. You will follow me.",
    ("5 the answer", "Then why keep doing it?"): "Why keep doing it?",
    ("10 bound", "Keep your orders. I will open the keep for you, and you will owe me the spear."):
        "Keep your order. I will open the door, and you will owe me.",
    ("10 bound", "Your order was to take the spear. I am changing one word in it: keep."):
        "Your order says take the spear. Change one word. Keep.",
    ("10 bound", "Then you die with it on."): "Then you die with it.",
    ("15 the offer", "Keep your orders, then. I will open the keep for you, and you will owe me the spear."):
        "Keep your order, then. I will open the door, and you will owe me.",
    ("15 the offer", "There may be another way. Let me look at what binds you."):
        "There may be another way. Let me see what binds you.",
}
for s in list(LINES.values()) + list(REPLIES.values()):
    assert "<" not in s and "--" not in s and chr(8212) not in s, s


def icon_for(req):
    if "moreequal" in req and "Speech" in req:
        return "Speach Skill Icon"
    if "Divine Skills" in req and "moreequal" in req:
        return "Attribute Icon"
    return None


def main():
    t = lhbuild.read(TREE)
    tree = dt.parse(t)
    if tree.node_by_id("1 the bonecaller").text == LINES["1 the bonecaller"]:
        print("0 change(s)")
        return
    for nid, line in LINES.items():
        n = tree.node_by_id(nid)
        assert n is not None, nid
        n.text = line
    for (nid, old), new in REPLIES.items():
        hit = [r for r in tree.node_by_id(nid).replies if r.text == old]
        assert len(hit) == 1, (nid, old)
        hit[0].text = new
    icons = 0
    for n in tree.nodes:
        if n.node_id not in LINES:
            continue
        for r in reversed(n.replies):
            want = icon_for(r.requirement)
            if not want:
                continue
            assert not r.icon, (n.node_id, r.text, r.icon)
            # before Is Default Reply and the blank lines that close the reply
            k = r.end
            while k > r.start and (n.entries[k - 1].key is None or n.entries[k - 1].key == "Is Default Reply"):
                k -= 1
            n.entries.insert(k, dt.Entry("Icon", want))
            icons += 1
    assert icons == 5, icons
    text = tree.to_text()
    assert dt.parse(text).to_text() == text and text.count("\n") == text.count(CR)
    (lhbuild.FX / TREE).write_bytes(text.encode("latin-1"))
    register([TREE])
    print("  %d lines, %d replies, %d icons" % (len(LINES), len(REPLIES), icons))
    print("1 change(s)")


if __name__ == "__main__":
    main()
