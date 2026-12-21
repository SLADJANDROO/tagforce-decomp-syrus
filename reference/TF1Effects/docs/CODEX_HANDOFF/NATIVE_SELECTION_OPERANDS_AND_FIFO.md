# Native selection boundary — 5G10.188–191

Date:2026-11-18. Local official REA6.9.0 with readonly PSP objdump, original
EU MIPS32 under Unicorn24KF/CU1. No product C/Lua changes or PPSSPP evidence.
SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses/opcodes hex; counts and card IDs decimal. All byte ranges below
include return delay slots. No original disassembly is redistributed.

## 188 — ranked selection getter:90 cases

Original47820..47880 reads candidate count10D8E8 and scans metadata halfwords
at10E0EC+2*i. It compares the high byte with requested ordinal a0 and returns
`10D8EC+4*i` for the first match. Metadata low byte is not part of this match.
If no match exists,it returns `10D8EC+4*count`, NOT NULL. This is one-past the
counted candidates,possibly a stale/inactive slot; callers must establish the
rank/count invariant themselves. Duplicated rank chooses the first occurrence.

Anchors:47824:8C45D8E8 count load;4783C:94420810 metadata load;
47840:00021203 high-byte extraction;47854:10000009 matched return;
47878:24420010 miss-path pointer construction.

Cases:counts0/1/2/5/511,unique cyclic ranks/all1/all0,ordinals0/1/2/255/256/65535.
Ordinal0 can match unset rank0;the getter does not establish selected status.
Count511 is within the existing appender saturation bound;not an arbitrary
corrupt-count validation test. No getter game-side legality assertion follows.

## 189 — operand storage and request wrapper:144 cases

OriginalA300C..A30A8 calls A2E18 for context+6<5,then C45C8,then increments
context byte+6 modulo256. A2E18 appends a packed halfword at context+8+2*(old+7)
and increments byte+7. Packing is `(owner&1)|((zone&15)<<1)|((key&511)<<5)`.
This helper itself has no inferred public bounds guarantee.

At context+6==5,A300C instead stores low16 of word10CE74 at context+18.
Above5 it skips inline append. Neither behavior is evidence of safe arbitrary
context growth or of the allocation/ownership of that token.

C45C8..C45EC emits through CD700:
`(0x29|(owner_nonzero?0x8000:0),zone_low16,key_low16,(old_context_count+1)_low16)`.
The tail jump preserves CD700's native behavior. In189 CD700 is controlled,
so this step verifies arguments,not native queue insertion.

Anchors:A3030:28610005 small inline bound;A3040:0C028B86 A2E18;
A3068:8C42CE74 token;A307C:0C031172 C45C8;
C45E8:080335C0 tail jump CD700;A308C:A2630006 byte increment.

Both owners,counts0/1/4/5/6/255,keys0/1/258/511/512/65535,zones14/30.
Invalid-domain samples show the inline low9/low4 truncation versus packet
low16 retention. They are counterexamples to treating these internal helpers
as a safe custom API. Context+7 starts0 in these direct tests.

## 190 — original stage3 to actual command FIFO:16 cases

OriginalA5A54 stage3 now uses original47820,A300C,A2E18,C45C8 and CD700.
Candidate descriptors and rank metadata are explicitly seeded test responses;
no UI has actually selected them. Both context owners,normal/reversed rank
order and counts0/1/2/5 produce16 cases. Source descriptors have alternating
owner bits and bounded indices. All ordered inline operands and queued
8-byte packets are asserted,including rank1..count and packed owner/index.

Stage3 decodes selected descriptor owner bit13 and index bits22..29,passes
`owner+2*index` to A300C with source code14. The queue resides at10D0C8 and
count10D8C8 (the earlier first test expectation used unrelated local staging
110C58/111CF4 and was corrected against originalCD700). No product change.
Imported callbackF7468 remains controlled; no command29 consumer executes.
This proves construction/enqueue only,NOT actual banishment,field/zone movement,
stat updates or continuous effect lifetime. Same printed ID4348 descriptors
are distinguished by encoded source values;no generic physical identity
claim beyond these native encodings is made.

## 191 — actual initializer and catalog callback:12 cases

Original470F0..4727C stores owner10D8DC,selection argument10D8E0 and zero10D8E4.
It calls controlled imported F7644 with byte lengths512 at10D8EC and256 at
10E0EC. These are exactly the observed lengths,not a claim to clear the entire
capacity of both arrays. It calls originalB8BC8/B8B58/B64DC/B88B4 for6550.
B8BC8 resets candidate count0 before enumerating the opposite GY and keeps the
resulting count,unlike B8C28's save/delta/restore contract.

Both owners,GY counts0/1/5 and per-owner C088 state0/1 produce12 cases.
Count begins3 and is replaced by actual enumeration count. Full descriptors
and metadata code14 are asserted. Controlled FC0F0 returns22 for4348,21 otherwise.

For selection argument0x2C and C088[owner]==1,the original branch invokes
controlled47280 then controlled5B6C(owner,6550,0,result47280). In other tested
route it calls controlledF7588(0x32,owner,0x2C,0). These are calls to UI/transport
boundaries,not UI completion. Other selection argument families are not tested.

Anchors:47138:0C03DD91 imported zero;47158:0C02E2F2 enumeration;
4720C:0C011CA0 local helper;47220:0C0016DB local selection;
4725C:0C03DD62 notification endpoint.

## Reproduction and remaining boundary

```
python3 tests/test_native_g1_selection_getter_mips.py
python3 tests/test_native_g1_selection_operand_mips.py
python3 tests/test_native_g1_selection_stage3_mips.py
python3 tests/test_native_g1_selection_initializer_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Shared fixture:tests/native_g1_selection_cases.py. Four wrappers registered
before the cumulative run. Total262 focused cases. Logs and local REA records
under build/evidence/5g10_188. REA provider metadata has unknown architecture;
actual readonly reader reports elf32-littlemips. No Ghidra decompilation claim.
New body ranges remain behind the fixture's code/write allowlists.

Next:command29 dispatch/consumer and full callback phase2->UI reply->phase3
composition,then actual G1 scheduler callback entry. Keep getter miss handling,
ordinal/rank integrity and inline/packet masks explicit. Complete selection,
resolve,banishment and continuous effects remain unproven in this batch.

- `rea-operand-context.json`: `ev_d025efab29d9cda5c5180514472bac6054b2911ee977d20cbc6ccba7ca3b75af`.
- `rea-selected-operand.json`: `ev_83d187c6f2cfa606f6ebe106011ffa5660f1269bdf01e7f8a28719c1c69eb4f9`.
- `rea-selected-request.json`: `ev_6969dc869e50507954073cf564707b1da14127ca6d87f3304d99e4a1afb278ca`.
- `rea-selection-entry-tail.json`: `ev_ad400fee735595392c26b1a6d629e6fce557a116b965d8c576e55165a191159f`.
- `rea-selection-entry.json`: `ev_e405a3328b10e98da69f83c6c092fcc70142201b167fa0e2a3396bb70915b4fa`.
- `rea-selection-getter.json`: `ev_cccd85bd53f1b2fbde2084a26563669262f8f304e108bd71cffc59e618416176`.

### Verifica finale188–191

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS
con tutti e quattro i wrapper registrati prima dell’avvio,262 casi mirati
inclusi nel log. `make all` reale PSPDEV/Docker:PASS,staging cinque HERO integro.
py_compile PASS. Log:build/evidence/5g10_188/full-checks.log,make-all.log,
focused-*.log. Sei osservazioni REA locali con digest EU verificato.
186 file C/header/assembly/include del prodotto invariati rispetto a187;
PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Nessuna prova PPSSPP,consumer29 o applicazione effettiva di un effetto.
Archivio191 completo e patch contro187 in build/distributions/:Makefile
alla radice,cinque HERO e sorgenti,nessun binario originale del gioco.
