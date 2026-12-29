"""A way out of the Deadcaller's conversation that is not a boss fight. Found in the crypt review.

Node 1's only plain exit was "I have nothing to say to the dead." (the Fight icon, the boss fight); the peaceful one, the
offer's "No.", is hidden from an Inquisitor. Node 10 ("You see the chain...") had one ungated reply, "Then you die with
it." (the fight), and the ungated "Because you were told to." and "There may be another way." led there, so asking about
the chain without Speech 110 or Divine 80 ended in combat.

Each node gets a leave reply, made the default: "<Leave him to his hill.>" in node 1, "Then keep your chain." in node 10.
Neither does anything else. Leaving is not answering him, so the truce still lapses at the knights' line ("You walked past
him without a word...") as it always has for a player who never spoke; clicking him again reopens the opening.

Edits the old tree, then re-splits, so it reaches every save. Run after build_turned_struck_072.py; then
build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_forced_fight_fixes_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

FIGHT_TAIL = ("Action=CGoToCombatAction" + CR + "{" + CR + "Enemy Name=$Trigger" + CR + "}" + CR + "}" + CR + "}" + CR +
              "Icon=Fight Icon" + CR + "Is Default Reply=1" + CR)
EXITS = [("1 the bonecaller", "I have nothing to say to the dead.", "<Leave him to his hill.>"),
         ("10 bound", "Then you die with it.", "Then keep your chain.")]


def build_tree():
    t = lhbuild.read(tr.TREE)
    n = 0
    for nid, fight, leave in EXITS:
        a, e = tr.span(t, nid)
        blk = t[a:e]
        if "Reply Text=" + leave + CR in blk:
            continue
        k = blk.index("Reply Text=" + fight + CR)
        f = blk.index(FIGHT_TAIL, k)
        assert blk.count("Is Default Reply=1" + CR) == 1, nid
        new_tail = FIGHT_TAIL[:-len("Is Default Reply=1" + CR)]
        leave_reply = CR + "Requirement=!None" + CR + "Reply Text=" + leave + CR + "Go to node ID=" + CR + "Is Default Reply=1" + CR
        blk = blk[:f] + new_tail + leave_reply + blk[f + len(FIGHT_TAIL):]
        t = t[:a] + blk + t[e:]
        n += 1
    if n:
        assert t.count("\n") == t.count(CR)
        (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return n


def main():
    n = build_tree()
    print("exits added:", n)
    if n:
        print("re-split:", bc.build_split(), "trees")
    print("now rerun build_deadcaller_name_068.py")


if __name__ == "__main__":
    main()
