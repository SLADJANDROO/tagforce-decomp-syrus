# Masked native actions and per-position admission — 5G10.99–100

Evidence: original EU REA disassembly and original MIPS execution. No PPSSPP,
complete movement/replacement run, RNG or new public Lua primitive. Production
is unchanged: this is a broader contract test before exposing more actions.

## 99: C9D80 orchestrates, not just a raw move-mask call

Original arguments are `(context,requestedMask,destination,flags)`.
C9D80 snapshots **110448**, calls **C7A50** to filter the requested mask,
performs preparation, then conditionally enters the native batch/movement path.

C7A50 iterates players0 then1 and positions0..10. Requested bits11..15 and
27..31 are not passed to admission. For each requested bit it calls
**C77F4(context,side,position,destination,flags-bit1-boolean)** (last argument in
`t0`), accumulating only nonzero admissions. Its iteration order differs from
C9D80's later active-player-first order.

### Native preparation and route arguments differ

C9D80 walks the admitted mask in **111C60 active-player order**, positions
ascending, and calls **C7B2C(side,position,flags,sourceID,other)**.
Here `other` uses descriptor.byte2 bit0 only. Later **C9564** arguments use
the effective source side `(byte2&1) XOR ((byte3>>6)&1)` instead:
`flags + 10000hex + recipientXorEffectiveSource`.
The original uses ADD, not OR. Tested flags0/2/1000hex have bit0 clear; no
arbitrary flags contract is invented. A plugin must preserve both argument
conventions and the native call order, not collapse them into one actor global.

C7B2C is a substantial preparation/replacement routine, and C9564 is the final
per-position routing operation. Their boundaries are **controlled** in this test:
preparer optionally marks the native tracker; router optionally marks controlled
result bits. Their complete bodies are NOT established by this matrix.
REA inspected their prefixes and C9564 epilogue as follow-up anchors only.

### Guards, destination conversion and batch

With flags bit1 set, C9D80 accumulates a special mask using D9CB8(...,6181)
for positions0..4. For positions5..10 it also checks DADC0(...,5395), but only
if descriptor sourceID is nonzero. No game-effect names are assigned to these
keys or the guard mask from these observations alone.

Before calling C9564, FC1C8's nonzero result converts destination11 or13 to12;
other destinations tested14/15 remain unchanged. The property import is
controlled and not labeled Fusion/Ritual provenance or a new summon method.

If tracker110448 is nonzero, C9D80 calls66700/D8700, stores the latter result
at11044C, and enters **original C08C4**. It updates the tracker using the saved
mask and admitted/special masks. Each selected bit is cleared before its C9564
call. It finally calls **original C0A10**. Batch depth/pending resets run in
original MIPS, not in a replacement batch implementation.

The returned value is the **XOR of final110448 with its entry snapshot**.
This is not automatically the admitted mask or a final destination receipt.
In this fixture the controlled router's marks produce the expected XOR; actual
routing/replacement can change the outcome and remains native/unexecuted here.
Existing SDK adapters mask the returned value against requested positions;
that does not establish final gameplay delivery or transactional rollback.

Two controlled counterexamples:
- Admitted positions with no preparer tracker marks and initially empty tracker
  cause no route/batch, returning0.
- An already nonempty tracker with no admitted recipients can still enter a
  batch, reset pending notifications and return0. A zero result is therefore
  not proof that the native operation was side-effect-free.

## 100: actual C77F4 and actual record guard

Native-admission mode executes **C77F4** unchanged rather than returning a
preset admission mask. Tested branches:
- empty field ID rejects before lower helpers;
- an already tracked source bit rejects;
- E7FD8 nonzero rejects;
- destruction admission requires E8290(context,side,position,0) when the
  boolean flag passed by C7A50 is set;
- destination15 requires E858C(side,position,sourceID);
- descriptor.byte4 bit4 adds a destruction-path restriction on opposing
  positions>=5 whose controlled FC0F0 type is23;
- ordinary6312 rejects in that branch; native4696 accepts only with status bit2
  set in the tested path. Own-side/Monster-Zone branches remain distinct.

These lower legality/DB helpers are controlled. Other native ID branches,
including5791, remain statically visible but unexecuted by this fixture. No
printed-type-based public event/method classification is introduced.

For the5395 guard, native-admission mode also executes **DADC0/DAAC8** from97:
a low-class matching record satisfies the guard; class6 or a wrong key does
not. The same guard is skipped for sourceID0. This integrates the actual
native record search with C9D80, not just a precomputed boolean.
D9CB8's separate relationship guard remains controlled.

## Actual coverage / reproduction

```
python3 tests/test_native_masked_action_mips.py
python3 tests/test_native_masked_action_mips.py --native-admission
bash scripts/codex/run_checks.sh --full
make all
```

Each mode runs192 combinations: controller0/1, bit6 clear/set, active player0/1,
destinations11/13/14/15, flags0/2/1000hex, FC1C8 conversion off/on.
Seven occupied positions span both players and Monster/Spell/Field positions;
inputFFFFFFFF tests reserved-bit exclusion. A preexisting tracker bit on an
occupied requested position is excluded. Original calls/order, exact flags,
route sourceID, XOR result, native batch closure and pending reset are checked.

Additional sourceID0, no-mark and existing-tracker/empty-admission cases run in
both modes. Native mode adds generic/destruction/banish negatives, context-bit4
and4696/status cases, and actual5395 record-class/key negatives. CPU24Kc executes
shared original MIPS32r2 instructions; no binary rewrite or Allegrex claim.

Controlled boundaries: C7B2C, C9564, D9CB8, legality/DB property imports,
66700/D8700. Default mode also controls C77F4 and DADC0; native mode executes
those original bodies and DAAC8. Native batch bodies execute in both modes.
No game, complete replacement queue, final zone transition or RNG is claimed.

## REA ledger (local/private)

Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0 with local read-only PSPDEV objdump, network disabled.
All records under `build/evidence/5g10_99/`, complete/exit0/untruncated/unchanged:

| File | Range | Evidence ID |
|---|---|---|
|rea-masked-action-core.json|C9D80..CA100|ev_27d387ab0378a9f05dc4eb7e0942de2cc8c94c5159a5501a550176d0a9e064e4|
|rea-single-action-route.json|C9564..C97B0|ev_4a57bb12daa44e7e034e5984f9fa16015792a44a3b7df616419adb2276d3bdc7|
|rea-mask-admission-prepare.json|C7A50..C7C30|ev_d50e0f7e3104dae94477ad745c53e8a8e8414b8d5645fa05d0c334d4f8f7ec82|
|rea-per-card-admission.json|C77F4..C7A50|ev_0fbf925be30d9a72919c69ba0e356a898bccb8afdb0213b413a6fc3667af3f78|
|rea-single-route-epilogue.json|C9CC0..C9D80|ev_baa1a2e3ea2443f1f99edc1fd7ce221271ff1421aa4710177c2d321aae8ab62e|

Mode100 reuses99 disassembly and97 DADC0/DAAC8 evidence. Logs under99/100.

## Native precedents and discriminating counterexample

Earlier hash-gated mapping in research/field_set_abi.json and
research/extended_mixed_abi.md identifies original destruction resolver7837C
calling CA0C0, whose tail in the new REA range passes14/flags2. Original4910
resolver81EB0 uses CA5FC ->11/flags0. These are reused native precedents,
not freshly executed complete card effects. In the new actual-admission test,
E8290 denial blocks flags2 but is not queried for flags0: a shared destination
alone does not identify destruction or a paid release cost. SourceID0/flags0
CA8C8 from97 is another distinct descriptor path; no effect labels are merged.

## Consequence for custom effects

This strengthens native instantaneous-action contracts, including source-side,
mask, preparation and batching, but does not yet justify a new Lua action or
rollback promise. The existing SDK release operation already additionally
checks E2F08; flags1000 in this matrix alone are NOT a full release proof.
Next: full C7B2C/C9564 replacement/routing, lower legality contracts and typed
native consumer outcomes. Keep native queue/frame ordering; do not create raw
mask/flags or tracker globals in the author-facing DSL.
