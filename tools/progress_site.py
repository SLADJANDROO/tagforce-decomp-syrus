#!/usr/bin/env python3
"""Build the progress site data (stdlib only).

  progress_site.py build [--repo OWNER/REPO] [--out DIR]   copy site/ to DIR and write DIR/data.json
  progress_site.py selftest

data.json = the work items of docs/duel-engine/BACKLOG.csv, each with a derived state, plus the claim issues and the
pull requests of the repository (from the GitHub API; GITHUB_TOKEN is used when set). The page (site/index.html) only
reads this file, so it works on GitHub Pages without a server. Without network access the work items are still written.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKLOG = ROOT / "docs/duel-engine/BACKLOG.csv"
PHASE = "Custom card engine"
LEASE_DAYS = 14
CLAIM_TITLE = re.compile(r"^claim:\s*(\S+)", re.I)
CLAIM_REF = re.compile(r"\b(?:claims|closes|fixes)\s+#(\d+)", re.I)
BRANCH = re.compile(r"^agent/([A-Za-z0-9._-]+)$")
ITEM = re.compile(r"^(W\d\d)(?:-[A-Z])?")


def api(repo, path):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/{path}", headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def age_days(ts, now):
    return (now - dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))).days if ts else None


def derive(rows, issues, pulls, now):
    """Pure: combine the backlog, claim issues and pull requests into what the page shows."""
    by_id = {r["id"]: r for r in rows}
    claims = []
    for i in issues:
        m = CLAIM_TITLE.match(i["title"])
        if i.get("pull_request") or not m:
            continue
        who = [u["login"] for u in i.get("assignees", [])] or [i["user"]["login"]]
        last = age_days(i["updated_at"], now)
        claims.append({"number": i["number"], "scope": m.group(1), "owners": who, "url": i["html_url"], "state": i["state"],
                       "updated": i["updated_at"], "idle_days": last, "stale": i["state"] == "open" and last is not None and last > LEASE_DAYS})
    issue_scope = {c["number"]: c["scope"] for c in claims}
    prs = []
    for p in pulls:
        body = p.get("body") or ""
        ref = BRANCH.match(p["head"]["ref"])
        scope = ref.group(1) if ref else None
        if not scope:
            m = CLAIM_REF.search(body)
            scope = issue_scope.get(int(m.group(1))) if m else None
        state = "merged" if p.get("merged_at") else "closed" if p["state"] == "closed" else "draft" if p.get("draft") else "review"
        prs.append({"number": p["number"], "title": p["title"], "author": p["user"]["login"], "url": p["html_url"], "state": state,
                    "scope": scope, "updated": p["updated_at"], "branch": p["head"]["ref"]})
    done = {r["id"] for r in rows if r["status"].upper() == "ACCEPTED"}
    items = []
    for r in rows:
        iid = r["id"]
        mine_c = [c for c in claims if (ITEM.match(c["scope"]) or [None, None])[1] == iid and c["state"] == "open"]
        mine_p = [p for p in prs if p["scope"] and (ITEM.match(p["scope"]) or [None, None])[1] == iid and p["state"] in ("draft", "review")]
        deps = r["requires"].split()
        if r["status"].upper() == "ACCEPTED":
            st = "accepted"
        elif any(p["state"] == "review" for p in mine_p):
            st = "in review"
        elif mine_c or mine_p or r["owner"]:
            st = "in progress"
        elif all(d in done for d in deps):
            st = "ready"
        else:
            st = "blocked"
        items.append({"id": iid, "requires": deps, "scope": r["scope"], "acceptance": r["acceptance"], "tests": r["tests"].split(),
                      "state": st, "waiting_on": [d for d in deps if d not in done],
                      "claims": [c["number"] for c in mine_c], "prs": [p["number"] for p in mine_p]})
    counts = {}
    for it in items:
        counts[it["state"]] = counts.get(it["state"], 0) + 1
    return {"phase": PHASE, "generated": now.isoformat(timespec="seconds"), "lease_days": LEASE_DAYS, "counts": counts,
            "total": len(items), "items": items, "claims": claims, "pulls": prs}


def build(a):
    now = dt.datetime.now(dt.timezone.utc)
    with BACKLOG.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    issues, pulls, note = [], [], None
    try:
        issues = [i for i in api(a.repo, "issues?state=all&per_page=100&sort=updated") if not i.get("pull_request")]
        pulls = api(a.repo, "pulls?state=all&per_page=100&sort=updated&direction=desc")
    except Exception as e:  # keep the site buildable offline and under rate limits
        note = f"GitHub data unavailable: {e}"
    data = derive(rows, issues, pulls, now)
    data["repo"] = a.repo
    if note:
        data["note"] = note
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "site", out)
    (out / "data.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"{out}/data.json: {data['counts']}, {len(data['claims'])} claim(s), {len(data['pulls'])} PR(s)" + (f"; {note}" if note else ""))


def selftest():
    now = dt.datetime(2026, 12, 21, tzinfo=dt.timezone.utc)
    rows = [dict(id="W01", requires="", scope="a", acceptance="x", tests="T1 T2", status="PLANNED", owner=""),
            dict(id="W02", requires="W01", scope="b", acceptance="y", tests="", status="PLANNED", owner=""),
            dict(id="W03", requires="", scope="c", acceptance="z", tests="", status="ACCEPTED", owner="")]
    u = {"login": "ana"}
    issues = [{"number": 5, "title": "claim: W01-A", "user": u, "assignees": [], "html_url": "u", "state": "open", "updated_at": "2026-12-01T00:00:00Z"},
              {"number": 6, "title": "unrelated", "user": u, "html_url": "u", "state": "open", "updated_at": "2026-12-20T00:00:00Z"}]
    pulls = [{"number": 9, "title": "t", "user": u, "html_url": "u", "state": "open", "draft": False, "merged_at": None,
              "updated_at": "2026-12-20T00:00:00Z", "head": {"ref": "agent/W01-A"}, "body": "Claims #5"}]
    d = derive(rows, issues, pulls, now)
    states = {i["id"]: i["state"] for i in d["items"]}
    assert states == {"W01": "in review", "W02": "blocked", "W03": "accepted"}, states
    assert d["claims"][0]["stale"] and d["claims"][0]["scope"] == "W01-A" and len(d["claims"]) == 1
    assert d["pulls"][0]["scope"] == "W01-A" and d["pulls"][0]["state"] == "review"
    d2 = derive(rows, [], [], now)
    assert {i["id"]: i["state"] for i in d2["items"]}["W01"] == "ready"
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--repo", default="SyrusKyury/tagforce-decomp"); b.add_argument("--out", default="build/site")
    sub.add_parser("selftest")
    a = ap.parse_args()
    selftest() if a.cmd == "selftest" else build(a)
