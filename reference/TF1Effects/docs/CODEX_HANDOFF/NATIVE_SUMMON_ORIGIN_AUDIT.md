# Native Special construction and origin limits — 2026-11-15

Evidence level: **static original binary / REA cross-disassembly / host model**.
No PPSSPP, new Lua method alias, native hook or global-state runtime getter.
The exact original EU SHA256 remains
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Reproduce

```sh
python3 tests/test_native_summon_origin.py
python3 scripts/codex/audit_native_summon_origin.py \
  --original originals/gmodule/libduel_eng.prx
```

The dedicated script gates every offset by the exact original hash, checks
instruction words and enumerates direct calls. Its parameter/payload models are
neutral static models, not card-type classification or actual native execution.

REA 6.9.0 used `scripts/codex/psp_objdump_readonly.sh` with explicit small
`TF1_OBJDUMP_START/STOP` ranges. Container reads are local, network disabled and
project mounted read-only. All records below have complete, untruncated output,
exit0 and unchanged original hash. They are actual cross-disassembly records;
Ghidra's separate PRX import limitation has not been bypassed.

## Working record and two distinct control values

`+0x219D8` takes `(destination_player, target_descriptor, effective_face,
native_position_mode, caller_flags)` after native free-zone/policy checks. It
constructs mutable native state at `+0x10D0A4`. Wrapper `+0x21BE4` simply moves
its fourth argument into t0, tail-jumps to `+0x219D8`, and forces its fourth
constructor argument to2. There are **31 direct JAL callers** of `+0x219D8`
and **72** of `+0x21BE4`; the wrapper's tail jump is not counted as another JAL.

| Relative field | Static construction | Boundary |
|---|---|---|
| word+0 bit0 | destination player | not the triggering effect owner |
| word+0 bits1..4 | native free-zone index masked to4 bits | not a stable identity |
| word+0 bit5 | effective native face parameter | native policies may override caller's requested value |
| word+0 bits6..7 | native position mode; wrapper supplies2 | not a Fusion/Ritual enum |
| word+0 bits8..20 | target descriptor card ID | printed kind does not classify origin |
| word+0 bits23..31 | descriptor serial9 | may need native allocation when no valid serial exists |
| halfword+4 | `(caller_flags & 0xFFFF) OR 4`; OR0x20 additionally when `DEA14(serial)` location equals14 | these masks are not independently named summon methods |
| halfword+6 | `caller_flags >>16` | actual source effect-card ID on verified Polymerization path, not guaranteed for all callers |
| byte+8 / byte+9 | both reset0 at constructor `+0x21AC8/+0x21AC0` | list size / processed-list counter, see below |
| byte+0x17 low3 | constructor selects native route3 | activation topology, not method |
| separate byte+0x18 (`+0x10D0BC`) | `+0x213DC` resets0; progresses through native states | phase/workflow counter, not origin metadata |

The original generic effect path route3 enters `+0x1F324` through
`+0x20628 -> +0x20680`. Route4 enters preprocessor `+0x200D0` through
`+0x20698`, then calls the same `+0x1F324` at `+0x20494` once its phase is8
or later. `+0x1F324` branches on state values0,1,2,8,9; these values change as
a single summon proceeds and cannot describe its original method.

## Four original positive route examples and negative comparisons

Original table bindings are checked directly in the regression. Names are
convenient labels for those original code paths, not substitutes for the bytes.

| Original registered resolver | Verified summon call | Descriptor source / native data | Constructed low flags |
|---|---|---|---|
| Polymerization 4837, primary `+0xA10C4` | `+0xA1934 -> +0x21BE4` | array player+0x620 (Fusion Deck); a3=`(actual ctx.card_id <<16) OR1` at `+0xA1900..A1910` |5; high16 carries actual effect ID |
| Black Luster Ritual 4676, primary `+0xAC4A8` | `+0xACC34 -> +0x21BE4` | array player+0x120 (Hand); a3=1 at `+0xACC28..ACC30` |5; high16=0 |
| Premature Burial 4966, primary `+0x84A78` | `+0x84C70 -> +0x219D8` | chosen serial is checked via `DEA14` at `+0x84B80`; location14 comparison at `+0x84BA4`; t0=0x20 at `+0x84C74` |0x24; high16=0 |
| Giant Germ 4921, Group2 `+0x827AC` | `+0x82A34 -> +0x219D8` | array player+0x3A0 (Deck); a3=0,t0=0; alternate face/position path at `+0x82A84` |4; high16=0 |

All four invoke the same constructor and select native route3. Fusion and
Ritual share low flag1 and resulting low flags5. A separate constructor
`+0x21BF0` also writes low flags5 (`+0x21D3C/+0x21D50/+0x21D58`) while
selecting route4. Thus flag1 does not uniquely identify Fusion or Ritual.
Its native command45 consumer additionally sets descriptor byte1 bit0x40 when
that flag is present (`+0xCB6CC..CB6E8`), but the full legality/history contract
of that descriptor bit is not named here.

The source-location check at `+0x21B88..21BB4` adds0x20 for GY14; callers may
already provide0x20. Neither source zone nor that mask is a complete method
enum. Reviving an originally Fusion monster must remain generic Special on
this path. No target-kind test in this constructor proves a fresh Fusion.

## Byte+9 is a processed-list counter, not an origin discriminator

This byte supplies the two payload bits that initially looked like a possible
subtype. The actual writers rule out that interpretation:

- Generic constructor `+0x219D8` explicitly zeroes bytes+8/+9.
- In route4 preprocessor `+0x200D0`, s2 is the same global record (`+0x20100`).
- `+0x2022C` / `+0x2026C` reset byte+9 before processing the native list.
- The loop bound is byte+8 (`+0x202E0`). It reads 16-bit entries at
  record+0x10+2*i and submits command0x4A at `+0x202B0`.
- For i>0, `+0x202C0` loads the current entry and `+0x202C4` loads the
  immediately preceding entry (record+0x0E+2*i). Equality skips the increment.
  Otherwise `+0x202D4/+0x202D8` increments byte+9.
- Normal summon code has the same reset/count pattern (`+0x1DA70`,
  `+0x1DAB0`, increment `+0x1DB1C`). It is not unique to Special Summon.

The exact modeled value is **first entry plus adjacent changes**; it is not a
set cardinality for arbitrarily ordered input. `[A,A,B]` counts2, `[A,B,A]`
counts3. This can account for repeated native material/tribute entries without
mistaking a material-list encoding for a summon method. No arbitrary list
capacity or legality is established by the pure counter model.

The four effect-summon examples start with counter0 and route3, whereas the
counting wrapper is route4. Their native recipe/tribute processing happens in
their original resolver before the generic constructor. We do not claim an
exhaustive indirect-writer analysis of every native helper; the documented
constructor and counting paths establish what the byte means here, and any
unmodeled alias write remains unknown.

## Exact data lost at the generic code8 request

The admitted self producer `+0x200A0` constructs generic event8/Group1 request
prefix `+0x20078 = 0x3C031020`. It builds a new local payload at stack+0x1C.
Only these fields are demonstrated in its defined low20 bits:

| Payload bits | Original source |
|---|---|
|0..8|captured current physical serial from native target field entry|
|9|target player|
|10..13|target position|
|14|native position-mode low bit|
|15|constant1|
|16|constant0|
|17|**only** working-record low flags bit0 (`+0x20028..20044`)|
|18..19|working-record byte+9 low2 (`+0x20030`, `+0x2004C..2006C`)|

Upper12 bits are not modeled and are **not asserted zero**. Crucially, the
working-record high16 at +6 — including the Polymerization source effect ID —
is **not transported by these assignments**. Nor are the complete low flags,
source descriptor location or route3/4 value. `event_payload` and `source_event`
are not proven Fusion/Ritual classifiers.

A host model demonstrates the ambiguity: identical target field identity,
position and counter, with Polymerization versus Ritual low flags5, produces
identical defined Special payload bits despite different source high16. The
model does not claim those synthetic targets are both legally summonable; it
shows that the observed discriminating source field is absent from the queue
contract. Each original route independently supplies the shared flag value.

## Safe implementation boundary and next steps

No public runtime getter is added. Reading `+0x10D0A4` later from a queued G1
callback would read mutable global working state, potentially belonging to a
later summon, and would violate the per-request actor/owner boundary. A neutral
raw snapshot could be captured only at a verified producer lifetime point and
carried per request; a global last-summoned/method variable is not acceptable.

Next exact work:

1. Follow every constructor of route3/4 and descriptor history bit0x40 to
   identify a native origin field surviving actual method-specific rules.
2. Compare Polymerization, Ritual, revival, recruitment and non-Fusion summons
   from the Fusion Deck (e.g. original Cyber-Stein path), using their native
   parameters and original admissions instead of printed monster type.
3. If source provenance must be attached, capture it before the loss boundary
   and preserve it per native request without bypassing existing per-card G1
   admission or colliding with physical observer payloads.

Generic Special observers cover the original queue at `0x200A0` and
visible results in modes 2, 3 and 4 at `0x211E8`. See
[NATIVE_EVENT_REQUEST_AUDIT.md](NATIVE_EVENT_REQUEST_AUDIT.md) for the
result hooks and their replay coverage.

## REA evidence index

Each file is under `build/evidence/5g10_70/`:

| File suffix after `rea-` | Evidence ID |
|---|---|
|`summon-constructor.json`|`ev_fdf9ed0ffb08497be3aaafd5fee9c67dd051629af88f6cc004b8ca3367e78cfe`|
|`polymerization-route.json`|`ev_d0e51878f8d97bf0bcc699202dd8eb6847a1bdf6f5fcbe7d97f40cb9c04fb077`|
|`ritual-route.json`|`ev_14efa4813653b534a33fbb1843add60443a5f81fe8ca3f037755bd019fbfbfd0`|
|`revival-route.json`|`ev_d31c11f03ae03f6b846ab2add27a707024374618bc56a0b16d49db0d745ed212`|
|`deck-route.json`|`ev_33f401d7acdf56ed0c6c0c2c2fdb7c293c4ce1c944147a78f2a6e3cc64efbeee`|
|`special-state.json`|`ev_ecb0911acde58a913a4f5a6e2c139220c067f124d0ca70f9ed69ee134192a0de`|
|`special-payload.json`|`ev_2333c30669e745561e9ff7800fa27136dab45729e62cd9244dd3edd8359217fd`|
|`summon-commit.json`|`ev_97a19cac839941c071dcab4555dc5c61967ff3b02d8898bc3598c008bd2542a8`|
|`summon-release-counter.json`|`ev_d54ccd2a8353b2eb49229d7a69a2b66519d7c80a52e93c2cdbec9d3d1ecd12fd`|
|`summon-route-dispatch.json`|`ev_f784ec9e5a46682e8309eec407cf93828ddd0ea71b642982cb61bf14ad9e4da6`|
|`normal-release-counter.json`|`ev_098feeb583378fa564c4b8cb31bbe8934f1a7b7af1cebc98a1f677e0baaa1309`|
|`inherent-summon-route.json`|`ev_89da17fe81c2e5f3225802880508f7b9a36f306920a9e56424bbbf539ae9abaf`|

## 5G10.252 — Four native callers executed into the constructor

The host MIPS test starts original caller fragments at
`0xA1900`, `0xACC04`, `0x84C50` and `0x82A00`.
It reaches the real constructor through the original JALs
at `0xA1934`, `0xACC34`, `0x84C70` and `0x82A34`.
The test uses two copies with the same printed ID and two
different physical keys in the source zone. It verifies
the selected key in action state `0x10D0A4` on both sides.

| Original route | Source input | Low flags | High halfword | Position mode |
|---|---|---:|---:|---:|
| Polymerization | Fusion Deck entry | 0x05 | 4837 | 2 |
| Black Luster Ritual | Hand entry | 0x05 | 0 | 2 |
| Premature Burial | Graveyard entry resolved from selected key | 0x24 | 0 | 0 |
| Giant Germ | Deck entry | 0x04 | 0 | 0 |

All 16 cases select native route 3. The source descriptor
remains intact at construction. Slot and identity lookup
execute from the original binary. The incoming selection,
the revival pointer lookup at `0xDF158` and the handoff
at `0x213DC` are fixture boundaries. These are proofs for
four callsite paths. Fusion and Ritual still collide in
the low flags. A general Lua summon-method filter and
completion-time provenance remain open.

Run `python3 tests/test_native_summon_origin_callers_mips.py`.
REA records and focused results are under
`build/evidence/5g10_252/`.

## 5G10.460 — What the result retains from the origin record

The local REA disassembly shows that `0x207D8` reads
the high halfword of the flags word from
`s1 + 6` (`0x10D0AA` in the action record).
`0x207DC` calls `0x1D54C`, with instruction word
`0x0C007553`. The helper returns 1 for IDs
5496, 5738, 6644 and 6802 and 0 otherwise.
`0x207E4–0x20800` inserts that result in bit 16
of the published payload. Adjacent bits come from
the low flag and the processed-list counter.

Twenty-four replays execute the original helper,
the result constructor and the code-8 publisher
for two sides, two physical keys and six source
IDs. With identical low flags and field state,
source 4837 (the Polymerization caller's value)
and zero (the Ritual caller's value) publish
identical payloads. The four positive helper IDs
also collapse to a single payload in each fixture.
The action and field records are supplied by the
fixture. The separate caller regression verifies
the real inputs for Polymerization and Black
Luster Ritual.

A method filter therefore needs evidence from
upstream of the projection. The high halfword
can be inspected at the result constructor, but
a zero value still needs a discriminator from
the producing path. No Lua method was added.

Run `python3 tests/test_native_unresolved_notification_routes_mips.py`
and `python3 tests/test_native_summon_origin_callers_mips.py`.

## 5G10.461 — Source-zone lookup before native movement

REA EU identifies the constructor call at
`0x21B88 → 0xDEA14`, instruction `0x0C037A85`.
Its delay slot `0x000225C2` extracts the nine-bit
physical key. The locator returns side in the low
byte, zone in the next byte and the off-field
index in the upper halfword. At `0x21B94` the
constructor retains the zone byte long enough to
compare it against Graveyard (14). On that branch
`0x21BB4` stores the added flag `0x20` at
`0x10D0A8`. All branches hand off at `0x21BB8`.

Forty controlled native cases hold printed ID and
physical key fixed while moving the descriptor
between Hand, Fusion Deck, Deck, Graveyard and
banishment. The locator distinguishes all five.
The 28-byte constructed action is identical across
the four non-Graveyard sources with flags 1.
With flags `0x21`, their records also match the
Graveyard case with flags 1. Thus the Graveyard
bit cannot authenticate a source by itself.

The integrated Hand-to-field replay now checks
the locator at both ends of command `0x2D`.
For all 16 successful cases, it reports Hand
with the selected array index before the consumer
and field slot 2 afterward, for the same key.
The native locator at construction is a point to
capture source zone. Distinguishing summon methods
still requires verified caller data, especially
for two effects sourcing the same zone.

Run `python3 tests/test_native_summon_origin_callers_mips.py`
and `python3 tests/test_native_pending_integrated_move_mips.py`.

## 5G10.462 — CMD 0x2D retains the live source through its continuation

REA EU shows that the command carries destination, physical
key and face/policy. The consumer `0xCC428` reads the key
from packet halfword `0x10D0C4`. After its busy check,
`0xCC4B8 → 0xDEA14` resolves the current location.
`0xCC4D4` (word `0xAC50D8D4`) stores the source zone
at `0x10D8D4` before the move. At phase 1, `0xCC830`
reads that saved zone. Only Hand (11) visits the extra
ID-5575 query at `0xCC844`.

Twenty replays submit the same packet for each of five
source zones, both sides and two physical keys. The busy
gate leaves the source intact. Once ready, the original
consumer stores the expected zone, removes the source
entry and installs the same key in field slot 2. The
continuation keeps that source even when the live locator
already reports the field slot. The fixture controls the
presentation and auxiliary policy queries.

The field `0x10D8D4` belongs to the active command.
REA shows that the pump clears it for the next command
at `0xCE20C`, and other command families write it.
A Lua event would need to capture it in the verified
`0x2D` context and carry it per request. Source zone and
summon method remain separate facts.

Run `python3 tests/test_native_pending_move_consumer_mips.py`.

## 5G10.463 — Native Hand-only rule transfer after CMD 0x2D

At phase 1, REA EU shows that `0xCC838` skips the
rule-transfer branch for every source zone except Hand.
`0xCC844 → 0xDADC0` checks native rule ID 5575
for the destination side. A positive result calls
`0xCC85C → 0xDAD10` and moves its result into t0.
The allocator call at `0xCC874 → 0xD8D2C` passes
destination side/slot, class 1 and rule ID 5575,
with t0 as the additional argument. Within the
allocator, `0xD8DD8` stores t0 at record offset 4.

The existing 20 movement cases now each run with
the rule present and absent. Only Hand with the
rule present forwards the record request. The test
verifies both sides and both physical keys, the
exact arguments and propagation of a controlled
rule value of 3. The rule queries and allocator
boundary are controlled during this test. This is
a native consumer of source-zone provenance and
supports treating zone as distinct event data.

Run `python3 tests/test_native_pending_move_consumer_mips.py`.

## 5G10.464 — Command FIFO bounds the lifetime of the source zone

The REA EU disassembly puts the scratch clear at
`0xCE20C` (word `0xAC40D8D4`), after the phase
reset at `0xCE204` and before consumer dispatch
at `0xCE224 → 0xCD8C4`. The consumer stores the
resolved source zone at `0xCC4D4`.

Two mixed-zone replays enqueue actual CMD `0x2D`
packets for Hand key 258 and Deck key 511 on both
sides. The memory-write trace records active packet
key and phase for every write to the scratch cell.
It observes `(258, 0), (258, 11), (511, 0),
(511, 13)` as key/value pairs, all in command
phase 0. Both physical descriptors arrive in their
respective field slots. The earlier same-zone FIFO
cases also verify two separate clears and captures.

The final zone remains in the cell after three
idle pump calls. Reading it later without matching
the active command could therefore attribute a
previous card's source to a different event. Only
an event captured at the verified command boundary
can use it as evidence for that packet. The trace
runs original queue and movement instructions with
controlled external leaves.

Run `python3 tests/test_native_after_fifo_move_mips.py`.

## 5G10.465 — Field placement boundary for a source-zone event

REA EU shows `0xCC760 → 0xE07F8` (word
`0x0C0381FE`, delay `0x00022EC2`). On return at
`0xCC768`, the destination contains the moved
descriptor. Native field flag updates at `0xCC774`
and `0xCC7CC` both finish before `0xCC7D4`.
The handler then advances phase to 1.

All 40 source-zone replays now check the same
slot at these three points. It is empty at
`0xCC760` and contains the correct physical key
at `0xCC768` and `0xCC7D4`. The native source
zone and packet key survive throughout. After the
handler returns, the active packet is unchanged
and phase is 1. That is the same transition used
by the existing wrapper at `0xCDBCC` for
`BATTLE_PARTICIPANT_RETURNED`.

CMD `0x2D` also moves battle-buffer cards. The
existing native counterexamples confirm that a
successful placement on this command alone does
not determine an Evocation event. Joining this
boundary to a verified producer and matching the
action's physical key remain necessary before
using it for a summon-source payload.

Run `python3 tests/test_native_pending_move_consumer_mips.py`
and `python3 tests/test_native_battle_descriptor_transfer_mips.py`.

## 5G10.466 — Special producer and placement share a physical action key

REA EU puts the route-3 command producer at
`0x1F730 → 0xCD700` (instruction `0x0C0335C0`,
delay `0x3047FFFF`). It builds destination at
`0x1F708–0x1F714`, extracts the physical key at
`0x1F704` and packs face/policy into the final
argument. Phase 2 emits the packet and advances
the summon action to phase 8.

The 40 placement cases now take their packet
from that original producer. At consumer return,
the action record is byte-identical to its
post-producer state, with mode 3 and phase 8.
The active command has phase 1 and the same
packet, the zone cell reflects the live source,
and the destination contains the packet's key.
The action and source arrays start under fixture
control, and the packet is forwarded manually
from the intercepted enqueue to the consumer.

This establishes an observed join for this path.
The packet operands are shared with other CMD
`0x2D` producers and contain no action generation.
A hook that exposes provenance must validate its
binding to this producer and invalidate it when
the action or packet is replaced.

Run `python3 tests/test_native_pending_move_consumer_mips.py`
and `python3 tests/test_native_pending_emit_stages_mips.py`.

## 5G10.467 — FIFO order distinguishes identical packet bodies

In the local REA EU disassembly, `0xCD724` checks
capacity and `0xCD734–0xCD740` selects the append
address as `0x10D0C8 + 8 * count`. The notification
at `0xCD7B0` receives that address. The count
commits at `0xCD7C8`. The pump copies the first
record to `0x10D0C0` at `0xCE124` and compacts the
remaining entries at `0xCE148–0xCE184`.

Two replays use identical shuffle packets on both
sides as a FIFO counterexample. The two enqueues
notify distinct addresses, `0x10D0C8` then
`0x10D0D0`. Both dequeues use the same active
address and bytes. The second packet is moved to
the first pending address after the first dequeue.
Each dequeue reduces the pending count by one.

The packet body and storage address cannot serve as
a durable occurrence identifier. For the tested
local pump, an accepted enqueue position and
subsequent dequeue order can distinguish occurrences
if both boundaries are tracked. This replay uses
shuffle to exercise the same FIFO without requiring
the same monster to move twice. Alternate transport
and full-queue behavior remain separate boundaries
for any provenance implementation.

Run `python3 tests/test_native_command_queue_lifecycle_mips.py`.

## 5G10.468 — Action phase advances even without local FIFO admission

REA EU shows two early exits from `0xCD700`
before the packet append. At `0xCD714`, local
mode 3 bypasses the FIFO. At `0xCD728`, a
pending count of at least 256 bypasses it.
A successful local append writes the packet,
calls the notification stub and increments
the count at `0xCD7C8`.

Eight replays run the actual Special producer
at phase 2 on both sides. In local mode 0
with count 0 or 255, the original enqueue
writes exactly one predicted packet and
increments the count. With count 256, or
with local mode 3 and count zero, the entire
queue stays unchanged and the notification
stub is not reached. All four combinations
still advance the summon action to phase 8.
In the rejected cases, an empty destination
takes the scheduler exit at `0x206F8` and
does not reach the publisher `0x211E8`.

The fixture supplies the starting action and
queue occupancy, and controls the notification
leaf. A provenance capture must require actual
admission in addition to the producer and phase
match. The mode-3 case establishes absence of
local FIFO admission in this path only.

Run `python3 tests/test_native_after_fifo_move_mips.py`.

## 5G10.469 — Opposite serial in a Special result after rejected enqueue

REA EU shows that the mapper at `0x206F0–0x20700`
loads the ID from the destination field descriptor.
`0x20794–0x207D4` packs the physical key from that
same field. The pending action's original key is a
separate field at `0x10D0A4`, bits 23–31.

Two controlled replays fill the native queue, let
the producer attempt key 258 and then place a
same-ID descriptor with key 511 in the destination.
With auxiliary predicates controlled, the scheduler
runs phases 8, 9 and 10 and publishes code 8 for key
511 while the action still carries key 258. The
occupied slot is an injected counterexample and
does not establish how often this occurs in play.

The plugin now requires a match of action side,
slot, ID and physical key for result observers in
modes 3 and 4. It still calls the original publisher.
Mode 2 uses its existing field-result rule. The C/Lua
regression replaces the subject serial while retaining
the same ID and verifies that the Lua request is
suppressed until the action matches. This guard is
a prerequisite for provenance and does not itself
identify the command occurrence or summon method.

Run `python3 tests/test_native_after_fifo_move_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

## 5G10.470 — Native positive contrast for the action identity guard

REA EU shows the generic constructor keeping the
descriptor's nine-bit key in the action halfword at
`0x21B3C` (word `0xA443D0A6`). The route-3
producer reads that key at `0x1F704`. The result
mapper rebuilds its key from the destination's
descriptor at `0x20794–0x207D4`.

The integrated replay now continues through
`0x20530` after phase 9 and executes the original
publisher at `0x211E8`. Twenty successful mode-3
cases traverse constructor, native FIFO, source
removal, destination placement, original admission
and result emission. The two copies have the same
ID and distinct keys. Reindexing the source after
enqueue preserves the selected physical key. Across
five zones and both sides the result matches the
action in key, side and slot, with the matching ID
read from the field descriptor. Presentation and
selected lookup predicates remain controlled.
This does not cover zero/one serials, mode 4 or
the plugin callback in a running duel.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.471 — Result subject versus Group1 serial 0/1 fallback

Twenty additional native mode-3 cases use two
same-ID copies with physical keys 0 and 1 across
all five source zones and both destination sides.
The action and publisher preserve the selected
physical key through the same movement pipeline
as 5G10.470.

The phase-9 native Group1 request behaves
differently. REA EU shows that the queue wrapper
checks the small serial at `0x49E54–0x49E5C` and
calls the ID lookup `0xDEDA4`. With both keys
mapped to the same ID in the controlled lookup
table, Group1 admits key 0 for side 0 and key 1
for side 1, even when the action selected the
opposite key. The publisher still reports the
selected physical key. This reproduces the known
normalization policy in the integrated summon
path and explains why reading the Group1 owner
serial as the summon subject would lose identity.

The result observer's identity check uses the
action and field keys, independent of that
native queue fallback. Scope is mode 3 with a
controlled identity table and native replay.

Run `python3 tests/test_native_after_integrated_sources_mips.py`
and `python3 tests/test_native_serial_normalization_mips.py`.

## 5G10.474 — Mode 4 has a distinct transfer producer

REA EU places phase 2 of mode 4 at `0x20358`
via table `0x0FFF78`. Source IDs 5496 and 6802
visit `0x20390 → 0xC04EC` then invert the
action's destination side at `0x203A8–0x203B4`.
The command is emitted at `0x203FC → 0xCD700`
(word `0x0C0335C0`, delay `0x3047FFFF`).
Its operands carry the rewritten side, slot,
unchanged physical key and face/policy. The
predicate at `0x20454 → 0xFC300` selects phase
3 on a positive result or phase 8 otherwise.

Thirty-six replays exercise both sides, keys
0/1/511, three source IDs and both predicate
outcomes. The side rewrite occurs only for
5496 and 6802 among those inputs. The fixture
supplies a phase-2 action and controls the
preparation and enqueue leaves. The command
producer therefore needs its own provenance
capture. The common consumer can use the side
recorded after the rewrite. Producer-to-result
validation for this route remains open.

Run `python3 tests/test_native_pending_emit_stages_mips.py`.

## 5G10.475 — Mode 4 preserves identity across a side rewrite

Twenty-four integrated replays start with a mode-4
phase-2 action and a source descriptor in Hand.
The producer at `0x203FC`, local FIFO and CMD
`0x2D` consumer run original instructions.
The locator sees the original side before the
consumer. The destination receives the same
descriptor, and the Hand count drops to zero.
For 5496 and 6802 the two sides differ. For 4837
they coincide.

The scheduler then advances through phases 8,
9 and 10 via `0x20494 → 0x1F324` and reaches
the common Special publisher. On both sides
and for keys 0/1/258/511, code 8 carries the
destination side, slot and original physical key.
Those fields match the rewritten action. The
owner of the source Hand must be obtained from
the pre-move locator if needed by Lua.

The fixture supplies the starting action and
uses the direct phase-8 continuation, with
presentation and selected predicates controlled.
The mode-4 phase-3 continuation is outside this
integrated replay. No method-specific Lua symbol
is inferred from the source IDs.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.476 — Mode 4 attempt window preserves the placed subject

The local REA EU table at `0x0FFF78` sends mode-4
phases 3–7 to `0x20484 → 0x1D590` with code
`0x21` in the delay slot. With chain depth below
2 and a populated destination, `0x1D658` advances
phase 3 to phase 4. In the local continuation,
`0x1D8D0 → 0xA9E94` publishes the attempt and
the action reaches phase 7. The return from
`0x1D8E4 → 0x4E140` keeps phase 7 while nonzero,
and advances to phase 8 once zero.

Twenty-four integrated replays follow this variant
from the real transfer producer through FIFO and
placement, then compare the attempt and result.
They verify one attempt under a controlled busy
retry and the same physical key, destination side
and slot in both publications, including the
cross-side variants. The response pump endpoint
and earlier continuation predicate are controlled.
A response that negates or changes the summoned
subject is outside this evidence.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.477 — Empty destination after the mode-4 response window

Twenty-four negative replays follow the mode-4 producer,
placement and attempt publisher, then clear the field
descriptor while the controlled response pump holds phase 7.
After the pump releases, phase 8 reaches the common result
mapper. The REA EU disassembly shows `0x206F8` (word
`0x10A00311`) branching to `0x21340` on zero destination ID.
The replay verifies the branch and the absence of publication
at `0x211E8` for both sides, keys 0/1/258/511 and the three
source IDs used in the positive tests.

This verifies the result gate with an empty slot. The
fixture simulates the removal without executing a particular
negation or destruction effect. The original attempt has
already been published, so it remains a separate event.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.478 — Same-ID replacement after the mode-4 attempt

With a same-ID replacement descriptor supplied during
phase 7, all 24 native replays publish code 8 at `0x211E8`
for the replacement key. The attempt at `0x1D8D0`
and the action record still carry the original key.
This follows the live-field key load at `0x20794–0x207D4`
in the REA EU disassembly. Both sides, cross-side routes
and keys 0/1/258/511 are covered. The fixture injects
the replacement, so this is a controlled counterexample.

The C/Lua fixture now checks that the existing mode-4
identity guard rejects this replacement even when the
published key agrees with the current field slot. A
matching action and field still dispatch the observers.
This avoids attributing the original summon provenance
to the replacement.

Run `python3 tests/test_native_after_integrated_sources_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

## 5G10.479 — Chain depth controls the mode-4 attempt

In the retained REA EU disassembly, `0x1D5CC` reads
chain depth at `0x10CE60`. `0x1D5D0` compares it
with 2. At depth 2 the scheduler writes phase 8 at
`0x1D5E4`, bypassing the attempt publisher `0x1D8D0`.
At depth 1 it takes the existing response-window path.

Forty-eight integrated MIPS replays exercise those
two depths after the same mode-4 transfer. At depth
1 they see one attempt `0x21` before result `0x08`.
At depth 2 the common result still publishes `0x08`
for the same physical key, side and slot. The fixture
sets chain depth directly and controls the response
pump. This verifies why a result observer cannot
require a preceding attempt event.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.481 — Action identity check at the mode-4 attempt

The retained REA EU disassembly shows the attempt
builder `0x1D590` reconstructing its payload from
the destination field before `0x1D8D0`. The plugin
now validates the action ID, key, side and slot for
mode-4 Special attempts before scanning Lua observers.
The original publisher still receives the payload.

The C/Lua fixture supplies a replacement key matching
the field and packet but differing from the action.
That attempt reaches the original publisher and
queues no Lua observer. A matching key passes.
The MIPS publication suite and the standard build
also pass. PPSSPP was outside this verification.

## 5G10.482 — Native attempt with a replacement already in the slot

The 24 integrated mode-4 replays now include a
variant that injects a same-ID replacement after
native placement and before phase 3 executes.
The publisher at `0x1D8D0` emits attempt `0x21`
with the replacement serial. The action word at
`0x10D0A4` still holds the original serial.
After the controlled response pump releases,
result `0x08` also uses the replacement key
and the action still retains the original.

This provides the native counterexample for the
Lua guard added in 5G10.481. The replacement and
the response pump are fixture-controlled.

Run `python3 tests/test_native_after_integrated_sources_mips.py`.
