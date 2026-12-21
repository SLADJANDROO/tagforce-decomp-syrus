# Special queue audit, 2026-11-14

Evidence type: **static instruction checks**, using the exact EU SHA256 in
`BINARY_PROVENANCE.md`. No new runtime observation or summon-method label is
established here. Original assets remain local.

## Reproduction

```bash
python3 tests/test_native_queue_inventory.py
python3 scripts/codex/inventory_native_queue.py \
  --original originals/gmodule/libduel_eng.prx > build/evidence/native-queue.json
```

The stdlib-only inventory reads ELF32 section headers and scans `.text`, whose
module address is zero, file offset is `0x60`, and size is `0xFA218`.
It finds **146 aligned direct JAL instruction words** targeting `+0x49E40`.
This count excludes data and relocation tables. Indirect calls and code/data
ambiguity inside `.text` require additional analysis.

The bounded 96-byte window before each call contains `lui *,0x1020` only for
the known site `+0x200A0`, at `+0x20078` (`0x3C031020`). That prefix matches
code 8 plus Group 1 in this request format. This bounded search does not prove
that other callsites cannot construct code 8 dynamically or earlier.

## Why the current Special observer misses subjects

The hooked `+0x200A0` site is downstream of a native per-card admission
predicate inside the state-machine function beginning at `+0x1F324` (prologue
word `0x27BDFFE0`). The final-state path contains:

| Module offset | Original word | Static meaning |
|---|---|---|
| `+0x1FD48` | `0x104000D7` | `beqz v0,+0x200A8`: earlier predicate skips queue |
| `+0x1FD64` | `0x00001821` | clear `v1` in a branch delay slot |
| `+0x1FD74` | `0x240419EF` | compare candidate ID with `0x19EF` |
| `+0x1FD78` | `0x10440060` | matching ID takes predicate at `+0x1FEFC` |
| `+0x1FE94` | `0x10000021` | unmatched comparisons branch to `+0x1FF1C` |
| `+0x1FE9C` | `0x24030001` | positive predicate sets `v1=1` |
| `+0x1FF1C` | `0x10600062` | `beqz v1,+0x200A8`: negative skips queue |
| `+0x20078` | `0x3C031020` | code-8 Group-1 request prefix |
| `+0x2009C` | `0x8FA6001C` | original payload loaded into `a2` from stack |
| `+0x200A0` | `0x0C012790` | JAL to native queue `+0x49E40` |
| `+0x200A4` | `0x304501FF` | delay slot masks original serial into `a1` |

The positive predicate and default no-match branch are static positive/negative
examples for reaching this queue, not observed gameplay examples. Existing
`tf1_fusion_trigger_probe` redirects eligible custom/override IDs at the
`+0x1FD74` comparison to an established positive native predicate. It does not
make every original monster a candidate.

Consequently, the current Special-other observer sees a subject only when that
subject reaches this native enqueue. The limitation is broader than a missing
Fusion/Ritual label: a successful Special Summon of a monster whose own native
predicate does not enqueue here can remain invisible to observers. Do not
blanket-enable that native predicate for every card: doing so risks changing
original effects and admission.

## Required next evidence

Trace the state transitions leading into `+0x1F324`, including the source
record at module `+0x10D0A4` and phase byte `+0x10D0BC`, without assigning them
method semantics. Identify a successful-summon checkpoint independent of
whether the summoned card owns an effect, preserve the state transition and
the original callback path, and compare a native positive against an unmatched
normal monster in PPSSPP. Revival of a Fusion monster remains a negative
example for any future Fusion classification.

Capstone 6.0.0 was used locally for selected instruction decoding; its generic
MIPS decoder stops at unsupported Allegrex opcodes in a linear stream unless
`skipdata` is enabled. The inventory and regression above use exact words and
do not mistake skipped bytes for analyzed instructions.


## 2026-11-15 origin-field follow-up

See [NATIVE_SUMMON_ORIGIN_AUDIT.md](NATIVE_SUMMON_ORIGIN_AUDIT.md). Actual REA
cross-disassembly and exact-word tests now cover constructor219D8, wrapper21BE4,
Polymerization/Ritual/revival/Deck examples, working-record phase versus route,
and payload transfer. Byte+9 is a processed release-list counter, not a summon
method enum; both Fusion and Ritual original paths share low flag1. The source
caller high16 at record+6 is absent from the generic queued code8 payload.
No global-state runtime getter or Fusion/Ritual Lua label was added.
