"""A corpse on the Doomed Plateau can be absorbed again. 0.99.68.

From the 0.99.68 playtest: "I can now talk to the defeated undead and can't absorb their corpse."

At death the engine gives every corpse its own click, `GetCloseThenFightWhenDead` ("allows dead entities to still be
interactable. (for spells on the dead)"): 1,255 of 1,260 corpses in the playtest save carry it, and it is what Absorb
Spirit and the other spells on the dead aim through. The truce's broadcasts (`Fixt truce begins`, `ends`, `breaks`,
and the captains' relays) remove every specifier from everything named `Plateau Dead` and so on, then add a talk or a
fight click. A corpse keeps its spawn name, so it loses its corpse click and gets a living one. The five that broke
in the playtest died just before the herald came, which since 0.99.68 he does in a fight.

The engine cannot skip the dead in a broadcast (Ghidra: `0x41e8e0` resolves a name to every part that has it, with no
alive test, and `0x62bc00` filters on nothing here; no action renames a creature; a `CHandleMessageAI` survives death).
So the fix is at the click, the first moment the engine names the creature: every talk and fight click these scripts
add asks whether `$trigger` (the clicked one) is a `Corpse`, and if so puts the engine's corpse click back and does
nothing else. One wasted click per such corpse, then the spells work.

Scope: every `CAddAIAction` click of kind GetCloseThenTalk or GetCloseThenTriggerAndFight in the Doomed Plateau
(a save that has not entered it), and in the two crypt cans that give the captains their click (`Fixt Bonecaller Oath
Kept`, `Fixt Bonecaller Line Broken`), which reach any save. Corpses already broken in a save stay talkable: their click
is frozen in the map, and a balloon node runs no action, so neither a map nor a dialogue file can reach them.

Run after build_crypt_bonecaller_068.py (last of the crypt builders). A rerun is a no-op.

    python tools/build_crypt_corpse_click_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild
from lhbuild import B, CR, FX, multi, if_action, balanced
from build_shrine_repairs import register
from build_crypt_front import MAP
from build_crossroads_standard import forget_specifier

CANS = ["Resources/Common Objects and Scripts/Fixt Bonecaller Oath Kept.can",
        "Resources/Common Objects and Scripts/Fixt Bonecaller Line Broken.can"]
KINDS = ("GetCloseThenTalk", "GetCloseThenTriggerAndFight")
MARK = "allows dead entities to still be interactable. (for spells on the dead)"


def corpse_click():
    """The engine's own corpse click, as the save records it: the defaults, with this type, description and radius."""
    return ("CAddAIAction", [("Target Name", "$trigger"), ("AI", ("CAIInteractionSpecifier", [
        ("Marked For Deletion", "0"), ("Publisher", ""), ("Trigger Only Once", "0"), ("Was Triggered", "0"), ("Auto-Flip Switch", "1"),
        ("Trigge Must Have HP", "0"), ("Triggered By Anything", "0"), ("Triggered By Players", "1"), ("Triggered By Player Friends", "0"),
        ("Triggered By Enemies", "0"), ("Triggered By Projectiles", "0"), ("Triggered By Name", ""), ("Interaction Description", MARK),
        ("Interaction Type", "Interaction Specifiers/GetCloseThenFightWhenDead"),
        ("Action", ""),
        ("X Radius", "30"), ("Attacker Range Modifier", "0"), ("YX Ratio", "0.712766"), ("Highlight Self Time", "0"), ("Highlight Until Clicked", "0"),
        ("Is Locked", "0"), ("Allow Interact If Has Target", "1"), ("Lock Pick Adjustment", "0"), ("Inventory item to use as key", "Inventory Items/!None"),
        ("Is Bussy Talking", "0")])), ("Delay Between Adds", "0")])


IS_CORPSE = ("CCheckCategoryAction", [("Target Name", "$trigger"), ("Category to check for", "Corpse")])
RESTORE = multi([forget_specifier("$trigger"), corpse_click()])


def guard(text):
    """Wrap the Action of every added talk or fight click. Returns (text, count)."""
    out, pos, n = [], 0, 0
    for m in re.finditer(r"AI=CAIInteractionSpecifier\r\n\t*\{", text):
        if m.start() < pos:
            continue
        open_ = text.index("{", m.end())
        end = balanced(text, open_)
        block = text[m.start():end]
        kind = re.search(r"Interaction Type=Interaction Specifiers/([^\r\n]*)\r\n", block)
        if not kind or kind.group(1) not in KINDS or MARK in block:
            continue
        # the specifier's own Action field: the first line starting with Action= after its Interaction Type
        a = re.compile(r"\n(\t*)Action=").search(text, m.start() + kind.end() - 1)
        assert a and a.start() < end, "no Action in a specifier"
        v = a.end()
        line_end = text.index(CR, v)
        if text[v:line_end].strip():
            val_end = balanced(text, text.index("{", v))
            original = text[v:val_end]
        else:
            val_end, original = v, ""
        wrapped = B(*if_action(IS_CORPSE, RESTORE)).rstrip()
        # put the original in the Else slot
        assert wrapped.count("Else=") >= 1
        k = wrapped.rindex("Else=")
        wrapped = wrapped[:k] + "Else=" + original + wrapped[k + len("Else="):]
        out.append(text[pos:v])
        out.append(wrapped.lstrip())
        pos = val_end
        n += 1
    out.append(text[pos:])
    return "".join(out), n


def main():
    total = 0
    z = lhbuild.read(MAP)
    if MARK in z:
        print("0 change(s)")
        return
    z2, n = guard(z)
    assert n > 0
    lhbuild.write_map(MAP, z2)
    total += n
    print(MAP, n)
    changed = [MAP]
    for rel in CANS:
        t = lhbuild.read(rel)
        t2, n = guard(t)
        if n:
            (FX / rel).write_bytes(lhbuild.resource_format.parse_resource_text(t2).to_text().encode("latin-1"))
            changed.append(rel)
        print(rel, n)
        total += n
    register(changed)
    print(total, "click(s) guarded")


if __name__ == "__main__":
    main()
