# Host integration · 1.0.0

Scope is the [US fork at the reviewed revision](https://github.com/SyrusKyury/tagforce-decomp/tree/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f). Evidence below is static. No coverage, runtime timing or pointer lifetime is inferred from a declaration.

See [web deployment](WASM-ARCHITECTURE.md) for target status.

## First binding ledger

Line numbers refer to src/libduel_mgr at the pinned revision. Each row identifies a seam to investigate. The proposed conversion is deliberately separate from the observed call.

| ID | Observed site | Proposed adapter responsibility | Proof needed |
|---|---|---|---|
| H1 | dmgr_main.c 868–883 registers dmgr_host_cb and sets view and mode | Stage view separately from rules | Capture player, CPU and spectator views without private leaks |
| H2 | dmgr_main.c 929–944 maps recipes into indexed decks, starts decks then sets LP | Capture ordered seat mapping and LP. Preserve original call order in shadow | Compare both recipe permutations, initial draw and RNG cursor |
| H3 | dmgr_main.c 956–965 reads four C ints, runs manager dispatch, forwards to draw only when args[0] differs from 1 | Copy values synchronously before dispatch. Preserve manager-first delivery and suppression | Record both branches, nested callbacks and ordering |
| H4 | dmgr_event.c 893–901 uses UID, tag slot, packed locations and duel_card_by_uid | Resolve event-time card data into a bounded view before returning | Determine actual fields read, missing UID behavior and lifetime |
| H5 | dmgr_main.c 1026 and 1053 queries duel_must_answer | Publish a pending decision bound to the verified seat | Find the actual answer writer. A query alone proves no submission path |
| H6 | dmgr_main.c 295–313 and 383 queries finish and series result | Separate duel completion, series completion and rematch | Trace reward writer and repeat completion after simulated restart |

include/duel.h declares DuelCard.id as 13 bits and splits the instance key across owner and uid_hi. The globals duel, duel_chain, duel_summon, duel_special and duel_effects are search roots. Their declarations alone do not prove external access. Never squeeze custom definition IDs into the legacy field. A wider host lookup or verified session-local alias table is required. Reject unrepresentable decks before launch. Audit deck editor, saves, card art lookup and result consumers separately.

## Ownership and migration

1. W01 builds an unmodified control and an observation build. Record compiler, source SHA, edition, seed provenance and input fixture. Scan manager, draw and platform sources for imports, macros, address aliases, global accesses and indirect callbacks. Reconcile with linker symbols and reached traces. Mark unresolved assembly explicitly.
2. Capture setup and callbacks into a bounded queue. If it overflows, invalidate comparison and leave C running. Keep all borrowed data inside the callback. Test reentry. Never wait for script or media I/O on the scene thread.
3. W02 compares offline traces. W12 enables original, then shadow. Shadow owns no UI, persistent writes or authoritative RNG. Compare semantic events before presentation filtering. Missing observations mean incomplete coverage.
4. Deliver immutable views at committed revisions. Verify that every original reader observes the same revision. Queue choices with seat and revision. Restrict unverified tutorials and network sessions to original decks.
5. On shutdown invalidate outstanding decisions, detach callbacks and release views after readers finish. Activate pending catalog changes only between duels.

Require reader and writer inventories, solo and Tag traces, frame time measurements and rollback before promotion. H1–H6 are investigation sites.
