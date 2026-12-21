#!/usr/bin/env python3
"""The duel work graph: BACKLOG.csv (14 items) and SUBTASKS.csv (the parts that can be claimed), stdlib only.

An item that has subtasks is claimed through them; it is ACCEPTED (by the maintainer, in BACKLOG.csv) once all of its
subtasks are and its own `requires` are. A subtask is ready when everything in its `requires` (subtasks or items) is
ACCEPTED, which is what lets several lanes advance at the same time.

  taskgraph.py validate     structure checks (references, cycles, tests, parents); exit 1 on error
  taskgraph.py lanes        what is ready now, by lane
"""
import csv
import re
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "docs/duel-engine"
SCOPE = re.compile(r"^(W\d\d)(-[A-Z])?$")
MAX_PARTS = 20   # an item is never split into more than this many parts (one reviewer can hold the whole item in mind)


def load(directory=DIR):
    def rd(name):
        with (Path(directory) / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    return rd("BACKLOG.csv"), rd("SUBTASKS.csv")


def status_map(items, subs):
    return {r["id"]: r["status"].upper() for r in items + subs}


def children(subs):
    out = {}
    for s in subs:
        out.setdefault(s["parent"], []).append(s["id"])
    return out


def is_ready(node, st):
    return st[node["id"]] == "PLANNED" and not node["owner"] and all(st.get(d) == "ACCEPTED" for d in node["requires"].split())


def claimable(scope, items, subs):
    """(ok, reason) for a duel scope; the dependency rule applied when a claim is opened."""
    st = status_map(items, subs)
    kids = children(subs)
    nodes = {r["id"]: r for r in items + subs}
    if scope not in nodes:
        return False, f"{scope} is not in the work graph"
    if scope in kids:
        return False, f"{scope} is split: claim one of its parts ({', '.join(kids[scope])})"
    if st[scope] == "ACCEPTED":
        return False, f"{scope} is already accepted"
    waiting = [d for d in nodes[scope]["requires"].split() if st.get(d) != "ACCEPTED"]
    if waiting:
        return False, f"{scope} waits for {', '.join(waiting)}"
    return True, ""


def overlaps(a, b):
    """Duel scopes overlap when equal or one is the other's parent."""
    return a == b or a.split("-")[0] == b or b.split("-")[0] == a


def validate(items, subs):
    err = []
    ids = [r["id"] for r in items + subs]
    if len(ids) != len(set(ids)):
        err.append("duplicate ids")
    nodes = {r["id"]: r for r in items + subs}
    ptests = {r["id"]: set(r["tests"].split()) for r in items}
    for s in subs:
        if not SCOPE.match(s["id"]) or s["parent"] not in {r["id"] for r in items} or s["id"].split("-")[0] != s["parent"]:
            err.append(f"{s['id']}: bad id or unknown parent")
            continue
        if not set(s["tests"].split()) <= ptests[s["parent"]]:
            err.append(f"{s['id']}: tests {sorted(set(s['tests'].split()) - ptests[s['parent']])} not in parent {s['parent']}")
    for r in items + subs:
        for d in r["requires"].split():
            if d not in nodes:
                err.append(f"{r['id']}: unknown dependency {d}")
    state = {}

    def visit(n, path):
        if state.get(n) == 2:
            return
        if state.get(n) == 1:
            err.append("cycle: " + " -> ".join(path + [n]))
            return
        state[n] = 1
        for d in nodes[n]["requires"].split():
            if d in nodes:
                visit(d, path + [n])
        state[n] = 2
    for n in nodes:
        visit(n, [])
    kids = children(subs)
    for p, ks in kids.items():
        if len(ks) > MAX_PARTS:
            err.append(f"{p} has {len(ks)} parts; the limit is {MAX_PARTS}")
    for p, ks in kids.items():   # a part may not depend on its own parent (the parent is accepted last)
        for k in ks:
            if p in nodes[k]["requires"].split():
                err.append(f"{k}: depends on its own parent {p}")
    st = status_map(items, subs)
    for p, ks in kids.items():
        if st[p] == "ACCEPTED" and any(st[k] != "ACCEPTED" for k in ks):
            err.append(f"{p} accepted before all its parts")
        if st[p] == "ACCEPTED" and any(st.get(d) != "ACCEPTED" for d in nodes[p]["requires"].split()):
            err.append(f"{p} accepted before its own requirements")
    return err


def main():
    items, subs = load()
    if sys.argv[1:] == ["validate"]:
        err = validate(items, subs)
        print("\n".join(err) or f"ok: {len(items)} items, {len(subs)} subtasks")
        sys.exit(1 if err else 0)
    if sys.argv[1:] == ["lanes"]:
        st = status_map(items, subs)
        kids = children(subs)
        lanes = {}
        for n in subs + [i for i in items if i["id"] not in kids]:
            if is_ready(n, st):
                lanes.setdefault(n.get("lane", "-"), []).append(n)
        for lane, ns in sorted(lanes.items()):
            print(f"[{lane}]")
            for n in ns:
                print(f"  {n['id']:6} {n['scope']:34} {n['acceptance'][:70]}")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
