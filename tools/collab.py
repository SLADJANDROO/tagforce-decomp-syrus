#!/usr/bin/env python3
"""Collaboration helper for contributors and their LLM agents (stdlib only).

  collab.py list                 work that can be claimed now (duel items whose dependencies are accepted)
  collab.py start <scope> [--issue N] [--root DIR]
                                 isolated git worktree + branch agent/<scope>, handoff seeded, prompt printed
  collab.py check [--base REF] [--body FILE] [--author LOGIN] [--online REPO]
                                 the pull-request guard run by CI; run it locally before opening a PR
  collab.py selftest             sanity check of the rules above on synthetic input

A claim is a GitHub issue titled `claim: <scope>` (scope = duel item such as W01 / W01-A, or `<module> 0xLO-0xHI`).
The PR says `Claims #N`. See docs/COLLABORATION.md.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import taskgraph  # noqa: E402
HANDOFF_TEMPLATE = ROOT / "docs/duel-engine/HANDOFF.md"
REPORTS = "docs/duel-engine/reports"

FORBIDDEN_EXT = {".iso", ".cso", ".prx", ".bin", ".pbp", ".elf", ".ehp", ".cip", ".cpm", ".gim", ".pmf", ".at3",
                 ".sav", ".dat", ".ydc", ".efs", ".ehf"}
FORBIDDEN_DIRS = ("build/", "extracted/", "assets/", "asm/", "tools/ext/", "platform/desktop/node_modules/")
MAX_BYTES = 2 * 1024 * 1024
MAINTAINER_ONLY = ("AGENTS.md", "docs/duel-engine/BACKLOG.csv", "docs/duel-engine/CONTRACTS.md", ".github/")
DUEL_SCOPE = re.compile(r"^(W\d\d)(-[A-Z])?$")
BRANCH = re.compile(r"^agent/([A-Za-z0-9._-]+)$")
CLAIM_REF = re.compile(r"\b(?:claims|closes|fixes)\s+#(\d+)", re.I)
PLACEHOLDER = re.compile(r"^\s*(?:-\s*)?(?:todo|tbd|\.\.\.|n/?a)?\s*$", re.I)


def git(*a, cwd=ROOT):
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def cmd_list(_):
    items, subs = taskgraph.load()
    st = taskgraph.status_map(items, subs)
    kids = taskgraph.children(subs)
    ready = [n for n in subs + [i for i in items if i["id"] not in kids] if taskgraph.is_ready(n, st)]
    print("Ready to claim now (dependencies accepted, no owner), by lane:")
    for lane in sorted({n.get("lane", "-") for n in ready}):
        print(f"[{lane}]")
        for n in (n for n in ready if n.get("lane", "-") == lane):
            print(f"  {n['id']:6} {n['scope']:32} {n['acceptance'][:84]}")
    print("\nDecompilation work: MODULE=<m> python3 tools/list_funcs.py --gaps  (see CONTRIBUTING.md)")
    print("Claim by opening an issue titled 'claim: <scope>' first; then: tools/collab.py start <scope> --issue N")


def prompt_for(scope, issue):
    base = git("rev-parse", "HEAD").strip()
    m = DUEL_SCOPE.match(scope)
    if m:
        items, subs = taskgraph.load()
        r = {x["id"]: x for x in items + subs}.get(scope, {})
        return (f"Work on TF1 duel item {scope}. Claim: issue #{issue}. Base SHA {base}.\n"
                f"Scope: {r.get('scope', '?')}. Acceptance: {r.get('acceptance', '?')}\n"
                f"Read docs/duel-engine/AGENTS.md, CONTRIBUTING.md and the contracts they link; read docs/COLLABORATION.md.\n"
                f"Work only inside this worktree. Write your handoff to {REPORTS}/{scope}/HANDOFF.md.\n"
                "Run `python3 tools/collab.py check` and the verification commands before opening a PR; the PR body says "
                f"`Claims #{issue}`. Never commit game data. Do not edit BACKLOG.csv or AGENTS.md.")
    return (f"Work on decompilation scope '{scope}'. Claim: issue #{issue}. Base SHA {base}.\n"
            "Read CONTRIBUTING.md and docs/matching.md. `make MODULE=<module> verify` must print ALL MATCH before the PR.\n"
            f"Run `python3 tools/collab.py check`; the PR body says `Claims #{issue}`. Never commit game data.")


def cmd_start(a):
    scope = a.scope
    if not re.fullmatch(r"[A-Za-z0-9._-]+", scope):
        sys.exit("scope: use letters, digits, '.', '_' and '-' (for a range use e.g. libduel_eng-0x08839360)")
    if DUEL_SCOPE.match(scope):
        ok, why = taskgraph.claimable(scope, *taskgraph.load())
        if not ok:
            sys.exit(why)
    base = Path(a.root) if a.root else ROOT / ".worktrees"   # inside the repository, so it also exists in the container
    path = base / scope
    git("fetch", "-q", "origin")
    git("worktree", "add", "-b", f"agent/{scope}", str(path), "origin/main")
    if DUEL_SCOPE.match(scope):
        d = path / REPORTS / scope
        d.mkdir(parents=True)
        (d / "HANDOFF.md").write_text(f"# Handoff {scope}\n\n" + HANDOFF_TEMPLATE.read_text(encoding="utf-8").split("\n", 2)[2], encoding="utf-8")
    print(f"worktree: {path}\nbranch:   agent/{scope}\n\n--- prompt for your agent ---\n{prompt_for(scope, a.issue or '<N>')}")


def check(changed, sizes, body, branch, author, claims=None, handoff_text=None):
    """Pure rule evaluation. Returns (errors, warnings)."""
    err, warn = [], []
    for p in changed:
        ext = Path(p).suffix.lower()
        if ext in FORBIDDEN_EXT:
            err.append(f"{p}: game/binary file type {ext} must not be committed")
        if p.startswith(FORBIDDEN_DIRS):
            err.append(f"{p}: lives in a directory that is gitignored on purpose")
        if sizes.get(p, 0) > MAX_BYTES:
            err.append(f"{p}: {sizes[p] // 1024} KiB exceeds the {MAX_BYTES // 1024} KiB limit")
        if p.startswith(MAINTAINER_ONLY):
            warn.append(f"{p}: maintainer-owned (CODEOWNERS review required)")
    scope = None
    if branch and BRANCH.match(branch):
        scope = BRANCH.match(branch).group(1)
        if not body or not CLAIM_REF.search(body):
            err.append("PR body must contain `Claims #<issue>` for an agent/ branch")
        elif claims is not None and not claims.get("ok"):
            err.append(claims.get("why", "claim not valid"))
    if scope and DUEL_SCOPE.match(scope):
        h = f"{REPORTS}/{scope}/HANDOFF.md"
        if h not in changed:
            err.append(f"{h} is missing: duel items require a handoff in the PR")
        elif handoff_text is not None and not re.search(r"next safe action[ \t]*:[ \t]*[^\s:]", handoff_text, re.I):
            err.append(f"{h}: fill in 'Next safe action' (the next person starts there)")
    return err, warn


def gh_claim(repo, num, author, branch_scope):
    import json, urllib.request
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues/{num}", headers={"Accept": "application/vnd.github+json"})
    try:
        issue = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:  # network or rate limit: do not block the PR on infrastructure
        return {"ok": True, "why": f"claim lookup skipped ({e})"}
    title = issue.get("title", "")
    if not title.lower().startswith("claim:"):
        return {"ok": False, "why": f"#{num} is not a claim issue (title must start with 'claim:')"}
    if issue.get("pull_request"):
        return {"ok": False, "why": f"#{num} is a pull request, not a claim issue"}
    owners = {issue["user"]["login"].lower()} | {u["login"].lower() for u in issue.get("assignees", [])}
    if author and author.lower() not in owners:
        return {"ok": False, "why": f"#{num} was claimed by {', '.join(sorted(owners))}, not {author}"}
    if branch_scope.lower() not in title.lower():
        return {"ok": False, "why": f"claim #{num} ('{title}') does not mention scope {branch_scope}"}
    return {"ok": True}


def cmd_check(a):
    base = a.base
    changed = [l for l in git("diff", "--name-only", "--diff-filter=d", f"{base}...HEAD").splitlines() if l]
    sizes = {p: (ROOT / p).stat().st_size for p in changed if (ROOT / p).is_file()}
    branch = a.branch or git("rev-parse", "--abbrev-ref", "HEAD").strip()
    body = Path(a.body).read_text(encoding="utf-8") if a.body else None
    claims = None
    m = BRANCH.match(branch) if branch else None
    if m and body and a.online and CLAIM_REF.search(body):
        claims = gh_claim(a.online, CLAIM_REF.search(body).group(1), a.author, m.group(1))
    h = None
    if m and DUEL_SCOPE.match(m.group(1)):
        hp = ROOT / REPORTS / m.group(1) / "HANDOFF.md"
        h = hp.read_text(encoding="utf-8") if hp.is_file() else None
    err, warn = check(changed, sizes, body if a.body else "Claims #0" if not a.online else body, branch, a.author, claims, h)
    for w in warn:
        print("warning:", w)
    for e in err:
        print("error:  ", e)
    print(f"{len(changed)} changed file(s): {'FAIL' if err else 'ok'}")
    return 1 if err else 0


def cmd_selftest(_):
    ok = lambda c, m: c or sys.exit("selftest failed: " + m)
    e, w = check(["docs/x.md"], {"docs/x.md": 10}, None, "feature/x", "me")
    ok(not e and not w, "plain change passes")
    e, _ = check(["game.iso", "build/a.c", "big.c"], {"big.c": MAX_BYTES + 1}, None, "x", "me")
    ok(len(e) == 3, f"hygiene errors: {e}")
    _, w = check(["AGENTS.md"], {}, None, "x", "me")
    ok(len(w) == 1, "maintainer path warns")
    e, _ = check(["a.c"], {}, "no claim here", "agent/W01-A", "me")
    ok(any("Claims" in x for x in e), "claim reference required")
    e, _ = check(["a.c"], {}, "Claims #3", "agent/W01-A", "me", {"ok": True})
    ok(any("HANDOFF" in x for x in e), "handoff required for duel items")
    hp = f"{REPORTS}/W01-A/HANDOFF.md"
    e, _ = check([hp], {}, "Claims #3", "agent/W01-A", "me", {"ok": True}, "Next safe action:")
    ok(any("Next safe" in x for x in e), "empty next action rejected")
    e, _ = check([hp], {}, "Claims #3", "agent/W01-A", "me", {"ok": True}, "- Next safe action: read U04")
    ok(not e, f"complete duel PR passes: {e}")
    e, _ = check(["a.c"], {}, "Claims #3", "agent/libduel_eng-0x08839360", "me", {"ok": False, "why": "taken"})
    ok(e == ["taken"], "invalid claim reported")
    items = [dict(id="W01", requires="", status="ACCEPTED", owner="", tests="T1"), dict(id="W02", requires="W01", status="PLANNED", owner="", tests="T1")]
    subs = [dict(id="W02-A", parent="W02", requires="W01", status="PLANNED", owner="", tests="T1"),
            dict(id="W02-B", parent="W02", requires="W02-A", status="PLANNED", owner="", tests="T1")]
    ok(taskgraph.claimable("W02-A", items, subs)[0], "part with accepted dependency is claimable")
    ok("W02-A" in taskgraph.claimable("W02-B", items, subs)[1], "part waiting for another part is refused")
    ok("split" in taskgraph.claimable("W02", items, subs)[1], "split item is claimed through its parts")
    ok(not taskgraph.validate(items, subs), "graph validates")
    many = [dict(id=f"W02-{chr(65 + i)}", parent="W02", requires="", status="PLANNED", owner="", tests="T1", scope="x", acceptance="", lane="l") for i in range(21)]
    ok(any("limit" in e for e in taskgraph.validate(items, many)), "more than 20 parts per item is refused")
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(f=cmd_list)
    s = sub.add_parser("start"); s.add_argument("scope"); s.add_argument("--issue"); s.add_argument("--root"); s.set_defaults(f=cmd_start)
    c = sub.add_parser("check"); c.add_argument("--base", default="origin/main"); c.add_argument("--body"); c.add_argument("--author")
    c.add_argument("--branch"); c.add_argument("--online", metavar="OWNER/REPO"); c.set_defaults(f=cmd_check)
    sub.add_parser("selftest").set_defaults(f=cmd_selftest)
    a = ap.parse_args()
    sys.exit(a.f(a) or 0)


if __name__ == "__main__":
    main()
