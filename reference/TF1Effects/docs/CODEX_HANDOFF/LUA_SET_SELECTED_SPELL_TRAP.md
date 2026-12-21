# 5G10.105 — Selected own Hand/GY Spell or Trap Set

Implemented ctx:set_selected_spell_trap(), append-only operation27. Host/static
and PSPDEV validation; not a game observation. No PPSSPP/ISO/profile accessed.

```lua
return effect {
  target={zone="graveyard",player="self",count=1,kind="trap"},
  resolve=function(ctx)
    ctx:set_selected_spell_trap()
  end,
}
```

Also supports zone="hand", kind="nonfield_spell". Filter is optional; every
request independently checks actual type. Only a Trap or non-Field Spell is
accepted. A Monster or Field Spell cannot be Set by this method. Existing
kind="spell" includes Field Spells in the pool but the SDK rejects one at
resolution; use nonfield_spell to avoid that unusable choice. A filter does not
replace current physical-card/type/owner validation.

Exactly one native own-zone selection, G0/G3 only, RESOLVE-only, no extra
arguments, no raw card IDs, indices or fabricated ctx.targets field coordinates.
Native selector and scoped candidate registry remain unchanged. The SDK chooses
the first free own S/T slot5..9; full field fails. Feasibility only checks the
candidate pool, not all resolution legality. Method does not imply activation,
activation permission in the same turn, costs, face-up continuous placement,
shuffle or another effect's timing restriction. No G1 selection is introduced.
The existing103 Deck Spell method and104 phased Set/shuffle descriptor remain
separate and compatible. Deck/Banished descriptors reject this new method.

Queued-Set validation is shared with103: at most one selected Set in a worker
reply, independent of native movement timing. Duplicate Set or invalid method
use discards the unsubmitted reply. Native failure stops following operations;
earlier accepted native requests are not rolled back.

## Physical reference fix in existing SDK

An actual SDK fixture exposed that effect_set_selected_spell_trap used the
base physical resolver without checking whether its resulting zone descriptor
still carried the requested key. It could accept an inconsistent/stale mapping
in a controlled same-ID/different-key scenario. Other existing Deck helpers
already use checked_selected_entry for this check.

Added get_revalidated_selected_off_field_card_in_zone in tf1_api.h/.c around
that existing private helper. Generic Set now calls it, preserving the output
object on failure and verifying current bounds, entry and split serial before
native dispatch. No new serial encoding, parallel resolver or per-card patch.
Legacy C callers also gain this guard. The old unvalidated getter's contract
is unchanged. Its native resolver was not proved to produce this inconsistent
state in a real duel: this is defensive guard coverage, not a claimed runtime
regression observed in the game.

## Binary evidence

EU SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI/local read-only PSPDEV objdump provider, no external upload.
C440C producer ABI established in103: action41; packet source player/zone/key,
destination player/slot and face/flags. PSP EABI usesa0..a3,t0,t1,t2; delay slot
C4458 selects command41. Original producer executed unchanged for10240 cases
using Hand11/GY14,512 physical keys,both owners and all five S/T destinations.
CD700 is captured, not a game consumer.

Retained REA105 evidence, all complete/untruncated/exit0/original unchanged:

| Record | Range | Evidence ID |
|---|---|---|
| rea-set-zone-caller.json | 99868..99900 | ev_598258a36286c7117b675f8498dfe2de693a2eb670b0c57ff2b154e5b7c4fbe1 |
| rea-set-facing-caller.json | 86398..86400 | ev_fc9fb8b1d202eed2afa8f7211fd87a4c1f1b1350fa429f31f81c7652bd92cd24 |
| rea-set-caller.json | 89C70..89D10 | ev_fc28b48ed174de8b81ea20dba84452e33e76f56e3a17dc7147027e88052f7e14 |
| rea-set-caller-graveyard.json | 93B88..93C10 | ev_e2b2a19496109add56b21ac4a683cf2a57e826968a450e2365d32c06fe3e61c1 |
| rea-set-zone-caller2.json | 9FB00..9FB80 | ev_e3464bcc38c2e5a8cf2df8b23fb48895e3e46147251b8dff8181b18dfedae3a2 |
| rea-set-wrapper.json | BF7A0..BF810 | ev_87c42d6161bfc78ab70a2b752684e0964e7dbbb7a8a53d15819b7508d62b4651 |

998B8 setsa1=11;998C4 sett1=1;998C8 JALC440C, delay998CC sett2=0.
863C4 sets source14;863DC sett1=1;863E0 JALC440C,delay863E4 sett2=0.
89CC0/93BDC/9FB3C also use14; BF7EC uses13. These positive producer uses show
that Hand11/GY14 are real native origins. Counterexample: these cited callers
pass face1; they cannot be described as covered Set just from the shared opcode.
The103 original Drill caller F1B48 passesface0 fromDeck13. The new method
requestsface0/flags0 fromHand/GY through the same producer; consumer-side final
covered state, activation legality and replacement behavior remain unproved.
No card names/function boundaries are inferred from nearest registration rows.

## Reproducible tests

- python3 tests/test_lua_spell_trap_set.py: real Lua/registry/scoped selector,
  16 G0/G3/owner/zone/type positive cases; optional filters/reindex and wrong
  key/owner/zone/ref/count/type/arity, duplicate reply and SDK rejection.
- python3 tests/test_selected_spell_trap_set_sdk.py: unchanged actual generic
  SDK except guard fix, actual base getter and new checked getter;48 requests
  through x86 native-endpoint stubs, all first-free positions, full field,
  same-ID physical mismatch, missing operand/engine and output preservation.
- python3 tests/test_selected_spell_trap_set_mips.py:10240 original producer
  cases, native queue endpoint controlled; no consumer/admission/game proof.
- bash scripts/codex/run_checks.sh --full, legacy authoring fixture,
  python3 tests/test_5g5_runtime_context.py, make all.

User-visible placement/animation, G1 admission and PPSSPP behavior are not tested.
