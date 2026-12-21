# Native field-rule queries into G1 promotion — 5G10.184–187

Date:2026-11-18. Official REA6.9.0, local readonly PSP objdump and original
MIPS32 under Unicorn24KF/CU1. Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Offsets/opcodes hex; card IDs/counts decimal. No PPSSPP or product C/Lua change.

## 184 — actual terrain queries in the6550 condition:1372 cases

Earlier183 executed D8914 but controlled E0C90/E0F04.184 enables original
E0C90,E0F04 and effective-ID getter DF3F0. It composes those previously studied
query bodies in a new condition fixture; it does not claim first discovery
of these functions (see NATIVE_STATE_QUERY_HELPERS.md).

D8914 queries opposite-side5248, global5533, then second-argument-side5515.
The test passes the original6550 caller's `(owner,1-owner)` argument pair.
Native E0C90 counts matching IDs on one side, excluding the optional slot;
E0F04 counts across both sides. Imported FC150 chooses Monster scan slots0–4;
otherwise FC108==2 selects Field slot10 and other results scan slots5–9.
DF3F0 reads the effective ID originally; special alias paths are not exercised
by these three rule IDs. The returned counts drive D8914 originally.

Key verified instructions:

| Address:opcode | Native boundary |
|---|---|
|E0CC4:0C03F054|FC150 classification import|
|E0CFC:0C037CFC|DF3F0 effective-ID getter|
|E0D28:94430038|field active halfword|
|E0D2C:7C820140|extract status bit5|
|E0D38:7C820040|extract status bit1|
|E0D5C:8C420448|global exclusion mask110448|
|E0D88:0C03F042|FC108 subtype import|
|E0F64:0C037CFC|global query uses same native getter|
|E0FFC:00000000|delay slot after FC108 call|

The active predicate is a bitwise expression, not simply Boolean status:
`active & ~((flags>>5)&1) & ~((flags>>1)&1)`, then exclusion-mask test.
Seven bounded states: inactive; active; flag2; flag32; masked active;
raw active2 with flags34; masked inactive. Thus raw active2 can survive flags
that suppress active1; these synthetic states do not establish valid in-game
state encodings. Both effect owners, both global-rule owners, and7^3 states
produce1372 cases. Assertions ensure the query/getter endpoints execute and
are never intercepted as controlled whole-function calls.

Terrain placement:5248 in opposite Monster slot0,5515 in opposite Monster
slot1,5533 in either player's Field slot10. Catalog leaves are deterministic
controlled inputs; catalog interpretation is not proven by this composition.

## 185 — actual field-rule condition through G1:128 cases

Original Special phase9 -> E0B38 ->49E40/admission/registry ->68FB8 now runs
D8914 -> E0C90/E0F04 ->DF3F0 and B8C28/B8B58 ->B64DC/B88B4 ->49BB0.
No whole-function stubs for any of these queries are used in this test.

Both effect owners, both global-rule owners, all eight Boolean combinations
of the three rule cards, empty/two-entry opposite GY, and keys258/511 cover
128 cases. GY fixture contains two descriptors of ID4348 with distinct keys.
FC0F0 is controlled to return22 for4348,21 otherwise; this is imported catalog
behavior, not execution of its provider. Accepted pending entries retain ID6550,
owner bit and the requested physical key. Candidate count3 is restored.
No full179 source-zone FIFO is rerun here; this extends the admission boundary.

## 186 — admitted two-copy records promoted:4 cases

Original4DE54 was already tested in earlier milestones; this test composes it
with the now-expanded6550 condition. For each initial owner, second effect
owner is either the same or opposite. Two6550 actors in slots2/3 have keys258/511.
Both requests are admitted using native conditions and independent owner GYs.
The terrain is then changed to contain active5248 on both sides.

Calling original4DE54 transfers the48 bytes exactly from pending10C9E0 to
active10CCE0, changes pending count10CE70 from2 to0 and active count10CE60 to2.
The test checks all48 bytes, both owner bits and physical keys, and verifies
68FB8/D8914 are not executed by this promotion. Imported24-byte copy remains
controlled by the existing fixture. A changed admission predicate therefore
does not revoke records at this promotion step. This does not prove absence
of later condition checks. No selection, prepare, resolve or effect execution
is claimed; first resolve-stage work remains pending.

## Classification provider boundary

REA observed FC0F0 in .sceStub.text as03E00008/00000000 (`jr ra; nop`).
These are unlinked import bytes, not a classification implementation.
Existing import metadata links it to libehsys, NID98E07D26,index987;
FC108 usesA72D71BF,index990 and FC150 usesE5738C32,index999.
Re-executed `python3 tests/test_psp_export_inventory.py`:22 local reference
modules expose no libehsys provider. No ISO/EBOOT accessed or external binary
sent for analysis. See NATIVE_STATE_QUERY_HELPERS.md for prior import mapping.
The stub must remain controlled until a private local provider is available.

## Reproduction

```
python3 tests/test_native_g1_field_rules_mips.py
python3 tests/test_native_g1_field_admission_mips.py
python3 tests/test_native_g1_condition_promotion_mips.py
python3 tests/test_psp_export_inventory.py
bash scripts/codex/run_checks.sh --full
make all
```

Shared fixture:tests/native_g1_field_rules.py; three wrappers registered in
sequential run_checks. Initial three-wrapper total1504;final four-wrapper total1534. Logs and REA JSON remain local under
build/evidence/5g10_184. No raw original disassembly is redistributed.
REA architecture metadata remains unknown; actual readonly reader reports
elf32-littlemips. These are local command observations, not Ghidra decompiles.

- `rea-classification-import.json`: `ev_6b6a52411b392adbf795e8fbc9bc8bfa797b021665d5b215c0efeab2a25ca22c`.
- `rea-field-rule-queries.json`: `ev_dbdbf3773f7bdc4af78014c154a3e7123e96d27ae6f30fc9a60d6c1209007fb4`.
- `rea-native-promotion.json`: `ev_88c8f1640023b44cab7dcaa8e35a05c8c2989391c692ff3436587fd63a26985b`.

## 187 — original slot4 callback stages:30 cases

Original6550 registry row at file offset107304 / loaded VA1072A4 has
slot4=A5A54. The complete six-word row is asserted in test187;the CSV lists
file offsets and must not be read as runtime virtual addresses. This batch also follows that
callback's local stages under word10CF98,executing originalA5A54..A5C44.
It is invoked directly on a synthetic24-byte context,not by a complete frame
selector/prepare/resolve scheduler. Do not label this full effect resolution.

- Stage0 clears context bytes6/7,uses originalB8C28 and its6550 enumerator.
  Positive delta sets111CB4=1 and increments stage to1,return0. Zero delta
  returns1 without stage advance. Both owners/counts0,1,2/count baselines0,3,511:
  18 cases,including a saturated count that writes a candidate but returns0 delta.
- Stage1 with111CB4 nonzero calls controlled4589C(owner,0x56),clears10CF9C,
  advances to2 and returns0. With the flag zero,it returns1 while leaving stage1.
  Initial host expectation that this path returned0 was corrected against
  A5B6C/A5B70 and the live V0. No UI meaning or wait-state label is inferred.
- Stage2 for6550 passes(owner,0x2C,6550,0) to controlled470F0 and advances3.
  Native code selects per-card limit5 for6550,then adds0x27;the resulting
  opaque helper argument is not a new public selection enum.
- Stage3 with counts0/1/2 calls controlled47820 for ordinals1..count,then
  controlledA300C(context,decoded_owner,14,decoded_owner+2*decoded_index).
  The selected synthetic words encode owner at bit13,index at bits22..29.
  Tests include decoded indices0 and63;no legality or physical-key semantics
  are inferred from the encoded argument alone. Stage3 returns1.

4589C,470F0,47820 and A300C remain controlled. No actual selection,banishment,
stat modification or continuous lifetime has been observed. Next meaningful
boundary:47820/470F0 selection contract and A300C body,then compose callback
entry with the actual scheduler. This is a deeper local callback test,not
proof that admitted6550 reaches these stages in a full duel.

Reproduce:`python3 tests/test_native_g1_slot4_stages_mips.py`. It is now in
run_checks. Original callback bytes are in local REA records:
- `rea-next-slot4.json`: `ev_8b387376a866cec9353a8b504b1001dd9e5402afbc966134a63205456ef03d39`.
- `rea-next-slot4-tail.json`: `ev_1774a7ae7b3aaaad8f87c5b50401e4dd8d520cc17921f02eb42f3ad3a09c3c07`.

### Chiusura184–187

1534 casi mirati finali PASS,py_compile PASS. Suite cumulativa PASS prima
dell’aggiunta del wrapper187;poi tutti e quattro i wrapper rieseguiti in
sequenza e make all finale PASS,cinque HERO preparati. L’ultima asserzione
della riga registro187 verificata separatamente PASS. Corretta distinzione
CSV file offset107304 vs VA1072A4 (differenza60hex):non modifica al binario.
186 file prodotto identici a183,PRX invariato. Nessuna prova PPSSPP.
Log in build/evidence/5g10_184/:full-checks.log,focused-*.log,make-all-final.log.
Archivio187 e patch contro183 in build/distributions/,senza originali privati.
