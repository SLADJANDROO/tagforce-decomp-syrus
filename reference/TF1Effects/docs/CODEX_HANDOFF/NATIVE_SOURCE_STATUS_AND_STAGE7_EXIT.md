# Source status request and bounded stage7 exit — 5G10.93–94

Status: original EU REA disassembly + original MIPS execution with controlled
queue/DB/signal imports. No game observation or new public Lua primitive.

## 93: C0B88 is a bit request, not a proven movement

Source gate4D240 calls C0B88(side,position,2,1). C0B88 reads the word at
**10E52C + (side&1)*FAC + position*20**, equivalent to field record+40hex.
It compares `(word >> bit)&1` with the requested value:

- Equal: returns without writer or queue submission.
- Different: immediately calls **D8044(side,position,bit,value)**, then requests
  **CD700(2Ahex | player-bit15,position,bit,value)**. Arguments are halfwords.

D8044 sets the selected bit for nonzero value and clears it for zero, preserving
other bits. This happens BEFORE enqueue. A controlled CD700 return0 does not
undo that write; no meaning of that return value as success/failure is assumed.
Tests use only sides0/1, positions0/4/10, bits0/2/31 and values0/1. There is no
new public arbitrary-bit API or validation claim for other inputs.

Consequently the source-gate call requests **bit2=1**, not an established move
to any zone. No movement destination or author-facing semantic name is inferred.
Repeated producer calls with an already matching bit suppress another request.
That limited equality check is not generic once-per-turn or transaction logic.

## Command-space2A consumer

Original action switch **CD8C4** reads the low12 command bits from **10D0C0**,
then uses table **10A21C** (file10A27C). Slot2Ahex contains **CDB9C**,
whose instruction **0C035783** calls **D5E0C**.
This action-command space is distinct from the transport18/19hex protocol.

D5E0C decodes side from command bit15 and the following halfwords as
position/bit/value, then calls the same original D8044. Afterwards it invokes
**F7588(36decimal,0,0,0)** and clears **10D8CC**. The meaning/lifetime of the
F7588 request and the cleared state remain unassigned beyond these instructions.

Unlike the earlier stage7 gate, this consumer does NOT compare a source serial.
It readdresses the current position. A controlled metadata-change test still
writes bit2 there. This does not prove a real engine race: original queue/field
ordering must be preserved, not replaced by plugin retries or raw commands.
Replaying the consumer twice repeats its F7588 call even if the bit agrees.
Producer duplicate suppression therefore does not make consumer replay idempotent.

### Actual tests

`tests/test_native_source_bit_request_mips.py`:72 original-code producer/consumer
cases (2 sides x3 positions x3 bits x2 values x2 prior-bit states), exact queue
arguments, immediate write, duplicate suppression, consumer set/clear and signal,
metadata-change counterexample. CD700/F7588 are controlled; D8044 runs unchanged.
The command is copied to10D0C0 by an explicit controlled dequeue, not the native
queue. Original dispatcher mapping is hash-gated/asserted, not executed here.

`tests/test_native_stage7_source_gate_mips.py --native-request`:84 existing
physical/policy cases now additionally run actual C0B88/D8044; only CD700 endpoint
is controlled. This integrates the source gate through the immediate status
write and request. Default mode retains92's earlier boundary fixture.

## 94: bounded whole stage7 frame path leads to100

Post-scan code at4D754 checks context flags and byte6 target count. Later
branches include additional scans/native-card-specific effects; they remain
unexecuted here. At **4DB24..4DB34**, the observed exit writes
**10CF84=100decimal** and returns1 through the native epilogue.
It is not itself a frame pop or the end of the complete resolver lifecycle.

`tests/test_native_stage7_empty_path_mips.py` executes the original frame function
**4BA48 through its epilogue** at stage7 for24 explicitly limited scenarios:
- group1 skips the first both-player scan; byte6=0 skips target-related scan;
- DB FC150=1 rejects the initial source policy where position<11;
- DB FC108=0 bypasses later category1-specific native-card branches;
- depth1/2/4, side0/1, position0/11 and byte4 bit1 clear/set.

All reach stage100 with return1 and balanced SP. Active count **10CE60**,
phase **10CF88**, scratch **10CF8C/10CF90** and context bytes stay unchanged.
This is a complete execution of those selected function paths, not coverage
of every stage7 branch. It proves that reaching100 does not by itself release
those frames; later stages still own teardown. Nested phase save/restore and
actual transport/scheduler interleaving are not established.

## REA ledger (local/private)

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0 through local read-only PSPDEV objdump, network off.
All records complete/exit0/untruncated with unchanged original:

| Directory/file | Range | Evidence ID |
|---|---|---|
|93/rea-source-cleanup-request.json|C0B88..C0D40|ev_8ac7e8e7bab7671b34f74b0b6b1d6fbcfd704078e8fc26599fa408cfc653b837|
|93/rea-action-dispatch-table.json|CD870..CDA00|ev_81842640fcd54e8d1b08cba46194f6d8757752b5315fa12516d8ee423994ef6b|
|93/rea-bit-request-consumer.json|D5E0C..D5F00|ev_87d03de9e9a6e12f8887d633dcaab8156f522c34395620edc7af473b5e0c7197|
|93/rea-field-bit-writer.json|D8044..D8110|ev_4f55c768416169eef527e0f3e92fd000dc44a020865c27b2f0e444560e3f1e88|
|94/rea-stage7-postscan.json|4D734..4D9B0|ev_2e64424fbd6b6e8f0379593091dc632c179a915fe194badd7215c12baa6c2109|
|94/rea-stage7-state-transition.json|4DA18..4DB38|ev_24436e9ffee6cb8050bee3e5d71f2fb67e436f1b4ab044f1403d50524a5f0ed0|

Directories abbreviate `build/evidence/5g10_93/` and `5g10_94/`. Table words
are read locally and asserted against the hash-gated original, not uploaded.

## Reproduce / next obligations

```
python3 tests/test_native_source_bit_request_mips.py
python3 tests/test_native_stage7_source_gate_mips.py --native-request
python3 tests/test_native_stage7_empty_path_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Production plugin behavior remains unchanged. Next: stages100–103 and frame
release, remaining stage7 scans, meaning/lifetime of native signal/state and
nested phase/scratch ownership. Preserve the native queue, frame and callback
ordering; do not expose a generic bitsetter or Lua polling/event bus from this RE.

## 95–96 follow-up

NATIVE_FRAME_RELEASE_AND_ACTION39.md reconstructs/testing states100–104 and
the action39 bit-wait consumer. This narrows later teardown; record/queue
semantics, remaining stage7 scans and nested state ownership still remain open.
