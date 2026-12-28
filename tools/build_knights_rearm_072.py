"""Every knight near Jehanne answers the alarm, and the Sergeant yields to a deed. Found in play, 0.99.71.

**The knights.** `All Knights near Joan pissed at player` turns every knight group on the Plateau on you, by name, once,
and activates the flag `knights are frickin pissed at player`. In vanilla it could fire only from Jehanne's conversation,
when every knight near her had already spawned. 0.99.68's door challenge ("Then I draw." -> "To arms!") fires it at the
arrival door, before Jehanne, her knights or her intro scene exist. When they spawn, only the `Knight Joan` group reads
the flag; the six `Knight fight with Joan` and the two `Knight Joan Forward` come out calm, clicking one gives a knight's
balloon, and they cannot be attacked, so the line can never break. Jehanne's intro scene (`MASTER NIS top/bottom`,
`Enemies attacking Joan die`) then sets `Knight fight with Joan` back to fighting the dead anyway, and so would the
truce ending or breaking.

The fix is one canned script, `Fixt Knights Take Up Arms`: if the flag is on, the alarm's own block for those two groups,
copied verbatim (Enemy, targets Player and Player Friend, the fight click with its corpse click, go to combat). It runs:
* from `Fixt Crypt Tide Report`, which every tide change already calls (a knight group wiped, Jehanne's fall, a captain
  bound or killed). A can is read from data.dat when used, so this reaches a save already on the Plateau;
* one second after each of those two groups spawns;
* after every script that resets their targets: Jehanne's intro scene and the truce's end and break. `Fixt the hill goes
  quiet` is left alone: it runs when the line is broken, and quiet is its point.

**The Sergeant.** `401 the sergeant yields` followed the Charisma or Speech reply with "Two hundred years, and nobody ever
put it to me like that", making a sentence the reason, when the gate (tide -5) exists so a deed comes first. It now names
the deed: every fall of the tide prints "The knights' line is giving ground.", whichever deed caused it, so the line holds
in every state that can show it.

Map changes reach a Plateau not yet entered; the can and the tree reach every save. Run after build_new_hand_072.py
and before build_deadcaller_name_068.py. A rerun is a no-op.

    python tools/build_knights_rearm_072.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lhbuild
from lhbuild import CR, B, exists, delay, balanced
from build_shrine_druids import parts
from build_shrine_repairs import register
import build_crypt_bonecaller_068 as bc
import build_captain_trials_069 as tr

MAP = "Levels/4 Crypt/7 Doomed Plateau.zax"
CANS = "Resources/Common Objects and Scripts/"
REF = "Common Objects and Scripts/Fixt Knights Take Up Arms"
CAN = "Resources/" + REF + ".can"
REPORT = CANS + "Fixt Crypt Tide Report.can"
ALARM = "All Knights near Joan pissed at player"
FLAG = "knights are frickin pissed at player"
MISSED = ["Knight fight with Joan", "Knight Joan Forward"]
NOT_RESET = {ALARM, "Fixt the hill goes quiet"}
USE = ("CUseCannedActionAction", [("Canned Object", REF)])
USE_LINE = "Use=Shared Global Instance" + CR  # every vanilla canned script carries it
YIELD_OLD = "Text=Two hundred years, and nobody ever put it to me like that. Say what I am to be."
YIELD_NEW = "Text=The line has given ground since you swore. I felt it. Two hundred years, and it never has. Say what I am to be."


def flat(block):
    return "".join(l.lstrip("\t") + CR for l in block.split(CR) if l.strip())


def name_of(x):
    m = re.search(r"(?m)^\t\t\tName=([^\r\n]*)", x)
    return m.group(1) if m else ""


def actions_after(x, start, n):
    """n sibling `Action=` blocks from `start`, verbatim and flattened."""
    out, k = [], start
    for _ in range(n):
        assert x[k:].startswith("Action=C"), x[k:k + 60]
        e = balanced(x, k)
        out.append(flat(x[k:e]))
        k = x.index("Action=", e)
    return out


def alarm_block(z, name):
    x = [p for p in parts(z) if name_of(p) == ALARM]
    assert len(x) == 1
    x = x[0]
    m = re.search(r"Action=CAddCategoryAction\r\n\t*\{\r\n\t*Target Name=" + re.escape(name) + r"\r\n", x)
    acts = actions_after(x, m.start(), 5)
    kinds = [re.match(r"Action=(\w+)", a).group(1) for a in acts]
    assert kinds == ["CAddCategoryAction", "CSetTargetTypeAction", "CRemoveAIAction", "CAddAIAction", "CGoToCombatAction"], kinds
    assert all(name in a for a in acts) and "Valid Targets=Player,Player Friend" + CR in acts[1]
    return acts


def build_can(z):
    if (lhbuild.FX / CAN).exists():
        return 0
    acts = [a for nm in MISSED for a in alarm_block(z, nm)]
    then = "CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=" + str(len(acts)) + CR + \
           "".join(acts) + "}" + CR + "}" + CR
    text = ("CCannedObject" + CR + "{" + CR + "Object=CIfAction" + CR + "{" + CR + "If=" + B(*exists(FLAG)) + "Then=" + then +
            "Else=" + CR + "Return failure if the If failes=0" + CR + "}" + CR + USE_LINE + "}" + CR)
    lhbuild.write_map(CAN, text)
    register([CAN])
    return 1


def build_report():
    t = lhbuild.read(REPORT)
    if REF in t:
        return 0
    m = re.match(r"CCannedObject\r\n\{\r\n\tObject=", t)
    assert m and t.endswith("\t" + USE_LINE + "}" + CR)
    old = flat(t[m.end():-len("\t" + USE_LINE + "}" + CR)])
    text = ("CCannedObject" + CR + "{" + CR + "Object=CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR +
            "Item Count=2" + CR + "Action=" + old + "Action=" + B(*USE) + "}" + CR + "}" + CR + USE_LINE + "}" + CR)
    lhbuild.write_map(REPORT, text)
    return 1


def build_map():
    z = lhbuild.read(MAP)
    if REF in z:
        return 0
    new = z
    # 1. each spawn of the missed groups re-arms a second later, once the whole group is out
    spawned = 0
    for nm in MISSED:
        for m in reversed(list(re.finditer(r"New Name=" + re.escape(nm) + r"\r\n", new))):
            a = new.index("After Action=CMultipleActionsAction", m.end())
            c = re.compile(r"Item Count=(\d+)\r\n").search(new, a)
            assert c.start() - a < 120
            new = new[:c.start()] + "Item Count=" + str(int(c.group(1)) + 1) + CR + "Action=" + B(*delay(1, USE)) + new[c.end():]
            spawned += 1
    assert spawned == 8, spawned
    # 2. every later reset of their targets is followed by the re-arm
    out, wrapped = [], []
    for p in parts(new):
        n = name_of(p)
        if n not in NOT_RESET:
            for m in reversed(list(re.finditer(r"(\w[\w ]*)=CSetTargetTypeAction\r\n\t*\{\r\n\t*Entity Name=(" +
                                               "|".join(map(re.escape, MISSED)) + r")\r\n", p))):
                k = m.start(0) + len(m.group(1)) + 1
                e = balanced(p, k)
                e = p.index(CR, e) + len(CR)
                both = ("CMultipleActionsAction" + CR + "{" + CR + "Action=Array" + CR + "{" + CR + "Item Count=2" + CR +
                        "Action=" + flat(p[k:e]) + "Action=" + B(*USE) + "}" + CR + "}" + CR)
                p = p[:k] + both + p[e:]
                wrapped.append(n)
        out.append(p)
    for p_old, p_new in zip(parts(new), out):
        if p_old != p_new:
            new = new.replace(p_old, p_new, 1)
    print("  re-arm after:", sorted(set(wrapped)), len(wrapped))
    assert {"MASTER NIS top", "MASTER NIS bottom", "Fixt truce ends", "Fixt truce breaks"} <= set(wrapped), wrapped
    lhbuild.write_map(MAP, new)
    return 1


def build_tree():
    t = lhbuild.read(tr.TREE)
    if CR + YIELD_NEW + CR in t:
        return 0
    assert t.count(CR + YIELD_OLD + CR) == 1
    t = t.replace(CR + YIELD_OLD + CR, CR + YIELD_NEW + CR)
    assert t.count("\n") == t.count(CR)
    (lhbuild.FX / tr.TREE).write_bytes(t.encode("latin-1"))
    return 1


def main():
    z = lhbuild.read(MAP)
    print("can:", build_can(z), "| report:", build_report(), "| plateau:", build_map(), "| sergeant line:", end=" ")
    n = build_tree()
    print(n)
    if n:
        print("re-split:", bc.build_split(), "trees")


if __name__ == "__main__":
    main()
