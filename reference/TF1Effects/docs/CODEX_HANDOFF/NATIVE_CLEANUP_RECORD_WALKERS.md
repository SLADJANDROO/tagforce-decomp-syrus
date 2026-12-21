# Native cleanup record walkers and unlink — 5G10.97–98

Status: original EU REA disassembly and original MIPS execution. Native queue,
signal and byte-zero helper are controlled boundaries; allocator/game execution
is not claimed. No public raw record API or new Lua primitive is introduced.

## 97: C16C8 lookup and action37 use the same low-class group

C16C8(side,position,key,all) first invokes **DADC0**, which reads the list head
at **10E526 + side*FAC + position*20** and calls **DAAC8(head,key)**.
DAAC8 traverses8-byte records at **110C58 + 8*index**, with next index at+6.
It returns the first matching key whose class low nibble is **<6**, or0.
This is a read-only lookup, not the remover; the evidence filename containing
“removal-core” is a research locator only.

If no witness exists, C16C8 does not submit anything. Otherwise it requests:
`CD700(37hex | side-bit15, position-low8 | 0100hex, key-low16, all-low16)`.
It does not immediately remove records. Tests keep record bytes unchanged
through this producer. Original arguments are not general author-valid inputs.

Original action table10A21C slot37hex contains **CDC6C**, instruction
**0C034598**, calling **D1660**. The consumer decodes selector from the high
byte of its first argument and mode from the high byte of its final argument.
For the C16C8 encoding, selector=1 and final high byte=0:
- D16E8 tests selector<6;
- **D16EC bnezl branches toD1734**, which calls **D8F5C**;
- D8F5C skips class>=6 and removes matching-key class<6 entries.

Other encodings route to D8ED4 (class>=6 group) or D8FE4 (exact-class mode).
Those alternate paths are statically inspected but not exposed as a Lua API or
claimed fully exercised by this fixture. The final low argument0 stops after
first removal; nonzero continues through matching entries. Ordinary stage102
calls use1, so all matching low-class entries are selected.

### Corrected preliminary inference

The initial human-readable branch interpretation was inverted. First CPU case
(class0) actually selected records[1,2], disproving an expected empty removal.
Re-reading D16EC established the correct D1734/D8F5C target above. Original
instructions were never changed. The erroneous expectation was corrected,
and all mixed/high-only regressions retained. Diagnostic record:
`build/evidence/5g10_97/class-branch-correction.txt`.
This was an analysis/test-expectation correction, not a production game bug fix.

### CA8C8 is a separate descriptor path

CA8C8 creates a zeroed24-byte descriptor, stores its fourth argument as the
first halfword, and sets descriptor.byte2 bit0 to `(arg0 XOR arg2)&1`.
Its source mask is `1 << (16*side + position)`. It calls
**C9D80(descriptor,mask,14decimal,0)** and returns whether the selected mask
bit is present in C9D80's result.

The72 controlled cases cover sides0/1, positions0/4/10, xor operands0/1,
first-halfword0/6831 and zero/matching/other result masks. C9D80 is controlled;
its full movement/admission/destination contract is NOT reconstructed here.
Therefore CA8C8 is not labeled a neutral record remover or a proven zone move.
This keeps its role separate from C16C8's keyed list operation in102.

## 98: actual D8AE0 unlink and reference repair

The real walkers cache the next index BEFORE calling D8AE0. For a positive
selected record index, original D8AE0:
1. reads old next at **110C5E+8*index**;
2. clears the selected8 bytes through F7644;
3. repairs matching head/next references to that cached next by scanning:
   - both sides,12 indexed head entries each at field stride20, offset3Ahex;
   - two auxiliary heads **10C66E/10C682**;
   - physical-index metadata heads **11045A+4*i**, i=1..511;
   - record-next fields **110C5E+8*i**, i=1..511.

Only equal references change; unrelated aliases remain. Index0 is outside the
last two scans, while511 is included. Tests check both boundaries explicitly.
No free-list allocator, generation increment or reserved-index safety contract
is inferred merely from the8-byte zeroing. Input0/raw arbitrary indices are not
an author API.

Adjacent matching nodes are safely traversed because the next index was cached
before the removed node was zeroed. The actual test removes three adjacent low
records and verifies the head points to the preserved high-class fourth record.
A mixed list tests aliases on both sides and outside the traversed owner list.
This native global repair must remain authoritative: retaining raw record
pointers/indices across removal or substituting a local unlink would be unsafe.
No source serial revalidation occurs in this keyed list operation; the native
caller and list lifetime still own the source/target ordering contract.

## Actual test coverage

```
python3 tests/test_native_cleanup_records_mips.py
python3 tests/test_native_cleanup_records_mips.py --native-unlink
bash scripts/codex/run_checks.sh --full
make all
```

Default: actual C16C8/DADC0/DAAC8, D1660 and D8F5C; D8AE0 captured at its
boundary.64 class0..15/side/position cases plus empty/high-only/wrong-key,
mixed/adjacent and first/all cases. Low keys selected, high classes preserved.
Also72 separate CA8C8 descriptor/mask cases with C9D80 controlled.

Native-unlink mode repeats selection with actual D8AE0 and its complete scans.
Only F7644's8-byte zeroing, CD700 and F7588 are controlled endpoints. The
command is placed into10D0C0 by an explicit controlled dequeue; the native action
queue/dispatcher is not executed. Standard EXT executes unchanged on CPU24Kc.
F7588(36,0,0,0) and10D8CC clear are checked, without assigning game semantics.
Earlier102 fixture still captures C16C8/CA8C8; these are separate full-code
fixtures, not a single complete live cleanup/allocator run.

## Genuine REA ledger

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0; local read-only PSPDEV objdump, network disabled.
All records in `build/evidence/5g10_97/`, complete/exit0/untruncated/unchanged:

| File | Range | Evidence ID |
|---|---|---|
|rea-source-cleanup-adapter.json|CA8C8..CAAB0|ev_519071f0b6d7fccd5183b96b94f30c6817ddb7dffc345bde2a2b4be244b2d498|
|rea-cleanup-record-adapter.json|C16C8..C1840|ev_c88d0bd313364ff4d28373eb76894d4f4e7f8f3f70c0c33ff2e232b1e89d80bb|
|rea-record-removal-core.json|DADC0..DAF0C|ev_e4dbe2fcda5f836d4914d413f77dd428b9bb0df9e672d905667f4edad50ea887|
|rea-record-key-search.json|DAAC8..DAC08|ev_64c57d0d429bed3ffbf430266b87bc1bce0ef215967ddc0f7ea164a1e66ee4b3|
|rea-action37-consumer.json|D1660..D1794|ev_d7d0b2f22ddde56d36f675b9ca58f08ed8db56b40d8f0de8e74308ed3de65544|
|rea-record-removal-walkers.json|D8ED4..D90D0|ev_4c90f4f1d30e3a1242ddebe2a09095035b785fb392f506e9c0d2dedebb843c15|
|rea-record-unlink.json|D8AE0..D8C60|ev_e25ef17eb50470d64cb6a326b1397c206e9e8211e4c1522f5472609ca916808d|

Record/unlink execution logs are in97 and98 respectively;98 reuses the same
original97 disassembly. Original action table/call words are read locally and
hash-gated; no game material uploaded or bundled into the source ZIP.

## Consequences and next work

C16C8 is a low-class keyed cleanup adapter, not “remove all source-bound effects”:
class>=6 relations use the existing distinct source-bound path (SDK offset C15C4).
No regression in that SDK is demonstrated here. CA8C8 remains a separate
operation with C9D80 unresolved. Allocation/index reuse, exact class/duration
semantics, busy/queue ownership and remaining stage7 scans stay open before
exposing composed persistent Lua modifications or overlapping continuous sources.

## 99–100 follow-up

NATIVE_MASKED_ACTION_AND_ADMISSION.md executes the C9D80 outer orchestration
and actual per-position admission/5395 record guard. CA8C8's downstream core is
now narrowed, but full C7B2C/C9564 routing/replacement remains unexecuted. No
zone-delivery or rollback contract is added from this evidence.
