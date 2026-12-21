# 5G10.106 — Selected off-field reveal request

Implemented ctx:reveal_selected(), append-only operation28. Current validation:
static original EU analysis, controlled host Lua/C SDK/native handler tests,
and PSPDEV build (final results in CODEX_PROGRESS.md). Not game-proven.

```lua
return effect {
  target={zone="hand",player="self",count=1},
  resolve=function(ctx)
    ctx:reveal_selected()
  end,
}
```

Existing own static Hand/GY/Deck/Banished selection, exactly one native CardRef,
G0/G3. Native kind filters remain optional where previously supported; Banished
still has no kind filter. No new Fusion Deck selector, G1 selection or opponent
selector. The operation takes no extra arguments, raw IDs or coordinates; Lua
ctx.targets is not fabricated for off-field cards. Physical identity is kept
separate from the printed card ID. Consecutive requests/copies retain their own
native reference; no global last-revealed card or identity cache is added.

The native callback revalidates current owner/zone/reference/count/filter, then
calls existing effect_reveal_selected_off_field(ctx,0,zone). That SDK now uses
the105 checked selected getter rather than the unvalidated getter: descriptor
split serial, current count and selected mapping must agree before submission.
This extends the defensive same-ID/different-key check already added for Set.
The SDK itself can handle another player's reference; this Lua selector is
strictly own-zone. No backwards-incompatible getter change.

Submission is CD700(0x2B,physical_key,0,0). SDK failure stops following operations;
Lua argument/phase errors discard the unsubmitted reply. Explicit repeated
reveal calls are allowed, like repeated draw operations. This does not move a
card, choose another card, shuffle, activate it, expose its hidden descriptor to
Lua or install permanent/public-hand knowledge. A rendering completion receipt,
visibility duration and arbitrary composition wait are not implemented.

## REA/native evidence and counterexamples

Private original EU SHA256:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI/read-only local PSPDEV objdump; no upload, unchanged ELF type/hash.
Records in build/evidence/5g10_106, complete/exit0/untruncated/unchanged:

| Record | Range | Evidence ID |
|---|---|---|
| rea-reveal-producer.json | A13E0..A1470 | ev_1b17fb854f6c534d19819270b195edda524db49d2d55941b6af494ef3f45fd6e |
| rea-reveal-consumer.json | CFCB0..CFD20 | ev_5ddb48ba33cc5bf98b131dba5e54ba8b2d7beab83c1d0f0d23268181f581ea8d |
| rea-reveal-native-command.json | CB9A0..CBA20 | ev_ff4e9142bf3b183fb55611db597d2c2ec85ecc3dafc10fceac0dbe739ab415de |
| rea-reveal-dispatch.json | CDB90..CDBDC | ev_2b8664139a627044091e60e9ac21958d548ec7249af1a8c5cf3280a86299a929 |
| rea-command2b-handler.json | D6580..D6700 | ev_7d0330a4b2aa14f433b6aa2a8944bb9187f9ac35fb3a00cc20b77fa31af98e4f |

IMPORTANT evidence correction: filenames of the first three exploratory records
do not classify their code as command2B producer/consumer. A1434/A1438 and
CB9EC/CB9F0 pass literal2B to F7588, not CD700. CFCF8/ CFCFC pass literal2B
to48688. These are distinct namespaces and positive counterexamples to labeling
an operation from a matching immediate alone. They are not the cited command
reveal path. No card-name/registration identity is inferred from nearby code.

Actual command table entry at10A21C +2B*4 isCDBAC. CDBAC contains0C035960
(JALD6580), with NOP delay slotCDBB0. Handler D658C loads the first command
parameter from10D0C2 as halfworda1. D6590 sets event36hex, D6594 clearsa2,
D6598 JALF7588 (0C03DD62), delayD659C clearsa3 (00003821). D65A4 clears
10D8CC; D65A8..D65B0 restore RA/SP. There is no printed-ID lookup or card-zone
write in this handler. Physical-key meaning comes from the existing SDK/
selected-reference contract, not a claimed UI renderer observation.

Existing research/authoring_protocols_abi.json already records CMD2B->D6580->
libehsys notification36. This pass independently checks original dispatcher and
executes D6580. docs/COVERAGE_REGISTER.md retains a historical user-reported
C SDK reveal probe (f190c61d, installed hash not independently verified). That
report is not transferred to the new Lua bridge or current release.

## Reproducible tests

- python3 tests/test_lua_reveal_selected.py: real Lua/registry/scoped selector,
  16 G0/G3/player/zone positives; reindex, same-ID different keys/consecutive
  requests, optional Trap filter, wrong owner/key/zone/ref/count/arity, native
  failure and stop of following LP. Controlled SDK and physical resolver.
- python3 tests/test_selected_reveal_sdk.py: actual SDK, base getter and checked
  getter with disposable x86 endpoint stubs.16 valid requests, all four zones,
  both players, reindex, same-ID mismatch, empty bounds/missing operand/engine.
- python3 tests/test_selected_reveal_handler_mips.py: hash/table/JAL anchors,
  unchanged original D6580 for512 keys, event36/key/zero payload, stack and work
  flag writes. F7588 UI endpoint captured, not actual rendering. Dispatcher
  entry is statically checked, queue decode/whole dispatcher are not executed.
- Legacy authoring fixture, runtime/cost on/off variants,
  bash scripts/codex/run_checks.sh --full; make all.

This proves the bridge/request/handler contracts at the stated boundaries,
not native activation admission, actual card image presentation or gameplay.
