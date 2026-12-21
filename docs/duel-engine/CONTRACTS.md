# Minimum integration contracts

These are proposed responsibilities. Existing C functions may satisfy several rows. Demonstrate a gap before adding a new public symbol. Keep the existing scheduler. The [session API](DUEL-C-API.md) describes the external lifetime and can initially be a test adapter. Do not build a parallel duel engine.

## Shared rules

A result carries a typed outcome and bounded findings. Distinguish success, absence, invalid input, unsupported capability, conflict, stale reference, resource limit and internal fault. A failed operation leaves its output empty and committed state intact. The host logs once. A boolean eligibility denial is a normal result. A script failure is a fault. Every borrowed input expires at return unless the contract explicitly pins a generation.

| Contract and candidate name | Input → output | Ownership, invariant and counterexample |
|---|---|---|
| C01 · card_catalog_load | Directory view, importer index, limits → staged generation and findings | Host owns staging. Scan direct children only. A damaged neighbor cannot remove a valid card. Test T07/T08 |
| C02 · card_definition_load | Bounded UTF-8 bytes and source label → parsed definition | Copy owned strings. Reject duplicate keys, NUL and truncated input before execution. T08 |
| C03 · card_definition_validate | Definition, edition, known IDs and packs → validated record | Pure. Reject ID collisions and incompatible fields. A missing pack removes only its relationship. T07/T08 |
| C04 · card_assets_discover | Folder entries and decoder capabilities → optional descriptors | Do not decode during duel evaluation. Reject ambiguous art and preserve gameplay. T23 |
| C05 · card_catalog_find | Pinned generation and stable ID → borrowed immutable record or absence | Never return an unrelated default. Test missing saved ID. T08/T22 |
| C06 · card_catalog_destroy | Released generation handle → cleared handle | Free after final reader. Cancel stale media callbacks. T22/T23 |
| C07 · card_database_build | Validated definitions, verified US layout and alias map → owned candidate tables | No global writes. Check range before multiplying offsets. Test U02/U03 at both limits |
| C08 · card_database_validate | Candidate tables and consumer limits → admission report | Cross-check index, name, text, stat encoding, capacity and reverse identity. Reject unused-but-reserved IDs. U02–U04 |
| C09 · card_database_install | Validated generation and expected current generation → active generation | Host safe point only. Reject stale publication or active duel. T22 |
| C10 · card_database_restore | Trusted baseline and selected ID → staged restored generation | Preserve other edits and backups. Never rebind an active session. M7 |
| C11 · lua_runtime_create | API version, budgets, capability allowlist → session-owned VM | One owner and protected calls. Clean partial failure. Close with session. T18 |
| C12 · lua_effect_load | Script bytes and local key → validated immutable descriptor | Registration has no live state. Reject unknown scope and unbounded output. T18 |
| C13 · lua_effect_check | Authorized snapshot and event → eligible or denied | Pure. Repeated queries do not spend LP or RNG. T11 |
| C14 · lua_effect_target | Snapshot, intent and candidate → admissibility | Validate identity and visibility. Recheck before resolution. A cost is not a target. T03/T13 |
| C15 · lua_effect_resolve | Frozen binding, step, accepted choices and snapshot → ordered proposed operations | Only C validates and commits. Reject stale replies. Roll back open work only. M6 |
| C16 · lua_runtime_destroy | Sole VM owner → cleared handle | Invalidate outstanding requests before cleanup. Test interruption and repeated teardown. T18/T22 |
| C17 · effect_registry_build | Catalog and verified native capabilities → candidate bindings | Preserve unknown native behavior. Reject multiple claims without relying on scan order. M4 |
| C18 · effect_binding_find | Manifest, definition and action context → immutable binding or absence | Respect action kind and table exceptions. Check presence and invocation agree. U05/U06 |
| C19 · effect_event_publish | Verified committed transition and occurrence ID → immutable event | Publish once at its rule window, regardless of UI suppression. T11/T12 |
| C20 · effect_observer_collect | Event and authorized source instances → eligible listeners | Separate identity from incarnation and preserve distinct occurrences. No automatic resolution. M3 |
| C21 · effect_binding_validate | Candidate, original mapping and evidence → approved or rejected capability | Unknown bypass blocks replacement. Compare accepted and denied paths. M4/M5 |

## Transaction example

For a paid targeted effect, C13 checks availability without changing LP. C14 filters candidates. The scheduler records the confirmed payment once at the verified timing point and issues a revision-bound decision. If the selected card leaves and returns, its old incarnation fails revalidation. Apply the declared target-loss policy. A Lua exception during C15 cannot refund an already committed cost or invoke a second resolver. Test the same sequence after checkpoint restore.

## Rollout

W01 records U01–U10. W02 supplies traces. W03 supplies identity. W04 exercises C01–C10 in isolation with synthetic tables. W05 owns transaction boundaries. W06 tests C11–C16 against fixtures. W07–W10 verify status, summon, chain and AI behavior. W12 qualifies C17–C21 in integrated play. W13 expands import coverage. W11 and W14 cover presentation and release. A smaller implementation is welcome when the same observations pass.
