# 5G10.108 — Selected standard Special Summon, face-down Defense request

Implemented ctx:special_summon_selected_facedown(), append-only operation31.
Host/static and PSPDEV scope, no current game/admission/observer proof.

```lua
return effect {
  target={zone="graveyard",player="self",count=1,kind="monster"},
  resolve=function(ctx)
    ctx:special_summon_selected_facedown()
  end,
}
```

Existing G0/G3 own static count1 selection supports Hand/GY/Deck/Banished.
Native Monster predicate is mandatory at resolution. Optional monster filter
improves the Hand/GY/Deck pool; Banished retains its existing unfiltered selector,
so non-Monsters may be selected but are rejected. No Fusion Deck selector added.
No raw card ID/index, destination, force/ignore-conditions flag or Summon-method
name is accepted from Lua. Off-field ctx.targets coordinates are not fabricated.
One selected Summon per reply: duplicate calls discard the unsubmitted reply,
independent of when the native placement actually happens.

Callback validates actual own-zone/physical reference/count/filter then invokes
existing effect_special_summon_selected_facedown(ctx,0,zone). It retains:

- E2BB0 capacity >0 and D8574 player permission;
- native Monster predicate;
- standard Hand/Deck permission D85B8(destination,cardID,0), or GY E9A88 /
  Banished E9C9C(destination,sourcePlayer,currentIndex);
- constructor219D8(destination,currentDescriptor,faceUp0,position1,flags0).

This is a standard effect request. It is not a Normal Set, proper Fusion/Ritual,
revival-history bypass or new EVENT.FUSION_SUMMON/RITUAL_SUMMON. Existing method
provenance remains unknown where not independently proven. Native global rules
can override requested face-up/down state; this method does not promise final
face-down arrival. No automatic Deck shuffle or continuation is supplied.

## Physical/query safety change in existing SDK

The SDK now uses105 checked selected getter before native permission calls and
again afterwards. Identity, card ID, source player, index, destination controller
and owning effect card ID must remain equal. A pre-call reindex is accepted;
a reindex/change during authorization is rejected rather than reusing an old
index-bound approval. Descriptor serial must match the selected physical key.
A changed/absent owner after query cannot submit the constructor. Existing
C caller compatibility for an initially unnamed context is unchanged; Lua
requires a registered owner before entering this function.

This is defensive coverage against controlled inconsistent/query-mutated state,
not a native-runtime regression observed in game. Other SDK Summon functions
were not silently migrated. No native context rollback is attempted.

SDK failures stop following operations; earlier accepted native actions are
not rolled back. The legacy constructor result is still ignored. OK means the
constructor was invoked after SDK gates, not that placement succeeded. The
native constructor can itself exit on a negative slot; new host tests explicitly
retain this counterexample. A following gain_lp tests dispatch order, not a
conditional reward for a successful Summon. No completion receipt is added.

## Original evidence, REA6.9.0/local read-only provider

EU SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
No uploaded assets or modified ELF. Records in build/evidence/5g10_108:

| Record | Range | Evidence ID |
|---|---|---|
| rea-summon-backend.json | 219D8..21A98 | ev_764b8f9be961c107290787683e5f4c584c40673f8576cc29ee83512bda6eab40 |
| rea-summon-backend-tail.json | 21A90..21BE4 | ev_2e30eb5a3dacbf788cd3b4726112cf063e3a3a70db56df1675a1ecae0350468f |
| rea-summon-wrappers.json | 21BE4..21C08 | ev_cd00633a25d991c1f93089dc224fa2d0483f4229e638c67ebac3a22c8c451d4b |
| rea-native-facedown-caller.json | 826FC..82754 | ev_95b95511d6d21c9cdd0c9c0956198ba2232cdfaf84d982ebabb20ddf02777999 |
| rea-graveyard-gate.json | E9A88..E9AE8 | ev_a8fd258980c153254e6bd23eddeacdf51f5678b96f3520040611ce89902d5adf |
| rea-banished-gate.json | E9C9C..E9CFC | ev_f4c695eb38672bcf0789df61adfcb688c8038c33a4e2f85ea9cc85e6f8605175 |
| rea-hand-deck-gate.json | D85B8..D8618 | ev_94ca365a60402d3f255a4b7115a72c904ad51e56b27ae689a1daa90064241cae |

All complete/exit0/untruncated/unchanged. Backend head/tail overlap, covering its
whole219D8..21BE0 function. Only the prefix of21BF0 and of permission functions
is inspected here; no full legality/proper-Summon gate proof is claimed.

219F8..21A04 preserve descriptor,a2,a3,t0. E2D00 is called at21A08;
negative slot branches21A14/21A18 to epilogue. E0F04(4957) at21A1C can force
s2=1 at21A2C: native face-up override despite input0. Request10D0A4 low byte
packs player,slot,faceUp bit5,position bits6..7; printed ID bits8..20. Nine-bit
physical key is stored in10D0A6 bits7..15. Native resolverDEA14(key) at21B88
checks source zone14 and ORs0x20 into request10D0A8 for GY. Flags include4;
10D0BB low3 bits become3. Next stage213DC at21BB8 is controlled/excluded in
this milestone's MIPS fixture. This source-zone flag is a request-origin hint,
not a safely transported event.summon_method field or proper-Summon label.
Other callers can contribute flags too; uniqueness of this GY hint across all
Special paths is not established.

Original positive:8272C a2=0,82730 a3=1,82734 JAL219D8 (0C008676),
delay82738 t0=0. Counterexample: adjacent8270C calls21BE4 witha2=1;
21BE8 jumps219D8, delay21BEC forces position2. Same backend is used for
different face/position policies; do not label from the callee alone.

Gate prefixes: E9A88/E9C9C preserve destination ina0/s1, use source-playera1
and indexa2 to read respective descriptor arrays710/A80, then queryFC1E0.
D85B8 preserves destination/cardID/mode in s1/s0/s2. Full gate branches remain
native and are not replicated, bypassed or claimed executed in host SDK tests.

## Built PSP ABI check (our own object)

REA also disassembles src/tf1_api.o, symbol at.text1D24..1EBC,size408
(record rea-compiled-sdk.json,
ev_cbbd161374cbe3927b3bb048b40d4aea05090a94c90a0bb3332196e01b4a1cf0).
These offsets belong to our built object, not original libduel_eng. At1E90..1E98
it computes module base+219D8;1E9C sets t0=0,1EA0 a3=1,1EA4 a2=0,
1EA8 moves current descriptor toa1,1EAC JALRv1 and delay1EB0 supplies destination
a0. This verifies actual PSP compiler EABI argument placement, in addition to
x86 import fixtures. It is a static built-code check, not PSP execution. The
object has its own retained SHA256 and must not be compared to the EU PRX hash.

## Reproducible tests

- python3 tests/test_lua_selected_special_facedown.py: real Lua/registry/scoped
  selector,16 G0/G3/player/zone positives, filters/type/physical reindex, same-ID
  copies, wrong owner/key/zone/ref/count/arity/phase, SDK rejection, duplicate
  reply and following-LP stop. SDK endpoint controlled, no placement proof.
- python3 tests/test_selected_special_facedown_sdk.py: actual API/base+checked
  getter with x86 native imports;17 constructor invocations,120 rejected states
  (capacity/permission/zone/type/ref and nine query mutations across8 zone/player
  pairs). Reindex before call accepted; changed key/ID/owner/index/controller/
  zone/operand/owning effect rejected. Native constructor returns-1 in one
  explicit request-only case; SDK still returnsOK under its legacy contract.
- python3 tests/test_selected_special_facedown_mips.py: unchanged219D8 for288
  player/zone/slot/override/key/ID cases. Negative-slot early exit, face-up rule
  override, requested Defense, key/ID/GY flag, saved registers/stack verified.
  Standard MIPS32r2 EXT runs on Unicorn24Kc; not Allegrex/VFPU/PSP execution.
  Includes synthetic Spell-ID input as a counterexample: the observed request-
  building code packs it before the controlled213DC boundary. This cannot
  replace the public SDK Monster predicate; downstream type legality is excluded. E2D00/E0F04/DEA14/213DC are
  controlled boundaries; native permission gates and movement are not executed.
- Full sequential regressions, legacy monster API fixture, runtime/cost variants,
  make all and fresh extracted source build. Final results in CODEX_PROGRESS.md.

No PPSSPP/ISO/profile/saves accessed. No new runtime claim for Special observers.
