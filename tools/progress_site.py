#!/usr/bin/env python3
"""Build the progress site data (stdlib only).

  progress_site.py build [--repo OWNER/REPO] [--out DIR]   copy site/ to DIR and write DIR/data.json
  progress_site.py selftest

data.json = the work items of docs/duel-engine/BACKLOG.csv, each with a derived state, plus the claim issues and the
pull requests of the repository (from the GitHub API; GITHUB_TOKEN is used when set). The page (site/index.html) only
reads this file, so it works on GitHub Pages without a server. Without network access the work items are still written.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import taskgraph  # noqa: E402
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


def derive(rows, subs, issues, pulls, now):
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
    st = {r["id"]: r["status"].upper() for r in rows + subs}
    kids = {}
    for x in subs:
        kids.setdefault(x["parent"], []).append(x)

    def node(r):
        """State of one claimable node from its requirements, claims and pull requests."""
        rid = r["id"]
        mine_c = [c for c in claims if c["scope"].upper() == rid and c["state"] == "open"]
        mine_p = [p for p in prs if (p["scope"] or "").upper() == rid and p["state"] in ("draft", "review")]
        waiting = [d for d in r["requires"].split() if st.get(d) != "ACCEPTED"]
        if st[rid] == "ACCEPTED":
            s = "accepted"
        elif any(p["state"] == "review" for p in mine_p):
            s = "in review"
        elif mine_c or mine_p or r["owner"]:
            s = "in progress"
        elif not waiting:
            s = "ready"
        else:
            s = "blocked"
        return {"id": rid, "lane": r.get("lane"), "scope": r["scope"], "acceptance": r["acceptance"], "tests": r["tests"].split(),
                "requires": r["requires"].split(), "state": s, "waiting_on": waiting,
                "claims": [c["number"] for c in mine_c], "prs": [p["number"] for p in mine_p]}

    items = []
    for r in rows:
        it = node(r)
        parts = [node(x) for x in kids.get(r["id"], [])]
        if parts:
            it["parts"] = parts
            if it["state"] != "accepted":
                ps = {x["state"] for x in parts}
                it["state"] = ("in review" if "in review" in ps else "in progress" if ps & {"in progress", "accepted"}
                               else "ready" if "ready" in ps and not it["waiting_on"] else "blocked")
                if it["state"] == "blocked" and "ready" in ps:
                    it["state"] = "ready"
            it["parts_accepted"] = sum(1 for x in parts if x["state"] == "accepted")
        items.append(it)
    units = [p for it in items for p in (it.get("parts") or [it])]
    counts = {}
    for u in units:
        counts[u["state"]] = counts.get(u["state"], 0) + 1
    return {"phase": PHASE, "generated": now.isoformat(timespec="seconds"), "lease_days": LEASE_DAYS, "counts": counts,
            "total": len(units), "items": items, "claims": claims, "pulls": prs}


def activity(pulls, now, days=371):
    """Per-day activity for the last `days` days: commits on the current branch plus merged pull requests."""
    since = (now - dt.timedelta(days=days)).date().isoformat()
    per = {}
    try:
        out = subprocess.run(["git", "log", "--since", since, "--format=%cs"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        for d in out.split():
            per[d] = per.get(d, 0) + 1
    except Exception:
        pass
    for p in pulls:
        if p.get("merged_at"):
            d = p["merged_at"][:10]
            per[d] = per.get(d, 0) + 1
    return dict(sorted(per.items()))


def build(a):
    now = dt.datetime.now(dt.timezone.utc)
    rows, subs = taskgraph.load()
    issues, pulls, note = [], [], None
    try:
        issues = [i for i in api(a.repo, "issues?state=all&per_page=100&sort=updated") if not i.get("pull_request")]
        pulls = api(a.repo, "pulls?state=all&per_page=100&sort=updated&direction=desc")
    except Exception as e:  # keep the site buildable offline and under rate limits
        note = f"GitHub data unavailable: {e}"
    data = derive(rows, subs, issues, pulls, now)
    data["repo"] = a.repo
    data["activity"] = activity(pulls, now)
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
    mk = lambda i, r, st="PLANNED", t="T1": dict(id=i, requires=r, scope=i, acceptance="x", tests=t, status=st, owner="", lane="l", parent=i[:3])
    rows = [mk("W01", ""), mk("W02", "W01"), mk("W03", "", "ACCEPTED")]
    subs = [mk("W01-A", ""), mk("W01-B", ""), mk("W02-A", "W01-A")]
    u = {"login": "ana"}
    issues = [{"number": 5, "title": "claim: W01-A", "user": u, "assignees": [], "html_url": "u", "state": "open", "updated_at": "2026-12-01T00:00:00Z"},
              {"number": 6, "title": "unrelated", "user": u, "html_url": "u", "state": "open", "updated_at": "2026-12-20T00:00:00Z"}]
    pulls = [{"number": 9, "title": "t", "user": u, "html_url": "u", "state": "open", "draft": False, "merged_at": None,
              "updated_at": "2026-12-20T00:00:00Z", "head": {"ref": "agent/W01-A"}, "body": "Claims #5"}]
    d = derive(rows, subs, issues, pulls, now)
    states = {i["id"]: i["state"] for i in d["items"]}
    assert states == {"W01": "in review", "W02": "blocked", "W03": "accepted"}, states
    parts = {p["id"]: p["state"] for p in d["items"][0]["parts"]}
    assert parts == {"W01-A": "in review", "W01-B": "ready"}, parts
    assert d["counts"] == {"in review": 1, "ready": 1, "blocked": 1, "accepted": 1}, d["counts"]
    assert d["claims"][0]["stale"] and d["claims"][0]["scope"] == "W01-A" and len(d["claims"]) == 1
    assert d["pulls"][0]["scope"] == "W01-A" and d["pulls"][0]["state"] == "review"
    d2 = derive(rows, subs, [], [], now)
    assert {i["id"]: i["state"] for i in d2["items"]}["W01"] == "ready"
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--repo", default="SyrusKyury/tagforce-decomp"); b.add_argument("--out", default="build/site")
    sub.add_parser("selftest")
    a = ap.parse_args()
    selftest() if a.cmd == "selftest" else build(a)
