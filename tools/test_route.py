"""The 1.0 test route: every QA case that still needs a human, in the order a new game reaches it.

Reads docs/test-route/rows.json (from tools/qa_rows.py) and the seven classified-N.json files, which judged each case
against the release history: kept, superseded by a later release, a duplicate, automated, a probe, or not a test.
Writes docs/test-route/route.json and docs/test-route/route-1.0.md.

    python tools/test_route.py
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "docs" / "test-route"
ORDER = ["1 Barcelona", "Sewers", "Wilderness", "2 Montserrat", "3 Montaillou", "4 Crypt", "5 Nostradamus",
         "6 Barcelona Attack", "7 English Shrine", "8 Alamut", "Ending", "Anywhere"]
OLD_SAVE = re.compile(r"(?i)old save|older save|existing save|save (that|which|from) (pre|before)|before (this release|install)|"
                      r"pre-0\.|on an older|a 0\.\d+\.\d+ save|needs a save from|cannot (pass|be run) on a new game|not on a new game")


PLACES = [("Siege", "6 Barcelona Attack"), ("Temple Initiate", "7 English Shrine"), ("Stone Chamber", "7 English Shrine"),
          ("Antechamber", "7 English Shrine"), ("Exalted", "7 English Shrine"), ("Secret Chamber", "7 English Shrine"),
          ("Inner Sanctum", "7 English Shrine"), ("Alamut", "8 Alamut"), ("Desert Sprawl", "8 Alamut"), ("Final Encounter", "8 Alamut"),
          ("Slave Pits", "1 Barcelona"), ("Montserrat", "2 Montserrat"), ("Grove", "2 Montserrat"), ("Hamlet", "3 Montaillou")]
LOG_NAME = ("Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name "
            "(a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.")


def notes(r):
    """Corrections the 1.0 sweep found in a case's own expected result."""
    if r["section"].startswith("0.30.1") and r["id"].startswith("DN") and int(re.sub(r"\D", "", r["id"]) or 0) >= 5:
        r["note"] = (r.get("note", "") + " " + LOG_NAME).strip()


def version(section):
    m = re.match(r"(\d+)\.(\d+)\.(\d+)", section)
    return tuple(int(x) for x in m.groups()) if m else None


def load():
    # keyed by (section, id, nth), not by line: a new section in qa.md moves every line below it
    rows, nth = {}, collections.Counter()
    for r in json.loads((D / "rows.json").read_text(encoding="utf8")):
        k = (r["section"], r["id"])
        rows[k + (nth[k],)] = r
        nth[k] += 1
    out, seen = [], set()
    for n in range(1, 8):
        for c in json.loads((D / f"classified-{n}.json").read_text(encoding="utf8")):
            key = (c["section"], c["id"], c["nth"])
            if key not in rows:
                continue
            r = dict(rows[key])
            r.update({k: v for k, v in c.items() if k not in ("line", "section", "id", "nth")})
            out.append(r)
            seen.add(key)
    # cases added to qa.md after the classification: kept, and placed by the place they name
    for line, r in rows.items():
        if line in seen:
            continue
        r = dict(r)
        where = r.get("where", "") + " " + r.get("section", "")
        act = next((a for k, a in PLACES if k.lower() in where.lower()), "Anywhere")
        r.update({"status": "keep", "act": act, "map": "", "by": "", "check": "eye", "savecheck": "", "note": "added after the 1.0 classification"})
        out.append(r)
    walked(out)
    return out


def walked(rows):
    """tools/qa_walk.py's results: a row whose whole check passed is `walked` (proved from the files, not seen in the
    game); a pass with a `then:` part stays for a person, noted; a failing walk stays, with the failure as its note."""
    f = D / "walked.json"
    if not f.exists():
        return
    # a row may have several checks (one per tree it touches): it is walked only if every one passes
    res = {}
    for w in json.loads(f.read_text(encoding="utf8")):
        if "section" not in w:
            continue
        k = (w["section"], w["id"])
        if k not in res:
            res[k] = dict(w)
        else:
            r0 = res[k]
            r0["partial"] = r0.get("partial") or w.get("partial")
            if w["result"] != "pass" and r0["result"] == "pass":
                r0["result"], r0["detail"] = w["result"], w["detail"]
    for r in rows:
        w = res.get((r["section"], r["id"]))
        if not w or r["status"] != "keep":
            continue
        if w["result"] == "pass" and not w.get("partial"):
            r["status"] = "walked"
        elif w["result"] == "pass":
            r["note"] = (r.get("note", "") + " The dialogue part is walked (tools/qa_walk.py); check the rest.").strip()
        else:
            r["note"] = (r.get("note", "") + " WALK FAILS: " + w["detail"]).strip()


def text(r):
    """The case's own words, whatever its table called the columns."""
    skip = {"id", "section", "line", "act", "map", "status", "by", "check", "savecheck", "note", "group"}
    return " | ".join(f"{k}: {v}" for k, v in r.items() if k not in skip and v and v != '"')


def main():
    rows = load()
    status = collections.Counter(r["status"] for r in rows)
    keep = [r for r in rows if r["status"] == "keep"]
    for r in keep:
        notes(r)
        v = version(r["section"])
        r["new"] = bool(v and v >= (0, 99, 0))
        r["old_save"] = bool(OLD_SAVE.search(r.get("note", "") + " " + text(r)))
    play = [r for r in keep if not r["old_save"]]
    old = [r for r in keep if r["old_save"]]
    by_act = collections.OrderedDict((a, []) for a in ORDER)
    for r in play:
        by_act.setdefault(r["act"] if r["act"] in by_act else "Anywhere", []).append(r)
    for a in by_act:
        by_act[a].sort(key=lambda r: (r.get("map") or "~", r["line"]))
    json.dump({"status": status, "acts": by_act, "old_save": old}, open(D / "route.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)

    check = collections.Counter(r.get("check", "") for r in play)
    lines = ["# The 1.0 test route", "",
             f"Built by `tools/test_route.py` from all {len(rows)} cases in `docs/qa.md`. {status['keep']} still need checking;",
             f"{status['superseded']} were replaced by later releases, {status['duplicate']} are duplicates, {status['automated']} are automated,",
             f"{status['probe']} were deploy-only probes, {status['not-a-test']} are not tests, and {status['walked']} are walked:",
             "proved from the dialogue files by `tools/qa_walk.py`, not seen in the game.", "",
             f"Of the {len(play)} that a new game can reach, {check['eye']} need your eyes, {check['both']} need your eyes plus a save, and",
             f"{check['save']} are read from a save alone. **NEW** marks 0.99.x work, which has never been played. {len(old)} cases can only",
             "pass on a save from before their release, so they are listed at the end and are not part of a new-game run.", ""]
    for a, rs in by_act.items():
        if not rs:
            continue
        lines += [f"## {a} ({len(rs)})", ""]
        last = None
        for r in rs:
            m = r.get("map") or "anywhere in the act"
            if m != last:
                lines += ["", f"**{m}**", ""]
                last = m
            tag = " **NEW**" if r["new"] else ""
            how = {"save": " [save]", "both": " [eyes + save]"}.get(r.get("check"), "")
            lines.append(f"- [ ] `{r['id']}` (qa.md:{r['line']}){tag}{how} {text(r)}" + (f" -- *{r['note']}*" if r.get("note") else ""))
        lines.append("")
    lines += ["## Old saves only, not part of the new-game run", ""] + [f"- `{r['id']}` (qa.md:{r['line']}) {text(r)}" for r in old]
    (D / "route-1.0.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print(dict(status))
    print("new-game run:", len(play), dict(check), "| old-save only:", len(old), "| NEW:", sum(r["new"] for r in play))
    print({a: len(rs) for a, rs in by_act.items()})


if __name__ == "__main__":
    main()
