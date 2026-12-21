# 5G10.109 — Selected face-up Special Summon, native position policy

Implemented ctx:special_summon_selected(), append-only operation32.

```lua
return effect {
  target={zone="graveyard",player="self",count=1,kind="monster"},
  resolve=function(ctx)
    ctx:special_summon_selected()
  end,
}
```

Own existing Hand/GY/Deck/Banished count1 selector, G0/G3. A Monster is required
at resolution. Optional Monster pool filter remains supported in Hand/GY/Deck;
Banished stays unfiltered and rejects a non-Monster on resolution. No Fusion
Deck, opponent selector, position argument, raw card/index or arbitrary flags.
Candidate pools retain existing type-only filtering, not a new Special-Summon
legality enumerator. A Monster may be selectable yet fail native gates at
resolution; capacity/activation feasibility is not inferred from pool presence.
Off-field ctx.targets stays empty. The method returns no arrival object or
success receipt and does not automatically shuffle the Deck.

Lua delegates effect_special_summon_selected(ctx,0,zone,STANDARD_EFFECT), which
calls21BE4(destination,currentDescriptor,faceUp1,flags0). Wrapper sets native
position policy2 and forwards to219D8. Position resolution is left to the original
engine; this does not add a parallel Lua choice UI or force Attack/Defense.
Actual native UI/admission/arrival are outside current host proof. No proper
Fusion/Ritual semantics, ignore-conditions option or new EVENT/method tags.

## Reuse and compatibility

Private selected_special_summon_entry now supplies108's checked getter and
native permission seam to both public SDK methods. It preserves:
capacityE2BB0, player permissionD8574, Monster predicate, standard Hand/Deck
D85B8(dest,cardID,0), GY E9A88 / Banished E9C9C(dest,source,index), and physical
identity/card/player/index/controller/effect-owner revalidation after queries.
Pre-call reindex accepted; reindex or substitution during authorization rejected.
Outputs are published only after validation. No borrowed descriptor is retained
across a yield. This removes duplicated gate logic, not native restrictions.

C callers retain their existing advanced IGNORE_SUMMONING_CONDITIONS enum:
capacity/Monster/physical guards still apply, only its previous card/zone gate
policy is preserved. Lua cannot select it; an extra 'ignore'/position argument
raises an error and discards the reply. Unknown C authorization rejects.

The108 facedown method uses the same seam with STANDARD_EFFECT and keeps its
original constructor arguments0/1/0. Either31 or32 may appear at most once in
one worker reply, including mixed order. Duplicate requests fail before any
constructor can overwrite shared native request state. New method is RESOLVE
only; CHECK/cost misuse cannot submit it. SDK rejection stops following actions;
earlier accepted native requests are not rolled back.

SDK return remains request-only: native wrapper/constructor return is ignored
as before. A negative-slot constructor exit exists; a following LP operation
only proves submission order, not a reward conditional on an actual Summon.
No108 observer/game proof is upgraded or inherited by this API.

## REA evidence: original EU, private local analysis

SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI/read-only local PSPDEV objdump. No upload or ELF modification.
Records in build/evidence/5g10_109:

| Record | Range | Evidence ID |
|---|---|---|
| rea-position-policy-wrapper.json | 21BE4..21BF0 | ev_a65a337e6660f2fc7171ef63072afc7450a8474b5a47d6b6d35931a5c10af85e |
| rea-native-faceup-caller.json | 7AB10..7AB58 | ev_2adac5ca642161e553f02a52555828b825d5d7e2f194e8bf82ec3cf74b0beb52 |
| rea-native-zero-flags-caller.json | 7C154..7C194 | ev_a6e4de2c5e46efaabe9a459efd049759446c4c5707df0cb8c2c983970bec01e6 |
| rea-native-caller-return.json | 7C168..7C19C | ev_bc62679b3b4491f9dc07632ce38aa5157a760e0e4cfaf141adc2824204d6df1c |

All complete/exit0/untruncated/original unchanged.21BE4 move t0,a3 (00E04021),
21BE8 tail jump219D8 (08008676), delay21BEC loadsa3=2 (24070002).
Thus wrapper's fourth argument is flags, not position. It preserves supplied
faceUpa2 and chooses original position2; no arbitrary enum inferred from ID.

Positive exact caller:7C168 obtains native cursor via47334,7C178 setsface1,
7C180 JAL21BE4 (0C0086F9), delay7C184 clearsa3 (00003821), so flags0.
Counterexample:7AB30 setsface1 but delay7AB40 movesa2 toa3 (00C03821), giving
flags1 at7AB3C. An earlier zero at7AB18 belongs to a different call. This is
why a backward literal search alone is insufficient; actual delay-slot writes
are verified. New API mirrors the zero-flags policy, not the other named-card
path or its side effects. No card name is inferred from nearest registry rows.
7C188 explicitly clearsv0, then7C18C..7C198 restores the caller frame and
returns. Two additional original path slices execute this behavior with a
provided stack frame/cursor; they do not execute the full callback entry or
activation preconditions.

Constructor219D8 proof is retained in108: slot check, request packing, native
face-up rule, GY hint and controlled next213DC. New MIPS test executes the
original wrapper plus entire constructor with face1 and flags0. Raw position2
is verified; native position choice UI and final position are not executed.

## Built PSP ABI (our object, not original PRX)

REA rea-compiled-sdk.json,
ev_4ca47733a9af0245d3bbec5c5b1910e8d42790144d7455b21e0d64059d652079,
checks src/tf1_api.o symbol.text1DA8..1E04,size92.1DB8 calls the shared seam
with destination/entry output pointers in EABI t0/t1.1DD4/1DD8 reload entry/dest,
1DDC..1DE0 calculate module base+21BE4,1DE4 clearsa3 (flags),1DE8 JALRv0,
delay1DEC setsfacea2=1.1DF4 restores SDK seam status froms0, not the native
wrapper result. These offsets/hash belong to our compiled object only. Static
ABI/return check, no PSP execution or RAM-loaded relocation observation.

## Tests and exact scope

- python3 tests/test_lua_selected_special_faceup.py: real Lua/registry/scoped
  selector;16 G0/G3/player/zone positives, filters/type/physical identity,
  negative arity/phase/owner/reference/native denial, same-ID consecutive copies,
  duplicate32 and mixed31/32 both orders, rejected 'ignore' argument. SDK mocked.
- python3 tests/test_selected_special_faceup_sdk.py: actual API/shared seam/
  checked getters with x86 native endpoints;17 standard wrapper invocations,
  one legacy C ignore-policy invocation,120 denial/query-mutation combinations.
  Capacity still applies under ignore policy; unknown authorization rejects.
  Wrapper face1/flags0 and request-only return verified. No native permission
  implementation or actual game movement executed.
- python3 tests/test_selected_special_faceup_mips.py: unchanged21BE4+219D8,
  288 player/zone/slot/global-rule/key/ID combinations plus2 original caller
  path slices with supplied frame, face1/policy2/flags0,
  stack/saved registers, negative slot and GY flags. Imports/213DC controlled.
  Standard MIPS32r2 EXT on Unicorn24Kc, not PSP/Allegrex/VFPU execution.
-108 Lua/SDK/MIPS regression, legacy monster API, runtime/cost variants, full
  sequential host suite, make all and fresh source ZIP build.

No emulator/ISO/profile/saves interaction; current build is host/static+PSPDEV.
