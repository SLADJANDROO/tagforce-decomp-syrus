# Collaborating with other contributors and their LLM agents

Everyone works from their own fork or clone, with their own agent, and meets in GitHub issues and pull requests. Nothing
here needs a shared machine or a shared chat. An agent starts from the repository alone: `AGENTS.md`, this file and the
documents they link.

## How the work is split

The 14 items of [BACKLOG.csv](duel-engine/BACKLOG.csv) are cut into **parts** in [SUBTASKS.csv](duel-engine/SUBTASKS.csv)
(`W02-A`, `W02-B`, …). You claim a part, never a split item. Each part names the earlier parts it really needs, and
the first part of a lane is a small contract (a schema, a header) whose acceptance unlocks the others, so lanes advance at
the same time instead of one item after the other:

| Lane | What it builds |
|---|---|
| trace | baseline evidence, trace schema, first-difference tool |
| core | state, execution, summons, status, rules |
| content | card schema, discovery, fixtures |
| lua | sandbox, queries, operation validation |
| ai, media | legal-action selection and hints; presentation cues |
| bridge, import | capture and comparison against the C engine; original cards as data |
| release | platform matrix, recovery, acceptance report |

An item has **at most 20 parts** (`taskgraph.py validate` enforces it), so one reviewer can hold a whole item in mind; if it needs more, split the item instead. `python3 tools/collab.py list` shows what is ready now, by lane. An item is accepted by the maintainer when all its parts
are. `python3 tools/taskgraph.py validate` checks the graph (references, cycles, tests).

## Claim rules (enforced by the `Claims` workflow)

- The part exists, is not accepted, and **everything it requires is accepted**: no claiming ahead.
- No other open claim overlaps it (for decompilation ranges: the same module and addresses).
- At most **2 open claims per person**; the maintainer is exempt.
- A claim idle for 14 days gets a warning; 7 days after it with no comment, push or active PR it is closed and the part is free.

A refused claim is closed with the reason in a comment; open a new one when it is resolved.

## The loop

1. **Find work.** `python3 tools/collab.py list` shows the parts whose dependencies are accepted. Decompilation ranges come
   from `tools/list_funcs.py --gaps` ([CONTRIBUTING](../CONTRIBUTING.md)).
2. **Claim it.** Open an issue with the *Claim work* form, titled `claim: <scope>` (for example `claim: W02-A`). One scope
   per issue. The `Claims` workflow accepts or refuses it within a minute (see the rules above).
3. **Start in isolation.** `python3 tools/collab.py start <scope> --issue <N>` makes a git worktree on branch
   `agent/<scope>` from the current `origin/main` and prints the prompt to give your agent. One claim, one branch, one
   worktree, one agent session: parallel agents never share a checkout.
4. **Work and verify.** Run the checks the scope asks for (`make MODULE=<m> verify` for decompilation;
   `verify_spec.py`, `verify_design.py` and the tests in `docs/duel-engine/TESTING-STANDARD.md` for duel items), then
   `python3 tools/collab.py check`.
5. **Open the PR** from your fork with `Claims #<N>` in the description. For duel items include
   `docs/duel-engine/reports/<scope>/HANDOFF.md`, with a filled `Next safe action:` line, so the next person (or model)
   starts without your chat history.
6. **Review.** CI (`PR guard`) enforces the mechanical rules below; a human or a second agent reproduces the evidence.
   Agents never merge; nobody accepts their own work.

## Windows and Docker

What a part needs decides where it can be done:

| Part | Windows alone | Needs |
|---|---|---|
| Design, documents, trace schema, tests of portable C17 or Lua, content fixtures | yes: git and Python 3.10+ (`py -3` or `python` where this guide says `python3`) | nothing else |
| Observing the C source (the `W01-*` reports from reading `src/`) | yes | nothing else |
| Anything that builds or runs the game (runtime evidence, wasm build, the matching build, the Linux host build) | no | Linux tools: WSL2, or the Docker image below |

The image has the emsdk, 32-bit GCC and libraries, FFmpeg, Node.js and Python, and nothing from the game. It keeps the
repository and your disc on your own disk (bind mount), so it never contains game data either.

```sh
docker compose build                        # once
docker compose run --rm dev                 # a shell in /work with every tool; same commands as on Linux
# inside it, once:
tools/setup_toolchain.sh                    # matching toolchain into tools/ext (kept on your disk)
tools/wasm_ffmpeg.sh                        # music and movies for the browser build
# then, with your disc extracted as in the README:
python3 tools/wasm_link.py && make wasm-web
docker compose run --rm --service-ports dev make wasm-serve    # open http://localhost:8000 on the host
```

The page runs in the browser on your machine and reads the ISO with the file picker, so the disc does not even need to be
inside the container. On Linux put your user ids in `.env` (`UID=1000`, `GID=1000`) so the files keep your ownership.
VS Code: "Reopen in Container" uses `.devcontainer/`. Linux x86_64 images only; Apple Silicon runs them under emulation
(slow, but it works).

## Progress page

`site/` is a static page published with GitHub Pages (workflow `Progress site`). It shows each work item of the *custom card
engine* phase with its state (accepted, in review, in progress, ready, blocked), who holds each claim, idle claims, and the
pull requests. `tools/progress_site.py build` produces its `data.json` from `BACKLOG.csv` and the GitHub API; it refreshes on
issue changes, after PR checks and every three hours.

## What CI rejects

| Rule | Why |
|---|---|
| ISO, PRX, EHP, GIM, PMF, saves, `build/`, `extracted/`, `assets/` | Nothing from the game may enter the repository |
| A file over 2 MiB | Keeps the history small; large data does not belong here |
| `agent/` branch without `Claims #N` | Work without an owner is duplicated work |
| Claim issue that is not titled `claim:`, names another scope, or belongs to someone else | One owner per scope |
| Duel PR without a handoff, or with an empty `Next safe action:` | The next contributor must be able to continue |

Warnings (not failures) mark files only the maintainer changes: `AGENTS.md`, `.github/`, `BACKLOG.csv`, `CONTRACTS.md`.
Status in `BACKLOG.csv` is advanced by the maintainer when the work is accepted; contributors do not edit it.

## Rules that matter most for LLM-made work

- The contributor who runs the agent owns the result. Read the diff before opening the PR.
- Unreviewed generated output is the failure mode of other decompilation communities. Every claim about the game is marked
  *observed*, *inferred* or *unknown*; "not run" is written as such and is never turned into a pass.
- Prefer small PRs that one reviewer can reproduce from a clean checkout.
- Use only your own copy of the game for runtime evidence. Traces and captures stay local.
- Collisions are settled by the claim issue, not by whoever pushes first. If two diffs overlap, keep both and let the owners
  reconcile.
