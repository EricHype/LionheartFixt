"""No "--" in Fixt's game text.

Asked after 0.99.69: the maintainer's rule is no "--" in game text, and a sweep found 62 in 60 lines of Fixt's own text
(none in vanilla's). Each is rewritten by its job: speech cut off becomes "...", a set-off clause takes commas or its own
sentence, a list or explanation a colon, a new thought a full stop, a running clause a comma. Nostradamus's "*when*"
loses its asterisks too, which the game prints as they are.

Exact fragment replacements, so they land on whatever an earlier builder wrote; run after every other builder that
writes these files (after build_captain_trials_069.py, before or after build_deadcaller_name_068.py: they touch different
text). validate.py's double-hyphen check keeps new ones out. Text only, so every save. Rerun is a no-op.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild

D = "Resources/Levels/"
FIXES = [
    ("Resources/Factions/Goblin Champion.Faction", "a standing dare -- every warrior", "a standing dare: every warrior"),
    (D + "1 Barcelona/Dialog/Gate District/Blacksmith.DialogTree", "paid properly -- I will find", "paid properly. I will find"),
    (D + "1 Barcelona/Dialog/Gate District/Blacksmith.DialogTree", "better than anyone alive -- and he has", "better than anyone alive, and he has"),
    (D + "1 Barcelona/Dialog/Gate District/Blacksmith.DialogTree", "like a man -- and the dark", "like a man, and the dark"),
    (D + "1 Barcelona/Dialog/Gate District/Blacksmith.DialogTree", "charge you for -- you went", "charge you for. You went"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "Actually, yes -- I have", "Actually, yes. I have"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "for my tests -- thank you.", "for my tests. Thank you."),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "in the Wilderness -- I want five", "in the Wilderness. I want five"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "come back -- I am not finished", "come back. I am not finished"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "I would say this -- they are", "I would say this: they are"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "the first of it -- that is not", "the first of it. That is not"),
    (D + "1 Barcelona/Dialog/Gate District/Herbalist Dialogue.DialogTree", "I meant five -- bring me", "I meant five. Bring me"),
    (D + "1 Barcelona/Dialog/Gate District/inquistorcanned.DialogTree", "carry it badly -- openly.", "carry it badly. Openly."),
    (D + "1 Barcelona/Dialog/Gate District/saladinknightcan.DialogTree", "Salaam -- and may God", "Salaam, and may God"),
    (D + "1 Barcelona/Dialog/Temple District/Machiavelli.DialogTree", "return to me -- my enemies", "return to me. My enemies"),
    (D + "1 Barcelona/Dialog/Temple District/Machiavelli.DialogTree", "Where did you -- <He stops", "Where did you... <He stops", 2),
    (D + "2 Montserrat/Dialog/Montserrat Barks.DialogTree", "Back in your -- <He is up", "Back in your... <He is up"),
    (D + "2 Montserrat/Dialog/Sahar.DialogTree", "at one time -- and that is", "at one time, and that is"),
    (D + "3 Montaillou/Dialog/Inquisitoragent.DialogTree", "looking clever -- you are", "looking clever. You are"),
    (D + "3 Montaillou/Dialog/mayor.DialogTree", "Gone where, exactly -- home, or", "Gone where, exactly? Home, or"),
    (D + "3 Montaillou/Dialog/ToulouseIapetus.DialogTree", "as nothing else does -- that a talisman", "as nothing else does: that a talisman"),
    (D + "3 Montaillou/Dialog/ToulouseTereo.DialogTree", "feralkin, demokin -- I have heard", "feralkin, demokin. I have heard"),
    (D + "4 Crypt/Dialog/Garrison Camp.DialogTree", "if it cannot be broken -- if all you can do is come down here and count with me -- come back",
     "if it cannot be broken, if all you can do is come down here and count with me, come back"),
    (D + "4 Crypt/Dialog/JoanofArc.DialogTree", "commander -- you were there.", "commander. You were there."),
    (D + "4 Crypt/Dialog/Revenant Sergeant.DialogTree", "with its off hand -- two fingers and they wheel -- and it has",
     "with its off hand. Two fingers, and they wheel. It has"),
    (D + "4 Crypt/Dialog/The Crypt Captains.DialogTree", "with its off hand -- two fingers and they wheel -- and it has",
     "with its off hand. Two fingers, and they wheel. It has"),
    (D + "4 Crypt/Dialog/The Fronts.DialogTree", "from the galleries -- the garrison", "from the galleries. The garrison"),
    (D + "5 Nostrodomus/Dialog/hujarkgeneral.dialogtree", "On second thought -- I will help", "On second thought, I will help"),
    (D + "5 Nostrodomus/Dialog/hujarkgeneral.dialogtree", "the way we work it -- out of the ground", "the way we work it: out of the ground"),
    (D + "5 Nostrodomus/Dialog/Nostradamus.DialogTree", "which I do not have -- mine argues.", "which I do not have. Mine argues."),
    (D + "5 Nostrodomus/Dialog/Nostradamus.DialogTree", "all you have -- the *when* is bearable.", "all you have. The when is bearable."),
    (D + "6 Barcelona Attack/Dialog/Blacksmith after Siege.dialogtree", "either workshop -- they went in", "either workshop. They went in"),
    (D + "6 Barcelona Attack/Dialog/Phillipe.DialogTree", "I know the way --", "I know the way..."),
    (D + "6 Barcelona Attack/Dialog/Random Contacts in Barcelona.DialogTree",
     "If you are going up there -- if you are going anywhere near that gate -- look for",
     "If you are going up there, if you are going anywhere near that gate, look for"),
    (D + "6 Barcelona Attack/Dialog/Surrey Vendor.dialogtree", "serving the English -- the part", "serving the English. The part", 3),
    (D + "6 Barcelona Attack/Dialog/Surrey Vendor.dialogtree", "The Spanish -- no. No, guvna', I never -- I said",
     "The Spanish... no. No, guvna', I never... I said"),
    (D + "6 Barcelona Attack/Dialog/The Crossing.DialogTree", "the road west -- the only road west -- runs out",
     "the road west, the only road west, runs out"),
    (D + "7 English Shrine/Dialog/Templar Camp.DialogTree", "thank me for it -- half of this", "thank me for it. Half of this"),
    (D + "7 English Shrine/Dialog/Templar Camp.DialogTree", "in one day -- I have others.", "in one day. I have others."),
    (D + "7 English Shrine/Dialog/The Inner Sanctum.DialogTree", "for a room this size -- and the wall", "for a room this size, and the wall"),
    (D + "8 Alamut/Dialog/The Acid Wash.DialogTree", "have bows -- whatever runs", "have bows. Whatever runs"),
    (D + "8 Alamut/Dialog/The Acid Wash.DialogTree", "from this spot -- which makes", "from this spot, which makes"),
    (D + "Sewers/Dialog/Beggar Captain.DialogTree", "trolls are dead -- and it does not", "trolls are dead, and it does not"),
    (D + "Sewers/Dialog/Beggar Captain.DialogTree", "The offer stands -- I am not", "The offer stands. I am not"),
    (D + "Sewers/Dialog/Warning Troll.DialogTree", "with your dead -- thieves, and dogs", "with your dead: thieves, and dogs"),
    (D + "Wilderness/Dialog/Bernat.DialogTree", "what they say -- what they eat", "what they say: what they eat"),
    (D + "Wilderness/Dialog/Bernat.DialogTree", "has not been back -- the wolves would not come to the mouth if it had -- and I do not",
     "has not been back. The wolves would not come to the mouth if it had. And I do not"),
    (D + "Wilderness/Dialog/GoblinKhan.DialogTree", "gentle, morsel -- I raised you", "gentle, morsel. I raised you"),
    (D + "Wilderness/Dialog/GoblinVillager.DialogTree", "you are weather -- a thing", "you are weather: a thing"),
    (D + "Wilderness/Dialog/Mountain Pass Hover.DialogTree", "quarried by hand -- or by something", "quarried by hand, or by something"),
    (D + "Wilderness/Dialog/Raylark.DialogTree", "that sort of work -- and so do I", "that sort of work, and so do I"),
    (D + "Wilderness/Dialog/RogueInquisitor.DialogTree", "disturb our-- No.", "disturb our... No."),
    (D + "Wilderness/Dialog/RogueInquisitor.DialogTree", "disturb our-- hold.", "disturb our... Hold."),
    (D + "Wilderness/Dialog/ShylockeGoons.DialogTree", "Where did I put that--", "Where did I put that..."),
    (D + "Wilderness/Quests/Butu Khan's Poems.Quest.txt", "Butu Khan -- a goblin Khan", "Butu Khan, a goblin Khan"),
    ("Resources/Perks/!Event Title Perks/Goblin Chum.Perk", "not trusted -- useful.", "not trusted. Useful."),
]


def main():
    changed = {}
    for fix in FIXES:
        rel, old, new = fix[:3]
        count = fix[3] if len(fix) > 3 else 1
        t = lhbuild.read(rel)
        if old not in t:
            assert new in t, (rel, old)
            continue
        n = t.count(old)        # a line can appear in more than one node (a reply offered twice, a balloon and its node)
        if n != count:
            print("  %s: %d copies of %r" % (rel.split("/")[-1], n, old[:40]))
        t = t.replace(old, new)
        (lhbuild.FX / rel).write_bytes(t.encode("latin-1"))
        changed[rel] = changed.get(rel, 0) + n
    print("double hyphens:", sum(changed.values()), "fixed in", len(changed), "files")


if __name__ == "__main__":
    main()
