# Native G1 condition queries — 5G10.180–183

Date: 2026-11-18. Scope: private EU binary RE via official local REA6.9.0,
readonly PSP objdump and Unicorn MIPS32 24KF/CU1. No PPSSPP, binary patch,
new Lua API or product C change. EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Offsets and opcodes below are hexadecimal; IDs and counts are decimal.

## 180 — side/rule gate, 16 cases

Original `D8914..D8988` executes in place of the former stub. The observed
6550 caller passes `(owner,1-owner)`. The function preserves its second
argument independently in s0. Its contract on that caller is:

1. `D8928` derives `1-a0`; `D8930:0C038324` calls E0C90 with
   `(1-a0,5248,-1)`. Nonzero returns false immediately.
2. `D8948:0C0383C1` calls E0F04 with ID5533. Zero returns true.
3. Otherwise `D8960:0C038324` calls E0C90 with `(saved_a1,5515,-1)`.
   Return true exactly when this query is nonzero.

Both owners and all eight Boolean leaf combinations are tested, including
short-circuit call counts and exact argument order. E0C90/E0F04 are still
controlled in this batch. This is not a generic legal Special timing predicate.

## 181 — original callback lookup, 366 cases

`B8B58..B8BC4` performs lower-bound search on the original sorted table:
364 ordinary rows, ID at `10B018+8*i`, callback at `10B01C+8*i`.
Every ordinary row plus missing ID0 and sentinel65535 are executed.
Row306: ID6550 at `10B9A8`, callback `B64DC` at `10B9AC`.
`B8B60:2407016C` sets upper bound364. The final equality comparison also
examines that position: original row364 has ID65535 and callbackB87A0.
Consequently sentinel65535 returns364, not -1. The initial test expecting
absence was corrected against the original bytes; this is not a product fix.
Sentinel callbackB87A0 is not executed here and receives no semantic label.

## 182 — candidate delta and original GY enumeration, 96 cases

Original `B8C28..B8C98` invokes B8B58, masks the lookup ID to low16 at
`B8C3C`, saves word `10D8E8`, dispatches the original callback, subtracts the
saved count and restores that word. It does **not** restore candidate arrays.
Do not expose it as a pure read/query API without documenting these writes.

For ID6550 the original callback `B64DC..B6570` computes opposite owner,
reads count at player base+14 and descriptors at base+710. At
`B6524:0C03F03C` it asks imported FC0F0 for classification of descriptor low13.
Only exact result22 passes `B6530`; `B6540:0C02E22D` appends `(opponent,14,index)`
through original B88B4. Classification22 is retained as an observed literal,
not a new guessed public type enum or a summon-method label.

Original `B88B4..B8B54` copies the full descriptor to `10D8EC+4*count` and
writes zone14 to `10E0EC+2*count` for this path. `B8B44:2CA401FF` increments
only while count<511. It still writes cell511 when saturated, so repeated
matches overwrite that cell while the delta can remain zero. The 96 cases
cover both owners, GY counts0/1/2/5, no/all/alternating classifications and
initial counts0/3/510/511. Same printed IDs have distinct full descriptors in the homogeneous cases;
mixed cases alternate IDs6092/6093 with deterministic classification by ID.
The owner's own GY has a distractor. Final count restoration, selected full
descriptors, provenance14, order and saturated overwrite are asserted.

FC0F0 is controlled, with deterministic results by ID for mixed cases. COP1
load/store instructions in B88B4 execute originally. Query capacity and memory
bounds above are observations of valid fixture inputs, not arbitrary-index
validation or proof that callers legally reach every initial state.

## 183 — native condition integrated into G1, 64 cases

Original Special phase9 -> E0B38 ->49E40/65AE0/654B0/49520/48D74 ->68FB8
now executes D8914 and B8C28/B8B58/B64DC/B88B4, then native pending insertion
49BB0. The old whole-function D8914/B8C28 stubs are bypassed only in this test.
Both owners, eight rule combinations, empty/two-entry opposite GY and
classification21/22 verify acceptance and rejection. Accepted pending entries
retain physical subject key258. Initial candidate count3 is restored.

This extends164/179 at the condition boundary; it does not re-run the full
five-source FIFO in183. E0C90/E0F04 and FC0F0 remain controlled. Cost/LP guards
and existing native broker code are reused. No pending promotion, prepare,
resolve, Lua callback execution or runtime legality is established. No generic
observer coverage or Fusion/Ritual provenance follows from this result.

## Reproduction and evidence

```
python3 tests/test_native_g1_condition_side_gate_mips.py
python3 tests/test_native_g1_condition_lookup_mips.py
python3 tests/test_native_g1_condition_candidates_mips.py
python3 tests/test_native_g1_condition_admission_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

Shared fixture: `tests/native_g1_condition_cases.py`. Four wrappers added to
sequential run_checks. Focused total:542. Cumulative/build logs:
`build/evidence/5g10_180/full-checks.log`, `make-all.log`.
REA JSON remains local and is not distributed with binary disassembly output.
Provider architecture metadata is unknown; actual readonly reader reports
elf32-littlemips. These records are command observations, not Ghidra decompiles.
The exploratory `rea-enumerator.json` (AE670) was a wrong-row lead, explicitly
excluded from the positive callback6550 evidence; correct table base is above.

- `rea-6550-enumerator.json`: `ev_0128ffa7d47db229d1a0461b76fc4eab7448f527157e86696bf5426f44d1e199`.
- `rea-candidate-append.json`: `ev_602ae8d6d18aa0fa910a19a1c1b07bef16fb911294256f2fe28f80744c5521c0`.
- `rea-candidate-tail.json`: `ev_bb4fd104bc7470eb1b95da4a70ef4d07d7efebd401d5740d6d28b1156e08667a`.
- `rea-condition-count.json`: `ev_7d304755a7d9c8519169af714d4a3918e90f788f7ffc76d4d1a93d4155496654`.
- `rea-condition-side.json`: `ev_4c4c704f2ce5c0fa9005840fbe4b54e8a1fca2f9b2f8cfc9ed8d08cd6ffb6d15`.
- `rea-enumerator.json`: `ev_c3c5e1833ce53c8f17e66030d0d04950813666d58c99a068d150bd977bd25a0d`.
- `rea-query-lookup.json`: `ev_81f6193da19b3d8202734f59ff829620fe6294be3bc7fca0ff6a73bad039f468`.

Next: replace inner rule queries/classification with original implementations
where bounded; trace pending promotion and actual prepare/resolve separately.
Maintain owner/physical subject separation and explicit candidate-buffer side effects.

### Verifica finale180–183

Suite cumulativa sequenziale `bash scripts/codex/run_checks.sh --full`:PASS.
`make all` reale PSPDEV/Docker:PASS,cinque HERO presenti nello staging.
Durante il cumulativo è stata affinata soltanto la fixture mista182:classificazione
deterministica per ID6092/6093 invece che per occorrenza. Dopo il cumulativo
sono stati rieseguiti in sequenza tutti e quattro i wrapper nella versione
finale:16+366+96+64=542 PASS. Nessuna modifica a fixture condivise precedenti
o codice prodotto. py_compile PASS;186 file C/header/assembly/include invariati
rispetto a179 e PRX SHA256 invariato:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Log:build/evidence/5g10_180/full-checks.log,make-all.log,focused-*.log.
Sette osservazioni REA conservate localmente;una pista AE670 esplicitamente
esclusa. Nessun test PPSSPP eseguito nello scope corrente.
