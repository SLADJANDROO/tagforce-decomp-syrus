# Native primitive coverage and Lua bridge — 5G10.122 (2026-11-17)

Scope: original EU `libduel_eng.prx`, SHA256
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This update uses **binary/static and host-only** evidence. No PPSSPP was used.
A C helper, a Lua method, a native producer and a passive continuous lifecycle
are different coverage claims; none implies the others.

## REA use and tool limits

Official installed REA 6.9.0 CLI was used for `inspect-binary-layout` against
the actual PRX. It returned `provider_unavailable`: this operation requires an
explicit `REA_PWNTOOLS_PYTHON` with pwntools 4.15.0, pyelftools 0.33, Unicorn
2.1.2. A later isolated Python environment supplied these exact versions and
repeated the real layout operation: REA then rejected the actual PSP ELF type
as outside its EXEC/DYN/REL profile (`unsupported_target`). Installing the
requested dependencies did not establish PRX support. Evidence is in
`build/evidence/5g10_69/rea-original-layout.json`. The existing
REA Ghidra adapter's PRX refusal is recorded in CODEX_PROGRESS.md. REA did not
decompile this PRX. Selected instructions were decoded with local Capstone,
and the reproducible stdlib audit checks exact original words and actual ELF
.text mapping without modifying the image or converting its ELF type.

## Instantaneous field actions implemented in Lua

The callback already had genuine native selected-CardRef handling. This update
extends that same bounded worker-command route to four existing native SDK
operations; no new MIPS hook, event bus, raw-coordinate or card-ID targeting.

| Lua resolve method | Native entry | Proven original argument distinction |
|---|---|---|
| `ctx:destroy(target)` | `+0xCA1AC` | native destruction gate `+0xE8290`, mode 1, then `+0xCA0C0` |
| `ctx:return_to_hand(target)` | `+0xCA534` | `+0xC9D80`, zone `0x0B`, flags 0 |
| **`ctx:banish(target)`** | `+0xCA378` | `+0xC9D80`, zone `0x0F`; SDK supplies original a3=0 |
| **`ctx:send_to_graveyard(target)`** | `+0xCA94C` | `+0xC9D80`, zone `0x0E`, flags 0; no destruction alias |
| **`ctx:return_to_deck_top(target)`** | `+0xCA608` | `+0xC9D80`, zone `0x0D`, flags 0; native default deck path |
| **`ctx:return_to_deck_bottom(target)`** | `+0xCA64C` | same zone/callee, delay `lui a3,0x80` gives flags `0x00800000` |
| **`ctx:release(target)`** | SDK `effect_release_monster_set` → `+0xC9D80` | real context, release gate `+0xE2F08`, zone `0x0E`, flags `0x1000`; resolution, not activation cost |

All methods accept only the exact table supplied in `ctx.targets`, backed by
an authenticated selected native **monster** operand. Lua cannot supply a
player/position table. The game callback re-reads that operand, checks its live
coordinates against the snapshot and reapplies native targetability before
calling the existing SDK wrapper. Native field movement itself remains in the
original engine. Spell/Trap target selection is not added by these methods.

Example of authoring a field-targeted spell (card identity remains in TOML):

```lua
return effect {
    target = function(ctx)
        ctx:select_target(ctx:monsters("opponent"), 1)
    end,
    resolve = function(ctx)
        if ctx.targets[1] then ctx:banish(ctx.targets[1]) end
    end,
}
```

### Original positive/negative evidence

- Original file registration `0x104F7C`: card 4262 → slot0 `+0x7B548`;
  body includes `+0x7B60C JAL +0xCA378`, delay `a3=0`. This native banish
  call does not use the destruction wrapper.
- Registration `0x103CBC`: card 6212 → slot0 `+0x9C114`; target is revalidated
  at `+0x9C158 → +0x48F78`, then `+0x9C170 → +0xCA608` on the positive branch.
- Registration `0x10434C`: card 6442 → slot0 `+0x9F338`; revalidation at
  `+0x9F384 → +0x48F78`, then `+0x9F39C → +0xCA64C`. This is the bottom-deck
  positive; the previous top-deck wrapper is a flag-level counterexample.
- Registration `0x108AA4`: card 4737 → slot0 `+0x7DF2C`; branch at
  `+0x7E0D4` uses `+0x7E0DC → +0xCA94C`, distinct from destruction.

The script validates those registration pointers directly in the original
file, not solely from the existing CSV. Direct call counts are instruction-word
inventories, not complete dynamic reachability proofs.

### Failure boundaries

A Lua exception discards **all recorded commands before any native call**.
For example, gain-LP followed by a forged target does not gain LP. Once native
commands begin executing, there is no generic undo: a native rejection stops
later operations, but successful earlier mutations are not reversed. Do not
call this a transactional rollback of native game state. An instance replaced
at the same position fails the original selection identity check.

## Instantaneous effect damage implemented in Lua

`ctx:deal_damage(amount [, "self" | "opponent"])` now records a bounded
worker command, exactly like recovery/draw recipient selection. The default is
**self**, not a fixed player or implicit opponent. Amount must be an integer in
1..65535. The callback invokes `effect_deal_damage` with the **original actual
native context pointer**, explicit recipient and amount. No copied context,
negative gain-LP, battle-damage alias or direct LP write is introduced.

Static positive: original file record `0x109B3C` maps native card 6587 to
slot0 `+0xF1C0C`. That body extracts controller from context byte +2, loads 500
at `+0xF1C28`, calls `+0xBD388` at `+0xF1C2C` with delay-slot subtraction
`a1=1-controller`. Router `+0xBD388` inspects source/proxy lifecycle byte +4 and
may read native extended context +0x18/+0x1A. It passes source-card attribution
to core `+0xBD4B4`. This explains why forwarding the original context matters.

Counterexamples: fixed LP cost routes through `+0xBD2E8`; recovery through
`+0xBE1CC`. Neither is substituted for effect damage. Original damage core's
`+0xBD55C/+0xBD568` comparison/clamp bounds values at 65535. Lua rejects 0 and
65536 **before dispatch** rather than relying on native truncation/clamping.

Native prevention/interception may result in no LP loss. The existing adapter's
OK means the router was dispatched, not that damage was inflicted. Host tests
use a non-mutating router returning 0, verify real context pointer, owner 0/1
and relative recipients, and preserve that distinction. Faulty amount/player
syntax discards earlier queued LP commands. Engine-unavailable rejection stops
subsequent commands; no universal native transaction rollback is invented.

## Other existing coverage: C SDK versus Lua

| Primitive family | Existing C surface/evidence | Current Lua gap / next work |
|---|---|---|
| LP recovery, draw, effect damage | `tf1_api.h`, `tf1_damage.h`; `+0xBE1CC`, `+0xBEBFC`, `+0xBD388`; typed worker operations exposed | Generic LP loss remains separate, not negative recovery or damage |
| Discard/LP/release costs | `tf1_spells.h`, native slot2/slot3 handling | More composed costs require explicit per-effect ownership/lifetime |
| Off-field moves and summon | Physical selector/checked getter and C SDK; Lua selected movement/Set/reveal/Special up/down through109, typed Deck sequences110 | Per-method contracts in appended milestones; arbitrary yielding composition and proper-method provenance remain incomplete |
| Hand/Deck/GY | Random discard/exchange plus later selected physical off-field operations | Generalized multi-step selection and more instant-operation consumers remain incomplete |
| Counters and position | Five new Lua methods through actual adapters (5G10.70), signed16/channel0, hidden data stays masked | Additional channels/types, generalized control and lifecycle remain separate |
| Control | `tf1_control.h`, `tf1_exchange.h` | Native eligibility, serial checks and lifetime contracts before Lua exposure |
| Temporary ATK/DEF | `tf1_stats.h`, `tf1_advanced_effects.h`; additive key consumer/lifetime evidence in `research/additive_stats_abi.json` | Lua descriptors and typed native operations still needed; no blanket numeric record API |
| Battle policies/multiple attacks | `tf1_advanced_effects.h` | Native policies differ (per monster/equipment/GY/max); precedence/history gaps remain explicit |
| Monster restrictions | `tf1_restrictions.h`, `tf1_monster_rules.h` | Native keys and applicability must be tied to individual effects, no replacement global flags |
| **Player continuous/timed rules** | `tf1_player_rules.h`: Waboku, Meteor Rain, Time Seal; `tf1_extended_tools.h`: attack declarations/skip battle/Cold Wave; `tf1_expansion_tools.h`: named-spell/hand-limit policies | Must remain first-class player recipients; not modeled as fake monsters. Dedicated rule lifetimes and cleanup required |
| Source-bound continuous modifiers | `tf1_relations.h`, `research/source_bound_record_abi.json` | Historical additive keys cannot simply become source coordinates/class≥6; dedicated consumer encoding required |
| Continuous admission/removal | Native applicability/record lifecycle code and partial C adapters | Automatic passive installation/reinstallation, overlapping sources, source departure/control changes remain incomplete |

This table is a capability map, **not** a claim that every primitive in the game
is known. Existing research JSON files hold earlier ABI anchors with their own
status/limits. Every future Lua exposure must preserve those limits. Prioritize
instantaneous movement/LP/selection first, then duration-bearing records,
player rules and finally general source-bound continuous effects.

## Reproduction

```sh
python3 scripts/codex/audit_instant_field_actions.py \
  --original originals/gmodule/libduel_eng.prx
python3 tests/test_instant_field_action_abi.py
python3 tests/test_5g10_69_field_actions.py
python3 tests/test_5g10_69_damage_lua.py
```

The binary suite checks hash, mapping, calls/delay slots, distinct flags and five
original registrations. The real-Lua host suite checks all four new action
routes, opponent recipient preservation, moved physical target rejection,
forged-table command rollback and native failure stopping subsequent LP gain.
Legacy fixtures explicitly fail closed if a newly added action is unexpectedly
reached; they do not silently mock it as success. Damage additionally checks both controllers, recipient relativity, strict bounds
and actual native context forwarding. All results remain host/static.

## 5G10.70 follow-up

Seven more instantaneous Lua methods and the target-authentication regression fix
are verified in the new focused reports. The native operation message is now8
bytes with an explicit signed value for counters. No native game binary ABI was
changed. REA cross-objdump Evidence succeeds through the local PSPDEV reader;
see `REA_MCP_2026_11_15.md`. Raw event1E is not a reliable GY event name:
`NATIVE_EVENT_1E_COUNTEREXAMPLE.md` supplies verified banishment counterexamples.

## 5G10.71 follow-up (2026-11-15)

See RAPPORTO_5G10_71.md at repository root, EFFECT_SYSTEM_COVERAGE.md,
DECK_INSTANT_LUA.md, OFFFIELD_LUA_SELECTION.md, LUA_ALLOCATION_PROTECTION.md,
NATIVE_SUMMON_ORIGIN_AUDIT.md and NATIVE_G1_QUEUE_LIFETIME.md.
New commands17..20, static own Hand/GY manual selector and bounded original
queue/origin evidence; binary/host/PSPDEV only. No PPSSPP claim.
Full sequential reproduction: `bash scripts/codex/run_checks.sh --full`.

## 5G10.74–75 implementation

Static own Deck count1 target enabled for manual G0/G3; selected_to_hand
reuses native physical entry, shuffle remains explicit. New command21
banish_selected_graveyard() consumes own GY selection. No generic filter,
cost, opponent zone, G1 targeting or new event alias.
See OFFFIELD_LUA_SELECTION.md, SELECTED_GRAVEYARD_BANISH_LUA.md and root
RAPPORTO_5G10_74/75.md. Native MIPS CPU tests explicitly mock external
effects; no PPSSPP proof. Legacy scripts/five HERO workflow retained.

## 5G10.76–77 implementation

Added command22 shuffle_selected_into_deck() for own selected Hand/GY and
command23 banish_selected_hand_facedown() for own Hand. Existing native
static count1 G0/G3 selector, real SDK adapters and physical revalidation.
No new filters/cost/opponent/G1 target or timed-return policy. See
SELECTED_SHUFFLE_LUA.md, SELECTED_HAND_FACEDOWN_LUA.md and root reports76/77.
Native CPU tests4100+4096 use explicit external-call mocks; no game proof.

## 5G10.78–79: native kind filters and header dependencies

Optional target.kind="monster" or "spell" on existing own Hand/GY/Deck
count1 G0/G3 selector; native predicate in pool and revalidation. Omitted
kind remains all-card. Unknown kinds/Lua filter callbacks rejected.
See OFFFIELD_KIND_FILTERS.md and root reports78/79. PSP_HEADER_DEPENDENCIES.md
records reproduced missing .d, fix and actual isolated header-touch rebuild.
Static/host/original-CPU-isolated/PSPDEV only; no gameplay proof.

## 5G10.80–82

Added trap/field_spell/nonfield_spell native kind filters; spell still
includes Field and other Spells. Own Hand/GY/Deck,count1,G0/G3. Exact NUL
key/value validation fixes reproduced filter loss. See
TRAP_FIELD_KIND_FILTERS.md, LUA_DESCRIPTOR_BYTE_VALIDATION.md and root reports.
No new event admission/cost/G1 selector or runtime proof.

## 5G10.83–84 own Banished selection

Unfiltered zone="banished",self,count1,G0/G3 added. selected_to_hand and
shuffle_selected_into_deck reuse native physical-key paths. Classified
filters rejected here; no opponent/cost/G1 selector. SDK return/shuffle is
batch dispatch; original phased timing/RNG equivalence remains unproven.
See BANISHED_SELECTION_LUA.md and root reports83/84. No gameplay proof.

## 5G10.85–86 standalone native phase procedure

resolve={native="shuffle_all_banished"} delegates original F30E4 with exact
phase returns, manual G0/G3 only, no costs/conditions/targets/events/mixed
actions. Native batch retained; no generic Lua yield/cancellation. See
NATIVE_PHASED_BANISHED_PROCEDURE.md and root reports85/86. Host/CPU/build
proof only; game activation not observed. Root NUL-key validators5/6/7 fixed.

## 5G10.101 — implemented Lua resolution release

See [LUA_RELEASE_TARGET.md](LUA_RELEASE_TARGET.md). New RESOLVE
`ctx:release(ctx.targets[1])`, opcode24 ->actual release SDK,real context,
identity/gate revalidation and0E/1000 native lowering. Legacy COST release(int)
preserved. Exact manifest-only example,G0 registry and SDK host integration
tested; native30-case ABI test. No game proof/G1 selector/new cost semantics.
Default five HERO unchanged; optional custom Normal Spell demo variant included.

## 5G10.102 — implemented selected Deck face-down banish

See [LUA_SELECTED_DECK_FACEDOWN_BANISH.md](LUA_SELECTED_DECK_FACEDOWN_BANISH.md).
New `ctx:banish_selected_deck_facedown()`, own native Deck/count1 G0/G3,opcode25,
real API key revalidation ->BF72C(player,key,80hex). No Capsule delayed return
or implicit shuffle. Host Lua/actual SDK and4096 original-MIPS cases verified;
consumer/game remains unproven. Optional demo and default five HERO preserved.

## 5G10.103 — Lua selected Deck Spell Set

Implemented opcode26 ctx:set_selected_deck_spell(), native own Deck/count1,
physical identity and mandatory non-Field Spell/type/owner/free-S/T guards.
One Set per reply; native C440C packet verified in5120 original-MIPS cases.
Separate activation lock and deferred shuffle are not supplied by this primitive.
Host/static+PSPDEV verification; no game proof. Details and reproducible tests:
[LUA_SET_SELECTED_DECK_SPELL.md](LUA_SET_SELECTED_DECK_SPELL.md).

## 5G10.104 — specific Set/shuffle continuation

Implemented resolve={native="set_deck_spell_and_shuffle"}, mandatory own Deck/
count1/nonfield_spell. Native selector and G0/G3 reused; per-context pending
marker,80->7F->0, no worker replay/duplicate commands. Original Drill phases
and C05F8 shuffle packet verified; no activation lock supplied. Host/static+
PSPDEV scope, consumer/game completion unproven.
[LUA_SET_DECK_SPELL_AND_SHUFFLE.md](LUA_SET_DECK_SPELL_AND_SHUFFLE.md).

## 5G10.105 — Lua Hand/GY Spell or Trap Set

Added ctx:set_selected_spell_trap(),operation27,own Hand/GY count1,G0/G3.
Native type/owner/free-S/T checks plus new checked selected getter prevent a
same-ID/stale-key SDK request. Duplicate Set reply rejected before dispatch.
16 Lua combinations,48 actual SDK requests and10240 MIPS packet cases tested.
No implicit shuffle/Trap timing override; native consumer remains unproven.
[LUA_SET_SELECTED_SPELL_TRAP.md](LUA_SET_SELECTED_SPELL_TRAP.md).

## 5G10.106 — Selected off-field reveal request

Added ctx:reveal_selected(),operation28,own Hand/GY/Deck/Banished count1,G0/G3.
SDK now uses105 checked physical getter. Native command table2B->CDBAC->D6580
forwards first parameter to UI event36;512 original-handler cases tested.
Matching literal2B in other UI calls is explicitly a different namespace.
Lua/API host tests and PSPDEV validation; no new game visibility/admission proof.
[LUA_REVEAL_SELECTED_OFFFIELD.md](LUA_REVEAL_SELECTED_OFFFIELD.md).

## 5G10.107 — Two mass Spell/Trap operations

Added return_all_spells_traps_to_hand()/destroy_all_spells_traps(),opcodes29/30.
Real SDK builds one both-player S/T+Field mask, excludes matching live source;
same-ID replacements remain included. Empty set stops following operations.
CA5FC/CA0C0 preserve C9D80 destination/flags and real ctx. Host/native-wrapper
validation + PSPDEV scope, no game batch completion/replacement proof.
[LUA_MASS_SPELL_TRAP_ACTIONS.md](LUA_MASS_SPELL_TRAP_ACTIONS.md).

## 5G10.108 — Selected standard Special Summon request

Added ctx:special_summon_selected_facedown(),operation31,own four-zone/count1
selector,mandatory Monster and standard native permission gates. Checked
physical selection before/after queries; duplicate request per reply rejected.
Native219D8 may override face0; negative slot is a separate constructor exit.
17 SDK invocations/120 rejected states and288 original constructor cases tested.
No proper Fusion/Ritual label, success receipt or new observer proof.
[LUA_SELECTED_SPECIAL_FACEDOWN.md](LUA_SELECTED_SPECIAL_FACEDOWN.md).

## 5G10.109 — Face-up Special Summon with native position policy

Added ctx:special_summon_selected(),opcode32,existing own four-zone/count1
selector. Lua uses standard authorization and21BE4 face1/flags0/position2.
Shared checked/query seam preserves108 facedown behavior. Mixed31/32 duplicate
reply rejected; advanced C authorization not exposed to Lua. Host/SDK/288 native
wrapper-constructor cases; no actual position UI/arrival/proper-method proof.
[LUA_SELECTED_SPECIAL_FACEUP.md](LUA_SELECTED_SPECIAL_FACEUP.md).

## 5G10.110 — Deck Summon / shuffle native sequences

Added native special_summon_deck_and_shuffle and
special_summon_deck_facedown_and_shuffle (procedures3/4). Strict ownDeck/count1/
Monster; shared per-context state,80->7F->7E->0, one request/one shuffle attempt.
Legacy Set2 keeps80->7F->0. Original32 native phase chains +12 enumerator
cases establish source/timing comparisons, not queue drain/arrival. Standard
SDK reused; no named-card mode1/filter/activation policy or proper method tag.
[LUA_DECK_SUMMON_AND_SHUFFLE.md](LUA_DECK_SUMMON_AND_SHUFFLE.md).


## 5G10.111 — native Deck shuffle consumer and RNG

CMD54 table->CDE3C->D5568, UI wait, packet seed, DF794 permutation,
DE650 original COP1 descriptor swap and47884/478B8 original RNG now tested.
144 scenarios+2 unknown-stage negatives PASS;36 unmocked-RNG scenarios
(24 reach RNG), opposite player/tail/physical descriptors protected.
No new Lua operation; C/SDK contract unchanged. UI controlled, isolated MIPS
consumer execution is not game/outer-dispatcher proof. Initial24KC COP1 trap
resolved by24KF/CU1 for unchanged original instructions. Details:
[NATIVE_DECK_SHUFFLE_CONSUMER.md](NATIVE_DECK_SHUFFLE_CONSUMER.md).


## 5G10.112 — action queue lifecycle and integrated shuffle

REA verified CD700 admission (mode3 suppression/count<256/halfword payload),
CE07C FIFO fetch/compaction/reset, CD8C4 real dispatch and CMD54 consumer.
Five two-command scenarios, global/consumer busy retries, full256 compaction,
bit3 completion handshake, no replay, count/mode/truncation negatives PASS.
Original RNG/swap execute; UI/copy/packet-callback endpoints controlled.
No product changes or game proof. Alternate transport not covered. Details:
[NATIVE_COMMAND_QUEUE_LIFECYCLE.md](NATIVE_COMMAND_QUEUE_LIFECYCLE.md).


## 5G10.113 — alternate action mailbox and framing

REA+original-MIPS tests cover CD870->CE07C/CDF90->dispatcher/consumer,
outgoing header7, completion8 and original EF8DC/EFA80/EF910 framing/counter.
10 received+6 outgoing cases, busy/handshake/no replay, local FIFO preservation,
mailbox overwrite/truncation and96 counter cases PASS. Product unchanged;
transport/UI endpoints controlled, no network/game proof. Details:
[NATIVE_ALTERNATE_ACTION_DELIVERY.md](NATIVE_ALTERNATE_ACTION_DELIVERY.md).


## 5G10.114 — native draw movement and physical trigger subject

REA+original MIPS: BEBFC/BE2B8 request,CMD55/D4CBC consumer,DFAD0/DF934
Deck pop,E9E0C Hand append,DE644 word copy.192 consumer combinations,
40 producer cases,prevention/shortfall/property/redirect negatives PASS.
Watapon6092 group2 record and9A8BC/DF088 physical-key resolver:16 cases PASS.
Collector25 is prepared before movement, not arrival receipt; admission controlled.
No generic custom draw trigger/API added; product unchanged. Details:
[NATIVE_DRAW_TRANSFER_AND_SUBJECT.md](NATIVE_DRAW_TRANSFER_AND_SUBJECT.md).


## 5G10.115 — draw eligibility and native Watapon admission/prepare

Original65AE0->654B0->49520->678B8/6779C tested with real group2 row;
72 cases preserve event25/location16/key/payload and XOR effectiveplayer.
Shared5C4D8 prepare phases, exact0/1/FFFFFFFF returns and A8C30 callback
covered. Notification eligibility25 exhaustively limited to IDs4947/5404.
Lookup/gates/UI controlled; no custom Group1 draw trigger or game proof.
[NATIVE_DRAW_ADMISSION_AND_PREPARE.md](NATIVE_DRAW_ADMISSION_AND_PREPARE.md).


## 5G10.116 — real registry lookup and pending draw request insertion

48D74 binary search tested across65536 group/event/ID combinations; native
lookup bounds are last indices (765/455/176/214 actual rows). Group2/event35
routesgroup0.72 original49E40->admission->lookup->condition->49BB0 cases
and2 same-ID queue sequences preserve full24-byte context/key/payload.
No simulated lookup/insertion on this path; native resource/gate/zeroing imports
remain controlled. No new custom Group1 event or game proof.
[NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md](NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md).


## 5G10.117 — native serial0/1 fallback identity

DEDA4 real ID-table search:preferred side first,then other;lowest matching
index per side,no location/liveness proof.1024 direct searches+96 queue
cases and boundary/duplicate cases PASS.49E40/49BB0 can derive twice and
no-match0 may still insert under allowed gates. Rawplayer vs route-XOR
condition separated. No native permissive fallback adopted for custom identity.
[NATIVE_SERIAL_NORMALIZATION.md](NATIVE_SERIAL_NORMALIZATION.md).


## 5G10.118 — promoted draw entry to physical resolver

Actual49E40/admission/lookup/insertion->4DE54->49744->9A8BC/DF088
verified with two same-ID requests and separate keys/payloads.18 cases include
reorder between resolutions,missing/replaced cards,player routing and gates.
Four filtered4DF78 cases show at most one selected entry/call. Constructor/
queries/copy/filter predicate controlled; full scheduler/game not executed.
[NATIVE_DRAW_QUEUE_TO_RESOLVER.md](NATIVE_DRAW_QUEUE_TO_RESOLVER.md).


## 5G10.119 — original outer-frame selected stages

Real4BA48 frame prologue selects last activeentry, passes previouspointer;
stages5/6 ownership/phase/Watapon resolution linked to constructed queue.
12 two-entry cases+2 preflight negatives,101 pop/empty102/103 barrier/104
default PASS. Earlier0..4 and7..100 explicitly fixture-skipped;4AC60 outer
selector only statically inspected. No full scheduler or game/custom-event proof.
[NATIVE_DRAW_OUTER_FRAME_STAGES.md](NATIVE_DRAW_OUTER_FRAME_STAGES.md).


## 5G10.120 — active selector and prepare-result correction

Actual4AC60 stages0..3,real49690/49644/5C4D8/registry/condition:16
controller/route/cursor/outcome combinations+blocker+4 arranged handoffs PASS.
Caller treats prepare1 positively,FFFFFFFF negatively;111CB4 is not simply
busy.115 description corrected, native measured results unchanged. Initial
subtest stops3; natural extension below covers selected0..8.11..14/UI
acquisition/group0 scan remain unexecuted; no new Lua event.
[NATIVE_DRAW_ACTIVE_SELECTOR.md](NATIVE_DRAW_ACTIVE_SELECTOR.md).

120 natural extension:16 additional two-entry cases follow original0..8 with
actual cursor advance/keep-or-remove compaction/postprepare callback and
key/payload flags;stop11 or all-rejected exit. No cursor/terminal arrangement
in this extension. Action12 submission and blockers remain controlled;11..14
not executed. See NATIVE_DRAW_ACTIVE_SELECTOR.md natural-extension section.


## 5G10.121 — natural late-selector handoff to frame0

32 sourceplayer/routebit/turnplayer/outcome combinations follow original
selector0..8/11..15 to frame0 or all-rejected exit. Actual4A524/4A800
entry/earlyreturn; fixed routeword1 and controlled responsequery0. Field scan
turnplayer order separate from opposite/self response query order. Key/payload
preserved. No arranged cursor/terminal/frame phase in natural test.
[NATIVE_DRAW_NATURAL_HANDOFF.md](NATIVE_DRAW_NATURAL_HANDOFF.md).


## 5G10.122 — natural selector to first frame resolver

64 sourceplayer/routebit/turnplayer/outcome/Hand-order combinations connect
actual selector to actual4BA48 stages0..6,real dispatcher/Hand lookup,reach7
without arranged phases/cursor. Zero-target/source-unmarked path,controlled
66ED0/486FC/65BF0/constructor and other query/UI boundaries remain explicit.
All-negative exit andlast-retained key/payload/previouspointer verified.
[NATIVE_DRAW_NATURAL_FRAME_ENTRY.md](NATIVE_DRAW_NATURAL_FRAME_ENTRY.md).


## Continuation123–125: bounded original draw-frame cycle

Three steps completed:123 follows frame7 to100 (position16, group2, zero
targets, FC108=0);124 verifies busy/idle100->101 with original47D40 on
zero snapshots;125 executes native pop/restart1, remaining physical Hand
lookup, empty102 cleanup,103/104 completion and original outer pump4E0A0
through idle0. Four focused64-case matrices PASS; final sequential full
suite and make all PASS. Five HERO scripts remain staged.

REA original EU disassembly and instruction/field evidence are indexed in
[NATIVE_DRAW_COMPLETE_FRAME_CYCLE.md](NATIVE_DRAW_COMPLETE_FRAME_CYCLE.md),
with separate stage7/barrier documents. This is host execution of original
MIPS with controlled imports, not a complete native draw implementation or
PPSSPP proof. Constructor21BE4 remains a nonmutating capture; source,
preflight, query, UI, command, busy and snapshot endpoints remain controlled.
No new Lua API/event and no product C/header/assembly modification.
Next priority: replace controlled dependencies with evidenced native paths,
then extend independently proven event families; all-event/all-primitive
coverage remains incomplete. Reproduce with the four test_native_draw_*
completion/cycle wrappers listed in the linked document, then
`bash scripts/codex/run_checks.sh --full` and `make all` sequentially.


## Continuation126–129: four native dependencies integrated

Actual65BF0/49808 preflight,486FC bookkeeping,47BB0 with47A90/47B1C guards,
and66ED0 source policy now execute cumulatively in the bounded natural draw
outer-pump cycle.384 focused cycles and109 boundary cases PASS. The new
source-policy and snapshot cases include positive/negative branches, actual
packed writes and110454 side effect. Classification and rule-query providers
remain controlled; constructor does not mutate state. No new product C/Lua
API or game proof. Existing123–125 tests retain dependency level0 by default.
Detailed addresses/opcodes/callers, REA IDs, explicit remaining mocks and
reproduction: [NATIVE_DRAW_NATIVE_DEPENDENCIES.md](NATIVE_DRAW_NATIVE_DEPENDENCIES.md).
Final cumulative regression/build status is recorded in CODEX_PROGRESS.md.


## Continuation130–139: nine native query bodies and integrated state tests

Ten reverse steps completed,1810 focused scenarios PASS: global countE0F04,
first-indexE0988,per-player countE0C90,Hand predicate countEA298,position
filterDAF9C,occupied Monster countE2354,target/context maskDDB88,effective
field IDDF3F0,linked-record traversalDAB1C,then integration.64 natural cycles
and22 native snapshot/source integrations are part of that total. Distinct
return/filter/exclusion semantics and native ID branches are preserved;
count/index/mask/effective ID are not interchangeable with physical actor keys.

Detailed contract, addresses/opcodes/callers, counterexamples, controlled
providers, REA identities and reproduction:
[NATIVE_STATE_QUERY_HELPERS.md](NATIVE_STATE_QUERY_HELPERS.md).
Original DB/property leavesFC0F0/FC108/FC148/FC150/FC158 remain unresolved
libehsys imports; no provider among22 supplied PRXs. Exact NIDs recorded.
Constructor21BE4,UI/transport/busy/zero/copy remain controlled. No new product
C/Lua change or game proof; all-event/all-primitive coverage stays incomplete.
Cumulative full-suite/build result is recorded in CODEX_PROGRESS.md.


## Continuation140–149: constructor and protocol boundaries

Ten reverse steps,8744 focused scenarios PASS (8192 are the small1D54C
ID-domain test;552 cover other routes). Native slot policy/preference,physical
locator,constructor,side-inversion predicate,player flag writer/submission,
protocol15/16 receiver and action22 consumer tested. Integrated149 runs48
natural cycles with <=1 accepted request per independent case and16 controlled
constructor/record/receiver paths. Native action remains pending after G1 pump
idle0; this does NOT prove movement/source removal/Summon arrival.

Details,opcode/offset/caller evidence,positive/negative cases and REA IDs:
[NATIVE_CONSTRUCTOR_AND_PROTOCOL.md](NATIVE_CONSTRUCTOR_AND_PROTOCOL.md).
Provider leaves,transport/UI,busy and zero/copy remain controlled. No C/Lua
product change or new event/API;physical identity remains separate from IDs.
Next boundary is the pending-action consumer/movement state machine, not more
nominal frame completion tests. Full cumulative suite/build result in progress.


## Continuation150–159: native Hand-to-Monster memory transfer

Ten reverse steps,732 focused scenarios PASS. Actual pending scheduler20530
routes constructor kind3 to1F324; Special phases0/1/2 produce0x60/0x2D.
Native descriptor getter/copy/equality,Hand deletion/compaction,source wrapper,
Monster placement and actual0x2D consumerCC428 now execute with identity intact.
Integrated159 captures the native move packet,reindexes Hand,delivers it through
originalCD8C4/CC428 and verifies requested6092 key258/511 on field while the
other same-ID copy remains in Hand. Source count2->1 and descriptor shifts are
native mutations; final tail zero is performed by a controlled imported leaf.

Limits:CD700 enqueue/delivery,DB/UI/busy/zero/copy leaves remain controlled;
other emitted actions0x60/0x45 are not consumed. Stop at Special phase9,
before collector/G1 admission/0x200A0. No game or generic observer proof,no
public Lua/API or product C change. Same-controller Hand->Monster only.
Detailed offsets/opcodes/callers/REA/positive-negatives/reproduction:
[NATIVE_PENDING_MOVEMENT.md](NATIVE_PENDING_MOVEMENT.md).
Next priorities:phase9 admission,actual native FIFO ordering,other source zones.
Full cumulative regressions/build status is in CODEX_PROGRESS.md.

## Binary RE continuation160–179 (2026-11-18)

Twenty steps and1041 focused scenarios are documented in
[NATIVE_POST_MOVE_G1_AND_FIFO.md](NATIVE_POST_MOVE_G1_AND_FIFO.md) and
[report179](../STORICO/RAPPORTI_175.md#rapporto-5g10-179). Native FIFO/dispatch and commands
22/60/2D/45 now compose with five source arrays and original Special producer
into G1 pending insertion. Condition leaves D8914/B8C28 remain controlled; no
resolve,all-event coverage,Fusion/Ritual provenance or game proof follows.
Native array deletion,field admission,record queries and cleanup selection
were tested separately.169 adds a pointer-alias counterexample after GY/banish
compaction: controlled free receives the next/stale descriptor's matching
record. Preserve pointer ownership explicitly in future primitives; do not
label this a reachable game defect without caller and runtime evidence.
No product C/Lua changes. Current scope remains binary RE,not PPSSPP.

## Binary RE continuation180–183 (2026-11-18)

[NATIVE_G1_CONDITION_QUERIES.md](NATIVE_G1_CONDITION_QUERIES.md):542 focused
scenarios across side/rule gate D8914, original table lookup B8B58, query B8C28
and callback6550 B64DC, appender B88B4, and native G1 admission. Whole-function
D8914/B8C28 stubs removed from the183 path only; inner rule queries and imported
classification remain controlled. Counter restore is not buffer rollback;
saturation511 still writes cell511. Lookup sentinel65535 is index364.
No product C/Lua change, prepare/resolve or game proof. See progress for final
cumulative regression/build results. The179 five-source integration is retained
as its own test;183 extends the condition boundary rather than that entire FIFO.

## Binary RE continuation184–186 (2026-11-18)

[NATIVE_FIELD_RULE_G1_PROMOTION.md](NATIVE_FIELD_RULE_G1_PROMOTION.md):1504
focused cases execute E0C90/E0F04/DF3F0 inside original6550 condition and
admission,then promote two admitted copies with original4DE54. All48 record
bytes and distinct actor keys258/511 survive,same/different owners. A changed
terrain predicate is not rerun by this promotion;later checks remain unstudied.
Catalog FC150/FC108/FC0F0 imports remain controlled:stub jr-ra/nop is not the
provider. Rechecked22 local modules,no libehsys export. No ISO/EBOOT interaction.
No product C/Lua change,prepare/resolve or game proof. Final verification in
CODEX_PROGRESS.md. This is composition of known query/promotion bodies with the
new condition path,not first discovery of those functions.

187 adds30 direct originalA5A54 stage0–3 tests,total184–187=1534. Native
slot4 registry verified at VA1072A4/file107304. UI/selection/A300C controlled;
no actual scheduler entry or completed effect. See the same boundary report.

## Binary RE continuation188–191 (2026-11-18)

[NATIVE_SELECTION_OPERANDS_AND_FIFO.md](NATIVE_SELECTION_OPERANDS_AND_FIFO.md):
262 focused cases,original47820 ranked getter,A300C/A2E18 operand,C45C8
request,stage3 up to actualCD700 queue and470F0 initializer with B8BC8 query.
Getter miss returns one-past-count,notNULL. Context operands truncate low9 key
and low4 zone while packets retain low16;these helpers are not bounds-safe
custom API entrypoints. Ranking and UI replies remain test inputs. UI/catalog/
imported zero and F7468 remain controlled. No command29 consumer,actual movement
or completed effect proof. All four wrappers registered before full regression;
final status in CODEX_PROGRESS.md. Product C/Lua unchanged.

## Binary RE continuation192–195 (2026-11-18)

[NATIVE_COMMAND29_SOURCE_REORDER.md](NATIVE_COMMAND29_SOURCE_REORDER.md):136
focused cases execute full9-bit source lookup, GY/banish reorder with sidecar,
consumerD1D80 phases and native stage3->FIFO->dispatch29 composition. Source
counts stay unchanged;no banishment or completed effect proof. Earlier prose
using bits22..27/7bit was incorrect:shift18/24 extracts8bit,bits22..29;owner
bit13 gives9bit. Four added high-bit scenarios verify distinct references.
UI/notifies/imports remain controlled. A missing subject can still notify16,
so consumer is not sufficient validation for a future custom API. Final suite
status (including retained initial FAIL) is in CODEX_PROGRESS.md. Product C/Lua
unchanged; no PPSSPP within current binary-only scope.
