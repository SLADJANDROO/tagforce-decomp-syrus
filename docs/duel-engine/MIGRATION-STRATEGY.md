# ADR-02 · One catalog and selective behavior migration

Proposed 21 December 2026. Applies to W01–W14. Supersedes the Rust worker and process protocol in draft 0.5.0. The fork already compiles gameplay C into the web build. A second runtime for the whole duel would require synchronization of decisions, state, RNG and callbacks. Keep the existing scheduler and use constrained Lua only for authored behavior. C17 applies to new modules. The existing compilation modes stay intact.

## Current evidence

Use the [5G10.817 audit](INTEGRATION-AUDIT.md) for all new work. ADR-03 supersedes the earlier folder layout. Each card is edited in place. A baseline copy and resolved bindings are internal implementation details.

## Historical evidence from TF1Effects

Reviewed the 5G10.67 development snapshot. The following observations apply to that snapshot and its enabled profiles. They do not prove US behavior.

| Evidence | Observation | Consequence |
|---|---|---|
| src/tf1_card_manifest.c and src/tf1_dynamic_cards.c | A vanilla_effect entry identifies an existing card and is skipped during dynamic card creation | Keep identity separate from behavior |
| src/tf1_lua_engine.c, tf1_lua_native_scan_vanilla_manifests | Original entries load effect.lua separately. A failed load is reported | Stage changes before publishing a catalog |
| src/tf1_multi_trigger_probe.c, TF1_VANILLA_HERO_BATCH | The examined route admits eligible ordinary monsters only if the original Group 1 callback is absent. Other groups survive | An empty verified slot permits an addition. A collision requires a separate replacement contract |
| Scoped summon fixtures | A trigger can observe another physical copy of the same printed card | Resolve self and other by instance identity, with separate validity checks |

Local host checks passed with Python 3 and the snapshot's C/Lua harness. Run from that snapshot using `python3 tests/test_5g10_67_scoped.py` and `python3 tests/test_5g10_67_reject_observe.py`. The first reports 80 legacy windows plus scoped cases, a simulated native queue and five staged cards. The second rejects 12 invalid observer specifications. Neither test runs the US web build or proves PSP execution. Later mod revisions remain unreviewed. Do not copy offsets, patch machinery or assumed group numbers into the fork.

## Binding rules

Separate the source of a definition from the implementation of each behavior. A binding key consists of edition, stable definition ID and stable capability key. The key denotes a complete independently dispatchable behavior, including eligibility, cost, selection and resolution. A callback multiplexing several inseparable effects remains one indivisible capability. An event name alone is insufficient. Multiple legitimate listeners can observe the same event.

| Operation | Preconditions | Outcome |
|---|---|---|
| Import | Verified source identity | One catalog entry, opaque C behavior retained where mapping is incomplete |
| Art change | One known target and supported assets | Only presentation changes |
| Add | Free verified capability, audited path and compatible procedure | Append one independent listener. Preserve unrelated C behavior |
| Replace | Explicit target, expected binding revision, complete interception of all callers and approved trace coverage | Substitute only that binding. Suppress the old path exactly once |
| Conflict | Duplicate claims, opaque overlap, missing target or wrong revision | Reject competing changes together. Report every claimant. Never use directory order |
| New definition | Unique ID, validated procedures and representable consumers | Publish authored capabilities. Quarantine incomplete definitions |

A new name cannot establish that a capability is free. Trace callback tables, direct card-ID branches, queries, AI shortcuts, continuous scans and cleanup. An unresolved bypass blocks replacement. For an opaque original, expose read-only gameplay fields until all relevant readers consult the same catalog. Display which behaviors remain C-owned in the editor.

Build the resolved manifest in staging. Sort by stable key for hashing only. Include provider, semantic revision, script digest and required capabilities. Freeze for the session. Use one dispatch per event occurrence, source incarnation, binding and activation opportunity. Repeated eligibility queries must be pure. Preserve distinct occurrences and legitimate repeated resolutions. A copied effect executes against the receiving instance using its status policy and frozen behavior reference.

A failed optional edit leaves the base available before play and produces a warning. A deck or replay requiring that edit must fail preflight. After play starts, a script error discards uncommitted operations. Never replay the original callback as recovery. Previously committed costs stay paid. If continuation cannot be proven safe, pause for verified recovery or end without rewards. Disable the package only for a later catalog generation.

## Promotion matrix

| Gate | Fixture | Evidence required |
|---|---|---|
| M1 · W01/W02 | Original only | Unchanged decisions, RNG and callback order with observation enabled |
| M2 · W04 | Imported original with art change and corrupt neighboring package | Same logical hash, valid neighbor loads, visible warning |
| M3 · W06/W09 | Existing immunity plus new summon listener in a free slot | Immunity unchanged, one eligible resolution, zero for excluded scopes, separate same-ID copies |
| M4 · W09 | Occupied slot, competing claims and hidden direct call | All unsafe changes rejected before dispatch, original path preserved |
| M5 · W12 | Equivalent replacement, solo and Tag, positive and denied activation | Compare legal actions, costs, order, choices, RNG, expiry and final state. A missed path stays unqualified |
| M6 · W12 | Failure after cost, restore and rebind request | No duplicate payment, action or reward. Active bindings unchanged |
| M7 · W13/W14 | Reset edited card, reimport and load older saves | Original behavior restored for new duels. Incompatible saves fail explicitly |

Start with a synthetic passive modifier, then one independent observer, then one equivalent replacement. Intentional gameplay changes require a separate profile and documented expected differences. Keep complicated C behavior indefinitely when conversion adds no editing value. Measure catalog coverage, verified binding coverage and reached branches separately. Script count is not a completion metric.
