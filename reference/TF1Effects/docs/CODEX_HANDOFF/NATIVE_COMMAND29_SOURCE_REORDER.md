# Command29 consumer and physical source reordering — 5G10.192–195

Date:2026-11-18. Local official REA6.9.0/readonly PSP objdump,original EU
MIPS32 under Unicorn24KF/CU1. No product C/Lua changes or PPSSPP evidence.
EU SHA256:`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses/opcodes hexadecimal;counts/IDs decimal. Command29 means0x29.

## Dispatch and scope

Original action table10A21C[0x29]=CDB8C;CDB8C:0C034760 calls D1D80.
The earlier exploratory CDD00 window was not the correct command29 branch;
its JSON is retained but the positive evidence is rea-dispatch29.json.
No new name such as banish/destroy is assigned to this command.

## 192 — full9-bit reference lookup:52 cases

DEFA0..DF010 scans counted GY descriptors at player base+710,count+14.
DF014..DF084 scans banish base+A80,count+1C. Both compare full reference
`((descriptor>>13)&1)|(((descriptor>>22)&255)<<1)`,return first match index,
or FFFFFFFF if absent. Both owners and counts0/1/2/5,every index/missing key
produce48 cases. Four additional scenarios (two owners,two zones) place two
same-ID descriptors differing only at bit29. Their reference keys differ by256
and both resolve to their own indices0/1. Identity is not reduced to card ID.

Important correction to the initial study and older184–191 prose:the hword
sequence `sll18; srl24` extracts EIGHT bits,not six. It reads descriptor bits
22..29. Together with bit13 this yields the full9-bit reference. The first
new test expected an alias/miss and failed;original execution disproved it.
The test,older descriptions and old190 oracle mask are corrected. Existing
small-index190 cases keep the same result. No game binary/product fix occurred.

Anchors:DEFD0:94630712 descriptor upper halfword;DEFDC:00031C80 shift18;
DEFE0:00031E02 shift24;DEFE8:00831821 combine;DEFEC:54A30003 compare.
The same operations appear in DF044..DF060 for banish.

## 193 — counted source reordering:48 cases

E91C0..E92B0 searches GY backwards by full9-bit reference. If found,it uses
original DE650/DE644 descriptor operations to rotate that descriptor to the
last counted position. Count stays unchanged. The scratch cell at index=count
is used;this is not a deletion or capacity-safe public interface.

E92B4..E93EC does the analogous banish reorder and shifts parallel halfword
metadata at base+DF0 in exactly the same order. Both owners/counts0/1/2/5,
every selected index and missing key produce48 cases. Same printed IDs carry
distinct references. Empty/missing inputs leave counted arrays unchanged.
Lookup scans forward while reorder scans backward;uniqueness is assumed in
these fixtures. No legal duplicate-reference behavior is certified.

Anchors:E9250:0C037994 DE650;E9274:0C037991 DE644;
E9350..E9384 sidecar scratch copy;E93A4..E93B4 sidecar compaction.
This executes original MIPS/COP1 copy operations,not a Python array model.

## 194 — consumer stages and metadata ring:24 cases

D1D80..D2038 reads the active8-byte packet at10D0C0:
owner from opcode bit15,zone+2,key+4,rank/ordinal+6.
Stage word10D8D0 and active flag10D8CC are retained across calls.

- Stage0 for zone14/15 compares native source lookup with count-1. If not last,
  it calls the original reorder and controlled F7588(0x16,owner,zone,key).
  It then advances to1. Missing key also takes the notification branch while
  actual reorder is a no-op. This consumer is not a sufficient validity guard.
- Stage1 calls controlled F75D0(0x16);nonzero holds. Zero proceeds. Rank>=6
  stores a packed reference in ring10CE78+2*10CE74,including metadata bits from
  base+1F6D+4*key,and increments cursor modulo128. Rank<6 skips this ring write.
  It calls controlled F7588(0x17,owner,zone_low8,zone==13) for these tested zones,
  then advances2. Source11 has an extra Hand-index branch,not exercised here.
- Stage2 calls controlled F75D0(0x17);nonzero holds,zero clears active flag.

Cases:both owners,two zones,first/last/missing target,ranks1/6=24. Each case
runs stage0,busy1,ready1,busy2,ready2. Counts stay2;array order is asserted after
completion. Ring cursor127 wraps0 and packed metadata top bits3 are verified.
Rank6 is a synthetic internal boundary,not proof that6550 legally selects six
cards (its earlier selector limit is5). Callback F75D0/F7588 timing is controlled.
The first host run stopped on the write allowlist atCF76;the allowlist now
explicitly covers the original128-halfword ring CE78..CF78 and cursorCE74.
No broader unrestricted native writes were enabled.

Anchors:D1E20:0C037BE8 GY lookup;D1E34:0C03A470 GY reorder;
D1E84:0C037C05 banish lookup;D1E98:0C03A4AD banish reorder;
D1ECC:0C03DD74 wait;D1FA8:3063007F ring wrap;
D1FE8:0C03DD62 notification;D201C:AC60D8CC active clear.

## 195 — actual stage3 producer/FIFO/dispatch/consumer:12 cases

OriginalA5A54 stage3 ->47820 ->A300C/A2E18 ->C45C8 ->CD700 queue,
then CE07C pump ->CD8C4 ->CDB8C ->D1D80 with actual lookup/reorder.
No manual active-packet injection is used in195 (194 deliberately tests that
consumer in isolation). Table branch is asserted before running.

Both effect-context owners,selection rank forward/reverse,count1/2/5=12.
Targets are in the opposite owner's GY,same printed ID4348,different references.
The rank metadata is seeded as a controlled UI response. A busy pump holds
without reordering;after release,the actual FIFO drains all requests. Final
GY order matches rank order,count unchanged. Three subsequent empty pumps
leave it unchanged. F7468 and existing imported memory/notification endpoints
remain controlled. This proves native source reordering,not banishment,an effect
resolve scheduler,stat change or a continuous lifetime.

## Reproduction and evidence

```
python3 tests/test_native_g1_command29_index_queries_mips.py
python3 tests/test_native_g1_command29_reorder_arrays_mips.py
python3 tests/test_native_g1_command29_consumer_mips.py
python3 tests/test_native_g1_command29_fifo_selection_mips.py
python3 tests/test_native_g1_selection_stage3_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Shared fixture:tests/native_g1_command29_cases.py. Four wrappers in sequential
run_checks,total136 focused scenarios. Initial cumulative run failed on the
incorrect width expectation while the study was being corrected;retained as
full-checks-initial-failed.log. Final run uses frozen corrected code and
full-checks-final.log;do not count initial run as PASS. All logs and REA JSON
remain local under build/evidence/5g10_192. No raw disassembly redistributed.
Provider architecture metadata is unknown;readonly output says elf32-littlemips.
No Ghidra decompiler claim. Original input digest is asserted by the fixture.

- `rea-banish-reorder-tail.json`: `ev_49c49ac865b69dfd0e695ea41f397bf15135f156f10f5615aa8be4d1619a7cb6`.
- `rea-consumer29-tail.json`: `ev_c7c3c7c7cbe21cb4c08aff4e32a08d78763da97a1089bddee78986bcb35ff364`.
- `rea-consumer29.json`: `ev_b25ebf1ddf9b7b018725048849233b7e25099f115412656b2f0e8c1ad2b3ee55`.
- `rea-dispatch-window.json`: `ev_ce8b2d5c04f159d1e530e666bad660092dfb8240ebc88388ef1cb850593c3810`.
- `rea-dispatch29.json`: `ev_18eae0eec4fb42a85b0e5250c0d9e11aad6acaf29068cb725d4d400c47721e90`.
- `rea-reorder-delay.json`: `ev_e9d4a2a744237cfbf129650b256f2b57adb5df786a526c2efcc22f9d90ef3148`.
- `rea-source-key-index.json`: `ev_6867860e33db0338adfbd08cb35f4a14f4afecd52d498f06ecfffa274820c3b6`.
- `rea-source-reorder.json`: `ev_77d8f8e7e11d8e54559538feab379a82964be1d75b362b52d1aaa35f4716456b`.

Next meaningful boundary:the actual effect operation after this preparation,
registry callback scheduling and selected-reference consumption. Keep command29
as a preparation/reorder path until those operations are separately evidenced.

### Verifica finale192–195

Suite completa corretta `bash scripts/codex/run_checks.sh --full`:PASS
sequenziale con tutti e quattro i nuovi wrapper,136 casi mirati inclusi.
Prima suite:FAIL per aspettativa errata nel test192,conservata separatamente;
non è un fallimento del plugin. `make all` reale PSPDEV/Docker:PASS con
staging cinque HERO. py_compile PASS;regressione vecchio190 aggiornata PASS.
Log:build/evidence/5g10_192/full-checks-initial-failed.log,full-checks-final.log,
make-all.log,focused-*.log,regression-stage3.log.
186 file C/header/assembly/include prodotto e PRX identici a191;SHA256 PRX:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessun nuovo evento/API Lua o effetto completo,nessuna prova PPSSPP.
Archivio195 e patch contro191 in build/distributions/,Makefile alla radice
e cinque HERO inclusi,senza binari originali del gioco.
