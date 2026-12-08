"""Run the QA rows that a walk of the dialogue can prove, without the game.

    python tools/qa_walk.py                 # run every check in docs/qa-walks.txt, write docs/test-route/walked.json
    python tools/qa_walk.py AM JV           # only checks whose ID starts with one of these
    python tools/qa_walk.py --show AM3      # print the walk as it goes
    python tools/qa_walk.py --file my.txt   # run another checks file; writes nothing

Each check in docs/qa-walks.txt is a row of docs/qa.md written as a short script for LionheartModTools'
dialogwalk.py. The header names the row by its section's version and its ID, because IDs repeat across sections
(there are two AM1s):

    [0.67.0 AM3]
    tree: Gate District/Jafar         any unique part of the DialogTree's path
    node: 1 Conversation Start        optional; default the tree's first node
    set: Wielder; perk:Necromancer    facts, separated by ;  (dialogwalk.py --help lists them)
    fresh                             optional: what is not given is a new character's default
    choose: Where are you from        take a reply offered here (number or any part of its text), apply its effects;
                                      choose: auto takes the first blank auto-advance reply whose gate holds
    at: 40 mission                    the current node's ID contains this
    says: what else would you like    the current node's text contains this
    offered: Do you know who          a reply containing this is shown (its gate is decided true)
    hidden: I come for Lord Relican   every reply containing this is decided hidden
    count: 6                          this many replies are shown (blank auto-advance replies draw no row, so not counted)
    goes: Goodbye -> END              the shown reply containing the left side leads to a node containing the right
                                      (END: the conversation closes)
    does: Words are wasted | relay    an effect of that reply contains the right side, and certainly happens (not
                                      only under a condition the facts leave undecided)
    lacks: I have the Sceptre | XP    no effect of that reply contains the right side, under any condition
    then: ...                       free text, ignored: what the row also asks that a walk cannot see

Steps run in order, so a check reads like the row. A check passes when every step holds; the first failing step
is reported with what the walker saw instead.

What a pass means: the files say so. It is **not** the engine seen doing it -- test_route.py lists these as
`walked`, apart from rows a person or a save has checked, and the bot's spot checks are what make the model
trustworthy. A row with a `then:` line keeps the part a walk cannot see (voice, timing, a cutscene) for a person.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _modtools  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CHECKS = ROOT / "docs" / "qa-walks.txt"
OUT = ROOT / "docs" / "test-route" / "walked.json"
ROWS = ROOT / "docs" / "test-route" / "rows.json"


def parse(text):
    checks, cur = [], None
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[(\d+\.\d+\.\d+)\s+(\S+)\]", line)
        if m:
            cur = {"version": m.group(1), "id": m.group(2), "line": n, "steps": []}
            checks.append(cur)
            continue
        if cur is None:
            raise SystemExit("qa-walks.txt:%d: a step before any [version ID] header" % n)
        key, _, val = line.partition(":")
        key = key.strip().lower()
        if key not in ("tree", "node", "set", "fresh", "choose", "at", "says", "offered", "hidden", "count", "goes", "does", "lacks", "then"):
            raise SystemExit("qa-walks.txt:%d: unknown step %r" % (n, key))
        cur["steps"].append((key, val.strip(), n))
    return checks


def narrow(hits, text):
    """When a fragment matches several replies, one whose whole text is the fragment wins ("I would like to become an
    initiate." beside "I have decided that I would like to become an initiate.")."""
    if len(hits) > 1:
        exact = [o for o in hits if o.reply.text.strip().lower().rstrip(".!?") == text.strip().lower().rstrip(".!?")]
        if len(exact) == 1:
            return exact
    return hits


class Fail(Exception):
    pass


def run(dw, game, check, show=False):
    out = print if show else (lambda *a: None)
    tree = node = state = offered = None
    facts, fresh, start = [], False, None
    tree_part = None

    def begin():
        nonlocal tree, node, state, offered
        if tree is None:
            if tree_part is None:
                raise Fail("no tree: step")
            tree = game.tree(tree_part)
            state = dw.parse_facts(facts, game.quest_state_id, fresh)
            node = tree.node_by_id(start) if start else tree.nodes[0]
            if node is None:
                raise Fail("no node %r in %s" % (start, tree.path))
            offered = dw.show(game, tree, node, state, out=out) if show else dw.offer(game, node, state)

    def shown_with(text):
        return [o for o in offered if o.gate is True and text.lower() in o.reply.text.lower()]

    def describe():
        return "; ".join("%s%s" % ({True: "", False: "hidden: "}.get(o.gate, "if %s: " % getattr(o.gate, "text", "")), o.reply.text[:60])
                         for o in offered)

    for key, val, n in check["steps"]:
        try:
            if key == "tree":
                tree_part = val
            elif key == "node":
                start = val
            elif key == "set":
                facts += [f.strip() for f in val.split(";") if f.strip()]
            elif key == "fresh":
                fresh = True
            elif key == "then":
                continue
            else:
                begin()
                if key == "choose":
                    o = dw.pick(offered, val)
                    if o.gate is not True:
                        raise Fail("%r is not decided shown (if %s)" % (val, o.gate.text))
                    out("\n>> %s" % o.reply.text)
                    for line in dw.apply_reply(game, o.reply, state):
                        out("   * " + line)
                    if not o.reply.goto:
                        raise Fail("%r ends the conversation; nothing follows" % val)
                    node = tree.node_by_id(o.reply.goto)
                    if node is None:
                        raise Fail("%r goes to %r, which is not in the tree" % (val, o.reply.goto))
                    offered = dw.show(game, tree, node, state, out=out) if show else dw.offer(game, node, state)
                elif key == "at":
                    if val.lower() not in node.node_id.lower():
                        raise Fail("at %r, not %r" % (node.node_id, val))
                elif key == "says":
                    if val.lower() not in node.text.lower():
                        raise Fail("%s says %r" % (node.node_id, node.text[:120]))
                elif key == "offered":
                    if not shown_with(val):
                        raise Fail("%r is not offered at %s: %s" % (val, node.node_id, describe()))
                elif key == "hidden":
                    hits = [o for o in offered if val.lower() in o.reply.text.lower()]
                    if not hits:
                        raise Fail("no reply %r at %s at all" % (val, node.node_id))
                    bad = [o for o in hits if o.gate is not False]
                    if bad:
                        raise Fail("%r is not decided hidden at %s (%s)" % (val, node.node_id,
                                   "shown" if bad[0].gate is True else "if " + bad[0].gate.text))
                elif key == "count":
                    k = sum(1 for o in offered if o.index)              # rows on screen: blank replies draw none
                    und = sum(1 for o in offered if o.gate is not True and o.gate is not False and o.reply.text.strip())
                    if k != int(val) or und:
                        raise Fail("%d shown%s at %s, %s expected: %s" % (k, (" and %d undecided" % und) if und else "", node.node_id, val, describe()))
                elif key == "goes":
                    left, _, right = val.partition("->")
                    hits = narrow(shown_with(left.strip()), left)
                    if len(hits) != 1:
                        raise Fail("%d shown replies match %r at %s" % (len(hits), left.strip(), node.node_id))
                    goto, want = hits[0].reply.goto, right.strip()
                    ok = (not goto) if want.upper() == "END" else (want.lower() in goto.lower())
                    if not ok:
                        raise Fail("%r goes to %r, not %r" % (left.strip(), goto or "END", want))
                elif key == "does":
                    left, _, right = val.partition("|")
                    hits = narrow([o for o in offered if left.strip().lower() in o.reply.text.lower() and o.gate is not False], left)
                    if len(hits) != 1:
                        raise Fail("%d replies match %r at %s" % (len(hits), left.strip(), node.node_id))
                    want = right.strip().lower()
                    o = hits[0]
                    if not any(want in e.lower() and sure for e, sure in zip(o.effects, o.sure)):
                        if any(want in e.lower() for e in o.effects):
                            # it is there, but under a condition these facts leave undecided: name the facts, or the
                            # row is only conditionally true
                            raise Fail("%r does %r only under a condition these facts leave undecided: %s"
                                       % (left.strip(), right.strip(), o.effects))
                        raise Fail("%r does not %r; it does: %s" % (left.strip(), right.strip(), o.effects or "nothing"))
                elif key == "lacks":
                    left, _, right = val.partition("|")
                    hits = narrow([o for o in offered if left.strip().lower() in o.reply.text.lower() and o.gate is not False], left)
                    if len(hits) != 1:
                        raise Fail("%d replies match %r at %s" % (len(hits), left.strip(), node.node_id))
                    bad = [e for e in hits[0].effects if right.strip().lower() in e.lower()]
                    if bad:
                        raise Fail("%r does %r: %s" % (left.strip(), right.strip(), bad))
        except Fail as e:
            return "line %d: %s" % (n, e)
        except SystemExit as e:          # dialogwalk's own refusals (no such tree, ambiguous reply)
            return "line %d: %s" % (n, e)
    return None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    show = "--show" in argv
    argv = [a for a in argv if a != "--show"]
    src = CHECKS
    if "--file" in argv:                  # another checks file: run it, write nothing
        i = argv.index("--file")
        src = Path(argv[i + 1]).resolve()
        del argv[i:i + 2]
    writes = not argv and src == CHECKS
    dw = _modtools.load("dialogwalk", None, module="lionheart_modtools_dialogwalk")
    game = dw.Game(ROOT / "files", _modtools.vanilla())
    checks = parse(src.read_text(encoding="utf-8"))
    rows = json.loads(ROWS.read_text(encoding="utf-8"))
    sections = {}
    for r in rows:
        m = re.match(r"(\d+\.\d+\.\d+)", r["section"])
        if m:
            sections.setdefault((m.group(1), r["id"]), []).append(r)
    picked = [c for c in checks if not argv or any(c["id"].startswith(p) for p in argv)]
    results, passed = [], 0
    for c in picked:
        match = sections.get((c["version"], c["id"]), [])
        if len(match) != 1:
            err = "no such row in qa.md" if not match else "%d rows share that version and ID" % len(match)
            results.append({"version": c["version"], "id": c["id"], "result": "error", "detail": err})
            print("ERROR %s %s: %s" % (c["version"], c["id"], err))
            continue
        if show:
            print("\n######## %s %s" % (c["version"], c["id"]))
        err = run(dw, game, c, show)
        partial = any(k == "then" for k, _, _ in c["steps"])
        r = match[0]
        results.append({"section": r["section"], "id": r["id"], "result": "fail" if err else "pass",
                        "partial": partial, "detail": err or ""})
        if err:
            print("FAIL  %s %s  %s" % (c["version"], c["id"], err))
        else:
            passed += 1
            print("pass  %s %s%s" % (c["version"], c["id"], "  (the rest needs a person: see then:)" if partial else ""))
    if writes:
        OUT.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\n%d of %d checks pass%s" % (passed, len(picked), "; wrote " + str(OUT.relative_to(ROOT)) if writes else ""))
    return 0 if passed == len(picked) else 1


if __name__ == "__main__":
    sys.exit(main())
