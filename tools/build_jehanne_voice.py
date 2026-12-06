"""Jehanne speaks as herself, the Horde does not send you for the Lance, and Relican's apprentice can say who sent them.

Reported in play: "the Jehanne dialog Fixt added is run on sentences that don't fit her character well". 0.16.0's tier 7
(nodes 43 to 55) and the later crypt work (200, 201, 700 to 711) gave her twenty lines in a wry, modern, long-sentence
register. Vanilla's Jehanne is plain, devout and certain: short declarations and commands, "monster" and "abomination",
the Divine Council, God and France. Some of the added lines also broke vanilla: she called herself "a corpse holding a
door" and spoke the name "Pious Child" to a stranger, though vanilla's 140 makes that name the proof that the player has
spoken to her Council, and she recalled the lamp in detail, though vanilla's 170 has her never seeing the creature. And
nine of them carried stage directions. Each is rewritten in her vanilla register, to lead into the replies it already
has; only the `Text=` lines change.

Two player replies change with them:

* **The Horde.** "I ride with the Horde of the Khan, and they sent me for the Lance" -- the Khan sends nobody for a
  relic. It now ends "but the Lance is my own business", at all three openings.
* **Relican.** Wielder rank is Relican's faction, and his Dark Wielders are those who finished his initiation and hold
  the Necromancer title (his "we must take these relics" is gated on it, and the crypt work already splits the Wielder
  on the title). Vanilla's "I have been charged to retrieve the Bleeding Lance before evil can claim it" is the plain
  Wielder's, and a lie from his apprentice, so it now needs Wielder without the title, and a Dark Wielder gets "I come
  for Lord Relican. The Lance belongs to the Dark Wielders now." Both lead to vanilla's 20, whose race lines ("You are a
  servant of the necromancers, an abomination") already fit him.

Run after build_crypt_front.py, build_crypt_factions.py and build_joan_council_gate.py. A tree: every save. A rerun is a
no-op.

    python tools/build_jehanne_voice.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from build_shrine_repairs import register

TREE = "Resources/Levels/4 Crypt/Dialog/JoanofArc.DialogTree"
CR = "\r\n"

TEXT = {
    "43 the successor": "A Templar? Then the order still stands, and still sends its knights where they are needed. I cannot give you "
                        "the Lance, brother. The Council has not permitted it. But I will not call you a liar again. Tell me, what has "
                        "become of the order?",
    "44 what we became": "Orders change, and men do not always change with them. These knights were told to hold the relic, and they "
                         "hold it still. Whether that is faith or folly, God will judge. Until He does, we keep our watch.",
    "45 jurisdiction": "The Church's court judged me once, at Rouen. I do not fear your writ, Inquisitor. Judge me if you must. The "
                       "necromancers' dead are still below us, and they care nothing for your court or mine.",
    "46 the same enemy": "Then for once the Church and the Council want the same thing: the Lance kept from the necromancers. Speak to "
                         "my Council, if they will hear you. They may tell you what I cannot.",
    "47 the lamp": "A Saracen, with a lamp. Yes. He swore its magic would keep the relic safe, and I trusted him. Of what came after, I "
                   "remember only the dead. If you know more of that night, speak plainly.",
    "48 undo it": "Then find the lamp. It lies somewhere below us, and the Council fears the thing inside it still waits. Choose your "
                  "words with more care than he did. Speak to my Council first. They saw what I did not.",
    "49 the binder": "A contract? If you speak true, then someone bargained with my knights' souls, and bargained badly. That is worse "
                     "than any curse. If you know such craft, binder, then use it, and quickly.",
    "50 she was right": "At last, a monster that does not lie about what it is. The Council warned me of you. Know this, necromancer: I "
                        "will watch every step you take here, and if you raise one of my knights, I will strike you down myself.",
    "51 not your knights": "Perhaps not. But you came for the Lance, as they all do, and you will find it guarded. Still, you have told "
                           "me one truth, which is more than most. Speak to my Council, if they will hear you.",
    "52 the khan": "The Horde? I commanded the armies of France, and I have never heard of your Khan. You serve no church and no king I "
                   "know, and still you come for the relic I guard. Then there is nothing for us to speak of, stranger.",
    "53 nothing to weigh": "Names matter little here. I am Jehanne, and I hold this door for God. Keep whatever honours your Khan gave "
                           "you. They will not help you in the galleries below. Speak to my Council.",
    "200 have lance": "The Lance, safe in your hands. Then my watch is ended. Guard it well, crusader. Trust it to no wall and to no "
                      "stranger's magic. That is how it was nearly lost.",
    "201 what now": "I will hold this place until God releases us. If you seek the thing in the lamp, take care. It hears every word and "
                    "grants exactly what is asked. Say little, and say it plainly.",
    "54 the same armour": "Then you know that men look at the armour before they look at the one inside it. They called me witch for it. "
                          "Let them talk. Wear yours proudly in the galleries below, and God keep you.",
    "55 the charge": "Heresy, they said, and the wearing of men's clothes. The truth is that I won battles men had lost. It does not "
                     "matter now. The necromancers' dead are below us. Go down and fight them, and we will both have served God.",
    "700 the oath": "Stand back! You reek of the necromancer. For years beyond counting it has sent the dead against my knights, and "
                    "you have sworn yourself to it. Leave this place, or draw your sword.",
    "701 then go": "Then go. If I see you within my lines again, I will not speak first.",
    "702 the cross": "You wear the cross, and you sold it to the dead. Draw!",
    "710 the quiet": "The dead have stopped. They stand where they stood and do nothing, and my knights do not know what to do. Was this "
                     "your doing?",
    "711 what do you want": "Then you are stranger than the dead, and more useful. No one has climbed this hill wanting anything but the "
                            "Lance. What do you want of me?",
}
for _t in TEXT.values():
    assert "<" not in _t and "--" not in _t and chr(8212) not in _t, _t

HORDE_OLD = "Reply Text=I claim nothing for a church. I ride with the Horde of the Khan, and they sent me for the Lance." + CR
HORDE_NEW = "Reply Text=I claim nothing for a church. I ride with the Horde of the Khan, but the Lance is my own business." + CR

WIELDER_OLD = ("Requirement=Wielder IS" + CR + "Reply Text=I have been charged to retrieve the Bleeding Lance before evil can claim it." + CR +
               "Go to node ID=20 demand lance" + CR + "Action work in progress=(is wielder)" + CR)


def wielder_req(necromancer):
    perk = ("CHasPerkExpression" + CR + "{" + CR + "Perks To Check For=Array" + CR + "{" + CR + "Item Count=1" + CR +
            "Perk To Check For=Perks/!Event Title Perks/Necromancer" + CR + "}" + CR + "}" + CR)
    if not necromancer:
        perk = "CExpressionNot" + CR + "{" + CR + "Operand1=" + perk + "}" + CR
    return ("Requirement=!None" + CR + "Custom Requirement=CAND" + CR + "{" + CR + "Operand1=CUseCannedExpressionExpression" + CR +
            "{" + CR + "Canned Expression=Dialog/Requirements/Faction/Wielder IS" + CR + "}" + CR + "Operator=" + CR +
            "Operand2=" + perk + "}" + CR)


WIELDER_NEW = (wielder_req(False) + "Reply Text=I have been charged to retrieve the Bleeding Lance before evil can claim it." + CR +
               "Go to node ID=20 demand lance" + CR + "Action work in progress=(is wielder)" + CR + CR +
               wielder_req(True) + "Reply Text=I come for Lord Relican. The Lance belongs to the Dark Wielders now." + CR +
               "Go to node ID=20 demand lance" + CR)


def main():
    t = lhbuild.read(TREE)
    if "I come for Lord Relican." in t:
        print("jehanne voice: already built")
        return
    assert t.count("\n") == t.count(CR)
    for nid, text in TEXT.items():
        pat = re.compile(r"(Node ID=" + re.escape(nid) + r"\r\nText=)[^\r\n]*")
        assert len(pat.findall(t)) == 1, nid
        t = pat.sub(lambda m: m.group(1) + text, t)
    assert t.count(HORDE_OLD) == 3, t.count(HORDE_OLD)
    t = t.replace(HORDE_OLD, HORDE_NEW)
    assert t.count(WIELDER_OLD) == 3, t.count(WIELDER_OLD)
    t = t.replace(WIELDER_OLD, WIELDER_NEW)
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / TREE).write_bytes(t.encode("latin-1"))
    register([TREE])
    print("jehanne voice: %d lines, the Horde reply x3, the Wielder split x3" % len(TEXT))


if __name__ == "__main__":
    main()
