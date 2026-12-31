"""The instrument's line break names the spear (bot QA, crypt review, 2026-12-30: CY24 failed).

0e6cb40 rewrote "The door is open. Your side of the Deadcaller's bargain is kept." to say the Deadcaller will come for
the spear, but that print sits in Jehanne's fall under sworn AND NOT master AND NOT instrument. Every reply that swears
(node 21, nodes 25 to 25c) also sets the instrument or the master, so no current road reaches it; it is left for saves
sworn before either existed. The instrument's own print is build_crypt_master.py's Line Broken 4 outcome, which the bot
saw in play: "The line breaks, and the dead go through the door. The Deadcaller owes you nothing." It now ends on what
node 21 promised: the door is open, and he will come for the spear.

A Plateau not yet entered. Run after build_garrison_bargain_072.py; a rerun is a no-op.

    python tools/build_bargain_print_072.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR

PLATEAU = "Levels/4 Crypt/7 Doomed Plateau.zax"
OLD = "Text to print=The line breaks, and the dead go through the door. The Deadcaller owes you nothing."
NEW = "Text to print=The line breaks, and the dead go through the door. The Deadcaller will come for the spear."


def main():
    z = lhbuild.read(PLATEAU)
    if NEW + CR in z:
        print("already done")
        return
    assert z.count(OLD + CR) == 1, "the instrument's line-break print is not where build_crypt_master.py put it"
    lhbuild.write_map(PLATEAU, z.replace(OLD + CR, NEW + CR))
    print("the instrument's line break now names the spear")


if __name__ == "__main__":
    main()
