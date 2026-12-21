"""The Bonecaller is called the Deadcaller.

Asked after the 0.99.68 crypt work: "I want to change the name of the bonecaller to the deadcaller".

Only what the player reads changes: dialogue and end-slide lines (`Text=`), on-screen prints (`Text to print=`), the
effect names on the character sheet (`Modifier Description=`) and the names shown over the creatures (`User Assigned
Name=`), and a dialogue tree's own `Name=`, which the dialog box prints over the speaker (`Bonecaller`, `Herald of
the Bonecaller`; scripts open a tree by its file path, never by this). File, entity, flag, attribute and node names
keep "Bonecaller": saves and the other builders find things by them. No line is voiced, so no recording disagrees.

Run last. Tree, print and effect text reach every save; a creature's shown name reaches only one spawned after the
install (the lich spawns when the player enters the Doomed Plateau). A rerun is a no-op.

    python tools/build_deadcaller_name_068.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lhbuild

FIELDS = ("Text", "Text to print", "Modifier Description", "User Assigned Name")
LINE = re.compile(r"(?m)^([\t ]*(?:" + "|".join(re.escape(f) for f in FIELDS) + r")=)([^\r\n]*Bonecaller[^\r\n]*)(?=\r?$)")


def main():
    total = 0
    for p in sorted((lhbuild.FX).rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".zax", ".dialogtree", ".can"):
            continue
        b = p.read_bytes()
        if b"Bonecaller" not in b:
            continue
        t = b.decode("latin-1")
        n = 0

        def swap(m):
            nonlocal n
            n += m.group(2).count("Bonecaller")
            return m.group(1) + m.group(2).replace("Bonecaller", "Deadcaller")

        u = LINE.sub(swap, t)
        head = "CDialogTree\r\n{\r\nName="
        if p.suffix.lower() == ".dialogtree" and u.startswith(head):
            k = u.index("\r\n", len(head))
            n += u[len(head):k].count("Bonecaller")
            u = head + u[len(head):k].replace("Bonecaller", "Deadcaller") + u[k:]
        if n:
            assert u.count("\r\n") == t.count("\r\n") and len(u) == len(t)
            p.write_bytes(u.encode("latin-1"))
            print(f"  {n:3d}  {p.relative_to(lhbuild.FX)}")
            total += n
    print("deadcaller:", total, "names changed")


if __name__ == "__main__":
    main()
