#!/usr/bin/env python3
"""Rules for claim issues (stdlib only). Run by .github/workflows/claims.yml.

  claim_guard.py issue N [--dry-run]   judge claim issue N: accept (assign the author, comment) or refuse (comment, close)
  claim_guard.py sweep   [--dry-run]   idle claims: warn after 14 days, close 7 days after the warning
  claim_guard.py selftest

Rules: the scope exists in the work graph and is not a split item (claim a part); the dependencies of the part are
accepted; no other open claim overlaps it; one person holds at most LIMIT open claims (maintainers are exempt).
A decompilation claim (`claim: <module> 0xLO-0xHI`) needs only a free, non-overlapping range.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import taskgraph  # noqa: E402

LIMIT = 2
WARN_DAYS, CLOSE_AFTER_WARN = 14, 7
TITLE = re.compile(r"^claim:\s*(.+?)\s*$", re.I)
RANGE = re.compile(r"^([A-Za-z0-9_]+)\s+(0x[0-9A-Fa-f]+)\s*-\s*(0x[0-9A-Fa-f]+)$")
MARK = "<!-- claim-guard:stale-warning -->"


def parse_scope(text):
    """('duel', id) | ('range', module, lo, hi) | None"""
    if taskgraph.SCOPE.match(text):
        return ("duel", text)
    m = RANGE.match(text)
    if m and int(m[2], 16) < int(m[3], 16):
        return ("range", m[1], int(m[2], 16), int(m[3], 16))
    return None


def conflicts(a, b):
    if a[0] != b[0]:
        return False
    if a[0] == "duel":
        return taskgraph.overlaps(a[1], b[1])
    return a[1] == b[1] and a[2] <= b[3] and b[2] <= a[3]


def evaluate(scope_text, author, others, items, subs, maintainers, limit=LIMIT):
    """others: [(owner, scope_text)] of the other open claims. Returns (ok, reason)."""
    sc = parse_scope(scope_text)
    if not sc:
        return False, "the title must be `claim: <scope>`: a duel part such as `W02-A`, or a range such as `libduel_eng 0x08839360-0x0883F0DC`"
    if sc[0] == "duel":
        ok, why = taskgraph.claimable(sc[1], items, subs)
        if not ok:
            return False, why
    for owner, text in others:
        o = parse_scope(text)
        if o and conflicts(sc, o):
            return False, f"overlaps the open claim `{text}` held by {owner}"
    if author.lower() not in {m.lower() for m in maintainers}:
        mine = [t for o, t in others if o.lower() == author.lower()]
        if len(mine) >= limit:
            return False, f"you already hold {len(mine)} open claims ({', '.join(mine)}); finish or release one first (limit {limit})"
    return True, ""


def api(method, path, body=None):
    req = urllib.request.Request("https://api.github.com/repos/" + os.environ["GITHUB_REPOSITORY"] + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        t = r.read()
        return json.loads(t) if t else None


def open_claims():
    out = []
    for i in api("GET", "/issues?state=open&per_page=100"):
        m = TITLE.match(i["title"])
        if m and not i.get("pull_request"):
            who = [u["login"] for u in i.get("assignees", [])] or [i["user"]["login"]]
            out.append({"number": i["number"], "owner": who[0], "scope": m[1], "updated": i["updated_at"], "issue": i})
    return out


def maintainers():
    return [m for m in os.environ.get("CLAIM_MAINTAINERS", os.environ.get("GITHUB_REPOSITORY_OWNER", "")).split(",") if m]


def cmd_issue(a):
    items, subs = taskgraph.load()
    claims = open_claims()
    me = next((c for c in claims if c["number"] == a.number), None)
    if not me:
        print("not an open claim issue")
        return
    others = [(c["owner"], c["scope"]) for c in claims if c["number"] != a.number]
    ok, why = evaluate(me["scope"], me["owner"], others, items, subs, maintainers())
    print(("accepted" if ok else "refused") + ": " + (why or me["scope"]))
    if a.dry_run:
        return
    if ok:
        api("POST", f"/issues/{a.number}/assignees", {"assignees": [me["owner"]]})
        api("POST", f"/issues/{a.number}/comments", {"body": f"Claim accepted for `{me['scope']}`. Start with `python3 tools/collab.py start {me['scope'].split()[0]} --issue {a.number}`. "
                                                             f"It is released after {WARN_DAYS} idle days (a push or comment counts as activity)."})
    else:
        api("POST", f"/issues/{a.number}/comments", {"body": "Claim refused: " + why + "\n\nOpen a new claim when this is resolved."})
        api("PATCH", f"/issues/{a.number}", {"state": "closed", "state_reason": "not_planned"})


def idle_days(iso, now):
    return (now - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days


def cmd_sweep(a):
    now = dt.datetime.now(dt.timezone.utc)
    prs = api("GET", "/pulls?state=open&per_page=100")
    for c in open_claims():
        n = c["number"]
        # a pull request that says `Claims #n` and moved recently keeps the claim alive
        busy = any(re.search(rf"\b(?:claims|closes|fixes)\s+#{n}\b", p.get("body") or "", re.I) and idle_days(p["updated_at"], now) <= WARN_DAYS for p in prs)
        comments = api("GET", f"/issues/{n}/comments?per_page=100")
        warned = next((x for x in comments if MARK in x["body"]), None)
        human_after = warned and any(x["created_at"] > warned["created_at"] and x["user"]["type"] != "Bot" for x in comments)
        if busy or human_after:
            continue
        if warned and idle_days(warned["created_at"], now) >= CLOSE_AFTER_WARN:
            print(f"#{n} {c['scope']}: released")
            if not a.dry_run:
                api("POST", f"/issues/{n}/comments", {"body": f"Released: no activity after the warning. `{c['scope']}` is free again."})
                api("PATCH", f"/issues/{n}", {"state": "closed", "state_reason": "not_planned"})
        elif not warned and idle_days(c["updated"], now) >= WARN_DAYS:
            print(f"#{n} {c['scope']}: warned")
            if not a.dry_run:
                api("POST", f"/issues/{n}/comments", {"body": f"{MARK}\nNo activity for {WARN_DAYS} days. Comment or push within {CLOSE_AFTER_WARN} days to keep this claim, otherwise it is released."})


def selftest():
    mk = lambda i, r, st="PLANNED": dict(id=i, requires=r, scope=i, acceptance="", tests="T1", status=st, owner="", lane="l", parent=i[:3])
    items = [mk("W01", ""), mk("W02", "W01")]
    subs = [mk("W01-A", ""), mk("W01-B", ""), mk("W02-A", "W01")]
    ev = lambda scope, who="ana", others=(), mt=("boss",): evaluate(scope, who, list(others), items, subs, mt)
    assert ev("W01-A")[0]
    assert "split" in ev("W01")[1]
    assert "waits" in ev("W02-A")[1]
    assert "overlaps" in ev("W01-A", "bob", [("ana", "W01-A")])[1]
    assert ev("W01-B", "ana", [("ana", "libduel_eng 0x1000-0x2000"), ("ana", "libduel_eng 0x3000-0x4000")])[1].startswith("you already hold")
    assert ev("W01-B", "boss", [("boss", "libduel_eng 0x1000-0x2000"), ("boss", "libduel_eng 0x3000-0x4000")])[0]
    assert ev("libduel_eng 0x1800-0x2800", "bob", [("ana", "libduel_eng 0x1000-0x2000")])[1].startswith("overlaps")
    assert ev("libduel_eng 0x2001-0x2800", "bob", [("ana", "libduel_eng 0x1000-0x2000")])[0]
    assert ev("libduel_eng 0x1000")[0] is False and ev("hello")[0] is False
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("issue"); i.add_argument("number", type=int); i.add_argument("--dry-run", action="store_true")
    sw = sub.add_parser("sweep"); sw.add_argument("--dry-run", action="store_true")
    sub.add_parser("selftest")
    a = ap.parse_args()
    {"issue": cmd_issue, "sweep": cmd_sweep}.get(a.cmd, lambda _: selftest())(a)
