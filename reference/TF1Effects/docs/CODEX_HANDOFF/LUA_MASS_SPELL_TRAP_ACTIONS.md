# 5G10.107 — Two native mass Spell/Trap operations

Implemented Lua methods, append-only operations29 and30:

```lua
return effect {
  resolve=function(ctx)
    ctx:destroy_all_spells_traps()
  end,
}
```

The alternate operation is ctx:return_all_spells_traps_to_hand(). Each takes
exactly ctx/no extra arguments, requires RESOLVE and consumes one action-budget
entry. There is no target callback, player argument, arbitrary mask, source ID
or card coordinate accepted from Lua. Both players are always covered.
Existing scripts, per-family trigger scopes and old opcodes stay compatible.

The callback delegates existing effect_destroy_all_spells_traps(ctx) or
 effect_return_all_spells_traps_to_hand(ctx). SDK unchanged. It builds one mask
from occupied positions5..10 (S/T including Field zone10), bitspos+16*player,
then invokes one original mass helper with the actual effect context. This is
not N calls to single-card destruction, a new event dispatcher or synthetic
activation. Monster positions0..4 are never in the constructed mask. Printed
card type is not reclassified; the native zone and lower legality are used.

Source exclusion is physical: current card ID AND serial must match the source
context. Only that player's matching slot is skipped. Same-ID cards elsewhere
are included. If the original source has left or was replaced, its old context
does not exempt a replacement (even one with the same ID). If no source is
currently capturable, all occupied S/T/Field slots enter the mask. A Monster
source excludes no S/T slot. This preserves existing SDK behavior; no new
source-presence activation prerequisite is imposed.

Empty non-source mask returns TARGET_UNAVAILABLE and stops following operations,
as do missing-engine failures. Accepted requests allow later operations to be
submitted; earlier accepted native requests are not rolled back after a later
failure. A native request is not an affected-card count or completion receipt.
Native immunity/destruction/return replacements, gates and collector behavior
remain authoritative. New syntax is a primitive, not a complete Heavy Storm /
Giant Trunade card clone or their activation conditions. No game proof added.

## Worker phase safety

The existing current read-only snapshot pointer was under FIELD_QUERY despite
also representing the active invocation. Moved it beside the worker-local
building reply and set/clear it independently of FIELD_QUERY, including protected
OOM cleanup and shutdown. No game-memory pointer is passed to Lua. Each new
method checks the current snapshot's phase, so a function captured during
RESOLVE cannot later enqueue a mass operation from CHECK. No new pending-effect
global, coroutine scheduler or native phase is introduced. Runtime/cost flag
variants and error/allocation regressions are included in validation.

## Original EU evidence

SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI/local read-only PSPDEV objdump, no upload or modified ELF.
Records under build/evidence/5g10_107:

| Record | Range | Evidence ID |
|---|---|---|
| rea-destroy-mask.json | CA0C0..CA100 | ev_f874809bff417b9a20d39362353426bbbc4421dd0564394aad92fd03ba3d02c3 |
| rea-return-mask.json | CA5FC..CA640 | ev_18477cab73a76414e0e8c2d8c1e50be18b1b741b095726c57d8d13632f1f6c61 |
| rea-native-destroy-complete.json | 7837C..783B0 | ev_1e3acc3eef274348c2bbb6eefb3790586048e00b6d2329c399806903af7df20b |
| rea-native-return-complete.json | 81EB0..81EE4 | ev_c30478a063ab41baa21d39631b0d0856d9c2d40af257c6cc5536443971800a66 |

All complete/exit0/untruncated/original unchanged. Earlier short callback ranges
ended before the final SP delay slot; retained, superseded by complete records.
Only the identified wrappers/callbacks are claimed, not adjacent routines in
the larger wrapper ranges.

CA0C0 loads a2=14, CA0C4 jumpsC9D80 (08032760), delayCA0C8 loadsa3=2.
CA5FC loads a2=11, CA600 jumpsC9D80, delayCA604 clearsa3 (00003821).
Different destination AND flags distinguish destruction from return; do not
expose a raw destination flag dictionary or label every GY move destruction.

Original main rows at file101574 and1016F4 contain IDs4891 Tempesta Potente
and4910 Ritorno Totale with callbacks7837C/81EB0. Each calls4901C for its
native selected mask, forwards that result and original context to its wrapper,
then returns0 regardless of lower return. Lua SDK constructs its zone mask
itself; no borrowed collector pointer/selected CardRef is fabricated.

Counterexamples: both generic wrappers forward zero and Monster masks too.
They are not S/T validation functions; SDK/caller selection defines the set.
A wrapper returns the lower C9D80 result, while the original callback returns0.
Neither observation means all targets succeeded. Existing native batch/admission
C9D80 tests remain separate, with their own controlled legality/consumer limits.

## Reproducible verification

- python3 tests/test_lua_mass_spells_traps.py: real Lua, registry and real SDK
  (native mass endpoint controlled). Both methods, G0/G3, both controllers,
  live Spell/Monster source, Field slots, same-ID replacement, Monster exclusion,
  empty/engine/arity/phase failures, following LP and explicit consecutive methods.
  Captured method cannot execute from CHECK.
- python3 tests/test_mass_spells_traps_sdk.py: real SDK + actual field reader
  and source-identity capture with x86 native endpoints;24 requests, source at
  Monster/S/T/Field/offfield positions, both sides, identical-ID replacement,
  different-card stale context, empty/null/engine failures.
- python3 tests/test_mass_spells_traps_mips.py: original two callbacks and
  wrappers,32 mask/policy/entry cases, original row IDs, delay slots and exact
  context/mask/destination/flags.4901C mask collector andC9D80 are controlled;
  no native movement, replacement resolution or animation is executed here.
- Full sequential host suite, legacy extended SDK fixture, runtime/cost variants,
  make all and fresh extracted source build. Final results in CODEX_PROGRESS.md.

Current evidence is host/static + PSPDEV. No PPSSPP/ISO/profile accessed.
