# Native event 0x1E: a Graveyard-only name is unsafe — 2026-11-15

**Result:** exact native code `0x1E` is also emitted by the original hand-banish
helper. It is not a sufficient `sent_to_graveyard`, destruction, discard or
Fusion/Ritual predicate. This corrects the earlier GY shorthand in the event
inventory; it does not establish one new universal meaning for every 0x1E path.

## Actual REA instruction evidence

REA 6.9.0 now successfully invokes the existing PSPDEV `psp-objdump` via a local
range wrapper. No PRX loader admission was bypassed. The container runs with
`--network none --read-only` and a read-only project mount; only original module
addresses `+0xC39D4..+0xC3B18` are requested.

Retained Evidence:
`ev_c712327f3a3f84872aafeeb450e8be170fd6cc9cb8343336837f1b2ae95a496a`.
Local record: `build/evidence/5g10_70/rea-event-1e-disassembly.json`.
REA reports exit 0, complete and untruncated output, unchanged exact EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This is **real REA cross-disassembly evidence**, not a Ghidra decompilation.

## Original positive counterexample

The primary native registry at `+0x100644` binds Lightforce Sword (4808) to
resolver `+0x7F12C`. Its original call at `+0x7F260 = 0x0C030E75` reaches
`+0xC39D4`; the delay slot `+0x7F264 = 0x24060081` passes flags `0x81`.
D.D. Designator (5843), registered resolver `+0x964F8`, independently calls the
same helper at `+0x96694 = 0x0C030E75` with a hand entry (`+0x96698 =
0x24450120`) and flags 1.

The helper constructs a four-byte event payload from the actual descriptor's
9-bit serial and native player/flags, then submits a native command and event:

| Offset | Exact word | Observed operation |
|---|---|---|
| `+0xC39F8` | `0x94A20002` | read descriptor halfword at +2 |
| `+0xC39FC` | `0x90A30001` | read descriptor byte at +1 |
| `+0xC3A1C` | `0x304301FF` | retain 9-bit physical serial |
| `+0xC3A84` | `0x240300F0` | payload destination nibble becomes **15**, not GY14 |
| `+0xC3AB8` | `0x34420033` | native command opcode `0x33` |
| `+0xC3AE8` | `0x0C0335C0` | submit native command through `+0xCD700` |
| `+0xC3AEC` | `0x2405000B` | delay argument source zone Hand11 |
| `+0xC3AF0` | `0x8FA5001C` | reload captured opaque payload |
| `+0xC3AF4` | `0x0C02A7A5` | invoke original notification `+0xA9E94` |
| `+0xC3AF8` | `0x2404001E` | delay argument notification code **0x1E** |

This agrees with the existing private research and the C adapter
`effect_banish_selected_hand_facedown`: actual hand banishment, including
facedown flags, can publish raw event 0x1E. No online card description is needed
as a substitute for these native original calls and command arguments.

## Path-specific payload, physical subject and owner boundary

For **only helper +0xC39D4**, the zeroed four-byte payload construction is:

```text
serial9 | (target_player << 9)
        | ((target_player XOR (flags AND 1)) << 11)
        | 0xF000
```

Bits 0..8 identify the moved native card; bit9 is its player; bit10 is cleared;
bit11 is computed by the shown native XOR; bits12..15 are destination nibble15;
the upper halfword is zero. The source effect owner/card ID is not a generic
field in this payload. This model must not be applied blindly to another 0x1E
producer; its exact helper/operation provenance is part of the contract.

For a field card sent elsewhere, earlier paths can encode source location,
player/cause flags and destination differently. Consequently a Lua alias that
uses only `get_effect_event_code(ctx)==0x1E` would introduce false GY positives.
A custom observer would also require matching the captured native serial across
zone movement and preserving effect owner separately; a current field slot is
not adequate proof after the subject has moved.

## Compatible correction and tests

`include/tf1_chain.h` now introduces neutral `TF1_EVENT_NATIVE_1E = 0x1E`.
The historical `TF1_EVENT_SENT_TO_GRAVEYARD` remains a numeric alias with an
explicit warning that it is **not** a sufficient Graveyard semantic predicate.
No Lua alias, opcode, callback behavior or existing numeric ABI changed.

```sh
python3 tests/test_native_event_1e_counterexample.py
python3 scripts/codex/audit_native_event_1e.py \
  --original originals/gmodule/libduel_eng.prx
```

The test validates exact original instruction words, the two original registry
bindings, seven direct helper callers, path-specific serial/player/flags
boundaries and destination15 as a counterexample to destination14. A real C11
compilation asserts the old/new names remain numerically identical. Invalid
reference hashes are rejected. These results are **static/host-only**; they do
not establish native command completion or new trigger admission.

## Next safe extension requirements

1. Inventory every 0x1E producer's exact command/source/destination/flags rather
   than treating the shared number as a semantic event.
2. Locate the original collector/lifecycle point that admits new G1 observers
   while preserving native event buffers and replay. The selected-activation
   helper `+0x49ECC` alone is not that universal checkpoint.
3. Carry provenance and captured physical identity per request. Do not infer
   cause or owner from the current field, printed card type or a global latest
   notification value. Until then no new public GY/destruction event is enabled.


## Field-route follow-up: same code, two destinations

Independent bounded REA evidence `ev_d11ccf2123fe7d529113b69d4f281f0d5d14944cf3322d0a8c472678b7b9e2b5`
(`build/evidence/5g10_70/rea-field-1e-disassembly.json`, complete/exit0)
verifies original helper `+0xBF8E0..+0xBFA98`. It reads the moved descriptor
and source card ID, captures serial, sets payload bit10 to1, and computes bit11
from the native source-player/cause argument XOR. The destination field is
chosen by `+0xBFA24 = 0x12800003`: the nonzero native gate path selects15
(`+0xBFA30 = 0x2402000F`), otherwise14 (`+0xBFA34 = 0x2402000E`).
The underlying gate's full semantic cause is **not** assigned here. Both paths
ultimately reach raw notification1E at `+0xC0158`, delay
`+0xC015C = 0x2404001E`.

Only two direct calls reach this field helper: `+0xC01E4` and `+0xC0240`.
These are now included in the exact-word regression and audit JSON along with
the destination branch. This supplies a native GY14 positive destination and
banish15 negative destination under the **same numeric event**, strengthening
the requirement for provenance-aware filtering. It still does not identify all
destruction/release/discard causes or authorize an event subscription.

The field subject can already be gone when notification is processed. A safe
observer must retain the actual moved descriptor's ID/serial/player before the
move; querying the old field slot afterwards can resolve an empty slot or a
different physical card. The effect owner must remain separate from that
subject in each native request.
