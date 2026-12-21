# AGENTS.md — TF1Effects / Codex instructions

## Context and authority
This repository is a research/implementation handoff from TF1Effects milestone **5G10.67 (2026-11-14)**, targeting *Yu-Gi-Oh! GX Tag Force 1, EU PSP* with PSPDEV and PPSSPP. This is **not** a validated final release. Read `CODEX_START_HERE.md` and `docs/CODEX_HANDOFF/STATUS_AND_ROADMAP.md` BEFORE changing code. Use original PRX bytes provided in `originals/gmodule/` for static binary checks. Keep the user-supplied game files private.

## Mandatory engineering constraints
- Keep the main user workflow **`make all`** without extra build flags; it must produce `build/TF1Effects.prx` and stage the entire `release/PSP/PLUGINS/TF1Effects` tree, including five current HERO vanilla scripts.
- PSPDEV runs via Docker (`pspdev/pspdev:latest`, `linux/amd64`); Python stages card files on the **host after** the PSP build. Do not move host Python into the PSPDEV container without checking its availability.
- One card's numeric ID is stated **only in its `card.toml`**. Semantic `hero-*` folders; `effect.lua` contains no duplicate `card_id`. Use schema_version 2 and `mode="vanilla_effect"` for original card effect overrides.
- Lua `on={EVENT.NORMAL_SUMMON, ...}` is OR with exact native codes. Use `observe={normal="self|other|any", flip=..., special=...}` with independent scopes. Legacy `observe="other"` is **Normal-only**. Do not silently break old cards.
- `self`/`other` require **physical monster identity**; two copies of same card ID are different instances. Keep actor identity separate from the G1 effect owner, carried per request, not in a global `last_summoned` singleton.
- Preserve the native game's original behavior: G1 registration, original collector, branching, trampoline/rollback, and existing vanilla monster effects. Avoid replacing native triggers with an independent event dispatcher. Preserve MIPS delay slots, relocation-aware JAL checks and side effects.
- Do not invent Fusion/Ritual provenance from printed card type or generic code `0x08` (Special Summon). No symbolic `EVENT.FUSION_SUMMON`/`RITUAL_SUMMON` until true origin is proven in native paths and PPSSPP.
- Preserve runtime safety on missing optional hooks. An uninstalled optional `other` observer MUST NOT disable already-working self Normal/Flip/Special/Standby/End broker readiness.
- Console logging only, no PPSSPP overlays/popups. Keep `sceKernelPrintf` to small numbers of format parameters (PPSSPP shows `UNIMPL fmt` with large format strings).
- Prefer simple reusable code and native mechanics; avoid dead/duplicate features, generic hard-coded magic guesswork, or per-card MIPS patches.

## Test and evidence rules
- First run `python3 scripts/codex/verify_handoff.py`, `make stage-cards`, `make -n all`. Then `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx` and `python3 tests/test_5g10_67_reject_observe.py` (host dependencies required). Follow `docs/CODEX_HANDOFF/TESTING.md` for more.
- Host tests simulate parts of G1. A native enqueue `0x49E40` or passing host Lua tests does NOT establish admission/callback/resolve in actual PPSSPP. Mark runtime results separately: **PPSSPP-proven / user smoke tested / host-only / static hypothesis**.
- Ask for the user's real PPSSPP `ppsspp-debug.log` and `make all` output to diagnose any runtime issue. Limit new manual tests to **2–3 discriminating steps** per milestone. Provide stable logs and the expected LP change.
- Before editing PRX offsets, check exact hash and EU region. This project only has EU reference binaries; other regional releases need independent relocation/address validation.

## Explicit autonomous PPSSPP test authorization and local ISO
- The user **will place their own Yu-Gi-Oh! GX Tag Force 1 ISO in the project root next to `Makefile`**. It is not bundled with this handoff. Find the actual local `*.iso` file at execution time; do **not** assume a name or download a copy. Verify game/region before relying on existing EU offsets.
- You are **authorized and expected to control PPSSPP autonomously** for real duels, not merely ask the user to test. Discover Fedora/Flatpak PPSSPP, build with `make all`, back up the previous plugin, install `release/PSP/PLUGINS/TF1Effects/`, launch the user's local ISO, run targeted normal/flip/special/battle experiments, collect `ppsspp-debug.log`, and iterate on the implementation.
- Prefer automated GUI interaction, reproducible test decks/savestates and logs. Protect the user's existing PPSSPP configuration and saves with a backup or isolated test profile. Runtime results must be personally observed in PPSSPP to count as proven; record failures and missing environment capabilities faithfully.
- **Keep the ISO and game binaries private**: no uploads to remote services, no committed game images, no inclusion in release ZIPs. Ensure `*.iso`/`*.cso` are ignored. Never modify the original ISO in place. If the ISO is absent or PPSSPP cannot be driven from the current session, keep working on static/host tasks and state the exact blocker.

## Project map
- Native producers / observers: `src/tf1_normal_observe.c`, `src/tf1_normal_trigger_probe.c`, `src/tf1_flip_trigger_probe.c`, `src/tf1_standby_trigger_probe.c`, `src/tf1_end_phase_trigger_probe.c`.
- G1 registry & broker: `src/tf1_registry.c`, `src/tf1_multi_trigger_probe.c`, `src/tf1_lua_native.c`.
- DSL parser & Lua API: `src/tf1_lua_engine.c`, `include/tf1_lua_native.h`.
- PSP hooks and readiness: `src/main.c`, `src/*_bridge.S`.
- Packaging/manifest: `tools/stage_cards.py`, `src/tf1_card_manifest.c`, `Makefile`, `Makefile.psp`.
- Active sample cards: `examples/5G10_67_scoped_observers/cards/`.
- Original binaries: `originals/gmodule/libduel_eng.prx` and other modules; `originals/database/`.
- Read all `docs/CODEX_HANDOFF/*.md`, plus the existing latest `RAPPORTO_5G10_67.md`, `README_5G10_67_SCOPED_SUMMON_OBSERVERS.md` and historical reports, as needed.

## Prioritized next milestone (do not claim implementation before tests)
1. Get an actual **5G10.67** PSPDEV `make all` and minimal PPSSPP proof of (a) Avian Normal self, (b) Clayman Flip other, (c) Burstinatrix Special other via a known native route; investigate partial Special coverage.
2. Research all native Special producers and the source/origin metadata for Fusion, Ritual, revival, Deck and other real methods. Build comparative evidence with positive/negative examples and preserve native G1 semantics.
3. Extend safe physical `self`/`other`/`any` support to more event families only when they expose subject and owner reliably. End/battle remain runtime-unproven as of this handoff.
4. Expand host regression, installer/MIPS checks and failure isolation; only then stage new real-game PPSSPP tests.

## Binary policy
`originals/` contains assets that **the user furnished in a previous conversation**. The code project may be migrated privately, but do not publish these game modules/assets or push them to a public Git repository. `originals/.gitignore` excludes them by default. The full original user-provided archive is only inside the **PRIVATE COMPLETE** edition, and unpacking it is optional.
