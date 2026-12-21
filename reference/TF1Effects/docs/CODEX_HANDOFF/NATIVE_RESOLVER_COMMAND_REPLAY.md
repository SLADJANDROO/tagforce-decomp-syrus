# Native resolver command replay — 5G10.89–90

Evidence level: original EU disassembly through REA and original MIPS execution
with explicit controlled imports. No PPSSPP or actual transport backend executed.
This extends the 87–88 continuation investigation; it adds no public Lua API.

## Dispatch and completion, 89

`EFB1C` reads a command through `F69F8` into `10C6D0`. Bit0 at `10C9D0`
blocks readback entirely. A positive read result invokes `EF910(command,0)`
and dispatches codes below32 through the original table at **10A5D0**
(original file **10A630**). Table slot `0x19` contains **F0328**; slot `0x18`
contains **F01FC**. These are command-space hex values, unrelated to Lua worker
operation19 decimal or native event codes with the same integers.

At **F0328**, completion command `0x19`:

1. Clears **10CF88**, including when the received buffer is short.
2. Tests the total positive read length in `v0` against **24**, not an exact
   payload length. `EF910` preserves `v0`; original instructions and CPU tests
   confirm that this is still the `F69F8` result.
3. For length>=24, reads active count **10CE60**. Count>=2 copies48 bytes from
   `10C6D2` to `10CCE0 + 24*(count-2)`; otherwise copies24 bytes to
   `10CCE0 + 24*(count-1)`.
4. Returns1. It does not invoke slot0 or increment stage **10CF84**. The
   original stage6 frame path must later observe zero phase and advance.

The completion destination is derived from active COUNT, not the producer's
index **10CE64**. The sender/receiver must therefore retain coherent active
frame topology. That lifetime guarantee is not reconstructed by these tests.

### Actual envelope and accounting

`EFA80` packs a16-bit command, optional16-bit second argument (omitted for-1),
and payload bytes via `F7650`. For the completion producer `2F7B8` state2,
24/48 frame bytes become **26/50 command bytes**, respectively. Tests execute
both original producer and original encoder, not a replacement serializer.

`EF910` increments on send and decrements on receive a four-bit field in
`10C9D0`, mask **00078000**, for listed commands including18/19hex. The update
wraps modulo16 and preserves unrelated bits. This is accounting, not durable
storage acknowledgement: `2F7B8` returns1 even when controlled `F68AC` returns0.
No transport/online meaning is assigned to this field or to its wrap behavior.

### Controlled counterexamples and preconditions

Received total length23 causes no frame copy but still clears phase. Length24
can copy24 bytes despite containing only22 payload bytes. At active count2,
length26 still selects48 bytes. Tests prefill the unread staging remainder with
A5 and observe those bytes copied. They do NOT claim that the real transport
accepts malformed commands or that native valid traffic violates these shapes.
There is no new native patch, public raw command API or invented security claim.

Valid original cases are26 bytes/count1 and50 bytes/count>=2 with sender index
count-1. Count0 and arbitrary indices are outside the tested valid contract.
A generic plugin continuation must not invent lengths, change frame topology,
retry a completed command or treat submission return as durable completion.

## Preparation and admission, 90

Command **0x18** at **F01FC** reads a16-bit index from `10C6D2`, stores it in
**10CE64**, and copies24 bytes from `10C6D4` into
`10CCE0 + 24*index`. A normal encoded input is **28 bytes** including command
and index. This command path does not itself perform an index/length validation
before that copy. Tests supply only coherent inputs at indices0/1/3.

For context byte4 bit1 clear, preparation checks `FC150` and calls **486FC**.
The test fixes `FC150=1`, skipping the separate object-marking branch; **486FC
is controlled**, so its full effects remain unresolved. Then original **65BF0**
runs. On nonzero result, `F02FC..F0324` resets protocol byte **10C9DF=0** and
sets **10C9D1 bit6**, preserving other flags. On zero, `F02E0..F02F0` requests
`EF8DC(0x19,0,0,0)` instead. That rejection path is captured at the helper;
the helper's encoder/backend is not executed in this preparation test.
Preparation leaves phase **10CF88** unchanged and never invokes slot0 itself.

Copy/setup occurs BEFORE admission. Rejection is not proof of transactional
rollback; do not compose arbitrary costs/targets assuming no prior side effects.

### Verified portions of 65BF0

- Context byte4 bit1 returns0 immediately.
- Native **49808** queries row via48D74 and requires a nonnull row+4 slot0.
  It tests callback existence, not the callback's effect condition or execution.
- Byte4 bit2 takes an additional classification/ID-dependent native branch;
  the tested unlisted4348/category0 case returns0. Not every ID branch was tested.
- For bit2 clear, imported classification **FC108** outside2/3/4 accepts.
  These values remain numeric here; tests control the import, not actual card DB.
- Classification2 plus ordinary context compares a physical signature:
  context `(halfword4 >> 6) & 1FF` against field record
  `((byte31 >> 5) & 1) + 2*((halfword32 >> 6) & FF)`.
  Field address is `10E4EC + (byte2&1)*FAC + ((byte2>>1)&1F)*20`.
  Matching accepts; mismatching rejects in the tested ordinary path.
- Native context byte3 bits4..5 equal2, or listed card6616, bypass that final
  signature comparison. Other listed IDs in the original function stay intact;
  no generic ID dictionary or plugin rewrite was added.

This is source-frame admission evidence. It does NOT identify a new event
subject, summon method or self/other observer contract.

## Genuine REA records

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0; local read-only PSPDEV objdump, network disabled.
All records complete, exit0, no truncation, original hash unchanged.

| Directory/file | Range | Evidence ID |
|---|---|---|
|89/rea-command-envelope-dispatch.json|EFA80..EFD40|ev_fb371df87c3babc732d178efaaf68178124c3a1b99bb3c2a20885d16c5d0cb81|
|89/rea-resolver-command-consumers.json|F01FC..F0468|ev_ae729b221a814f8679399d593749111d9d00c64b59f48bbf2932e78e1faf3a59|
|89/rea-command-accounting.json|EF910..EFA80|ev_3fff9fd8e71b4418360036e50276db7e2943315e03358217933a6002a89486f8|
|90/rea-resolver-prepare-admission.json|65BF0..65D70|ev_f9098e90cdc73748db2ac76e9912a166416304d0b63ea3296aff5c6f3a61b548|
|90/rea-resolver-admission-tail.json|65D70..65EE4|ev_ab07523dc8fd0fed3bff16fe052de5a7924699def83e49b3c0bb6664333058f9|

Directories above abbreviate `build/evidence/5g10_89/` and `5g10_90/`.
Switch-table bytes are read locally through original ELF section mapping and
asserted in hash-gated tests. No original asset leaves the local workspace.

## Reproduce, actual execution and remaining gaps

```
python3 tests/test_native_resolver_command_replay_mips.py
python3 tests/test_native_resolver_prepare_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

89 executes original producer state2, envelope, accounting, receive dispatch and
completion handler. Nine roundtrips cover depths1/2/4 and counters0/7/15; also
14 length mismatches, wrong command, block bit and submission0. Memcpy and
transport endpoints are explicit controlled imports, not actual transport proof.

90 executes original receive dispatch, preparation handler,65BF0 and49808.
36 scenarios cover index0/1/3 x players0/1 x positions0/4 x category0/category2
signature-match/category2 mismatch. Fourteen more cover flags, missing row/callback,
context group2,6616 exception and nine-bit signatures130/255/510/511 with
positive and negative matches (the high field is eight bits, not six). Lookup, classifications, setup and rejection
sender are controlled. No real DB classifications or full activation proved.

Still open: native setup486FC, actual transport provider/import implementation,
frame topology/lifetime guarantees, stage7 cleanup and nested phase/scratch
ownership. Earlier full-stage6/F30E4 tests complement these checks but do not
turn the separate controlled fixtures into a complete game scheduler execution.

## 91–92 follow-up

Actual486FC setup and initial stage7 source-policy gate now have separate
original-code tests. See NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md. This
narrows those unknowns;90's original fixture still mocks setup. Remaining stage7,
C0B88 side effects and nested frame ownership remain open.
