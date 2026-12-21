# Consegna storica

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## codex-start-here

# TF1Effects — Porting handoff to Codex

## Current continuation — 5G10.196 (2026-11-18)

The67 handoff notes below are historical. Read the roadmap in the required
order, then [CODEX_PROGRESS.md](../CODEX_HANDOFF/CODEX_PROGRESS.md),
[RAPPORTO_5G10_179.md](RAPPORTI_175.md#rapporto-5g10-179) and
[NATIVE_POST_MOVE_G1_AND_FIFO.md](../CODEX_HANDOFF/NATIVE_POST_MOVE_G1_AND_FIFO.md).

Latest addition196: original G1 dispatcher reaches6550 callback F15D0 in
20 host checkpoints, producing native FIFO packets0x33 and0x36. See
[RAPPORTO_5G10_196.md](../../RAPPORTO_5G10_196.md).

Latest additions192–195:136 focused scenarios identify command29 table entry
CDB8C ->D1D80 and execute GY/banish reference lookup,reorder,consumer stages,
ring and stage3->actual FIFO->consumer composition. Counts remain unchanged:
this is source reorder,not banishment. High-bit tests correct an earlier prose
error:descriptor bits22..29 plus ownerbit13 preserve the full9-bit reference.
See [NATIVE_COMMAND29_SOURCE_REORDER.md](../CODEX_HANDOFF/NATIVE_COMMAND29_SOURCE_REORDER.md)
and [RAPPORTO_5G10_195.md](RAPPORTI_175.md#rapporto-5g10-195). UI/imports remain controlled;
no full effect-resolution/game proof.

Previous additions188–191:262 focused cases execute selection getter47820,
operand helperA300C/A2E18,requestC45C8 and stage3 up to originalCD700 FIFO.
Initializer470F0 now executes B8BC8 enumeration;UI/classification/zero imports
remain controlled. Getter miss is one-past-count,notNULL;inline masks differ
from packet fields. No consumer29 or effect mutation proof. See
[NATIVE_SELECTION_OPERANDS_AND_FIFO.md](../CODEX_HANDOFF/NATIVE_SELECTION_OPERANDS_AND_FIFO.md)
and [RAPPORTO_5G10_191.md](RAPPORTI_175.md#rapporto-5g10-191).

Previous additions184–187:1534 focused scenarios compose original E0C90/E0F04
and effective-ID getter DF3F0 into6550 condition and G1 admission. Two admitted
same-ID physical actors are also promoted by original4DE54,with owner/key/all48
entry bytes preserved. Imported catalog FC150/FC108/FC0F0 and24-byte copy remain
controlled. Additional187 directly executes slot4 A5A54 stages0–3 with UI/selection/A300C
controlled. No complete prepare/resolve proof. Read
[NATIVE_FIELD_RULE_G1_PROMOTION.md](../CODEX_HANDOFF/NATIVE_FIELD_RULE_G1_PROMOTION.md)
and [RAPPORTO_5G10_187.md](RAPPORTI_175.md#rapporto-5g10-187).

Previous additions180–183:542 focused original-MIPS scenarios. D8914 and B8C28
now execute originally in the183 condition/admission test,including original
callback lookup306 -> B64DC and GY candidate append B88B4. Inner rule queries
E0C90/E0F04 and imported classification FC0F0 remain controlled. Candidate
count is restored but array writes persist,including saturated cell511 writes.
See [NATIVE_G1_CONDITION_QUERIES.md](../CODEX_HANDOFF/NATIVE_G1_CONDITION_QUERIES.md)
and [RAPPORTO_5G10_183.md](RAPPORTI_175.md#rapporto-5g10-183). Still no prepare/resolve proof.

Previous additions160–179: twenty binary RE steps,1041 focused scenarios.
Original FIFO transports22/60/2D/45 through five synthetic source-zone paths
into original Special phase9 and native G1 pending insertion. Native condition
6550 still uses controlled D8914/B8C28 queries; pending is not resolve or game
proof. Source-array deletion,field gates,record selection and S/T placement
have bounded MIPS tests. The169 alias counterexample selects a post-compaction
array cell; cleanup free remains controlled,so this is not a proven game bug.
Product C/Lua unchanged; no new public events or summon-method classification.
Current user scope is binary RE with REA, host tests and PSPDEV builds; PPSSPP/
ISO/profile interaction is excluded. Build success is not current game proof.
All-event/all-primitive coverage and reliable Fusion/Ritual provenance remain
incomplete. Previous milestones/release hashes and remaining limits are retained
in the progress/coverage ledgers; do not restart from67 or infer runtime success.


**As of 2026-11-14: milestone 5G10.67 source ready; PPSSPP/PSPDEV verification for this milestone pending.** The last *specific* native-runtime confirmation was Normal/Flip/Special and Standby in earlier milestones; 5G10.66 received an informal user smoke-test only. Do not read the new 5G10.67 host tests as PPSSPP confirmation.

## What you have
- Full **5G10.67 source tree** and active HERO vanilla sample scripts, PSP build rules, historical reports, host tests, native MIPS helpers, and included upstream library files.
- All **22 original PRX files** from the user-provided original game extraction, in `originals/gmodule/`, plus the binary `originals/database/` files. The critical EU `libduel_eng.prx` hash is `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
- In the **PRIVATE COMPLETE** edition: `originals/USER_SUPPLIED_ORIGINAL_SELECTION.zip`, the exact full source upload with `card/`, `database/`, `duel/`, `duelsys/` and `gmodule/`. Extract only if research needs extra original assets.
- Guidance in `AGENTS.md` and `docs/CODEX_HANDOFF/`, plus original milestone reports.

## Immediate commands (Fedora/Linux)
```bash
python3 scripts/codex/verify_handoff.py
make stage-cards
make -n all
# If installed: host C compiler + Lua 5.4 development files
python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_5g10_67_reject_observe.py
# PSPDEV/Docker (requires Linux/AMD64 image and running Docker daemon)
make all
```
`make all` must be launched from the root (the directory containing `Makefile`). It builds a PRX and stages five vanilla Elemental HERO scripts and two historical custom card directories. The original PRXs are **research references**, not the output of `make all` and are not copied to the PPSSPP plugin directory.

## PPSSPP on Fedora
Install **the entire** `release/PSP/PLUGINS/TF1Effects/` tree (including `TF1Effects.prx` and `cards/`) into the PPSSPP sandbox's PSP/PLUGINS tree, backing up the previous known-working build. Read `TEST_RAPIDI_PPSSPP_5G10_67.md`: only three initial tests. PPSSPP Flatpak log usually lives at:
`$HOME/.var/app/org.ppsspp.PPSSPP/ppsspp-debug.log`.

## User-provided ISO and autonomous PPSSPP testing
The user **will manually put their own EU game ISO beside this `Makefile`**, in the project root. That ISO is intentionally **not included** in the handoff. Codex is expressly authorized to locate that local ISO, run PPSSPP (including Fedora Flatpak where applicable), build/install the plugin, run real duels and inspect logs **autonomously**. Preserve existing saves/settings and the prior working PRX; do not fetch a game image online, upload it, alter it in place or add it to release archives or Git.

This changes the validation workflow: **try runtime testing yourself** before asking the user for help. See `AGENTS.md`, `docs/CODEX_HANDOFF/TESTING.md`, and the autonomous-testing section in `docs/CODEX_HANDOFF/CODEX_NEXT_PROMPT.md`.

## Start research here
- `docs/CODEX_HANDOFF/STATUS_AND_ROADMAP.md`: exact validated vs unvalidated functionality.
- `docs/CODEX_HANDOFF/NATIVE_RE_MAP.md`: original PRX hash, offsets, event map, original collectors and pending reverse engineering.
- `docs/CODEX_HANDOFF/KNOWN_BUGS_AND_GUARDS.md`: hard-won failures and architectural invariants.
- `docs/CODEX_HANDOFF/TESTING.md`: tests and next three PPSSPP steps.
- `docs/CODEX_HANDOFF/BINARY_PROVENANCE.md`: inventory, hashes and private-asset handling.
- `docs/CODEX_HANDOFF/CODEX_NEXT_PROMPT.md`: ready-to-paste first task for Codex.

## Missing source material
The user-provided original selection is **not a full game ISO** and contains **no EBOOT.PBP**. The user will separately supply an ISO in the project root at execution time; do not expect it inside this ZIP. PSPDEV toolchain, a running PPSSPP process, the user's emulator installation, runtime logs, saves and any built PRX were not included in the handoff. Do not pretend otherwise.

---

## readme

# 5G10.10 — Summon Route Reverse/Probe (diagnostic)

**Start here:** [`README_5G10_10_SUMMON_ROUTE_REVERSE.md`](NOTE_DI_VERSIONE.md#readme-5g10-10-summon-route-reverse).
This release probes four previously verified original callsites. It does not yet
change the limited Group 1 `monster_summoned` event semantics.

---

> **5G.10.1:** per correzione warning PSPDEV vedi `README_5G10_1_COMPILER_WARNINGS.md`.

# TF1Effects 5G.9 — Generic Lua Effect Registry

**Nuovo:** più carte originali e nuove carte TOML con effetto Lua,
selezione nativa R5 riutilizzata, costi per attivazione separati.
Leggi [`README_5G9_GENERIC_LUA_ENGINE.md`](NOTE_DI_VERSIONE.md#readme-5g9-generic-lua-engine).

**Baseline PPSSPP:** 5G.8.6 (Dian Keto con condizioni, costi,
selezione e casi negativi). **5G.9 è da collaudare in PPSSPP.**

Compilazione invariata: `make all`. Test host: `make batch-check`.
Report startup console 5H.0 incluso, nessun popup.

---
