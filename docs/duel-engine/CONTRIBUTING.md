# Working with other contributors and their LLMs

## Before starting

Read [the product](PRODUCT.md), [local instructions](AGENTS.md), [the audit](INTEGRATION-AUDIT.md) and the [work ledger](BACKLOG.csv). Follow the repository's current instructions and the maintainer's explicit scope. Use English for project artifacts. Work from a known branch and SHA. A chat summary or another model's claim is a lead to verify.

The checked-in ledger is the initial dependency plan. Until the maintainer designates a shared issue tracker or another live ledger, claims are GitHub issues titled `claim: <scope>`, described in [the collaboration guide](../COLLABORATION.md). Never treat a local CSV edit as a reservation. One coordinator records acceptance. If a collision appears, preserve both diffs and reconcile with the owners before integrating.

## Copyable task prompt

```text
Work on TF1 duel item <W ID>, subtask <specific observation>.
Base repository, branch and SHA <values>. Claim and owner <reference>.
Allowed paths <paths>. Shared files owned elsewhere <paths>.
Read docs/duel-engine/AGENTS.md and CONTRIBUTING.md and the linked contracts.
Confirm dependency status and inspect the current sources before editing.
Identify the relevant P, U, C, DE and test IDs. State one falsifiable expectation.
Preserve existing behavior outside the claim. Use synthetic public fixtures.
Implement the smallest reviewable change. Map each production function to tests.
Report exact commands, results, unreached branches and missing dependencies.
Return the diff summary and a completed HANDOFF.md copy with the next safe step.
Publish only within the authorization granted for this task.
```

## Splitting the first investigation

W01 is the only initial item without dependencies. It is split into the ten independent, read-only observations `W01-A` to `W01-J` of [SUBTASKS.csv](SUBTASKS.csv), plus `W01-K`, where one owner merges the reports. The same file holds the parts of every other item; claim a part, never a split item. Use separate report files under the part's report directory.

| Part | Output | Required counterexample |
|---|---|---|
| W01-A · U01 | load sequence and reload lifetime of the borrowed catalog table | Language reload while a reader holds the table |
| W01-B · U02, U03 | field widths, stat scale, unknown-stat value | Unknown stat queried as a visible number |
| W01-C · U04 | card id, uid and list capacity through take, put and build | Reserved ids and the 512-entry limit |
| W01-D · U04, H4 | one reached movement and its before/after identity | Two copies of one definition exchange positions |
| W01-E · U05, U06 | descriptor tables, the 0x23 exception, presence query | A handler present for one action and absent for another |
| W01-F · U07 | callers of descriptor resolution and the prototype mismatches | A CPU evaluation that writes |
| W01-G · U08 | derived stats, source cleanup, queued writes | Source leaves play while a bonus is active |
| W01-H · U09 | presentation flush versus the authoritative mutation | UI event suppressed while gameplay still changes |
| W01-I · U10, H1–H3 | chooser and answer writer | A stale answer arrives after the chooser changes |
| W01-J · U10, H4–H6 | view filtering and the consumers of a result | A hidden field visible in a view |

Use one evidence row per assertion. Record edition, SHA, path, symbol, inputs, readers, writes, fixture, expected result, observation, confidence and open question. Mark static-only, synthetic, observed-US or unresolved. Keep private traces local. A contributor without game data can complete source mapping and synthetic checks while explicitly leaving runtime evidence open.

## Review and handoff

The reviewer reruns the named tests from a clean checkout, tries an independent counterexample and compares the diff with the claim. Require clear names, bounded operations, documented ownership and current function-to-test evidence. Shared contracts require consumer review. A failed build, skipped target or unreachable path stays visible. Never convert a missing result to a pass.

Copy [the handoff template](HANDOFF.md) into the claimed report directory. Include the last accepted evidence, unexpected differences and exact starting point for the next person. The coordinator alone advances shared status. See section 11 of the [main specification](TF1-Duel-Engine-Specification.md) for states and conflicts.
