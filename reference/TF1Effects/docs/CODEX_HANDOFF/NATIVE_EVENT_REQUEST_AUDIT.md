# Native request fields and event inventory — 2026-11-14

Status: **static binary evidence / local path inference**, no PPSSPP requested or
used. No additional event label or runtime hook has been introduced. This report
extends `NATIVE_SPECIAL_QUEUE_AUDIT.md`, not its evidence claims.

## Reproduce and preserve

```bash
python3 tests/test_native_event_inventory.py
python3 scripts/codex/inventory_native_events.py \
  --original originals/gmodule/libduel_eng.prx > build/evidence/native-events.json
```

The script first invokes the existing exact-EU SHA256 gate, reads the ELF `.text`
mapping and enumerates its 146 aligned direct JAL words to `+0x49E40`. It does
not read a presumed fixed ELF file offset without checking the section table.
The unchanged reference SHA256 is
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

REA 6.9.0 was invoked locally against the original PRX at procedure `0x49e40`,
with the existing Ghidra/JDK paths configured. It returned
`capability_unavailable`, `unsupported_provider`, rejection
`architecture_unsupported`: Allegrex admission supports static ET_EXEC only,
not this PRX. REA therefore **did not decompile this target**. The original was
not modified into a fake ET_EXEC or sent to a remote service. Byte-level ELF
analysis and Capstone checks provide the facts below. The REA response is retained
locally in `/tmp/tf1-event-rea-configured.json` during this session.

## Queue ABI and admission order

At the original native entry `+0x49E40`, `a0` is the packed request, `a1` its
serial parameter and `a2` the opaque payload. The entry preserves `a1` in `s2`
and `a2` in `s1`; if the low serial shifted right one is zero, it calls
`+0xDEDA4` to derive the native serial from request player/card fields. This
normalization must not be equated with a new stable physical-identity scheme.

| Module offset | Exact word | Observed instruction / consequence |
|---|---|---|
| `+0x49E8C` | `0x0C0196B8` | calls `+0x65AE0` before insertion |
| `+0x49E90` | `0x02203021` | delay slot restores original payload to `a2` |
| `+0x49E94` | `0x50400007` | false predicate branches to return `+0x49EB4` |
| `+0x49EA8` | `0x0C0126EC` | only admitted path calls insertion `+0x49BB0` |
| `+0x65B38` | `0x3C0200E0` | request group mask `0x00E00000` |
| `+0x65B80` | `0x3C027E00` | request event mask `0x7E000000` |
| `+0x65BDC` | `0x0C01952C` | packed context passed into predicate `+0x654B0` |

`+0x65AE0` constructs a zeroed 0x18-byte context on the stack, inserts request
fields and 9-bit serial, and invokes `+0x654B0`. This establishes a further
admission layer after reaching the native enqueue wrapper. It does not by itself
explain the card-specific condition/prepare/resolve contract inside `+0x654B0`.

## Conservative local construction results

For each direct call, the new script starts up to 1024 bytes earlier but resets
at observed direct branch targets and after the last control-transfer delay
slot. Registers initially have **no known bits** except zero. Loads discard
prior values; integer shifts, masks, ORs, constants and the applicable Allegrex
EXT/INS forms propagate only known bits. The queue call's delay slot is evaluated
before inspecting `a0/a1/a2`. Unsupported arithmetic remains unknown. Tests
include 500 seeded concrete checks against known-bit logical/shift results.

This resolves all six numeric event bits at **60 callsites** and leaves **86
unknown**. It finds the following numeric values, deliberately without assigning
new semantic names:

`0x00, 0x01, 0x02, 0x05, 0x06, 0x07, 0x08, 0x0B, 0x0C, 0x0D, 0x0F,
0x14, 0x16, 0x1C, 0x1E, 0x23`.

The output includes full word/address slices, known value/mask of all three
arguments, numeric code if known, and the three request group bits if known.
The reported group value is the bit field, not proof that an effect registry
entry or Lua dispatcher supports it.

| Example native site | Constructed code | Group bits | Additional exact evidence |
|---|---:|---:|---|
| `+0x1E890` | `0x06` | 1 | Normal self producer, matches existing baseline |
| `+0x1F20C` | `0x07` | 1 | Flip self producer, matches existing baseline |
| `+0x200A0` | `0x08` | 1 | serial mask in delay; payload remains unknown |
| `+0x3B76C` | `0x05` | 1 | End producer, existing host-only support |
| `+0x3FEB0` | `0x02` | 1 | Standby producer, existing baseline |
| `+0x35F40` | `0x0D` | 1 | `+0x35F14 = 0x3C021A20` flows through OR to `a0` in call delay |
| `+0xC2388` | `0x0C` | 1 | `+0xC2360 = 0x3C031820`; serial/payload stack source `+0x3C` |
| `+0xC27DC` | `0x0B` | 1 | `+0xC27B4 = 0x3C021620`; serial/payload stack source `+0x3C` |
| `+0xC55C4` | `0x16` | 2 | counterexample to treating code alone as Group1 |

## Negative evidence and implementation boundary

- Existing attack site `+0x34658` remains **unknown in this local analysis**:
  the necessary value crosses a slice boundary. The tool must not turn a nearby
  constant into a false resolved code. Existing separate static battle evidence
  is not invalidated by this deliberate unknown.
- Code `0x16` occurs with group bits 1 and 2. A code-only global event bus would
  erase native registry semantics and is not an admissible extension.
- Exact code construction does not reveal event subject, owner, payload schema,
  call reachability or downstream registry admission. In particular no code has
  been labeled draw, graveyard, position or chain solely from its number.
- Indirect branch entries, jump-table targets and whole-program control-flow
  coverage are not established. Results describe the enumerated local path
  slices, not proof every actual entry executes those same definitions.
- No new event subscription should be enabled solely from this inventory. Next
  work must connect each numeric family to native positive/negative card handlers,
  predicate `+0x654B0`, context subject identity and resolution lifecycle.

## Next reverse checkpoints

1. Trace `+0x654B0` dispatch by event and group to registry handler tables; preserve
   unknown callback payloads instead of inventing Lua labels.
2. For candidate codes `0x0B/0x0C/0x0D`, connect caller/callee and original
   registered card effects, including at least one negative predicate path.
3. Analyze currently unknown producer arguments across real CFG joins with an
   explicitly verified PRX loader/relocation model before claiming exhaustive
   event coverage. Keep instantaneous primitives and continuous modifiers
   separate because their native lifetimes and callback contracts differ.


## Registry dispatch and feasibility follow-up

Selected instructions in the same hash-checked binary establish additional
implementation constraints without giving new event names:

- `+0x654B0` ultimately invokes `+0x49520` (paths at `+0x656EC`,
  `+0x65790`, `+0x657E0`). This routine obtains the registry record by
  calling `+0x48D74` at `+0x49540 = 0x0C01235D`.
- `+0x48D74` extracts the context group and selects 24-byte sorted registry
  rows. Group1 loads base `+0x104DFC` (`+0x48DC4 = 0x24E74DFC`) and
  binary-search upper bound `0x1C6`. Group2 normally selects `+0x1078A4`
  (`+0x48DF4 = 0x24E778A4`), **except event `0x23`**, whose explicit
  comparison `+0x48DD4 = 0x24040023`, branch `+0x48DDC = 0x54A40005`
  selects the primary base `+0x100644` (`+0x48DE8 = 0x24E70644`).
  These are native selection rules, not interchangeable Lua trigger tables.
- In `+0x49520`, no record takes the native allow return. For a record,
  callback pointer at **record+0x0C** is loaded at `+0x49558` and invoked
  at `+0x49570 = 0x0060F809`. Zero denies; 1 continues ordinary candidate
  validation; values at least 2 bypass ordinary enumeration (`+0x4958C =
  0x28410002`). This is the existing check-feasibility callback contract
  (source's slot2), not prepare-cost.
- Callback at **record+0x08** is loaded by `+0x495A8 = 0x8E220008`
  and invoked at `+0x495D4 = 0x0040F809` with context in a0, enumerated
  player in a1, position in a2. The inner bound at `+0x495F4` is **11**,
  outer bound at `+0x49604` is **2**. Any nonzero candidate acceptance
  returns allow; all zero deny. A null candidate callback returns allow.
  These 11 positions must not all be described as physical monster slots.

Exact dispatch/callback words are now included in the focused regression. A
future multi-effect implementation must keep feasibility result `>=2` distinct
from ordinary boolean true and must not replace native candidate enumeration
with a new global event dispatcher.

## Semantic cross-check: position, reveal and damage calculation

Further analysis cross-checks numeric families against original registered
handlers and the existing symbolic classifications in `include/tf1_chain.h`.
These classifications describe native contexts; they are **not** proof of new
Lua subscription admission. Registry names below come from the local original
registration map, and their callback addresses agree with the on-disk table.

| Native family | Positive original example and verified chain | Negative / coverage gate | Lua extension status |
|---|---|---|---|
| `0x0B`, battle position changed | `+0xC24E4 -> +0xC256C`; Crass Clown 4101 (`0x1005`) accepted at `+0xC2798/C279C` on DEF→ATK path. Original G1 resolver `+0x7C788` delegates selected opponent target to `+0xCA534`, the native hand-return helper. Dream Clown 4126 and Blade Rabbit 6248 take the ATK→DEF comparison path near `+0xC27EC..C2820`. | Nonmatching ID default `+0xC27A4 -> +0xC285C` or `+0xC2818 -> +0xC285C` skips those self G1 enqueues. Position changes that leave card facedown also skip them. | Semantic family and physical subject are identified; arbitrary override/custom subjects still fail original producer admission. No per-card whitelist expansion applied. |
| `0x0C`, monster revealed | Book of Taiyou original resolver calls `+0xC2038` at `+0x8F4E0` with delay `a3=1`; wrapper reorders actual source context + target player/slot and forwards to `+0xC2060`. That function requests code C at `+0xC2388`, preserving target serial and source-dependent payload. Existing `research/position_abi.json` independently anchors reveal callers. | Target must be monster slot `<5` (`+0xC22C4`), old face state must be down (`+0xC22D0`), and the native trigger predicate in s3 must be nonzero (`+0xC2334`). No-transition/no-trigger paths skip self queue. Generic code-C notification still follows at `+0xC2398`. | Distinct from manual Flip Summon `0x07`. No blanket new trigger or claim every reveal admits custom G1. |
| `0x0D`, damage calculation | Battle state machine compares Eight-Claws Scorpion 5421 (`0x152D`), The Hunter with 7 Weapons 5324 (`0x14CC`) and Kinetic Soldier 5034 (`0x13AA`) at `+0x35EDC..35EF8`, then requests code D at `+0x35F40`. Second combatant path at `+0x35FA4`. Native callbacks are original registrations `+0x6DF8C`, `+0x6D2E8`, `+0x6B470`. | Default unmatched ID skips enqueue (`+0x35F00 -> +0x35F4C`); nonzero native battle gate `+0x35ED0` skips both. These are transient combat-modifier examples; they do not establish a general continuous-effect layer. | Semantic window identified; callback duration, rollback and arbitrary custom subject admission remain to be proven. |

`+0xC256C` receives native target player/slot; the packed queue owner fields
are constructed from that same physical target (s5/s4/s2, plus captured serial).
The source effect owner is a distinct input to `+0xC24E4`/`+0xC2038` and must
not replace the event subject. Position's a3 is a **face XOR mask**, not a new
position enumeration; the native CMD34 helper toggles battle position while
optionally changing face state. This distinction is already preserved by
`src/tf1_position.c` and must survive any trigger extension.

### Why notification `+0xA9E94` is not automatically a new dispatcher

After relevant state operations, the native code often calls
`+0xA9E94(code, opaque_payload)` even when a specific self G1 producer skipped
its card. For position, `+0xC29D4` passes code B; reveal uses `+0xC2398` with
code C. This is a useful next checkpoint, but the native function has its own
lifecycle gates:

- Deferred mode writes code/payload into native arrays (event byte base
  `+0x10CFB8`, payload words at `+0x10CFD8`) and caps a count at 32.
- A native activity path packages code + payload into a six-byte record and
  submits command `+0xEFA80` with operation 9 (`+0xA9EF0`).
- Native blocking state `+0x10CFB4` can return without inserting a notification.
- Consumers such as `+0xAA0C0` switch through a native jump table and apply
  per-card predicates; the existence of notifications does not prove a custom
  G1 condition/resolve has been admitted.

Therefore a new wrapper here would need to preserve buffering, reentrancy,
caller order and original native continuation, and demonstrate the correct
single-request subject before queuing any custom effect. The report identifies
this checkpoint rather than replacing it with an independent event bus.

## Notification consumers: native helper, not automatic Group1 observers

Reproduction:

```bash
python3 tests/test_native_notification_inventory.py
python3 scripts/codex/inventory_native_notifications.py \
  --original originals/gmodule/libduel_eng.prx > build/evidence/native-notifications.json
```

The same bounded known-bit engine now inspects all **43 direct JAL words** to
native notification function `+0xA9E94`. Low-byte notification code is locally
resolved at **34** sites; **9** remain unknown. This is a different call ABI
from `+0x49E40`: notification `a0` is a code, `a1` is opaque event data, not
request/serial/payload. Reusing the G1 request decoder on that payload would be
incorrect. Selected native producers:

| Site | Notification code | Native operation evidence boundary |
|---|---:|---|
| `+0xC29D4` | `0x0B` | after battle-position command path |
| `+0xC2398` | `0x0C` | after reveal path, even when self G1 was skipped |
| `+0x35FB0` | `0x0D` | after the two combatant damage-calculation producers |
| `+0xBE4DC` | `0x19` | event-specific captured serial/data at stack+0x4C |
| `+0xC43D0` | `0x1A` | hand-addition family, payload schema not fully decoded here |
| `+0xC9D1C` | `0x1B` | card-leaving family, payload schema not fully decoded here |
| `+0xBF270` | `0x1C` | Deck/GY family, not enough to infer destruction cause |
| `+0xC0158` / `+0xC3AF4` | `0x1E` | Raw native 1E movement notifications; **includes hand banishment**, not GY-only |

The enum classifications already exist in `tf1_chain.h`; some historical names
need qualification. The 2026-11-15 counterexample in
`NATIVE_EVENT_1E_COUNTEREXAMPLE.md` supersedes any GY-only reading of code0x1E.
This inventory corroborates construction sites, not all historical labels.

### Native consumer `+0x49ECC`

This helper is a concrete native route from pending notification to original
registry feasibility and insertion. It:

1. Constructs an original 0x18-byte context from caller request and serial.
2. Iterates pending count at `+0x10CFB0`; loads notification code byte at
   `+0x10CFB8 + i` (`+0x49FCC = 0x904305D8`) and inserts its low six bits
   into context event bits, and stores the corresponding payload word from
   `+0x10CFD8 + 4*i` at context+0x14 (`+0x4A008 = 0xAFA2002C`).
3. Calls the existing registry feasibility `+0x49520` at
   `+0x4A004 = 0x0C012548`; a rejected pending event continues the loop.
4. On the first accepted event, reconstructs the packed native request,
   loads original payload at `+0x4A094 = 0x8E470000`, and invokes native
   insertion `+0x49BB0` at `+0x4A0A0 = 0x0C0126EC`.
5. With no pending notifications, it uses event zero and payload zero through
   the corresponding original feasibility/insertion path.

There are only **three direct callers** in this binary: `+0x2FB60`,
`+0x2FC5C`, `+0x2FDB8`. The first constructs group from s4 (set to 3 or 0
by whether it temporarily reveals a card); the second supplies request prefix
`0x004E0000` (group2, location14); the third constructs the primary request.
These are selected activation paths, not proof of a universal native Group1
observer collector. Forcing all Lua observers through this helper would change
which registry and lifecycle the original engine selected.

### Other consumers and exact remaining gap

`+0xAA0C0(player, card_id)` examines pending event codes via a jump table and
returns per-card eligibility; its callers `+0xAA698` scan field/hand candidates,
using original feasibility functions. It does not itself append a Group1
request. `+0xAA9B4` formats a pending-event prompt via string helpers, also not
a queue producer. Neither is a substitute for the original collector.

A safe next extension needs one of:

- an original collector callsite for the relevant family whose subject and
  effect-owner arguments can be preserved, as already done for Normal/Flip;
- or a proven original notification-admission checkpoint where one can append
  **native G1 requests** for subscribed effects while preserving buffered event
  order, phase gates and physical subject identity. This must not read a global
  "last event" or rerun notifications during native deferred replay.

This analysis establishes a useful route and its limitations; it has **not**
found that universal Group1 checkpoint yet. No hook was added based on the
presence of a buffered notification alone.


## 2026-11-15 correction and actual REA instruction evidence

`NATIVE_EVENT_1E_COUNTEREXAMPLE.md` proves that raw code0x1E also appears after
original hand banishment, including Lightforce Sword and D.D. Designator. The
SDK now retains the historical GY-named alias but offers neutral
`TF1_EVENT_NATIVE_1E` and warns against semantic filtering by that code alone.
REA's existing Ghidra PRX refusal remains accurate; **REA cross-objdump does
work** locally and has now provided complete original instruction evidence:
`ev_c712327f3a3f84872aafeeb450e8be170fd6cc9cb8343336837f1b2ae95a496a`.
The container read only the bounded original helper and had no network access.

### 5G10.232 — Distinct field departure and Graveyard transfer routes

- **0x1B, field departure.** Native mover `0xC9564` receives a
  destination in a2. At `0xC9CDC` the final route in s3 must be
  at least 11, then predicate `0xFC160(card_id)` must return zero.
  JAL `0x0C02A7A5` at `0xC9D1C` publishes the word from
  `sp+92`. The nine low bits of the halfword constructed
  at `0xC996C` carry the key. The tested branch takes the
  same publication path for destination 11 (Hand), 14 (GY)
  and 15 (banished). Positions 0, 5 and 10 skip it. This
  is a departure notification at command construction time.
  The gate alone gives no destruction-cause or completion guarantee.
- **0x1C, particular Graveyard transfer route.** `0xBEFFC`
  constructs a halfword at `sp+44`, contributes it to
  the request around `0xBF204`, and publishes the word
  from the same stack location at `0xBF270`. The low nine
  bits are the physical key, bit 9 is the low bit of the
  first argument, bit 11 is the XOR of the low bits of
  the first and third arguments, and the high nibble of
  the halfword is 14 (Graveyard). Bits 10 and 12 are zero
  and bits 13–15 are the remaining destination bits. The
  fixture zeroes the upper halfword before entry. Coverage
  of all Deck-to-GY routes and attribution to effect
  destruction are still open.

`python3 tests/test_native_field_departure_notification_mips.py`
runs 36 departure gate cases and 12 payload construction
and publication cases. It executes bounded fragments with
prepared registers, a controlled exclusion predicate and the
original local publisher. REA evidence lives under
`build/evidence/5g10_232/`. Both results are host-only.

### 5G10.233 — Movement eligibility and original group-0 admission

- The pending notification filter `0xAA0C0` maps `0x1B`
  to `0xAA4D0`. It accepts exactly IDs 6825, 6763, 6678,
  6494, 5557, 4939, 4955, 4941 and 4940. Code `0x1C`
  maps to the skip branch `0xAA5F8`. The test exhausts all
  8192 IDs on both sides for each code.
- The original group-0 row for 6825 at `0x104DE4` has
  condition `0x77E20`. With the buffered event loaded by
  `0x49ECC`, it admits `0x1B` and `0x16` under the tested
  predicate, alongside its native checks on owner, payload
  flags, destination 14 and the result from the key lookup.
  The destination nibble is at bits 19–22 in this payload.
  It rejects Hand 11, banished 15 and code `0x1C`.
  With three matching opponent slots it admits. With two
  matching slots it rejects. The DB type and the slot query
  at `0xE37B8` are controlled by the fixture.
- An admitted event produces one original queue entry
  and preserves its payload at offset 20. The matrix
  exercises 72 combinations of side, key, code, destination
  and slot count. It supplies the candidate and payload.
  This demonstrates native group-0 admission for 6825.
  Lua delivery and other `0x1C` consumers remain open.

Reproduce with `python3 tests/test_notification_eligibility_mips.py`
and `python3 tests/test_native_movement_matcher_mips.py`.
REA evidence is local under `build/evidence/5g10_233/`.

### 5G10.234 — Completed field departure followed by G1 admission

Eight host scenarios compose original `0xC9564`, local
publication of `0x1B`, action FIFO consumption and G1
admission. The tested route explicitly calls the mover with
destination argument `0x10E` and flags 2. The subject is still
in its original slot when `0x1B` is buffered. After the pump
`0xCE07C` drains the original movement, the field slot is
empty and the destination Graveyard contains the same ID and
physical key. Earlier bare destination 14 with flags 0x100
selected command 0x40 in this fixture, so it is outside this
completion test.

The fixture then explicitly submits the saved payload to
`0x49E40` as a G1 request for a same-ID observer on the
opposite side, with a different physical key. The observer
key stays in source context and the subject key and destination
stay in payload at offset 20. A controlled callback on the
original 6484 row accepts or rejects. Accepted requests are
inserted with their full payload. The notification producer
does not submit this G1 request by itself.

Reproduce with `python3 tests/test_native_field_departure_g1_mips.py`.
REA and focused results are under `build/evidence/5g10_234/`.
The production completion hook and Lua registration are pending.

### 5G10.235 — Destruction route inside the 0x1B payload

The native destruction wrapper `0xCA0C0` passes destination
14 and flags 2 to `0xC9D80`. In the per-card mover, `0xC9814`
extracts input flag 2 and `0xC9A38–0xC9A50` copies its boolean
into bit 15 of the payload eventually published at `0xC9D1C`.
Destination remains in bits 19–22 and the physical key in
bits 0–8. In the tested route, bit 15 selects command 0x31
instead of generic movement command 0x40.

`python3 tests/test_native_effect_destruction_notification_mips.py`
runs 24 original MIPS cases, varying both sides, three slots
and flags 0, 2, 0x100 and 0x102 with the same GY destination.
Both routes publish 0x1B while the original card is still on
the field. Only flags 2 and 0x102 set payload bit 15 and
enqueue 0x31. Leaves are controlled as in 5G10.234.

The 6825 matcher matrix now exercises both bit-15 values,
144 cases. Its original condition tests the flag at
`0x77E90–0x77E98` and rejects bit clear, even when destination,
key and slot queries match. The bit marks the destruction
route in these producers. Its value alone has not been
verified as a universal cause discriminator across battle,
replacements and other producers. Lua exposure remains open.
REA local evidence: `build/evidence/5g10_235/rea-movement-reason-bit.json`.

### 5G10.236 — Battle destruction shares the destruction bit

The battle path sets payload bit 15 at `0x37BE8–0x37BF8`
and sets destination 14 at `0x37C14–0x37C30`. The branch
after the 6039 query at `0x37D68` can replace the destination
with 13 at `0x37D90`, retaining bit 15. The G1 callsite
`0x37FEC` (JAL `0x0C012790`) uses code 0x16. Its
header and second argument are built from the record at
s2. The payload low-nine-bit key comes from the separate
record at s3. When s1 is zero, this callsite is skipped.

The 16-case test runs original payload construction,
the destination rewrite and the queue callsite with
prepared source/subject records, controlled query results
and a captured enqueue. It covers both sides, different
physical keys, replacement and call suppression.
Thus bit 15 distinguishes a destruction-marked movement
from generic movement along the tested effect route, but
also occurs in the battle payload. The code and proven
producer identify the cause. The destination is independent
and may change. Treat effect-only classification as tied
to the verified effect path rather than bit 15 alone.
The test covers construction and enqueue arguments.
Admission and completion are outside this matrix.

Reproduce with `python3 tests/test_native_battle_destruction_reason_mips.py`.
REA evidence: `build/evidence/5g10_236/rea-battle-destruction.json`.

### 5G10.237 — Position command and notification split

The original producer `0xC256C` submits command 0x34 at
`0xC2748`. Its notification branch publishes 0x09 at
`0xC29C0` when the starting face halfword and the face-XOR
argument are both nonzero. The other boolean combinations
publish 0x0B at `0xC29D4`. The payload keeps the physical key
in bits 0–8, controller in bit 9, slot in bits 10–13 and the
low bit of old face XOR argument at bit 15.

Native G1 production at `0xC27DC` and `0xC2854` is narrower.
In the tested branches and with the optional extra scan disabled,
ID 4101 is enqueued for original battle state Defense (1),
and IDs 4126 and 6248 for Attack (0), provided the starting face
halfword and face-XOR argument differ. Native ID 6092 supplies
a negative control. Each G1 call carries the physical key as
its serial and the same payload as the notification.

The 128-case matrix executes the producer with original publication,
captures the command queue and G1 calls, and then separately executes
the bounded consumer writes at `0xD1048–0xD1060`. Those writes
toggle field+6 Attack/Defense and apply face XOR to field+8
independently. The state remains unchanged at publication in
this fixture. The full consumer scheduler and G1 admission are
outside this matrix. REA local evidence is under
`build/evidence/5g10_237/`. Reproduce with
`python3 tests/test_native_position_event_mips.py`.

### 5G10.238 — Reveal notification and optional native self request

The Book of Taiyou route enters native wrapper `0xC2038`,
which reads the effect card ID and controller from its
context and passes the target side, slot, reveal mode and
relative side to `0xC2060`. The latter submits CMD35 at
`0xC22BC`, with desired face equal to the logical inverse
of the original field+8 halfword. For monster slots 0–4,
original face zero yields notification 0x0C at `0xC2398`.
Original face one yields 0x09 at `0xC23A8`. A populated
slot 5 can submit CMD35 without either notification.

The 0x0C payload retains the nine-bit key, owner bit 9,
slot bits 10–13 and resulting face bit 15. The G1 producer
at `0xC2388` also uses 0x0C and requires the native mode
predicate to pass. Mode zero still publishes 0x0C for
an originally face-down monster. The verified wrapper
does not enqueue the manual Flip Summon code 0x07.

The 48-case host matrix varies both source and target
sides, positions 0/4/5, initial face and mode. Calls to
the command FIFO and G1 queue are captured. DB and
applicability predicates are controlled. Publication is
original. The effect handler and complete FIFO consumer
are outside this matrix. The separate eligibility filter
`0xAA0C0` skips 0x0C, so this direct G1 path remains
distinct from the response-menu filter.

Reproduce with `python3 tests/test_native_reveal_event_mips.py`.
REA evidence: `build/evidence/5g10_238/rea-reveal-producer.json`.

### 5G10.239 — Ten publication and eligibility contrasts

The original publication fragments run from argument setup through
`0xA9E94`. Prepared input varies both sides and two payloads. The
same original buffer feeds response availability `0xAA0C0`.

| Code | Native label or route | JAL | Payload source | Response eligibility |
|---|---|---|---|---|
| 0x0A | Spell/Trap Set | 0xC04B4 | sp+60 | skipped |
| 0x0D | Damage calculation | 0x35FB0 | sp+44 | unconditional in this filter |
| 0x0E | Pending battle damage | 0x36610 | sp+92 | unconditional in this filter |
| 0x0F | Battle damage applied | 0xBE19C | sp+44 | unconditional in this filter |
| 0x10 | Effect damage applied | 0xBD5C4 | sp+28 | IDs 4946 and 4954 |
| 0x11 | LP gained | 0xBE288 | sp+28 | skipped |
| 0x17 | Battle phase ending | 0x39C4C | zero | ID 4851 on the noncurrent side |
| 0x18 | Relation established | 0xC1A98 | s6 OR low16(s4) shifted 16 | ID 4942 |
| 0x1A | Added to hand | 0xC43D0 | sp+44 | skipped |
| 0x24 | Deck reevaluation after shuffle | 0x8AAB8 | zero | outside the jump-table range |

The timing labels identify the mapped callsites, and the matrix
verifies publication and filtering. Stack inputs are supplied by
the fixture. This test does not decode their amounts, identities
or upstream timing, and does not execute G1 admission. Queue
count remains zero after every filter call. The 0x24 site follows
the original call to shuffle helper `0xC05F8`. For 0x18 the test
uses a 16-bit s6 value to make both halves independently visible.

Reproduce with `python3 tests/test_native_notification_batch_mips.py`.
40 publications and 400 filter calls pass. Eleven REA records
are local under `build/evidence/5g10_239/`. No Lua exposure.

### 5G10.240 — Battle damage amount and command boundary

`0xBD5E8` takes a battle damage record. The positive path
starts reading its amount at `0xBD674` and saturates the
unsigned low field at 65535. It builds the notification
word at `sp+44`:

| Bits | Source |
|---|---|
| 0–15 | saturated amount, record+0 |
| 16 | side of the first record participant, record+4 |
| 17–20 | slot of that participant, record+8 |
| 21 | receiving side, record+12 |
| 22–25 | second record slot, record+16 |
| 26 | low bit of the battle state word `0x10C5A8` |

At `0xBD758`, the producer submits CMD25 with receiving
side and saturated amount. At `0xBE19C`, it publishes the
same word as 0x0F. The 32-case host matrix executes the
original packer and publication as bounded fragments,
capturing command submission with the consumer excluded.
The label “damage applied” is historical. The producer
is responsible for the command and notification, and the
measured LP change requires the consumer. The producer
does not itself subtract LP in the measured fragments.

Reproduce with `python3 tests/test_native_battle_damage_payload_mips.py`.
Local evidence: `build/evidence/5g10_240/`.
Deferred response codes are listed in [notification eligibility](NATIVE_NOTIFICATION_ELIGIBILITY.md#codici-rinviati-dal-filtro).

### 5G10.241 — Ten battle-damage completion scenarios

Command-table entry `0x10A21C[0x25]` targets `0xCDB4C`,
which calls `0xCD508`. This tailcalls `0xCCEF4` with mode
zero. It reads the unsigned amount from the command halfword
and negates it at `0xCCF34`. On phase 4 it checks `0xF75D0`
at `0xCD39C`. Busy status keeps phase 4 and the original LP.
The ready branch adds the signed delta, clamps negative totals
to zero and stores the result at `0xCD3E8`.

Ten cases compose the original bounded damage producer and
notification, command submission and FIFO consumer. They cover
both sides, one point, nonlethal, exact lethal, overkill,
65535, saturation from 65536 and one or two busy polls.
In all cases 0x0F was already buffered while both players
still had 8000 LP. Only the receiving side changed at phase 4.
Draining the remaining FIFO did not apply a second change.

The notification timing and LP commit are separately verified
on this route. The producer slices are driven by the fixture.
UI/animation results and statistic bookkeeping are controlled.
No Lua trigger or PPSSPP execution. Run
`python3 tests/test_native_battle_damage_completion_mips.py`.
REA evidence: `build/evidence/5g10_241/rea-lp-consumer.json`.

### 5G10.242 — Pending battle damage versus effect damage

- `0x36554–0x36618` reads one of two 20-byte battle records at
  `0x10C63C + 20*i`. A zero amount skips publication at
  `0x36570`. Otherwise the low halfword saturates at 65535.
  The next ten bits encode two side/slot pairs, in the same
  order as 0x0F. The JAL at `0x36610` publishes code 0x0E
  without submitting CMD25 in this fragment.
- `0xBD4B4` tests the effect-damage amount and runs native
  gates before choosing whether to submit CMD25. In particular
  `0xBD4EC` tests 6149 when mode is nonzero. `0xBD50C`
  tests 6224 on both modes. An accepted effect submits the
  amount at `0xBD588` with third command halfword zero, whereas
  the battle producer `0xBD758` uses one. The notification
  at `0xBD5C4` writes amount in bits 0–15 and receiver in bit
  16. Other payload bits are outside the verified contract.

Five pending-damage and five effect-damage cases pass. The
matrix covers both sides, zero, saturation and suppression.
The original branch logic executes with controlled status
queries and a captured command submission. Both players
still have 8000 LP after either notification in this
fixture. The 241 consumer test covers the separate commit
of battle damage. The effect variant uses the same command
but with a different mode field. This matrix establishes
neither a Lua prevention window nor a runtime effect callback.
Run `python3 tests/test_native_damage_route_contrasts_mips.py`.
Local REA evidence is in `build/evidence/5g10_242/`.

### 5G10.243 — Dynamic discard and summon notifications

| Direct callsite previously unresolved | Bounded evidence |
|---|---|
| `0xC36D4` | Reads code from s7. `0xC3210–0xC3220` selects 0x1D for nonzero discard-mode input (t0 saved in s4), otherwise 0x1E. The same routine can replace destination 14 with 15 at `0xC3278`, independently of code selection. |
| `0x211E8` | Reads code from s4. Three witnessed outputs from `0x20844–0x208B8` are 0x06, 0x07 and 0x08. A separate literal 0x09 is visible at `0x2087C`. This dispatch depends on the native result mode and flags. |

Both callsites forward the word at `sp+60` in the
bounded test. For the discard route, `0xAA0C0` accepts
0x1D for ID 4948 and skips the 0x1E counterpart. This
distinguishes the caller-selected discard kind from the
destination. It does not yet distinguish discard paid
as a cost from discard caused by an effect.

The separate attempt codes 0x1F, 0x20 and 0x21 all use
`0xAA5E8` and return 1 in the response filter. The
test publishes these codes explicitly to isolate the
filter. It does not exercise an original attempt producer,
negation or activation delivery. The static inventory
still lists dynamically calculated sites as unresolved
because its local decoder does not trace the earlier blocks.

Ten host cases pass via
`python3 tests/test_native_unresolved_notification_routes_mips.py`.
Five local REA records under `build/evidence/5g10_243/`.

### 5G10.244 — Control exchange command and physical transition

The original producer `0xC2F54` requires two nonempty field
slots. It submits CMD3E at `0xC3030` with the initiating
side in bit 15 and packed side/slot operands. The table
`0x10A21C[0x3E]` reaches `0xCDCDC` and calls `0xD09D8`.
Phase 0 implements a three-copy swap at `0xD0AE4`,
`0xD0B08` and `0xD0B18`, each with length 20.

50 occupied combinations cover all five monster slots
on each side and both initiators. Two descriptors carry
the same ID with distinct physical keys and markers.
The producer leaves both descriptors in place. The
consumer block swaps all 20 bytes. Ten empty-slot
negatives skip submission. The command is captured
and fed to the consumer block. Memory copies and the
producer's relation helpers are controlled. The final
consumer state machine, relation updates, and one-way
take-control are separate paths to verify. No event code
can be inferred from the raw descriptor swap alone.

Run `python3 tests/test_native_control_exchange_mips.py`.
REA evidence under `build/evidence/5g10_244/`.

### 5G10.245 — Negation state in the previous chain entry

Original resolver `0x79DC8` marks the previous context
by setting bits 1, 2 and 3 at `context+4`. The writes
are at `0x79E00`, `0x79E20` and `0x79E40`.
It calls `0xC4790` with the previous side, slot and
physical key, and calls `0xCA2A8` only for locations
0–10. The current context is preserved. A null previous
pointer returns without making those calls.

20 cases vary both sides, slots 0/4/10/11/14 and two
physical keys. The negative null case is separate.
The two downstream endpoints are controlled. The
native state transition and call split are verified.
The evidence covers this resolver, and does not
establish a global negation notification. Generic
Spell/Trap activation and the distinction between
activation negation and effect negation remain open.

Run `python3 tests/test_native_chain_negation_transition_mips.py`.
REA evidence in `build/evidence/5g10_245/rea-negation.json`.

### 5G10.246 — One-way control transfer preserves the physical key

`0xC2E68` takes packed side/slot operands. The source must
have a card ID and the destination must be empty. It submits
CMD3D at `0xC2F28`, with operands in command halfwords 1 and 2.
A native caller at `0x800A0–0x800B0` records a class-1
association before directly calling this producer. This is
one caller and does not establish a shared path from every
duration record.

The dispatcher at `0xCDCCC` calls `0xD05EC`. The phase-1
block reads the source descriptor with `0xD761C`, copies the
new descriptor at `0xD087C` and clears the original 20 bytes
at `0xD0898`. The test drives phase 1 with captured command
bytes. Six positive cases verify both sides, slot pairs
0→4, 2→2 and 4→0, identical card ID and preserved nine-bit
key at the new side. Four negatives verify empty source and
occupied destination. The producer leaves both descriptors
unchanged before command execution.

The producer calls two relation helpers around command
submission. In the original secondary helper, the request
at `0xC2E20` uses a Group-1 header with event field zero
and payload zero. This nearby call is not evidence of a
distinct control-change event code. Producer relation helpers
and memory operations are controlled in this fixture. Later
consumer phases, expiry and restoration remain open. The
write boundary is a candidate for custom notification after
a physical transfer.

Run `python3 tests/test_native_control_transfer_mips.py`.
Four REA records under `build/evidence/5g10_246/`.

### 5G10.247 — Common confirmation and separate chain promotion

The field confirmation path `0x314B8 → 0x2FA20 → 0x49ECC`
accepts both a selected Spell and a selected Trap in the
tested routes. Pot of Greed (4844) uses condition `0x68F54`,
which requires at least two Deck cards. Its empty-buffer
request uses event code zero. Sakuretsu (5799) uses
`0x6A070`, and its tested positive request retains attack
code 0x12. Both are original group-0 rows.

Confirmation writes to pending `0x10C9E0`. The request is
still absent from the active chain while the scheduler
`0x4E0A0` observes busy from `0xBCCF4`. When ready,
`0x4E108` calls `0x4DE54`. The full 24-byte entry moves
to `0x10CCE0`, pending count clears, and the selector
becomes active at `0x10CF78`. This is a distinct native
boundary from confirmation. It does not by itself prove
that the active candidate survives later selection.

The ten cases cover both sides, Spell with two/one cards
remaining, and Trap with opposing payload 1/0 or own
attacker. Location and physical key survive promotion.
The field selection, scheduler busy result and command
submission dependencies are controlled. No universal
activation event code or Lua subscription is inferred.
Reproduce with
`python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
REA records under `build/evidence/5g10_247/`.

### 5G10.248 — Selector handoff for a confirmed Spell or Trap

The native scheduler drives the selector after promotion.
For both retained single-entry cases, it naturally visits
`0 → 1 → 2 → 4 → 6 → 11 → 12 → 13 → 14 → 15`.
The native preparation entry is `0xA4934` for Pot of Greed
and `0xA4988` for Sakuretsu. The handoff at `0x4B9D4`
clears selector activity and starts the frame at stage 0.
At that boundary, the request still carries the original ID,
location, key and payload. The native source halfword has
bit 15 set. No resolve dispatch has occurred.

The variant repeats the ten confirmation scenarios from 247.
Four admitted requests traverse the selector and six fail
before promotion. The fixture supplies the exposed face state
after confirmation, controls UI and preparation leaves, and
chooses no additional response. Selection phases are advanced
by the original scheduler. REA under `build/evidence/5g10_248/`.

### 5G10.249 — Two additional dynamic notification callsites

`0x3E634` publishes early phase-end code 0x03 with zero payload
when `0x111C6C` equals 2 or 4 in the tested fragment. The
counterexample phase 0 bypasses the call. The publisher
routes these notifications to `1-current` at `0x10D060`.

`0x8391C` publishes 0x0B when the compared old face bit and
new face value agree, 0x09 for the tested one-to-zero change,
and skips when zero changes to one. The payload is read from
`sp+28`. This is one alternate position route.

14 original MIPS cases cover the phase and face combinations
on both sides. REA under `build/evidence/5g10_249/`.
Reproduce with `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.250 — Chain frame dispatch for both source classes

Starting from the native handoff above, the outer scheduler
advances the frame until stage 7. The original callsite
`0x4D200` invokes `0x49744`. The registry dispatches slot0
to `0x79EA0` for the Spell and `0x7835C` for the Trap.
Each retained request reaches its resolver exactly once with
the active context and null previous pointer. Frame phase
returns to zero. Resolver bodies are controlled endpoints
in this matrix, so effects and later chain cleanup are outside
the test. This distinguishes an executed chain link from
confirmation and provisional promotion.

Reproduce the 248 and 250 variants with
`python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Each variant has 10 scenarios, including rejection at admission.
REA for the dispatch and logs under `build/evidence/5g10_250/`.

### 5G10.251 — Native attempt producer for all three summon classes

Three native JALs use the same helper `0x1D590` with distinct
delay-slot values:

| Site | Code | Path |
|---|---|---|
| 0x1E124 | 0x1F | Normal attempt |
| 0x1EC78 | 0x20 | Flip attempt |
| 0x20484 | 0x21 | Special attempt |

For a populated local slot and a phase-3 action, the helper
constructs the physical key and side/slot, then publishes
through `0x1D8D0`. It sets action stage 7 before calling
`0x4E140`. Busy retains stage 7. Ready advances to 8. The
payload has key bits 0–8, side bit 9 and slot bits 10–13.
The three codes retain the difference between attempt and the
success codes 0x06–0x08. This is a window awaiting a native
response. The test controls the scheduler result and does
not simulate a successful negation, resolution or Lua
admission. Action bytes and state are prepared in the fixture.

12 scenarios cover all caller codes, both sides and busy/ready.
Run `python3 tests/test_native_summon_attempt_publication_mips.py`.
REA evidence under `build/evidence/5g10_251/`.

### 5G10.253 — Original summon-negation target and split identity checks

Solemn Judgment resolver `0x810C4` with no previous chain
pointer calls `0x81194` at `0x81178`. The latter reads the
attempt payload at context+20 and checks the addressed field
slot for a nonzero card ID. At `0x81200` it calls `0xC4790`
with the attempt key. At `0xC4804`, the key must match the
current physical descriptor to reach the direct mark helper
`0xC4850`. The later CMD43 still carries the attempt key.
At `0x8121C`, the resolver separately calls the field removal
wrapper `0xCA2A8` using side and slot. A same-ID replacement
with a different key still reaches that wrapper in this test.
An empty slot skips both requests.

Twelve cases cover both sides, two slots and original key,
replacement key and empty slot. The original resolver and
physical key comparison execute. Marking, removal wrapper
and queue insertion are controlled endpoints. The result
does not establish that a replacement is removed. Follow
the CMD43 consumer and the removal wrapper before composing
this into a completed negation trigger.

Run `python3 tests/test_native_summon_negation_target_mips.py`.
REA under `build/evidence/5g10_253/`.

### 5G10.254 — CMD43 and the separate removal mask

Original slot `0x10A21C[0x43]` points to `0xCDD2C`,
which calls `0xD4388`. Phase 0 resolves the supplied
physical key via `0xDEA14`. For a field slot, if the
key's coordinates no longer match, the fallback checks
whether the requested slot is occupied. In both tested
occupied cases `0xD44E0` submits UI operation 33 with
the original coordinates; the original FIFO completes
the command without changing the tested field descriptor.

The original removal wrapper `0xCA2A8` dispatches
`0xC9D80(context, mask, 14, 10)` at `0xCA2DC`.
The mask has one bit for the location and no physical
key. Both the original and replacement occupants reach
this boundary. Actual removal remains controlled, so
this is not evidence that the replacement is destroyed.

12 cases cover both sides, two slots and original,
replacement and empty occupants. The resolver, original
enqueue, key lookup, scheduler FIFO, CMD43 and removal
wrapper execute. Mark helper, UI and masked movement
are controlled. REA records under `build/evidence/5g10_254/`.
Run `python3 tests/test_native_summon_negation_target_mips.py`.

### 5G10.257 — Lua per la pubblicazione di uscita dal terreno

`EVENT.FIELD_DEPARTURE` usa il codice originale `0x1B`. Il
wrapper aggancia la JAL rilocata di `0xC9D1C → 0xA9E94`
(`0x0C02A7A5`, delay `0x2404001B`). Il mover conserva il
controllo di `0xFC160` a monte e il ramo verso
`0xC8844` a `0xC9D3C`. La pubblicazione avviene prima
della rimozione. La carta può essere ancora nella sua
zona quando la condizione viene valutata.

Il payload originale usa chiave ai bit 0–8, lato al bit 9,
slot ai bit 10–13 e contrassegno di distruzione al bit 15.
Il wrapper verifica slot 0–10 e identità fisica, poi conserva
la pubblicazione alla lettera. La richiesta G1 separata
mantiene il titolare nei campi sorgente e usa il bit 23 del
tag del plugin per trasportare il contrassegno. La condizione
Lua riceve `event.card` e il booleano
`event.destruction_marked`. Questo riflette la marcatura nel
mover `0xC9564`. Il combattimento ha il proprio producer
`0x16`; la distinzione fra tutti i sottocasi di distruzione
e la conferma di arrivo in una zona restano aperte.

I test scoped esercitano lo stesso mostro, chiavi distinte e
il ramo con o senza marcatura. I 24 casi MIPS di
`python3 tests/test_native_effect_destruction_notification_mips.py`
controllano ora anche lato e slot del payload originale.
REA e log in `build/evidence/5g10_257/`. PPSSPP non eseguito.

### 5G10.258 — Confine di arrivo effettivo in Cimitero

Il caso 5G10.234 accoda CMD `0x31`. La tabella
`0x10A21C[0x31]` punta a `0xCDC0C`, con consumer
`0xD203C`. Il sito `0xD2750 → 0xE0650` rimuove
la sorgente. `0xD2784 → 0xE07F8` (JAL `0x0C0381FE`,
delay `0x24E7D8D8`) colloca il descrittore.
I parametri osservati a ingresso callee sono lato,
destinazione 14, argomento ausiliario 1 e puntatore
al descrittore in a3. A quel punto lo slot è già vuoto
e il conteggio del Cimitero è ancora invariato.
A `0xD278C`, la stessa chiave fisica è nella nuova
entry e il conteggio è aumentato di uno.

REA segue la destinazione 14 a `0xE0878 → 0xE8EFC`.
Quest'ultimo copia il descrittore con `0xE8F74 → 0xDE644`
e incrementa il conteggio a `0xE8F84`. ID zero e
`0xFC160` non zero saltano copia e incremento. Per
determinare il successo, si può verificare il delta del
conteggio e l'identità dell'entry aggiunta.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.
16 casi su PRX EU, con entrambi i lati, due slot, Cimitero
vuoto o con altra copia dello stesso ID e ammissione G1
controllata. Il trasferimento osservato non passa per
`0xCC760`, l'altro caller esaminato. Tracce REA sotto
`build/evidence/5g10_258/`. Resta da verificare un codice
di evento per la consegna Lua post-arrivo e la copertura
dei movimenti instradati via altri consumer.

### 5G10.259 — Ammissione G1 dopo l'inserimento in Cimitero

REA conferma la provenienza di `0x1C` in `0xBEFFC`:
`0xBF10C` accoda CMD `0x3F`, `0xBF20C` può
accodare un G1 con intestazione `0x384E0000` e chiave
in a1, e `0xBF270` pubblica `0x1C`. Il sito di
pubblicazione appartiene alla costruzione di quel
trasferimento. Da solo non prova un arrivo già eseguito.

La fixture ora invoca il G1 originale dopo il commit
del CMD `0x31`, con codice `0x1C` e tag del plugin per
un osservatore sul terreno. L'ID è uguale a quello del
soggetto, ma lato e chiave differiscono. Il callback
controllato vede la chiave dell'osservatore nei campi
sorgente e la chiave del soggetto nel payload. I rifiuti
lasciano la coda vuota. Nei positivi, i 32 bit del tag
rimangono intatti nella richiesta pending. Ripetuti con
`0x1B` e payload nativo come regressione.

Otto casi separati eseguono `0xE8EFC`: ID zero o
predicato `0xFC160` positivo impediscono l'incremento e
l'inserimento. La copia preesistente rimane inalterata.
L'append effettivo si verifica quindi tramite conteggio
e nuova entry. Queste prove riguardano il contratto G1
e l'append, con callback e leaf controllati. Il plugin
non installa ancora un hook di arrivo.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`
(16 + 16 ammissioni e 8 casi append). Evidenza REA locale
e log in `build/evidence/5g10_259/`.

### 5G10.260 — Evento Lua dopo l'arrivo in Cimitero

`on = {EVENT.SENT_TO_GRAVEYARD}` abilita l'hook
opzionale a `0xD2784 → 0xE07F8` nel consumer CMD `0x31`.
L'installatore verifica la JAL rilocata e conserva il delay
slot `0x24E7D8D8`. Il wrapper passa i quattro argomenti
originali e cattura il descrittore prima della chiamata.
Per destinazione 14, verifica il delta +1 del conteggio
e l'identità fisica della nuova entry. Un inserimento
soppresso, una chiave diversa e una destinazione diversa
non producono una richiesta del plugin.

Gli osservatori scoperti di entrambi i lati usano la
coda G1 originale con il codice `0x1C` e un payload
validato dal broker. Nella condizione Lua,
`event.card` identifica la carta appena aggiunta e
`ctx.self` rimane il titolare dell'effetto.
Questo producer copre i trasferimenti verificati
attraverso il CMD `0x31`. Restano aperti gli altri
consumer, inclusi i percorsi di scarto e dal Deck.

REA e log locali in `build/evidence/5g10_260/`.
Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`. PPSSPP non eseguito.

### 5G10.261 — Append condiviso fra distruzione e trasferimento generico

L'hook di `EVENT.SENT_TO_GRAVEYARD` passa al ramo
Cimitero di `0xE07F8`. `0xE0878` contiene la JAL
`0x0C03A3BF` a `0xE8EFC` e il delay `0x02002021`
passa il descrittore in a0. Il lato del Cimitero è
il bit 13 del descrittore, come nella funzione originale.
Il wrapper chiama l'append una volta e mantiene il controllo
su conteggio e identità. La precedente JAL a `0xD2784`
rimane originale.

La prova sul MIPS originale confronta CMD `0x31` e
`0x40`. Entrambi attraversano il nuovo sito e al
ritorno `0xE0880` la nuova entry contiene la chiave
del soggetto. Il sito serve i consumer che raggiungono
quel ramo. La JAL diretta a `0xD4C68` è un percorso
separato ancora da integrare. L'evidenza REA per entrambi
è in `build/evidence/5g10_261/`.

### 5G10.262 — Append diretto a Cimitero

La seconda JAL diretta a `0xE8EFC`, a `0xD4C68`, usa
lo stesso descrittore in a0 e delay slot NOP. Il suo
hook opzionale usa lo stesso controllo di conteggio e
chiave, con installazione indipendente dal ramo `0xE0878`.
Il test MIPS entra nel frammento reale a `0xD4C68`,
torna a `0xD4C70` e verifica otto combinazioni di lato,
ID zero e filtro `0xFC160`. La fixture C verifica
il rifiuto del delay alterato e l'installazione di
entrambi i siti senza riattivare il primo. Restano
da verificare i percorsi completi a monte e l'eventuale
presenza di altri meccanismi di scrittura nel Cimitero.
Log e REA in `build/evidence/5g10_262/`.

### 5G10.266 — Mostro scoperto via CMD 0x35

`EVENT.MONSTER_REVEALED` intercetta la JAL rilocata
`0xC2398 → 0xA9E94`, con delay `0x2404000C`.
Conserva la pubblicazione originale e accoda gli osservatori
G1 solo se il codice è `0x0C`, il bit 15 indica il lato
scoperto e la chiave fisica corrisponde allo slot. Il ramo
`0xC23A8` pubblica `0x09` e rimane indipendente.
La condizione può essere valutata prima che il consumer
del CMD `0x35` cambi materialmente lo stato. Per questo
l'avversario riceve `event.player` e `event.card == nil`
in questo percorso. Il titolare resta `ctx.self`.

REA e log in `build/evidence/5g10_266/`. Riproduzione con
`python3 tests/test_native_reveal_event_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`. Restano aperte le altre vie di scoperta
e la consegna in gioco dopo il commit.

### 5G10.267 — Commit della scoperta nel consumer CMD 0x35

La tabella dispatcher `0x10A21C[0x35]` porta tramite
`0xCDC4C` al consumer `0xD11FC`. In fase 2, dopo
il controllo busy a `0xD142C`, `0xD1454` scrive
il nuovo stato in field+8. Per uno slot mostro, il
consumer passa lato, slot, 19 e stato già scritto
in a0–a3 a `0xD14C8 → 0xD8044`. Delay slot
`0x24060013`. Il ramo con flag 8 salta la mutazione
e il sito. L'hook ora usa questo punto, conserva
l'aggiornamento originale e richiede face=1 e carta
scoperta. La pubblicazione a `0xC2398` rimane nativa
e non accoda più anche il trigger del plugin.

Il soggetto è quello che occupa fisicamente lo slot
al commit, con identità visibile a entrambi. Le prove
verificano il confine sul MIPS originale con
`python3 tests/test_native_g1_cover_bonus_mips.py`
e la consegna con il test scoped. REA e log in
`build/evidence/5g10_267/`. PPSSPP non eseguito.

### 5G10.268 — Commit del cambio di posizione

`EVENT.POSITION_CHANGED` passa dalla pubblicazione iniziale
`0xC29D4` alla JAL del dispatcher `0xCDC3C → 0xD0E88`
(`0x0C0343A2`, delay NOP). Il consumer legge lato e slot
dal pacchetto a `0x10D0C0`, entra nella fase 2 da
`0x10D8D0` e aspetta il risultato di `0xD1038`.
A `0xD1054` aggiorna field+6 e a `0xD1060` field+8.

Il wrapper acquisisce la posizione iniziale nella fase 2,
invoca il consumer nativo una volta e confronta posizione
e identità al ritorno. Se la posizione è cambiata per la
stessa istanza, consegna un G1 `0x0B`. Per un mostro
coperto mantiene la consegna avversaria del solo lato.
Le pubblicazioni native `0x09` e `0x0B` sono preservate.

`python3 tests/test_native_position_event_mips.py` esercita
128 contrasti del producer e 16 casi del consumer fase 2
con busy controllato. La fixture C/Lua verifica commit,
nessun cambiamento, chiave sostituita e soggetto coperto.
REA, regressioni e build in `build/evidence/5g10_268/`.
PPSSPP non eseguito.

### 5G10.269 — Danno da battaglia dopo l'aggiornamento LP

`EVENT.BATTLE_DAMAGE` usa il codice `0x0F`. Il producer
Lua intercetta `0xCDB4C → 0xCD508` (JAL `0x0C033542`,
delay NOP). Legge il lato destinatario dal bit 15 del
comando attivo `0x25`. Richiede fase 4 e il terzo
halfword pari a 1, come nella via di battaglia verificata
in 5G10.241–242. Il terzo halfword zero del percorso
da effetto non accoda questo evento.

Si confrontano i LP del destinatario prima e dopo la
chiamata originale. La condizione Lua riceve `event.player`
(0/1), `event.amount` (LP effettivamente persi, quindi
limitati dal totale in caso di overkill) e `event.card == nil`.
Il payload G1 conserva tag, lato e importo, senza attribuire
l'identità di un mostro al pacchetto del consumer.
Una fase busy senza decremento non accoda richieste.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`
e il test scoped. REA e log in `build/evidence/5g10_269/`.
Nessuna esecuzione PPSSPP.

### 5G10.270 — Danno da effetto dopo il commit dei LP

REA conferma che `0xBD588` accoda il CMD `0x25`
con il terzo halfword a zero e che `0xBD5C4`
pubblica `0x10`. Lo stesso hook a `0xCDB4C` ora
seleziona `EVENT.EFFECT_DAMAGE` per zero e
`EVENT.BATTLE_DAMAGE` per uno. Il broker conserva
il lato destinatario e i LP effettivamente persi.
`event.player` indica il lato 0/1, `event.amount`
riporta il decremento e `event.card` è nil.

`python3 tests/test_native_battle_damage_completion_mips.py`
verifica dieci comandi da effetto attraverso il FIFO
originale e dieci casi da battaglia di regressione.
Il test scoped controlla i due codici Lua distinti.
REA, log e build in `build/evidence/5g10_270/`.
PPSSPP non eseguito.

### 5G10.271 — Recupero LP consegnato al commit

Il producer del recupero accoda `0x24` a `0xBE260`,
con terzo halfword 4, e pubblica `0x11` a `0xBE288`.
La conversione nativa di 4694 sceglie prima il ramo
danno `0xBD4B4`. Il dispatcher recupero
`0xCDB3C → 0xCD500` usa JAL `0x0C033540` e delay
NOP. Il tailcall entra in `0xCCEF4` con modo 1.
In fase 4, se il controllo busy consente di avanzare
e i LP sono nonzero, `0xCD414` scrive il nuovo totale.

`EVENT.LP_GAINED` accoda G1 al ritorno dal consumer
quando i LP sono aumentati. La condizione legge il
lato destinatario in `event.player` e l'incremento in
`event.amount`, con `event.card == nil`. Le prove
C/Lua e `tests/test_native_battle_damage_completion_mips.py`
coprono anche attese senza commit e regressioni del danno.
REA e log in `build/evidence/5g10_271/`.

### 5G10.272 — Fine della Battle Phase per Lua

`EVENT.BATTLE_PHASE_END` usa il codice nativo `0x17`.
La tabella `0x1002F8` seleziona `0x39C48` nello
stadio 0. La JAL `0x39C4C → 0xA9E94` conserva
il payload originale zero e il delay `0x00002821`.
Dopo la pubblicazione, la funzione incrementa lo
stadio a `0x39C6C`. Il lato di turno è la word
`0x111C60`, letta anche dal ramo successivo.

Il wrapper cattura il lato prima della pubblicazione
e accoda G1 per gli osservatori scoperti di entrambi
i lati. In Lua `event.player` vale 0 o 1 ed
`event.card` vale nil. Codici o payload inattesi
restano gestiti dal publisher originale e non
producono richieste del plugin.

`python3 tests/test_native_notification_batch_mips.py`
esercita due ingressi originali allo stadio 0 e verifica
pubblicazione, payload, lato e avanzamento. Il test
scoped verifica il wrapper e la condizione Lua.
REA e log in `build/evidence/5g10_272/`.

### 5G10.273 — Posa di Magie e Trappole

`EVENT.SPELL_TRAP_SET` usa il codice nativo `0x0A`.
Il producer da mano pubblica a `0xC04B4` dopo avere
accodato CMD `0x50`. La consegna Lua avviene
dopo `0xDE84C` nei due siti `0xD748C` (CMD `0x50`)
e `0xE08E4` (ramo di piazzamento usato anche da
CMD `0x41` tramite `0xD051C`). Entrambi contengono
JAL `0x0C037A13` e conservano rispettivamente delay
`0x02403821` e `0x02003021`.

Il wrapper verifica che lo slot 5–10 fosse vuoto
e riceva coperta la stessa chiave e ID del descrittore.
Gli osservatori avversari vedono solo `event.player`;
gli osservatori del medesimo lato ricevono `event.card`.
La terza chiamata diretta a `0xDE84C`, `0xD4BB0`,
richiede ancora di classificare l'azione a monte.

REA e log in `build/evidence/5g10_273/`. Verifica con
`python3 tests/test_native_after_st_place_mips.py`,
il test scoped C/Lua e `make all`. PPSSPP non eseguito.

### 5G10.274 — Controprova CMD 0x44

La tabella `0x10A21C[0x44]` punta a `0xCDD3C`,
che chiama `0xD487C`. Il comando può sostituire
l'ID di una carta già presente (`0xD49D8)) oppure
costruire un descrittore nuovo a `0xD4A44–0xD4AD8`.
Nel ramo di costruzione, `0xD4BB0` piazza negli slot
Magia/Trappola e `0xD4C68` aggiunge direttamente in
Cimitero. In entrambi i casi il descrittore è costruito
dal comando e non trasferito da una zona sorgente.

La classificazione di `0xD4C68` come invio in Cimitero
in 5G10.262 era troppo ampia. Il sito viene escluso
da `EVENT.SENT_TO_GRAVEYARD`. Il ramo comune
`0xE0878` dei trasferimenti resta attivo. Il sito
`0xD4BB0` resta fuori da `EVENT.SPELL_TRAP_SET`.

`python3 tests/test_native_after_st_place_mips.py`
esegue otto casi di costruzione/sostituzione sul
terreno e due costruzioni in Cimitero senza rimozione.
Verifiche con leaf controllate. REA e log in
`build/evidence/5g10_274/`. PPSSPP non eseguito.

### 5G10.275 — Aggiunta alla mano nel CMD 0x3F

`EVENT.ADDED_TO_HAND` usa `0x1A`, pubblicato dai
producer Deck e Cimitero. Il wrapper interviene dopo
la collocazione del CMD `0x3F`, a `0xCF800 → 0xE07F8`
(JAL `0x0C0381FE`, delay `0x00022EC2`). Il consumer
ha già chiamato la rimozione sorgente a `0xCF7B8`.
Il wrapper richiede destinazione 11, incremento del
conteggio e stessa identità fisica nella nuova entry.
Il CMD `0x55` della pescata segue il proprio evento.

`event.player` è il lato destinatario. Il lato che
riceve la carta vede `event.card`; l'altro lato vede
solo il destinatario. Il wrapper non deduce se il
trasferimento sia una ricerca o un recupero. REA e
log in `build/evidence/5g10_275/`. Copertura limitata
al ramo CMD `0x3F`; PPSSPP non eseguito.

### 5G10.276 — Notifica di scarto per Lua

`EVENT.HAND_DISCARD` aggancia `0xC36D4 → 0xA9E94`,
con JAL `0x0C02A7A5` e delay `0x32E4FFFF`. Il
codice esatto `0x1D` viene selezionato a `0xC321C`;
`0x1E` continua sul publisher originale. Il payload
del percorso qui osservato contiene la chiave ai bit
0–8, il lato al bit 9 e la destinazione ai bit 12–15.
La preparazione accoda CMD `0x3F`, `0x33` o `0x46`
secondo destinazione e flag. Il wrapper verifica una
chiave univoca nella mano prima di pubblicare. In
Lua, il lato che scarta vede `event.card`; l'avversario
riceve solo `event.player`.

Questo è il punto di notifica, prima del commit del
comando di movimento. La distinzione fra costo ed
effetto e la destinazione al commit restano da
ricostruire. REA e log in `build/evidence/5g10_276/`.
Riproduzione con
`python3 tests/test_native_unresolved_notification_routes_mips.py`,
il test scoped e `make all`. PPSSPP non eseguito.

### 5G10.277 — Destinazione prevista e limite dei consumer di scarto

Il confronto REA/MIPS di `0xC327C–0xC33E8` mostra
che il terzo percorso della mano seleziona i comandi
`0x3F`, `0x33` o `0x46` in base a destinazione e flag.
Per tutte le 16 coppie provate, la variazione del modo
di scarto cambia la notifica da `0x1E` a `0x1D` e
lascia invariati tutti i campi del pacchetto FIFO e il
payload. Il consumer da solo perde quindi la distinzione
fra questi due producer. I frammenti con ingresso
predisposto non stabiliscono l'intero ciclo di gioco.

La condizione di `EVENT.HAND_DISCARD` ora espone
`event.banishment_scheduled`. Il valore è true quando
la destinazione richiesta nella notifica è 15. Il bit
del plugin viene trasmesso anche nel payload privo di
identità per il lato avversario. Il flag descrive
la destinazione richiesta e la verifica è ancora prima
del commit. Riproduzione con
`python3 tests/test_native_unresolved_notification_routes_mips.py`
e il test scoped. REA e log in `build/evidence/5g10_277/`.

### 5G10.278 — Bando confermato via CMD 0x33

`EVENT.CARD_BANISHED` usa il codice `0x1E` solo per
consegne autenticate dal plugin. Il wrapper intercetta
`0xD3BFC → 0xE07F8` nel consumer `0xD3710` del CMD
`0x33` (JAL `0x0C0381FE`, delay `0x00022EC2`).
Richiede destinazione 15, incremento del conteggio e
stessa chiave/ID del descrittore nella nuova entry.
Il valore grezzo `0x1E` delle notifiche originali resta
condiviso con altri trasferimenti.

`event.player` identifica il lato della zona di bando.
Quel lato legge `event.card`; l'altro lato riceve
solo il lato. La visibilità dei sottocasi scoperti e
le altre vie al bando restano da integrare.

`python3 tests/test_native_after_st_place_mips.py`
verifica sei ingressi MIPS al confine per i due lati
e tre valori del sidecar. Il test scoped esercita
consegna, zona diversa e descriptor assente. REA e
log in `build/evidence/5g10_278/`. PPSSPP non eseguito.

### 5G10.279 — Visibilità nativa del bando

Dopo l'append del CMD `0x33`, il wrapper passa lato,
zona 15 e indice appena aggiunto al controllo nativo
`0xD7C70`. Il ramo `0xD7D34` legge il sidecar
`player+0xDF0+2*indice`. Il byte basso 0x80 produce
zero. Per 0x40, il valore è il bit 1 del byte alto.
Il caso provato 0x00 produce uno.

`EVENT.CARD_BANISHED` espone `event.face_up`. Se il
motore rende pubblica la carta, entrambi i lati ricevono
`event.card`. Altrimenti l'avversario vede solo
`event.player` e `event.face_up == false`. La
verifica G1 distingue il tag di visibilità dai
riferimenti privati del solo lato proprietario.

`python3 tests/test_native_after_st_place_mips.py` verifica
entrambi i lati e quattro valori del sidecar, passando
dall'append originale al controllo originale. Il
test scoped verifica i due comportamenti Lua e la coda
G1 host. REA e log in `build/evidence/5g10_279/`.

### 5G10.280 — Ramo comune del bando

`EVENT.CARD_BANISHED` usa ora `0xE088C → 0xE8FA0`,
JAL `0x0C03A3E8`, delay `0x02002021`. È il ramo
della destinazione 15 nel piazzamento `0xE07F8`.
Riceve descrittore e argomento sidecar in a0 e a1.
Il lato viene letto dal bit 13, come nell'append.
Il wrapper conserva chiamata, incremento, verifica
dell'identità e interrogazione della visibilità.
Il sito precedente `0xD3BFC` resta originale.

I frammenti da `0xD3BFC` e `0xCF800` convergono
nello stesso ramo nei 16 casi MIPS, con destinazione
15 e argomenti predisposti. Queste prove riguardano
il confine di inserimento per i consumer `0x33` e
`0x3F`. La costruzione del CMD `0x44` chiama
`0xE8FA0` separatamente da `0xD4C78` e resta
fuori dalla consegna. Evidenze REA e log in
`build/evidence/5g10_280/`. PPSSPP non eseguito.

### 5G10.281 — Ramo comune dei trasferimenti in mano

`EVENT.ADDED_TO_HAND` usa ora la JAL del piazzamento
`0xE089C → 0xE9E0C` (`0x0C03A783`, delay
`0x02002821`). Gli argomenti sono lato in a0 e
descrittore in a1. Il controllo di append e chiave
rimane al ritorno. I frammenti `0xCF800` e
`0xD0030` dei comandi `0x3F` e `0x40` attraversano
entrambi questo sito per destinazione 11. Sono
stati provati con argomenti predisposti.

`0xDFAD0`, usato dal consumer della pescata,
chiama direttamente `0xE9E0C` a `0xDFAF8`.
Il suo percorso conserva `EVENT.DRAW` separato.
L'avversario continua a ricevere solo `event.player`.
Prove REA e log in `build/evidence/5g10_281/`.
PPSSPP non eseguito.

### 5G10.282 — Commit di una relazione fra carte

`0xC1884` accoda il CMD `0x42` a `0xC1964`
con riferimento sorgente, riferimento bersaglio e
classe. `0xC1A98` pubblica `0x18` con riferimento
sorgente nei 16 bit bassi e bersaglio nei 16 alti.
Ciascun riferimento contiene lato nel byte basso e
slot nel byte alto. Il payload non contiene la chiave
fisica di nessuno dei due.

Il dispatcher `0xCDD1C` chiama `0xD4534`. La fase
0 prepara la presentazione. Il controllo busy
`0xD460C` tiene il comando attivo. Quando pronto,
`0xD4630 → 0xD8D2C` crea un record nella lista del
bersaglio, con la classe al byte 2 e il riferimento
sorgente scritto da `0xD8DD4` nel primo halfword.
Il record conserva coordinate, che possono essere
rioccupate da un'altra istanza.

`python3 tests/test_native_g1_bonus_consumer_mips.py`
copre 16 casi CMD `0x42`, con entrambi i lati per
ciascun operando, classi 10/11, lista vuota o con
precedente record e busy prima del commit. Le prove
usano l'allocatore originale con query UI controllata.
I log REA sono in `build/evidence/5g10_282/`.
Un trigger Lua deve ancora catturare le identità
fisiche adeguate al contratto scelto.

### 5G10.283 — ABI del commit e ammissione G1 di 0x18

Al confine `0xD4630 → 0xD8D2C` il consumer passa
lato e slot bersaglio in a0/a1, classe in a2,
riferimento sorgente in a3 e zero in t0, scritto nel
delay slot. L'ultimo argomento è parte dell'ABI
nativo del record. Alla rientranza `0xD4638`,
v0 conserva l'indice allocato da `0xD8AB0`.
Le 16 prove di relazione controllano registri,
indice restituito e record concatenato. La lista
preesistente dimostra che l'indice può differire
dal primo record.

Altri 8 casi, con callback controllato, verificano
che il G1 originale ammetta il codice `0x18` con
un soggetto fisico distinto dal titolare e conservi
il tag nella pending queue. Questa seconda prova
non simula un effetto legato ad ambedue gli operandi.
Le due identità non entrano insieme nel tag esistente.
Prima di esporre il trigger Lua rimangono da decidere
il contratto degli operandi e l'integrazione MIPS
che preserva t0. REA e log in `build/evidence/5g10_283/`.

### 5G10.284 — Relazione stabilita per Lua

`EVENT.RELATION_ESTABLISHED` intercetta il dispatcher
`0xCDD1C → 0xD4534` (JAL `0x0C03514D`, delay NOP).
Il consumer originale conserva l'ABI di `0xD4630`.
La consegna riguarda CMD `0x42` in fase 1, classi
10 e 11, quando il comando attivo viene cancellato
dopo il commit e gli operandi sono ancora gli stessi
e visibili. Un'attesa busy lascia il comando attivo.

Il payload G1 usa un tag di quattro bit e due campi
da 14 bit, ciascuno con slot (4), lato (1) e seriale
(9). La condizione C verifica di nuovo le chiavi
prima di esporre a Lua `event.source` e `event.card`
(sorgente e bersaglio). `ctx.self` rimane il titolare.
Il trigger riguarda le relazioni di classe 10/11
con entrambi gli operandi scoperti. Non espone
la cronologia di precedenti occupanti.

REA e log in `build/evidence/5g10_284/`. Test con
`tests/test_native_g1_bonus_consumer_mips.py`,
`tests/test_native_attack_custom_admission_mips.py`
e suite scoped C/Lua. PPSSPP non eseguito.

### 5G10.287 — Notifica Lua del danno da battaglia previsto

`EVENT.BATTLE_DAMAGE_PENDING` usa `0x0E` al sito
`0x36610 → 0xA9E94` (JAL `0x0C02A7A5`, delay
`0x2404000E`). Il wrapper conserva il payload
nativo e accoda G1 se l'importo è positivo. Il lato
destinatario al bit 21 diventa `event.player`, i
16 bit bassi diventano `event.amount`. Si tratta
dell'importo della notifica prima di aggiornare i
LP. `EVENT.BATTLE_DAMAGE` rimane il trigger del
decremento effettivo. `event.card` vale nil.

REA e log in `build/evidence/5g10_287/`. Verifica
con `tests/test_native_damage_route_contrasts_mips.py`,
test scoped C/Lua e `make all`. PPSSPP non eseguito.

### 5G10.289 — Tentativi di evocazione per Lua

| Simbolo Lua | Codice | Caller originale |
|---|---|---|
| `EVENT.NORMAL_SUMMON_ATTEMPT` | `0x1F` | `0x1E124` |
| `EVENT.FLIP_SUMMON_ATTEMPT` | `0x20` | `0x1EC78` |
| `EVENT.SPECIAL_SUMMON_ATTEMPT` | `0x21` | `0x20484` |

I tre caller convergono sul JAL `0x1D8D0 → 0xA9E94` con delay slot
`0x8FA5001C`. L'hook facoltativo legge il seriale nei bit 0–8, il
lato nel bit 9 e lo slot nei bit 10–13. Convalida il soggetto fisico
prima della pubblicazione, richiama il publisher originale e passa
le richieste degli osservatori al broker G1. Un seriale obsoleto
scarta la sola notifica custom. Per il lato avversario un soggetto
coperto espone soltanto il lato.

Lua riceve `event.type="summon_attempt"`, `event.native_code`,
`event.player` e, quando visibile, `event.card`. La pubblicazione
avviene in fase 3 prima di `0x4E140`. Il contratto espone una
notifica del tentativo. L'ordine effettivo di risoluzione e una
finestra di negazione utilizzabile da Lua restano da verificare.

Le esportazioni REA locali sono in `build/evidence/5g10_289/`.
Riproduzione dalla radice:

```sh
python3 tests/test_native_summon_attempt_publication_mips.py
python3 tests/test_native_attack_custom_admission_mips.py
python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx
make all
```

PASS 12 casi MIPS del producer, 48 nuovi casi G1 con callback
controllato (due lati, accettazione/rifiuto, payload pubblico/privato),
regressione C/Lua con seriale obsoleto e soggetto coperto, build PSP
e staging dei cinque Eroi. PPSSPP non eseguito.

### 5G10.290 — Marcatura di attivazione e consegna al resolver

La conferma di una Magia o Trappola inserisce una richiesta nel pool
pendente. La promozione copia la richiesta nella catena attiva con il bit
15 del campo sorgente ancora a zero. Nei casi ammessi di Pot of Greed e
Sakuretsu, il selettore mette il bit a uno una sola volta allo stadio 2:
`0x4B0D4` (`0x00641825`) combina il valore, e `0x4B0D8`
(`0xA2230003`) lo scrive nel byte 3 del contesto. Il bit resta impostato
fino alla consegna. REA mostra un secondo writer, `0x4B180`
(`0xA2230003`), che deriva il bit dal segno del ritorno di preparazione.
Nessun caso positivo di questa matrice attraversa quel writer.

Solo alla fine della selezione `0x4B9D8` azzera il flag selettore,
`0x4B9E4` abilita il frame e `0x4BA10` copia la profondità da
`0x10CE60` a `0x10CE68`. Le fixture verificano che il frame sia
inattivo durante la selezione e che la profondità valga uno alla
consegna. Lo stato di attivazione va quindi distinto dalla promozione
della richiesta e dall'inizio della risoluzione. Prima di esporlo in Lua
rimane da esercitare il secondo writer e verificare come cambia la
selezione con più anelli o con una risposta annullata.

`python3 tests/test_native_spell_trap_activation_promotion_mips.py`
esegue 30 casi in tre matrici, con due carte, entrambi i lati e
controesempi di ammissione. Evidenza REA e log locali in
`build/evidence/5g10_290/`. PPSSPP non eseguito.

### 5G10.291 — Preparazione differita e secondo writer

Il frammento da `0x4B120` avanza il contatore e consulta `0x49B6C`. L’ingresso diretto dello stadio 3 è distinto, come verificato in 5G10.292.
Quando il gate permette di proseguire, il JAL `0x4B150` entra in
`0x49644`. Il dispatcher legge lo slot di preparazione a riga+16
e al JALR `0x49670` consegna al callback il contesto corrente in
`a0` e il precedente in `a1`.

| Esito | Effetto sul bit 15 della sorgente | Effetto sul byte `0x10C9D1` |
|---|---|---|
| Positivo | Imposta | Imposta bit 5 |
| Negativo | Cancella | Imposta bit 5 |
| Zero | Conserva | Conserva |
| Gate differito | Conserva, callback saltato | Conserva |

Il test esegue le istruzioni originali da `0x4B120` al punto di
convergenza `0x4B19C`, inclusi gate, dispatcher e writer
`0x4B180`. Controlla lookup e risultato del callback. Il fixture
fornisce i puntatori a due anelli con stesso ID e chiavi diverse,
verifica l'ABI e controlla che il writer tocchi solo l'anello
corrente. Il test copre entrambi i lati e i due stati iniziali del
bit, per 16 casi. Non attraversa la costruzione della catena
multi-anello né la risoluzione dopo rifiuto. Una notifica al solo
writer richiederebbe un filtro sull'esito e regole di deduplicazione.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
REA del dispatcher e log in `build/evidence/5g10_291/`.

### 5G10.292 — Selettore a più anelli e ripresa dopo attesa

REA di `0x4AC60` distingue il cursore di selezione `0x10CE64`
dalla profondità `0x10CE60`. L'ingresso calcola `s1` come
`0x10CCE0 + 24*cursore` e `s2` come `s1-24` con cursore
positivo, altrimenti zero. Il contesto in cima alla catena
(`s0`) è calcolato separatamente a partire dalla profondità.
La tabella salti `0x109D50` punta da stadio 3 a `0x4B13C`,
oltre le scritture di avanzamento del frammento della 5G10.291.

Eseguendo lo scheduler originale `0x4E0A0` con catene
preallestite di profondità 1–3, il risultato della preparazione
positivo avanza a 4, quello negativo salta a 6, mentre zero e
rinvio mantengono lo stadio 3. Nei casi di attesa, il tick
successivo con esito positivo riprende dallo stesso anello.
Il test controlla l'intero array e il callback riceve soltanto
i puntatori all'anello corrente e al precedente quando presente.

PASS 80 casi e 40 riprese, oltre alle 30 regressioni Magia/Trappola.
Il lookup e il callback di preparazione sono controllati e la
catena è predisposta dalla fixture. Restano da provare i passaggi
successivi a stadio 6 e la costruzione multi-anello durante il
flusso completo. Nessuna nuova API Lua in questo passo.
Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
REA e log in `build/evidence/5g10_292/`.

### 5G10.293 — Ammissione definitiva del singolo anello nel selettore

Lo stadio 6 entra a `0x4B384`. Per trattenere l'anello controlla
sia il bit 15 della sorgente sia il bit 0 del byte a contesto+4.
Se entrambi sono impostati, la scrittura a `0x4B3DC` avanza
il cursore. Il JAL `0x4B3C0 → 0xEFA80` nel ramo positivo è
condizionato dallo stato a `0x111C7C`. Il suo delay slot
imposta la lunghezza a 24 byte. La scrittura al cursore viene
raggiunta anche quando il JAL è saltato.

Se manca uno dei due bit, il selettore decrementa la profondità
a `0x4B474` e copia i record successivi di 24 byte verso il
cursore tramite `0x4B4F8 → 0xF7650`. Il cursore rimane fermo
sul successivo anello da valutare. Quando viene scartato l'unico
anello, il selettore e il frame vengono spenti. Il percorso può
emettere CMD `0x39` in base allo stato dello slot. La fixture
di questa milestone usa slot senza quel flag.

PASS 24 casi dello scheduler originale con profondità 1–3,
tutte le posizioni e tutte le combinazioni dei due bit. I
record hanno lo stesso card ID, seriali e payload distinti.
Il test controlla i record sopravvissuti, gli argomenti di copia
e l'assenza di dispatch al resolver in questo tick. Catene
preallestite e import di copia modellato. Il punto candidato
per notificare un anello accettato è la scrittura comune al
cursore. L'integrazione Lua deve ancora provare un aggancio
che conservi il delay slot e la selezione nativa.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
REA e log in `build/evidence/5g10_293/`. PPSSPP non eseguito.

### 5G10.294 — Punto d'aggancio del selettore e isolamento G1

Il JAL dello scheduler `0x4E0B8 → 0x4AC60` (opcode
`0x0C012B18` prima del rilocamento, delay `0x00000000`)
raggiunge il selettore sia per l'accettazione sia per il rifiuto.
È un punto candidato per osservare lo stadio 6 con un normale
wrapper JAL e leggere il risultato una volta tornati dal
selettore. In questo tick il ramo a `0x4E0C0` porta
all'epilogo senza promuovere il pool pendente o eseguire
il frame. Tutte le 24 combinazioni della matrice di commit
verificano il passaggio per il JAL, il delay e quel ramo.

Il contratto candidato richiede stadio iniziale 6, cursore
valido, profondità invariata, cursore avanzato di uno e record
invariato. Il rifiuto è escluso dal decremento della profondità.
Si conserva il valore restituito dal selettore nativo.

Otto casi separati entrano nel G1 originale `0x49E40` con
un record attivo e uno pendente già presenti, mentre il
selettore è attivo. Il codice esistente `0x12` è usato come
sonda del broker e il callback è controllato. Un'accettazione
aggiunge un record in coda, un rifiuto conserva il conteggio.
In entrambi i casi restano invariati i record preesistenti,
il cursore e lo stadio. Questo prova l'isolamento all'ammissione,
mentre la consegna e il timing di una notifica Lua richiedono
ancora un test dedicato.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_native_attack_custom_admission_mips.py`.
REA e log in `build/evidence/5g10_294/`.

### 5G10.295 — `EVENT.CHAIN_LINK_ACCEPTED` collegato a Lua

Il wrapper del JAL rilocato a `0x4E0B8` chiama il
selettore originale una volta e ne conserva il ritorno.
Con stadio iniziale 6 e record valido, verifica profondità
invariata, cursore avanzato di uno, record invariato ed
entrambi i flag di ammissione. Il broker G1 consegna quindi
la notifica alle carte osservatrici. Gli anelli generati
dallo stesso trigger sono esclusi per impedire la ricorsione.

Lua espone `event.type="chain_link_accepted"`,
`event.player` e `event.card` quando ID e seriale del link
corrispondono a una carta scoperta sul terreno. I sorgenti
coperti, fuori campo o non più corrispondenti espongono
il solo giocatore. Il valore `event.native_code=0x25` è
un codice riservato dal plugin nella richiesta G1. Il
motore pubblica l'accettazione attraverso la transizione
del selettore. L'evento descrive la selezione dell'anello,
che può ancora essere negato o non risolto.

PASS verifica opcode e delay su PRX EU, controllo del
rilocamento e fallimento del singolo hook, test C/Lua con
stesso ID e seriali diversi, seriale non corrispondente,
rifiuto e soppressione della ricorsione. PASS 16 casi G1
originali con `0x25`, payload pubblico o solo giocatore,
coda preesistente e callback controllato. PASS regressioni
dello scheduler e osservatori, build PSP e staging dei cinque
Eroi. Non verificato il timing da selettore a risoluzione
della notifica nel gioco. PPSSPP non eseguito.

```sh
python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_5g10_67_reject_observe.py
python3 tests/test_native_spell_trap_activation_promotion_mips.py
python3 tests/test_native_attack_custom_admission_mips.py
make all
```

Log e nuova lettura REA locale in `build/evidence/5g10_295/`.

### 5G10.296 — `EVENT.CHAIN_LINK_NEGATED`

Il JAL del frame `0x4D200 → 0x49744` (`0x0C0125D1` prima
del rilocamento) usa `0x02202821` nel delay slot per passare
l'anello precedente in `a1`. Il frame conserva il ritorno
del dispatcher in `0x10CF88`. REA mostra due ordini diversi:
`0x79DC8` imposta i flag prima di `0xC4790`, mentre
`0x810C4` (Solemn Judgment) richiama `0xC4790` prima di
scriverli. Il wrapper osserva la transizione del bit 1 di
`runtime_flags` al ritorno dal dispatcher, preservando
il suo ritorno esatto e il delay slot.

Si richiedono due record adiacenti validi nella catena attiva
e lo stesso ID, sorgente e seriale nell'anello precedente
dopo la chiamata. Un bit già impostato non emette un'altra
notifica. Il payload fotografa prima della chiamata la
visibilità del soggetto. Lua riceve
`event.type="chain_link_negated"`, `event.player` e,
se verificata e scoperta, `event.card` dell'anello negato.
Il codice G1 `0x26` è assegnato dal plugin. Il contratto
copre la transizione dell'anello precedente durante questo
dispatch. La negazione di un tentativo di evocazione senza
anello e la distinzione legale fra negazione dell'attivazione
e dell'effetto restano aperte.

PASS 24 casi con frame e corpi dei resolver originali,
catene preallestite di profondità 1–3, entrambi i lati,
record già negati e assenza dell'anello precedente. Il
lookup di riga e gli import successivi sono controllati.
PASS 16 casi G1 con frame attivo e richieste preesistenti,
C/Lua scoped, isolamento multi-effetto e build PSP.
PPSSPP non eseguito.

```sh
python3 tests/test_native_resolver_frame_mips.py
python3 tests/test_native_attack_custom_admission_mips.py
python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_multi_effect_runtime.py
make all
```

Disassemblati REA e log in `build/evidence/5g10_296/`.

### 5G10.297 — `EVENT.CHAIN_LINK_RESOLUTION_ENDED`

Il wrapper del JAL `0x4D200` ora serve sia negazione sia
fine della risoluzione. Il motore conserva il ritorno in
`0x10CF88` a `0x4D20C` e avanza da 6 a 7 se è zero.
Lo stadio 5 può saltare direttamente a 7 a `0x4D1C4`,
senza attraversare il wrapper. Tre casi originali con
gate controllato verificano quel salto. Il fixture del
frame verifica anche ritorni nonzero e gate differito.

Il nuovo evento si applica a un anello corrente valido e
non negato che attraversa il dispatcher e ritorna zero,
con profondità e identità invariate. Per prevenire
ricorsione, gli anelli dei trigger di catena TF1 non
alimentano questo evento. Lua riceve
`event.type="chain_link_resolution_ended"`, il giocatore e
l'eventuale copia fisica scoperta, fotografata prima della
chiamata. Il codice G1 `0x27` è assegnato dal plugin.
Il ritorno zero rappresenta la fine del dispatch. Righe
senza callback e la corsia speciale per 6517 possono
produrre lo stesso esito, quindi il trigger non dimostra
che un effetto abbia modificato lo stato del gioco.

Il parser `on` usa ora il limite di 64 elementi legato
alla maschera, mantenendo i controlli di codice valido,
duplicati, buchi e chiavi estranee. Il vecchio limite di
29 bloccava il caricamento della fixture con 30 trigger.

PASS scoped C/Lua con rinvio, completamento, anello negato
e ricorsione, 16 casi G1 con risoluzione attiva, test del
frame, reject observe, multi-effetto, build PSP e staging.
Disassemblati REA e log riproducibili in
`build/evidence/5g10_297/`; stessi comandi di 5G10.296
più `python3 tests/test_5g10_67_reject_observe.py`.
PPSSPP non eseguito.

### 5G10.298 — Marcatura fisica della negazione di evocazione

Con `a1=NULL` Solemn Judgment entra in `0x81194` e
passa lato, slot e chiave del tentativo a `0xC4790`.
Il confronto a `0xC4804` protegge il JAL `0xC480C → 0xC4850`.
Per una copia corrispondente non già marcata, `0xC48D0`
chiama `0xC0B88` con argomenti lato, slot, 5, 1.
Il writer `0xD808C` imposta il bit 5 nella word a
record terreno+16 e viene accodato CMD `0x2A` prima
del CMD `0x43`. Copia sostitutiva e flag già impostato
saltano la scrittura e il CMD `0x2A`; CMD `0x43`
rimane nella coda. Sedici casi eseguono writer e
accodamento originali, con query ID e rimozione controllate.

Lo stadio 8 verifica il card ID nello slot a
`0x1E174` (Normal), `0x1ECC8` (Flip) e `0x1F8D4`
(Special nel sottoprocedimento `0x1F324`).
Diciotto casi originali confermano che lo slot occupato
avanza a 9 e accoda CMD `0x45`, con o senza il bit 5.
Lo slot vuoto termina l'azione senza quel comando.
Il bit osservato da solo quindi è insufficiente per
notificare un'evocazione effettivamente negata a Lua.
Rimane da seguire il consumer della rimozione mascherata
con i flag 10 fino alla transizione di stato. Un tentativo
di estendere la fixture è arrivato al ramo `0xD5E0C`,
fuori dal perimetro della fixture di movimento riusata.

Riproduzione: `python3 tests/test_native_summon_negation_target_mips.py`.
REA e log sotto `build/evidence/5g10_298/`. PPSSPP non eseguito.

### 5G10.299 — Rimozione della copia dopo una negazione

REA identifica `0xD5E0C` come consumer di CMD `0x2A`.
Il JAL `0xD5E38 → 0xD8044` applica il bit richiesto dal
pacchetto e il consumer chiude il comando a `0xD5E58`.
La rimozione è una corsia separata: `0xCA2A8 → 0xC9D80
→ 0xC9564` instrada la maschera di slot al movimento.

Quattro scenari eseguono resolver, writer, enqueue, FIFO
e movimento fino al Cimitero su entrambi i lati. Una
copia con seriale corrispondente riceve il flag del
tentativo. Con una sostituta dello stesso ID, il writer
salta la marcatura, ma il percorso di movimento porta
in Cimitero il seriale della sostituta. La fixture
controlla la selezione della maschera e gli import UI.
Il campo e l'array del Cimitero vengono mutati dal
consumer originale. Dopo il movimento, 12 riprese
allo stadio 8 terminano con slot vuoto per Normal,
Flip e Special.

La rimozione e lo slot vuoto da soli non provano che sia
stata negata proprio la copia del tentativo. Per il
trigger Lua resta da vincolare la marcatura verificata
alla stessa identità fino al commit della rimozione e
distinguere usi del bit fuori dal ramo di evocazione.

Riproduzione: `python3 tests/test_native_summon_negation_target_mips.py`.
Evidenze locali in `build/evidence/5g10_299/`.

### 5G10.300 — Provenienza nei pacchetti di rimozione

REA identifica `0xC9B2C → 0xCD700` come producer del
CMD `0x31` per il percorso verificato. Il delay slot
`0x304701FF` passa il seriale del record effettivamente
instradato. Nei quattro casi, la FIFO contiene il
CMD `0x43` con il seriale del tentativo, seguito dal
CMD `0x31` con il seriale corrente dello slot. Il CMD
`0x2A` precede entrambi solo quando la marcatura scrive
il flag sulla copia corrispondente.

Un controllo usa `0xCA2A8` direttamente da un contesto
senza payload di evocazione, con stessa maschera e stessa
copia fisica. Produce un CMD `0x31` identico byte per byte,
incluso il parametro `0x110E`. Quindi nessun campo di quel
pacchetto, preso da solo, dimostra la negazione di
un'evocazione. Il contrasto mantiene controllata la
selezione della maschera.

PASS quattro confronti FIFO, quattro movimenti con verifica
del seriale nel Cimitero e 12 esiti allo stadio 8.
La prossima verifica deve legare il contesto del tentativo
alla sequenza di comandi e al commit anche con altri comandi
in coda. Riproduzione:
`python3 tests/test_native_summon_negation_target_mips.py`.
REA e log in `build/evidence/5g10_300/`.

### 5G10.301 — Accettazione nella finestra di risposta

Il sottoscheduler `0x4E140`, richiamato durante il tentativo
di evocazione, ha un secondo JAL al selettore `0x4AC60`
a `0x4E230`. REA verifica opcode `0x0C012B18` e
delay nop a `0x4E234`. Il ramo `0x4E238` torna
all'epilogo senza entrare nel resolver o promuovere il
pool nello stesso tick. Il wrapper di
`EVENT.CHAIN_LINK_ACCEPTED` ora copre entrambi i
callsites. L'installazione del nuovo JAL è indipendente
da quella di `0x4E0B8`.

PASS 24 nuovi casi nello scheduler della finestra
(`0x10D0BD=3`) e 24 nel percorso generale, con gli stessi
controlli di rifiuto, profondità e cursore. La fixture C
verifica il secondo JAL rilocato e preserva un primo sito
con delay inatteso. Restano da legare il payload del
tentativo e la rimozione effettiva. La lettura REA ha
anche individuato due JAL diretti a `0x49744` fuori
dal frame coperto, a `0x2F84C` e `0x9BFEC`. Nel
secondo il delay slot rimpiazza il card ID del contesto
prima del dispatch. Questi percorsi richiedono un
contratto proprio.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_301/`.

### 5G10.302 — Promozione della risposta con payload di evocazione

Nella finestra di risposta originale `0x4E140`, il JAL
`0x4E204 → 0x4DF78` esegue una promozione filtrata. REA
mostra che `0xDBB0C` accetta gli ID 6712, 6450, 5399,
4861 e 4864. Il filtro usa il card ID della risposta.
A `0x4DFF0` vengono copiati tutti i 24 byte della
richiesta attiva. A `0x4E028` vengono compattate le
richieste pendenti, preservando ordine e contenuto.

La fixture MIPS verifica entrambi i lati, i tre codici
di tentativo, Solemn Judgment (4861) in ciascuna di tre
posizioni e una coda senza risposta ammessa. Il record
attivo conserva codice di evento, seriale del titolare
e payload del tentativo. Due richieste estranee restano
pendenti nelle prove positive. Il test predispone le
richieste e intercetta l'ingresso del selettore dopo la
promozione. La prova copre il trasporto del payload
fino alla catena attiva, mentre la correlazione col
commit della rimozione resta aperta. Corretto anche
l'ID di Solemn Judgment nella fixture del resolver.

PASS 24 casi. Riproduzione:
`python3 tests/test_native_summon_negation_target_mips.py`.
REA e log in `build/evidence/5g10_302/`. PPSSPP non eseguito.

### 5G10.303 — Dal record promosso al movimento nel Cimitero

La matrice MIPS parte da tre richieste pendenti. Dopo la
promozione filtrata, il record attivo viene eseguito tramite
`0x4E260 → 0x4BA48 → 0x4D200 → 0x49744`, con lookup
originale e resolver nativo di Solemn Judgment `0x810C4`.
REA di `0x81194` conferma la lettura del payload a
contesto+20. La fixture predispone il passaggio da selettore
a frame e congela il frame allo stadio 7 durante il drain.
La FIFO contiene anche un CMD `0x2A` estraneo e le due
richieste non promosse restano intatte.

Su entrambi i lati, per ciascuno dei codici 0x1F–0x21:
seriale corrispondente produce marcatura e arrivo della copia
in Cimitero, seriale sostitutivo produce movimento della
sostituta senza scrittura della marcatura, slot vuoto non
produce i comandi del resolver. Il record attivo mantiene
il payload durante l'esecuzione isolata della FIFO.
Il test non prova ancora che il loop duello reale esegua
il drain sempre prima del ritiro del frame. Per il trigger
Lua serve verificare quel vincolo o individuare un legame
per comando che sopravviva al ritiro del contesto.

PASS 24 scenari, inclusi 18 dispatch effettivi. Riproduzione:
`python3 tests/test_native_summon_negation_target_mips.py`.
Disassemblato e log in `build/evidence/5g10_303/`.

### 5G10.304 — FIFO prima dell'avanzamento del frame

L'entry del tick duello `0x483C4` legge la tabella di fase
`0x10AC9C`. Con indice 1 il callback è `0x4827C`.
Prima di invocarlo a `0x48444`, il tick chiama il pump
`0xCE07C` a `0x48418`. Un ritorno nonzero salta il
callback di fase. REA mostra che quel callback è il
percorso che raggiunge lo scheduler dell'azione a
`0x48320` oppure quello di catena a `0x48340`.

I 18 casi con risposta promossa nella matrice sostituiscono
il drain esterno con tick originali. Il primo tick è
trattenuto da trasporto busy. La fixture autorizza poi
l'avanzamento e intercetta il callback di fase solo dopo
che conteggio, fase FIFO e flag comando attivo sono a zero.
La catena mantiene profondità 1, stadio 7 e payload del
tentativo per l'intera sequenza, compreso il comando
estraneo. Il test esercita il percorso locale. Il callback
di fase dopo il drain e gli import di trasporto sono
controllati.

Il sito del Cimitero può quindi consultare il contesto
attivo in questo percorso. Resta da verificare quale
provenienza distingue un CMD `0x31` generico mentre
è in sospeso lo stesso tentativo. Il solo ordine del
loop non autorizza un trigger di negazione. Riproduzione:
`python3 tests/test_native_summon_negation_target_mips.py`.
REA e log in `build/evidence/5g10_304/`.

### 5G10.305 — `EVENT.MAIN_PHASE_END_EARLY`

REA conferma il JAL `0x3E634 → 0xA9E94`
(opcode non rilocato `0x0C02A7A5`, delay `0x00002821`).
Il ramo passa codice `0x03` e payload nativo zero
quando il campo fase `0x111C6C` vale 2 o 4. Lo stato
0 salta la pubblicazione. La scrittura a `0x3E654`
avanza il sottostadio dopo il ritorno del publisher.

L'hook facoltativo preserva il publisher originale e
accoda osservatori tramite G1. Lua riceve
`event.type="main_phase_end_early"`,
`event.native_code=3` ed `event.player`, il giocatore
di turno letto a `0x111C60`. Il destinatario nativo
del publisher è invece il lato opposto nei casi
verificati. Il payload custom è solo giocatore.
L'evento copre la pubblicazione iniziale; il percorso
di fine fase finale resta da collegare.

PASS fixture statica e C/Lua (codice o payload inatteso,
pubblicazione originale preservata), matrice nativa di
fase e otto nuovi casi G1, reject observe e build PSP.
Riproduzione:
`python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`make all`. REA e log sotto `build/evidence/5g10_305/`.
PPSSPP non eseguito.

### 5G10.306 — `EVENT.MAIN_PHASE_END_FINAL`

REA identifica il ramo `0x3E6BC` e il JAL
`0x3E79C → 0xA9E94` (opcode `0x0C02A7A5` prima
del rilocamento, delay `0x00002821`). Con fase 2 o 4,
il ramo cerca l'ID nativo 6484 fra i cinque slot del
giocatore. Una copia attiva può generare una richiesta
a `0x3E770 → 0x49E40`; se ammessa, quel tick esce
senza pubblicare `0x04`. Il publisher riceve `0x04`
e payload zero quando la scansione non trova una
richiesta ammessa. La fase 0 esce prima della scansione.

L'hook facoltativo è indipendente dal sito iniziale e
lascia intatti scansione, richiesta e publisher originali.
Lua riceve `event.type="main_phase_end_final"`,
`event.native_code=4` e `event.player`, il giocatore
di turno. Il payload custom non contiene una carta.

PASS 18 casi originali con entrambi i lati, tre valori
di fase e tre esiti della scansione, con disponibilità
del candidato e ritorno G1 controllati. PASS otto casi
di ammissione originali per il codice 4, fixture C/Lua
con eventi iniziale/finale consecutivi e payload errati,
regressioni e `make all`.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_306/`. PPSSPP non eseguito.

### 5G10.307 — `EVENT.DRAW_PHASE`

REA distingue la richiesta di pescata `0x3AFA0 → 0xBE2B8`
dal publisher `0x3AFC8 → 0xA9E94` (opcode non
rilocato `0x0C02A7A5`, delay `0x00002821`).
Il primo percorso chiama l'helper con lato, 1, 0 e
avanza il sottostadio. Il secondo pubblica codice
`0x01`, payload zero, azzera `0x10CE68` e avanza
nuovamente. Due prove MIPS sui frammenti originali
verificano la separazione, con helper di richiesta
controllato.

Il wrapper preserva la pubblicazione originale e
consegna attraverso G1 `event.type="draw_phase"`,
`event.native_code=1` ed `event.player` dal lato
di turno `0x111C60`. Il contratto copre questo punto
della fase, successivo alla richiesta nel percorso
analizzato. L'arrivo di una carta in mano è coperto
dal trigger distinto `EVENT.DRAW`.

PASS le prove native, otto casi G1 con payload solo
giocatore, scoped C/Lua con rifiuto del codice
`0x19` sul producer di fase, ingressi malformati,
regressione observe e build PSP. Riproduzione:
`python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_307/`. PPSSPP non eseguito.

### 5G10.308 — `EVENT.MONSTER_TURNED_DOWN`

Il codice `0x09` appartiene a più producer. Questa API
copre il cambio di faccia di un'istanza già sul terreno.
Nel CMD `0x34`, il wrapper a `0xCDC3C` verifica
l'istanza prima e dopo, più la transizione da scoperta
a coperta. Il normale evento di posizione continua a
dipendere dal cambiamento della word field+6.
Nel CMD `0x35`, REA mostra il toggle a `0xD1454` e
la convergenza dei due rami a `0xD14C8 → 0xD8044`,
con argomento 19 nel delay slot. Sei casi originali
verificano il parametro faccia e la state word
già aggiornata sia per copertura sia per scoperta.

Lua riceve `event.type="monster_turned_down"`,
`event.native_code=9` e `event.player`. Solo un
osservatore dello stesso lato può ricevere la carta
fisica. L'avversario riceve il solo lato. Gli hook
sono richiesti anche da una sottoscrizione esclusiva a
questo evento. La posa iniziale e le altre notifiche
con codice `0x09` restano da collegare a condizioni
di commit specifiche.

PASS fixture CMD34, CMD35 e publisher, 16 casi G1,
scoped C/Lua con entrambi i percorsi e build PSP.
Riproduzione: `python3 tests/test_native_position_event_mips.py`,
`python3 tests/test_native_reveal_event_mips.py`,
`python3 tests/test_native_g1_cover_bonus_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_308/`. PPSSPP non eseguito.

### 5G10.309 — `EVENT.MONSTER_SET`

La scelta del risultato a `0x20844` usa i tre bit del tipo
azione a `0x10D0BB`. Per tipo 1, il bit 5 dell'azione
distingue il risultato scoperto `0x06` da quello coperto
`0x09`. A `0x206F0` il publisher richiede uno slot
popolato. Il payload in stack+60 è costruito dal campo,
con chiave ai bit 0–8, lato al 9, slot ai bit 10–13.
Il JAL `0x211E8 → 0xA9E94` usa il delay `0x3284FFFF`
per passare il codice originale.

Il wrapper preserva tutti i codici del publisher e
notifica la posa per `0x09` su questo percorso, se il
record fisico esiste, il seriale coincide e la carta
risulta coperta. Per distinguerla dal cambio di faccia
di `MONSTER_TURNED_DOWN`, l'adattatore usa il codice
G1 `0x28` assegnato dal plugin. Lua riceve
`event.type="monster_set"` e `event.player`.
L'identità è disponibile solo allo stesso lato.

PASS quattro casi MIPS di costruzione del payload e
pubblicazione, 16 ammissioni G1, C/Lua scoped con
codice, seriale e stato faccia errati e build PSP.
Le prove MIPS usano uno slot predisposto e frammenti
del producer. L'intero flusso di posa in partita
non è stato eseguito. Riproduzione:
`python3 tests/test_native_unresolved_notification_routes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_309/`.

### 5G10.310 — Richieste native di battaglia `0x15`

La tabella a `0x10AB60` contiene `0x36A80`.
REA mostra che la routine costruisce header G1
`0x2A200000`, corrispondente al codice `0x15`.
Allo stadio 0 di `0x111CA0`, `0x36BAC` accoda
l'istanza dal record del secondo lato quando l'ID è
6000 e la word `0x10C5C4` è nonzero. La testa
contiene lato e slot, a1 è il seriale dal record
di battaglia e il delay slot azzera a2. Lo stadio
avanza anche quando non viene accodata alcuna richiesta.

Allo stadio 1, `0x36D30` può accodare l'altro
combattente. Per l'ID 6246 la word record opposto+44
deve essere zero. Le prove mostrano quindi che lo
stesso codice può riferirsi a entrambi i combattenti.
Un unico soggetto dedotto dal nome storico del codice
produrrebbe un'associazione errata in almeno uno
dei due rami.

PASS 20 casi MIPS con due lati, due slot e seriali,
ID positivo e negativo e gate opposti. I record di
battaglia e gli import sono controllati. Restano da
verificare l'ingresso della tabella nel loop di
battaglia e il confine comune per il broker Lua.
Riproduzione: `python3 tests/test_native_battle_trigger_codes_mips.py`.
REA e log in `build/evidence/5g10_310/`.

### 5G10.311 — `EVENT.BATTLE_REVEAL_REQUESTED`

I tre JAL di `0x36A80` verso `0x49E40` sono
`0x36BAC`, `0x36D30` e `0x36F6C`. Tutti
hanno opcode `0x0C012790` prima del rilocamento e
delay `0x00003021`. La prova MIPS del secondo stadio
verifica richieste consecutive per due copie dello
stesso ID con lato, slot e seriale distinti.

L'adattatore preserva ciascuna richiesta G1 nativa e il
ritorno originale. Se il gruppo, il codice `0x15`,
lo slot, il card ID e il seriale concordano, consegna
la notifica agli osservatori. Lua riceve
`event.type="battle_reveal_requested"`,
`event.player` e la carta se visibile al destinatario.
La semantica è emissione della richiesta nativa,
indipendente dall'esito di ammissione, e riguarda
le tre corsie osservate. La scoperta effettiva resta
coperta dal trigger distinto `MONSTER_REVEALED`.

PASS 20 casi del producer, 16 casi G1, C/Lua con
seriale non corrispondente e soggetto coperto,
installazione parziale e regressioni. Build PSP e
staging cinque Eroi passati. Riproduzione:
`python3 tests/test_native_battle_trigger_codes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`make all`. REA e log in `build/evidence/5g10_311/`.
PPSSPP non eseguito.

### 5G10.312 — `EVENT.FORCED_ACTIVATION_REQUESTED`

Nel ramo verificato, il tipo base 23 passa il gate
`0x658FC`. Il motore richiama `0xBD1CC` con lato,
slot e seriale e prepara un header Group 0 con codice
`0x22`. Il JAL `0x8BB20 → 0x4A418`
(opcode `0x0C012906`, delay `0x00822025`) passa
l'header e il seriale. `0x4A418` inoltra la richiesta
a `0x49BB0` con selettore 0 e payload 0. La fixture
esegue il producer e la copia originale nel pool
pendente con due lati e due coppie slot/seriale.

Il wrapper verifica header e identità fisica della
carta nella zona Magie/Trappole. Conserva la chiamata
originale e ne restituisce il valore. Lua riceve
`event.type="forced_activation_requested"`,
`event.native_code=0x22` e `event.player`.
L'identità resta privata all'altro lato finché la
sorgente è coperta. Questo contratto osserva la
richiesta al callsite verificato. La promozione e
l'esito della risoluzione sono fasi distinte.

PASS quattro copie originali nel pool, 16 casi G1
per osservatori, scoped C/Lua con seriale errato,
visibilità e ritorno originale, build PSP e staging.
Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_312/`. PPSSPP non eseguito.

### 5G10.313 — `EVENT.DIAMOND_DUDE_PROXY_REQUESTED`

REA segue `0x31D60 → 0x31880` dal ramo zona 14
preceduto dal controllo di record `0xDB044` per
ID 6660. `0x318B8 → 0x49E40` inoltra header
`0x464E0000 | lato<<31 | id`, seriale in a1 e
payload zero nel delay `0x00003021`. Il codice
è 0x23, il gruppo 2. L'ammissione positiva prosegue
con `0x318D4 → 0xC17DC`; il rifiuto lo salta.

Otto casi MIPS eseguono l'helper, il G1 originale,
il lookup e la condizione `0x6E4B0` della Magia
`0x1567`. Con una carta nel Deck la richiesta è
rifiutata. Con due la richiesta conserva gruppo,
zona, ID e seriale nel pool pendente. L'aggiornamento
successivo del record è controllato dalla fixture.

Il wrapper espone in Lua le richieste ammesse da
questo callsite. `event.type` vale
`"diamond_dude_proxy_requested"` e `event.player`
identifica il lato. `event.card` è assente. Il
contratto osserva la richiesta del proxy. Identità
fisica fuori campo e risoluzione del proxy restano
da verificare. `0x9BFD8` è un'altra corsia di
dispatch e resta fuori dal contratto.

PASS 8 casi native, 8 casi G1 per osservatori,
scoped C/Lua e build PSP. Riproduzione:
`python3 tests/test_native_unresolved_notification_routes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_313/`. PPSSPP non eseguito.

### 5G10.314 — Identità della Magia nel proxy

REA mostra il ramo parallelo di enumerazione
`0x31A10–0x31A50`: richiede zona 14, legge l'ID
dallo stato del giocatore e compone lo stesso
prefisso `0x464E`. Per il callsite `0x318B8`
la prova 5G10.313 conferma ID, lato, zona e
seriale separato nel record ammesso.

`DIAMOND_DUDE_PROXY_REQUESTED` ora espone
`event.card` se nel Cimitero del lato indicato
esiste un descrittore che corrisponde sia all'ID
sia al seriale. La scansione è limitata alla
capacità fisica dell'array. In assenza della
copia o con un conteggio corrotto, resta
`event.player` senza carta. L'identità identifica
la Magia del proxy, non il mostro che lo ha creato.
La risoluzione del proxy resta aperta.

PASS scoped C/Lua con due copie dello stesso ID,
ID sostitutivo, assenza e conteggio invalido.
PASS ammissione G1 con payload dettagliato e
solo lato, contingente nativo e build. Riproduzione:
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`python3 tests/test_native_unresolved_notification_routes_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`.
REA e log in `build/evidence/5g10_314/`.
PPSSPP non eseguito.

### 5G10.315 — Risoluzione del proxy attraverso il frame

REA mostra che `0x48DD0` instrada il gruppo 2 con
codice `0x23` nel registry primario. Otto casi MIPS
seguono il record originale dalla richiesta `0x31880`
alla promozione `0x4DE54`, poi dal frame allo stadio 6
al resolver `0x79EA0` della Magia `0x1567`.
La fixture predispone l'ingresso dello stadio 6 dopo la
promozione, senza attraversare il selettore. Il record
conserva ID, gruppo, zona, seriale e payload. In entrambi
i lati una mano vuota chiede due carte a `0xBEBFC`.
Con due carte in mano il resolver non chiama quell'helper.
Il test controlla l'helper di pescata e osserva lo stadio
7 in entrambi i casi.

Il broker usa ora la stessa verifica del descrittore
nel Cimitero per gli eventi di catena quando il record
è gruppo 2, codice `0x23`, zona 14. Lua può quindi
ricevere l'identità della Magia verificata anche con
`CHAIN_LINK_RESOLUTION_ENDED`. Il contratto continua
a segnalare il termine del dispatch. Una richiesta
di pescata non dimostra la consegna delle carte.

PASS fixture native, frame, scoped C/Lua e `make all`.
Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_315/`. PPSSPP non eseguito.

### 5G10.316 — `EVENT.CONTROL_CHANGED`

REA conferma il JAL `0xCDCCC → 0xD05EC` per
CMD `0x3D` (opcode `0x0C03417B`, delay NOP).
Il consumer copia il record nella nuova posizione
a `0xD087C`, azzera la sorgente a `0xD0898` e
avanza da fase 1 a 2 a `0xD09A4`. La matrice
MIPS ora esegue la fase 1 fino al ritorno. Gli
import UI e l'aggiornamento delle relazioni sono
controllati.

Il wrapper richiede sorgente popolata e destinazione
vuota su lati opposti, verifica lo svuotamento e
confronta il seriale e il card ID a destinazione
dopo il ritorno. Lua riceve `event.type="control_changed"`,
`event.player`, `event.previous_player` ed eventualmente
`event.card`. Per una carta coperta l'identità viene
inoltrata soltanto al nuovo lato. Il codice G1
`0x29` è assegnato dal plugin. Il contratto riguarda
i trasferimenti unidirezionali verificati fra slot
mostro. Scambio simultaneo e ritorno di controllo
richiedono la verifica dei rispettivi percorsi.

PASS 10 scenari nativi, 16 casi di ammissione G1,
C/Lua con due istanze dello stesso ID e prova di
mancata duplicazione, build PSP e staging.
Riproduzione: `python3 tests/test_native_control_transfer_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_316/`. PPSSPP non eseguito.

### 5G10.317 — Cambio di controllo per scambio simultaneo

Nel CMD `0x3E`, REA mostra che la fase 0 scambia i
descrittori con tre copie da 20 byte (`0xD0AE4`,
`0xD0B08`, `0xD0B18`). Poi toglie temporaneamente
gli ID dai due record, conservando i seriali. Salva
gli ID a `0x10D0C6` e `0x10D8D8`. La fase 2
ripristina gli ID a `0xD0E24` e `0xD0E4C` e
chiude il comando a `0xD0E54`.

Il wrapper facoltativo al dispatcher `0xCDCDC`
produce due notifiche `CONTROL_CHANGED` quando
il consumer chiude la fase 2 e ciascun record
ripristinato corrisponde all'ID e al seriale
attesi. Riutilizza `event.player`,
`event.previous_player` e le regole di visibilità
del trasferimento unidirezionale. Nessuna notifica
durante lo scambio temporaneo o al successivo tick.

PASS 50 coppie native di slot e dieci negativi
a slot vuoto. La fixture esegue le fasi originali
0 e 2, predisponendo l'ingresso della fase 2.
PASS scoped C/Lua con due copie dello stesso ID
e due notifiche, regressione trasferimento e build.
Riproduzione: `python3 tests/test_native_control_exchange_mips.py`,
`python3 tests/test_native_control_transfer_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_317/`.
PPSSPP non eseguito.

### 5G10.318 — Ritorno del controllo attraverso CMD `0x3D`

REA segue la scansione dei due lati e dei cinque slot
a `0xBD0D0–0xBD13C`. Il JAL a `0xBD114` entra in
`0xC0C38` con lato e slot. Il ramo confronta il lato
corrente con quello restituito da `0xE74F4` e ricava
lo slot di destinazione tramite `0xE2CCC`. Quando
il ritorno è possibile, `0xC0D80 → 0xC2E68`
inoltra i due slot impacchettati allo stesso producer
CMD `0x3D` già coperto da `CONTROL_CHANGED`.
Il caso senza spazio e quello al limite del contatore
deviano a `0xCA12C`.

Dieci casi MIPS su entrambi i lati esercitano trasferimento,
blocco, lato invariato, assenza di spazio e limite del
contatore. Il caso positivo passa al consumer originale
e verifica ID e seriale nella destinazione opposta,
sorgente vuota e transizione 1→2. Le query di controllo
e disponibilità e l'ingresso della fase del consumer
sono predisposti. La matrice verifica la route del
ritorno e il riuso del trigger esistente, senza attribuire
il trasferimento a una specifica scadenza o al proprietario
stampato della carta.

Riproduzione: `python3 tests/test_native_control_transfer_mips.py`.
REA, regressioni e build in `build/evidence/5g10_318/`.
PPSSPP non eseguito.

### 5G10.319 — `EVENT.DECK_MILLED`

REA segue il dispatcher `0xCDE5C → 0xD4FFC` per
CMD `0x56`. Il consumer legge il descrittore in cima
al Deck, rimuove la sorgente a `0xD5470` e inoltra
il descrittore a `0xD54A4 → 0xE07F8`. Con destinazione
14 il percorso converge sul JAL di append al Cimitero
`0xE0878 → 0xE8EFC` già coperto da
`SENT_TO_GRAVEYARD`.

Il wrapper condiviso emette anche `DECK_MILLED`
se CMD `0x56` è attivo, il conteggio del Cimitero
cresce di uno e il record aggiunto conserva ID e
seriale. Il codice G1 `0x2A` è assegnato dal plugin.
Lua riceve `event.type="deck_milled"`, `event.card`
ed `event.player` del Cimitero di destinazione.
Si emette un evento per copia inserita. Un append
soppresso o un cambio di destinazione fuori dal
Cimitero non attraversa il commit richiesto.
Una normale rimozione CMD `0x31` continua a
consegnare solo l'evento generico.

PASS otto casi MIPS del frammento di append, otto
ammissioni G1, scoped C/Lua, regressioni append e
build. I test MIPS predispongono gli argomenti a
`0xD54A0`; il producer completo e le sostituzioni
native di destinazione non sono esercitati dalla
nuova matrice. Riproduzione:
`python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
REA e log in `build/evidence/5g10_319/`. PPSSPP non eseguito.

### 5G10.320 — Destinazioni effettive di CMD `0x56`

REA e dodici casi MIPS percorrono la fase 2 originale
di `0xD4FFC`. Il flag 1 seleziona il bando, il flag 2
consulta `0xFC150` e i flag 4/8 interrogano il bit
più basso della chiave del descrittore. La fixture
predispone questi flag, controlla il risultato di
classificazione e simula busy al primo tick.
Il busy lascia Deck e destinazioni intatti. Alla
ripresa, il consumer rimuove una carta e conserva
il seriale nel solo array di destinazione.

Il commit Cimitero attraversa `0xE0878`, condiviso da
`DECK_MILLED` e `SENT_TO_GRAVEYARD`. Il bando
attraversa `0xE088C`, già collegato a `CARD_BANISHED`.
Le due JAL sono mutuamente esclusive nella matrice.
I test partono dal pacchetto attivo in fase 2.
L'attivazione autonoma di un effetto di sostituzione
e il suo producer restano fuori da questa prova.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.
REA e log in `build/evidence/5g10_320/`. Build PSP
passata. PPSSPP non eseguito.

### 5G10.322 — Due dispatch diretti fuori dal selettore

REA locale conferma `0x0C0125D1` in `0x2F84C` e
`0x9BFEC`. Le due chiamate a `0x49744` hanno contratti
diversi dal frame di catena a `0x4D200`.

| Sito | Dati al dispatch | Commit e controesempio |
|---|---|---|
| `0x2F84C` | `a0=0x10CCE0+24*cursor`, `a1` è il record precedente o zero. Delay `0xAC44CE6C` salva il record corrente in `0x10CE6C`. | Stadi 0 e 1 invocano il dispatcher. Zero avanza allo stadio 2, un ritorno nonzero lascia lo stadio a 1. Lo stadio 2 invia la notifica nativa `0x19` tramite `0xEFA80`, senza dispatch. |
| `0x9BFEC` | Delay `0xA4820000` copia nel contesto `a0` il primo halfword di `a1`. | `0x9BFF8` ripristina l'ID fisso 6206 senza modificare il resto del record. Il dispatcher vede l'ID sostituito anche quando restituisce 127. L'ID letto durante la chiamata identifica la routine copiata e da solo non dimostra una nuova attivazione fisica. |

PASS 16 scenari con istruzioni originali dei caller e risposte
controllate agli endpoint `0x49744` e `0xEFA80`. La fixture verifica
i dati che arrivano al dispatch e la transizione locale. Producer
dell'ammissione, carta fisica e destinazione della notifica
`0x19` richiedono prove distinte prima di pubblicare un evento Lua.
PASS anche 158 scenari di regressione del selettore e del frame.

L'inventario dei JAL diretti trova `0x2F9BC` come unica
chiamata diretta a `0x2F7B8`. REA conferma il gate sul bit 6
del byte `0x10C9D1`. Il parent svuota quel bit solo dopo
il ritorno nonzero del sottopercorso, che avviene dopo
la pubblicazione dello stadio 2. Per `0x9BFD8` non ci
sono JAL diretti nel censimento. Il collegamento tramite
registry va verificato separatamente.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`
e `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Evidenze REA e log in `build/evidence/5g10_322/`.

### 5G10.323 — Registry e filtro della copia di un effetto Magia

La riga nativa da 24 byte a `0x103BE4` contiene
`{6206, 0x9BFD8, 0x592B0, 0x73240, 0x61934, 0xA9214}`.
Il riferimento in `row+4` collega il dispatch indiretto al
wrapper `0x9BFD8` della milestone precedente.

REA distingue tre sostituzioni temporanee dello stesso ID:
`0x592C4 → 0x48F1C` usa il record precedente (`a0-24`),
`0xA9228 → 0x496C4` usa il record passato in `a1` e
`0x9BFEC → 0x49744` lo usa in risoluzione. Tutti scrivono
l'ID nel delay slot (`0xA4820000`) e ripristinano 6206
prima del ritorno, senza alterare l'altra metà della word.

`0x73240` richiede un record non nullo, slot inferiore a 11,
bit 4–5 del byte `source+3` a zero, stesso lato, categoria
22 da `0xFC0F0` e sottotipo zero da `0xFC108`. Passa
l'identità del titolare (lato e seriale di `context+4`) a
`0x675F0` e ritorna 2 soltanto se passano sia questo controllo
sia `0x67844`. Dentro `0x67844`, il ramo `0x67860` sul
codice raw `0x23` ritorna 1 senza consultare `0x5BAB8` o
`0x675CC`. Il bypass vale nel controllo interno e lascia
in vigore i controlli esterni di `0x73240`.

PASS 28 nuovi casi host MIPS, inclusi record nullo, lato
opposto, slot fuori campo, categoria e sottotipo errati,
controlli interni respinti e ID ripristinato con entrambi i
ritorni. La fixture esegue i wrapper e i due rami di
`0x67844`, con classificatori e chiamate terminali controllati.
Resta da verificare il commit a monte e la provenienza fisica
del record passato in `a1` prima di aggiungere un trigger Lua.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.
Output REA e log in `build/evidence/5g10_323/`.

### 5G10.324 — Il producer inoltra il record della Magia copiata

REA e la fixture MIPS collegano `0x4A16C → 0x49520 →
0x48D74 → row+0x0C → 0x73240`. Il producer costruisce
un record da 24 byte sullo stack per il titolare e passa
in `a1` il puntatore ricevuto originariamente in `a2`.
Il sito `0x4A2AC` pesca il codice da `0x10CFB8+i`
e il payload da `0x10CFD8+4*i`. Il delay slot
`0xAFA2003C` salva il payload a fine record. Il sito
`0x4A374` copre l'assenza di notifiche.

Nel gruppo 0, il record precedente dello stesso lato
passa la fattibilità e arriva al confine di enqueue
`0x49BB0`. Un record assente o del lato opposto viene
respinto. Il gruppo 2 passa dal callback di 6206 solo
con codice `0x23` nella matrice. Senza la notifica,
il producer trasmette il gruppo 2 con codice zero:
il callback di copia non viene chiamato e si osserva
comunque una richiesta al confine di enqueue. Con
`0x23` pendente, arriva alla riga primaria e rispetta
il filtro sul lato. La fattibilità ripristina sempre
il precedente contesto globale `0x10CE6C`. Il valore
2 del callback ammette senza ricorrere all'enumerazione
ordinaria di slot e giocatori.

PASS 26 nuovi scenari con lookup, fattibilità e
costruzione originali. Il test controlla l'ingresso
di `0x49BB0` senza eseguire l'enqueue. Il producer
inoltra un record fornito dal caller: resta da
collegarlo a un'accettazione di attivazione fisica
e alla relativa durata nella coda Lua.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.
Output REA e log in `build/evidence/5g10_324/`.

### 5G10.325 — Origine del puntatore passato ai tre caller di copia

REA conferma i tre JAL con opcode `0x0C01285B`. I primi
due distinguono un puntatore nullo e ripiegano sul percorso
senza sorgente `0x49ECC`. Il terzo usa il flag in ingresso
`a1` per scegliere la variante, dopo lo stadio iniziale.

| JAL | Origine del record e del contesto |
|---|---|
| `0x2FAF8` | `0x2FA48` salva il primo argomento in `s5`. `0x2FAEC` lo rimette in `a2`. Il record titolare deriva da ID e seriale in `0x111CB8` e `0x111CBC`, lato e slot calcolato. |
| `0x2FC24` | `0x2FBB4` salva il primo argomento in `s0`. `0x2FC00` lo rimette in `a2`. Il titolare usa lo slot speciale 14 e il gruppo 2. |
| `0x2FD70` | `0x2FD2C` seleziona il ramo in base al flag in `a1`. Il ramo conserva il puntatore in `a2` fino al JAL e legge lo slot del titolare da `0x111CE8`. |

Nel selettore `0x4A800`, il delay a `0x4A824` conserva
l'argomento iniziale in `s1`. Il percorso di stadio 31
lo consegna a uno dei tre caller, a `0x4ABFC`, `0x4AC08`
o `0x4ABE4`. I parent esaminati a `0x48BE0–0x48CBC` e
`0xAB17C–0xAB1BC` passano zero nei siti corrispondenti.
Questi percorsi possono quindi generare richieste per
il titolare senza una Magia sorgente collegata.

PASS 16 nuovi scenari MIPS, entrambi i lati, con e senza
sorgente nei tre caller e nel ramo di selettore per slot 5.
Gli endpoint di enqueue sono controllati. Il test verifica
il puntatore invariato e distingue ID/seriale del titolare
dall'ID nel record sorgente. I due rami speciali del
selettore sono coperti dalla lettura REA. Rimane da legare
l'argomento iniziale di `0x4A800` al record effettivamente
accettato e alla sua identità fisica prima di esporlo a Lua.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.
Output REA e log in `build/evidence/5g10_325/`.

### 5G10.326 — Sorgente dalla coda attiva del selettore

REA conferma i due JAL `0x4B918` e `0x4B988`
(opcode `0x0C012A00`) verso `0x4A800`. Entrambi passano
`s0` in `a0`. `0x4ACF4` ricava `s0` dalla profondità
`0x10CE60`: `0x10CCE0 + 24*(depth-1)`. Il cursore
`0x10CE64` forma separatamente `s1` e `s2`. Il sorgente
è quindi la coda della catena attiva anche quando il
cursore è fermo sul primo record.

La tabella `0x109D50` porta lo stadio 12 a `0x4B908`
e lo stadio 14 a `0x4B980`. Il delay `0x00432823`
di `0x4B918` passa il lato opposto alla sorgente.
Il delay `0x30450001` di `0x4B988` passa il suo stesso
lato. Lo stadio 13 prepara i contatori e raggiunge il
secondo sito per caduta.

PASS 12 casi MIPS sul selettore originale a profondità
1–3, entrambi i lati e stadi 12/14. I record hanno lo
stesso ID e seriali distinti. La fixture controlla
l'identità ricevuta da `0x4A800` e che coda e cursore
restino invariati quando l'helper controllato ritorna
zero. Questa prova parte da una catena già popolata.
Resta da verificare che l'anello in coda sia quello
accettato, il suo tipo effettivo e il legame con il
seriale fisico quando lo slot viene sostituito.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.
Output REA e log in `build/evidence/5g10_326/`.

### 5G10.327 — Persistenza dell'anello ammesso come sorgente

REA conferma i due controlli dello stadio 6. Il ramo
`0x4B390` verifica il bit 7 di `record+3` e
`0x4B3A0` verifica il bit 0 di `record+4`. Quando
entrambi passano, `0x4B3DC` avanza il cursore senza
modificare il record.

La nuova prova MIPS esegue prima lo stadio 6 originale
sull'ultimo anello e poi lo stadio 14 sulla stessa coda.
I due anelli hanno lo stesso ID, lati opposti e seriali
258 e 511. Quando l'ultimo viene ammesso, il puntatore
inoltrato a `0x4A800` conserva esattamente il record con
seriale 511. Quando viene respinto, il selettore riduce
la profondità e lo stadio 14 inoltra il sopravvissuto
con seriale 258. Il record respinto resta fuori dal
calcolo anche se la sua memoria non è stata azzerata.

PASS quattro scenari su entrambi i lati. La fixture
imposta lo stadio 14 dopo il commit e cattura la chiamata
all'helper. Restano da verificare la transizione naturale
attraverso gli stadi intermedi e la corrispondenza con
la copia effettiva sul terreno. Riproduzione:
`python3 tests/test_native_direct_resolution_routes_mips.py`.
Evidenze REA e log in `build/evidence/5g10_327/`.

### 5G10.328 — Soppressione delle notifiche di catena ricorsive

REA a `0x4B384–0x4B464` conferma che l'ammissione
controlla i bit di preparazione del record. La competenza
del filtro antiricorsione è nel wrapper del plugin.
Il wrapper di accettazione escludeva soltanto `0x25` e
quello di negazione accettava come bersaglio anche un
record creato da una notifica Lua di catena. Il wrapper
di risoluzione già escludeva tutti e tre i codici.

Applicato lo stesso predicato ai tre punti di pubblicazione
per `0x25`, `0x26` e `0x27`. Il selettore e il resolver
originali vengono chiamati anche sui record esclusi.
I test host controllano zero nuove richieste per ciascun
codice durante accettazione e negazione e verificano
che il resolver applichi ancora il flag originale.
Gli anelli ordinari continuano a pubblicare gli eventi.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_328/`.

### 5G10.329 — Categoria della carta nell'accettazione di catena

REA verifica il getter nativo `0xFC0F0` nei JAL a
`0x4AEA8` e `0x4AF80` (`0x0C03F03C`), con i confronti
22 e 23 rispettivamente a `0x4AEB0` e `0x4AF88`.
Il broker usa i predicati esistenti sul thread del duello
durante la cattura dello snapshot. La VM riceve uno scalare.

Con `on={EVENT.CHAIN_LINK_ACCEPTED}`, il filtro
`event.card_category == "spell"` seleziona anelli con
sorgente identificata come Magia. Il valore `"trap"`
seleziona Trappole. Il campo è nil per altre categorie
e quando è noto soltanto il giocatore. Si applicano
gli stessi controlli di visibilità e identità di
`event.card`. Il campo descrive la categoria della carta
associata all'anello accettato. L'attivazione della
carta e l'attivazione di un suo effetto richiedono
ancora una distinzione a monte.

La prova C/Lua verifica entrambi i valori, una sorgente
mostro, una chiave fisica non corrispondente e una Trappola
coperta. I predicati sono simulati nella fixture host.
Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_329/`.

### 5G10.330 — Conferma sul terreno e scelta del gruppo

REA a `0x2FA20–0x2FB98` conferma che il titolare
deriva dal lato in `0x111CDC`, dallo slot calcolato
dalla somma `0x111CE0 + 0x111CE4` e dai campi ID
e seriale a `0x111CB8` e `0x111CBC`.

`0x2FA90` distingue lo stato nativo a `field+8`.
Stato zero invia il comando `0x35` tramite
`0x2FAA0 → 0xC2454`, seleziona gruppo 0 e scrive
temporaneamente 1 in `field+8` prima del matcher.
Gli stati 1 e 2 nella fixture saltano il comando
e selezionano gruppo 3. Il ramo con record sorgente
chiama `0x4A16C`. Il ramo senza sorgente chiama
`0x49ECC`. Entrambi ripristinano lo stato originale
dopo il matcher e azzerano `0x111CC8`.

PASS 12 scenari MIPS per entrambi i lati, tre stati
e sorgente presente o assente. Lo stato temporaneo
e il gruppo sono verificati all'ingresso del matcher
controllato. Il comando `0x35` precede la decisione
di ammissione e compare anche con una sorgente
collegata. Una verifica di campo durante il matcher
deve quindi tenere conto della scrittura provvisoria.
Resta da correlare il percorso di conferma con
l'ammissione del suo specifico record.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.
Output REA e log in `build/evidence/5g10_330/`.

### 5G10.331 — Sostituzione della copia fra preparazione e ammissione

REA conferma il commit del marcatore a `0x4B0D8` prima
dello stadio 6. Il test innesta una sostituzione nello
slot dopo promozione e preparazione, subito prima
dell'ammissione. Mantiene ID, lato e slot della carta
e modifica solamente il seriale nel descrittore di campo.

Nel percorso di Pot of Greed e Sakuretsu già ammesso,
il selettore completa gli stessi stadi e conserva il
seriale originario nell'anello. La verifica binaria
parte da una conferma con i prerequisiti controllati,
forza la sostituzione nel test e osserva il selettore.
Il confronto C/Lua dimostra che la notifica di
accettazione può conservare il lato quando lo slot
contiene una Trappola diversa dello stesso ID. In quel
caso il filtro sulla categoria della carta non scatta.

PASS 10 scenari MIPS della matrice aggiuntiva, di cui
quattro esercitano la sostituzione dopo ammissione
iniziale e sei coprono il rifiuto a monte. PASS caso
C/Lua con copia sostitutiva. Questo esclude una
correlazione basata solo sullo slot o sull'ID per
un futuro trigger di attivazione dedicato.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_331/`.

### 5G10.332 — Commit in coda della richiesta di Magia o Trappola

REA segue il ramo senza record sorgente da `0x2FB60`
a `0x49ECC`. Il matcher chiama `0x49520` a
`0x4A004` con notifica pendente e a `0x4A0CC` senza
notifiche. Il ramo ammesso raggiunge `0x49BB0` a
`0x4A0A0` o `0x4A14C` con argomento di coda zero.
`0x49CB4–0x49CCC` calcola `0x10C9E0 + 24*count`
dal contatore `0x10CE70`. `0x49DB0` salva il
payload e `0x49DDC` pubblica l'incremento dopo la
scrittura del record.

La fixture conferma una Magia o Trappola con un
record omonimo già presente in coda, con slot e
seriale diversi. Su entrambi i lati, Pot of Greed
con due carte nel Deck e Sakuretsu con notifica
d'attacco pertinente appendono esattamente un
record, conservando byte per byte quello precedente.
I sei casi respinti lasciano invariato il contatore.
Il seriale, lo slot, il giocatore e il payload in
coda permettono di distinguere i record omonimi.
Il test copre il confine di richiesta ammessa,
prima della promozione e dell'accettazione in catena.

`0x49BE4` salta la normalizzazione quando il
seriale in ingresso è maggiore di 1. Per 0 o 1
`0x49BF8` consulta `0xDEDA4`; la regressione
separata mostra che il risultato dipende dalla
ricerca per ID e dalla preferenza di lato. La
correlazione del trigger dovrà verificare il
seriale del record aggiunto contro lo slot fisico.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_native_serial_normalization_mips.py`.
REA e log in `build/evidence/5g10_332/`.

### 5G10.333 — Richiesta Magia/Trappola ammessa esposta a Lua

`EVENT.SPELL_TRAP_REQUEST_ADMITTED` (codice G1 plugin
`0x2B`) osserva il ramo senza sorgente di `0x2FA20`.
Il wrapper opzionale sostituisce il JAL a `0x2FB60`
verso `0x49ECC`, preserva il delay `0x00642025`,
chiama il matcher una volta e restituisce il suo
risultato originario. L'installazione è indipendente.

Il broker confronta il contatore prima e dopo il
matcher. Richiede un solo record aggiunto, gruppo 0,
slot 5–10, ID e lato corrispondenti e seriale del
record uguale al seriale fisico. Verifica la categoria
Magia/Trappola attraverso i predicati nativi. Il
seriale esplicito maggiore di 1 deve corrispondere
anche all'ingresso. Per 0 o 1 la verifica usa il
seriale normalizzato del record, sempre confrontato
con la copia nello slot.

Lua riceve `event.type="spell_trap_request_admitted"`
e `event.player`. `event.card` è disponibile agli
osservatori dello stesso lato. Il lato opposto riceve
solo il giocatore perché il matcher opera durante la
visibilità provvisoria. Il contratto è un'ammissione
nella coda pendente. Accettazione in catena e
risoluzione hanno eventi distinti. Il ramo con
sorgente associata e gli altri producer restano aperti.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`python3 tests/test_native_spell_trap_activation_promotion_mips.py` e
`python3 tests/test_native_attack_custom_admission_mips.py`.
Evidenze REA e log in `build/evidence/5g10_333/`.

### 5G10.334 — Ammissione con sorgente collegata nella catena attiva

REA conferma che `0x4A16C` usa la modalità 1 di
`0x49BB0`. Il JAL `0x4A348` segue la fattibilità
con notifica e `0x4A3F4` copre il ramo senza
notifica. In questa modalità `0x49DC8` incrementa
la profondità della catena attiva anziché il
contatore pendente. I test MIPS eseguono il
matcher originale con un record omonimo già
attivo e verificano che append e rifiuto preservino
il record sorgente, il cursore e la coda pendente.

L'hook aggiuntivo a `0x2FAF8 → 0x4A16C` conserva
il delay `0x00642025` e chiama il matcher una volta.
Osserva solo il gruppo 0 con sorgente coincidente
con l'ultima voce prima della chiamata e crescita
esatta di una voce. La nuova voce passa gli stessi
controlli di categoria, ID, lato, slot e seriale
della 5G10.333. La notifica usa lo stesso
`EVENT.SPELL_TRAP_REQUEST_ADMITTED` e mantiene
la riservatezza per lato. L'append avviene prima
dell'accettazione definitiva del nuovo anello.
Gli altri siti che chiamano `0x4A16C` restano aperti.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_334/`.

### 5G10.335 — Due ingressi aggiuntivi nel percorso a stadi

REA individua a `0x2FD70` il JAL `0x0C01285B`
verso `0x4A16C` e a `0x2FDB8` il JAL
`0x0C0127B3` verso `0x49ECC`. Entrambi hanno delay
`0x00642025`. `0x2FCB8` prende questi rami
dopo gli stadi iniziali, con `a0` nonzero.
Il flag in `a1` seleziona la variante collegata,
che conserva il record in `a2`.

L'evento `SPELL_TRAP_REQUEST_ADMITTED` ora osserva
anche questi siti. Entrambi riusano i controlli
di append e copia fisica della 5G10.333–334,
con installazione indipendente. L'altro ingresso
`0x2FC24` costruisce lo slot speciale 14 e gruppo
2. La sua semantica resta da verificare separatamente.

PASS 20 nuovi casi MIPS nello stadio 2 predisposto,
dieci per variante. Otto conferme aggiungono
esattamente una voce nella destinazione attesa
e dodici rifiuti preservano lo stato precedente.
La variante collegata preserva il record sorgente
e il cursore. La variante senza sorgente preserva
il prefisso pendente e non entra nella catena attiva.
Il test C dell'installer verifica che un delay
inatteso a `0x2FDB8` lasci installabile `0x2FD70`.

Comandi: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_335/`.

### 5G10.336 — Provenienza dalla mano nel ramo di gruppo 2

REA collega il selettore `0x4ABE8 → 0xFC150` al ramo
mostro `0x4ABF8 → 0x2FB98` quando `0x111CE0=11`.
`0x314B8` setta `0x111CE0` e consulta tre volte
`0xD761C` per salvare ID e seriale in `0x111CB8`
e `0x111CBC`. Il selettore di descrittori usa
`playerState+0x120+4*index` con posizione 11
(`0xD7724`) e `playerState+0x710+4*index`
con posizione 14 (`0xD76D4`). Nel percorso
testato `0x2FC24` e `0x2FC5C` codificano
comunque posizione 14 e gruppo 2 nella richiesta.

PASS otto casi originali a partire dalla conferma
della selezione predisposta su posizione 11, con una
copia omonima a pari indice nel Cimitero. Il
selettore in stadio 31 invoca il matcher collegato
o quello senza sorgente. La riga `0x1078A4` per
4054 consente l'append e il record conserva il
seriale della mano. La riga `0x1078BC` per 4064
rifiuta i casi di prova tramite `0x67AC0` con
record collegato o turno del lato titolare. Il
test esegue il lookup originale e controlla il
classificatore `0xFC150` e il callback `0xBA284`.
Le quattro richieste ammesse non alterano le
copie predisposte in mano e Cimitero.

La posizione codificata nell'anello da sola
non permette di ricostruire la provenienza.
Per esporre un evento di attivazione dalla mano
serve verificare la selezione originaria e
l'identità privata al commit. Questo ramo resta
distinto dalla Magia/Trappola sul terreno e dal
proxy Diamond Dude.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Evidenze REA e log in `build/evidence/5g10_336/`.

### 5G10.337 — Richiesta di effetto dalla mano ammessa

`EVENT.HAND_EFFECT_REQUEST_ADMITTED` usa il codice
plugin G1 `0x2C`. REA verifica i JAL a `0x2FC5C`
e `0x2FC24` verso i matcher `0x49ECC` e `0x4A16C`.
Entrambi preservano il delay `0x00832025`. Gli hook
sono indipendenti e riusano le verifiche di commit
pendente o attivo della 5G10.333–335.

La posizione di selezione deve essere 11. Il wrapper
controlla lato, indice, categoria mostro, ID e
seriale del descrittore nella mano prima e dopo
il matcher. Il record aggiunto deve corrispondere
per gruppo 2, slot codificato 14, lato, ID e seriale.
Il codice raw `0x23` resta escluso. Sul ramo
collegato, la sorgente deve essere l'ultimo
record della catena originaria.

La notifica espone `event.type="hand_effect_request_admitted"`
e `event.player` a entrambi i lati. Non esporta la
carta dalla mano. Questo evento copre l'ammissione
nei due matcher, prima dell'accettazione in catena.
Gli altri producer e le attivazioni da altre zone
richiedono verifiche proprie.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`python3 tests/test_native_spell_trap_activation_promotion_mips.py` e
`python3 tests/test_native_attack_custom_admission_mips.py`.
Evidenze REA e log in `build/evidence/5g10_337/`.

### 5G10.338 — Risposte aggiunte direttamente dal selettore

Il censimento di `0x49BB0` separa i matcher già
agganciati da tre append nello stadio 11:
`0x4B768`, `0x4B814` e `0x4B8B0`. REA mostra
che tutti e tre costruiscono ID 6001 e gruppo 1.
Il primo scandisce gli slot mostro dei due lati
e richiede stato nonzero a `slot+8` e bit 1 a
zero a `slot+16`. Gli altri due leggono i
descrittori salvati `0x10C664` e `0x10C678`
e i rispettivi lati e slot. Il quarto argomento
dell'append è l'ordinale delle nuove risposte.

PASS otto matrici MIPS sullo stadio 11, con il
gate originale `0x4A524` e un record iniziale
6092 gruppo 2 codice `0x19`. La fixture controlla
i predicati foglia di categoria, query ID e
`0x65AE0`. Con ammissione positiva si aggiungono
quattro risposte, oppure due se è impostato il
bit di blocco sulle copie sul terreno. Con
ammissione negata non si aggiungono record.
La coda pendente e il record iniziale restano
intatti. I due record da descrittore salvato
mantengono seriali distinti dalle copie sul
terreno.

Il sito separato `0xEFF1C` legge il formato
ricevuto da `0x10C6D2` e ricostruisce quattro
argomenti di `0x49BB0`. REA lo identifica come
consumer di un record già costruito. La prova
dello stadio 11 copre gli append locali. Resta
da verificare la provenienza dei descrittori
salvati e la semantica del record 6001 prima di
aggiungere una notifica Lua.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_338/`.

### 5G10.339 — Risoluzione delle posizioni virtuali di battaglia

REA a `0xD7728–0xD77A4` mostra che le posizioni
ordinarie sotto 11 ritornano il descrittore live.
Le posizioni esplicite 11–15 passano prima dal
selettore di zona. Nel ramo delle posizioni
virtuali oltre quel gruppo, `0xD7760` restituisce
`0x10C664` quando lato e posizione coincidono con
`0x10C5A0` e `0x10C5BC`. Il fallback a
`0xD7768` restituisce `0x10C678` anche in caso
di posizione diversa. Questo helper da solo non
valida l'identità del secondo partecipante.

Il percorso di battaglia `0x3714C–0x371E4`
sceglie le stesse copie salvate oppure i record
di campo, in base ai flag dei due partecipanti.
Il consumer di movimento `0xE0764` passa uno dei
due descrittori a `0xE0620`. Quest'ultimo invoca
`0xD8E90` e richiede l'azzeramento di 20 byte.
Il salvataggio/ripristino temporaneo copia
entrambi i descrittori a `0x8790` e `0x8FB8`.
Il writer iniziale resta da identificare.

PASS 10 lookup MIPS originali e due svuotamenti
indipendenti. La fixture controlla `0xD8E90` e
modella l'import di azzeramento, verificando che
il descrittore opposto resti intatto. La matrice
5G10.338 ora usa slot virtuali 17 e 18 per le
risposte dai descrittori salvati. Questo delimita
il contratto di identità prima di collegare la
risposta a Lua.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_339/`.

### 5G10.340 — Commit dei descrittori di battaglia

Il CMD `0x21` entra da `0xCDB0C → 0xCEF30`.
REA conferma che allo stadio 1 la JAL `0xCF194`
copia 20 byte dal record fisico a `0x10C664 + 20*ruolo`.
Lato e slot provengono dal pacchetto attivo.
`0xCF1E0` aggiorna il bit 5 del byte 2 preservando
ID e seriale. `0xCF1E4` svuota lo slot, `0xCF214`
libera il bit della maschera e `0xCF218` chiude il
comando. Gli stadi 0 e 2 non ripetono la copia.

PASS 12 casi MIPS per lato, ruolo e stadio, con import
controllati. Il descrittore dell'altro ruolo resta
intatto. Rimane da distinguere la rimozione temporanea
dall'uscita definitiva per il contratto Lua.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_340/`.

### 5G10.341 — Origine del comando che salva il descrittore

REA collega `0xD4388` alla pubblicazione del CMD `0x21`
a `0xD44E0` (JAL `0x0C03DD62`, delay `0x24040021`).
Il producer passa a `0xDEA14` la chiave del pacchetto.
Quando il risultato della query corrisponde al lato e
allo slot richiesti, `0xD4428` estrae il ruolo dai
16 bit alti. In assenza di corrispondenza, il percorso
per slot fisico verifica che lo slot sia occupato e
può emettere il comando con ruolo zero. Uno slot vuoto
viene rifiutato da questo ramo di ripiego. La sola
pubblicazione non basta quindi a provare che la carta
sia quella della chiave richiesta.

PASS otto casi MIPS su entrambi i lati con query
`0xDEA14` controllata e cattura degli argomenti del
publisher. Verificati ruolo, gate di occupazione e
stato del comando. Resta aperta la correlazione del
writer con i percorsi di restituzione e uscita
definitiva.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_341/`.

### 5G10.342 — Rimozione del descrittore di battaglia

REA verifica che `0xE0650` dirama le zone esplicite
11–15 separatamente. Per le posizioni virtuali studiate,
`0xE0744` verifica lato e posizione base dell'attaccante.
`0xE0764 → 0xE0620` rimuove il descrittore scelto,
mentre il ramo dello slot fisico attraversa `0xE0774`
e aggiorna la maschera del terreno.

PASS otto casi MIPS su entrambi i lati e ruoli, con
indice secondario zero o uno. Il consumer originale
svuota soltanto il descrittore selezionato e
preserva la maschera di occupazione del terreno.
La fixture controlla la pulizia ausiliaria a
`0xD8E90` e modella l'import di azzeramento. Il
consumer rimuove la copia dal buffer, senza stabilire
la destinazione. Quella va verificata nel caller.
Il candidato di copia a `0xCC06C/0xCC0C0` usa
invece temporanei sullo stack e record del terreno.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_342/`.

### 5G10.343 — Rientro sul terreno dal descrittore di battaglia

REA conferma che il CMD `0x2D` rimuove il record
sorgente a `0xCC730 → 0xE0650`, poi inserisce
sul terreno il descrittore conservato in `0x10D8D8`
a `0xCC760 → 0xE07F8`.

PASS quattro casi MIPS per lato e ruolo. La fixture
fornisce la posizione virtuale tramite `0xDEA14`,
accoda il pacchetto con `0xCD700` ed esegue il
dispatcher originale fino alla chiusura. Il busy
iniziale lascia entrambi i record intatti. Alla
ripresa, lo slot riceve il seriale del descrittore
virtuale e il descrittore opposto rimane intatto.
Questo prova che il buffer può precedere un rientro
sul terreno. Restano da verificare i producer del
rientro e i percorsi verso altre destinazioni.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`.
Evidenze REA e log in `build/evidence/5g10_343/`.

### 5G10.344 — Lookup originale del seriale prima del rientro

REA verifica che `0xDEA14` cerca nei due descrittori
di battaglia a partire da `0xDECF8`, dopo i percorsi
delle zone ordinarie. `0xDED14–0xDED34` ricostruisce
il seriale dai byte del descrittore. `0xDED44–0xDED68`
sceglie lato e posizione secondo il ruolo. Il ramo a
`0xDED88` restituisce `0xFFFF0000 | (pos<<8) | lato`.
`0xDED98` restituisce `0x1000` per la chiave assente.

La regressione 5G10.343 esegue ora il lookup originale,
anche all'interno del CMD `0x2D`. Su entrambi i lati e
ruoli verifica il descrittore virtuale, una chiave assente
e la precedenza dello slot live. I quattro trasferimenti
mantengono il seriale e svuotano solo il descrittore
selezionato. La fixture prepara il pacchetto di rientro
ed esegue il consumer una volta superata la condizione
busy controllata.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`.
Output REA e log in `build/evidence/5g10_344/`.

### 5G10.345 — Argomenti del producer del rientro

REA verifica `0xCBA1C` allo stadio 1. `0xCBC34`
attende l'operazione `0x16`. Dopo il busy, la
JAL `0x0C03DD62` a `0xCBC5C` pubblica il CMD
`0x2D` nel delay slot. Gli argomenti sono lato,
slot e `seriale | (opzioni<<16)`. Lo slot è
letto dal pacchetto a `0x10D0C2`; il producer
non esegue una ricerca automatica dello slot in
questo ramo. Le opzioni e il seriale risiedono
a `0x10D0C4` e `0x10D0C6`.

PASS quattro casi MIPS che eseguono questo ramo
prima del consumer già provato. Durante il busy
non viene pubblicato alcun comando. La fixture
cattura gli argomenti del publisher e li traduce
nel pacchetto locale prima di invocare il
dispatcher. Il trasporto intermedio resta fuori
dalla prova. Il consumer usa il lookup originale
e conserva il seriale del partecipante virtuale.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`.
Output REA e log in `build/evidence/5g10_345/`.

### 5G10.346 — Rientro dal buffer di battaglia esposto a Lua

`EVENT.BATTLE_PARTICIPANT_RETURNED` usa il codice G1
plugin `0x2D`. REA conferma a `0xCDBCC` il JAL
`0x0C03310A` verso `0xCC428`, con delay nop.
L'hook opzionale chiama il consumer una volta.

Il wrapper parte dal CMD attivo in fase 0, con
destinazione mostro libera e seriale esplicito
2–511. `0xDEA14` deve identificare una posizione
virtuale del ruolo corretto, sul lato di destinazione.
Il descrittore deve contenere lo stesso seriale.
Dopo il consumer, il wrapper richiede fase 1,
descrittore svuotato e ID/seriale corrispondenti
nello slot fisico. Un busy, una chiave diversa
o un movimento ordinario non generano l'evento.

Lua riceve `event.type="battle_participant_returned"`,
`event.player` e l'identità in `event.card` quando
visibile al lato osservatore. Il caso coperto è
il rientro sullo stesso lato mediante CMD `0x2D`.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`python3 tests/test_native_battle_descriptor_transfer_mips.py`
e `python3 tests/test_native_attack_custom_admission_mips.py`.
Output REA e log in `build/evidence/5g10_346/`.

### 5G10.347 — Intervallo completo dei seriali nel rientro

REA conferma che il confronto di `0xDED34` usa
il seriale completo, ricostruito dai nove bit nel
descrittore. La matrice del CMD `0x2D` esegue 12
trasferimenti originali con entrambi i ruoli e
seriali 0, 1, 258, 259, 510 e 511. Gli estremi
conservano ID e seriale fino allo slot fisico.

Il wrapper Lua accetta ora l'intervallo 0–511.
Per la chiave zero richiede comunque un ID
presente nel descrittore, perché il confronto
nativo può trovare la stessa chiave in un record
vuoto. I test C/Lua verificano anche che un record
vuoto, un busy e una copia sostitutiva non pubblichino.
Restano applicati i controlli di lato e ruolo.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_347/`.

### 5G10.348 — Dal buffer di battaglia al Cimitero

REA verifica `0xD2750 → 0xE0650` e
`0xD2784 → 0xE07F8` nel CMD `0x31`.
Il ramo Cimitero passa per la JAL già agganciata
a `0xE0878 → 0xE8EFC` per `SENT_TO_GRAVEYARD`.

PASS quattro casi MIPS con pacchetto predisposto,
entrambi i ruoli e lati. All'ingresso di `0xE8EFC`
il descrittore selezionato è vuoto e il conteggio
del Cimitero è invariato. Il consumer aggiunge
la copia con lo stesso seriale, preserva l'altro
ruolo e il prefisso del Cimitero. Questo percorso
riusa il confine di arrivo già coperto da Lua.
La prova non classifica la causa che ha prodotto
il pacchetto.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.
Output REA e log in `build/evidence/5g10_348/`.

### 5G10.349 — Traccia della stessa copia dal terreno alla destinazione

REA verifica a `0xCF194` la copia del descrittore e
a `0xCF1E4` l'azzeramento dello slot di partenza.
Le due fixture eseguono ora lo stadio 1 originale
del CMD `0x21` prima dei percorsi di destinazione.
Il record virtuale è prodotto dalle istruzioni
originali con gli import di copia controllati.

Il CMD `0x2D` restituisce il seriale a un altro slot
fisico in 12 casi. Il CMD `0x31` conserva il seriale
in Cimitero in quattro casi. Il descrittore opposto
rimane intatto. I due commit restano distinti per
Lua tramite `BATTLE_PARTICIPANT_RETURNED` e
`SENT_TO_GRAVEYARD`. Entrambe le fixture predispongono
il comando iniziale e la scelta della destinazione.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`
e `python3 tests/test_native_field_departure_g1_mips.py`.
Output REA e log in `build/evidence/5g10_349/`.

### 5G10.350 — Il CMD 0x4F legge la mano

REA verifica che `0xD6ED0 → 0xDF088` cerca nella
mano il seriale in `packet[3] >> 1`. In fase 1,
`0xD6F78` copia il descrittore da `playerState+0x120`.
`0xD7084` rimuove la carta dalla mano e `0xD70A0`
inserisce il descrittore nello slot ricavato dai
bit 1–5 di `packet[2]`.

PASS due casi MIPS, uno per lato, con una copia
omonima e di seriale diverso nel buffer di battaglia.
Il lookup trova la chiave della mano e restituisce
`-1` per quella presente solo nel buffer. Il commit
conserva il seriale della mano e lascia intatto il
buffer. Il CMD `0x4F` rimane quindi fuori dal
contratto `BATTLE_PARTICIPANT_RETURNED`.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`.
Output REA e log in `build/evidence/5g10_350/`.

### 5G10.351 — Rientro sul lato opposto

Il CMD `0x2D` risolve la sorgente con `0xCC4B8 →
0xDEA14`, separandola dalla destinazione del pacchetto.
La fixture originale esegue 12 trasferimenti sul
lato opposto, con entrambi i ruoli e più seriali.
Il motore conserva il descrittore e il seriale,
svuota solo la sorgente e inserisce nella posizione
del lato indicato. Passano anche i 12 casi sullo
stesso lato. Le fixture predispongono la destinazione.

Il wrapper di `BATTLE_PARTICIPANT_RETURNED` seleziona
ora il descrittore a partire dal lato restituito dal
lookup. `event.player` indica chi riceve la carta.
La visibilità continua a dipendere dallo stato nello
slot di destinazione. Il test C/Lua verifica anche
il commit quando sorgente e destinazione hanno lati
diversi.

Riproduzione: `python3 tests/test_native_battle_descriptor_transfer_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_351/`.

### 5G10.352 — Lato sorgente del rientro esposto a Lua

Riutilizzato il lato sorgente ricavato dal lookup
`0xDEA14`, verificato da REA nel ramo `0xDED3C–0xDED88`.
Il payload G1 del solo evento `BATTLE_PARTICIPANT_RETURNED`
usa il bit 23 quando il lato cambia. Il broker rimuove
il flag prima di decodificare l'identità. Lua può
confrontare `event.previous_player` con `event.player`
per distinguere i due casi. L'identità resta soggetta
alle regole di visibilità anche quando il lato è noto.

PASS scoped C/Lua per lato sorgente e destinazione
diversi o uguali. PASS 16 casi sul producer G1
originale con bit 23, payload completo o oscurato e
coda già presente, oltre ai 24 trasferimenti MIPS.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_attack_custom_admission_mips.py`.
Output REA e log in `build/evidence/5g10_352/`.

### 5G10.353 — Ingresso nel buffer di battaglia esposto a Lua

`EVENT.BATTLE_PARTICIPANT_BUFFERED` usa il codice G1
plugin `0x2E`. REA conferma il JAL `0x0C033BCC`
a `0xCDB0C → 0xCEF30`, con delay nop.
L'hook verifica CMD `0x21`, fase 1, ruolo 0 o 1 e
slot mostro occupato. Dopo il consumer originale
richiede comando terminato, slot vuoto e ID/seriale
corrispondenti nel descrittore del ruolo.

Lua riceve `event.type="battle_participant_buffered"`
e `event.player`. Il lato della carta riceve anche
`event.card`. Il lato opposto riceve solo il giocatore.
La rimozione temporanea dal terreno ha un proprio
evento. Rientro e arrivo in Cimitero hanno contratti
distinti.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`,
`python3 tests/test_native_battle_descriptor_transfer_mips.py` e
`python3 tests/test_native_attack_custom_admission_mips.py`.
Output REA e log in `build/evidence/5g10_353/`.

### 5G10.354 — Visibilità catturata prima del trasferimento

REA conferma l'ordine della copia a `0xCF194` e
dello svuotamento a `0xCF1E4`. La visibilità usata
da `BATTLE_PARTICIPANT_BUFFERED` è ora quella dello
slot prima del consumer. Il bit 23 del payload
indica uno stato scoperto verificato. Lua riceve
`event.face_up`. Entrambi i lati ricevono
`event.card` se la carta era scoperta. Per gli
stati coperto o sconosciuto l'altro lato riceve
soltanto il giocatore.

PASS C/Lua su stato scoperto e coperto, commit
mancante e seriale diverso. PASS otto casi G1
aggiuntivi con flag e payload pubblico. Il broker
richiede un'identità valida quando il flag è attivo.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_attack_custom_admission_mips.py`.
Output REA e log in `build/evidence/5g10_354/`.

### 5G10.355 — Condizione originale della risposta dello stadio 11

Il record G1 a `0x10686C` associa l'ID 6001 alla
fattibilità `0x71BF4`, al callback `0x60E58` e
al resolver `0x98890`. REA verifica che la JAL
`0x0C0383C1` a `0x71BFC` chiama `0xE0F04` con
ID 5106 nel delay slot. La condizione restituisce
1 soltanto per conteggio zero.

Le otto matrici eseguono ora `0x65AE0 → 0x654B0 →
0x49520`, lookup e condizione originali, compreso
il conteggio `0xE0F04`. La presenza di 5106 sul
terreno blocca tutti gli append. In sua assenza
passano le risposte dei descrittori virtuali e
quelle degli slot fisici che superano il filtro
di stato. La fixture controlla ancora alcune
query del database e dei descrittori. Non prova
la risoluzione della risposta.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`.
Output REA e log in `build/evidence/5g10_355/`.

### 5G10.356 — Negazione di un anello precedente non adiacente

REA conferma che `0x98890` legge l'ordinale da
`record+20`. `0x98898` arretra di 24 byte per
ogni unità prima del tail jump `0x080270E5`
verso `0x9C394`. Il resolver marca il bersaglio
a `0x9C3D0`, `0x9C3F0` e `0x9C410`. La
chiamata a `0xC4790` usa lato, slot e seriale
dell'anello effettivamente negato. PASS sei
casi MIPS con ordinali 0–2 e controlli foglia.

`CHAIN_LINK_NEGATED` ora acquisisce le identità
degli anelli precedenti nel frame verificato e
pubblica ogni transizione del bit di negazione
sullo stesso anello fisico. La profondità deve
restare invariata e i record Lua di catena
restano esclusi. Il test C/Lua verifica due
record omonimi con seriali diversi e che un
secondo passaggio non ripubblichi la negazione.

Riproduzione: `python3 tests/test_native_chain_negation_transition_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Output REA e log in `build/evidence/5g10_356/`.

### 5G10.357 — Negazione per ordinale fino alla profondità 16

REA verifica che `0x60E58` passa il seriale della
risposta a `0xDEA14` dalla JAL `0x60E70`, poi
seleziona il ramo secondo la posizione restituita.
La matrice esegue il ramo senza posizione mostro
(`0x1000` controllato). La preparazione ritorna 1
e l'ordinale a `record+20` resta invariato.

PASS 30 casi MIPS con i due lati e ordinali 0–14.
Alla profondità 16 il resolver originale raggiunge
il primo anello e marca solo quello. Il test C/Lua
verifica il riconoscimento dell'antenato a
profondità 16 e mantiene la prova del rifiuto
dei duplicati al passaggio ripetuto. Il percorso
di preparazione con lookup positivo rimane fuori
da questa matrice.

Riproduzione: `python3 tests/test_native_chain_negation_transition_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_357/`.

### 5G10.358 — Preparazione della risposta da uno slot occupato

REA ha disassemblato `0x60E70–0x60F04` e
`0x9C4B4–0x9C574`. Il test esegue il lookup
originale `0xDEA14` con una carta effettivamente
presente sul terreno. La preparazione `0x60E58`
passa lato e slot a `0xCA7A4` e conserva
l'intero record della risposta, incluso l'ordinale
1 a `record+20`.

PASS otto casi MIPS sui due lati, due slot e
due seriali per lato. Il resolver `0x98890` passa
lato, slot e seriale del bersaglio a `0xC4790`,
poi record della risposta, lato e slot a
`0xCA170`. Nel record bersaglio imposta i bit
`0x0E` della parola a `+4`. L'anello adiacente
con lo stesso ID e un seriale diverso resta
identico byte per byte. Il test osserva gli
argomenti di questi helper con risposte controllate.

Riproduzione: `python3 tests/test_native_chain_negation_transition_mips.py`.
Output REA in `build/evidence/5g10_358/`.

### 5G10.359 — Filtro nativo dello slot dopo la negazione

REA conferma che `0xCA170` costruisce la maschera
`1 << (16 * lato + slot)` a `0xCA188`. Il salto
`0xCA0C4` inoltra a `0xC9D80` il record della
risposta, la maschera, il selettore 14 e il modo 2.
Questa lettura avviene dopo il commit sul record di
catena. Il ramo a `0x9C4C8` va al ritorno zero
indipendentemente dal risultato del filtro.

PASS 16 casi MIPS con entrambi i lati, due slot
della risposta, due seriali per lato e maschera
restituita con il bit dello slot corretto o
adiacente. È eseguito il filtro originale fino
a `0xC9D80`, la cui risposta è controllata.
In entrambi i casi resta marcato il solo anello
bersaglio. Questa distinzione permette di conservare
`CHAIN_LINK_NEGATED` anche se il filtro non
conferma lo slot.

Riproduzione: `python3 tests/test_native_chain_negation_transition_mips.py`.
Evidenze REA in `build/evidence/5g10_359/`.

### 5G10.360 — Tre publisher di fase risolti oltre il blocco locale

Il decoder locale lasciava nove chiamate dirette a
`0xA9E94` senza codice. Per tre di queste, REA
conferma l'origine del codice a monte del salto.

| JAL | Valore e condizione verificati |
|---|---|
| `0x117C` | Raw 3 caricato a `0x10BC`, ramo preso a `0x10E0` quando `[0x10C38C] == 1`, payload zero nel delay slot del ramo. |
| `0x40840` | Raw 2 caricato a `0x406EC`, ramo preso a `0x406F0` per stadio 2, payload zero nel delay slot del ramo. |
| `0x3D70C` | Raw 5 caricato a `0x3D660`, stadio 1 instradato da `0x3D694`, controllo `s1 == 0` a `0x3D704`, payload zero nel delay slot della JAL. |

PASS sei esecuzioni MIPS, con entrambi i lati, dalle
diramazioni al buffer originale. I tre produttori
usano raw già presenti nell'API Lua. Prima di
installare hook su questi callsite serve verificare
la relazione con le pubblicazioni già supportate
nello stesso turno. In particolare il raw 3 di
`0x117C` non prova da solo che quel percorso sia
una fine di Main Phase.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_360/`.

### 5G10.361 — Provenienza indiretta di raw 3

Il dispatcher `0x1218` legge l'indice da
`0x10C388`, usa la tabella a `0x10AAC8` e
chiama la voce con `jalr` a `0x1280`.
Gli indici 3 e 6 puntano entrambi a `0x10A8`;
l'indice 9 è il terminatore nullo. Con
sottostadio 1, entrambi pubblicano raw 3
a `0x117C` e portano `0x10C38C` a 2,
lasciando invariato l'indice esterno. Al
tick seguente chiamano `0x3A760`, che usa
una seconda tabella a `0x10AB3C` indicizzata
da `0x111C9C`. Questa tabella include a indice
9 il produttore di battaglia `0x36A80`.

PASS sei casi MIPS su entrambi i lati. La prova
esegue il dispatcher e il buffer originali e
controlla la chiamata al tick successivo con
`0x3A760` stub. Al terminatore non viene
pubblicato alcun evento. I due ingressi
condividono il punto di pubblicazione e
l'uscita verso la macchina di battaglia.
Resta da dimostrare l'esclusività rispetto a
`0x3E634` prima di estendere
`MAIN_PHASE_END_EARLY`.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_361/`.

### 5G10.362 — Selezione esterna dei due percorsi raw 3

REA mostra che `0x3E208` legge lo stadio esterno
da `0x111C90`. Lo stadio 2 raggiunge `0x3E358`:
se la word per lato a `0x10C088+4*lato` vale 1,
`0x3E378` chiama il dispatcher `0x1218`. Al
completamento, `0x3E390` porta lo stadio a 30.
Con word zero il ramo chiama `0x30EC8(2)` e
avanza allo stadio 3. Lo stadio 21 raggiunge
invece `0x3E614` e, per fase 2 o 4, pubblica
a `0x3E634` per poi avanzare a 22.

PASS dieci casi MIPS sui due lati: indici 3 e 6
pubblicano solo da `0x117C`, il terminatore 9
avanza direttamente a 30 senza pubblicare, il
ramo con word zero non pubblica allo stadio 2 e
lo stadio 21 pubblica solo da `0x3E634`. La
prova esegue il frame e il buffer originali e
controlla le risposte di `0xDADC0` e
`0x30EC8`. Le prove coprono la selezione per
tick. La sequenza fra gli indici 3 e 6 e le
eventuali ripetizioni nello stesso turno devono
ancora essere verificate prima di collegare il
secondo percorso al broker Lua.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_362/`.

### 5G10.363 — Sequenza fra le due pubblicazioni raw 3

REA conferma che fra gli indici 3 e 6 la tabella
`0x10AAC8` attraversa `0xB88` e `0xEB8`. Il
primo rientra con esito 1 da `0xBAC` quando
il sottostadio è nonzero. Il secondo legge la
fase a `0xF00` e usa il confronto unsigned
con 3. Con fase 2 segue il ramo che chiama
`0x1C294`. Ogni esito positivo del dispatcher
avanza l'indice e azzera il sottostadio.

PASS due sequenze MIPS, una per lato. A partire
dall'indice 3 si raggiunge naturalmente l'indice
6 e si osserva `0x117C` in entrambi. Il valore
di fase resta 2 con gli helper foglia controllati,
compresi `0x3A760` e `0xCD700`. Il risultato
mostra che uno stesso valore di fase può
accompagnare entrambe le pubblicazioni in
questa fixture. Resta da seguire il consumo
del comando `0x10` emesso dallo stadio 3 a
`0x11F4` per stabilire la transizione reale.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_363/`.

### 5G10.364 — MAIN_PHASE_END_EARLY nel dispatcher alternativo

La voce per CMD `0x10` a `0x10A25C`
punta a `0xCD9FC`, JAL `0x0C0356C3` con
delay NOP. `0xD5B0C` salta a `0xD5A50`
caricando 4 in a0 nel delay slot. Alla prima
esecuzione `0xD5A94` scrive 4 in `0x111C6C`.
Il bit 15 del comando distingue il lato e
viene passato a `0xF7588(4, lato, 4, 0)`.

PASS su entrambi i lati: il test cattura il
pacchetto emesso da `0x11F4` e lo consegna
manualmente al dispatcher originale
`0xCD8C4`. Gli indici 3 e 6 pubblicano
rispettivamente con fase 2 e fase 4. Il
controllo senza consegna conserva fase 2
fra i due. La FIFO e le foglie UI sono
fuori da questa prova.

La JAL rilocata a `0x117C` con delay NOP
ora usa lo stesso adattatore di fase di
`0x3E634` per `EVENT.MAIN_PHASE_END_EARLY`.
Ogni sito ha il proprio stato di installazione.
L'adattatore richiama il publisher originale
e accoda solo raw 3 con payload zero e lato
valido. Il test C/Lua verifica il rifiuto del
payload nonzero e la consegna di quello valido.
PPSSPP non eseguito.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA in `build/evidence/5g10_364/`.

### 5G10.365 — La notifica Standby segue il produttore G1 esistente

Allo stadio 1, il loop di Standby legge
`0x111C94`, indicizza la tabella a `0x1004C8`
e invoca il callback a `0x407E0`. La voce 32
a `0x100548` punta a `0x3FD9C`, il produttore
già coperto dal bridge Standby. A `0x3FEB0`
questo produttore passa a `0x49E40` l'header
`0x04200000 | lato<<31 | slot<<16 | ID`,
il seriale fisico e il payload zero. La
halfword a `record+0x38` deve essere nonzero.

Quando la tabella raggiunge 67, `0x4083C`
porta lo stadio a 2. Il tick successivo
pubblica raw 2 a `0x40840` con payload
zero e porta lo stadio a 3. Si tratta della
stessa Standby Phase in cui il bridge G1 ha
già avuto la possibilità di proporre effetti.
Non si aggiunge un secondo inserimento Lua
per questa pubblicazione.

PASS quattro casi MIPS con ID nativo 6167,
entrambi i lati e gate attivo/inattivo. Il
test esegue il dispatcher, il produttore e
il buffer originali e cattura `0x49E40`.
Fra produttore e coda di fase, le restanti
voci della tabella sono saltate nella fixture
impostando l'indice 67.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_365/`.

### 5G10.366 — La notifica End Phase precede il produttore G1

Allo stadio 1, `0x3D70C` pubblica raw 5 con
payload zero se `s1 == 0`. Il percorso
avanza allo stadio 2. Più avanti, il loop
dello stadio 11 chiama a `0x3DF0C` una
voce della tabella `0x100374`. La voce 6
a `0x10038C` è `0x3B664`, il produttore
già coperto dal bridge End Phase. Scorre
dieci slot, cinque per lato, con lato
calcolato come lato di turno XOR indice/5.
Il gate a `0x3B710` richiede la halfword
nonzero a `record+0x38`.

PASS quattro casi MIPS sui due lati con
istanza nativa 6106 sul lato opposto al
lato di turno. La pubblicazione raw 5
avviene prima e non chiama `0x49E40` in
quel tick. La fixture passa poi allo
stadio 11 e al decimo slot per isolare
il produttore. Con gate aperto osserva
una richiesta G1 per il lato della carta,
con gate chiuso zero richieste. La
notifica resta accodata in entrambi i casi
nella fixture, che salta gli stadi 2–10.
Il produttore G1 resta il punto di
integrazione di `EVENT.END_PHASE`.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_366/`.

### 5G10.367 — Commit della distruzione marcata e del trasferimento ordinario

La matrice di `0xC9564` ora attraversa anche
la FIFO nativa. Nei 24 casi, `flags&2`
distingue il bit 15 nel payload raw 0x1B e
la scelta fra CMD 0x31 e CMD 0x40. Entrambi
i comandi svuotano lo slot e aggiungono al
Cimitero l'istanza con il seriale osservato
prima della partenza. Una copia omonima
già nel Cimitero conserva esattamente il
suo descrittore. Sono coperti i due lati,
tre slot e il bit indipendente 0x100.

REA conferma nel consumer di CMD 0x31 la
rimozione a `0xD2750 → 0xE0650` prima
del collocamento a `0xD2784 → 0xE07F8`.
Il censimento limitato ai costruttori con
immediato ha inoltre verificato JAL a
`0xBFA90`, `0xC9B2C`, `0xC9BD4`,
`0xCAED4`, `0xCB0B4` e `0xCB53C`.
In particolare gli ultimi due usano
una halfword sorgente con byte alto 0xFF
e a2=16. Il solo opcode CMD 0x31 è
quindi insufficiente per attribuire
la provenienza del trasferimento.
Il broker mantiene i segnali esistenti
di partenza marcata e arrivo effettivo.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_367/`.

### 5G10.368 — Controprova con sostituzione dello slot in FIFO

REA distingue i parametri del consumer CMD 0x31:
`0xD2084–0xD2088` separa le due metà della
halfword sorgente. `0xD20D0` carica il seriale
del pacchetto, ma le risoluzioni per seriale
nel ramo iniziale sono selezionate soltanto
per i codici sorgente 11, 12 e 13. Nei casi
sul terreno il descrittore usato al commit
viene copiato a `0x10D8D8` dalla sorgente
corrente tramite `0xD2590 → 0xDE644`.

PASS 24 controlli originali e 24 nuovi casi
MIPS con copia omonima inserita nello stesso
slot dopo la notifica e prima del consumo.
Sia CMD 0x31 sia CMD 0x40 trasferiscono la
copia sostitutiva. La notifica di uscita
contiene ancora il seriale della copia
precedente. La sostituzione è introdotta
dalla fixture. Il risultato dimostra che
slot e ID non bastano a legare una marcatura
di distruzione all'arrivo in Cimitero.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_368/`.

### 5G10.369 — Pacchetti identici da produttori distinti

REA conferma che `0xBFA64` costruisce CMD 0x31
con il lato in bit 15. A `0xBFA74` il costruttore
mette il nibble di s6 nel byte alto di a2 e a
`0xBFA84` vi incorpora la destinazione estratta
dal byte a sp+61. Il delay `0x304701FF` della
JAL a `0xBFA90` passa la chiave a nove bit.

PASS quattro confronti su entrambi i lati e due
slot. Con s6=0 e destinazione 14, il frammento
`0xBFA50–0xBFA94` scrive nella FIFO gli stessi
otto byte del percorso marcato da `0xC9564`.
La seconda esecuzione non produce raw 0x1B nel
frammento provato. Gli ingressi del secondo
costruttore sono controllati e il test non
attribuisce una causa al suo caller completo.
Dedurre la marcatura dal solo pacchetto, anche
con confronto dell'intero payload, perderebbe
la provenienza del produttore.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_369/`.

### 5G10.370 — Origine del pacchetto omonimo da descrittore

La controprova esegue ora `0xBF8E0` dall'ingresso
fino al ritorno della JAL `0xBFA90`. Il codice
originale estrae la chiave dal descrittore in a3,
salva lo slot da a1 e usa il nibble basso di t0
per la parte alta di a2. L'esito di `0xD87B8`
seleziona la destinazione a `0xBFA24–0xBFA34`:
un ritorno nonzero porta a 14, zero porta a 15.
La fixture controlla `0xD87B8` e `0xFC160`,
e lascia al binario l'intera costruzione.

PASS otto casi su due lati, due slot e
destinazioni 14/15. Con 14 il pacchetto è identico
a quello del percorso marcato `0xC9564`.
Con 15 cambia soltanto il byte della destinazione.
La prova termina a `0xBFA98`; il seguito della
routine resta da verificare prima di attribuire
un'eventuale notifica al percorso completo.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_370/`.

### 5G10.371 — Notifiche distinte a parità di comando in FIFO

Estesa fino al ritorno la controprova di `0xBF8E0`.
REA conferma la JAL `0xC0158 → 0xA9E94` e il
delay `0x2404001E`. A `0xC0154` il ramo
ordinario carica da sp+60 il payload con
seriale nei bit 0–8 e destinazione nei bit
12–15. Le condizioni dei rami specifici
per carta restano fuori dalla matrice.

PASS otto casi su entrambi i lati e due slot.
Con destinazione 14, la FIFO contiene gli stessi
otto byte di `0xC9564`, ma il buffer riceve
raw 0x1E invece di raw 0x1B. Con destinazione
15, `0xBF8E0` pubblica ancora raw 0x1E e cambia
il nibble di destinazione. Il percorso Lua di
banishment continua quindi a usare il commit
della zona. La matrice controlla `0xD87B8`,
`0xFC150`, `0xFC0F0` e `0xE42EC` e non
consuma i pacchetti di questo confronto.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_371/`.

### 5G10.372 — Il chiamante determina il codice della sorgente

REA individua tre ingressi a `0xBF8E0`.
`0xC01A0` è un tail jump con delay
`0x2405000B` e passa il descrittore ricevuto
dal chiamante. `0xC01E4` e `0xC0240` sono
JAL con delay `0x00403821`: il descrittore
proviene dal lookup originale `0xD761C`
per i codici 13 e 12 rispettivamente.

PASS sei casi MIPS sui due lati, con i tre
wrapper e il buffer originale. I pacchetti
con destinazione 14 contengono i codici
sorgente 11, 12 e 13 in a1. La notifica
raw 0x1E conserva il seriale del descrittore.

Questa prova circoscrive il confronto delle
5G10.369–371. I pacchetti omonimi con slot
0 o 4 erano ottenuti pilotando direttamente
il costruttore. I tre ingressi verificati
impongono invece il codice della zona. La
collisione completa rimane una proprietà
del costruttore, con raggiungibilità dal
gioco ancora da dimostrare.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_372/`.

### 5G10.373 — Risoluzione fuori campo per seriale al commit

REA conferma i lookup usati da CMD 0x31 dopo
la lettura del seriale a `0xD20D0`: sorgente
11 via `0xD2120 → 0xDF088`, sorgente 12 via
`0xD2110 → 0xDEF2C`, sorgente 13 via
`0xD2100 → 0xDEEB8`. L'indice restituito
sostituisce il byte alto del campo sorgente
in s3.

PASS sei casi MIPS con produttore, notifica,
FIFO e consumer originali. Due copie con
ID 6092 e chiavi diverse si scambiano di
posto nella zona fra accodamento e consumo.
In tutte e tre le zone e su entrambi i lati
arriva in Cimitero la copia con la chiave
accodata. L'altra resta nella sorgente.
La sostituzione sul terreno di 5G10.368
resta coperta e produce l'esito opposto,
perché quel percorso risolve per slot.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_373/`.

### 5G10.374 — Seriale fuori campo assente al consumo

REA conferma il ritorno -1 a `0xDEF20`,
`0xDEF94` e `0xDF0F0` quando il lookup non
trova la chiave. Il consumer continua a
passare l'indice ottenuto da quel lookup
a `0xD761C` in `0xD2230` e `0xD22D0`.
La sola lettura del pacchetto non costituisce
quindi una prova di arrivo.

PASS sei controlli negativi MIPS sui due lati e
sulle sorgenti 11, 12 e 13. Dopo che il
produttore ha pubblicato raw 0x1E, la fixture
rimuove l'istanza selezionata e conserva una
copia omonima con seriale differente. La FIFO
si svuota, la copia rimane nella sorgente e
il conteggio del Cimitero resta zero. I sei
controlli di riordino con seriale presente
continuano a passare. L'esito riguarda gli
stati costruiti dalla fixture.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_374/` e
`build/evidence/5g10_373/lookup.json`.

### 5G10.375 — Destinazione richiesta disponibile in Lua

REA conferma che `0xC9D18` carica il payload
da sp+92 prima di `0xC9D1C → 0xA9E94`.
I bit 19–22 portano il codice destinazione,
indipendente dalla marcatura al bit 15.
Il wrapper consegna la notifica originale
e mantiene la verifica del soggetto fisico.

In `EVENT.FIELD_DEPARTURE`, Lua riceve
`event.destination_zone` con valore 14
(Cimitero) o 15 (zona delle carte bandite).
Il valore descrive la destinazione richiesta.
Per gli altri codici il campo è nil.
`event.destruction_marked` resta indipendente.
Due tag a byte intero riservati al codice
0x1B trasportano il dato per richiesta G1,
con decodifica compatibile con il vecchio tag.
La conferma di arrivo resta affidata a
`SENT_TO_GRAVEYARD` o `CARD_BANISHED`.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA in `build/evidence/5g10_375/`.

### 5G10.376 — Destinazione 15 e marcatura indipendenti

REA separa il ramo che costruisce CMD 0x33
a `0xC9BF8–0xC9C10` dal publisher
`0xC9D1C`. Il codice destinazione nella
notifica non identifica da solo l'opcode
effettivamente accodato.

PASS otto casi MIPS di `0xC9564` con entrambi
i lati, destinazioni 14 e 15 e marcatura
attiva o inattiva. La notifica conserva
separatamente la destinazione, la marcatura
e il seriale mentre lo slot è ancora occupato.
Per gli ingressi provati, il comando è
0x31 con marcatura e 0x40 senza marcatura,
anche con destinazione 15. Questa matrice
si ferma prima del consumo.

La regressione C/Lua ora verifica positivamente
anche il valore 15. Il controllo con destinazione
13 non supera il filtro Lua per 14 o 15.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_376/`.

### 5G10.377 — Commit di entrambe le destinazioni di FIELD_DEPARTURE

REA conferma la JAL `0xE0878 → 0xE8EFC`
per il Cimitero e la JAL
`0xE088C → 0xE8FA0` per la zona delle
carte bandite. Entrambe usano il delay
`0x02002021`, che passa il descrittore.

PASS otto casi MIPS dalla pubblicazione
al consumo originale, su entrambi i lati
e con o senza marcatura. Per ogni richiesta
il test osserva una sola delle due JAL e
verifica che lo slot si svuoti, che aumenti
solo il conteggio della zona scelta e che
la carta arrivata abbia lo stesso ID e
seriale del soggetto iniziale. Il test
mantiene lo slot stabile fino al consumo.
L'eventuale sostituzione è coperta dalla
controprova 5G10.368.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.
Evidenze REA e log in `build/evidence/5g10_377/`.

### 5G10.378 — CARD_BANISHED sul percorso diretto di CMD 0x44

L'inventario diretto verso `0xE8FA0` restituisce
`0xE088C` e `0xD4C78`. REA conferma per il
secondo sito la JAL `0x0C03A3E8` con delay
`0x00002821`. Il delay azzera l'argomento
sidecar. Il descrittore arriva in a0.

Il sito diretto ora usa il controllo esistente
di incremento del conteggio, identità fisica
e visibilità. Ha il proprio stato di installazione
opzionale e chiama l'append originale una volta.
Il ramo comune conserva la propria installazione.

PASS quattro esecuzioni MIPS del frammento
`0xD4C78–0xD4C80`, sui due lati con ID valido
o zero. La fixture inizia al callsite con
descrittore predisposto. PASS C/Lua sul sito
diretto con destinatari e soggetto coperto,
e su quello comune con soggetto visibile.
PPSSPP non eseguito.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_378/`.

### 5G10.379 — Inventario dei rami diretti di inserimento

L'inventario della sezione eseguibile del PRX EU
e il controllo degli opcode J diretti coprono:

| Destinazione o helper | JAL dirette verificate |
|---|---|
| Cimitero `0xE8EFC` | `0xD4C68`, `0xE0878` |
| Zona bandita `0xE8FA0` | `0xD4C78`, `0xE088C` |
| Mano `0xE9E0C` | `0xDFAF8`, `0xE089C` |
| Pescata `0xDFAD0` | `0xD4E1C` |

REA conferma che `0xDFAD0` recupera il
descrittore dal Deck via `0xDF934` con indice
zero. La JAL `0xDFAF8` raggiunge l'append
in mano se l'operazione di recupero riesce.
Questo ramo entra da `0xD4E1C` e appartiene
al contratto Lua `DRAW`. `ADDED_TO_HAND`
continua a coprire il trasferimento attraverso
`0xE089C`. Il censimento è limitato ai JAL e
J diretti verso le quattro funzioni.

Riproduzione: `python3 tests/test_native_notification_inventory.py`
e `python3 tests/test_native_after_st_place_mips.py`.
Evidenze REA in `build/evidence/5g10_379/`.

### 5G10.380 — Tabella del piazzamento comune e ingressi Deck

REA verifica che `0xE07F8` sottrae 11 al
codice destinazione e usa gli indici 0–5
della tabella `0x10A418` tramite `jr v1`
a `0xE0838`. Il controllo automatico
fissa le sei voci e le dieci JAL dirette
verso la funzione. Nelle sezioni allocate
del PRX non ci sono parole allineate che
contengano l'indirizzo esatto di
`0xE07F8` o delle quattro funzioni della
5G10.379. Il controllo riguarda puntatori
letterali e lascia aperti gli indirizzi
calcolati.

La destinazione 12 porta a
`0xE0840 → 0xDF730`. La destinazione 13
usa `0xE0858 → 0xDF6CC` con a2 nonzero
oppure `0xE0868 → 0xDF624` con a2 zero.
Questi tre ingressi sono candidati per
eventi Lua di arrivo nel Deck e nel
Fusion Deck. Prima dell'integrazione serve
confermare l'inserimento e l'identità dopo
il ritorno dei consumer.

Riproduzione: `python3 tests/test_native_notification_inventory.py`.
Evidenze REA in `build/evidence/5g10_380/`.

### 5G10.381 — Commit in testa, in coda e nel Fusion Deck

REA conferma tre contratti per descrittore
di quattro byte:

| Destinazione | Consumer | Commit |
|---|---|---|
| Deck, testa | `0xDF624` | Scorre le entry al contrario e inserisce all'indice zero a `0xDF6A8`. |
| Deck, coda | `0xDF6CC` | Copia all'indice uguale al conteggio a `0xDF70C` e incrementa a `0xDF71C`. |
| Fusion Deck | `0xDF730` | Appende a `0xDF770` e incrementa a `0xDF780`. |

PASS 12 casi MIPS attraverso `0xE07F8`,
due lati e array vuoto o con due copie
omonime. Si confronta l'intero array atteso
e il conteggio. Tutti conservano il seriale,
e l'inserimento sposta le entry esistenti
solo nel percorso in testa.

L'inventario diretto trova anche `0xD4C58`
e `0xD5778` verso la testa, `0xD5768`
verso la coda, `0xD4C48` e `0xE9E9C`
verso il Fusion Deck. Questi ingressi vanno
classificati prima di dichiarare copertura
completa, soprattutto per distinguere
creazione e trasferimento e rispettare
la visibilità delle zone.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`.
Evidenze REA e build in `build/evidence/5g10_381/`.

### 5G10.382 — Creazione e reindirizzamento nei due Deck

REA separa gli ingressi diretti dal ramo
comune `0xE07F8`. CMD 0x44 usa la JAL
`0xD4C48 → 0xDF730` (Fusion Deck) o
`0xD4C58 → 0xDF624` (testa Deck),
entrambi con descrittore a sp+40.
Quattro prove MIPS confermano la creazione
della carta senza passare dalla rimozione
`0xE0650`.

Nella routine di aggiunta in mano, la
categoria 3 restituita da `0xFC110`
seleziona `0xE9E9C → 0xDF730`. Il lato
proviene dal bit 13 del descrittore. Quattro
prove con classificatore controllato,
categoria 0 o 3, verificano il conteggio
di entrambe le zone e l'identità della
carta. L'incremento del conteggio Mano
avviene solo nel primo ramo.

A `0xD56EC` un altro percorso effettua
lookup della chiave via `0xDEA14`,
confronta la zona con il pacchetto a
`0xD5734` e seleziona la coda
`0xD5768` o la testa `0xD5778`
secondo la quarta halfword. I due
callsite sono verificati staticamente.
L'intera sequenza resta da eseguire.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`.
Evidenze REA in `build/evidence/5g10_382/`.

### 5G10.383 — Riordino del Deck via CMD 0x57

La tabella comandi collega `0x57` alla
JAL `0xCDE6C → 0xD56EC`. La routine
ritrova la carta con `0xDEA14` e verifica
la zona a `0xD5734`. Copia il descrittore
sullo stack, quindi `0xD5754 → 0xDF9F4`
rimuove l'entry del Deck che corrisponde
al descrittore, con confronto originale
`0xDFA3C → 0xDE664`.

PASS otto prove MIPS con tre copie
omonime. Se la zona corrisponde, il
seriale selezionato passa in testa o
in coda secondo la quarta halfword;
l'ordine relativo delle altre copie
e il conteggio totale restano invariati.
Se la zona non corrisponde, nessun
inserimento e nessuna variazione
dell'array. La fixture entra nel
consumer con pacchetto predisposto.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`.
Evidenze REA e build in `build/evidence/5g10_383/`.

### 5G10.384 — Arrivi nel Deck e Fusion Deck in Lua

`EVENT.ADDED_TO_DECK` (0x2F) copre i commit
in testa e in coda dal piazzamento comune,
`0xE0868 → 0xDF624` e `0xE0858 → 0xDF6CC`.
`EVENT.ADDED_TO_FUSION_DECK` (0x30) copre
`0xE0840 → 0xDF730`. REA conferma delay
NOP per la testa e `0x02002821` per gli
altri due siti. Ogni hook ha uno stato di
installazione distinto.

Il broker chiama prima il consumer originale.
Accoda tramite G1 solo dopo un aumento di uno
del conteggio e il riscontro dello stesso
descrittore nella posizione prevista. Lua
riceve `event.player` e `event.type`, senza
riferimenti alla carta o alla posizione nei
Deck. La 5G10.384 aggancia il piazzamento
comune. Gli ingressi diretti di creazione,
riordino e reindirizzamento descritti nelle
milestone precedenti richiedono ancora
copertura dedicata.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_384/`.

### 5G10.385 — Inserimenti da creazione e reindirizzamento nei Deck

Gli eventi di arrivo coprono ora anche tre siti
diretti con installazione indipendente:

| JAL | Evento | Delay slot |
|---|---|---|
| `0xD4C58 → 0xDF624` | `ADDED_TO_DECK` | `0x27A50028`, descrittore a sp+40. |
| `0xD4C48 → 0xDF730` | `ADDED_TO_FUSION_DECK` | `0x27A50028`, descrittore a sp+40. |
| `0xE9E9C → 0xDF730` | `ADDED_TO_FUSION_DECK` | `0x000227C2`, lato dal descrittore. |

I primi due vengono dal CMD 0x44, che crea
la carta. Il terzo è il reindirizzamento
per categoria 3 durante l'aggiunta in Mano.
Quest'ultimo incrementa solo il Fusion Deck.
Il controllo già usato da `ADDED_TO_HAND`
richiede un incremento della Mano, quindi
quel ramo non consegna il secondo evento.

Il test C/Lua esercita tutti e sei i siti
di arrivo con commit valido, conteggio
invariato e descrittore con seriale diverso.
La parte MIPS usa il binario originale per
verificare la creazione e il reindirizzamento.
Il riordino interno CMD 0x57 rimane un
percorso separato ancora da esporre.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_385/` e
`build/evidence/5g10_382/`.

### 5G10.386 — Riordino del Deck esposto a Lua

`EVENT.DECK_REORDERED` (0x31 nel broker)
si aggancia a `0xD5778 → 0xDF624` per la
testa e a `0xD5768 → 0xDF6CC` per la coda.
REA conferma `0x27A5001C` nei due delay
slot. La routine originale ha già chiamato
`0xDF9F4` per rimuovere il descrittore.

Il broker verifica il comando attivo 0x57,
la zona sorgente 13 e l'assenza della stessa
identità nel Deck subito prima dell'append.
Dopo la chiamata originale richiede aumento
di uno e riscontro del descrittore nella
posizione prevista. Lua riceve
`event.type = "deck_reordered"` e
`event.player`. La carta e la sua posizione
restano riservate. La notifica riguarda la
reinserzione riuscita anche quando la carta
era già all'estremo richiesto.

PASS MIPS sui percorsi di riordino della
5G10.383. PASS C/Lua su entrambe le
reinserzioni, idoneità del payload senza
carta e rifiuto con identità ancora presente,
append assente o descrittore diverso.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_386/`.

### 5G10.387 — Consegna in FIFO del riordino Deck

REA conferma la JAL `0xCDE6C → 0xD56EC`
(`0x0C0355BB`, delay NOP). La regressione
ora accoda il pacchetto tramite `0xCD700`
e consuma con `0xCE07C` e il dispatcher
originale. Il pacchetto resta nella FIFO
prima del consumo e il Deck mantiene
l'ordine iniziale.

PASS otto casi MIPS sui due lati. Il
dispatcher viene attraversato una volta.
Con zona corretta passa esattamente per
il sito di reinserimento in testa o in
coda; con zona errata non passa per
nessuno dei due. Conteggio e identità
sono controllati dopo lo svuotamento.
La prova costruisce il pacchetto
all'ingresso di `0xCD700`; i singoli
produttori che lo invocano restano da
classificare.

Riproduzione: `python3 tests/test_native_after_st_place_mips.py`.
Evidenze REA e log in `build/evidence/5g10_387/`.

### 5G10.388 — Comando nativo di mescolamento della Mano

REA distingue il costruttore `0xC0628`,
che accoda CMD 0x4E con lato e seed,
dal costruttore 0x54 a `0xC05F8`.
`0xCDDDC → 0xD6AE8` consuma 0x4E.
Se lo stadio è zero e il controllo UI
passa, salva il seed in `0x111C58` e
chiama `0xEA5B0` da `0xD6B5C`.
La routine legge il conteggio Mano da
`state+0x0C`, scambia descrittori a
partire da `state+0x120` e chiama il
generatore nativo `0x478B8`.

PASS sei casi MIPS attraverso la FIFO
originale, entrambi i lati e 0, 1 o 4
carte. La permutazione a quattro carte
coincide con il seed previsto e l'altra
Mano e i due Deck sono invariati. Le
foglie di UI e `0xEA4DC` sono controllate.
Il sito è candidato a un evento Lua
della Mano, indipendente da `DECK_SHUFFLED`.

I cinque siti della notifica raw 0x24
sono stati disassemblati. `0x8AAB8`
segue il costruttore 0x54. `0xBF520`
segue un CMD 0x33, `0xC30F0` e
`0xC31A8` seguono CMD 0x3F.
`0xBF6F8` segue una scansione di
comandi. Raw 0x24 da solo non prova
un mescolamento eseguito.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_388/`.

### 5G10.389 — HAND_SHUFFLED esposto a Lua

REA verifica `0xD6B5C → 0xEA5B0` con
opcode `0x0C03A96C` e delay `0x02002021`,
che passa il lato in a0. L'inventario
della sezione eseguibile trova una sola JAL
diretta al consumer. `0xD6B64` legge
il ritorno per decidere l'aggiornamento
UI. Il wrapper restituisce lo stesso
valore e accoda solo con esito 1.

`EVENT.HAND_SHUFFLED` usa 0x32 nel
broker. Lua riceve
`event.type = "hand_shuffled"` ed
`event.player` senza riferimenti alle
carte. Il consumer torna 1 dopo il
loop di scambio anche se il seed
produce lo stesso ordine.

PASS regressioni C/Lua sul ritorno 0 e
1 e sul payload limitato al lato. I sei
casi MIPS della 5G10.388 verificano il
consumer attraverso la FIFO originale.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_389/`.

### 5G10.390 — Commit del passaggio di turno in CMD 0x04

La tabella comandi collega `0x04` a
`0xCD93C → 0xD5974`, JAL
`0x0C03565D` con delay NOP. REA
conferma che `0xD59A4` scrive in
`0x111C60` il lato precedente XOR 1,
e `0xD59C0` incrementa il contatore
a `0x111C64`. Vengono azzerati
`0x111C8C` e `0x111C90`, e la
fase a `0x111C6C` diventa 7.

PASS quattro casi MIPS dalla FIFO.
Entrambi i lati precedenti sono provati
con entrambi i valori del bit 15 del
comando. Il lato nuovo dipende dal lato
precedente; il bit del pacchetto informa
la chiamata UI. Il test controlla le foglie
`0x48574` e `0xF7588`. La transizione
è un candidato al broker Lua. I writer
alternativi dei due campi, compresa
l'inizializzazione del primo turno,
restano da classificare.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_390/`.

### 5G10.391 — Passaggio di turno esposto a Lua

REA riconduce i writer alternativi a
percorsi di impostazione iniziale. `0x45DF8`
e `0x46EF0` copiano il lato da `0x10C090`;
`0x45FB4` e `0x46064` impostano il
contatore prima di chiamare `0x46CA8`.
Sono scritture distinte dal commit CMD 0x04.

`EVENT.TURN_CHANGED` (0x33 nel broker) è
legato alla JAL `0xCD93C → 0xD5974` con
delay NOP. L'adattatore chiama una volta
il consumer e verifica che `0x111C60`
passi al lato opposto e che `0x111C64`
aumenti di uno. Lua riceve
`event.type = "turn_changed"` e
`event.player` con il nuovo lato.
L'inizializzazione del primo turno resta
fuori da questo contratto.

PASS C/Lua con mutazione completa e con
sola variazione del lato. PASS quattro
transizioni MIPS via FIFO, con entrambi
i lati e i due valori del bit 15.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_391/`.

### 5G10.392 — Lato iniziale e due lotti di pescata

REA conferma che `0x46EF0` copia
`0x10C090` in `0x111C60` e che il
codice inoltra due comandi 0x55 a
`0x46F2C` e `0x46F7C`. Prima il lato
iniziale, poi l'altro. La terza
halfword di ciascun pacchetto legge
il conteggio Mano da `state+0x0C`.
`0x46F88` e `0x46F90` azzerano i
due conteggi dopo l'accodamento.

PASS quattro casi MIPS per i due lati
iniziali e due coppie di quantità.
La fixture esegue il frammento e
l'accodamento originale. Il contatore
turni, inizializzato a zero nella
fixture, rimane zero. Il confronto
con la 5G10.390 conferma che questo
blocco configura il lato e le Mani
iniziali. Per un evento di apertura
duello resta da ricostruire il confine
dopo il consumo dei due lotti.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA in `build/evidence/5g10_392/`.

### 5G10.393 — Commit delle due Mani iniziali

La prova estende la 5G10.392 attraverso
il pump `0xCE07C` fino a FIFO vuota,
comando inattivo e pump a riposo.
REA conferma il percorso del consumer
0x55 fino alla JAL `0xD4E1C → 0xDFAD0`,
il punto già usato da `EVENT.DRAW`.

PASS quattro casi con entrambi i lati
iniziali e quantità 2/3 o 3/2. Le
chiamate di trasferimento rispettano
l'ordine dei due lotti. Dopo il consumo,
ogni Mano contiene i descrittori iniziali
in ordine e il Deck è diminuito della
stessa quantità. Il test usa copia
pacchetto e foglie UI, DB e visibilità
controllate. Il frammento termina prima
della ripresa dello scheduler di fase;
il commit non definisce ancora da solo
un evento di apertura duello.

Riproduzione: `python3 tests/test_native_draw_consumer_mips.py`.
Evidenze REA e log in `build/evidence/5g10_393/`.

### 5G10.394 — Uscita dalla preparazione delle Mani per modalità

REA mostra il controllo a `0x46FA0` su
`0x111C78`. In modalità 3 il ramo accoda
`fase+11` con il lato di `0x10C084` in
bit 15, scrive fase 7 a `0x46FE8` e
accoda `{0x66,0,5,0}` a `0x46FF8`.
Negli altri casi salta direttamente a
`0x47000`, dove iniziano gli aggiornamenti
UI comuni.

PASS quattro casi MIPS sui due lati con
fase iniziale 2 e modalità 0 o 3.
La modalità 3 accoda esattamente 0x0D
e 0x66 e modifica il campo fase.
La modalità 0 mantiene la fase e non
accoda comandi in questo frammento.
La prova si ferma prima dei consumer.
Il ritorno dalla routine di preparazione
non è quindi un confine sufficiente per
un evento Lua di primo turno.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA in `build/evidence/5g10_394/`.

### 5G10.395 — CMD 0x66 accoda UI senza avanzare il turno

REA risolve la voce 0x66 della tabella
`0x10A21C` a `0xCDF5C → 0xD6694`.
Con la terza halfword uguale a 5
(come emesso dall'apertura in modalità
3), lo stadio zero passa a uno e
`0xD6758` chiama `0x4589C` con lato
da `0x10C084` e selettore 5.
I tick successivi chiamano `0x45BFC`
senza ripetere la prima chiamata. Un
ritorno zero azzera il flag attivo
a `0xD6774`.

PASS sei tick MIPS sui due lati,
due busy e uno di completamento per
lato. I due helper UI sono controllati.
Lato di turno, contatore e fase
restano invariati per la sequenza.
Questo ramo di 0x66 non fornisce un
nuovo commit di inizio turno.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA in `build/evidence/5g10_395/`.

### 5G10.396 — Ripresa della fase prima dell'interfaccia

REA conferma che il comando `0x0D` usa
`0xCD9CC → 0xD5AF4`. Il tail jump verso
`0xD5A50` imposta fase 1 in a0. Il
consumer scrive la fase in `0x111C6C`
a `0xD5A94` prima dell'helper
`0xD95C8`. Il codice usa la numerazione
della tabella comandi, quindi nella
prova la fase iniziale 2 che determina
il pacchetto si traduce in fase 1.

PASS due sequenze MIPS sui due lati.
Il frammento di apertura in modalità 3
porta subito la fase a 7 e accoda
0x0D e 0x66. Il pump originale
applica fase 1, poi consegna una
sola richiesta UI con selettore 5.
Lato di turno e contatore restano
invariati. Sono controllate le foglie
`0xD95C8`, `0x4589C` e `0x45BFC`.
La prova riguarda la coda finale della
modalità 3, mentre l'ingresso allo
scheduler normale rimane da seguire.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_396/`.

### 5G10.397 — Commit ripetibile della fase 3

CMD 0x0F passa da `0xCD9EC → 0xD5B04`.
Il tail jump carica 3 in a0 per il
consumer comune `0xD5A50`. In un altro
percorso REA mostra che il valore 66
letto a `0x462F8` seleziona
`0x463A4`, che scrive direttamente
fase 3 e attiva lo stadio 22.
Questo secondo percorso è verificato
staticamente.

PASS sei casi MIPS via FIFO sui due
lati e con fase precedente 2, 3 o 4.
Il comando scrive sempre 3 e genera
le stesse chiamate UI anche se la
fase iniziale era già 3. Il lato e
il contatore non cambiano. Un futuro
trigger di ingresso deve quindi
distinguere lo stato precedente dal
valore scritto.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_397/` e
`build/evidence/5g10_396/phase-dispatch.json`.

### 5G10.398 — Indice dello scheduler distinto dal campo fase

REA conferma che `0x481E0` legge
`0x111C8C` a `0x48220` e usa la
tabella `0x10AC80` con JALR a
`0x48240`. Gli indici 2, 3 e 4
puntano rispettivamente a `0x405C4`,
`0x3E208` e `0x3D594`. Un esito
positivo del callback azzera il
sottostadio `0x111C90` e incrementa
l'indice del dispatcher.

PASS nove contrasti MIPS incrociando
la fase a `0x111C6C` con tutti e tre
gli indici. Con callback controllati,
la scelta dipende solo dall'indice e
la fase non cambia nel dispatcher.
Il commit della fase 3 della 5G10.397
richiede quindi un ulteriore legame
con il sottostadio di battaglia prima
di essere esposto come inizio della
Battle Phase.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_398/`.

### 5G10.399 — Produttore di ingresso nella Battle Phase

REA collega lo stadio 22 a
`0x3E658 → 0x3A760`. All'indice
interno zero, la tabella `0x10AB3C`
seleziona `0x32920`. Se `0x31F00`
ritorna zero, `0x329EC` accoda
CMD 0x0F con il lato di turno
in bit 15. Il relativo consumer
della 5G10.397 scrive fase 3.
Se il controllo ritorna nonzero,
il ramo alternativo imposta
l'indice 13 e il flag `0x111CA4`,
senza accodare 0x0F.

PASS quattro prove MIPS sui due lati
con esito positivo e negativo del
controllo. Sono eseguiti i dispatcher
originali e il produttore; il test
cattura la coda e controlla le foglie
di regola e UI. Il confronto identifica
un ingresso effettivo di battaglia per
CMD 0x0F, separato dal writer diretto.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_399/`.

### 5G10.400 — Ingresso in Battle Phase esposto a Lua

`EVENT.BATTLE_PHASE_STARTED` (0x34 nel
broker) usa il sito `0xCD9EC → 0xD5B04`
di CMD 0x0F. REA conferma JAL
`0x0C0356C1` e delay NOP. Il broker
chiama una volta il consumer e accoda
solo se la fase passa a 3 da un valore
diverso e il lato di turno resta
valido e invariato.

Lua riceve `event.player` e
`event.type = "battle_phase_started"`.
Il test C/Lua copre commit, mancata
transizione e scrittura ripetuta.
I casi MIPS 5G10.397 e 5G10.399
verificano separatamente ammissione
del produttore e consumo nella FIFO.
Il writer diretto `0x463A4` resta
fuori dalla copertura di questo hook.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_command_queue_lifecycle_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_400/`.

### 5G10.401 — Writer diretto di fase nel parser di configurazione

REA identifica il confronto dei primi
cinque byte a `0x462E8` con la stringa
`Phase` a `0x10AB9C`. Il carattere
a offset 6 seleziona il ramo. Con B,
`0x463A4` scrive fase 3, `0x463B8`
imposta lo stadio 22 e `0x463C8`
imposta l'indice di battaglia a 1.
Questo ingresso è un'assegnazione
da testo e salta il produttore
`0x32920` all'indice zero.

PASS tre casi MIPS con testo
`Phase=B`, `Phase=D` e prefisso
errato. La fixture controlla il
confronto di prefisso e osserva le
scritture originali. Nessun caso
accoda CMD 0x0F. `BATTLE_PHASE_STARTED`
rimane quindi legato al commit del
comando nel percorso ordinario.
La raggiungibilità del parser da
altre modalità rimane separata.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA in `build/evidence/5g10_401/`.

### 5G10.402 — Produttori e commit di ingresso nelle Main Phase

REA conferma che lo stadio zero di
`0x3E208` accoda 0x0E da `0x3E324`
se la ricerca `0xDADC0` restituisce
zero e il flag letto da `0x3E258`
è azzerato. Lo stadio avanza a 1.
Nel percorso di fine battaglia,
stadio 22, `0x3E69C` accoda 0x10
dopo il ritorno positivo del
dispatcher interno e con
`0x111CA4` azzerato. Lo stadio
passa a 2. La 5G10.364 documenta
anche il produttore alternativo
di 0x10 a `0x11F4`.

PASS otto contrasti MIPS del producer
su entrambi i lati, con foglie
controllate. PASS 18 transizioni
via FIFO per 0x0E, 0x0F e 0x10
da fase 2, 3 o 4. I tre comandi
usano rispettivamente `0xCD9DC`,
`0xCD9EC` e `0xCD9FC` e scrivono
fase 2, 3 o 4 mantenendo turno e
lato. Anche qui un commit che
riscrive la fase corrente va
escluso da un trigger di ingresso.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA in `build/evidence/5g10_402/`.

### 5G10.403 — Trigger Lua di ingresso in Main Phase 1 e 2

| Evento | JAL originale | Fase dopo il commit |
|---|---|---|
| `MAIN_PHASE_1_STARTED` (0x35) | `0xCD9DC → 0xD5AFC` (CMD 0x0E) | 2 |
| `MAIN_PHASE_2_STARTED` (0x36) | `0xCD9FC → 0xD5B0C` (CMD 0x10) | 4 |

REA conferma i due delay NOP. L'installazione
dei due punti è indipendente. L'adattatore
condiviso con Battle Phase chiama prima il
consumer, verifica cambio effettivo e
validità del lato e accoda attraverso G1.
Lua riceve il lato in `event.player` e il
tipo `main_phase_1_started` o
`main_phase_2_started`.
La configurazione diretta via parser o
altre scritture resta fuori da questi siti.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_command_queue_lifecycle_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_403/`.

### 5G10.404 — Ingresso in End Phase esposto a Lua

REA identifica `0x3D6D0` come produttore di
CMD 0x11 allo stadio zero, con il lato in bit
15 quando il ramo a `0x3D6AC` è aperto.
Entrambi i rami azzerano i contatori interni
e proseguono allo stadio 1. Quattro prove
MIPS verificano l'accodamento sui due lati
e il ramo che salta il comando.

`EVENT.END_PHASE_STARTED` (0x37 nel broker)
osserva la JAL `0xCDA0C → 0xD5B14` (delay
NOP). L'adattatore condiviso chiama il
consumer e accoda l'evento dopo il cambio
alla fase 5 con lato valido e invariato.
Lua riceve `event.player` ed
`event.type = "end_phase_started"`.
La scansione G1 tardiva descritta nella
5G10.366 mantiene `EVENT.END_PHASE`.

PASS matrice FIFO di 32 combinazioni di
fase e regressione C/Lua su transizione
valida, scrittura ripetuta e fase errata.
PPSSPP non eseguito.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_command_queue_lifecycle_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_404/`.

### 5G10.405 — Produttori di ingresso in Draw e Standby

REA conferma che `0x3AB00` accoda
0x0C per il lato di turno, seguito
a `0x3AB24` da 0x28 con argomento
13. Il sottostadio `0x111C90` avanza
di uno. `0x40760` accoda 0x0D e
poi azzera i cursori a `0x111C94`
e `0x111C98` avanzando il sottostadio.
PASS quattro prove dei frammenti sui
due lati con endpoint FIFO controllato.

Nella matrice FIFO originale, 0x0C
passa da `0xCD9BC → 0xD5AEC`
e imposta fase 0. 0x0D usa
`0xCD9CC → 0xD5AF4` e imposta
fase 1. PASS 48 casi per sei
comandi e quattro fasi di partenza.
Le notifiche Lua esistenti sono
ancorate più avanti: `DRAW_PHASE`
a `0x3AFC8` e `STANDBY_PHASE`
alla scansione G1. Una nuova notifica
di ingresso deve preservare questa
distinzione, tenendo conto anche
del riuso di 0x0D nella preparazione
di modalità 3.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_405/`.

### 5G10.406 — Trigger Lua di ingresso in Draw e Standby

| Evento | JAL originale | Stato dello scheduler |
|---|---|---|
| `DRAW_PHASE_STARTED` (0x38) | `0xCD9BC → 0xD5AEC`, CMD 0x0C | Indice 1, sottostadio 1 |
| `STANDBY_PHASE_STARTED` (0x39) | `0xCD9CC → 0xD5AF4`, CMD 0x0D | Indice 2, sottostadio 1 |

REA conferma i delay NOP. I due hook
richiedono il contesto dello scheduler
del produttore ordinario prima della
chiamata, quindi verificano transizione
effettiva e lato stabile dopo il ritorno.
`event.player` contiene il lato di turno.
Restano disponibili i trigger `DRAW_PHASE`
e `STANDBY_PHASE` nei punti già documentati
del broker. La guardia distingue il
contesto, senza attribuire la provenienza
del pacchetto per ogni stato possibile.
La riattivazione dello scheduler dopo
l'apertura continua a richiedere verifica.

PASS C/Lua con indice incoerente,
mutazione valida, fase errata e
riscrittura. PASS regressioni MIPS.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`,
`python3 tests/test_native_command_queue_lifecycle_mips.py` e
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_406/`.

### 5G10.407 — La FIFO precede il callback di fase

REA conferma che il frame `0x483C4`
chiama `0xCE07C` a `0x48418`.
Se il pump rimane occupato, esce da
`0x48420`. Solo dopo la disponibilità
del pump la JALR `0x48444` richiama
la voce della tabella `0x10AC9C`.
La voce 1 punta a `0x4827C`, che
può raggiungere lo scheduler a
`0x483A8 → 0x481E0`.

PASS quattro casi MIPS di CMD 0x0C
e 0x0D sui due lati nel frame
originale. A `0xD5A94`, prima
della ripresa del callback, si
osservano ancora l'indice 1 o 2 e
il sottostadio 1 richiesti dai hook
5G10.406. La fixture prepara lo
stato del produttore e controlla
il corpo del callback `0x4827C`;
la precedenza e il commit usano
il binario originale.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.
Evidenze REA e log in `build/evidence/5g10_407/`.

### 5G10.408 — Regole native che saltano l'ingresso in battaglia

REA conferma il controllo `0x31F00`.
Prima usa `0x31F14 → 0xDADC0` con
lato, codice 11 e ID 5793. Se il
risultato è nonzero torna 1.
Altrimenti usa `0x31F30 → 0xDAFF0`
con lo stesso lato, codice 11 e
ID 5378, e converte il risultato
in booleano.

PASS sei casi MIPS su entrambi i
lati attraverso lo scheduler reale
e il controllo originale. Le due
ricerche di regola hanno risultati
controllati. Ciascuna regola attiva
impedisce l'accodamento di CMD 0x0F
e imposta il flag a `0x111CA4`.
Se entrambe sono inattive, il
comando è accodato una volta.
Questa prova riguarda il salto
della fase prima che inizi. La
negazione di un attacco dichiarato
richiede un percorso separato.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA e log in `build/evidence/5g10_408/`.

### 5G10.409 — BATTLE_PHASE_SKIPPED esposto a Lua

Il sito `0x3E658 → 0x3A760` usa
JAL `0x0C00E9D8` con delay NOP.
Il dispatcher esterno passa il
lato a `0x3E278`. L'hook preserva
la chiamata e il valore restituito.
Accoda solo per lato valido e
stabile con transizione
`(0x111C9C,0x111CA4) = (0,0) → (13,1)`.

`EVENT.BATTLE_PHASE_SKIPPED` (0x3A
nel broker) passa a Lua
`event.type = "battle_phase_skipped"`
e `event.player`. Il controllo
evita ripetizioni dopo l'uscita
dallo stadio zero. Riguarda il
frame a `0x3E658`; l'ingresso
alternativo a `0x119C` richiede
una verifica separata.

PASS MIPS sui controlli nativi di
regola e C/Lua su salto, passaggio
ordinario e ripetizione.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_409/`.

### 5G10.410 — Salto della Battle Phase nel dispatcher alternativo

REA conferma `0x119C → 0x3A760`
(JAL `0x0C00E9D8`, delay NOP).
Il sottostadio 2 di `0x10A8`
passa il lato in a0 dal delay
`0x10D8`. La prova MIPS esegue
l'intero ingresso fino al ritorno.

PASS sei casi con entrambi i lati
e le due ricerche di regola
controllate. Solo il percorso
ammesso accoda CMD 0x0F.
Ciascun rifiuto cambia indice
e flag da (0,0) a (13,1).

Aggiunto il secondo hook per
`BATTLE_PHASE_SKIPPED` con stato
di installazione indipendente.
Riusa la verifica di transizione e
preserva il risultato del dispatcher.
PASS C/Lua su entrambi i siti e
sul passaggio ripetuto tra i siti.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_410/`.

### 5G10.411 — Altri due ingressi al dispatcher di battaglia

REA conferma gli altri callsite verso
`0x3A760`:

| JAL | Provenienza osservata |
|---|---|
| `0x3A884` | Il primo passaggio di `0x3A7C8` inizializza indice 6 e sottostadio 1. La chiamata giunge al tick successivo. |
| `0x3EC4C` | Delay `0x02002021` passa s0. Il ramo precedente imposta indice 0 oppure indice 1 se `0x111C70 == 3`. |

PASS prove MIPS sui due lati per
inizializzazione e selezione dei
callback. Il test controlla i callback
interni per verificare la scelta.
Il percorso `0x3A884` nella sequenza
verificata non passa dal gate iniziale.
`0x3EC4C` può raggiungere `0x32920`
all'indice zero. La transizione
completa a (13,1) da questo ingresso
resta da verificare prima dell'hook.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.
Evidenze REA e log in `build/evidence/5g10_411/`.

### 5G10.412 — Terzo ingresso di BATTLE_PHASE_SKIPPED

REA conferma `0x3EC4C → 0x3A760`,
JAL `0x0C00E9D8`, delay `0x02002021`
che passa s0. PASS sei prove MIPS
con indice zero, entrambi i lati e
le due ricerche di regola controllate.
La transizione a (13,1) si osserva
per entrambi i rifiuti. L'ingresso
ammesso prosegue a indice 1 e
accoda CMD 0x0F. Il ramo di
inizializzazione all'indice 1 è
già verificato nella 5G10.411.

Aggiunto il terzo hook indipendente,
con la medesima verifica di lato di
turno e transizione. La regressione
C/Lua verifica consegna e rifiuto
del passaggio ripetuto dal terzo sito.
Il percorso a `0x3A884` resta
documentato come ingresso dallo
stadio 6 per la sequenza verificata.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.
Evidenze REA e log in `build/evidence/5g10_412/`.

### 5G10.413 — Verifica dell'attaccante dopo la finestra di risposta

REA ha disassemblato `0x34870–0x349D0`, `0x34928–0x34A90` e
`0x350B4–0x35228` del PRX EU. Nel terzo intervallo il percorso
legge lo slot da `0x10C5BC` e usa il lato in `s0`. Il gate
`0x35120` controlla la semiparola a `+0x38` del record. Se il
word di stato a `+0x40` ha il bit 1 o 5, azzera prima il bit 0
della semiparola. Il risultato zero porta a `0x35370`, quello
diverso da zero a `0x35128`.

La prova MIPS esegue le istruzioni originali da `0x350B4` con
`0x42BCC` controllato. Copre 20 combinazioni distribuite su
entrambi i lati, due slot, record vuoti e occupati e ciascuno dei
due bit di stato. Con valore 2 nella semiparola, mascherare il bit
0 lascia il ramo di prosecuzione. La condizione identifica la
disponibilità del record. Per attribuire una negazione esplicita
serve identificare il writer e confrontarlo con la rimozione
dell'attaccante.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.414 — Controllo indipendente del bersaglio dopo la risposta

REA `0x35368–0x35500`, evidenza locale
`build/evidence/5g10_414/exit.json`. Il ramo preso da `0x35120`
arriva a `0x35370`, che verifica anche il bersaglio. Un valore
nonzero a `0x10C5A8` porta direttamente a `0x35604`. Altrimenti il
lato è `s3 & 1`, lo slot proviene da `0x10C5C0` e si applica la
stessa maschera su occupazione e stato già osservata per l'attaccante.
Con record valido si raggiunge `0x353EC → 0xDF3F0` e seguono
confronti per ID della carta bersaglio. Con record non disponibile
si raggiunge `0x35604`.

PASS 24 contrasti MIPS su entrambi i lati e due slot. Coperti
record vuoto, presenza valida, bit di stato 1 e 5 singoli,
occupazione 2 con entrambi i bit impostati e salto con record valido.
Il blocco comune `0x35370` svolge quindi anche lavoro relativo
al bersaglio. La sua intercettazione da sola non identifica una
negazione esplicita da effetto.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.415 — Scritture del campo letto dal controllo del bersaglio

Il disassemblato REA locale completo della sezione eseguibile EU
(`build/evidence/5g10_415/global-writers.json`, evidenza
`ev_7382faa7ff08e91e64891f9b0afc34cf57062ffac2912eb8e10ca40b71b658af`)
contiene 14 store con displacement firmato −14936. Per ricavare
l'indirizzo assoluto occorre verificare la base `0x110000` per
ciascuno. La ricerca per displacement lascia fuori alias e indirizzi
calcolati. I siti sono `0x8868`, `0x8EE8`, `0x325E0`,
`0x3273C`, `0x32758`, `0x32AF0`, `0x33260`, `0x333C0`,
`0x334F0`, `0x33570`, `0x33744`, `0x33A30`, `0xCE38C`
e `0xCE6F0`.

A `0x33248`, `0xE6CE0(s1)` decide il ramo. Esito positivo
scrive 1 a `0x10C5A8` e 5 a `0x111CA0`, poi esce a
`0x33AA0`. Esito zero raggiunge `0x33278` senza quelle scritture.
Verificati entrambi gli esiti sui due lati in MIPS, con il callee
controllato. Il campo partecipa alla selezione del percorso di
battaglia. L'analisi del predicato `0xE6CE0` e del resolve di un
effetto nativo resta necessaria per attribuire una causa specifica.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.416 — Il ramo a stadio 5 include la scelta senza difensore

REA sul medesimo PRX EU, evidenza 5G10.415 a `0xE6BF4–0xE6D24`.
`0xE6CE0` chiama `0xE68E4` con il lato/slot ricevuto. Se il
risultato è zero restituisce zero. Altrimenti chiama `0xE6BF4`
con `1-lato` e inverte il booleano del risultato. La scansione
cerca nei cinque slot avversari via `0xDF3F0`. Salta ID 0 e 5710.
Salta anche ID 5069 quando `0xE411C(4340)` restituisce nonzero.
Un ID presente con stato che maschera l'occupazione fa invece
terminare la scansione con risultato 1.

PASS 14 prove MIPS da `0x33248` con entrambi i predicati superiori
originali e `0xE68E4`, `0xDF3F0` e `0xE411C` controllati.
Con attaccante ammesso e lato avversario vuoto, `0x10C5A8` passa a
1 e lo stadio a 5, anche in assenza di qualsiasi intervento di
un effetto di negazione. Il prossimo tracciamento della negazione
deve partire da un resolve nominativo, evitando questo ramo
come fonte generica dell'evento.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.417 — Produttori nominativi del comando di negazione

Il catalogo locale e il disassemblato REA EU identificano tre
righe G0 con resolve comune `0x85064`. Cilindro Magico (5124,
offset file `0x101D24`), Scudo Prosciugante (5994, `0x1037DC`) e
Lancia Incantata (4992, `0x101AE4`). Il resolve richiede
`(word[0x110444] & 3) == 2`, controlla l'operando via `0xA3174`,
legge lato e slot via `0xA30AC` e rilegge l'occupazione dello slot.
Per 5124 e 5994 controlla inoltre `0xE7FD8`. Se ammesso, chiama
`0xCD700(0x20 | lato<<15, slot, 0, 0)` rispettivamente a `0x85188`
e `0x851E4`. Il ramo 4992 raggiunge la routine LP senza accodare
0x20. Gli offset sono nel disassemblato REA della 5G10.415.

PASS 48 casi MIPS con callback originale, due lati, due slot,
tre carte e quattro condizioni dell'operando. La coda e gli helper
esterni sono controllati. Resta da eseguire il consumer del comando
0x20 e verificare dove il motore conferma la negazione e quali dati
fisici sono disponibili in quel punto.

Riproduzione: `python3 tests/test_native_attack_negation_producer_mips.py`.

### 5G10.418 — Commit nativo della negazione dell'attacco

La tabella a `0x10A21C + 0x20*4` contiene `0xCDAFC`, con
JAL `0x0C033B9F → 0xCEE7C` e delay NOP. Il consumer ricava il lato
dal bit 15 della semiparola a `0x10D0C0` e lo slot dalla semiparola
a `0x10D0C2`. L'helper chiamato a `0xCEEE8 → 0xE7400` aggiorna
il word `+0x40` dello slot fisico. Imposta bit 21 a `0xE7450`
e aggiunge bit 22 o 23 a `0xE7480` in base al valore precedente
del bit 22. Il consumer azzera inoltre bit 1 di `0x110444` e
libera il comando attivo a `0x10D8CC`.

PASS dodici prove MIPS del consumer diretto su due lati, due slot e
tre stati iniziali. Incluso il percorso con bit 21 già impostato.
Usati ID di carta e pubblicazione esterna controllati. Le prove
verificano inoltre la selezione dello stadio 11 con sottostadio 0
quando `0x111C7C` è zero. Evidenza REA nel disassemblato 5G10.415.

`0xE7400` ha anche un caller a `0xCEB58`. La JAL specifica a
`0xCEEE8` è un punto d'integrazione candidato per il comando 0x20.
La prova non verifica l'identità al passaggio attraverso la FIFO
né l'ammissione G1. La ripetizione deve essere valutata anche
quando l'operazione aggiunge un bit senza cambiare bit 21.

Riproduzione: `python3 tests/test_native_attack_negation_producer_mips.py`.

### 5G10.419 — La FIFO conserva le coordinate di 0x20

Il percorso originale `0xCD700 → 0xCE07C → 0xCD8C4 → 0xCDAFC →
0xCEE7C → 0xE7400` consuma un pacchetto di otto byte con quattro
halfword: `0x20 | lato<<15`, slot, zero, zero. Il pacchetto non
contiene il descrittore fisico originale. Le istruzioni del
consumer sono nel disassemblato REA EU della 5G10.415.

PASS otto casi FIFO su due lati e due slot, con e senza sostituzione
sintetica del descrittore dopo l'accodamento. La sostituzione conserva
l'ID e cambia la chiave. In entrambi i casi il consumer imposta
i bit 21 e 22 sul record dello slot. Il test controlla gli endpoint
esterni e dimostra il comportamento del consumer con lo stato
predisposto. La raggiungibilità della sostituzione durante un duello
resta da verificare.

Per un trigger sul soggetto originale occorre correlare l'operando
verificato nel resolve con la consegna del pacchetto oppure trovare
un commit precedente con identità documentata. Provare anche
l'altro ramo nativo `0xCEB58`, che condivide lo stesso writer.

Riproduzione: `python3 tests/test_native_command_queue_lifecycle_mips.py`.

### 5G10.420 — Controprova sul writer condiviso

Dal disassemblato REA EU della 5G10.415, la voce di dispatch per
CMD 0x1B punta a `0xCDAAC` (JAL `0x0C033ABF → 0xCEAFC`).
Il consumer legge il terzo halfword del pacchetto a `0x10D0C4`.
Con valore nonzero chiama `0xE7400` a `0xCEB58` (delay slot
`move a0,s1`), con lo stesso lato e slot ricavati dal pacchetto.
Con zero salta la chiamata e azzera il bit 22 a `0xCEC44`.

PASS 12 casi MIPS su entrambi i lati, slot 0 e 4 e argomenti
0, 1 e 2. Con bit 22 preimpostato l'argomento zero lo cancella.
Gli argomenti 1 e 2 lasciano impostati i bit 21, 22 e 23.
ID carta controllato e comando attivo liberato in ogni caso.

Controesempio statico: il ramo iniziale del dispatcher di attacco
`0x349D8–0x34A48` accoda CMD 0x1B con terzo halfword 1 a
`0x34A20` usando lato e slot dell'attaccante. Quindi il writer
`0xE7400` e i suoi bit sono condivisi con la progressione
ordinaria della battaglia. Il sito del consumer 0x20 e i suoi
producer nominativi distinguono il percorso di negazione.
L'identità fisica resta da correlare tra producer e consumer.

Riproduzione: `python3 tests/test_native_attack_negation_producer_mips.py`.

### 5G10.421 — ATTACK_NEGATED esposto a Lua

Il hook opzionale a `0xCDAFC` verifica JAL rilocata verso
`0xCEE7C` e delay NOP. Chiama il consumer originale una volta.
Per CMD 0x20 attivo acquisisce l'identità del mostro scoperto
nello slot del pacchetto. Pubblica dopo che il consumer ha liberato
il comando, con identità e visibilità confermate. Usa un payload
fisico per richiesta G1 e il codice plugin `0x3B`.
In Lua `event.type` vale `attack_negated`, `event.player` indica
il lato del soggetto e `event.card` porta il riferimento alla
carta fisicamente marcata al consumo. La FIFO conserva solo
coordinate, quindi questo contratto descrive il commit sul
record effettivo e non identifica la carta selezionata all'origine
se è stata sostituita prima del consumo.

Il fixture C/Lua verifica consegna, comando trattenuto, cambio
di seriale a ID uguale durante il consumer, opcode 0x1B e carta
coperta. Verifica anche il rifiuto di un delay slot diverso.
I test MIPS delle 5G10.417–420 coprono i percorsi originali.
PPSSPP non eseguito.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.422 — Commit del frame di risoluzione riprodotto

Il disassemblato REA EU mostra `0x2F9BC → 0x2F7B8` nel ramo
del bit 6 di `0x10C9D1`. Il dispatcher `0x49744` può essere
richiamato in più tick per lo stesso record. Quando restituisce
zero lo stadio locale diventa 2 e il bit rimane impostato fino
al tick successivo. A stadio 2, `0x2F898 → 0xEFA80` riceve
`(0x19, -1, record, 24)` per cursore 0 e
`(0x19, -1, record_precedente, 48)` per cursore positivo.
Al ritorno del sottopercorso, `0x2F9EC` azzera bit 6
preservando gli altri bit.

PASS sei prove MIPS sul parent e sottopercorso originali,
con cursore 0, 1 e 3 e con completamento immediato o differito.
Verificati lunghezza, indirizzo e contenuto del frame, un solo
invio e assenza di dispatch dopo il completamento. Gli endpoint
`0x49744` e `0xEFA80` rimangono controllati. Il percorso
corrisponde al replay di una risoluzione avviato da CMD 0x18.
Per estendere `CHAIN_LINK_RESOLUTION_ENDED` occorre verificare
la relazione tra il record riprodotto e il commit del frame
ordinario, incluso il rischio di doppia consegna.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.

### 5G10.423 — Il ricevente può chiudere senza il callback locale

Dal disassemblato REA EU (evidenza 5G10.415), a `0x4D1EC`
lo stadio 6 chiama `0x49B6C`. Con modalità `0x111C7C`
nonzero, il predicato confronta la word `0x10C084` con
il lato del contesto XOR bit 6 del byte a contesto+3.
Se diversi, il ramo `0x4D1F4` salta la JAL intercettata
dal plugin a `0x4D200`. Lo stadio passa comunque a 7
quando il consumer CMD 0x19 ha già azzerato `0x10CF88`.

PASS otto prove MIPS con il consumer originale, il predicato
originale e le due varianti di stadio 6, a profondità 1 e 2
per entrambi i lati. L'ingresso nel dispatcher locale è
osservato soltanto nel ramo non differito. Il trasporto,
il dispatcher e memcpy rimangono controllati. Il risultato
identifica un percorso senza copertura dell'hook ordinario.
Per il ricevente, il commit candidato è la transizione
6→7 dopo un frame valido. Un solo controllo della fase
potrebbe includere anche la risposta di rifiuto senza payload
(documentata in NATIVE_RESOLVER_COMMAND_REPLAY.md).

Riproduzione: `python3 tests/test_native_resolver_command_replay_mips.py`.

### 5G10.424 — Lunghezza effettiva e risposta di rifiuto nel replay

REA (disassemblato 5G10.415) localizza le due copie a
`0xF037C` e `0xF03B0`, entrambe JAL `0x0C03DD94` verso
`0xF7650` con `a2=48` o `24` impostato nel delay slot.
Queste dimensioni indicano la quantità copiata e provengono
dalla profondità, mentre la lunghezza ricevuta è restituita
da `0xEFB4C → 0xF69F8` in `v0`. `0xEFB94 → 0xEF910`
preserva `v0` fino all'ingresso in CMD 0x19.

PASS sei contrasti MIPS in stadio 6 differito su profondità
1 e 2. Risposta senza payload, frame corto di due byte e
frame intero fanno tutti avanzare allo stadio 7. Solo gli
ultimi due raggiungono memcpy e il frame corto incorpora
due byte sintetici residui dal buffer del fixture. Il caso
corto è un controllo, senza conclusioni sulla raggiungibilità
in gioco. Un hook Lua in questo percorso richiede sia
provenienza CMD 0x19, sia lunghezza effettiva 26/50,
oltre al confronto dell'identità prima e dopo la ricezione.
Hook di copia o transizione usati da soli perderebbero
l'informazione necessaria per discriminare i tre casi.

Riproduzione: `python3 tests/test_native_resolver_command_replay_mips.py`.

### 5G10.425 — Confine sincrono della ricezione

Dal disassemblato REA EU della 5G10.415, `0x48400` è l'unica
JAL diretta a `0xEFB1C`. Il callsite, JAL `0x0C03BEC7`
con delay NOP, è nel tick `0x483C4`, dietro il gate
`0x111C7C != 0`. Dopo il ritorno nonzero esegue la
FIFO `0xCE07C` e, se questa restituisce zero, la callback
indiretta dello stadio a `0x48444`. Se la FIFO restituisce
nonzero, la callback resta per un tick successivo.

PASS quattro prove MIPS con ricezione originale, frame
completo o rifiuto senza payload, FIFO libera o occupata.
La FIFO vede già lo stato dopo la ricezione. La callback
del frame, quando chiamata, vede lo stesso stato. Rimangono
controllati trasporto, memoria copiatrice, FIFO e callback
esterna. Quindi un'osservazione sincrona limitata al ritorno
di `0xEFB1C` può verificare il commit del record prima di
ulteriori mutazioni. Per avere la lunghezza effettiva serve
anche osservare il ritorno di `0xF69F8` nel medesimo perimetro.
Il ritorno di `0xEFB1C` da solo vale 1 per entrambi i messaggi.

Riproduzione: `python3 tests/test_native_resolver_command_replay_mips.py`.

### 5G10.426 — Fine risoluzione nel ricevente differito

Il plugin usa il trigger Lua esistente `CHAIN_LINK_RESOLUTION_ENDED`
anche al ritorno del ricevente `0x48400 → 0xEFB1C`. Un secondo
hook a `0xEFB4C → 0xF69F8` preserva il delay slot
`0x2484C6D0` e il valore restituito. La lunghezza e il codice
sono raccolti entro la sola chiamata del ricevente. Entrambe le
JAL sono verificate dopo la rilocazione e il secondo fallimento
ripristina la prima patch.

Il trigger richiede stadio 6 con fase nonzero, ramo differito
secondo i campi di `0x49B6C`, CMD 0x19 e lunghezza 26/50
coerente con il numero di record copiati. Dopo la chiamata
richiede fase zero, stesso stadio e profondità, stesso ID,
`source_event` e seriale. Usa il payload già adottato dal
broker di catena. La fase azzerata impedisce una seconda
consegna al ricevente sullo stesso frame. Il ramo locale
continua a pubblicare alla risoluzione ordinaria.

I test C/Lua coprono la consegna e i rifiuti per lunghezza,
opcode, seriale, ramo locale e fase già completata. Verificano
ripristino della prima patch se il secondo delay slot non
corrisponde. Prove MIPS separate percorrono il codice originale
con backend controllato. Restano da verificare il caso di
trasporto reale e il producer che invia il frame sull'altro lato.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_resolver_command_replay_mips.py`.

### 5G10.427 — Selezione del tick che esegue il replay

Il disassemblato REA EU della 5G10.415 collega
`0x4827C → 0x48398 → 0x2FA00 → 0x2F8B0`. Con i
controlli precedenti liberi, confronta a `0x48388–0x48390`
la word `0x10C088 + 4*lato_di_turno` con 2.
Con valore 2 entra nel percorso di replay. Con valore
0 chiama invece `0x481E0` a `0x483A8`. Nel ramo di
replay, il bit 6 di `0x10C9D1` abilita
`0x2F9BC → 0x2F7B8` e quindi il dispatcher diretto a
`0x2F84C`, quando lo stadio locale è 0 o 1.

PASS otto prove MIPS con i due lati, due route e bit 6
presente o assente. Il percorso usa istruzioni originali
per scegliere e avanzare il replay. Prerequisiti del tick
e chiamata di risoluzione sono controllati. Le due route
sono esclusive nel singolo tick. La prova lascia aperto
un eventuale cambio di route tra tick dello stesso anello.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.

### 5G10.428 — La route del mittente è modificabile tra tick

Il disassemblato REA EU 5G10.415 individua `0xF6EDC(a0,a1)`
come setter di `0x10C088 + 4*a0`. Il suo delay slot a
`0xF6EF0` esegue `sw a1,0(v1)`. Il censimento diretto non
trova JAL a questo entry point, che compare come word nel
PRX a offset file `0xFCCC8` e `0x158610`.

PASS due prove MIPS con invocazione controllata del setter,
una per lato. Un primo tick con route 2 passa da `0x2F84C`
e lascia replay in stadio 1 e bit 6 attivo. Il setter porta
la route a 0. Il tick successivo va a `0x483A8` preservando
stadio 1 e bit 6. La prova attribuisce il cambio al setter
originale e lascia aperto chi lo invoca in gioco e in quale
fase. Un hook mittente non può usare la sola route del tick
come garanzia di esclusività per tutta la risoluzione.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`.

### 5G10.429 — Provenienza intermodulo della route del giocatore

L'export `libduel_eng` indice 34 associa NID `0x5A41E0A6`
a VA `0xF6EDC`. Il riferimento a offset file `0xFCCC8`
è l'indirizzo nella tabella export. L'altro match a `0x158610`
è un campo nella sezione `.rel.text`, non una seconda voce
di dispatch. I descrittori di import verificati individuano
tre stub e i seguenti siti JAL:

| Modulo | Stub | Callsite diretti osservati |
|---|---|---|
| libduel_mgr | `0x141FC` | `0x19E4`, `0x19F4`, `0x1A28`, `0x1A3C`, `0x301C`, `0x3048`, `0x3058`, `0x3068`, `0x3088`, `0x3098` |
| libtutorial | `0x9BB4` | `0xC10`, `0xC24`, `0x5140`, `0x514C`, `0x57A8`, `0x5904`, `0x5910` |
| libduel_draw | `0x65B60` | `0x2624`, `0x2630` |

REA conferma che il ciclo del manager a `0x19C4–0x1A50`
sceglie 0, 1 o 2 per lato. I due siti del draw a
`0x2624/0x2630` impostano 0 per il lato 0 e 1 per il lato 1.
Il frammento tutorial `0x5140/0x514C` imposta 0 e 3.
Queste sono chiamate al setter in moduli originali.
La durata rispetto al singolo anello richiede ancora il
contesto dei chiamanti, in particolare il secondo blocco
del manager e i siti rimanenti del tutorial.
Evidenze REA locali: `build/evidence/5g10_429/`.

### 5G10.430 — Seconda assegnazione nel manager

REA locale (`build/evidence/5g10_430/`) collega i sei siti
`0x301C–0x3098` alla funzione `0x2F84`. Il frammento
`0x3000–0x30A4` sceglie la route in base all'esito di
`0x1319C`, al confronto del lato con `0x140DC` e al
mezzo word di configurazione puntato da `s2`. Con il primo
esito positivo, un lato diverso riceve 2, mentre il lato
uguale riceve 2 per configurazione 0, 0 per 1 e 1 negli altri casi.
Con il primo esito zero, la soglia 2 della configurazione
decide tra 0 e 1. PASS 12 casi MIPS, con gli import controllati.

Nel tutorial il sito `0x57A8) imposta la coppia (1,1).
È seguito da una scrittura a `s0+0x37A4` e dalla chiamata
`0x3EAC`. I siti `0x5904/0x5910` impostano (0,0) e (1,3).
La presenza di più scritture native impedisce di assumere
immutabilità per tutto il duello. La prova lascia aperta
la lifetime rispetto a un anello già pendente.

Riproduzione: `python3 tests/test_native_manager_chain_route_mips.py`.

### 5G10.431 — La notifica 5 avvia la riassegnazione nel manager

REA in `build/evidence/5g10_431/` collega il dispatcher
`libduel_mgr:0x45E8` alla JAL `0x4670 → 0x2F84` tramite
la voce 5 della tabella a VA `0x15F48`. La notifica è letta
tramite lo stub `0x14294`, NID `0x04F712B8`, che risolve a
`libduel_eng:0xF7610`. Questo getter copia quattro word da
`0x112814`; `0xF7588` è un writer di quel record. REA
identifica una pubblicazione di notifica 5 a
`libduel_eng:0xD5A30 → 0xF7588` nel consumer di cambio turno
`0xD5974`. Il 5 appartiene al canale delle notifiche del
manager, separato dai codici G1.

PASS quattro contrasti sul branch originale del manager
per 4, 5, 6 e valore fuori tabella 75. Solo 5 chiama
`0x2F84`; il getter e il callback sono controllati.
Il percorso collega la riassegnazione osservata al cambio
turno. La prova non stabilisce che tutti i writer e i
callsite del tutorial abbiano la stessa durata.

Riproduzione: `python3 tests/test_native_manager_chain_route_mips.py`.

### 5G10.432 — Negazione dell'anello precedente nel replay ricevuto

Esteso `CHAIN_LINK_NEGATED` al frame differito completo
di 50 byte. Il sito REA `0xF037C` copia gli ultimi due
record da `0x10C6D2`. Il broker confronta il precedente
prima e dopo il consumer, verificando ID, source event e
seriale. Emette la negazione solo per la transizione
0→1 del bit 1 in runtime flags e quando è verificato
il completamento del record corrente. La coppia di hook
si installa anche con sole sottoscrizioni alla negazione.

Quattro casi aggiunti al fixture C/Lua coprono negazione
con identità stabile, bit invariato, seriale precedente
sostituito con stesso ID e frame corto. Il Lua di prova
respinge il completamento del record corrente quando
la sua identità pubblica è assente. Il consumer originale
sul MIPS resta verificato separatamente con endpoint
di trasporto controllati. Il payload può attestare solo
la negazione dell'anello precedente, perché il frame
non trasporta eventuali antenati più remoti.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_resolver_command_replay_mips.py`.

### 5G10.433 — Trigger sul dispatcher del mittente

Hook opzionale a `0x2F84C`, JAL originale `0x0C0125D1`
verso `0x49744`. Il delay `0xAC44CE6C` conserva la
scrittura del contesto corrente a `0x10CE6C`. Il wrapper
condivide il broker del percorso ordinario e lascia al
codice nativo le transizioni di stadio e l'invio del frame.
Il broker richiede il record in cima alla catena, profondità
e identità stabili. Pubblica `CHAIN_LINK_RESOLUTION_ENDED`
solo al ritorno zero del dispatcher e rileva anche le
transizioni dei flag di negazione sui record precedenti
come nel percorso ordinario.

Il percorso originale avanza allo stadio 2 al ritorno
zero e al tick successivo invia il frame senza ripetere
il dispatcher. La prova C/Lua distingue ritorno pendente,
record fuori dalla cima e completamento. Rimane da
verificare in gioco la raggiungibilità di una doppia
esecuzione nativa dello stesso anello dopo un cambio di
route contemporaneo, ipotesi fuori dai replay controllati.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.434 — Sostituzione del soggetto nel mover marcato

REA EU, disassemblato 5G10.415, mostra un ingresso ricorsivo
a `0xC96B0 → 0xC9564`. Sul ramo con bit 1 di `s2`
attivo, `0xC967C → 0xD9CB8` controlla l'ID 6181, la
Piattaforma di Supporto per Mezzi Pesanti. Esito positivo
chiama `0xDA7EC(lato,slot,1)`. Il byte basso del risultato
diventa il lato e il byte seguente lo slot della chiamata
ricorsiva, con destinazione 14 e flag 2. Il percorso
esterno restituisce zero anche se quello ricorsivo
restituisce uno.

PASS otto contrasti MIPS su due lati, flag marcato o
ordinario ed esito del predicato positivo o negativo.
Predicato, lookup e chiamata ricorsiva sono controllati.
Verificati argomenti esatti e ritorno esterno. L'identità
da usare per il commit resta quella del soggetto trasferito.
Osservare soltanto il ritorno o l'argomento iniziale del
mover perderebbe la sostituzione. Resta da verificare
la catena di ammissione originale della carta 6181.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.435 — Due produttori specifici di movimento marcato

Nel disassemblato REA EU, `0xC8D40 → 0xC9564`
seleziona slot occupati con ID 6087 o 6088 e passa
destinazione 15 e flag 2. Il delay slot conserva
`t0=s2`. A `0xC8FF4 → 0xC9564`, una seconda
scansione seleziona gli ID 5224 e 5271–5274 quando
occupati. Passa destinazione 14, flag 2 e `t0=5224`
nel delay slot. Entrambi i siti hanno opcode
`0x0C032559`.

PASS 28 casi MIPS con due lati, slot occupati o
vuoti, ID ammessi e ID estraneo. I frammenti eseguono
verifiche e passaggio argomenti originali con mover
controllato. Il valore `t0` differisce fra i due
produttori. Resta da verificare come viene conservato
nel mover e se attesta la causa dopo l'accodamento.
Il bit 15 della partenza da solo copre entrambe le
destinazioni e il caso di sostituzione 5G10.434.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.436 — L'ID di origine resta disponibile al notificatore interno

Nel disassemblato REA EU, `0xC95E0` copia `t0` in `s1`.
`0xC9D00 → 0xC55DC` lo passa in `a2` nel delay slot
`0xC9D04`. `a3` include il bit `0x80000` quando quello
stesso ID è nonzero. `0xC55DC` salva `a2` a `sp+208`.
Tra le riletture osservate, `0xC6034` passa l'ID a
`0xFC150`, `0xC6344` lo confronta con l'ID soggetto e
`0xC7144/0xC7158` lo passano alle funzioni di categoria.

PASS 12 prove MIPS del mover con lato, destinazione 14/15
e origini 0, 5224 o 6089. Con gli import controllati,
per ciascuna coppia lato/destinazione il pacchetto di
otto byte e il payload di notifica 0x1B sono identici
tra le origini, ma gli argomenti del helper distinguono
sia l'ID sia la presenza della sorgente. Il helper
rimane controllato nella prova. Il sito è candidato
per conservare la provenienza prima del commit. Serve
ancora correlare la singola richiesta con la FIFO.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.437 — Richieste terminali del notificatore interno

Nel disassemblato REA EU di `0xC55DC`, il codice base in
`sp+112` è 0x16 se il bit 0 del byte a `sp+218` è uno,
e 0x1B altrimenti. La selezione terminale
`0xC76EC–0xC77C0` usa `s0`: valore 1 chiama
`0xC7768 → 0x49E40` con gruppo 2, valore 3 chiama
`0xC77BC → 0x49E40` con gruppo 1. Entrambe le chiamate
passano il seriale in `a1` e la word a `sp+216` in
`a2`. L'ID di origine in `sp+208` non viene caricato
in questi due costruttori.

PASS otto casi MIPS con stati interni 0–3 e codici 0x16
e 0x1B. Stato 1 usa il lato in `s3` e il nibble del
payload ai bit 19–22. Stato 3 usa il lato in `s5` e lo
slot in `s7`. Stati 0 e 2 saltano la coda terminale.
La prova entra con stack e registri predisposti. Per i
rami terminali, il punto di richiesta non conserva
l'origine. Restano da verificare gli altri produttori
G1 del helper e la provenienza degli stati `s0`.

Riproduzione: `python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.438 — Richiesta di distruzione disponibile in Lua

`EVENT.DESTRUCTION_REQUESTED` (broker `0x3C`) usa il sito
nativo `0xC9D1C → 0xA9E94`. Il percorso richiede notifica
0x1B con bit 15 attivo, chiave fisica valida e soggetto
scoperto. La pubblicazione nativa viene chiamata una sola
volta. La richiesta G1 conserva l'istanza in `event.card`,
`event.destruction_marked=true` e la destinazione richiesta
14 o 15, quando presente. Il sito 0x16 di battaglia resta
separato. Il caso di sostituzione segue l'istanza che arriva
alla notifica.

Il trigger attesta la richiesta mentre la carta è ancora
sul terreno. Il commit della zona resta osservabile tramite
i trigger di arrivo. L'ID di origine non viene trasmesso.
Una sottoscrizione a entrambi i simboli può osservare sia
`FIELD_DEPARTURE` sia `DESTRUCTION_REQUESTED` per questa
partenza, attraverso richieste G1 distinte.

Il fixture C/Lua copre marcatura positiva, bit assente,
seriale errato, filtro di destinazione e coesistenza con
la notifica di campo. La matrice MIPS esegue separatamente
i producer, i consumer e le controprove di provenienza.

Riproduzione: `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.439 — Attivazione Magia/Trappola accettata in catena

`EVENT.SPELL_TRAP_ACTIVATED` (broker `0x3D`) riusa il
commit verificato del selettore. REA e MIPS delle 5G10.329–332
collegano la conferma con source group 0 alla carta Magia o
Trappola che entra in catena. Il ramo con carta già attiva
usa gruppo 3 nella conferma verificata. Il nuovo trigger
richiede gruppo 0, slot 5–10, sorgente visibile e identità
fisica verificata. `event.card_category` vale `"spell"` o
`"trap"`. La categoria è verificata sia al producer sia alla
cattura del payload C/Lua. Un payload con solo il giocatore
è respinto.

Il fixture copre Magia, Trappola, gruppo 3, copia con
seriale sostituito e Trappola coperta. Il contratto è
l'attivazione come carta sul percorso di accettazione
G0 studiato. Rimangono da studiare le attivazioni
fuori da questi siti e la copertura di meccaniche con slot
speciali. Sottoscrivere anche CHAIN_LINK_ACCEPTED
produce due osservazioni semanticamente distinte.

Riproduzione: `python3 tests/test_native_spell_trap_activation_promotion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.440 — Attivazione dell'effetto su Magia/Trappola già attiva

`EVENT.SPELL_TRAP_EFFECT_ACTIVATED` (broker `0x3E`)
riusa il commit del selettore e la categoria nativa.
Richiede source group 3, slot 5–10 e identità visibile
con ID e seriale corrispondenti. Il REA delle 5G10.329–330
mostra che la conferma `0x2FA20` seleziona gruppo 3
quando lo stato a record+8 è già impostato. Il ramo
per lo stato zero usa gruppo 0 e corrisponde al
simbolo `SPELL_TRAP_ACTIVATED`.

Lua riceve `event.type="spell_trap_effect_activated"`,
`event.card`, `event.player` e `event.card_category`.
Il test C/Lua confronta G0, G3 e G2 con la stessa
carta e identità. G2 resta coperto soltanto dal trigger
generico se l'accettazione è visibile. La prova MIPS
distingue la generazione dei gruppi nel producer
verificato. La copertura riguarda il selettore nativo
agganciato e non un inventario esaustivo di procedure
off-field o continue.

Riproduzione: `python3 tests/test_native_direct_resolution_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.441 — Prova di trasporto oltre il catalogo a sei bit

Il catalogo attuale occupa i codici 0x01–0x3E.
Il broker legge sei bit in `source_event`; l'ABI Lua
attuale usa una singola maschera da 64 bit. La mappa
REA di `0x49E40 → 0x49BB0` e `0x4DE54` mostra
un payload indipendente a record+20 che sopravvive
alla promozione.

PASS otto prove MIPS con codice candidato 0x3F,
due lati, byte alto di payload 0xE0/0xEF e condizione
controllata che accetta o respinge. La condizione
legge il codice 0x3F, gruppo 1, seriale titolare e
payload completo. Se accettato, il record di 24 byte
arriva identico nella catena attiva. I tag sono dati
di prova. Prima di assegnarli occorre censire collisioni
native dirette e indirette, verificare il trasporto
differito e distinguere codice su filo da ID logico
nelle maschere Lua e nel broker. Il nuovo schema
dovrà mantenere i payload esistenti invariati.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.

### 5G10.442 — Trasporto differito del codice candidato

Le evidenze REA in NATIVE_G1_QUEUE_LIFETIME.md identificano
la serializzazione `0x49C48–0x49C78` e il consumer
`0xEFEE0–0xEFF20` per CMD 0x14. In quattro prove MIPS,
`0x49E40` ammette una richiesta con codice 0x3F e
l'inserimento differito consegna al serializer i 12 byte
previsti, senza creare un record locale. Passato lo stesso
payload al ramo ricevente originale, la coda acquisisce
un record con codice, titolare, seriale e payload invariati.
Verificati entrambi i lati e due tag candidati. L'ammissione
per la riga e la consegna del buffer sono controllate.
La prova lascia invariato il formato originale e non
stabilisce assenza di collisioni nel catalogo nativo.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.

### 5G10.443 — Candidati a collisione sui JAL diretti

L'inventario hash-gated di `0x49E40` trova 146 JAL
diretti. La ricostruzione locale identifica il codice
di 60. Nessuno dei valori interamente ricostruiti è
0x3F. Confrontando i bit noti dell'header con
`0x7E200000` sotto maschera `0x7EE00000`, restano
77 siti compatibili. Aggiungendo il confronto del byte
alto del payload con 0xE0 o 0xEF ne restano 39 per
entrambi i tag. Sono candidati per insufficienza di
informazione, non produttori confermati. La lista è
in `build/evidence/5g10_443/candidates.json`.

Il disassemblato REA 5G10.415 conferma, ad esempio,
che immediati 63 a `0x414A8`, `0x417B4` e
`0xC30DC` alimentano `0xCD700`, la coda dei
comandi, separata dalla coda G1. Le 5G10.218/219,
236 e 437 identificano inoltre come 0x12, 0x16
o 0x1B alcuni siti della lista conservativa. I
trasferimenti indiretti e i costruttori che entrano
direttamente in `0x49BB0` restano fuori da questa
conta. Il valore 0x3F resta un candidato.

Riproduzione: `python3 scripts/codex/inventory_native_events.py --original originals/gmodule/libduel_eng.prx`.
Per filtrare una coppia valore/maschera, usa
`((known_value ^ value) & known_mask & mask) == 0`.

### 5G10.444 — Provenienza dei campi dinamici nel gruppo di uscita

REA EU 5G10.415 mostra che `0xC56FC/0xC5704` scrivono
i soli valori 0x16 e 0x1B in `sp+112`. A
`0xC669C`, `0xC67A4`, `0xC68AC`, `0xC6A04`,
`0xC6AF0`, `0xC6C70`, `0xC6D10` e `0xC77BC`
il campo codice dell'header deriva da quelle riletture
e da una maschera `0x7E000000`. Gli OR successivi
aggiungono lato, gruppo, slot o ID. Nel caso `0xC6D10`,
`0xC6CAC` rilegge l'header parziale a `sp+64`,
scritto dal costruttore comune a `0xC6BF4`.

Esclusi anche `0x34658/0x34848` (0x12) e
`0x37FEC` (0x16) tramite le prove MIPS 218/219 e 236.
Restano 28 candidati diretti per tag. La lista aggiornata
e i siti rimossi sono in
`build/evidence/5g10_444/remaining.json`. La riduzione
non copre eventuali ingressi indiretti o riferimenti al
costruttore che saltano la coda normale.

Riproduzione: inventario della 5G10.443, confronto con
le letture REA sopra e
`python3 tests/test_native_effect_destruction_notification_mips.py`.

### 5G10.445 — Codici del costruttore di osservatori di evocazione

Nel disassemblato REA EU, `0x20844–0x208B4` seleziona
6, 7, 8 o 9 in `s4` in base ai tre bit bassi di
`0x10D0BB`, al bit 5 del descrittore per modo 1 e
alle query `0xFC168/0xFC1D8` per modo 2.
PASS 48 prove sul frammento originale. Le query sono
controllate e la prova si ferma al join `0x208B8`.

Otto costruttori successivi usano quel valore per i
bit 25–30 dell'header: `0x209E0`, `0x20B2C`,
`0x20CB8`, `0x20DE0`, `0x20EF4`, `0x20FF4`,
`0x210E8`, `0x211CC`. Dal disassemblato di
`0x34744–0x3475C` è inoltre verificabile che il
payload di `0x34758` è un booleano invertito,
quindi non ha alcuno dei byte alti candidati.
Dopo queste esclusioni rimangono 19 callsite diretti
per tag (`build/evidence/5g10_445/remaining.json`).
Il mapper identifica i codici nativi e lascia aperta
la semantica di ogni singolo produttore.

Riproduzione: `python3 tests/test_native_phase_position_dynamic_codes_mips.py`.

### 5G10.446 — Ultimi prefissi dei JAL diretti a 0x49E40

Il disassemblato REA EU 5G10.415 collega i 19 candidati
residui ai prefissi seguenti. Il campo codice viene
mantenuto attraverso registri salvati o copie sullo stack.
Slot e ID sono aggiunti nei bit bassi.

| JAL | Prefisso o sorgente del campo codice |
|---|---|
| `0x1F2D8` | `0x1F240`, codice 7 conservato in s2 |
| `0x36464`, `0x370A8` | `0x36440`, `0x36BDC/0x36D44`, codice 0x15 |
| `0x38794` | `0x38764`, codice 0x16 |
| `0xBA624`, `0xBACCC` | `0xBA564`, `0xBABF0`, codici 0x1D e 8 |
| `0xBDB0C`, `0xBDBC8`, `0xBDC4C`, `0xBDD74`, `0xBDE08`, `0xBE0A4`, `0xBE170` | prefissi `0x1E20` in `0xBDA9C/0xBDB58/0xBDCE8/0xBE03C/0xBE108`, codice 0x0F |
| `0xBE708`, `0xBE788`, `0xBE8B8`, `0xBEF28` | prefissi `0x3250/0x3220/0x384E`; per `sp+52` vedere `0xBE428` e `0xBECD0`. Codici 0x19/0x1C |
| `0xC1A6C`, `0xC3DF0` | `0xC1A14`, `0xC3D84`, codici 0x18 e 0x1A |

Confronto delle JAL e dei prefissi verificato sui byte
originali in `build/evidence/5g10_446/prefixes.json`.
Chiusa la lista dei candidati diretti derivata dalla
5G10.443. Rimangono fuori da questo censimento le
chiamate indirette, le tail call e gli ingressi diretti
a `0x49BB0`. L'evidenza qui è statica.

### 5G10.447 — Ingressi alternativi della coda

REA EU e confronto dei byte di `.text` trovano due
tail call a `0x49E40`: `0x317E0` e `0x31808`.
Entrambe azzerano il payload nel delay slot. I loro
prefissi `0x0050/0x004E` non impostano il codice 0x3F.
L'unico salto diretto a `0x49BB0`, `0x4A424`,
azzera `a3`, quarto argomento e payload del costruttore.
Lo raggiungono le JAL `0x2B5EC`, `0x401E8` e
`0x8BB20` alla funzione `0x4A418`.

Nove JAL entrano direttamente in `0x49BB0`.
`0x49EA8` appartiene all'inoltro della coda già
censita, `0xEFF1C` al confine di ricezione CMD 0x14.
I tre siti dello stadio 11 (`0x4B768/0x4B814/0x4B8B0`)
inoltrano un ordinale in `a3` e lasciano fuori un
tag nel byte alto. Dei quattro siti dei matcher,
`0x4A14C` e `0x4A3F4` azzerano `a3`; restano
da seguire `0x4A0A0` e `0x4A348` a monte.
Nessun riferimento con indirizzo intero `0x49E40` o
`0x49BB0` è apparso nella scansione allineata del
file. Gli indirizzi costruiti da più istruzioni
richiedono una ricerca separata.

Inventario locale: `build/evidence/5g10_447/alternate-entry.json`,
generato con `analyze(blob,target)` di
`scripts/codex/inventory_native_events.py` e ricerca
dell'opcode J in `.text`. Regredisce con
`python3 tests/test_native_field_departure_g1_mips.py`.

Nei due matcher residui, `0x49FCC/0x4A274` leggono il
codice da `0x10CFB8+i` e lo mascherano a sei bit.
`0x49FF4/0x4A29C` calcolano l'indirizzo del payload
`0x10CFD8+4*i`, poi `0x4A094/0x4A33C` lo caricano
in `a3` prima della chiamata al costruttore. Per questi
due rami il rischio di collisione si sposta ai producer
del buffer. Il censimento statico di `0xA9E94` trova
43 JAL e nessun 0x3F fra i codici ricostruiti. I valori
dinamici restano da risolvere.

Riproduzione: `python3 scripts/codex/inventory_native_notifications.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.448 — Confine del buffer nativo per il codice di estensione

Gli otto publisher locali rimasti nel censimento 5G10.447
sono ricondotti dalle prove precedenti e dal disassemblato
REA EU a questi valori: `0x117C/0x3E634` (3), `0x3D70C`
(5), `0x40840` (2), `0x1D8D0` (0x1F–0x21),
`0x211E8` (6–9), `0x8391C` (9/11) e `0xC36D4`
(0x1D/0x1E). Il nono sito, `0xEFCF0`, è il ricevente
CMD 9: la voce 9 della tabella a `0x10A5D0` punta a
`0xEFCD4`. Legge codice da `0x10C6D2` e le due metà
del payload da `0x10C6D4/6`, poi chiama il publisher.
Il sender aggrega la notifica a `0xA9EF0`.

PASS quattro prove MIPS di ricezione controllata. Con
codice 0x12 o 0x3F e due tag, il publisher originale
scrive immutati codice e payload nel buffer. L'esito
non implica che un produttore di duello invii normalmente
0x3F. Dimostra che il formato di ricezione può contenere
la stessa coppia durante replay sintetici. Il progetto
dell'estensione deve distinguere l'origine della richiesta,
oltre ai bit del codice e del payload, se intende coprire
anche questi percorsi di ricezione.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.

### 5G10.449 — Identità fisica nella notifica di esito Special

Il frammento REA `0x206B4–0x20844` costruisce il payload
a partire dallo slot popolato. Il selettore `0x20844`
usa modalità 0 per codice 8. Quattro prove MIPS
eseguono costruzione, selezione e publisher originale
a `0x211E8`, con entrambi i lati, slot 0/4 e chiavi
258/511. Il buffer conserva chiave, lato e slot e
nessuna richiesta G1 è presente al termine dei frammenti.
La prova parallela per posa (codice 9) resta attiva.
Il legame temporale con il trigger esistente a
`0x200A0` richiede una prova con scheduler completo
prima di attivare il secondo sito per gli stessi eventi.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.450 — Convergenza dopo la richiesta Special

REA EU mostra che il ramo con JAL a `0x200A0` e
il ramo che la salta confluiscono a `0x200A8`.
Entrambi incrementano il byte `0x10D0BC` e ritornano
zero. Il chiamante `0x20530` seleziona `0x20680`
per modo 3. Alla successiva invocazione, con stadio
10, `0x1F324` ritorna uno via il ramo `0x1F374`.
Il chiamante avanza al costruttore fisico `0x206B0`,
a monte di `0x211E8` verificato nella 5G10.449.

PASS due prove MIPS con coda iniziale controllata.
Entrambe arrivano al join dello scheduler partendo
dallo stadio 9, con o senza la chiamata iniziale.
Questo rende possibile spostare gli osservatori del
modo 3 sul risultato comune, evitando la doppia
consegna. Resta da verificare il chiamante alternativo
a `0x20494` e cosa accade al soggetto negli stadi
compresi fra il join e la pubblicazione.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.451 — Observer Special al risultato di modo 3

Il callsite `0x20680` usa JAL `0x0C007CC9` verso
`0x1F324` e delay NOP. Un wrapper opzionale lo delimita
per la sola durata della chiamata. Se è attivo anche
l'hook di risultato `0x211E8`, la coda `0x200A0`
conserva la richiesta nativa e differisce gli observer
per il soggetto scoperto che passa da questo wrapper.
`0x211E8` consegna gli observer per codice 8 e modo
3 soltanto con lato, slot, seriale e visibilità validi.
L'installazione del wrapper dipende dal successo del
sito di risultato. La coda anticipata rimane disponibile
se una patch manca o se l'azione usa il caller alternativo
`0x20494`. Quest'ultimo controlla l'ID all'uscita e può
chiamare `0xC05F8` prima di tornare.

Il broker usa lo stesso codice Lua e le stesse regole
self/other/any. Il fixture C/Lua verifica inoltro
nativo, soppressione sul percorso comune, seriale errato
e risultato di modo diverso. Le prove MIPS distinte
verificano i frammenti e la convergenza prima del mapper.
Restano da confermare le modifiche di visibilità o la
partenza della carta fra i due punti in una partita.
La copertura aggiunta è per risultati scoperti di modo
3 e non distingue le modalità di Evocazione Speciale.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.452 — Observer Special sul risultato di modo 4

REA EU verifica `0x20698 → 0x200D0` (JAL
`0x0C008034`, delay NOP). Per stadio almeno 8,
`0x200FC` porta a `0x20494 → 0x1F324`.
Al completamento il ramo può chiamare `0xC05F8`
per gli ID elencati, poi restituisce uno e raggiunge
`0x206B0`. Due prove MIPS sul ramo originale
distinguono ID 6310 da 6510 con helper controllato.
Altre quattro prove verificano modalità 4, codice 8
e identità fino al publisher del risultato.

Il wrapper opzionale a `0x20698` riusa il meccanismo
di modo 3 e abilita il risultato solo per questo modo.
Il fixture C/Lua confronta wrapper assente e presente:
l'inoltro nativo avviene in entrambi i casi. L'observer
parte una volta, dal sito anticipato nel primo caso e
dal risultato nel secondo. Le due modalità hanno
installazioni indipendenti e condividono lo stesso
publisher verificato. Le prove non attribuiscono
un metodo di evocazione al modo 4.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.453 — Mode 2, due codici per lo stesso soggetto

REA EU mostra che lo scheduler passa da `0x20668`
a `0x1E9EC` per modo 2. Nel mapper di risultato,
`0x2088C` chiama lo stub `0xFC168` con l'ID
in `s5`. Esito zero emette 7. Esito nonzero
interroga `0xFC1D8` con lo stesso ID. Il secondo
risultato sceglie 7 o 8. Dai descrittori PSP
`libehsys` importati dal PRX EU, gli stub
corrispondono ai NID `0x50266C2E` e `0x630446E3`.

PASS otto prove MIPS con classificazione controllata
e soggetto fisico invariato, su due lati e due slot.
Entrambi i codici escono da `0x211E8`, con la
medesima rappresentazione della chiave. La prova
non assegna un metodo di evocazione all'esito 8.
Per spostare observer da Flip o aggiungere la
copertura Special qui serve confrontare il ramo
originale di `0x1E9EC` con la categoria effettiva
restituita dai due import e con il collector già attivo.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.454 — Il modo 2 usa il classificatore anche prima del commit

REA EU collega `0x1EB4C/0x1EB64` agli stessi import
che decidono il risultato. A `0x1EBB4 → 0xCD700`
l'header è CMD 0x2C, con lato nel bit 15. Gli altri
argomenti sono ID carta, slot e variante 1 o 2.
Con entrambi i predicati positivi il ramo sceglie
variante 2 e il mapper finale sceglie codice 8.
Gli altri esiti usano variante 1 e codice 7.

PASS sei prove MIPS, due lati e tre esiti dei
predicati, verificando anche l'ID in ingresso ai
due import. Il native collector Flip a
`0x1ED68` è a valle di un controllo busy e di
`0x1ED54 → 0xC0B88`. Il frammento non usa
direttamente la classificazione precedente.
Resta da verificare quali varianti del consumer
0x2C attraversano quel collector, per distinguere
gli observer Flip da Special sul percorso completo.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.455 — CMD 0x2C diverge nel consumer

La tabella REA EU a `0x10A21C + 0x2C * 4` punta a
`0xCDBBC` (JAL `0xCC240`, delay slot NOP). Il
consumer legge lato dal bit 15 di `0x10D0C0`,
slot da `0x10D0C4` e variante da `0x10D0C6`.
A `0xCC2C4` distingue variante 2 dalle altre.
La variante 1 chiama `0xF7588(0x33, lato, slot, stato)`
da `0xCC3CC`. La variante 2 chiama
`0xF7588(0x34, posizione_impacchettata, stato, 0)`
da `0xCC36C`. I bit 14 e 15 della posizione
impacchettata vengono dal record sul terreno.

A stato 1, un risultato busy da `0xF75D0(-1)`
lascia il comando in attesa. Dopo l'inoltro passa
a stato 2 e interroga `0xF75D0` con la stessa
categoria 0x33 o 0x34 prima di liberare
`0x10D8CC`. PASS otto prove MIPS con due lati,
due varianti, busy e rilascio, su record di stato zero.

Il consumer conferma la separazione delle richieste.
Il collector originale `0x1ED68` resta un punto
condiviso a valle di `0x66700` e `0xC0B88`.
Prima di cambiare l'inoltro Lua in quel punto serve
verificare la semantica del collector per entrambe le
varianti e preservare l'ordine di ammissione. Nessun
nuovo simbolo o instradamento Lua in questo passo.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.456 — Il collector del modo 2 condivide la richiesta nativa

Nel disassemblato locale REA EU, `0x1ED2C → 0x66700`
controlla busy. A via libera, `0x1ED54 → 0xC0B88`
riceve lato, slot, 21 e 1. Il JAL `0x1ED68`
(istruzione `0x0C02E5FD`, delay slot `0x00022F02`)
inoltra lato e slot a `0xB97F4`. Il collector
esclude quella posizione fisica mentre scorre
entrambi i lati. Interroga `0xE0A38` per l'ID
4172 e, a esito positivo, usa `0xB98D4 → 0x49E40`
per accodare la richiesta originale dell'osservatore
con ID, lato e slot di quest'ultimo.

PASS otto prove MIPS, con replay del produttore
`0x1EB40` e poi della fase di ammissione.
Su entrambi i lati, la variante 1 e la variante 2
producono la stessa richiesta per Burattinaio
Misterioso nella stessa posizione sul lato opposto.
Il caso busy salta sia `0xC0B88` sia il collector.
La ricerca di Burattinaio e i predicati importati
sono controllati dalla fixture. Il collector e
l'impacchettamento sono istruzioni originali.

Il sito corrente del wrapper Flip riceve solo
lato e slot, quindi non basta a distinguere gli
esiti. La pubblicazione `0x211E8` ha già il codice
distinto e l'identità fisica. Prima di collegare
il modo 2 a quel punto bisogna verificare la
finestra di ammissione e decidere come escludere
il doppio inoltro dal wrapper corrente. Nessuna
modifica ai trigger Lua in questa milestone.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`
e `python3 tests/test_native_queue_inventory.py`.

### 5G10.457 — Observer Flip e Special del modo 2

Il plugin usa l'esito di `0x211E8` per gli observer
di modo 2. Il codice nativo 7 seleziona Flip, il
codice 8 seleziona Special. L'inoltro richiede che
lato, slot e seriale del payload corrispondano a un
mostro scoperto sul terreno. Il broker esistente
applica lo scope dello script e separa il soggetto
fisico dal titolare della richiesta.

Il collector a `0x1ED68` continua a girare. Con il
publisher installato, il wrapper rinvia solo
l'inoltro Lua di Flip al risultato. Se manca
l'hook al publisher, resta il percorso Flip
preesistente. Il publisher si installa anche se
l'unica sottoscrizione rilevante è Flip. I percorsi
Special dei modi 3 e 4 mantengono le condizioni
di installazione precedenti.

Nel disassemblato REA EU il ramo modo 2 passa da
`0x20668 → 0x1E9EC`. Solo un ritorno nonzero
raggiunge il costruttore del risultato a
`0x206B0`. A `0x211E8` il publisher riceve il
codice da `s4` e il payload da `sp+60`.
I risultati 7 e 8 saltano il ramo Normal a
`0x21200` e arrivano alla chiusura a `0x21340`.
Lo studio e i replay MIPS verificano l'identità
e la classificazione. La fixture C/Lua verifica
fallback, seriale errato e consegne consecutive
Flip e Special senza duplicare il collector. La
finestra di selezione effettiva di Group1 resta
da osservare in gioco.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.458 — Il tick successivo promuove il risultato del modo 2

Il disassemblato REA EU collega `0x48320 → 0x20530`
allo scheduler esterno `0x4827C`. Quando l'azione
arriva in fase 10, `0x1EA1C` prende il ramo
`0x1F2FC`, che restituisce 1. Il risultato
attraversa il publisher `0x211E8`. Il ritorno
nonzero da `0x20530` fa saltare `0x48D14` e la
pompa catene `0x4E0A0` nello stesso tick.
Un tick successivo senza azione attiva raggiunge
`0x4E0A0`. Se `0xBCCF4` segnala busy, la
richiesta resta in attesa. A via libera
`0x4E108 → 0x4DE54` trasferisce il candidato
da `0x10C9E0` a `0x10CCE0`.

Quattro replay MIPS coprono lato 0/1 ed esito
Flip 7/Special 8. Dopo il ritorno del publisher
la fixture sottopone a `0x49E40` una richiesta
modellata sull'observer C, con seriale 511
del titolare e seriale 258 del soggetto.
Il replay verifica stallo busy, promozione e
conservazione di codice, lato, slot, seriale
del titolare e payload Lua marcato. Lo scheduler,
il publisher, la coda e la promozione sono
originali. Il replay parte dalla fase 10 già
predisposta, controlla predicati e routine laterali
e simula la chiamata del plugin tra due tick.
L'esecuzione del callback Lua in gioco resta aperta.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.459 — Due osservatori dello stesso ID nella stessa evocazione

Il replay del modo 2 ora sottopone due richieste
per lo stesso ID, con lato, slot e seriale distinti.
Il disassemblato REA EU mostra il trasferimento
di 24 byte per voce da `0x4DF0C → 0xF7650` e
il controllo del ciclo sul conteggio `0x10CE70`
a `0x4DF1C`. Dopo il ciclo il conteggio viene
azzerato a `0x4DF40`.

Quattro replay coprono entrambi i lati e i codici
Flip 7 e Special 8. Le due voci restano intatte
durante busy e vengono copiate nell'ordine di invio
in `0x10CCE0`. Entrambe conservano il payload
dello stesso soggetto e l'identità individuale del
titolare. La fixture simula le due chiamate del
plugin alla coda nativa tra due tick. La verifica
raggiunge la promozione della catena, precedente
alla sua risoluzione.

Riproduzione: `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.480 — Mode-2 action identity guards Flip and Special results

The retained REA EU disassembly shows the constructor
`0x2183C` reading the physical key from the field descriptor
at `0x2190C–0x2192C`. It stores the key at `0x21958`
(word `0xA443D0A6`), stores the ID at `0x2197C` and
writes mode 2 at `0x2199C`.

Eight scheduler replays now run this original constructor
before entering the terminal phase. They verify the same
side, slot, ID and key in the action and the destination,
and verify that either result code 7 or 8 carries the
expected key. The test supplies the terminal phase and
controls the classifier imports.

The plugin now applies the action identity match to
mode 2 as well as modes 3/4. The C/Lua fixture rejects
a same-ID replacement for both result codes even when
the publisher key and live field key agree, and verifies
positive routes with the correct action identity.
The original native publisher still receives its call.

Run `python3 tests/test_native_unresolved_notification_routes_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.483 — Flip attempt checks the action's physical identity

The REA EU caller `0x1EC78 → 0x1D590`
passes code `0x20` in its delay slot
(`0x24040020`). Four replays execute the
mode-2 constructor at `0x2183C` and the shared
attempt publisher with the original or another
same-ID descriptor in the destination, on both
sides. The slot determines the published key
while the action retains the prior key. The
fixture sets phase 3 and controls the response pump.

The plugin now checks the action identity for
mode-2 Flip attempts, using the same address and
matcher as the result and mode-4 Special attempt.
The C/Lua fixture verifies that matching subjects
dispatch, replacements are suppressed, and the
original publisher still receives the event.

Run `python3 tests/test_native_summon_attempt_publication_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.484 — Normal attempt checks the action's physical identity

The REA EU disassembly shows the constructor at
`0x2161C` taking the selected serial in a1,
writing it at `0x21784`, and loading its card
ID from the indexed table at `0x21794`. It
writes mode 1 at `0x217DC`. Four MIPS replays
on both sides compare a matching slot and a
same-ID replacement. The original constructor
preserves the key while the shared attempt
publisher reads the current slot key.

The Lua Normal attempt now requires the same
action identity match as the Flip and Special
attempts. The scoped host regression exercises
all three families with their expected modes,
rejects the replacement and checks original
publication. The native replay prepares the
identity table, phase and response endpoint.

Run `python3 tests/test_native_summon_attempt_publication_mips.py`
and `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.485 — Action identity in the shared summon collector wrapper

The retained REA EU disassembly shows the Normal
call `0x1E45C → 0xB97F4` loading side and slot
from the action's low byte. The original constructor
stores ID and key separately in the same word, as
verified in 5G10.484. The Flip collector has the
same call ABI and its mode-2 constructor is verified
in 5G10.480.

The wrapper now validates the current physical
subject against the action in Normal mode 1 and
Flip mode 2. The original collector still runs
even when the subject fails the Lua check. The
mode-2 publisher remains the preferred Flip
delivery when installed. The host regression
tests mismatch and match at the Normal collector,
with native collector invocation in both cases.
The MIPS regression, host campaign and build pass.

Run `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.486 — Native Normal collector keeps its original request

Four MIPS replays execute the Normal fragment
`0x1E440–0x1E464` and the original collector
`0xB97F4`. The two sides each use a matching key
and a same-ID replacement. The retained REA EU
disassembly shows that `0x1E45C` passes only side
and slot. With the lookup for ID 4172 controlled,
the collector emits the same original request
for the opposite side in all four cases. The
action word remains intact. This is the native
contrast for 5G10.485, whose serial check applies
only to Lua observer delivery.

Run `python3 tests/test_native_unresolved_notification_routes_mips.py`.

### 5G10.487 — Flip fallback with the result hook absent

The host regression explicitly sets mode 2, disables
the result hook and runs the collector wrapper three
times. A changed serial with the same card ID and
a changed ID with the same serial each invoke the
original collector and queue zero Lua requests. With
matching identity, the same fallback queues Clayman
and Sparkman once each and increases LP by 700.
The shared native Normal/Flip collector call remains
`0x1ED68 → 0xB97F4`. Its pair of coordinates does
not distinguish final codes 7 and 8. This test
establishes identity and availability of the legacy
fallback, while final classification depends on the
verified publisher when installed.

Run `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

### 5G10.488 — Control return scan order and competing work

The retained REA EU disassembly shows `0xBD09C–0xBD0A4`
reading the current turn side and XORing it with the loop
index. Each occupied slot with active status proceeds to
`0xBD100 → 0xC0DB4` before `0xBD114 → 0xC0C38`.
A nonzero result from either helper leaves the scan at
`0xBD1A4`.

Four MIPS replays enter the original scan with same-ID
cards on both sides. If the preceding helper reports
work, the scan queues no control return. Otherwise the
original return helper and producer enqueue one CMD
`0x3D` for the turn side before the opposite slot is
visited. The helper outcomes for blocking, original
side and slot availability are controlled by the fixture.
This identifies the scan order and the request boundary.
The existing Lua hook remains tied to consumer commit.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.489 — Base side and field inversion in the control return query

The retained REA EU disassembly shows `0xE7558–0xE7560`
extracting descriptor bit 13. After the query for rule 5682
at `0xE7578 → 0xE1184`, a positive result returns this
base side at `0xE758C`. Otherwise `0xE759C–0xE75BC`
XORs it with bit 0 of field record word +16, then proceeds
to the attached-record list.

Sixteen replays of the original query cover both field
sides, both descriptor sides, both inversion values and
both outcomes of the rule query. The list is empty in
these cases and the rule query is fixture-controlled.
The returned side may differ from both the current
field side and the descriptor side. This establishes
the base layer driving the return decision, while the
record-list overrides still require their own analysis.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.490 — Attached records can change whether control returns

The retained REA EU disassembly shows the query walking
attached records at `0xE75C0` and filtering their class.
For the tested class-1 entries, ID 4898 takes the side
from record halfword +4 at `0xE77E0`, ID 6437 inverts
that bit at `0xE77F8`, and ID 6231 restores the
descriptor's base side at `0xE7678`. ID 6092 and
class-2 ID 4898 leave the base inversion intact.

Forty MIPS replays use one attached record on both
field sides and vary the descriptor side and record
value. Each runs the original controller query and
then the original return gate `0xC0CAC → 0xE74F4`.
CMD `0x3D` is emitted only when the effective side
differs from the occupied side. The fixture controls
rule predicates and destination availability, and
supplies the attachment directly. It does not model
expiration or multiple linked overrides. Lua
`CONTROL_CHANGED` remains tied to the consumer commit.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.491 — Competing control records and return admission

In the retained REA EU disassembly, `0xE75D4` loads
the next record index and `0xE7A08` loops while it is
nonzero. Eight replays attach two ID-4898 records with
opposite destination values. With both records class 1,
the second visited record determines the effective
side. When the second is class 2, the first determines
it. The original return producer emits CMD `0x3D`
only if that effective side differs from the occupied
side. The fixture supplies the links and controls the
rule queries and slot selection. Expiration and native
link insertion order remain outside this check.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.492 — Native allocator appends the later control override

The retained REA EU disassembly shows the field record
allocator `0xD8D2C` following links at `0xD8D88`
and writing the allocated index at `0xD8D94` into
the first empty link. Four MIPS replays allocate two
class-1 ID-4898 records with opposite values on each
side. The first remains the head and links to the
second. The original controller query returns the
second value after allocation, confirming precedence
for this allocator and these records. The test starts
from an empty pool and calls the allocator directly.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.493 — Native unlink restores the surviving control record

Four MIPS replays allocate two opposing class-1
records with `0xD8D2C`, then call the original
unlink routine `0xD8AE0` for the head or tail.
The routine clears the selected record, repairs
the field head and terminates the survivor's link.
The query `0xE74F4` then returns the survivor's
side. The original producer emits CMD `0x3D`
only when that side differs from the occupied side.

The fixture selects the record to unlink directly
and controls the zeroing import and slot queries.
This proves the removal-to-return transition.
The scheduler that chooses an expired record
still requires evidence.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.494 — Native countdown selects an expired control record

The retained REA EU disassembly shows the record sweep
`0xD9404` checking class 1 or 2 and reading the high
nibble of record byte +2 at `0xD946C–0xD9474`.
It decrements a nonzero value at `0xD9498`. A record
already at zero reaches `0xD949C → 0xD8AE0`.

Four replays allocate two competing control records with
countdowns 3 and 1. After the first sweep, the later
record reaches zero and still controls the result.
The next sweep unlinks it and restores the earlier
record's side. The replay calls the sweep directly.
The caller at `0xD5C7C` is a candidate for verifying
precisely when the game schedules a sweep.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.495 — CMD 0x03 drives the countdown sweep

The REA dispatcher table at `0x10A21C + 3*4`
selects `0xCD92C → 0xD5B54` (word `0x0C0356D5`).
The consumer clears transient field flags, calls
`0xD9404` at `0xD5C7C` and clears the active
command at `0xD5C88`. `0x2F3A0` is a producer
with command 3 and the side in bit 15.

The four countdown replays now deliver CMD 0x03
through the original dispatcher twice. The short
record reaches zero after the first command and
is unlinked by the second. The earlier override
then determines control. The fixture injects the
active packets, so the turn-level scheduling
frequency still requires confirmation.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.496 — Stage-zero producer drives CMD 0x03

The retained REA EU disassembly shows `0x2F334`
loading the turn side from `0x111C60` and stage
from `0x111C90`. Stage zero takes `0x2F384`,
enqueues CMD `0x03` at `0x2F3A0` with that
side in bit 15, and increments the stage at
`0x2F3C0`. The phase table entry at `0x10AC94`
points to this handler.

The four countdown replays now obtain both
commands from the original stage-zero producer
before handing them to the dispatcher. They
verify emission, stage advance and restoration
of the surviving override after the second
sweep. The fixture resets the producer stage
between sweeps and forwards the captured packet
to the consumer. It establishes this producer
boundary, with turn-level recurrence still open.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.497 — Phase dispatcher schedules one countdown at entry

The retained REA EU disassembly shows `0x481E0`
using scheduler index `0x111C8C` to select from
`0x10AC80`. Index 5 points to `0x2F334`. A
zero return keeps the parent index and preserves
the handler substage. A nonzero return resets
`0x111C90` at `0x48254` and advances the index.

The four integrated countdown scenarios now enter
through this phase dispatcher. For each of the
eight passes, stage zero emits one CMD `0x03`.
The next tick reaches the later substage without
another countdown packet. The replay still
reseeds the phase index before the next cycle
and delivers the captured packet manually.
The scheduler index is distinct from the visible
phase value and must not be used as its alias.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.498 — Turn commit rearms the next countdown

The retained REA EU disassembly shows the ordinary
stage-2 path issuing CMD `0x04` at `0x2F568`.
The original turn consumer `0xD5974` resets the
phase index at `0xD59B8` and the substage at
`0xD59C8`, while advancing the turn count and
switching sides.

Four replays capture commands 3 and 4 from two
consecutive phase dispatcher ticks and deliver
them in order. The first countdown decrements the
short override, the turn consumer resets the
substage, and a countdown on the opposite side
then removes the expired override. The replay
sets phase index 5 again after the turn commit
to skip the intervening phases and forwards both
packets manually. It verifies the native rearm
without resetting the substage in the fixture.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.499 — Expiration reaches the existing Lua control boundary

Four MIPS replays extend the verified CMD `0x03` and
`0x04` sequence through the original return gate
`0xC0C38`. When the surviving record agrees with the
occupied side, no packet is queued and the descriptor
stays in place. Otherwise the gate emits CMD `0x3D`.
The original dispatcher and consumer reach `0xD0898`,
leave phase 2, empty the original slot, and retain the
card ID and serial in the destination.

This feeds the same commit observable by the installed
`CONTROL_CHANGED` hook. The fixture invokes the return
gate directly after the sweep and supplies the active
consumer phase and slot checks. The replay is native
evidence for the existing route. Lua delivery is
covered separately by the host observer fixture.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.500 — Expired-control transfer commits once

The two positive expiry replays now start the
original CMD `0x3D` consumer in phase 0. The
first call advances at `0xD0680` with both slots
unchanged. The next call reaches `0xD0898`,
clears the source, preserves the destination
serial, and advances to phase 2. A repeated
dispatch leaves the destination intact and does
not reach the transfer again. These stages match
the existing Lua hook's 1→2 commit boundary.
The active packet is forwarded by the fixture.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.501 — Native FIFO from countdown to control return

The integrated replay now runs original enqueue
`0xCD700` and pump `0xCE07C` for commands 3, 4
and the conditional 0x3D. No active packets or
consumer phases are injected for that sequence.
The countdown drains before the next phase tick.
On the positive return paths, an already queued
turn command commits before the return starts.
The return enters phase 1 with unchanged slots,
then transfers the original serial exactly once
at the existing `CONTROL_CHANGED` commit boundary.

Four scenarios cover both initial sides and the
two surviving record values. The test still sets
scheduler index 5 between turn boundaries and
calls the return gate directly after expiration.
Presentation and selected queries are controlled.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.502 — Native scan finds the expired-control subject

The integrated countdown and FIFO replay now enters
the original return scan at `0xBD094` rather than
calling its per-slot gate directly. After the first
turn commit, the expired-control card is on the
side opposite the turn side. The scan skips empty
slots and finds it on that second side.

Four scenarios verify that the scan exits early
at `0xBD1A4` only when it queues a transfer in
this fixture. Otherwise it reaches `0xBD144` with
the field unchanged. The two positive transfers
retain the serial and commit only once at the
existing Lua boundary. The outer caller of the
scan is outside the replay, and the preceding
per-slot check is controlled.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.503 — Native preceding scan permits an expired control return

The integrated control replay now executes the original
`0xBD100 → 0xC0DB4` branch before checking the return.
The retained REA EU disassembly shows the branch reading
the active field status at `0xC0E14` and loading the head
of the attached-record list at `0xC0E8C`.

In all four replay scenarios the native walker runs for
the surviving record and then yields to the return check.
Two cases commit the transfer, and two keep the card on
its side. Four auxiliary queries at `0xDA4FC`,
`0xE0C90`, `0xDA638` and `0xEB5A8` are controlled
with zero results. These cases cover one surviving
class-1 record and do not determine the behavior of
other record classes or intervening effects.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.505 — Two per-side passes precede the return scan

The retained REA EU disassembly shows the scheduler
tail `0xBD014–0xBD094` mapping the loop index to the
turn side then the opposite side. Both passes call
`0xC0528` before the field-slot return scan begins.
The query at `0xBD024 → 0xEA504` chooses the argument
to that helper.

The integrated expiry fixture now enters at
`0xBD014`. Four scenarios verify this side order
with the `0xEA504`, `0xC0528` and `0xC0628`
leaves controlled, followed by the original
field scan and FIFO delivery. This is a scheduler
boundary replay. The controlled helper leaves do
not establish which effects they apply in a duel.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.506 — Per-side pass emits CMD 0x52 on state change

In REA EU, `0xC0528` takes an explicit state or
calls `0xEA504` when the argument is zero. It
compares that value with the current bit read by
`0xEA4DC` from player state +0x11C, bit 1. Only a
change reaches `0xC057C → 0xCD700`. The packet
carries the side in bit 15 and the desired state
in halfword 1. The dispatcher table maps 0x52 to
`0xCDE1C → 0xD6D74`.

Sixteen original-code replays cover both sides,
both current bits, both controlled query outcomes
and the explicit state-1 path. This identifies a
candidate player-state transition before the
control-return scan. Its consumer and gameplay
meaning need evidence before defining a Lua event.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.507 — CMD 0x52 commits before presentation completes

REA EU shows the phase-0 consumer `0xD6D74` passing
side, bit index 1 and the requested state to
`0xD6DC0 → 0xD7FD0`. Enabling also sets bit 2 at
`0xD6E08`; disabling leaves unrelated bits intact.
The consumer emits presentation code 18 and enters
phase 1. `0xD6E24` waits on presentation before
clearing the active command, after the bit is committed.

The 16 producer contrasts now forward emitted packets
into the original dispatcher and setter. They verify
the committed bit, preservation of a sentinel flag and
busy retention without another state change. The
presentation and desired-state query are controlled.
Gameplay semantics still need evidence from readers
before exposing a Lua trigger.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.508 — CMD 0x52 state gates native Hand shuffle

The retained REA EU disassembly shows `0xEA5C4`
reading player status bit 1 via `0xEA4DC`. When
enabled, the native Hand shuffle routine returns 0
at `0xEA5D4–0xEA5D8` before reading the Hand count.
When disabled, the one-card case returns 1 through
`0xEA604–0xEA608`.

The producer/consumer matrix now invokes the real
shuffle reader after each committed transition.
It checks both players and both resulting bit
values, with one physical card retained in Hand.
The replay proves the shuffle suppression. It does
not establish an exclusive use of the bit, so a
public Lua name still requires the other readers.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.509 — CMD 0x52 changes opposing Hand visibility

The REA EU disassembly shows the visibility query
`0xD7C70` selecting zone 11 at `0xD7C78`.
The Hand branch at `0xD7DA8` compares the requested
side against the viewer at `0x10C084`. The owner
returns visible regardless of the state bit.
For the opposing viewer, `0xD7DC0 → 0xEA4DC`
reads bit 1 written by CMD 0x52. That bit now has
two verified effects: opponent Hand visibility and
suppression of native Hand shuffle while revealed.

The replay invokes the original visibility reader
after each real command commit, with both own and
opposing viewers. No descriptor is moved or exposed
through the test API. A future subscription can be
bound to the actual change of this public state with
side and visibility only, rather than a card subject.

Run `python3 tests/test_native_control_transfer_mips.py`.

### 5G10.510 — Hand visibility in Lua

The optional adapter wraps the relocation-checked JAL at `0xCDE1C`
(EU opcode `0x0C035B5D`, delay slot `0x00000000`) to `0xD6D74`.
It preserves the original consumer and enqueues through the existing
G1 broker only when active CMD `0x52` advances from phase 0 to 1
and the native visibility bit changes to the requested value.
The Lua contract is `EVENT.HAND_VISIBILITY_CHANGED`, with
`event.type == "hand_visibility_changed"`, `event.player` (0 or 1)
and boolean `event.visible` for the opposing viewer.
The payload carries no card identity.

The host regression exercises reveal, conceal, a repeated phase
and a request for the already committed value. The native MIPS
replay checks both sides and both values using the original readers.
PPSSPP excluded from this pass.

### 5G10.511 — Compatibilità del trasporto per l'estensione G1

Il replay della mappa REA di 5G10.441–442 ora confronta i payload
effettivi di visibilità `0xA5000000 | lato<<9 | visibile` con i
tag sperimentali `0xE0` e `0xEF`. Tutti usano il codice sul filo
`0x3F`. In 16 casi locali, `0x49E40` consegna al predicato il
payload intero e `0x4DE54` conserva il record accettato. In
otto casi differiti, CMD `0x14` conserva gli stessi 32 bit
e il seriale del titolare attraverso serializer e ricevitore.
I casi sono isolati. La coesistenza di due richieste con uguale
codice e titolare nello stesso frame resta da verificare prima
di assegnare un tag al catalogo Lua.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.

### 5G10.512 — Coesistenza di richieste con codice e titolare uguali

Il replay esegue due richieste consecutive prima della promozione.
Per entrambi i lati, prova visibilità seguita da tag `0xE0`, ordine
inverso e due payload identici. `0x49E40 → 0x49BB0` conserva entrambe
le richieste, con lo stesso header, seriale e gruppo. Nel percorso
differito, entrambe sono serializzate via CMD `0x14` e reinserite dal
ricevitore `0xEFEE0` nello stesso ordine. In ciascun percorso
`0x4DE54` trasferisce entrambi i record da 24 byte senza modifiche.
Il test controlla il predicato della carta e copre la promozione
ordinaria. Il dispatch Lua di identificatori logici estesi e la
promozione selettiva restano separati.

Riproduzione: `python3 tests/test_native_field_departure_g1_mips.py`.

### 5G10.515 — Scambio di controllo con identificatore Lua esteso

Riutilizza il commit confermato da REA in 5G10.317
(`0xCDCDC → 0xD09D8`, chiusura a `0xD0E54`). Il broker
trasporta l'ID logico `0x40` con codice G1 `0x3F` e tag
`0xE0`, conservando i 23 bit di ID/lato/seriale oppure il
solo lato per un soggetto coperto all'avversario. Il tag
`0xA5` resta usato dalla visibilità della Mano. Il replay
di 5G10.512 copre coesistenza locale e differita per i due
tag. Il simbolo `EVENT.CONTROL_EXCHANGED` produce una
notifica per ciascuna carta scambiata con `event.player`
e `event.previous_player`. Gli script interessati a tutti
i trasferimenti possono continuare a usare `CONTROL_CHANGED`,
che riceve anche lo scambio. Un abbonamento a entrambi
riceve i due eventi distinti per lo scambio.

Il test del bundle usa due copie fisiche dello stesso ID e
due titolari. Verifica zero richieste in fase 0, quattro dopo
il commit, due accettate dal filtro Lua sul lato precedente
e nessuna al richiamo successivo. Verifica inoltre che un
tag alterato non sia ammesso. PPSSPP escluso.

### 5G10.516 — Scambio fra Deck e Cimitero

Il resolver nativo di Exchange of the Spirit (ID 5360) usa
`0x8D68C → 0xC066C`. Il percorso accoda il CMD `0x5B`.
La tabella `0x10A21C` lo instrada a `0xCDEAC`
(`0x0C035A90`, delay slot nullo), che chiama `0xD6A40`.
La fase 0 chiama `0xE9810` due volte, una per lato.
La funzione scambia gli array di descrittori e aggiorna i
conteggi a `0xE98A0` e `0xE98A4`. La fase passa a 1
dopo entrambe le scritture, anche con conteggi iniziali uguali.
Le notifiche UI successive appartengono alla fase 1.

`EVENT.DECK_GRAVEYARD_EXCHANGED` ha ID Lua `0x41` e usa
wire `0x3F` con payload `0xE1000000 | lato<<9`. Il wrapper
opzionale usa la transizione 0→1 e pubblica un evento per lato.
Lua riceve `event.player` e nessuna identità di carta. Il
replay MIPS verifica gli array e i conteggi per entrambi i lati
e gli iniziatori, con conteggi uguali e diversi. Il test C/Lua
verifica entrambi i lati, codice errato e ripetizione del tick.

REA locale verificato con `tools/audit_hand_exchange.py` e
`build/evidence/5g10_70/rea-hand-exchange-disassembly-full.json`.
Replay con `python3 tests/test_native_control_transfer_mips.py`.
PPSSPP escluso.

### 5G10.517 — Pagamento LP al commit

Il disassemblato REA locale in `build/evidence/5g10_415/global-writers.json`
mostra il costo di Exchange of the Spirit (`0x5C424 → 0xBD2E8`).
`0xBD320` carica modo 2 e `0xBD324` accoda CMD `0x25`.
Il costruttore vicino `0xBD338` accoda invece modo 3.
Danno da effetto e da battaglia usano rispettivamente i modi 0 e 1.
Il consumer del CMD `0x25` a `0xCDB4C → 0xCD508`
attraversa il gate busy `0xCD39C` in fase 4 e scrive i LP a
`0xCD3E8`. Il hook esistente pubblica `EVENT.LP_PAID` (ID
logico `0x42`) soltanto per modo 2 e decremento positivo.

Il payload G1 usa wire `0x3F` e `0xE2000000 | lato<<16 | delta`.
Lua riceve `event.player` e `event.amount`, pari ai LP realmente
sottratti. Il replay MIPS attraversa produttore, FIFO, busy e
scrittura per entrambi i lati, con import UI e il bookkeeping
ausiliario `0xD8D2C` controllati. Verifica anche importo zero e
sottrazione limitata dai LP disponibili. Il test C/Lua respinge
assenza di decremento e modo 3 e verifica ammissione e risoluzione
per modo 2. PPSSPP escluso.

### 5G10.518 — Sottrazione LP del modo 3

Il disassemblato REA locale (`build/evidence/5g10_415/global-writers.json`)
mostra due chiamate dirette a `0xBD338`. A `0x33ED4` il
delay slot `0x00022843` passa metà dei LP letti a `0x33ED0`.
Il resolver di carta `0x7C46C` (ID 4468 nel registry originale)
in un ramo chiama il recupero a `0x7C4DC` e poi, a `0x7C4EC`,
passa 5000 a `0xBD338`. Il costruttore imposta modo 3 a
`0xBD370` prima di accodare CMD `0x25`. Poiché i chiamanti
usano importi e contesti diversi, il nome Lua descrive la
sottrazione osservata e non attribuisce una causa più specifica.

`EVENT.LP_DEDUCTED` (ID logico `0x43`) riusa il commit LP
e conserva lato e decremento effettivo in payload G1
`0xE3000000 | lato<<16 | delta`. Lua riceve `event.player`
ed `event.amount`. I modi 0–2 conservano i propri simboli.
Il replay MIPS attraversa producer, busy e scrittura per
entrambi i lati, anche con LP insufficienti o importo zero.
Il bundle C/Lua filtra i modi 2 e 3 in file distinti e
verifica zero decremento e modo 4 come casi negativi.

### 5G10.519 — Richiesta di rivelazione di una carta

REA (evidenze di 5G10.106) identifica CMD `0x2B` nella tabella
`0x10A21C`. Il JAL a `0xCDBAC` vale `0x0C035960`, delay nullo,
e chiama `0xD6580`. La JAL a `0xD6598` inoltra a `0xF7588`
l'evento UI `0x36` e la chiave fisica del pacchetto, poi
`0xD65A4` azzera il flag del comando attivo. I letterali
`0x2B` di altri ingressi UI, per esempio `0xCFCF8`, sono
controesempi e restano fuori dal trigger.

Il wrapper emette `EVENT.CARD_REVEAL_REQUESTED` (ID logico
`0x44`, wire `0x3F`, payload `0xE4000000`) dopo l'inoltro
della richiesta e il consumo del comando. Il contratto descrive
una richiesta alla UI. Il payload non include la chiave, il lato
o il descrittore della carta selezionata. `event.card` ed
`event.player` sono assenti.

Il replay `test_selected_reveal_handler_mips.py` verifica tutte
le 512 chiavi e la chiamata UI con endpoint controllato.
Il bundle C/Lua verifica un caso positivo, chiave 512, comando
assente e richiamo ripetuto. La visualizzazione nel gioco resta
fuori dalla prova.

### 5G10.520 — Difensore e pubblicazione della dichiarazione

La mappa REA EU `build/evidence/5g10_415/global-writers.json`
mostra il ramo `0x34660` prima della pubblicazione `0x34870`.
Con `0x10C5A8=0`, legge lo slot del difensore a `0x10C5C0`
e il record del lato in `s0`. La JAL `0x34758 → 0x49E40`
inserisce per ID 6776, con codice `0x12`, gruppo 1, lato,
slot e seriale fisico del difensore. Campo di bypass nonzero,
slot vuoto e ID 6484 saltano quella richiesta. Tutti arrivano
comunque al publisher `0x34870` con `(0x12,1)` quando il
flag `0x10C5B8` vale zero.

Il replay esegue il blocco originale fino al ritorno dal
publisher con endpoint G1 e publisher controllati. Copre
24 casi fra entrambi i lati, due slot, tre configurazioni
della carta e bypass sì/no. Questo distingue la richiesta
del difensore dalla dichiarazione generale. Prima di
esporre un evento generico per il bersaglio, resta da
legare il lato `s0` al lato attaccante nel frame completo e
verificare la stabilità del soggetto fino al publisher.

Riproduzione: `python3 tests/test_native_attack_g1_producer_mips.py`.

### 5G10.521 — Bersaglio della dichiarazione d'attacco in Lua

Il frame originale parte da `0x33FF0`. L'istruzione a
`0x34014` legge il lato difensore da `0x10C5A4`.
Allo stadio 3, `0x34030` salta a `0x343A0` e il lato
rimane in s0 fino al blocco del difensore. Il replay
verifica che lato, slot e descrittore restino invariati
fino al ritorno dal publisher `0x34870`. Le foglie G1,
publisher e le due routine laterali iniziali sono
controllate. La mappa è nel disassemblato REA EU
`build/evidence/5g10_415/global-writers.json`.

`EVENT.ATTACK_TARGETED` (`0x45`) riusa il JAL del publisher
della dichiarazione e il wire `0x3F` con tag `0xE5`.
Il wrapper esige lati opposti, bypass zero e stesso
ID e seriale fisico prima e dopo la pubblicazione.
`event.player` identifica il difensore. Una carta
coperta ha identità oscurata per il lato opposto.
Il trigger di dichiarazione continua a osservare
l'attaccante. Il nuovo trigger riguarda il bersaglio
della dichiarazione e non garantisce che l'attacco
prosegua dopo la finestra di risposta.

PASS 24 replay MIPS. Il test C/Lua verifica un bersaglio
scoperto, bypass, copia omonima sostituita e oscuramento
dell'identità. PPSSPP escluso.

### 5G10.522 — Dichiarazione di attacco diretto

Il disassemblato REA EU di 5G10.415 lega CMD `0x1A`
a `0xCDA9C → 0xCE6A4` (opcode `0x0C0339A9`, delay nullo).
Nella fase 0 `0xCE6F0` scrive 1 a `0x10C5A8`. A
`0xCE6F8` e `0xCE704` scrive lato attaccante e lato opposto.
`0xCE70C` copia lo slot dell'attaccante. `0xCE718`
scrive il sentinel 5 al posto dello slot difensore.
Quattro replay eseguono il blocco da `0xCE6A4` attraverso
questi store con entrambi i lati e gli slot 0 e 4.
Nel frame dichiarazione il bypass seleziona il ramo
`0x34668 → 0x34764` che salta la richiesta del difensore,
ma raggiunge comunque `0x34870`.

Il nuovo `EVENT.DIRECT_ATTACK_DECLARED` (`0x46`) usa il
publisher `0x34870`, wire `0x3F` e tag `0xE6`. Richiede
bypass 1, sentinel 5, lati opposti e un attaccante scoperto
con ID e seriale stabili. Lua riceve la carta attaccante e
il suo lato. Un bypass con slot ancora valido resta fuori
dal nuovo trigger. La copertura delle altre route senza
difensore resta da stabilire.

Il bundle C/Lua verifica un caso positivo, il contrasto
bypass senza sentinel e la chiamata unica al publisher
originale per ciascun dispatch. PPSSPP escluso.

### 5G10.523 — La selezione normalizza gli attacchi senza difensore

Nel disassemblato REA EU di 5G10.415, i rami che scrivono
il flag a `0x33260`, `0x333C0` e `0x334F0` avanzano allo
stadio 5 senza aggiornare lo slot difensore. Nel ramo di
selezione a `0x33900`, un flag nonzero costruisce CMD
`0x1A` a `0x33930` e imposta lo slot a 5 a `0x33940`.
Il ramo zero salta verso la costruzione del CMD `0x19`
a `0x339E4`. Il consumer `0xCE6A4` normalizza il flag a 1
e conferma il sentinel 5.

Il replay parte da `0x33900` con slot difensore 4, flag 0,
1 o 2, entrambi i lati e slot attaccante 0 o 4. In otto
casi positivi la fixture cattura il pacchetto prodotto,
lo consegna al consumer e riprende il frame `0x33FF0`
allo stadio 3 fino al publisher `0x34870`. Il publisher
riceve `(0x12,1)` con flag 1 e sentinel 5 ancora stabili.
Nei quattro casi con flag zero il ramo salta il CMD
`0x1A` e conserva lo slot 4. La fixture collega i tre
frammenti con consegna controllata e senza eseguire il
loop di selezione completo.

L'hook Lua esistente copre quindi anche i valori di
bypass non normalizzati che attraversano questo
percorso. Restano da verificare i writer che possono
raggiungere la dichiarazione senza il consumer.
Riproduzione: `python3 tests/test_native_attack_g1_producer_mips.py`.

### 5G10.524 — Coordinate temporanee e scelta d'attacco ripresa

La mappa REA EU di 5G10.415 lega le scritture a `0x8868`
e `0x8EE8` a una coppia di blocchi di salvataggio e ripristino.
`0x86C0/0x86D0` salva il bypass in `sp+72`. Il primo writer
sostituisce le coordinate con una configurazione candidata.
Il secondo recupera il valore dallo stesso slot dello stack.
Sei replay ripristinano esattamente tutte le 11 word del
blocco `0x10C5A0–0x10C5C8`, con bypass candidato 0, 1 o 2.
La fixture esegue i tre frammenti. Il percorso intermedio
e i suoi eventuali callback restano fuori dal replay.

Un writer distinto a `0x33744` copia il bypass da `0x10C580`,
copia lo slot difensore da `0x10C58C` a `0x33758` e passa
allo stadio 5. Con `0xA9C0` che restituisce zero il ramo
salta gli store. Dodici replay su due lati e tre valori
verificano questo contrasto con il predicato controllato.
Lo stadio 5 ricade nel percorso di normalizzazione 5G10.523.

Riproduzione: `python3 tests/test_native_attack_g1_producer_mips.py`.

### 5G10.525 — Dichiarazione dopo la riapertura della scelta d'attacco

Il disassemblato REA EU di 5G10.415 mostra due rami che
riconducono alla fase di scelta. Il ramo di `0x39B34`
chiama `0xC14B4` con ID 5835 e gruppo 4, imposta la fase
interna 2 a `0x39B58`, lo stadio 0 a `0x39B60` e scrive 1
a `0x10C5B8` a `0x39B6C`. Il ramo di `0x32758` scrive
la stessa tripletta a `0x32760`, `0x3276C` e `0x32778`.
Il publisher `0x34870` riceve `(0x12,0)` con flag 1.

`EVENT.ATTACK_REDECLARED` (`0x47`) richiede il payload
zero e flag 1 stabile prima e dopo la pubblicazione.
Trasporta il lato e la carta attaccante scoperta con
seriale verificato. Il wire è `0x3F`, con tag `0xE7`.
`ATTACK_DECLARED` continua a coprire la dichiarazione
generale. Il simbolo specifico non attribuisce la
riapertura a una carta o a una causa unica.

Quattro replay eseguono il primo writer con endpoint
`0xC14B4` controllato, poi riprendono il frame allo
stadio 3 con la scelta predisposta. Il bundle C/Lua
verifica flag e payload discordanti e un positivo.
Riproduzione con `test_native_attack_g1_producer_mips.py`
e `test_multi_effect_runtime.py`. PPSSPP escluso.

### 5G10.526 — Draw Phase saltata

La mappa REA EU di 5G10.415 mostra Time Seal (ID 4984)
chiamare `0x84760 → 0xC0AF4` con `(lato opposto,0,1)`.
Il frame Draw `0x3A98C` legge `player_state+0x11C`. Il
sottostadio 0 raggiunge il ramo di skip a `0x3AA44` quando
è attivo il bit 0 o 24 oppure è presente un record 5375
o 5448. Il ramo termina con ritorno 1 e passa da
`0x3AAD4 → 0xC0AF4` con flag 0 e valore 0. Il delay
`0x00003021` prepara il valore. La pescata normale
`0x3AFA0 → 0xBE2B8` resta fuori dal ramo.

`EVENT.DRAW_PHASE_SKIPPED` (`0x48`) osserva la chiamata
di uscita dal ramo di skip, mantenendo la routine
nativa. Il wire è `0x3F` con `0xE8000000 | lato<<9`.
Lua riceve `event.player` e nessuna carta.

Dodici replay MIPS attraversano il frame per entrambi
i giocatori con i due bit validi, i due record, nessuna
regola e bit 23 come negativo. Le query dei record
e le foglie di notifica e pulizia sono controllate.
Il bundle C/Lua verifica selezione del lato, operandi
errati e chiamata nativa conservata. PPSSPP escluso.

### 5G10.527 — Standby Phase saltata

La tabella scheduler `0x10AC80[2]` punta al callback
`0x405C4`. La mappa REA EU di 5G10.415 mostra la lettura
del bit 24 del giocatore di turno a `0x40618`. Con bit
a zero il callback verifica il record 4990 (Libro di
Salomone) con `0x40630 → 0xDAFF0`. Entrambe le cause
portano dal sottostadio 0 al 200 a `0x40738), con
ritorno zero. Il percorso del record invia anche la
notifica di interfaccia 308. Un giocatore senza
restrizioni raggiunge invece `0x40744`.

Il wrapper opzionale di `EVENT.STANDBY_PHASE_SKIPPED`
(`0x49`) verifica posizione e valore rilocato della
voce `0x10AC88` prima di sostituirla. Chiama il
callback originale e usa esclusivamente la transizione
0→200 con ritorno zero e giocatore invariato. Il
payload G1 usa tag `0xE9` e lato al bit 9.
Lua riceve `event.player` e nessuna carta.

Otto replay MIPS attraversano il frame per entrambi
i lati con bit e record singoli o combinati, più
assenza di entrambi. Query e UI sono controllate.
Il bundle C/Lua verifica pointer mismatch, immagine
troppo corta, transizione valida, richiamo ripetuto e
ritorno originale. PPSSPP escluso.

### 5G10.528 — Main Phase 1 saltata

La mappa REA EU di 5G10.415 lega il record 4950 (Azzardo)
alla routine `0x3E140 → 0xDADC0`, seguita, se presente,
da `0x3E158 → 0xC0AF4(lato,24,1)`. Il callback dello
scheduler all'indice 3 (`0x10AC8C → 0x3E208`) legge il
bit 24 in `0x3E258`. Nel sottostadio 0, il ramo
`0x3E2E0` esce con ritorno 1 quando il bit è attivo.
Il dispatcher originale avanza da indice 3 a 4 senza
accodare CMD `0x0E`. Con solo record 5041 la funzione
entra nel sottostadio 10 con ritorno zero. Il percorso
ordinario accoda il CMD `0x0E`.

Il wrapper di `EVENT.MAIN_PHASE_1_SKIPPED` (`0x4A`)
riusa l'installazione delle voci scheduler rilocate,
controlla bit 24 e sottostadio 0 all'ingresso e il
ritorno positivo con lato e sottostadio invariati.
Il wire `0x3F` trasporta tag `0xEA` e lato al bit 9.
Lua riceve `event.player`.

Dieci replay MIPS distinguono skip, ingresso normale,
record 5041 senza skip e bit 23 estraneo. Il percorso
positivo attraversa il dispatcher originale. Le query
dei record sono controllate e il ramo normale viene
fermato al punto di accodamento. Il bundle C/Lua
verifica puntatore errato, flag assente, stadio errato
e consegna positiva. PPSSPP escluso.

### 5G10.529 — End Phase saltata

La voce scheduler `0x10AC90` punta a `0x3D594`.
La mappa REA EU di 5G10.415 mostra il bit 24 del
giocatore in s1 a `0x3D5F4`. Con bit attivo e sottostadio 0,
`0x3D6AC` salta il CMD di ingresso `0x11` e passa allo
stadio 1. Al tick successivo, `0x3D704` salta il publisher
End `0x3D70C` e avanza allo stadio 2. Il frame
continua con le altre fasi della procedura di fine turno.

`EVENT.END_PHASE_SKIPPED` (`0x4B`) usa la voce rilocata
e condivide il wrapper del bit 24 con Main Phase 1.
Richiede il bit all'ingresso del sottostadio 0 e osserva
la transizione 0→1 con ritorno zero, una volta per
giocatore. Il wire usa tag `0xEB` e lato al bit 9.
Lua riceve `event.player`.

Sei replay MIPS attraversano i due tick del callback
con bit 24 attivo, stato ordinario e bit 23 estraneo.
Gli endpoint comando, pubblicazione e gate dello stadio 1
sono controllati. Il bundle C/Lua verifica pointer mismatch,
caso valido, bit assente e tick successivo. PPSSPP escluso.

### 5G10.530 — Applicazione del salto di turno

La mappa REA EU di 5G10.415 lega il callback di inizio
turno `0x3E094`, stadio 1, alla lettura del record 4950
(Azzardo) a `0x3E140`. Il ramo positivo invoca
`0x3E158 → 0xC0AF4(lato,24,1)`. Il costruttore
omette l’accodamento se il bit è già impostato.
La tabella CMD `0x22` contiene `0xCDB1C → 0xD5D50`
(opcode `0x0C035754`, delay nullo). Il consumer scrive
il bit in `player_state+0x11C` e libera il comando.

`EVENT.TURN_SKIP_APPLIED` (`0x4C`) osserva il consumo
del pacchetto con indice 24 e valore 1. Richiede la
transizione del bit da zero a uno sul lato indicato.
Lua riceve `event.player` e il wire `0x3F` usa il
tag `0xEC` con lato al bit 9. Il trigger indica
l'applicazione della regola all'inizio del turno.
La conclusione del turno resta un confine distinto.

Sei replay MIPS attraversano il callback e il
costruttore originale, con query di record controllata
e consegna del pacchetto al dispatcher esplicita.
Il bundle C/Lua verifica un caso positivo, ripetizione,
bit diverso e azzeramento. PPSSPP escluso.

### 5G10.531 — Pulizia della regola di salto turno

Il disassemblato REA EU di 5G10.415 lega la pulizia
alla sequenza `0x2F3A0 → CMD 0x03 → 0xCD92C → 0xD5B54`.
A `0xD5BB0/0xD5BC0` il consumer legge la halfword bassa
e la riscrive come word. Il ciclo tocca anche gli slot 11
di entrambi i lati, cioè `player_state+0x11C`. Il bit 24
risulta azzerato prima del CMD 0x04 e del cambio di turno.

`EVENT.TURN_SKIP_CLEARED` (`0x4D`) usa l'hook opzionale
a `0xCD92C` (opcode `0x0C0356D5`, delay nullo).
Richiede CMD 0x03 per il lato uscente, scheduler 5,
sottostadio 1 e transizione 1→0 del bit 24 al consumo.
Il wire usa tag `0xED` e lato al bit 9. Lua riceve
`event.player`, riferito al lato del turno che si chiude.
Il cleanup del solo flag sul lato entrante non emette.

Quattro replay MIPS attraversano scheduler, FIFO, cleanup
e cambio turno, con flag alternato fra i lati. Il test
registra gli store originali a `0xD5BC0` e verifica che
entrambi i flag siano già azzerati prima del passaggio
del turno. Il bundle C/Lua verifica un positivo, il flag
presente soltanto sull'altro lato e la ripetizione.

### 5G10.532 — Completamento della Standby Phase

La mappa REA EU di 5G10.415 mostra che il sottostadio
150 entra nel 200 a `0x4127C`. Il sottostadio 200
attraversa il blocco comune da `0x41288` e avanza
a 201 con lo store `0x417EC`. Il tick 201 raggiunge
`0x4070C` lasciando il valore 1 in v0. Il dispatcher
`0x481E0` azzera quindi il sottostadio a `0x48254`
e avanza da indice 2 a 3 a `0x48268`.

`EVENT.STANDBY_PHASE_ENDED` (`0x4E`) riusa la voce
rilocata di `STANDBY_PHASE_SKIPPED` e osserva il
ritorno positivo dal sottostadio 201. Lua riceve
`event.player`. La pulizia è comune alla chiusura
ordinaria e a quella dopo skip. Il wire è `0x3F`
con tag `0xEE` e lato al bit 9.

Quattro replay MIPS attraversano il dispatcher
originale da 150 o 200 in entrambi i lati con terreno
vuoto e foglie controllate. Il test C/Lua verifica
che 200→201 non pubblichi e che il successo da 201
pubblichi attraverso G1. PPSSPP escluso.

### 5G10.533 — Completamento della Draw Phase

La voce scheduler `0x10AC84` punta a `0x3A98C`.
Nel disassemblato REA EU di 5G10.415, il sottostadio 7
pubblica `(0x01,0)` a `0x3AFC8` e passa a 8.
A `0x3AFF8` il callback legge il flag di risposta
`0x10CE68`. Con risposta pendente torna a 7. A via
libera, lo store `0x3B01C` passa a 9. Il tick 9
restituisce 1 a `0x3B028`. Il dispatcher `0x481E0`
avanza allora da indice 1 a 2.

`EVENT.DRAW_PHASE_ENDED` (`0x4F`) usa la voce rilocata
e richiede il successo in sottostadio 9. Il payload
G1 `0xEF000000 | lato<<9` passa `event.player`.
Il ramo di skip al sottostadio 0 ha già il proprio
trigger. Il publisher `DRAW_PHASE` può essere
ripetuto prima della chiusura.

Quattro replay MIPS attraversano il dispatcher per
entrambi i lati con e senza un giro di risposta.
La pubblicazione e le query laterali sono controllate.
Il bundle C/Lua verifica pointer mismatch, stage 0,
ritorno a 7, transizione 8→9 e successo da 9.

### 5G10.534 — Completamento della End Phase

La mappa REA EU di 5G10.415 mostra il callback `0x3D594`
alla voce scheduler `0x10AC90`. Al sottostadio 20,
il cursore dei cinque cleanup a `0x3E028` raggiunge
5 e lo store `0x3E054` passa a 21. Il tick 21 passa
dal gate `0x3D5F8 → 0x3D020`. Un ritorno zero dal
gate lascia il frame in attesa. Quando il gate
consente di proseguire, `0x3D6A4` torna all'epilogo
con v0=1 e lo scheduler avanza da indice 4 a 5.

`EVENT.END_PHASE_ENDED` (`0x50`) condivide la voce
già usata da `END_PHASE_SKIPPED` e osserva soltanto
il completamento dal sottostadio 21. Lua riceve
`event.player` nel payload G1 `0xF0000000 | lato<<9`.
L'evento di chiusura è distinto dal publisher
`END_PHASE` all'ingresso. Il ritorno positivo
avviene prima del cleanup di fine turno a indice 5.

Quattro replay MIPS attraversano il dispatcher per
entrambi i lati con e senza un tick di attesa. Il
cursore dei cleanup e l'esito del gate sono
predisposti. Il bundle C/Lua verifica stadio 20,
attesa a 21 e conclusione positiva.

### 5G10.535 — Chiusura della sequenza Main/Battle

Il disassemblato REA EU di 5G10.415 mostra lo stadio 30
di `0x3E208` raggiungere `0x3E6BC`. Per fase visibile
2 o 4 il callback cerca il candidato G1 ID 6484 e
lo sottopone a `0x49E40` tramite `0x3E770`.
Una richiesta accettata restituisce zero e trattiene
lo scheduler all'indice 3. Altrimenti `0x3E79C`
pubblica raw 4 e `0x3E7A4` restituisce 1 al dispatcher,
che avanza all'indice 4. Con fase visibile diversa
l'uscita a `0x3E6D0` avanza senza pubblicare raw 4.

`EVENT.MAIN_SEQUENCE_ENDED` (`0x51`) riusa la voce
rilocata `0x10AC8C` di Main Phase 1. Richiede stadio
30, ritorno 1 e fase visibile stabile 2 o 4.
Il payload G1 `0xF1000000 | lato<<9 | main2` espone
`event.player` e `event.main_phase` (1 o 2).
Il contratto indica la fine della sequenza che porta
alla End Phase. Il passaggio da Main Phase 1 a Battle
Phase resta sotto i trigger già dedicati.

Dodici replay MIPS attraversano il dispatcher per
entrambi i lati, tre fasi visibili e ammissione G1
controllata. Il bundle C/Lua verifica l'attesa, la
fase estranea e la selezione di Main Phase 2 dal payload.

### 5G10.536 — Relocazioni delle voci scheduler e dei JAL opzionali

Sul PRX EU verificato tramite SHA-256, `.rel.data` contiene
una sola rilocazione PSP di tipo 2 (R_MIPS_32, segmenti 0)
per ciascuna voce `0x10AC84..0x10AC90`. Le destinazioni
su disco sono `0x3A98C`, `0x405C4`, `0x3E208` e
`0x3D594`. `.rel.text` contiene una sola rilocazione
di tipo 4 (R_MIPS_26, segmenti 0) per `0x3AAD4`,
`0xCD92C`, `0xCDB1C`, `0xCDBAC` e `0xCDEAC`.
Il test verifica anche le destinazioni JAL e i delay slot.

Il PT_LOAD EU ha MemSiz `0x112910`. L'installer delle
tabelle verifica ora che il segmento copra anche il
sottostadio letto dai callback a `0x111C90`. La fixture
rifiuta un segmento che contiene la voce rilocata ma
termina prima dei campi di stato. Questo affianca
le prove di scheduler basate sul disassemblato REA e
non simula il loader PSP o l'installazione in gioco.

### 5G10.537 — Applicazione della protezione Waboku

La mappa REA EU di 5G10.415 lega il resolver di Waboku
(ID 4886, `0x81730`) a `0x8175C → 0xC0AF4(lato,23,1)`.
Il ramo con il flag d'interdizione del contesto esce
senza chiamare il costruttore. Anche il costruttore
evita l'accodamento se il bit è già impostato.
Il consumer del CMD `0x22` scrive bit 23 in
`player_state+0x11C` preservando bit 24.

`EVENT.BATTLE_PROTECTION_APPLIED` (`0x52`) riusa
`0xCDB1C → 0xD5D50` e osserva la transizione 0→1
del bit 23 al consumo. Il wire `0x3F` porta
`0xF2000000 | lato<<9` e Lua riceve `event.player`.
Il trigger riguarda l'applicazione della protezione
al giocatore. La prevenzione di un singolo danno
richiede il tracciamento del percorso di battaglia.

Sei replay MIPS attraversano resolver e costruttore
per entrambi i lati, inclusi interdizione e regola
già attiva. I pacchetti positivi vengono consegnati
al dispatcher originale. Il bundle C/Lua verifica
la separazione tra protezione, salto turno e bit
estraneo, più il mancato evento su ripetizione.

### 5G10.538 — Waboku azzera il danno prima dell'accodamento

Il disassemblato REA EU di 5G10.415 lega `0x36024`,
`0xCE88C` e `0xCEC80` al wrapper `0x45894`, che entra
nel calcolatore `0x42DFC` con a1=0. Anche `0x88D0`
chiama lo stesso calcolatore, con a1=1, nel percorso
a coordinate temporanee descritto in 5G10.524.

Nel calcolatore, i rami `0x44424–0x44454` e
`0x45138–0x45168` leggono il bit 23 del giocatore
e azzerano una word di danno a record+44, rispettivamente
a `0x44450` e `0x45164`. Le query successive del
record 6149 possono azzerare la stessa word, ma con
store distinti a `0x4446C` e `0x45180`.

Venti replay MIPS distinguono entrambi i lati, i due
rami di calcolo, bit 23, bit 24, record 6149,
protezione sul lato opposto e danno iniziale zero.
La query del record è controllata. Per i risultati
zero la fixture passa il record a `0xBD5E8`, dove
`0xBD678` esce a `0xBE1A8` senza CMD 0x25 né
pubblicazione. I frammenti di calcolo e il producer
sono collegati dalla fixture. Per un evento Lua sul
danno prevenuto resta da individuare un confine che
distingua il calcolo definitivo dalle valutazioni
temporanee e conservi l'importo prima dello store.

Riproduzione: `python3 tests/test_native_battle_damage_completion_mips.py`.

### 5G10.539 — Provenienza delle chiamate al calcolatore di battaglia

Nel disassemblato REA EU di 5G10.415, i comandi
`0x16` e `0x17` entrano rispettivamente da
`0xCDA5C → 0xCEC70` e `0xCDA6C → 0xCE840`.
Entrambi raggiungono il calcolatore `0x42DFC` con
argomenti `(0,0)` tramite il wrapper `0x45894`.
Il primo libera il comando. Il secondo calcola in
fase 0, passa a 1 e nei tick busy non ricalcola.

L'entry del frame `0x35858` seleziona invece
`0x1002CC[4] → 0x36024` nello stadio 4.
Qui il delay slot trasferisce a3=1 in a0. Il wrapper
richiama quindi il calcolatore con `(1,0)` e il frame
avanza allo stadio 5. Il percorso temporaneo di
`0x88D0` rimane il controesempio `(0,1)`.

Sei replay MIPS attraversano i dispatcher originali
per entrambi i lati con calcolatore, UI e routine
preparatoria controllati. Questo distingue il chiamante
dello stadio 4 dai consumer con lo stesso calcolatore.
Per esporre il danno prevenuto resta da seguire il
risultato dello stadio 4 fino alla pubblicazione
e verificare se altri modificatori possono cambiare
nuovamente l'importo prima della consegna.

Riproduzione: `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.540 — Record del danno tra notifica e producer LP

Nel disassemblato REA EU conservato in
`build/evidence/5g10_415/global-writers.json`, il consumer
`0x364B0` legge nello stadio 0 i due record da 20 byte
a `0x10C63C` e `0x10C650`. Le istruzioni
`0x36554–0x36620` pubblicano il messaggio `0x0E` tramite
`0xA9E94` solo per importi positivi nei casi verificati.
Il campo importo occupa i 16 bit bassi del payload e il
destinatario è al bit 21. Nello stadio 2, le istruzioni
`0x36888–0x368B0` inoltrano entrambi i puntatori a
`0xBD5E8`, anche quando l'importo è zero.

Otto replay MIPS coprono entrambi i lati e tutte le
combinazioni di importi zero/positivi sui due record.
Gli stadi sono inizializzati separatamente e le routine
di notifica e consegna sono intercettate. Questo verifica
gli accessi ai record e i parametri, mentre resta da
ricostruire il percorso dal calcolatore attraverso lo
stadio intermedio con eventuali ulteriori modificatori.
Il catalogo Lua rimane a 82 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.541 — Transizione nativa fra notifica e consegna LP

In `0x364B0`, la branch likely `0x36524` seleziona lo
stadio 1 e il delay slot `0x36528` calcola il valore 2.
Lo store a `0x36650` aggiorna `0x111CA0` senza
modificare i record. Il gate a `0x36540` salta la
notifica quando `0x10C5B4` vale 1 nei casi riprodotti,
ma il percorso avanza comunque allo stadio 1.

Sedici replay MIPS attraversano gli stadi 0, 1 e 2
con memoria persistente, variando il lato, gli importi
e il gate della notifica. Anche quando il messaggio
manca, i due record arrivano al producer intercettato.
Un eventuale trigger sul solo messaggio perderebbe
questo percorso. Rimangono da seguire la scrittura
iniziale dei record e i rami speciali dello stadio 2,
fra cui i confronti con 5067 e 4780 a
`0x36668–0x3667C`.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.542 — Richieste speciali prima della consegna LP

Nel disassemblato REA EU di 5G10.415, il ramo 4780 di
`0x364B0` interroga `0xE0BA4` e, se positivo, chiama
`0xC16C8(lato, slot, 4780, 1)` a `0x366A8`.
Il ramo 5067 richiede `0x10C5A8 == 0`, lato corrente
a `0x111C60`, valore 3 a `0x111C6C` e zero nel campo
`0x10C5F8 + 56 * lato_opposto`. A `0x3672C` invia
a `0x49E40` una richiesta che include il lato, lo slot,
l'ID e il valore a 16 bit di `actor+12`.

Dodici replay MIPS distinguono questi rami dai casi con
query negativa, valore di fase diverso, campo opposto
positivo o ID differente. I due importi LP restano 500
e 125 rispetto al lato chiamante. Il ramo 5067 può quindi
scattare con un importo LP opposto positivo: il campo
controllato e il record LP sono distinti. Le routine
chiamate sono intercettate. Questa evidenza descrive
la richiesta, mentre admission e resolve restano da
verificare prima di esporla in Lua.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.543 — Ammissione e risoluzione di Guerriero Razzo

Il prefisso `0x1E20` del ramo 5067 significa codice
`0x0F` nei bit 25–30 e gruppo 1 nei bit 21–23.
La riga nativa a `0x1055F4` associa 5067 al callback
`0x86238`, disassemblato nell'evidenza REA 5G10.415.

Quattro replay eseguono il producer `0x3672C`, il
broker `0x49E40`, la promozione `0x4DE54` e la
risoluzione `0x49744`. Il record pendente conserva
lato, ID, codice 0x0F e seriale del titolare.
Il callback confronta a `0x862CC` il seriale attuale
del bersaglio con il seriale conservato nella scheda
di battaglia. Con seriale valido chiama `0xC14B4`
a `0x862F8` con lato bersaglio, slot, 5067 e 2.
La sostituzione con un altro esemplare nello stesso
slot conserva l'ammissione ma impedisce la chiamata
in risoluzione. L'endpoint finale è intercettato.

Il codice G1 coincide con quello usato da altre
richieste di battaglia. Da solo non identifica né il
commit LP né una modifica di statistiche. La prova
separa le due fasi senza aggiungere un simbolo Lua.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.544 — Commit del record di Guerriero Razzo

Il disassemblato REA EU 5G10.415 lega il tail jump
`0xC14DC → 0xCD700` al comando `0x36`. Il producer
codifica lato del bersaglio, slot, classe 2, chiave 5067
e valore zero. Il tick FIFO `0xCE07C` carica ed esegue
quel comando, il cui dispatcher `0xCDC5C → 0xD1568`
seleziona `0xD8D2C` a `0xD15CC`.

I quattro replay 5G10.543 proseguono ora attraverso
il FIFO e l'allocatore originali. Nei due casi con
seriale corrispondente lo store `0xD8D94` collega
allo slot bersaglio un record da 8 byte con chiave
5067, classe 2 e valore 0. Negli altri due casi il
FIFO rimane vuoto e il collegamento rimane nullo.
Anche nei positivi il collegamento è nullo fino
all'esecuzione del comando. Per un evento di modifica
dello stato, questa verifica distingue richiesta
sincrona e inserimento effettivo. Il reader della
statistica e la durata del record restano da seguire.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.545 — Lettura del record e riduzione ATK

Nel disassemblato REA EU 5G10.415, il lettore
`0xECD54` instrada la classe 2 alla ricerca per chiave.
Per la chiave 5067 il confronto `0xECFD8` raggiunge
`0xED2AC` (opcode `0x2631FE0C`), che sottrae 500
dall'accumulatore ATK in s1. L'accumulatore DEF in s5
rimane invariato. Il valore zero salvato dal comando
`0x36` è distinto dall'entità della penalità.

Sei replay usano il record appena creato dal FIFO
o lo stesso record con chiave o classe sostituita.
Il record originale abbassa l'accumulatore da 2000
a 1500 su entrambi i lati. I controlli lasciano
entrambi gli accumulatori invariati. Il replay
termina a `0xEE264`, prima del calcolo finale.
Il reader può rivalutare lo stesso record più volte.
Il commit a `0xD8D94` è quindi il punto candidato
per una notifica di applicazione, con durata e
rimozione da verificare separatamente.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.546 — Rimozione del record quando lo slot viene coperto

Nel disassemblato REA EU 5G10.415, i callsite
`0xD107C` e `0xD1480` raggiungono il percorso di
pulizia `0xD9730`. L'unlink `0xD8AE0` azzera il
nodo tramite `0xF7644` e aggiorna la catena dello slot.

Il replay parte dal record 5067 prodotto dal FIFO.
La chiamata di pulizia sullo slot adiacente lascia
il record collegato. Sullo slot bersaglio, invece,
la testa torna a zero e tutti gli otto byte del nodo
sono azzerati. Entrambi i lati passano. Il replay
invoca direttamente il percorso di pulizia e usa
la fixture host per la memset importata. Il ramo di
scadenza di fine turno resta da verificare.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.547 — Scadenza del record di Guerriero Razzo

Il record classe 2 creato dal FIFO ha il nibble alto
di record+2 a zero. Il disassemblato REA EU mostra
`0xD944C` selezionare la classe 2 e `0xD9474` inviare
il countdown zero a `0xD949C → 0xD8AE0`, senza un
tick di decremento. L'unico JAL diretto censito verso
`0xD9404` è `0xD5C7C` nel consumer CMD `0x03`.
La schedulazione di quel comando è già riprodotta in
5G10.495–496.

Nel replay del record 5067, invocare lo sweep nativo
scollega il record del bersaglio e azzera tutti gli
otto byte al primo passaggio, su entrambi i lati.
La fixture invoca lo sweep direttamente e ricrea il
record solo per verificare separatamente il percorso
di pulizia per carta coperta.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`
e `python3 tests/test_native_control_transfer_mips.py`.

## 5G10.548 — Commit ripetuti con la stessa chiave

Due replay eseguono due volte `0xC14B4 → 0xCD700`
con la stessa chiave 5067, classe 2 e slot, drenando
ogni comando con `0xCE07C`. Il percorso REA
`0xD8D2C` attraversa il link esistente a `0xD8D88`
e scrive il nuovo indice a `0xD8D94`. Il replay
verifica due nodi distinti e collegati, con la stessa
chiave. Lo sweep successivo li rimuove entrambi.

Un observer che confronta solo la testa della lista
o la presenza della chiave perde il secondo commit.
Un hook intorno a `0xD15CC → 0xD8D2C` può invece
catturare il contesto del comando e verificare il
nuovo nodo al rientro. L'allocatore `0xD8AB0`
scansiona i nodi per classe zero e il replay copre
una lista inizialmente vuota e una con un nodo.
Questo passaggio non installa il nuovo hook.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.549 — ABI dei punti candidati per il commit

Il PRX EU verificato per SHA-256 ha una rilocazione
`R_MIPS_26` per ciascuna JAL candidata. A `0xCDC5C`
la word `0x0C03455A` chiama `0xD1568`; a `0xD15CC`
la word `0x0C03634B` chiama `0xD8D2C`. Entrambi i
delay slot valgono zero. Il disassemblato REA mostra
che `0xD1568` ha già caricato il valore di record in
t0 prima di chiamare `0xD8D2C`. Un wrapper C ordinario
su quella JAL non offre un contratto di preservazione
per t0. Il callsite del dispatcher evita questa
dipendenza perché il consumer carica i dati dal
pacchetto attivo dopo l'ingresso.

Il replay cattura a `0xD8D94` la destinazione in a1
e il nuovo indice in v0. Il primo commit scrive la
testa con 1, il secondo scrive il link del nodo 1
con 2. Il replay verifica la JAL e il delay slot a
ogni inserimento. Nessun hook PSP è installato da
questa prova.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`
e `python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`.

## 5G10.550 — Applicazione della penalità di Guerriero Razzo in Lua

`EVENT.ROCKET_WARRIOR_PENALTY_APPLIED` (ID logico
`0x53`, wire G1 `0x3F`, tag `0xF3`) si sottoscrive
al commit comprovato in 5G10.543–549. Il payload
Lua espone `event.type == "rocket_warrior_penalty_applied"`,
`event.player`, `event.card` per l'istanza bersaglio
e `event.atk_delta == -500`.

L'hook opzionale a `0xCDC5C` preserva il delay slot
e chiama una volta il consumer `0xD1568`. Per CMD
`0x36`, classe 2, chiave 5067 e valore zero salva
prima il link terminale della lista. Notifica solo
se quel link riceve il record atteso, il comando
termina e il bersaglio è la stessa istanza scoperta.
Il secondo commit allo stesso bersaglio viene quindi
consegnato anche se la testa rimane invariata. Il
contratto riguarda l'applicazione della penalità,
mentre la scadenza resta gestita dal motore.

Il bundle C/Lua verifica un consumo senza record,
due commit consecutivi, il payload Lua e il rifiuto
di installazione con immagine insufficiente o
firma incompatibile. Il replay MIPS verifica il
percorso nativo e la regressione scoped verifica
rilocazioni, identità fisica e staging. PPSSPP escluso.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.551 — Controprove del commit Lua della penalità ATK

Il bundle C/Lua verifica un terzo inserimento che
sostituisce il seriale del bersaglio durante il
consumer. Il record viene inserito e il comando
termina, ma nessuna richiesta G1 viene emessa.
La suite verifica anche link fuori pool, lista
ciclica e classe 3 con la stessa chiave. Il
consumer viene chiamato una volta in ogni caso
e l'observer evita la pubblicazione.

Il disassemblato REA mostra che anche 5646
(Cerbottaniera Amazoness nella mappa EU) raggiunge
`0xED2AC` tramite `0xECFCC`. La sottrazione comune
di 500 ATK non identifica la provenienza del
record. Per estendere il trigger alla famiglia
rimane da seguire il producer di 5646.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py` e `make all`.

## 5G10.552 — Producer della penalità di Cerbottaniera Amazoness

Il callback EU 5646 è `0x80814`. Il disassemblato
REA 5G10.415 mostra che `0x80830 → 0xA3174` legge il
bersaglio e `0x80858 → 0x48F78` lo verifica. Solo con
entrambi i ritorni nonzero, `0x8087C → 0xC14E4`
invia classe 2 in t0 e valore zero in t1. Il
consumer `0xD1568` è lo stesso usato da Guerriero
Razzo, con chiave 5646 nel pacchetto.

Sei replay attraversano il callback, l'adapter e
il FIFO per entrambi i lati. Le due query di
selezione sono controllate e ciascuna può negare
la creazione. Nei positivi CMD `0x36` crea il
record `(5646, 2, 0)`. L'evidenza REA associa
questa chiave al reader `0xED2AC` da −500 ATK.
Il catalogo Lua resta a 83 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.553 — Penalità di Cerbottaniera Amazoness in Lua

`EVENT.AMAZONESS_BLOWPIPER_PENALTY_APPLIED` usa
ID logico `0x54`, wire G1 `0x3F` e tag `0xF4`.
Espone `event.type == "amazoness_blowpiper_penalty_applied"`,
`event.player`, `event.card` per il bersaglio fisico
ed `event.atk_delta == -500`. Il hook a `0xCDC5C`
è condiviso. La chiave nel pacchetto e nel nodo
committato distingue 5646 da 5067. Le due
sottoscrizioni possono usare lo stesso hook e
continuano a usare l'unico broker G1.

Il bundle C/Lua attraversa entrambi i tipi di
richiesta e scarta una chiave adiacente. Il
replay MIPS 5G10.552 verifica il produttore
Amazoness con entrambe le query controllate.
La verifica riguarda il bersaglio scoperto
con identità stabile durante il commit.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.554 — Controllo di applicabilità e lettura ATK Amazoness

Il disassemblato REA EU di `0xC14E4` mostra la JAL
`0xC1510 → 0xE7FD8`. Un ritorno nonzero salta
`0xC1554 → 0xCD700`, anche se il callback Amazoness
ha ottenuto e validato il bersaglio. Otto replay
coprono entrambi i lati, selezione assente,
bersaglio respinto, applicabilità negata e commit.

Nei due casi positivi il reader `0xECD54` consuma
direttamente il record 5646 prodotto dal FIFO.
L'accumulatore ATK passa da 2000 a 1500 e DEF
rimane 1500. Le tre query nel callback e
nell'adapter restano controllate. I casi confermano
che un trigger sul callback anticiperebbe un
eventuale rifiuto, mentre l'hook esistente osserva
il commit. Catalogo Lua a 84 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.555 — Producer della penalità di Universo Exarion

REA EU identifica il callback `0x7B63C` per 5452.
Il confronto a `0x7B6B0` verifica il seriale nello
slot titolare e `0x7B6D4` controlla il suo stato.
Con entrambi i controlli superati, `0x7B6FC`
chiama `0xC14B4` con classe 2 e valore zero
sull'istanza del titolare stesso.

Sei replay coprono i due lati, il seriale
sostituito e lo stato inattivo. Solo i positivi
accodano `0x36` e creano il record `(5452,2,0)`.
Il reader MIPS legge quel record, passa per
`0xECFE4` e sottrae 400 ATK nel delay slot
`0xECFE8`. La DEF resta invariata. Il punto
già agganciato per le altre penalità osserva
lo stesso formato di commit. Il catalogo Lua
resta a 84 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.556 — Penalità di Universo Exarion in Lua

`EVENT.EXARION_UNIVERSE_PENALTY_APPLIED` usa ID
logico `0x55`, wire G1 `0x3F` e tag `0xF5`.
Espone `event.type == "exarion_universe_penalty_applied"`,
`event.player`, `event.card` per l'istanza penalizzata
e `event.atk_delta == -400`.

L'hook condiviso a `0xCDC5C` osserva il record
classe 2 con chiave 5452 verificato in 5G10.555.
Il bundle C/Lua distingue i tre eventi di
penalità, verifica il valore Exarion e conserva i
controlli di seriale, slot e commit. La verifica
MIPS parte dal callback nativo con contesto G1
predisposto. PPSSPP escluso.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.557 — Record di battaglia 5245 di classe 3

Le due branch REA per 5245 a `0x375D0` e
`0x378BC` raggiungono `0x376C8` e `0x379B8`.
Entrambe richiedono un gate locale nonzero e
una risposta positiva da `0xE0BA4`. Quindi
chiamano `0xBD1CC` con lato, slot e seriale
del record di battaglia e `0xC14B4` con la
classe **3**, chiave 5245 e valore zero.

Dodici replay coprono i due percorsi, entrambi
i lati e i due rifiuti. Nei positivi, il
consumer CMD `0x36` applica la classe 3 e il
reader esegue il delay slot a `0xECFF4`,
sottraendo 200 ATK. `0xBD1CC` e il predicato
sono controllati dalla fixture. La chiave
5245 è assente dalla mappa delle registrazioni
consultata. La prova non assegna un nome carta
o un evento Lua, in attesa di identificare la
provenienza a monte del record di battaglia.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.558 — Selezione della chiave 5245 nel dispatcher di battaglia

Nel disassemblato REA EU, `0x37578` controlla s7
prima di leggere il campo a `s2+16`. Il percorso
simmetrico `0x37860` controlla la parola a
`sp+100` prima di leggere `s3+16`. Le due
letture alimentano i confronti con 5245 a
`0x375D0` e `0x378BC`.

Venti replay entrano prima di questi controlli.
Con il gate del dispatcher disattivato o con
chiave 5246, il comando non viene accodato,
anche con gli altri predicati positivi. Nei
positivi resta confermato il percorso fino
all'accumulatore ATK. La fixture predispone
i record letti dal dispatcher e lascia aperta
la costruzione a monte di quei record.
Catalogo Lua a 85 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.559 — Provenienza dei puntatori di battaglia per 5245

In REA EU il prologo `0x370D8` calcola a
`0x3712C` la scheda del lato chiamante in s3
e con il delay slot a `0x37150` quella del
lato opposto in s2. La formula è
`0x10C5CC + 56 * lato`. Il dispatcher controlla
la chiave a +16 e riusa il seriale a +12.

Venti replay eseguono ora il prologo prima
del dispatcher e assegnano chiavi diverse ai
due record. Il commit segue il record atteso
in ciascuno dei due percorsi, anche se il
record dell'altra parte contiene 5245.
Il prologo e il dispatcher sono eseguiti
in due frammenti. La fixture predispone
i campi della scheda e i gate intermedi.
Catalogo Lua a 85 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.560 — Penalità di battaglia classe 3 in Lua

`EVENT.BATTLE_ATK_PENALTY_APPLIED` usa ID logico
`0x56`, wire G1 `0x3F` e tag `0xF6`. Il contratto
copre il record nativo 5245 di classe 3 e valore
zero, osservato dopo il commit di CMD `0x36`.
Lua riceve `event.type == "battle_atk_penalty_applied"`,
`event.player`, `event.card` per il bersaglio
scoperto e `event.atk_delta == -200`.

L'hook `0xCDC5C` riusa la verifica del nuovo nodo
e dell'identità fisica. Il test C/Lua confronta i
commit della stessa chiave in classe 2 e 3. Solo
la classe 3 genera il nuovo evento. Il simbolo
descrive il commit documentato in 5G10.557–559.
La scrittura iniziale della scheda di battaglia
resta da ricostruire per attribuire la causa.
Verifica statica e host.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.561 — Record di battaglia di Insetto Regina

Le branch REA per 4768 a `0x375F4` e
`0x378E0` usano il gate locale ma saltano
la query `0xE0BA4` del ramo 5245. A
`0x37620` e `0x3790C` passano classe 1
in a3 prima della chiamata
`0xC14B4` e valore zero in t0.

Otto nuovi replay (28 totali nel gruppo)
verificano su entrambi i lati il commit
`(4768,1,0)` con gate attivo e l'assenza del
record a gate spento. Il reader del record
`0xECD54` lascia intatti gli accumulatori
ATK e DEF. Il ramo di statistica dell'ID
carta `0xEBD54` è distinto. Per esporre la
transizione a Lua resta da individuare il
consumer della chiave di classe 1.
Catalogo Lua a 86 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.562 — Condizione originale di Insetto Regina

La riga EU di 4768 registra `0x72BB8` nello
slot 2. Nel disassemblato REA, la chiamata
`0x72BD0 → 0xDADC0` legge il record dallo
slot titolare per la chiave del contesto.
Il consumer originale `0xDAAC8` attraversa
la lista, poi `0x72BDC` normalizza il
risultato a booleano.

I replay usano il nodo appena creato dal
FIFO. Il predicato risulta vero con lato,
slot e chiave corrispondenti e falso con
ciascuno dei tre campi alterato. Dopo lo
sweep nativo `0xD9404` torna falso. I
controlli coprono entrambi i lati e i due
producer di battaglia. Il replay entra
direttamente nella callback della condizione.
Il momento in cui il scheduler la usa e
l'effetto a valle restano da verificare.
Catalogo Lua a 86 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.563 — Richiesta del token di Insetto Regina

Nel disassemblato REA, il resolver comune `0x8F8E0`
controlla `0xE2BB0` e, per 4768, `0xD8574`.
Il ramo `0x8F9E0` prepara l'ID 5115. A
`0x8FAF4`, `0x219D8` riceve il lato, il
puntatore al descrittore 5115 con il bit lato,
il parametro di posizione 1 e la provenienza `4768 << 16 | 1`
in t0 tramite il delay slot.

Sei replay con i due predicati controllati
verificano il pacchetto sui due lati e
l'assenza di richiesta per ciascun rifiuto.
Il replay entra direttamente nel resolver
e intercetta il ricevente `0x219D8`.
La richiesta e l'ingresso effettivo del
token sul terreno rimangono due punti
distinti da verificare. Catalogo Lua a
86 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.564 — Costruttore dell'azione token

Il disassemblato REA di `0x219D8` mostra che
a2 viene mascherato a un bit e copiato nel
bit 5 della scheda, quindi è un parametro
di posizione, non il conteggio. Il valore
provenienza in t0 è conservato in s0.
Gli store a `0x21B6C` e `0x21B78` salvano
flag 5 e chiave 4768 prima di `0x213DC`.

Sei replay attraversano resolver e costruttore
con entrambi i lati, slot 0 e 4 e ricerca
senza uno slot disponibile. In assenza di
slot la scheda resta vuota. Nei positivi
contiene ID 5115, lato, slot, posizione,
modo 3 e provenienza. La ricerca dello slot
e il consumer `0x213DC` sono controllati.
L'ingresso fisico resta da verificare.
Catalogo Lua a 86 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.565 — Sottomissione nativa dell'azione token

I sei replay di Insetto Regina attraversano ora
`0x213DC`. Il disassemblato REA mostra che
`0x21424` imposta il bit pendente in action+22.
Il flag creato dal costruttore conduce a
`0x21500 → 0x1D54C` con origine 4768 e poi
a `0x2151C → 0xC0AF4` con il lato calcolato
dalla categoria di origine. Nel replay la query
di categoria restituisce 1, quindi il lato
inoltrato è quello opposto al titolare.
Entrambe le chiamate sono intercettate.

Con slot valido si osserva il bit pendente e
restano intatti ID, lato, modo e provenienza.
Senza slot, la sottomissione non viene
raggiunta. Il replay usa il ramo locale con
stato di rete predisposto a zero. Il prossimo
confine da verificare è il placement fisico.
Catalogo Lua a 86 simboli.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.566 — Comando di placement per token

Nel disassemblato REA, il ramo da `0x1F628`
interroga `0xFC160` con l'ID del soggetto.
Con risposta positiva, `0x1F6AC` accoda
CMD `0x48` con lato, slot, posizione e ID.
Il ramo scrive lo stadio 8 a `0x1F888`.
La tabella originale mappa il comando su
`0xCDD7C → 0xCC958`.

Quattro replay usano la scheda appena
sottomessa da Insetto Regina e verificano
il pacchetto FIFO su entrambi i lati e
agli slot 0 e 4. La fixture entra nel
frammento classificatore e controlla la
risposta di `0xFC160`. Il consumer
`0xCC958` resta da eseguire per osservare
il placement sul terreno.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.567 — Placement fisico del token

Il disassemblato REA mostra `0xCCA58 → 0xDE678`
allocare un indice dal contatore del lato.
`0xCCAD4 → 0xDE6CC` prepara lo slot e chiama
`0xDE644` a `0xDE748` per copiare il descrittore.
La notifica `0x1B` a `0xCCB7C` legge il
seriale dal record appena scritto sul terreno.

Quattro replay drenano CMD `0x48` con il
FIFO originale. In slot 0 e 4 su entrambi
i lati si osservano ID 5115, seriale derivato
dal contatore e lo stesso seriale nella
notifica. La prosecuzione del comando
conserva il descrittore. La classificazione,
la ricerca slot e le notifiche esterne
restano controllate. Il nuovo punto di
commit confermato è a monte del completamento
generale dell'Evocazione Speciale.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.568 — Placement token in Lua

`EVENT.TOKEN_PLACED` usa ID logico `0x57`,
wire G1 `0x3F` e tag `0xF7`. Lua riceve
`event.type == "token_placed"`, `event.player`
e `event.card` per l'istanza del token.

L'hook opzionale a `0xCCB7C` preserva la
JAL nativa verso `0xF7588` e il delay slot
`0x00623821` che costruisce il seriale.
Osserva la notifica `0x1B` di CMD `0x48`
in fase zero, dopo la scrittura confermata
in 5G10.567. Confronta lato, slot, ID e
seriale con il bersaglio scoperto sul
terreno. Il contratto è il placement e
precede il risultato generale Special.

Il bundle C/Lua verifica uno slot privo
del soggetto richiesto, il seriale dell'altro
esemplare, la fase successiva e un caso
positivo. Ogni caso inoltra l'originale
esattamente una volta. La regressione
scoped controlla la rilocazione della JAL.
PPSSPP escluso.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.569 — Classificazione nativa del token al commit

Il producer REA `0x1F630` usa il predicato
importato `0xFC160` prima di accodare CMD `0x48`.
L'hook di placement riusa lo stesso predicato
sull'ID notificato. Questo mantiene il contratto
del trigger anche se il comando è consegnato
da un altro percorso. L'installer verifica che
lo stub del predicato rientri nel segmento di
codice prima di installare l'hook.

Il bundle C/Lua forza la classificazione negativa
con pacchetto, slot, ID e seriale altrimenti
validi. La notifica originale viene inoltrata
una volta e il broker non riceve il trigger.
Il valore del predicato è controllato nel test
host. Catalogo Lua a 87 simboli.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py` e `make all`.

## 5G10.570 — Sottoscrizione generica alle penalità ATK

`EVENT.ATK_PENALTY_APPLIED` osserva i quattro commit
già verificati. Lua riceve `event.card`, `event.player`,
`event.atk_delta` e `event.record_key`. Le chiavi
5067 e 5646 valgono −500, 5452 vale −400 e 5245
vale −200. Il record identifica la regola di
calcolo, mentre la variazione finale può dipendere
dagli altri modificatori e dai limiti del motore.

Il broker conserva un solo messaggio G1 e il tag
specifico, da cui ricava i dati. Un effetto
iscritto soltanto al generico riceve il tipo
`atk_penalty_applied` e codice logico 88.
Un effetto iscritto anche al simbolo specifico
riceve una sola attivazione con il tipo e codice
specifici, come prima. Due file dello stesso
bundle che si sovrappongono tramite il generico
vengono rifiutati come gli altri trigger duplicati.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_battle_damage_completion_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`. Verifica statica e host.

## 5G10.572 — Dal placement del token allo stadio 9

Il replay entra ora da `0x1F324` con lo stadio 2
predisposto. Dopo il placement reale di CMD `0x48`
il dispatcher rientra allo stadio 8 da `0x1F34C`.
Nel disassemblato REA, `0x1F8D4–0x1F8E8` legge
l'ID nello slot e termina con valore 1 se vuoto.
Il ramo positivo accoda `0x45` a `0x1F914` e
avanza allo stadio 9 a `0x1F934`.

Quattro replay verificano entrambi i lati e gli slot
0 e 4. Rimuovere il descrittore dopo CMD `0x48`
lascia invariato lo stadio 8 e il FIFO vuoto.
Ripristinando il descrittore, il comando
`(0x45 | lato << 15, slot, 5, 0)` viene accodato.
Il controllo nativo qui richiede un ID nonzero.
L'identità consegnata alla pubblicazione Special
dopo il consumer di `0x45` resta da verificare.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.573 — Identità del token al risultato Special

I quattro replay drenano CMD `0x45`, verificano
che il controllo busy di `0x1F938` mantenga lo
stadio 9 e poi raggiungono lo stadio 10.
La scheda d'azione conserva nel campo seriale
il valore iniziale pari al lato. Il publisher
del risultato legge invece dal terreno.

Il disassemblato REA mostra la ricostruzione delle
coordinate a `0x206B0` e la lettura dello slot
a `0x206F0`. La chiamata a `0x211E8` pubblica
codice 8 con il seriale già notificato da CMD
`0x48`. Il replay verifica la corrispondenza
per entrambi i lati e gli slot 0 e 4.
La prova verifica il publisher originale,
mentre l'ammissione del singolo observer Lua
resta coperta dalle fixture del broker.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.574 — Uscita dei token e notifica del terreno

Il disassemblato REA mostra la classificazione
`0xC9D08 → 0xFC160` e la branch a `0xC9D10`.
Per il token, la branch salta il publisher
`0xC9D1C` di codice `0x1B`, già agganciato da
`EVENT.FIELD_DEPARTURE`. Entrambi i percorsi
raggiungono `0xC9D3C → 0xC8844`.

Otto replay attraversano quel frammento su due
lati e due slot. La classificazione e la chiamata
di movimento sono controllate. Il token salta la
notifica e conserva la chiamata di movimento
con le stesse coordinate. Per esporre questa
uscita va seguito il mover fino alla rimozione.

Riproduzione con `python3 tests/test_native_battle_destruction_reason_mips.py`.

## 5G10.575 — Comando di rimozione con destinazione 16

Nel disassemblato REA il ramo `0xC9BA4` chiama
`0xFC160`. Per risultato positivo, `0xC9BD4`
accoda CMD `0x31` con lato, slot, destinazione
16 e seriale a nove bit. La tabella di dispatch
mappa il comando su `0xCDC0C → 0xD203C`, lo
stesso consumer del trasferimento in Cimitero
documentato in 5G10.258.

Quattro replay verificano i parametri del producer
per entrambi i lati e gli slot 0 e 4. In questa
prova l'ingresso è nel ramo classificatore e il
FIFO è intercettato. Il consumer della destinazione
16 resta da riprodurre per verificare la rimozione.

Riproduzione con `python3 tests/test_native_battle_destruction_reason_mips.py`.

## 5G10.576 — Commit di rimozione del token per le destinazioni 16 e 14

Otto replay attraversano `0xC9564` e drenano
CMD `0x31` col consumer originale `0xD203C`.
Con flag 0 il producer emette destinazione 16.
Con flag 2 emette destinazione 14. In entrambi
i casi lo slot conserva il token fino al tick
FIFO e poi si svuota. Conteggio ed entry del
Cimitero rimangono a zero per entrambi i lati
e gli slot 0 e 4.

Il disassemblato REA collega la rimozione a
`0xD2750 → 0xE0650` e la destinazione a
`0xD2784 → 0xE07F8`. Per destinazione 14,
`0xE8EFC` esclude il token tramite `0xFC160`.
Il predicato è controllato nel replay. Un
observer che richiede soltanto destinazione
16 perderebbe il percorso con flag 2.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.577 — Rimozione del token in Lua

`EVENT.TOKEN_REMOVED` usa ID logico `0x59`, wire
G1 `0x3F` e tag `0xF8`. Lua riceve
`event.type == "token_removed"`, `event.player`
e `event.card` per l'identità salvata prima
della rimozione. Il riferimento storico non
implica che la carta sia ancora bersagliabile.

L'hook opzionale `0xCDC0C → 0xD203C` osserva
CMD `0x31` con destinazione 14 o 16. Prima
del consumer confronta slot, seriale e
categoria nativa. Dopo il consumer richiede
che lo slot sia vuoto. L'originale viene
chiamato una volta per ogni tick. Un tick
successivo senza token non emette richieste.

Il bundle C/Lua copre i due percorsi,
l'assenza del commit, il seriale errato e
il tick ripetuto. Il replay MIPS verifica
la rimozione nativa e il Cimitero invariato.
La suite scoped controlla la rilocazione e
il delay slot. Verifica statica e host.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.578 — Seriali del comando e del token rimosso

Estesi a 16 i replay del consumer mappato da REA
a `0xCDC0C → 0xD203C`. Tra producer e FIFO, la
fixture sostituisce il token con uno dello stesso
ID e seriale diverso. Il consumer svuota lo slot
anche in questo caso, sia per destinazione 14
sia per 16. Il Cimitero rimane invariato.

Il controllo di uguaglianza con il seriale del
pacchetto nella 5G10.577 perdeva questa rimozione.
`TOKEN_REMOVED` conserva ora l'identità fisica
letta dallo slot immediatamente prima del tick.
Il test C/Lua verifica che G1 trasporti il seriale
dell'occupante effettivamente rimosso. Restano
necessari il predicato di categoria e lo slot
vuoto dopo la chiamata.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_multi_effect_runtime.py` e `make all`.

## 5G10.579 — Rimozione del token attraverso il bando

Il producer originale `0xC9564` con destinazione
richiesta 15 e flag 2 mantiene la destinazione 15
in CMD `0x31`. Nel disassemblato REA,
`0xE089C → 0xE9E0C` gestisce l'inserimento
nella zona bandita. Il token viene rimosso
dallo slot e i conteggi e le entry iniziali
di Cimitero e zona bandita rimangono a zero.

Gli otto casi aggiunti portano a 24 il gruppo
di replay, includendo il cambio di seriale per
ogni destinazione. `EVENT.TOKEN_REMOVED` copre
ora anche il percorso 15. Il bundle C/Lua
verifica una sola consegna per il commit.
Catalogo Lua a 89 simboli.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_multi_effect_runtime.py` e `make all`.

## 5G10.580 — Reindirizzamento dei token richiesti in mano o Deck

Sedici nuovi replay sul producer REA `0xC9564`
richiedono mano (11) o Deck (13), senza il flag 2.
Per entrambi i lati, slot 0 e 4 e seriale
sostituito o invariato, il ramo `0xC9BD4`
accoda CMD `0x31` con destinazione 16.
Il consumer svuota lo slot e lascia invariati
i conteggi di mano, Deck, Cimitero e bando.

Il trigger esistente `TOKEN_REMOVED` copre già
queste due richieste attraverso la destinazione
16. La verifica riguarda i percorsi riprodotti
e mantiene il predicato di categoria controllato.
Il gruppo conta ora 40 casi.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.581 — Destinazioni mano e Deck conservate da CMD 0x31

Sedici replay aggiunti conservano la richiesta 11 o
13 mediante flag 2 in `0xC9564`. Con destinazione 11,
il consumer svuota lo slot e lascia invariata la mano.
Con destinazione 13, svuota lo slot e aggiunge il
descrittore 5115 al Deck. Il risultato è riprodotto
per i due lati, due slot e con sostituzione del seriale.
L'evidenza REA segue la consegna da `0xD203C` a
`0xE07F8`. Il predicato di categoria è controllato.

`TOKEN_REMOVED` include ora la destinazione 11.
La destinazione 13 con flag 2 resta fuori da questo
trigger di scomparsa e il trasferimento va verificato
come evento di arrivo nel Deck. Il percorso 13 con
flag zero continua a passare per 16.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_multi_effect_runtime.py` e `make all`.

## 5G10.582 — Arrivo nel Deck coperto dal trigger esistente

REA mappa il percorso con destinazione Deck e
argomento ausiliario zero a `0xE0868 → 0xDF624`.
Il plugin aggancia già questa chiamata per
`EVENT.ADDED_TO_DECK`.

Il replay registra i due callsite di inserimento
Deck nel gruppo di 56 casi. Solo gli otto casi
di destinazione 13 conservata raggiungono
`0xE0868`. La prima entry del Deck contiene ID
5115 e il seriale dell'occupante rimosso, anche
dopo una sostituzione. Questa verifica riguarda
il percorso del binario fino al punto agganciato.
L'evento Lua usa il contratto di visibilità
già documentato in 5G10.384.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.583 — Secondo produttore nativo di token

Nel callback condiviso `0x8F8E0`, il ramo REA
per 5119 (Macchina Genera Gelatina) chiama
`0xD84A0` a `0x8F91C`, poi prepara il token
5370 a `0x8F9FC`. Il percorso di Insetto Regina
usa invece `0xD8574` e prepara 5115.

Il replay parametrizzato percorre entrambi i
produttori. Per 5119, quattro prove positive
attraversano il placement CMD `0x48` e il
publisher Special. I risultati conservano
il seriale fisico su entrambi i lati. Altre
due prove senza slot non sottomettono l'azione.
Il confronto usa le query di capacità e
categoria controllate. Il nuovo producer
raggiunge il callsite già usato da
`TOKEN_PLACED`.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.584 — Nove origini nel resolver condiviso dei token

Il disassemblato REA del resolver `0x8F8E0` mostra
nove rami con ID espliciti. Il replay estende la
matrice agli ID origine/token 5443/5454, 5525/5565,
5564/5566, 5589/5635, 5632/5689, 6565/6490 e
6711/6299, oltre alle due coppie già verificate.

Per ogni origine, i replay verificano entrambi i
lati, due slot validi e assenza di slot. I rami
con valore di posizione 2 conservano quel valore
nella scheda e nel pacchetto CMD `0x48`. Tutti i
positivi raggiungono il placement e il risultato
Special con lo stesso seriale. Il replay
predispone il contesto del resolver e controlla i
predicati esterni. `TOKEN_PLACED` resta condiviso
sul commit.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.585 — Costruttori token con campo origine zero

Nel disassemblato REA, i callsite `0x7F100` e
`0x9B484` raggiungono `0x219D8` da due callback
distinti dal resolver condiviso `0x8F8E0`.
Costruiscono rispettivamente i descrittori
5368 e 6165. Entrambi trasferiscono 1 in t0
nel delay slot, quindi la metà alta dell'origine
resta zero nella scheda nativa.

Otto replay attraversano i frammenti chiamanti
e il costruttore. Con slot disponibile la scheda
mantiene ID, lato, posizione, flag 5 e modo 3.
Senza slot resta vuota. I frame e le query di
ingresso sono predisposti. Il risultato mostra
che il campo origine di `0x219D8` può essere
zero per un token, quindi non può servire come
requisito universale per `TOKEN_PLACED`.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.586 — Placement dei token con origine zero

I replay dei callsite `0x7F100` e `0x9B484`
proseguono dalla scheda d'azione alla fase 2
di `0x1F324` e al consumer di CMD `0x48`,
già mappati in REA. Per 5368 e 6165, con
entrambi i lati, il motore scrive il token
sul terreno e notifica a `0xCCB7C` lo stesso
seriale. Il comando usa posizione 1 e modo
1 nel byte alto della seconda parola.

I quattro casi positivi raggiungono il sito
di `TOKEN_PLACED` anche con origine zero.
La fixture predispone la fase 2 e controlla
il classificatore e la notifica esterna.
I quattro casi senza slot restano negativi
al costruttore.

Riproduzione con `python3 tests/test_native_battle_damage_completion_mips.py`.

## 5G10.587 — Consumer alternativi del trasferimento

Il disassemblato REA e le word del PRX EU
collegano tre ulteriori voci del dispatcher
al percorso rimozione e placement.

| CMD | Dispatcher e consumer | Rimozione verso E0650 | Placement verso E07F8 |
|---|---|---|---|
| 0x32 | 0xCDC1C → 0xD28F4 | 0xD2F90 | 0xD2FB8 |
| 0x46 | 0xCDD5C → 0xD3124 | 0xD35D4 | 0xD360C |
| 0x5A | 0xCDE9C → 0xD680C | 0xD69B4 | 0xD69DC |

Il test controlla la tabella, le JAL e i delay
slot del placement. Questi percorsi non passano
dal dispatcher 0x31 usato da TOKEN_REMOVED.
Resta da verificare quali produttori possono
inviare un token o un'altra istanza fisica a
ciascun comando. L'audit non aggiunge simboli Lua.

Riproduzione con `python3 tests/test_native_notification_inventory.py`.

## 5G10.588 — Riciclo dell'ultima carta del Cimitero

REA mostra che il consumer `0xD680C` di CMD
`0x5A` legge il conteggio Cimitero, esce se
zero e usa l'indice conteggio−1 a `0xD6870`.
Poi rimuove a `0xD69B4` e consegna a
`0xD69DC`. Fra i producer diretti ci sono
`0x7B514` e `0x8DA2C`, nei callback
associati rispettivamente a Cavaliere Pinguino
e Giara di Fibra nella mappa EU.

Quattro replay attraversano il dispatcher con
Cimitero vuoto o con due copie omonime. Con il
predicato `0xFC1C8` controllato a zero, il
consumer trasferisce l'ultima entry nel Deck e
conserva la precedente. Questo ramo raggiunge
il percorso comune di inserimento Deck già
agganciato da Lua. Il ramo del predicato
positivo resta da riprodurre.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.589 — Riciclo nel Deck Fusione

Il ramo positivo del predicato `0xFC1C8` a
`0xD6928` seleziona la destinazione 12.
REA collega la destinazione a `0xE0840 →
0xDF730`, callsite già agganciato da
`EVENT.ADDED_TO_FUSION_DECK`. Il ramo
ordinario seleziona 13 e raggiunge
`0xE0868 → 0xDF624`.

Sei replay riproducono entrambi i lati con
Cimitero vuoto o con due copie omonime.
In entrambi i trasferimenti, il descrittore
di destinazione coincide bit per bit con
l'ultima entry rimossa. La fixture controlla
il predicato di categoria. Il catalogo Lua
resta a 89 simboli.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.590 — Commit di uscita dal Cimitero prima dell'arrivo

REA identifica `0xD69B4 → 0xE0650` con
lato, zona 14 e indice conteggio−1. Il
replay osserva quel callsite, il ritorno
a `0xD69BC` e la chiamata di placement
a `0xD69DC`.

Nei quattro casi positivi il conteggio
Cimitero scende da 2 a 1 al ritorno
della rimozione. Entrambi i Deck sono
ancora vuoti e `0x10D8D8` conserva il
descrittore dell'istanza rimossa. I due
casi con Cimitero vuoto non raggiungono
questi confini. Un observer di uscita
può essere collocato intorno alla JAL
di rimozione per preservare l'ordine
rispetto al trigger di arrivo già esposto.

Riproduzione con `python3 tests/test_native_field_departure_g1_mips.py`.

## 5G10.591 — Uscita dal Cimitero in Lua

`EVENT.GRAVEYARD_DEPARTURE` usa il codice logico
`0x5A`, wire G1 `0x3F` e tag `0xF9`.
Lua riceve `event.type == "graveyard_departure"`,
`event.player` e `event.card` per l'identità
storica della carta.

L'hook opzionale a `0xD69B4` preserva il delay
slot `0xA3A20019`, chiama `0xE0650` una volta
e ne restituisce il valore. Per l'ultima entry
del Cimitero richiede il decremento del conteggio
e usa il descrittore predisposto dal consumer.
La richiesta G1 è emessa prima del placement
di destinazione. Questo passaggio copre il
consumer CMD `0x5A`. Gli altri percorsi di
uscita dal Cimitero restano da integrare.

Il bundle C/Lua verifica un commit positivo,
un consumer senza mutazione e una chiamata
senza corrispondenza con l'ultimo indice.
La suite scoped verifica la rilocazione e il
replay MIPS conferma i confini nativi.
Verifica statica e host.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_field_departure_g1_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.592 — Uscita dalla zona sorgente durante Special

Il disassemblato REA mostra la JAL
`0xCC730 → 0xE0650`, delay `0x00023602`
per l'indice. I replay integrati rilevano il
ritorno `0xCC738` e verificano lato, zona e
indice effettivo in ingresso. L'indice segue
il seriale selezionato anche se le due entry
vengono scambiate dopo l'accodamento.

Le 40 prove della prima coppia di suite
coprono mano, Cimitero, Deck, bando e Deck
Fusione, sui due lati e con quattro chiavi.
Lo stesso callsite serve più zone. Un hook
per `GRAVEYARD_DEPARTURE` deve filtrare
la zona 14 e catturare il descrittore
all'indice prima della compattazione,
anziché presumere la coda del Cimitero.

Riproduzione con `python3 tests/test_native_after_integrated_sources_mips.py`.

## 5G10.593 — Uscita dal Cimitero durante Special in Lua

`EVENT.GRAVEYARD_DEPARTURE` copre anche
`0xCC730 → 0xE0650`, delay `0x00023602`,
verificato in 5G10.592. Il wrapper condiviso
legge il descrittore nella zona 14 all'indice
ricevuto, prima di chiamare il remover. Il
decremento di una entry conferma il commit.
Le altre zone conservano il percorso nativo.
Il sito di riciclo mantiene installazione
indipendente e usa la stessa cattura.

Il test C/Lua compatta due istanze omonime
e verifica che il payload conservi il
seriale della prima entry rimossa. Copre
anche zona diversa, nessuna mutazione,
indice fuori intervallo e ritorno originale.
La suite scoped verifica la JAL rilocata.
Verifica statica e host. Catalogo a 90 simboli.

Riproduzione con `python3 tests/test_multi_effect_runtime.py`,
`python3 tests/test_native_after_integrated_sources_mips.py`,
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`.

## 5G10.594 — Uscita dal Deck durante Special

`EVENT.DECK_DEPARTURE` (`0x5B`) osserva la rimozione della
zona 13 sul percorso Special `0xCC730 → 0xE0650`, delay slot
`0x00023602`. Il replay MIPS della 5G10.592 verifica l'indice
dopo riordino per seriale e il decremento di una sola entry.
Il wrapper pubblica sul decremento effettivo e mantiene il valore
di ritorno originale. Il filtro Lua riceve
`event.type == "deck_departure"` ed `event.player`. Il payload
`0xFA000000 | (side << 9)` trasporta solo il lato. Anche gli
osservatori del proprietario del Deck vedono `event.card == nil`.

Il test `python3 tests/test_multi_effect_runtime.py` verifica due
osservatori, indice invalido, Deck vuoto, tag alterato e precedente
uscita dal Cimitero. Il test MIPS
`python3 tests/test_native_after_integrated_sources_mips.py`
verifica la rimozione nativa. Stato statico e host, 91 simboli Lua.

L'estrazione delle JAL nel report REA locale
`build/evidence/5g10_415/global-writers.json` trova altri dieci
callsite di `0xE0650` oltre ai due già agganciati:
`0xCF7B8`, `0xCFF9C`, `0xD04EC`, `0xD2750`, `0xD2F90`,
`0xD35D4`, `0xD3B74`, `0xD5470`, `0xD7084`, `0xD7474`.
Ciascuno richiede la verifica della zona, del commit e di eventuali
sovrapposizioni con pesca, mill e altri trigger prima dell'estensione.

## 5G10.595 — Uscite nei trasferimenti a mano, mill e bando

Il wrapper di uscita condiviso copre altri tre JAL originali verso
`0xE0650`, ciascuno installato in modo indipendente. La firma
conserva JAL rilocata e delay slot.

| CMD | Rimozione e delay slot | Copertura Lua |
|---|---|---|
| 0x3F | `0xCF7B8`, `0xA7B20030` | `DECK_DEPARTURE` e `GRAVEYARD_DEPARTURE` sulla sorgente prima di `ADDED_TO_HAND` |
| 0x56 | `0xD5470`, `0x00022EC2` | `DECK_DEPARTURE` anche con destinazione diversa dal Cimitero |
| 0x33 | `0xD3B74`, `0xA7B20028` | `GRAVEYARD_DEPARTURE` sul commit fase 2 prima di `CARD_BANISHED` |

La zona sorgente e il decremento del suo contatore determinano
l'evento. L'uscita dal Deck espone solo il lato. L'uscita dal
Cimitero usa il descrittore acquisito prima della compattazione.
Il nuovo log `transfer_departure_failures` usa i bit 0, 1, 2
nell'ordine della tabella.

Verifiche PASS con `test_native_notification_inventory.py`
(12 JAL dirette), `test_5g10_67_scoped.py` (rilocazioni e delay),
`test_native_g1_banish_consumer_mips.py` (attesa e commit),
`test_native_field_departure_g1_mips.py` (mill e destinazioni),
`test_native_draw_consumer_mips.py` (regressione pesca),
`test_multi_effect_runtime.py` (payload, isolamento e dispatch)
e `make all`. Log in `build/evidence/5g10_595/verification.log`.
PPSSPP non eseguito.

Per i sette siti restanti, il dispatcher associa `CFF9C` a
CMD `0x40`, `D04EC` a `0x41`, `D2750` a `0x31`, `D2F90`
a `0x32`, `D35D4` a `0x46`, `D7084` a `0x4F` e
`D7474` a `0x50`. `0x4F` ha sorgente Mano verificata in
5G10.350. Per gli altri va verificato il ramo sorgente prima
di agganciare il commit a un evento di zona.

## 5G10.596 — Uscita dalla Mano

`EVENT.HAND_DEPARTURE` (`0x5C`) si sottoscrive per l'uscita
effettiva dalla zona 11 lungo CMD `0x4F` e `0x50`. Il wrapper
comune pubblica quando `player_state + 0x0C` diminuisce di uno.
Lua legge `event.type == "hand_departure"` e `event.player`.
Per entrambi i lati `event.card == nil`. Il payload porta
soltanto il giocatore, con tag `0xFB000000`.

| CMD | JAL verso `0xE0650` | Delay slot | Origine |
|---|---|---|---|
| 0x4F | `0xD7084` | `0x00022EC2` | Mano risolta per seriale via `0xD6ED0 → 0xDF088` |
| 0x50 | `0xD7474` | `0x00052EC2` | `0xD72C8 → 0xDF088`, copia da `+0x120` a `0xD7370`, zona impostata a 11 a `0xD73B0–0xD73BC` |

La disassemblazione REA locale verifica anche la selezione
del ramo 11 a `0xE0680` e la JAL verso `0xE9ED8` a
`0xE0710`. L'uscita di CMD `0x50` precede la posa a
`0xD748C`. Il replay MIPS attraversa la rimozione originale
su entrambi i lati e verifica che l'attesa UI non la raggiunga.
Il placement `0xDE84C` è uno stub nel nuovo replay. Il test
C/Lua copre due osservatori, slot invalido, Mano vuota e tag
alterato. I nuovi siti usano i bit 3 e 4 di
`transfer_departure_failures`.

PASS `test_native_battle_descriptor_transfer_mips.py`,
`test_native_notification_inventory.py`,
`test_multi_effect_runtime.py`, `test_5g10_67_scoped.py`
e `make all`. Log in `build/evidence/5g10_596/`.
Catalogo a 92 simboli. PPSSPP non eseguito. Restano da
classificare cinque JAL dirette verso `0xE0650` e i percorsi
che chiamano il remover della Mano attraverso altre routine.

## 5G10.597 — Hook condiviso dell'uscita dalla Mano

L'inventario REA del PRX EU trova un'unica JAL diretta a
`0xE9ED8`, a `0xE0710` (word `0x0C03A7B6`, delay
`0x02002821`). L'inventario delle sezioni allocate esclude
anche jump diretti e puntatori letterali a questa destinazione.
Il ramo passa in `a0` il lato e in `a1` il puntatore al
descrittore, poi conserva `v0` fino al ritorno di `0xE0650`.

`HAND_DEPARTURE` passa a questo unico hook e copre ogni
chiamata che attraversa il ramo Mano di `0xE0650`. I due
hook specifici della milestone precedente sono rimossi:
la stessa mutazione genera un solo evento. La nuova
copertura include CMD `0x2D` da Mano e conserva
`0x4F` e `0x50`. Il hook chiama il remover una volta,
propaga il suo risultato e pubblica su ritorno 1 e
decremento effettivo. Il payload resta limitato al lato.
Diagnostica `hand_departure_install` separata dai tre bit
di `transfer_departure_failures`.

PASS inventario, rilocazione e delay slot, 25 replay del
remover, 48 replay del CMD `0x2D`, replay `0x4F/0x50`,
test C/Lua e `make all`. I test host distinguono una copia
omonima assente da quella rimossa e verificano che la Mano
vuota non pubblichi. Log in `build/evidence/5g10_597/`.
Rimangono da cercare eventuali scritture del contatore Mano
che non usano questo remover. PPSSPP non eseguito.

## 5G10.598 — Uscita dal Deck sul ramo condiviso

REA individua due JAL al remover per descrittore `0xDF9F4`.
`0xE06D0` appartiene al ramo zona 13 di `0xE0650`, con
word `0x0C037E7D` e delay `0x02002821`. A `0xD5754`
il CMD `0x57` usa lo stesso remover per riordinare
una carta all'interno del Deck. Quel sito resta associato
a `DECK_REORDERED`.

`DECK_DEPARTURE` ora osserva `0xE06D0`. Copre tutti i
trasferimenti che attraversano quel ramo, compresi Special,
aggiunta alla mano e mill. Il filtro richiede ritorno 1 e
decremento di una entry a `player_state + 0x10`. Lua
riceve soltanto il lato. L'hook mill dedicato viene rimosso
per evitare doppia emissione. I due hook opzionali
`deck_departure_install` e `hand_departure_install` sono
indipendenti. La maschera `transfer_departure_failures`
usa ora bit 0 per il trasferimento in Mano e bit 1 per
il bando dal Cimitero.

PASS inventario, rilocazione e delay slot, 24 casi MIPS del
remover zona 13, riordino, mill, Special con sorgenti
integrate, suite C/Lua e `make all`. Log in
`build/evidence/5g10_598/verification.log`.
Il ramo pescata usa ancora il remover separato
`0xD4E1C → 0xDFAD0`, delay `0x02202021`. PPSSPP non
eseguito.

## 5G10.599 — Uscita dal Deck durante la pescata

Il consumer di CMD `0x55` chiama `0xDFAD0` a
`0xD4E1C` (word `0x0C037EB4`, delay `0x02202021`).
REA distingue `0xDFAE4 → 0xDF934` per l'estrazione in
posizione zero da `0xDFAF8 → 0xE9E0C` per l'inserimento
in Mano. Il replay MIPS verifica anche casi in cui il
Deck diminuisce ma la Mano del giocatore non cresce.

Il wrapper già usato per `DRAW` ora pubblica anche
`DECK_DEPARTURE` se il contatore Deck diminuisce di uno.
L'installazione di questo sito è abilitata anche per
una sottoscrizione al solo evento di uscita. Il payload
resta limitato al giocatore. `DRAW` mantiene la verifica
separata del descrittore in Mano. Il test C/Lua verifica
due estrazioni senza append e una terza richiesta a Deck
vuoto, con due osservatori e nessuna carta esposta.

PASS `test_native_draw_consumer_mips.py` (192 casi
principali, deviazioni e quattro lotti iniziali),
`test_multi_effect_runtime.py`, `test_5g10_67_scoped.py`
e `make all`. Log in `build/evidence/5g10_599/`.
PPSSPP non eseguito.

Per le altre zone, l'inventario REA mostra una JAL
diretta per ciascun remover: `0xE06C0 → 0xDFB10`
(Deck Fusione), `0xE06E0 → 0xE9118` (Cimitero) e
`0xE06F8 → 0xE9770` (zona bandita). Il prossimo
controllo è verificare il descrittore al confine di
chiamata, prima della compattazione, e la visibilità.

## 5G10.600 — Remover condiviso del Cimitero

REA mostra una JAL diretta al remover per descrittore
`0xE9118` a `0xE06E0`, word `0x0C03A446`, delay
`0x02002821`. Il ramo di `0xE0650` passa il lato
e il descrittore risolto a monte. `0xE9174 → 0xDE664`
confronta il record, `0xE9188 → 0xE9078` rimuove
l'indice trovato. Il ritorno è 0 senza corrispondenza
e 1 dopo la compattazione (`0xE9100`). L'inventario
conferma un solo chiamante diretto anche per
`0xE9078` e nessun puntatore letterale.

`GRAVEYARD_DEPARTURE` ora osserva questo ramo.
Sostituisce i quattro hook dei singoli comandi
Special, trasferimento in Mano, bando e riciclo.
I trasferimenti aggiuntivi che attraversano il
ramo Cimitero ricevono lo stesso evento. Il wrapper
salva il descrittore prima della compattazione e
pubblica su ritorno 1 e decremento confermato.
La chiamata nativa di pulizia `0xE06E8 → 0xD90E4`
segue ancora la rimozione. Il nuovo punto di accodamento
precede quella pulizia e il piazzamento a destinazione.

PASS inventario, rilocazione e delay slot, 24 casi MIPS
del remover, 32 casi di rimozione condivisa, replay
Special, bando e riciclo, regressioni C/Lua e `make all`.
Il test Lua verifica due istanze omonime, seriale prima
della compattazione, descrittore assente e Cimitero
vuoto. Log in `build/evidence/5g10_600/`.
PPSSPP non eseguito. Catalogo a 92 simboli.

## 5G10.601 — Uscita dal Deck Fusione

`EVENT.FUSION_DECK_DEPARTURE` (`0x5D`) osserva il ramo
zona 12 del trasferimento comune. Nel disassemblato
REA `0xE06B0` seleziona il ramo e `0xE06C0` chiama
`0xDFB10` con word `0x0C037EC4` e delay
`0x02002821`. Il remover riceve lato e puntatore al
descrittore, decrementa il contatore a
`player_state + 0x18` e restituisce 1 sul commit
(`0xDFBB8`), 0 se assente (`0xDFBCC`).
Inventario: un'unica JAL diretta al remover e
nessun puntatore letterale nella memoria allocata.

Il wrapper riusa la verifica delle zone nascoste.
Lua riceve `event.type == "fusion_deck_departure"`,
`event.player` e `event.card == nil`. Il payload
porta soltanto il lato, con tag `0xFC000000`.
Il fatto osservato è l'uscita dalla zona 12 e non
attribuisce un metodo di evocazione.

PASS inventario, rilocazione e delay slot, 24 casi
del remover di zona 12, 32 casi di rimozione condivisa,
replay delle sorgenti Special, test C/Lua e `make all`.
Coperti due osservatori, descrittore assente,
contatore vuoto e tag alterato. Log in
`build/evidence/5g10_601/`. Catalogo a 93 simboli.
PPSSPP non eseguito.

## 5G10.602 — Uscita dalla zona bandita

`EVENT.BANISHED_DEPARTURE` (`0x5E`) osserva il ramo
zona 15 di `0xE0650`. La JAL `0xE06F8 → 0xE9770`
ha word `0x0C03A5DC` e delay `0x02002821`.
REA collega il confronto del descrittore a
`0xE97D0 → 0xE96C0`, che rimuove l'indice trovato
e compatta anche il sidecar. Il ramo senza match
restituisce 0 a `0xE97F0`. L'inventario rileva
un unico chiamante diretto per ciascuna routine.

Il wrapper verifica ritorno 1 e decremento a
`player_state + 0x1C`. Lua riceve
`event.type == "banished_departure"`, `event.player`
ed `event.card == nil`. Il tag `0xFD000000` trasporta
solo il lato. L'accodamento segue la rimozione e
precede la pulizia nativa a `0xE0700`.

Per rendere disponibile l'identità delle carte
visibili si può osservare `0xE97D0`, dove l'indice
esatto è già risolto, e campionare `0xD7C70`
prima della compattazione. La decisione corrente
è di omettere l'identità per ogni uscita finché
quel contratto non viene verificato sul ramo.

PASS inventario, rilocazione e delay slot, 24 casi
MIPS del remover, 32 casi di rimozione condivisa,
replay integrati, C/Lua e `make all`. Host copre
due osservatori, descrittore assente, contatore
vuoto e tag alterato. Log in
`build/evidence/5g10_602/verification.log`.
Catalogo a 94 simboli. PPSSPP non eseguito.

## 5G10.603 — Visibilità di BANISHED_DEPARTURE

Il punto di hook passa a `0xE97D0 → 0xE96C0`
(word `0x0C03A5B0`, delay `0x02202821`).
Nel disassemblato REA l'indice selezionato dal
confronto è in `s1` e diventa `a1` nel delay slot.
Il wrapper interroga `0xD7C70(side, 15, index)`
prima che il remover compatti descrittori e sidecar.
Il controllo originale usa il sidecar a
`player_state + 0xDF0 + 2*index`.

Su ritorno 1 e decremento confermato, Lua riceve
`event.player` ed `event.face_up`. Se il motore
restituisce 1 al controllo di visibilità, `event.card`
porta ID e seriale catturati prima della rimozione.
Negli altri casi il payload porta solo il lato e
`event.card` è nil per entrambi i giocatori. Il tag
`0xFD000000` valida separatamente queste due forme.
L'hook esterno precedente è sostituito per evitare
doppie emissioni.

Verifiche con `test_native_after_banish_delete_mips.py`,
`test_native_after_st_place_mips.py`,
`test_multi_effect_runtime.py`, `test_5g10_67_scoped.py`
e `make all`. I test host confrontano il payload
esatto per due osservatori, con visibilità pubblica o
privata, e coprono indice invalido e zona vuota. I
replay MIPS verificano separatamente visibilità e
compattazione. Log in `build/evidence/5g10_603/`.
PPSSPP non eseguito.

## 5G10.604 — Commit Mano → zona bandita

La nuova matrice MIPS del CMD `0x33` verifica le sorgenti
Mano e Cimitero, i due lati e l'attesa UI. Nella seconda
halfword del pacchetto di prova, la zona deve corrispondere
alla sorgente. Il lookup della posizione è controllato.
Con zona 11 a pacchetto, il percorso attraversa
`0xD3B74 → 0xE0650 → 0xE0710 → 0xE9ED8`.
La Mano perde esattamente il descrittore selezionato,
conserva la copia omonima e il placement appende la
carta bandita con lo stesso seriale. Con la UI occupata
non si raggiunge il remover. Il caso Cimitero continua
a passare da `0xE06E0 → 0xE9118`.

Questo verifica la copertura di `HAND_DEPARTURE` sul
commit del ramo `0x33`. `HAND_DISCARD` riguarda la
notifica a monte. I 16 confronti nella 5G10.277
confermano che il flag di scarto può cambiare la
notifica senza cambiare il pacchetto di movimento.

La ricerca REA ha individuato a `0xD989C` una
scrittura zero a `12(s1)` nel ramo che pulisce i
record di campo. Il solo displacement non identifica
il contatore Mano. Non è stato aggiunto un hook per
questa scrittura. La ricerca di altri writer resta aperta.

PASS `test_native_g1_banish_consumer_mips.py` (8 casi),
`test_native_unresolved_notification_routes_mips.py`
e `test_native_notification_inventory.py`.
Modificato il replay host. Build PSP e PPSSPP non
rieseguiti. Log in `build/evidence/5g10_604/`.

## 5G10.605 — Commit del trasferimento CMD 0x46

Il disassemblato REA collega `0xCDD5C → 0xD3124`
al ramo di attesa `0xD3214 → 0xF75D0` e al commit di
fase 3. La rimozione `0xD35D4 → 0xE0650` usa il
delay `0x00023602`. Il ramo Mano attraversa
`0xE0710 → 0xE9ED8`, già coperto da
`HAND_DEPARTURE`. Il placement a `0xD360C → 0xE07F8`
raggiunge il Cimitero o la zona bandita, secondo
la destinazione del pacchetto.

Il replay attraversa entrambi i lati e le
destinazioni 14 e 15. La UI occupata mantiene
la fase 2. Il passaggio alla fase 3 lascia ancora
intatta la Mano. Il commit successivo rimuove
una sola copia, conserva l'omonima e mantiene
ID e seriale a destinazione. Lookup della
posizione, UI ed effetti ausiliari controllati.

PASS quattro casi 0x46 e otto casi 0x33 in
`test_native_g1_banish_consumer_mips.py`, replay
del producer di scarto e inventario statico.
Log in `build/evidence/5g10_605/verification.log`.
Modificato il solo replay host. Build PSP e PPSSPP
non rieseguiti. Il CMD 0x3F da Mano rimane da
verificare con lo stesso livello di evidenza.

## 5G10.606 — Commit del CMD 0x3F dalla Mano

REA mostra il lookup per chiave a `0xCF290 → 0xDEA14`,
l'attesa di fase 1 a `0xCF3D8 → 0xF75D0`,
il remover `0xCF7B8 → 0xE0650` con delay
`0xA7B20030` e il placement `0xCF800 → 0xE07F8`.
La fixture codifica lato nel bit 0, zona nei bit 1–5
e chiave nei bit dal 6 in su delle halfword sorgente
e destinazione.

Quattro replay attraversano i due lati e le due
posizioni in Mano. L'attesa UI non raggiunge il
remover. Il commit raggiunge `0xE0710 → 0xE9ED8`,
conserva la copia omonima e colloca ID e seriale
attesi nel Cimitero. Lookup della posizione e
alcune foglie ausiliarie restano controllati.

I tre percorsi del producer di scarto già censiti
(`0x3F`, `0x33`, `0x46`) hanno ora replay di commit
dalla Mano sullo stesso hook di `HAND_DEPARTURE`.
`HAND_DISCARD` mantiene la propria notifica a monte.

PASS matrice consumer, replay producer e inventario.
Log in `build/evidence/5g10_606/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non
rieseguiti.

## 5G10.607 — Contratto Lua delle zone sorgente

I cinque eventi di uscita fuori campo espongono
`event.source_zone` con i codici nativi 11–15.
La mappatura deriva dal ramo verificato in
`0xE0650` e, per la pescata, dal remover dedicato
`0xDFAD0` documentato in 5G10.599. La proprietà è
assente dagli eventi estranei. Il test C/Lua
verifica tutti e cinque i codici e l'assenza in
`CONTROL_EXCHANGED`, insieme alle asserzioni di
visibilità esistenti. Aggiunta la tabella per gli
autori Lua in `docs/TF1_API.md`.

Riproduzione con `test_multi_effect_runtime.py`,
`test_5g10_67_scoped.py` e `make all`. Log in
`build/evidence/5g10_607/verification.log`.
PPSSPP non eseguito.

## 5G10.608 — Riservatezza di FIELD_DEPARTURE

Il publisher `0xC9D1C → 0xA9E94` precede il commit
del movimento, come verificato nei replay dei CMD
`0x31` e `0x40`. Al momento della notifica la carta
è ancora identificabile sul terreno. L'osservatore
accetta slot mostro e Magia/Trappola fino a 10.

Prima la consegna di `FIELD_DEPARTURE` includeva ID e
seriale anche per una carta coperta dell'altro lato.
Ora il broker conserva solo il lato per l'avversario
quando lo stato faccia è coperto o sconosciuto. Il
payload conserva il tag di destinazione richiesta e
il flag di distruzione. Lua riceve `event.player`,
`event.destination_zone` quando disponibile e
`event.destruction_marked`, con `event.card == nil`.
Il lato della carta mantiene il proprio riferimento.

Il test scoped verifica payload e condizione Lua
con il soggetto coperto e conserva i casi scoperti.
Log di test C/Lua e `make all` in
`build/evidence/5g10_608/verification.log`.
PPSSPP non eseguito.

## 5G10.609 — Commit di svuotamento dello slot sul terreno

Nel disassemblato REA `0xE0720` seleziona il ramo
terreno quando zona più indice è inferiore a 11,
dopo i rami dedicati alle zone fuori campo.
`0xE0774 → 0xD8C38` precede lo svuotamento.
La JAL `0xE07A8 → 0xE0620` ha word `0x0C038188`
e delay `0x24440030`. Il puntatore in `a0` è
`player_state + 0x30 + 20*slot`. La routine rilascia
i record associati e azzera 20 byte. Il chiamante
riprende a `0xE07B0` e aggiorna la maschera nativa.

Otto nuovi replay con ingresso predisposto in
`0xE0650` verificano entrambi i lati e gli slot
0, 4, 5 e 10. A ingresso `0xE0620`, la carta è
ancora leggibile e il puntatore coincide con lo
slot. A `0xE07B0`, l'intero record è vuoto.
Le foglie di sistema sono controllate nella fixture.

Il secondo chiamante diretto, `0xE0764`, azzera
un record fuori dall'array terreno. Il punto utile
per il trigger di commit è quindi la JAL specifica
`0xE07A8`. `FIELD_DEPARTURE` continua a osservare
la notifica precedente al commit. Resta da integrare
il nuovo confine nel broker Lua, verificando il
ritorno originale e la visibilità prima dell'azzeramento.

PASS `python3 tests/test_native_field_departure_g1_mips.py`.
Log in `build/evidence/5g10_609/verification.log`.
Modificato il solo replay host. Build PSP e PPSSPP
non rieseguiti.

## 5G10.610 — FIELD_DEPARTURE_COMMITTED

`EVENT.FIELD_DEPARTURE_COMMITTED` (`0x5F`) usa la JAL
`0xE07A8 → 0xE0620`, delay `0x24440030`, verificata
nel replay 5G10.609. Il wrapper riconosce un record
allineato nell'array terreno, acquisisce lato e identità
prima di chiamare l'originale e richiede tutti i 20 byte
a zero dopo il ritorno. Il valore di ritorno originale
viene propagato. Il sito `0xE0764`, relativo a un record
fuori dall'array terreno, non è agganciato.

Il payload `0xFE000000` indica la famiglia. Lua riceve
`event.type == "field_departure_committed"`, `event.player`
ed `event.face_up`. Per una carta scoperta riceve
`event.card` con ID e seriale. Per una carta coperta o
con visibilità incerta l'identità rimane privata per
entrambi i lati. Il commit precede l'aggiornamento della
maschera nativa di `0xE07B0` e l'eventuale placement.
La notifica `FIELD_DEPARTURE` mantiene il suo confine.

Verifica con `test_native_field_departure_g1_mips.py`
(otto commit Mostro e Magia/Trappola), suite scoped
(rilocazione e delay), suite multi-effect C/Lua
(visibilità sui due lati, slot già vuoto, clear senza
scrittura e ritorno originale) e `make all`.
Log in `build/evidence/5g10_610/`. PPSSPP non eseguito.

## 5G10.611 — Zona dello slot rimosso

`FIELD_DEPARTURE_COMMITTED` espone
`event.source_field_zone`: `"monster"` per gli slot 0–4
e `"spell_trap"` per gli slot 5–10.
Il wrapper deriva lo slot dall'indirizzo passato a
`0xE07A8`, verificato nel replay 5G10.609. Il bit 23
del payload `0xFE` descrive solo la zona. La decodifica
dell'identità usa ancora i bit 0–22. Una carta coperta
mantiene `event.card == nil` e la zona resta leggibile.

Il test C/Lua verifica uno slot Mostro e uno slot
Magia/Trappola, con carta scoperta e coperta per
quest'ultimo. Due osservatori controllano il bit e i
dati di identità. Il replay MIPS attraversa gli
estremi delle due zone su entrambi i lati.
Log in `build/evidence/5g10_611/verification.log`.
PPSSPP non eseguito.

## 5G10.612 — Controprova del cambio di controllo

REA mostra che il CMD `0x3D` copia il record del
mostro nel nuovo slot a `0xD087C → 0xF7650`.
Poi azzera il vecchio slot a `0xD0898 → 0xF7644`
(word `0x0C03DD91`, delay `0x24050014`).
Il percorso evita `0xE0650` e la JAL
`0xE07A8` usata da `FIELD_DEPARTURE_COMMITTED`.

La matrice MIPS osserva sorgente e destinazione
all'ingresso del clear. Nei sei trasferimenti
riusciti il descrittore con la stessa chiave
fisica è già presente a destinazione, mentre la
sorgente è ancora leggibile. I due replay di
ritorno di controllo confermano lo stesso bypass.
Gli import di copia e azzeramento restano
controllati. Il percorso mantiene
`CONTROL_CHANGED` come evento Lua.

PASS `test_native_control_transfer_mips.py`.
Log in `build/evidence/5g10_612/verification.log`.
Modificato il solo replay host. Build PSP e PPSSPP
non rieseguiti.

## 5G10.613 — Conteggi dello scambio Deck–Cimitero

Il percorso già verificato di CMD `0x5B` entra a
`0xCDEAC → 0xD6A40`. REA conferma le scritture dei
conteggi a `0xE98A0` e `0xE98A4`. Il wrapper legge
entrambi i contatori di ciascun lato dopo la transizione
0→1 e li accoda nello stesso evento del lato. Il
payload del tag `0xE1` usa i bit 0–7 per il Deck,
il bit 9 per il lato e i bit 16–23 per il Cimitero.
Valori fuori rappresentazione non vengono accodati.

Lua riceve `event.deck_count` ed `event.graveyard_count`
dopo lo scambio, con `event.player` e senza identità delle
carte. La suite C/Lua verifica conteggi distinti nei due
lati e confronta i valori dopo il consumer. Il replay
MIPS verifica lo scambio reale, inclusi conteggi uguali.
Log dei test e di `make all` in
`build/evidence/5g10_613/verification.log`.
PPSSPP non eseguito.

## 5G10.614 — Esito nativo per pescata esaurita

REA collega il flag di shortfall a `player_state + 0x20`
ai writer `0xD4D5C` e `0xD4DF4` del consumer pescata.
Il valutatore `0x47BB0` legge il flag del lato opposto a
`0x47BEC` e restituisce il motivo 2. `0x47D40` chiama
lo stesso valutatore per entrambi i lati a `0x47D90`
e `0x47DA4`. Salva i motivi a `player_state + 0x2C`
(`0x47DFC` e delay `0x47E0C`), il risultato aggregato
a `0x111C74` e il flag a `0x110454`.

Otto replay nuovi coprono entrambi i giocatori di turno,
nessun shortfall, shortfall per un lato e per entrambi.
Il risultato relativo al giocatore di turno è 1 quando
solo la valutazione del lato di turno restituisce un
motivo, 2 nel caso opposto, 3 quando entrambi lo fanno.
Il controllo senza shortfall lascia l'esito a zero.
Le query non interessate da questo test sono controllate.

I chiamanti diretti REA sono `0x48364`, `0x4AD14`,
`0x4B56C`, `0x4DBEC`, `0xAAE1C`, con JAL
`0x0C011F50` e delay NOP. Resta da verificare quale
chiamante può consegnare un evento una sola volta e se
lo scheduler continua a processare G1 dopo il risultato.
L'evento Lua di esito resta da integrare.

PASS `test_native_draw_native_snapshot_cycle_mips.py`.
Log in `build/evidence/5g10_614/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.615 — Continuazioni del risultato nativo

Il disassemblato REA mostra che un risultato positivo
fa uscire i caller `0x4AD14` e `0x4B56C` verso
`0x4BA18`. Il percorso normale riprende a `0x4AD2C`
o `0x4B584`. Il caller `0xAAE1C` azzera
`0x10D064` e torna attraverso `0xAB220` sul positivo.
Con esito zero continua a `0xAAE3C`.
`0x48364` presenta un'uscita anticipata distinta,
mentre `0x4DBEC` decrementa la profondità del frame.

Sei replay attraversano i tre caller e il valutatore
originale `0x47D40` con e senza shortfall. Si arrestano
alla prima istruzione della continuazione scelta,
verificando indirizzo ed esito aggregato. La prova
conferma che la normale continuazione è saltata
in questi tre casi. L'ammissione e la risoluzione di
un nuovo G1 dopo il risultato restano da verificare.
Il commit del flag di pescata esaurita resta un
confine distinto da valutare per il broker.

PASS `test_native_draw_native_snapshot_cycle_mips.py`.
Log in `build/evidence/5g10_615/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.616 — DRAW_SHORTFALL

`EVENT.DRAW_SHORTFALL` (`0x60`) osserva il dispatcher
`0xCDE4C → 0xD4CBC` di CMD `0x55`, word
`0x0C03532F`, delay NOP. I writer originali
`0xD4D5C` e `0xD4DF4` aggiornano il flag a
`player_state + 0x20`. Il wrapper legge il lato
dal comando attivo prima di chiamare il consumer
e pubblica solo sul passaggio 0→1. Questo copre
anche il Deck già vuoto all'inizio, quando
l'hook di trasferimento della pescata non viene
raggiunto. Un flag già impostato non emette di nuovo.

Lua riceve `event.type == "draw_shortfall"` e
`event.player`. `event.card` è nil. Payload
`0xFF000000 | (side << 9)` sulla wire `0x3F`.
Il trigger osserva il flag prima della successiva
valutazione di esito. La risoluzione G1 in un
duello che termina per shortfall resta da verificare.

Verifiche con `test_native_draw_consumer_mips.py`,
`test_native_draw_native_snapshot_cycle_mips.py`,
`test_multi_effect_runtime.py`, suite scoped
(rilocazione e delay) e `make all`. La prova host
controlla consegna a due osservatori, comando
errato e flag già impostato. Log in
`build/evidence/5g10_616/verification.log`.
PPSSPP non eseguito.

## 5G10.617 — Carte mancanti in DRAW_SHORTFALL

Il disassemblato REA mostra la lettura della terza
halfword del pacchetto in `0xD4D14` e la scrittura
del contatore residuo a `0xD4FA4` (word `0xA486D0C4`).
Il consumer decrementa il residuo in fase 2 dopo
ciascun trasferimento. Nei due rami di shortfall
imposta il flag e disattiva il comando, lasciando
il residuo invariato. Il wrapper cattura la halfword
prima del consumer e la consegna su transizione 0→1.

Lua espone `event.missing_count`, compresa la
richiesta intera quando il Deck è vuoto all'inizio.
I bit 0–15 del tag `0xFF` contengono il residuo,
il bit 16 identifica il lato. La forma con conteggio
zero è respinta dal decoder.

Il replay MIPS verifica il residuo dopo il consumer
per richieste piene, parziali e Deck vuoto. Il test
C/Lua usa 513 carte mancanti per verificare che
l'intero campo attraversi il broker senza troncamenti.
Verifiche e build in `build/evidence/5g10_617/verification.log`.
PPSSPP non eseguito.

## 5G10.618 — Shortfall terminale con Group1 già in coda

Quattro replay promuovono due richieste originali
tramite `0x49E40` e la pompa esterna `0x4E0A0`.
Poi impostano il flag shortfall del lato opposto al
turno e ripetono tre tick per entrambi i lati.
Nel controllo senza shortfall, il selettore avanza
0→1→2→3 e raggiunge prepare a `0x49644`.
Con shortfall, `0x4AD14 → 0x47D40` registra esito 1
a ciascun tick. Il ramo non raggiunge `0x4AD2C`,
il selettore rimane in fase 0 e le due entry attive
rimangono intatte. La fixture usa richieste native
e imposta il flag da host, con foglie controllate.

Il risultato distingue accodamento da esecuzione:
`DRAW_SHORTFALL` osserva il flag, mentre questo
percorso terminale impedisce al selettore Group1
di arrivare al prepare. Non è giustificato forzare
il proseguimento o dichiarare risolto un trigger
di fine duello.

PASS `test_native_draw_native_snapshot_cycle_mips.py`.
Log in `build/evidence/5g10_618/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.619 — Ammissione FIFO della richiesta di pescata

REA identifica `0xBE454 → 0xCD700`, word
`0x0C0335C0`, delay `0x00003821`. Il producer
genera un CMD `0x55` per carta, con quantità 1.
Il FIFO rifiuta inserimenti quando il contatore
`0x10D8C8` ha raggiunto 256 (`0xCD724`) o il valore
globale a `0x10C088` è 3 (`0xCD70C–0xCD714`).
Solo il ramo ammesso incrementa il contatore
a `0xCD7C8`.

Otto replay sui due lati campionano il contatore
prima della JAL e a `0xBE45C`. Con una sola cella
libera si accoda la prima richiesta e si rifiuta
la seconda. A FIFO pieno o stato 3 non si accoda
alcuna richiesta. Una richiesta superiore al
Deck disponibile può accodare entrambi i comandi.
Il ritorno del producer resta 1 per una richiesta
compatibile col Deck anche con FIFO pieno e
resta 0 per il sovrannumero anche se accodato.
Il delta del FIFO è il riscontro di ammissione.

PASS `test_native_draw_consumer_mips.py`, log in
`build/evidence/5g10_619/verification.log`.
Il nuovo replay non dimostra l'ordine tra un
eventuale G1 di richiesta e il consumo del FIFO.
Modificato il solo test host. Build PSP e PPSSPP
non rieseguiti.

## 5G10.620 — DRAW_REQUEST_ADMITTED

`EVENT.DRAW_REQUEST_ADMITTED` (`0x61`) osserva la JAL
`0xBE454 → 0xCD700`, word `0x0C0335C0`, delay
`0x00003821`. Il wrapper conserva i quattro
argomenti e il valore di ritorno. Per un CMD
`0x55` di quantità 1 verifica incremento di una
entry e corrispondenza delle quattro halfword
nella nuova entry del FIFO. Pubblica una volta
per pacchetto ammesso su questo producer.

Il tag `0xFF020000` sulla wire `0x3F` porta
solo il lato nel bit 9. Lua riceve
`event.type == "draw_request_admitted"`,
`event.player` ed `event.card == nil`.
Il trigger riguarda l'ammissione nel FIFO.
Il suo ordine di risoluzione rispetto al
consumer e la possibilità di reagire prima
di un esito terminale restano da verificare.

Le verifiche comprendono il replay originale
di ammissione parziale, FIFO pieno, stato 3 e
sovrannumero, la prova C/Lua con due osservatori,
codice errato e ultima cella, rilocazione e delay
nella suite scoped e `make all`. Log in
`build/evidence/5g10_620/verification.log`.
PPSSPP non eseguito.

## 5G10.621 — Richieste di pescata a lotti

L'inventario REA dei callsite di `0xCD700` con
comando `0x55` individua due JAL aggiuntive nel
percorso delle mani iniziali, `0x46F2C` e
`0x46F7C` (word `0x0C0335C0`, delay
`0x00003821`). Entrambe leggono da `state+0x0C`
la terza halfword del pacchetto. I replay 5G10.392
e 5G10.393 verificano accodamento e consumo validi.

I due siti usano ora il wrapper opzionale di
`DRAW_REQUEST_ADMITTED`. Il payload usa i bit
0–15 per la quantità positiva e il bit 16 per il
lato. Lua riceve `event.draw_count`, che vale 1
nel percorso ordinario di `0xBE454` e può essere
maggiore nei lotti. Ogni pacchetto produce una
consegna, subordinata alla presenza di un
osservatore sul terreno. Log di installazione
`draw_request_failures`, bit 0 ordinario, bit 1
e 2 per i due lotti.

I due ulteriori candidati `0x45E8C` e `0x45EC0`
caricano quantità 5 in `a2` e usano lo stesso
delay. Il ramo è condizionato da `0x111C7C` e
dallo stato lato a `0x10C088`. I siti restano
da verificare tramite replay prima del collegamento.

Verifiche MIPS del draw, C/Lua (quantità 1, 5, 0,
FIFO pieno e opcode estraneo), scoped (rilocazioni)
e `make all` in `build/evidence/5g10_621/verification.log`.
PPSSPP non eseguito.

## 5G10.622 — Producer della mano iniziale da cinque carte

Il frammento REA `0x45DE8–0x45EC8` copia il lato
iniziale da `0x10C090` a `0x111C60`. Nel ramo
ordinario accoda il comando 1 e poi due CMD `0x55`
di quantità 5, prima per il lato iniziale e poi per
l'altro. Le JAL `0x45E8C` e `0x45EC0` puntano
a `0xCD700`, word `0x0C0335C0`, delay
`0x00003821`. Con il gate remoto `0x111C7C` e
stato 2 del lato iniziale il ramo salta i pacchetti.

Sei replay attraversano i due lati, il percorso
ordinario, il FIFO con due celle libere e il gate
remoto. A capacità ridotta entrano comando 1 e
primo lotto, mentre il secondo resta fuori.
Il replay esegue il producer e il FIFO originali
con import di supporto controllati.

I due siti aggiunti al wrapper indipendente di
`DRAW_REQUEST_ADMITTED` usano i bit 3 e 4 di
`draw_request_failures`. Lua riceve
`event.draw_count == 5` per ogni lotto accodato,
se esiste un osservatore idoneo. La prova non
stabilisce che il terreno contenga osservatori
nella fase di apertura reale.

Verifiche MIPS del draw, suite C/Lua, verifica delle
due rilocazioni e `make all` in
`build/evidence/5g10_622/verification.log`.
PPSSPP non eseguito.

## 5G10.623 — FIFO di pescata e richieste Group1 pendenti

REA mostra due finestre. `0x48340 → 0x4E0A0`
porta alla pompa Group1. Con selettore e frame
inattivi, la JAL `0x4E0E4 → 0xBCCF4` (word
`0x0C02F33D`, delay NOP) decide se la pompa può
raggiungere `0x4E108 → 0x4DE54` per promuovere
le richieste pendenti. Il dispatcher comandi è
chiamato separatamente da `0x48418 → 0xCE07C`.

Quattro replay sui due lati inseriscono una
richiesta Group1 tramite `0x49E40` originale e
predispongono un CMD `0x55` nel FIFO. Con il
ritorno idle controllato di `0xBCCF4` la pompa
promuove la richiesta lasciando intatto CMD
`0x55`. Con ritorno busy la richiesta resta
pendente e il FIFO resta intatto anche qui.
Il replay isola la scelta della pompa e non
stabilisce l'ordine completo delle due finestre
nello scheduler di duello. Restano da verificare
il gate `0xBCCF4` reale e l'alternanza dei caller.

PASS `test_native_draw_native_snapshot_cycle_mips.py`.
Log in `build/evidence/5g10_623/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.624 — Gate Group1 originale con FIFO di pescata

REA localizza la lettura del latch `0x111CAC` a
`0xBCD10`. A zero, `0xBCCF4` ritorna zero prima
di consultare le routine di supporto. A uno,
esegue i controlli, a partire da
`0xBCD24 → 0x488E4`. Il dispatcher comandi
scrive 1 a `0xCD8D4` (word `0xAC641CAC`).
Il termine del ramo senza lavoro azzera il latch
a `0xBD190`.

Quattro replay eseguono il gate originale con un
CMD 0x55 nel FIFO e una richiesta G1 già pendente.
Con latch zero il gate lascia promuovere G1,
malgrado il FIFO popolato. Con latch uno e prima
routine bloccante `0x66700` controllata a 1, il
gate percorre il ramo busy e lascia la richiesta
pendente. Il CMD 0x55 resta invariato in entrambi
i casi. Il test copre i due lati.

Questo verifica che la sola presenza del pacchetto
nel FIFO non determini la precedenza. La relazione
tra entrata nel dispatcher, latch e tick alternati
resta da riprodurre al livello del chiamante.
PASS `test_native_draw_native_snapshot_cycle_mips.py`.
Log in `build/evidence/5g10_624/verification.log`.
Modificato il solo replay host. Build PSP e PPSSPP
non rieseguiti.

## 5G10.625 — Latch al dispatch della pescata

Quattro nuovi replay attraversano producer nativo
`0xBEBFC`, FIFO e pompa `0xCE07C` con Deck vuoto
e con una carta, sui due lati. Dopo l'inserimento
(`0xBE454 → 0xCD700`) il contatore FIFO è 1 e il
latch `0x111CAC` resta 0. La pompa copia il pacchetto
attivo e passa da `0xCE224 → 0xCD8C4` (word
`0x0C033631`, delay NOP). All'ingresso del dispatcher
il latch è ancora 0. La scrittura a `0xCD8D4` lo
porta a 1 prima dell'ingresso in `0xD4CBC`. A Deck
vuoto lo shortfall viene registrato nello stesso
passaggio. Il replay usa import di UI e copia controllati.

Con la prova 5G10.624, il dato delimita due finestre:
dopo l'ammissione una richiesta G1 può trovare il gate
libero, mentre a partire dal dispatcher entra in gioco
il latch. L'ordine nell'intero scheduler dipende ancora
dal chiamante e dallo stato del frame.

PASS `test_native_draw_consumer_mips.py`. Log in
`build/evidence/5g10_625/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.626 — Trasporto Group1 dei payload pescata

Il replay estende la wire `0x3F` con i payload
`DRAW_REQUEST_ADMITTED` (`0xFF02` nel campo alto)
e `DRAW_SHORTFALL` (`0xFF00`), compreso residuo
65535. `0x49E40` conserva la word completa nel
contesto visto dal controllo. `0x4DE54` conserva
i 24 byte del contesto promosso. Il ramo differito
`0xEFEE0` conserva il payload nel pacchetto e
nel contesto ricostruito all'arrivo.

I nuovi casi accodano entrambe le forme per
lo stesso titolare, in entrambi gli ordini e con
duplicato identico. Il trasporto le mantiene
distinte quando i payload differiscono e non
perde la seconda richiesta. Il controllo finale
è modellato dalla fixture. Il risultato riguarda
il trasporto e non la risoluzione dopo uno
shortfall terminale.

PASS `test_native_field_departure_g1_mips.py`:
24 casi locali di ammissione/rigetto, 12 coppie
locali, 12 coppie differite e 12 materializzazioni
differite totali. Log in
`build/evidence/5g10_626/verification.log`.
Modificato il solo replay host. Build PSP e PPSSPP
non rieseguiti.

## 5G10.627 — DRAW_BATCH_COMPLETED

Il consumer CMD `0x55` decrementa la terza halfword
a `0xD4FA4`. Con residuo zero libera il comando a
`0xD4FE4`. Il percorso di shortfall libera invece
il comando prima del decremento. Il wrapper comune
a `0xCDE4C → 0xD4CBC` richiede fase 2 e residuo 1
all'ingresso, residuo zero e comando inattivo al
ritorno. L'installazione è abilitata anche per il
solo nuovo evento.

`EVENT.DRAW_BATCH_COMPLETED` (`0x62`) espone
`event.player` e `event.card == nil`. Il tag
`0xFF040000` conserva solo il lato. L'evento indica
che il consumer ha terminato il pacchetto. Per
osservare l'inserimento della carta in Mano si usa
`EVENT.DRAW`, che verifica il descrittore.

Il replay MIPS verifica il residuo finale per
richieste piene e parziali e i casi di deviazione.
La suite C/Lua verifica un lotto di due unità, una
sola consegna a due osservatori al termine, un
tick successivo inerte e la regressione shortfall.
Log di test e build in `build/evidence/5g10_627/`.
PPSSPP non eseguito.

## 5G10.628 — Confine del completamento di pescata nel dispatcher

Il replay campiona il pacchetto in `0xCDE4C` e al
ritorno della JAL a `0xCDE54`, gli stessi confini
usati dal wrapper di `DRAW_BATCH_COMPLETED`.
Dieci casi sui due lati distinguono lotto completo,
shortfall dopo una pescata parziale, Deck già vuoto,
quantità zero e deviazione della carta. Il passaggio
da fase 2 con residuo 1 a residuo 0 e comando inattivo
avviene una sola volta per lotto esaurito, anche se
l'append in Mano non avviene nel caso deviato.
La decisione di deviazione resta controllata dalla
fixture, mentre dispatcher e consumer sono originali.

PASS `python3 tests/test_native_draw_consumer_mips.py`.
Log in `build/evidence/5g10_628/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.629 — Pescata deviata verso il Deck Fusione

Il consumer estrae dal Deck con `0xDFAD0` e passa
all'inserimento `0xE9E0C`. Il classificatore
`0xFC110`, controllato a 3 nel replay, seleziona
`0xE9E9C → 0xDF730`. Il delay `0x000227C2`
ricava il lato di destinazione dal bit 13 del
descrittore. Il remover della pescata aggiorna
il Deck sorgente. L'append originale copia il
descrittore a `0xDF770` e incrementa il contatore
Deck Fusione a `0xDF780`.

Quattro replay incrociano i due lati di pescata e
destinazione. La Mano rimane invariata, il Deck
sorgente perde una carta e il Deck Fusione
destinatario conserva il prefisso e acquisisce il
descrittore esatto. Il pacchetto termina senza
shortfall. Il ramo attraversa il callsite già
agganciato da `ADDED_TO_FUSION_DECK`, mentre
`DECK_DEPARTURE` osserva il decremento sorgente.

PASS `python3 tests/test_native_draw_consumer_mips.py`.
Log in `build/evidence/5g10_629/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.630 — Uscita dal Deck prima della destinazione

REA individua un'unica JAL diretta al pop per indice
`0xDF934`, a `0xDFAE4` (word `0x0C037E4D`, delay
`0x27A6001C`). Il chiamante passa lato, indice zero
e puntatore al descrittore di uscita. Sul successo il
remover restituisce 1 a `0xDF9D8`. A `0xDFAEC` il
Deck è già diminuito e l'append non è ancora iniziato.

`DECK_DEPARTURE` durante la pescata ora si accoda sul
ritorno dal pop, prima di `DRAW` o
`ADDED_TO_FUSION_DECK`. Il wrapper conserva i parametri
e il valore di ritorno e richiede decremento di una
entry. Il vecchio accodamento a valle dell'append è
rimosso. L'ordine verificato riguarda l'accodamento,
con consegna Group1 soggetta alla finestra nativa.

Il replay deviato verifica conteggi a `0xDFAEC` e
all'ingresso `0xDF730`, sui quattro incroci di lato.
Suite C/Lua, MIPS, verifica della rilocazione e build in
`build/evidence/5g10_630/`. PPSSPP non eseguito.

## 5G10.631 — DRAW_REDIRECTED_TO_FUSION_DECK

Il wrapper di `0xD4E1C → 0xDFAD0` espone la
deviazione verificata in 5G10.629. Prima della
chiamata cattura la cima del Deck sorgente e
il contatore del Deck Fusione individuato dal
bit 13 del descrittore. Dopo il ritorno richiede
rimozione dal Deck, Mano invariata e append con
lo stesso descrittore completo. La sottoscrizione
al solo evento installa questo wrapper.

`EVENT.DRAW_REDIRECTED_TO_FUSION_DECK` (`0x63`)
espone `event.player` (lato della pescata) e
`event.destination_player` (lato del Deck Fusione).
Il tag `0xFF060000` trasporta i due lati nei bit 9
e 0. `event.card` è nil. Il replay MIPS attraversa
i quattro incroci di lato con classificatore
controllato. Il test C/Lua verifica un commit
fra lati opposti e rifiuta l'append di una copia
omonima con seriale diverso.

Verifiche e build in `build/evidence/5g10_631/`.
PPSSPP non eseguito.

## 5G10.632 — Commit dei segnalini

Il dispatcher CMD `0x3C` chiama `0xD1914` da
`0xCDCBC` con delay NOP. REA mostra il delta
firmato a `0xD1954` e il canale a `0xD1960`.
In fase 0 il canale 0 scrive a `0xD19FC`
(word `0xACA30000`) in
`player_state + 0x3C + 20*slot`, dopo il limite
di capacità e il minimo a zero. Il canale 1
scrive allo stesso offset a `0xD1A74` (word
`0xAC620000`), con minimo zero. In fase 1
l'attesa UI non modifica di nuovo il contatore.

Ventotto replay verificano i due lati e gli slot
0 e 4, incremento, saturazione, rimozione,
nessuna variazione al limite, slot senza carta
e i due canali. Il lookup carta e la capacità sono
controllati, mentre il clamp e le scritture sono
nativi. Il delta effettivo è la differenza tra
contatori prima e dopo, e può divergere da quello
richiesto. Il trigger Lua di commit resta da
integrare usando il soggetto fisico.

PASS `python3 tests/test_native_counter_commit_mips.py`.
Log in `build/evidence/5g10_632/verification.log`.
Aggiunto il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.633 — COUNTERS_CHANGED

`EVENT.COUNTERS_CHANGED` (`0x64`) usa il wrapper
opzionale `0xCDCBC → 0xD1914` con delay NOP,
sul commit di fase 0 verificato in 5G10.632.
Il contatore a `slot + 0x0C` viene campionato
prima e dopo. Si accoda solo per una variazione
effettiva su una stessa istanza scoperta, con
canale 0 o 1 e delta rappresentabile in int16.
Il payload della wire `0x3F` usa il tag
`0xA8000000` con maschera `0xF8000000` e porta
delta firmato, seriale fisico, lato e canale.
Il controllo G1 riconduce lato e seriale a una
sola istanza scoperta nella zona Mostri.

Lua riceve `event.player`, `event.card`,
`event.counter_delta` ed `event.counter_channel`.
La famiglia riguarda il consumer CMD `0x3C`
nei due canali verificati. Le altre routine
di scrittura e i canali superiori restano da
censire per il trigger.

Replay MIPS (28 casi), test host C/Lua (delta
effettivi +2 e −3, due osservatori, seriale 511,
nessuna variazione, fase successiva), verifica
rilocazione e build in `build/evidence/5g10_633/`.
PPSSPP non eseguito.

## 5G10.634 — Canali con record nel CMD 0x3C

Per canali superiori a 1, REA mostra il ciclo di
allocazione `0xD1A94 → 0xD8D2C`: un record tipo 3
per unità, campo ID del record uguale al canale,
valore zero. La rimozione conta i record con
`0xD1ABC → 0xDAD48 → 0xDAC5C`, poi limita il
numero di iterazioni e chiama `0xD1B10 → 0xD8F5C`.
Il contatore `slot+0x0C` appartiene ai canali 0/1.

Otto replay sui canali 2 e 513, due lati e due slot,
verificano pool, link, rimozione oltre disponibilità
e richiesta a lista vuota. Nel controesempio con
record tipo 1 omonimo davanti al tipo 3, il conteggio
del tipo 3 abilita la rimozione ma il remover toglie
il tipo 1: cerca lo stesso ID in un record con tag
minore di 6. Per un evento affidabile serve il delta
effettivo del tipo 3, acquisito dalla catena prima e
dopo. Restano da definire il trasporto del canale a
16 bit e l'autenticazione del soggetto nel broker.

PASS `python3 tests/test_native_counter_commit_mips.py`
(28 casi diretti e 8 sui record).
Log in `build/evidence/5g10_634/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.635 — COUNTERS_CHANGED per canali con record

Il wrapper del CMD `0x3C` ora conta i record con
ID canale e tag basso 3 seguendo la lista da
`player_state + 0x3A + 20*slot`. Il pool parte da
`player_state[0] + 0x276C`. Il conteggio rispecchia
`0xDAD48 → 0xDAC5C` e rifiuta indici fuori pool
o cicli. La differenza fra conteggi, e non il delta
richiesto, decide se accodare. Il controllo fisico
conserva lato e seriale del mostro scoperto.

I tag `0xB0` e `0xB8` con maschera `0xF8`
portano il canale integrale a 16 bit, seriale,
lato e direzione. Lua riceve `counter_increased`
per tutti i canali. `counter_delta` è preciso
per i canali 0/1 e per variazioni di un solo
record nei canali superiori. Le variazioni
multiple dei canali superiori hanno
`counter_delta == nil`, perché la word porta
canale completo e soggetto fisico. Il trasporto
dell'ampiezza esatta per quei casi resta aperto.

Verifiche MIPS del consumer e test C/Lua su
canale 513, record omonimo di tipo diverso,
variazione di una e più unità e lista ciclica.
Log di build e test in `build/evidence/5g10_635/`.
PPSSPP non eseguito.

## 5G10.636 — Azzeramento dei segnalini quando si copre un mostro

REA collega `0xD107C` e `0xD1480` al cleanup
`0xD9730` (word `0x0C0365CC`). A `0xD9788`
si forma `s1 = player_state + 0x30 + 20*slot`.
La scrittura `0xD989C` (word `0xAE20000C`)
azzera quindi il contatore dello slot. La stessa
routine seleziona i record dei tipi 2, 3, 7 e 9
per l'unlink via `0xD9804 → 0xD8AE0`.

Otto replay sui due lati, slot 0 e 4, verificano
che con carta presente il contatore si azzeri,
il record tipo 3 venga rimosso e il record
omonimo tipo 1 resti. Lo slot adiacente rimane
intatto. Un record terreno con ID zero salta
l'azzeramento. L'azzeramento del record tramite
import rimane controllato.

Il cleanup non passa da CMD `0x3C`. La consegna
Lua di queste variazioni resta da integrare,
con visibilità da verificare ai caller prima
di esporre dati su una carta coperta.

PASS `test_native_g1_bonus_unlink_mips.py` e
`test_native_counter_commit_mips.py`.
Log in `build/evidence/5g10_636/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

## 5G10.637 — COUNTERS_CLEARED_ON_SET

REA mostra che i due caller di `0xD9730` raggiungono
la pulizia dopo il controllo del campo faccia a zero.
Per `0xD107C` il delay è `0x02002821`, per
`0xD1480` è `0x02A02821`. Entrambi sono opzionali
e indipendenti. Il wrapper richiede un mostro
coperto prima e dopo con stesso ID e seriale,
contatore positivo rappresentabile in uint16
prima della pulizia e zero dopo.

`EVENT.COUNTERS_CLEARED_ON_SET` (`0x65`) espone
`event.player`, `event.position` (0–4),
`event.cleared_count` ed `event.card == nil`.
Il payload `0xC1000000` conserva solo questi dati.
L'evento riguarda il contatore diretto dello slot.
I record di tipo 3 rimossi dalla stessa pulizia
richiedono un'attribuzione separata ai canali,
poiché quel tipo contiene anche altri effetti.

Verifiche MIPS del reset e dei canali, test C/Lua
con 40000 segnalini, mostro scoperto, ripetizione
e due osservatori, verifica delle rilocazioni e
build in `build/evidence/5g10_637/`.
PPSSPP non eseguito.

## 5G10.638 — Ordine fra copertura e reset del contatore

Otto replay attraversano i consumer originali
CMD `0x34` e `0x35`, sui due lati, in fase 2
con UI libera o occupata. All'ingresso di
`0xD9730` il campo faccia a `slot+8` vale
già zero e il contatore a `slot+0x0C` vale
ancora 9. Alla continuazione `0xD1084` o
`0xD1488` il mostro rimane coperto e il
contatore vale zero. Il caso busy non entra
nella pulizia e conserva il contatore.

Il percorso CMD `0x34` usa il terzo halfword
a 1 per lo XOR faccia. CMD `0x35` usa il suo
ramo di toggle separato. Gli import UI e le
foglie ausiliarie indicate nella fixture
sono controllati. Questo verifica la guardia
di visibilità e il momento di commit usati
da `COUNTERS_CLEARED_ON_SET`.

PASS `python3 tests/test_native_g1_cover_bonus_mips.py`.
Log in `build/evidence/5g10_638/verification.log`.
Modificato il replay host. Build PSP e PPSSPP non rieseguiti.

### 5G10.639 — Direzione del cambio di posizione in Lua

Il consumer CMD `0x34` legge `field+6` a `0xD1048` (`96230006`),
normalizza il valore a booleano a `0xD104C` (`0003182B`),
lo inverte a `0xD1050` (`38630001`) e lo scrive a `0xD1054`
(`A6230006`). La posizione è attacco per zero e difesa per
un valore diverso da zero. Evidenza REA/objdump del consumer in
`build/evidence/5g10_268/rea-position-commit.json`. Il provider
Ghidra di REA rifiuta il PRX PSP rilocabile. REA/objdump ha
verificato l'identità dell'artefatto EU (evidenza
`ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`).

Nella condizione Lua, `EVENT.POSITION_CHANGED` espone `event.previous_position` ed
`event.position` con valori `"attack"` o `"defense"`. Il wrapper
confronta il valore logico prima e dopo il consumer, conservando il
controllo sull'istanza fisica. Il payload G1 porta la destinazione nel
bit 23 per questo evento. Ai destinatari che ricevono solo il giocatore
di una carta coperta i campi di posizione risultano `nil`.

### 5G10.640 — MONSTER_REVEALED dal CMD 0x34

Il producer `0xC256C` trasmette lo XOR faccia nel terzo
halfword del comando. Nel consumer `0xD0E88` la sequenza
`0xD1058–0xD1060` legge `field+8`, applica lo XOR
(`02831826`) e scrive lo stato risultante (`A6230008`).
Se lo XOR è attivo, `0xD11A0 → 0xD8044` notifica il nuovo
stato con lato, slot e codice 19 nel delay slot.
Evidenza REA/objdump
`ev_4786d23180959305ac7dc5ad26bf184212d69056609cf0e6cf8ac3a91e59a1a4`
in `build/evidence/5g10_268/rea-position-commit.json`.

Il wrapper di `0xCDC3C` pubblica anche
`EVENT.MONSTER_REVEALED` per il passaggio coperto → scoperto
della stessa istanza. Usa il G1 esistente e la carta è
visibile a entrambi. Se la posizione cambia, resta disponibile
il distinto `POSITION_CHANGED`. Una sottoscrizione al solo reveal
richiede ora anche questo hook opzionale. Il percorso CMD `0x35`
continua a usare il proprio callsite `0xD14C8`.

Il replay MIPS attraversa busy, cambio di posizione a faccia
invariata, copertura e scoperta sui due lati. La fixture host
verifica le ammissioni per i due eventi e l'assenza di
ripetizione quando lo stato resta invariato. PPSSPP non eseguito.

### 5G10.641 — Cambio faccia Magia/Trappola fuori dal callback dei mostri

Nel CMD `0x35`, `0xD1448–0xD1454` legge `field+8`,
normalizza e inverte la faccia. Il terzo halfword del
pacchetto non determina il valore di questa scrittura.
Il quarto halfword, bit 3, salta il ramo a `0xD1440`.
Il ramo busy di `0xD1434` evita anch'esso la mutazione.
Il filtro slot < 5 a `0xD14B0–0xD14B4` si applica
alla notifica `0xD14C8`, successiva alla scrittura.

I 64 replay di fase 2 verificano i due lati, slot
Mostro 0/4 e slot Magia/Trappola 5/10, copertura,
scoperta, busy e bit 3. Deliberatamente il terzo
halfword contiene la faccia precedente. Il callback
per i mostri segue sempre una mutazione e non si
raggiunge per gli slot Magia/Trappola. Sedici replay
ulteriori catturano il pacchetto prodotto da
`0xC2038 → 0xCD700` per lo slot 5 e lo consumano
nel corpo originale a `0xD11FC`, con mutazione della
faccia e senza il callback a `0xD14C8`. Il FIFO e
le verifiche ausiliarie del producer sono controllati.

La copertura Lua attuale, agganciata a `0xD14C8`,
riguarda quindi solo i Mostri. Il dispatcher
`0xCDC4C → 0xD11FC` è il confine candidato per
confrontare faccia e identità prima e dopo anche
sugli slot Magia/Trappola. Una variazione di faccia
su questa via non prova l'attivazione di una carta.

Evidenze REA locali `ev_06fc3e24ee5bc20256ef3e7b54f3f3b30995d4fa2ab7b81cd4fed4eb9b348d81`
e `ev_39df917415db74b20d3fd8e1a946844cbfc97a8060b170587a6674721563a9a2`.
Replay in `test_native_g1_cover_bonus_mips.py` e
`test_native_reveal_event_mips.py`. Log in
`build/evidence/5g10_641/verification.log`.

### 5G10.642 — SPELL_TRAP_FACE_CHANGED

Il wrapper opzionale intercetta la JAL rilocata
`0xCDC4C → 0xD11FC` (word su disco `0x0C03447F`,
delay NOP). Per CMD `0x35`, fase 2 e slot 5–10
campiona faccia e istanza, invoca il consumer originale
una volta e verifica la transizione al ritorno.
Il confronto richiede ID e seriale fisico invariati.
Il callback `0xD14C8` per i Mostri rimane indipendente.

Il trigger logico `0x66` usa il G1 esistente (wire
`0x3F`, tag `0xC2000000`). Nella condizione Lua
`EVENT.SPELL_TRAP_FACE_CHANGED` espone `event.player`,
`event.position` (slot fisico 5–10) ed `event.face_up`.
La copertura trasporta soltanto lato e slot e
`event.card` è `nil`. La scoperta include il seriale.
L'identità è disponibile se lo stesso seriale è ancora
visibile nello slot al check G1. Questo confine
misura la faccia e lascia la semantica di attivazione
ai trigger di Magia e Trappola già dedicati.

Verifiche: replay di fase 2, fixture C/Lua con due
osservatori, busy, sostituzione fisica, payload coperto
e scoperto, verifica rilocazione e build.
I dettagli REA del consumer sono in 5G10.641. PPSSPP
non eseguito.

### 5G10.643 — Limite del producer CMD 0x34

A `0xC25B8` (`2A820005`) il producer `0xC256C`
verifica slot < 5. Per gli slot superiori esce a
`0xC25C4` con zero nel delay slot. Otto contrasti sui
due lati, slot 5 e 10 e due stati di faccia verificano
che questa via salta coda, publisher e G1. Inserendo
artificialmente lo stesso comando già in fase 2,
il consumer a `0xD0E88` aggiorna posizione e faccia
anche in uno slot Magia/Trappola. La mutazione del
consumer da sola non dimostra l'esistenza di un
producer reale per quegli slot.

La copertura Magia/Trappola resta al CMD `0x35` finché
non emerge un producer CMD `0x34` che ammetta slot 5–10.
Evidenze REA `ev_4978dc74de71a144bebda0e2b5fc17640bfd651dce3ec6d7671cb18083d4e4af`
e `ev_bba6b124b206db8c37076b85501e73ba140abb625f936a12b4ce03ab4de7de63`.

### 5G10.644 — Rimozione di un record di relazione via CMD 0x37

Il producer `0xC15C4` riceve lato e slot bersaglio,
coordinate della sorgente e modalità prima corrispondenza
o tutte. `0xC15F4 → 0xDA1DC` richiede un bersaglio
occupato e cerca nella relativa lista un record di classe
almeno 6 con chiave sorgente `side | (slot << 8)`.
`0xC1628 → 0xCD700` accoda `0x37 | target_side << 15`
con secondo halfword `0x0A00 | target_slot` e chiave al
terzo halfword. Il consumer usa `0xD1724 → 0xD8ED4`;
quest'ultimo seleziona per classe almeno 6 e chiave esatta
prima di chiamare `0xD8AE0`.

Trentadue replay passano dal producer al consumer per le
classi 10 e 11. Il record di classe 1 con la stessa chiave
e quello di classe alta con chiave diversa sono preservati.
Sorgente non corrispondente e bersaglio vuoto non accodano.
Il test col vero unlink verifica l'aggiornamento dei link,
con il FIFO, l'azzeramento importato e il segnale controllati.

Per un trigger Lua occorre campionare i record 10/11 prima
e dopo il consumo. Il solo completamento del CMD è
insufficiente: il walker può rimuovere altre classi,
oppure non trovare più la chiave al momento del consumo.
La chiave nel pacchetto rappresenta coordinate, quindi va
verificata la continuità dell'istanza prima di esporre
riferimenti Lua.

REA/objdump del consumer e dei walker registrato in
`build/evidence/5g10_97/`. Disassemblati locali del producer
e del lookup, più replay, in `build/evidence/5g10_644/`.

### 5G10.645 — RELATION_REMOVED in Lua

Il dispatcher `0xCDC6C → 0xD1660` (word su disco
`0x0C034598`, delay NOP) è agganciato con un hook
opzionale per CMD `0x37`. Sul ramo che rimuove record
di classe almeno 6 per chiave sorgente, il wrapper
conta esclusivamente le classi 10 e 11 prima e dopo
il consumer. La scansione è limitata al pool nativo
e rigetta link fuori intervallo o ciclici. Il consumer
viene invocato una volta e la diminuzione viene
pubblicata solo dopo il completamento del comando.

`EVENT.RELATION_REMOVED` (logico `0x67`) usa la wire
G1 `0x3F` e un tag distinto `0x70000000`. Il payload
mantiene lato, slot e seriale fisico di entrambi gli
operandi con lo stesso layout di `RELATION_ESTABLISHED`.
La condizione Lua riceve `event.source` e `event.card`
per sorgente e bersaglio. Entrambe devono essere ancora
presenti e scoperte con le chiavi attese. Un comando
produce al massimo una notifica per coppia anche
quando rimuove più record. Restano da censire le
rimozioni con sorgente già uscita e quelle che
raggiungono l'unlink da altri consumer.

Replay originali e disassemblati documentati in
5G10.644. Fixture C/Lua con due osservatori, comando
consumato senza rimozione, seconda rimozione a lista
vuota, sostituzione fisica e rimozione di altra classe.
Verifica delle rilocazioni e build in
`build/evidence/5g10_645/verification.log`.
PPSSPP non eseguito.

### 5G10.646 — Sorgente assente o sostituita nella rimozione del legame

`0xC164C` costruisce la chiave sorgente a `0xC166C`
e invoca `0xC15C4` da `0xC1688` durante la scansione
di 11 slot per lato. Il CMD `0x37` conserva la chiave
di coordinate. Due replay con `D8AE0` originale catturano
il pacchetto da questa scansione. Tra accodamento e
consumo, la fixture svuota lo slot sorgente o inserisce
un altro ID. In entrambi i casi viene rimosso il record
del bersaglio. La mutazione della sorgente è controllata.

Il contratto 5G10.645 attribuiva il legame all'istanza
presente nello slot al momento del consumo. Lo
sostituiscono `event.source_player` e `event.source_position`,
che rappresentano la chiave nativa. `event.source` è
`nil` anche con slot occupato. Il riferimento
`event.card` rimane il bersaglio scoperto revalidato
tramite seriale. Il payload rigetta i bit seriale
sorgente ora riservati. L'evento viene consegnato
anche se lo slot sorgente è vuoto.

Disassemblato locale di `0xC164C` in
`build/evidence/5g10_644/source-removal.asm`.
La fixture C/Lua verifica sorgente assente, coordinate,
due osservatori e sostituzione del bersaglio.
Log in `build/evidence/5g10_646/`.

### 5G10.647 — RELATION_REMOVED quando la sorgente viene coperta

Dopo la pulizia dei record propri, `0xD9730` forma la
chiave dello slot sorgente a `0xD9824` e passa i 12
head per lato a `0xD9864 → 0xD8ED4`, con a2=1 nel
delay slot. Il walker scollega le corrispondenze
di classe almeno 6 per chiave su ciascuna lista.
Il replay originale conferma la rimozione di entrambi
i record 10/11, conservando un record di chiave diversa
e uno di classe 1 con la stessa chiave. Provati i due
lati e gli slot bersaglio 5, 10 e 11. Lo slot 11 è
incluso nel replay nativo e resta interno al motore.

Gli hook di pulizia già verificati a `0xD107C` e
`0xD1480` sono ora richiesti anche da una
sottoscrizione a `RELATION_REMOVED`. Il wrapper
campiona le istanze scoperte con record corrispondenti,
invoca una sola volta la pulizia originale e accoda
una notifica per bersaglio fisico la cui conta
10/11 è diminuita. Si applica lo stesso contratto Lua
di 5G10.646, con la sorgente identificata per coordinate.

Evidenza REA del corpo iniziale
`ev_b941ad81d06b35c0fe1d705e89f7da40539aacfe29821f1ecf38e09d60967702`.
Coda del disassemblato locale in
`build/evidence/5g10_647/cover-tail.asm`.
La fixture C/Lua verifica prima transizione e ripetizione.
PPSSPP non eseguito.

### 5G10.648 — Continuità dei legami durante il cambio di controllo

Il CMD `0x3D` copia il record terreno di 20 byte,
compresa la testa della lista a slot+0x0A, e poi
azzera il vecchio slot. `0xD0910 → 0xD9994`
(JAL `0x0C036665`) riceve le coordinate vecchie
e nuove come `side | (slot << 8)`. Il callee
visita gli 11 slot occupati per lato. Con classe
almeno 6 e chiave vecchia corrispondente,
`0xD9A28` (`0xA5A50000`) riscrive il primo
halfword del record con la nuova chiave.

Otto replay attraversano il consumer completo
con il callee originale per classi 10 e 11,
due lati e due coppie di slot. Il legame in
entrata conserva la testa sulla carta trasferita.
Il legame in uscita conserva il record e usa le
nuove coordinate. Il record di classe 1 con
chiave uguale, il record con chiave diversa e i
puntatori next rimangono invariati. Gli import
di copia e azzeramento restano controllati.

Questo commit continua a usare `CONTROL_CHANGED`.
Una conta per chiave vecchia fatta attraverso
questo consumer scambierebbe la riscrittura per
una rimozione. Il replay non copre il CMD `0x3E`.

Disassemblati in `build/evidence/5g10_648/transfer.asm`
e `rekey.asm`. Identità PRX verificata con
REA `ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.649 — Continuità dei legami nello scambio CMD 0x3E

In fase 0 il consumer `0xD09D8` chiama il riscrittore
`0xD9994` da `0xD0B88`, `0xD0B9C` e `0xD0BA8`
(JAL `0x0C036665` in tutti e tre i siti). La prima
chiamata sposta le chiavi da A a un valore temporaneo
distinto, la seconda da B ad A, la terza dal valore
temporaneo a B. Questo conserva l'origine di entrambe
le classi di legami attraverso lo scambio.

Cinquanta replay del producer e delle fasi native
0, 1 e 2 eseguono il riscrittore originale, su tutti
gli slot mostro dei due lati. Le teste in entrata
seguono le carte e i legami in uscita sul terzo slot
sono riscritti nei due sensi. Classe bassa, chiave
estranea e campi next sono preservati. La fase 0
lascia temporaneamente vuoti i descrittori visibili.
Lo scambio materiale è verificato a fine consumer.

Il percorso resta coperto dagli eventi di cambio di
controllo. Un osservatore di rimozione non deve
interpretare la vacanza intermedia o la riscrittura
delle coordinate come distruzione dei legami.

Evidenza REA/objdump
`ev_a23e4296ac8ccd64d83db63b118ca4d85f530b99791874ba577d24f80b44badb`.
Copia, zero e altre foglie del motore restano
controllati nel replay. Asset originali locali.

### 5G10.650 — Cambio di bersaglio di un legame

`0xC1AD0` chiama `0xDA350` da `0xC1B0C` per
cercare il primo bersaglio occupato con la chiave
sorgente, per lato e slot crescenti. Con bersaglio
presente, `0xC1B38 → 0xDA1DC` restituisce la classe
esistente e `0xC1B50 → 0xC15C4` accoda la rimozione
con modalità tutte. Poi `0xC1B64 → 0xC1884` accoda
la creazione sul nuovo bersaglio con la classe recuperata.
Se la ricerca restituisce `0xFFFF`, la classe predefinita
è 10 e viene accodata solo la creazione.

Otto replay sui due lati, con legami 10/11 o senza
legame precedente, verificano l'ordine dei pacchetti
`0x37` e `0x42` e la notifica nativa `0x18`
sul nuovo bersaglio. Nei casi positivi il primo
pacchetto è riprodotto fino all'unlink originale.
Il punto di inserimento FIFO è controllato. Il
consumer `0x42` è verificato separatamente nella
suite di commit dei record.

La via usa i confini Lua già coperti da
`RELATION_REMOVED` e `RELATION_ESTABLISHED`.
I due pacchetti hanno commit distinti. L'ordine di
risoluzione delle risposte G1 fra i due commit
richiede una prova separata.

Disassemblati del retarget e della ricerca in
`build/evidence/5g10_650/`. Identità PRX verificata
con REA `ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.651 — Conferma del record per RELATION_ESTABLISHED

Il consumer CMD `0x42` chiama `0xD4630 → 0xD8D2C`
con coordinate bersaglio, classe e chiave sorgente.
L'append aggancia il nuovo nodo a `0xD8D94` e scrive
la chiave a `0xD8DD4`. Il consumer segnala e azzera
il comando a `0xD4650`, senza usare l'indice
restituito dall'append come esito. Lo stato attivo
azzerato da solo non certifica un nuovo record.

Il wrapper ora confronta la conta della stessa chiave
e della classe esatta (10 o 11) prima e dopo il
consumer. G1 richiede un aumento, le due identità
scoperte e un comando completato. La scansione
usa il pool e la guardia di integrità condivisi con
la rimozione dei legami. L'installazione verifica
anche la dimensione dell'immagine per il pool.

La fixture C/Lua verifica un comando concluso senza
scrittura, una scrittura effettiva, la ripetizione
senza append e la sostituzione del bersaglio.
I 16 replay nativi di commit restano verdi.
Il controesempio senza scrittura è controllato nel
test host. Il disassemblato di `0xD8AB0` mostra
una ricerca senza controllo esplicito del limite
nel corpo campionato, quindi la fixture non attribuisce
al motore una gestione sicura del pool saturo.

Evidenza REA/objdump
`ev_32f3d4f5d75b820ec17467420f4e5d4c75d2b6e13742a3ff3cd99d44160f3f84`
e `ev_ea86ba142b8f064d371d973176ae03f27ba3aff5b231dd075bc42038bc1cf3ff`.
Test e build in `build/evidence/5g10_651/verification.log`.
PPSSPP non eseguito.

### 5G10.652 — Classe del legame stabilito in Lua

Il CMD `0x42` legge il quarto halfword a `0xD4568`,
lo passa in a2 a `0xD462C` e l'append originale
conserva il nibble di classe nel byte del record a
`0xD8DB8`. I replay del commit verificano direttamente
le classi 10 e 11 nello stesso formato.

`RELATION_ESTABLISHED` ora espone
`event.relation_class` nella condizione Lua. Il nuovo
tag G1 `0x60000000` identifica la classe 11, mentre
`0xD0000000` identifica la classe 10. I 28 bit dei
due riferimenti fisici restano disponibili, e la
decodifica convalida i due slot e i seriali.
La famiglia di rimozione mantiene il suo contratto.

Evidenze REA del consumer e dell'append in 5G10.651.
La fixture C/Lua verifica un commit per classe sugli
stessi due operandi fisici, con filtri che distinguono
esplicitamente 10 e 11. PPSSPP non eseguito.

### 5G10.653 — Classi rimosse nello stesso commit

Il walker `0xD8ED4` confronta il nibble di classe
con 6 a `0xD8F10` e la chiave sorgente a
`0xD8F20`. I replay del CMD `0x37` e della
copertura verificano che la stessa pulizia possa
scollegare più record, inclusi 10 e 11.

I wrapper confrontano separatamente la conta di classe
10 e 11 dopo il consumer. I bit 5 e 6 del campo
sorgente nel payload `0x70000000` indicano le classi
diminuite. Una maschera vuota o bit riservati causano
il rifiuto del payload. La condizione Lua riceve
`event.relation_classes` in ordine crescente.
Un commit misto emette una sola richiesta per
osservatore e bersaglio, con entrambe le classi.
L'identità sorgente resta rappresentata da coordinate.

Evidenze REA del walker e dei caller in 5G10.644 e
5G10.647. La fixture verifica 10, 11, entrambe e
payload malformati. PPSSPP non eseguito.

### 5G10.654 — RELATION_REMOVED quando la sorgente passa in difesa

Nel CMD `0x34`, dopo il commit di posizione,
`0xD10A4` salta la pulizia se il nuovo stato è attacco.
`0xD10B0 → 0xDF3F0` legge l'ID del soggetto e
`0xD10B8–0xD10BC` seleziona il caso nativo 5955.
Il ciclo a `0xD111C → 0xD8ED4`, con a2=1 nel delay,
rimuove le corrispondenze alte per chiave sorgente
negli slot Mostro dei due lati.

Otto replay attraversano il consumer reale con
il walker e l'unlink originali. I record 10/11 si
scollegano sul passaggio attacco → difesa del
soggetto 5955. Il passaggio inverso, un ID diverso
e il record di classe 1 costituiscono i contrasti.
Il lookup della carta è controllato nel replay.

Il wrapper di posizione ora campiona i legami quando
il commit può terminare in difesa scoperta e consegna
`RELATION_REMOVED` per le diminuzioni effettive.
Riusa il confronto della pulizia a faccia coperta.
La transizione verso la faccia coperta rimane sul
suo hook di pulizia, evitando una doppia consegna.

Evidenza REA/objdump
`ev_4786d23180959305ac7dc5ad26bf184212d69056609cf0e6cf8ac3a91e59a1a4`.
Test e build in `build/evidence/5g10_654/verification.log`.
PPSSPP non eseguito.

### 5G10.655 — CMD 0x37 in modalità classe esatta

`0xC1744` chiama il lookup `0xDAF9C → 0xDAB1C`.
Il lookup rifiuta le classi almeno 6 a `0xDAB3C–0xDAB40`
prima di confrontare chiave e classe. Con corrispondenza,
`0xC17B4` accoda CMD `0x37` con classe nel byte alto
del secondo halfword e bit `0x100` nel quarto.
`0xD16D8 → 0xD8FE4` scollega per classe esatta.

L'unico JAL diretto a `0xC1744` rilevato nella
scansione locale della sezione testo è `0x3CB9C`.
Il chiamante passa slot interno 11, chiave 5346
e classe 2. Nel replay del frammento di chiamata,
lo stesso record con classe 1, 10 o 11 non accoda.
È verificata anche la rimozione effettiva di classe
2 con l'unlink originale sui due lati. Le richieste
dirette di classe 10 o 11 al producer sono respinte.
Il ramo che ammette l'effetto prima del frammento
e le chiamate indirette restano fuori dalla prova.

Questa via rimuove un record interno di classe bassa.
Rimane esclusa da `RELATION_REMOVED`, che riguarda
i legami 10/11. Il significato di gioco del record
5346 richiede evidenza dal producer che lo crea.

Evidenze REA/objdump del consumer e walker in
`build/evidence/5g10_97/`, disassemblati locali del
producer e caller in `build/evidence/5g10_655/`.

### 5G10.656 — Creazione dei record interni 5346

`0x8BCA0` legge l'ID dal contesto; per 5346
estrae i bit 6–14 del campo a +4 e passa il
risultato in a3 a `0xC04EC`, con classe 1.
I callsite `0xC3750`, `0xC39B4` e `0xC75D4`
chiamano lo stesso adattatore con classe 2 e
valore zero. `0xC04EC → 0xC14B4 → 0xCD700`
imposta lo slot interno 11 e accoda CMD `0x36`.

Sei replay con i seriali 0, 258 e 511 sui
due lati eseguono il callback di classe 1,
l'adattatore di classe 2 e i due commit originali.
Il replay cattura i pacchetti e li consegna
al dispatcher in modo controllato. I record
condividono chiave e lista ma conservano
classe e valore distinti.

Il ramo `0x3CAF4–0x3CB9C` legge il record di
classe 1 e richiede conteggi non nulli per
entrambe le classi prima della richiesta G1
e della pulizia selettiva di classe 2.
La richiesta A0 base `0x0A5014E2` contiene
il codice nativo 5. Resta da verificare il
resolver e ricostruire il significato della
classe 2 a monte dei tre callsite prima di
definire il contratto di un eventuale trigger.

Disassemblati e log in `build/evidence/5g10_656/`.
Identità PRX verificata con REA
`ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.657 — Ammissione e resolver di Super Ringiovanimento

La mappa locale associa 5346 a Super Ringiovanimento.
Le righe a `0x1024EC` e `0x107E44` registrano
rispettivamente `0x8BCA0` e `0x8D2B4`.
Nel gate `0x3CAF4`, `0xDB0F0` legge il
valore di classe 1. Il gate richiede valore
positivo, assenza del blocco dalla query
avversaria per 6027 e almeno un record
di entrambe le classi. `0x3CB5C` moltiplica
le due conte, e la richiesta `0x3CB84 → 0x49E40`
porta il seriale in a1 e il prodotto in a2.

Dieci replay con lookup e contatori originali
verificano seriali 258/511, zero, assenza delle
marche e regola avversaria. La query avversaria
e le code sono controllate. Dopo la richiesta
il blocco accoda la rimozione dei record di
classe 2 con CMD `0x37`.

A stato 128 il resolver `0x8D2B4` copia
il payload da contesto+20 a `0x10CF8C`.
Per ogni unità chiama `0x8D304 → 0xBEBFC`
per una pescata del controllore e restituisce
127. A contatore zero termina. Sei replay
sui due lati verificano 0, 1 e 3 richieste
e l'uscita su stato estraneo. La funzione
di pescata è intercettata come endpoint.

Evidenze, disassemblati e log in
`build/evidence/5g10_657/`. Il resolver
chiarisce l'uso del conteggio, ma prima di
esporre i singoli eventi contribuenti resta
da verificare l'ammissione nei tre siti che
creano la classe 2.

### 5G10.658 — Tre produttori della marca per Super Ringiovanimento

Nel ramo Mano `0xC36DC` controlla il modo di
scarto, `0xC3724` esclude il valore 2 di s3 e
`0xC3730 → 0xFC0F0` richiede categoria 1 prima
della marca a `0xC3750`. La via `0xC38D8`
chiama invece `0xC31CC` con t0 zero e a2
`0x1000` a `0xC3988`, poi controlla categoria 1
e marca autonomamente a `0xC39B4`. Va quindi
tenuta distinta dalla sola notifica di scarto
osservata da `HAND_DISCARD`.

La terza via controlla un selettore uguale a 1
a `0xC75B0` e il bit `0x1000` del campo stack+204
a `0xC75C0`, poi passa il lato s5 a `0xC75D4`.
Tutti e tre i callsite accodano attraverso
`0xC04EC` il record 5346, classe 2, slot 11,
valore zero.

Diciotto replay dei frammenti verificano i due lati,
categoria o bit ammesso e rifiutato, e il contrasto
dei due selettori. La classificazione del catalogo
e l'inserimento FIFO sono controllati. I frammenti
partono dopo la delega di movimento delle carte, perciò
rimangono da provare l'origine del flag nel terzo
percorso e il commit della carta fisica nelle
altre due vie. Il replay verifica la marca nativa,
senza introdurre un nuovo trigger Lua.

Disassemblati in `build/evidence/5g10_658/routes.asm`.
Identità PRX verificata con REA
`ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.659 — Provenienza della marca dal terreno

I wrapper nativi di rilascio passano a
`0xC9D80` la destinazione 14 e il flag `0x1000`
dai siti `0xCA840`, `0xCA878` e `0xCA8AC`.
Nel percorso dal terreno `0xC95B8` conserva
i flag in s2. `0xC9CFC` li passa in a3 al
notificatore `0xC55DC`, che salva il valore
a stack+204 a `0xC56E0`, letto poi dal
ramo della marca a `0xC75B8`. Gli altri tre
caller diretti trovati per `0xC55DC`
(`0xCAB94`, `0xCAEE8`, `0xCB3BC`)
passano a3 zero.

Otto replay sui due lati e slot Mostro 0/4
oppongono movimento ordinario e flag di
rilascio. Il flag arriva al notificatore e
seleziona CMD `0x46`, mentre la via neutra
seleziona CMD `0x40`. Entrambi i pacchetti
raggiungono il Cimitero attraverso il consumer
originale con foglie controllate. Il bit di
distruzione della notifica rimane zero.
Il flag non è trasportato tal quale nel
pacchetto `0x46`, che porta la chiave fisica
nel quarto halfword. Altri producer emettono
`0x46` per la Mano. Il solo opcode non basta
per assegnare un trigger generico di Tributo.

Disassemblati locali e log in
`build/evidence/5g10_659/`. Il contratto dei
wrapper di rilascio è in `LUA_RELEASE_TARGET.md`
con evidenza REA
`ev_524104995ff6259374bc3bf96a880346c6ffc414c7bebbf6c52ae14e5d04e272`.

### 5G10.660 — Pacchetti identici per rilascio e buffer di battaglia

Il ramo di rilascio testa `0x1000` a `0xC9A90`
e accoda `0x46` da `0xC9AC0`. La prova del
rilascio usa ora destinazione 14 senza flag di
visualizzazione, come il wrapper `0xCA854`.
Il producer `0xCB144` carica lato e slot dai
campi dei combattenti e il descrittore dal
buffer `0x10C664 + 20*ruolo`. `0xCB3A8`
accoda lo stesso codice e gli stessi campi.

Quattro replay del producer di battaglia eseguono
dall'ingresso al JAL di accodamento, con lookup e
controlli ausiliari pilotati. Per ambo i lati e
slot 0/4, il pacchetto è identico a quello di
rilascio per lo stesso lato, slot, destinazione
14 e seriale. Il consumer comune `0xD3124`
raggiunge `0xD35D4` per l'uscita e
`0xD360C` per l'arrivo. La provenienza del
rilascio va conservata al producer specifico
se si vuole attribuire la causa dopo il commit.

Disassemblati in `build/evidence/5g10_660/`.
Asset originali verificati localmente tramite
REA `ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.661 — TRIBUTE_REQUEST_ADMITTED

Hook opzionale sulla JAL rilocata `0xC9AC0 → 0xCD700`
(word `0x0C0335C0`, delay `0x304701FF`). Il sito
è raggiunto dal ramo con flag `0x1000` documentato
in 5G10.659–660. Il wrapper richiede CMD `0x46`,
slot mostro e chiave della carta fisica. Conserva
gli argomenti e il valore di ritorno del producer
e verifica incremento della coda di una cella e
uguaglianza dei quattro halfword nel pacchetto.

Il logico `0x68` usa wire G1 `0x3F` e tag
`0xC3000000`. La condizione Lua espone
`event.player` ed `event.card`; l'avversario
riceve soltanto il lato per un mostro coperto.
La via dal buffer di battaglia che produce un
pacchetto identico non attraversa la JAL agganciata.
L'evento riguarda l'ammissione in FIFO. Il commit
con attribuzione della stessa causa resta aperto.

Verificati replay del rilascio e del buffer di
battaglia, rilocazione e delay, due osservatori,
seriale errato, FIFO pieno e sorgente coperta
nella fixture C/Lua. Log in
`build/evidence/5g10_661/verification.log`.
PPSSPP non eseguito.

### 5G10.662 — Ordinale FIFO per pacchetti di rilascio identici

Quattro replay accodano un rilascio tramite il
producer nativo `0xC9564` e un secondo pacchetto
di otto byte identico tramite `0xCD700`. Il
secondo inserimento è controllato e riproduce
il formato di battaglia verificato in 5G10.660.
I due lati sono provati con il rilascio sia
primo sia secondo.

Il punto `0xCE124` viene raggiunto una volta
per promozione, con contatore rispettivamente
2 e 1. Entrambi i comandi raggiungono il
callsite di clear `0xE07A8`, ma alla seconda
chiamata lo slot è vuoto e il Cimitero riceve
un solo descrittore. La causa del commit
dipende quindi dall'ordinale al dequeue,
unito al controllo della mutazione effettiva.

L'evidenza del pump è in
`NATIVE_COMMAND_QUEUE_LIFECYCLE.md`,
REA `ev_d6343e448de1e91fc9d638646f3aca73798b8a89540273e6f7aee52dcb6c2de1`.
Il ramo alternativo usa `0xCDF90` senza
consumare la FIFO principale. Il replay presente
verifica la FIFO principale. La memorizzazione
della provenienza e la politica di reset
del plugin restano da integrare.

### 5G10.663 — Inserimenti alternativi e confine di promozione

Il censimento della sezione testo rileva tre store
diretti con offset `0xD8C8`: `0xCD7C8` incrementa
la conta dall'inseritore ordinario, `0xCD864` la
incrementa dall'ingresso alternativo `0xCD7D8`,
`0xCE144` la decrementa dopo la copia in attivo.
La scansione degli immediati non dimostra l'assenza
di azzeramenti per copia, puntatori derivati o
inizializzazione globale.

Quattro replay mescolano `0xCD700` e `0xCD7D8`
in entrambi gli ordini e su entrambi i lati.
Entrambi accodano nella stessa FIFO, ma il secondo
salta la callback a `0xF7468`. Tre chiamate al pump
con UI occupata non promuovono alcuna cella.
Dopo lo sblocco, `0xCE124` copia sempre otto byte
da `0x10D0C8` a `0x10D0C0` con conta precedente
2 e 1 nell'ordine. Per associare la provenienza al
comando attivo il confine utile è questa promozione.
La sola osservazione di `0xF7468` non copre tutti
gli inserimenti.

Disassemblati in `build/evidence/5g10_663/`.
Evidenza REA del pump
`ev_d6343e448de1e91fc9d638646f3aca73798b8a89540273e6f7aee52dcb6c2de1`.

### 5G10.664 — TRIBUTE_COMMITTED dalla FIFO principale

Il producer `0xC9AC0` annota l'ordinale soltanto
dopo conferma dell'append. Il nuovo hook opzionale
`0xCE124 → 0xF7650` (word `0x0C03DD94`, delay
`0x24060008`) mantiene la copia originale e promuove
la nota corrispondente separatamente dagli otto byte
nativi. L'indice avanza su ogni promozione, anche
per pacchetti identici provenienti da altri rami.
Conta incoerente o pacchetto diverso nella cella
marcata azzerano le note. Prepare e forget azzerano
lo stato con il ciclo di vita del modulo.

Al clear `0xE07A8` l'annotazione richiede FIFO
principale in stage 1, comando attivo, trasporto
alternativo disattivato, pacchetto e istanza fisica
attesi. Il wrapper emette dopo l'azzeramento dello
slot e consuma l'annotazione al primo commit.
`EVENT.TRIBUTE_COMMITTED` (logico `0x69`, wire
`0x3F`, tag `0xC4000000`) espone lato e carta
se scoperta. Misura il commit di partenza dal campo.

I replay MIPS distinguono la promozione originale
di pacchetti identici e il secondo clear su slot
vuoto. Il test C/Lua verifica l'annotazione nei due
ordini, il clear senza mutazione e i due osservatori.
Gli azzeramenti indiretti della FIFO dentro lo
stesso ciclo di vita, a conta identica e senza
promozione osservabile, restano fuori dalle prove.
PPSSPP non eseguito.

Evidenze REA del pump e dei producer in 5G10.660–663.
Log di regressione e build in `build/evidence/5g10_664/`.

### 5G10.665 — Commit del Tributo vincolato al caller CMD 0x46

`TRIBUTE_COMMITTED` usa ora la JAL del consumer
`0xD35D4 → 0xE0650` (word `0x0C038194`, delay
`0x00023602`). Il clear generico `0xE07A8`
rimane il confine di `FIELD_DEPARTURE_COMMITTED`.
Il wrapper specifico conserva gli argomenti e
il valore di ritorno. Per la zona terreno,
`0xE06BC` somma a1 e a2 per ottenere lo slot.
I replay verificano (lato, slot, 0) al callee per
rilascio su entrambi i lati con pacchetti identici.

Il trigger richiede sempre l'annotazione FIFO,
lo stage attivo e l'istanza attesa. La sola
cancellazione attraverso il clear generico,
anche con un pacchetto di Tributo annotato,
non produce la notifica specifica. La fixture
verifica questa controprova oltre a clear senza
scrittura e due ordini di promozione.

Evidenze REA e disassemblati del consumer in
5G10.605 e 5G10.660. Verifica della JAL e del
delay nella suite scoped. Log in
`build/evidence/5g10_665/`. PPSSPP non eseguito.

### 5G10.666 — Rilascio dalla Mano e distinzione dallo scarto

I caller `0x28504` e `0xACBAC` arrivano a
`0xC38D8` dopo risoluzione della chiave con
`0xDEA14` e test zona almeno 11. Il primo
passa a2=0 nel delay, il secondo a2=1.
`0xC3988 → 0xC31CC` passa flag `0x1000`,
t0=0 e t1=0. Il ramo del mover a
`0xC331C` testa il flag e accoda da
`0xC3350` CMD `0x46`, con zona 11 e
chiave fisica nel delay. t0 zero seleziona
la notifica 0x1E al posto della 0x1D dello
scarto. Per categoria 1, `0xC39B4` marca
Super Ringiovanimento.

Quattro replay da `0xC38D8` sui due lati,
indici Mano 0 e 3, attraversano il producer,
la FIFO e il consumer. Viene tolto il descrittore
atteso dalla Mano e aggiunto al Cimitero con
lo stesso ID e seriale. Verificati notifica 0x1E
e chiamata della marca. Lookup del catalogo,
verifica di movimento ed endpoint della marca
sono controllati. È verificata la via a2=0.
Le sostituzioni del secondo caller restano aperte.

La causa da Mano ha un producer distinto da
quello dal terreno già agganciato da Lua.
Il nuovo confine candidato è `0xC3350`, con
privacy del soggetto in Mano. `HAND_DISCARD`
rimane sulla notifica 0x1D.

Disassemblati e log in `build/evidence/5g10_666/`.
Verifica locale artefatto REA
`ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.667 — Trigger di Tributo dalla Mano

Il sito `0xC3350 → 0xCD700` (word `0x0C0335C0`,
delay `0x304701FF`) aggancia la via documentata in
5G10.666. L'ammissione richiede zona 11 nel pacchetto,
una corrispondenza univoca per seriale in Mano e
l'append effettivo nella FIFO. Le annotazioni di
origine riusano la promozione da `0xCE124`.
Il commit a `0xD35D4` verifica il descrittore
all'indice consegnato dal consumer, la riduzione
della Mano di una carta e l'assenza del seriale.

Wire G1 `0x3F`, tag `0xC5000000` all'ammissione
e `0xC6000000` al commit. Le condizioni di
`TRIBUTE_REQUEST_ADMITTED` e `TRIBUTE_COMMITTED`
ricevono `event.source_zone == 11`, lato e
`event.card == nil` nella via Mano. La via Mostri
espone `event.source_field_zone == "monster"`.
ID e seriale della Mano rimangono nel controllo interno.

Replay MIPS della via Mano, controlli C/Lua di
ammissione/commit, privacy e ripetizione, verifica
di rilocazione e build in `build/evidence/5g10_667/`.
Evidenza del producer e dell'arrivo ordinario in
5G10.666. PPSSPP non eseguito.

### 5G10.668 — Destinazione del rilascio dalla Mano con Samsara

`0xC38FC → 0xE0F04` controlla 6618 (Samsara
nella mappa locale). Con modo attivo, la
categoria interrogata a `0xC3934 → 0xFC1C8`
porta a zona 13 o 12. Senza la sostituzione,
il ramo mantiene zona 14 (salvo modifiche
ulteriori del mover, controllate nel replay).
Il pacchetto CMD `0x46` mantiene lato,
zona sorgente 11 e seriale fisico.

Sedici replay coprono ambo i lati, due indici
Mano e quattro combinazioni di modo/query.
Verificati decremento della Mano, notifica
`0x1E`, conta e descrittore con stesso ID e
seriale in Cimitero, Deck o Deck Fusione.
La query Samsara e la classificazione sono
controllate; la FIFO e i consumer sono originali.

Nei payload G1 Mano 0xC5/0xC6, i bit 10–13
trasportano la destinazione richiesta 12–15.
Lua espone `event.requested_destination_zone`
nei due trigger. Il soggetto resta privato e
il valore indica la destinazione del pacchetto,
senza anticipare una notifica di arrivo.

Evidenze REA e disassemblati del ramo in
5G10.666. Log dei replay, suite C/Lua e build
in `build/evidence/5g10_668/final.log`.
PPSSPP non eseguito.

### 5G10.669 — Materiali del ramo di Evocazione Normale

Il frammento a `0x1DAB0` itera la lista a
record+16 con limite byte+8. Accoda un CMD
`0x4A` per voce da `0x1DAF4`, mentre
`0x1DB1C` aggiorna byte+9 contando la prima
voce e i cambi adiacenti. Il secondo ciclo
a `0x1DB3C` accumula la maschera delle
coordinate con `1 << (side*16+slot)`.
`0x1DBCC → 0xCA7FC` passa tale maschera
alla via di rilascio, che inoltra dest 14
e flag `0x1000` a `0xC9D80`.

Dieci replay sui due lati verificano lista
vuota, una e due coordinate, duplicato
adiacente e duplicato non adiacente.
Nel caso A,B,A il contatore vale 3 ma la
maschera conserva due posizioni. Le voci
rappresentano coordinate al punto campionato.
L'esecuzione di `0xC9D80` e la callback del
ramo duplicati sono controllate in questa
fixture. La maschera è la richiesta di rilascio,
non una ricevuta di rimozione né di evocazione.

Questo permette di separare l'origine
Evocazione Normale da altri caller della
stessa via di rilascio. Il collegamento
fino al commit dell'Evocazione target
richiede ancora prova di continuità
tra azione, rilascio e soggetto evocato.

Disassemblato e log in `build/evidence/5g10_669/`.
Identità PRX verificata con REA
`ev_b43c225f434bb543b761c16e243212c4cd4b06707e39cc7eeb302cbdc6a4ec77`.

### 5G10.670 — Origine del Tributo per Evocazione Normale

Il sito `0x1DBCC → 0xCA7FC` usa il delay
`0x30440001`. Durante questa chiamata, il wrapper
conserva la maschera dei materiali verificata in
5G10.669 e ripristina la maschera precedente al
rientro. L'annotazione G1 si applica ai soli
rilasci dal terreno che corrispondono alla maschera.
Il bit 23 dei tag campo 0xC3/0xC4 conserva
l'origine durante ammissione e commit, separato
dal seriale. Il commit la recupera dall'annotazione
associata all'ordinale FIFO del comando attivo.

Lua riceve `event.tribute_origin == "normal_summon"`.
La fixture verifica rilascio ordinario, ammissione
coperta, due ordini di promozione dei pacchetti
e valore Lua al commit. La riuscita dell'Evocazione
resta un confine distinto.

Evidenze del producer in 5G10.669 e test in
`build/evidence/5g10_670/final.log`. PPSSPP non eseguito.

### 5G10.671 — Materiali di Black Luster Ritual

Nel resolver di Black Luster Ritual (4676), il
frammento `0xACB78–0xACBD4` legge il risultato
del lookup delle coordinate. A `0xACB80` la
zona sotto 11 seleziona la maschera del terreno,
con bit `1 << (side*16+slot)`. Il ramo Mano
passa lato, indice e modo 1 al sito
`0xACBAC → 0xC38D8`. `0xACBCC → 0xCA898`
consegna contesto dell'effetto e maschera alla via
`0xC9D80` con destinazione 14 e flag `0x1000`.

Dodici replay contrastano controllore, lato
materiale e coordinate terreno 0/4 oppure Mano.
La fixture parte dopo il lookup e usa una sola
voce. Esegue il ramo originale e l'adattatore
`0xCA898`, mentre i mover sono controllati.
La via di Mano con modo 1 corrisponde al ramo
di sostituzione già riprodotto in 5G10.668.

I due siti sono candidati per conservare la
provenienza del rilascio da questo resolver.
La prova riguarda la selezione del percorso,
senza attribuire un'Evocazione Rituale riuscita o
generalizzare a tutti i resolver Rituale.

Disassemblato dei caller in 5G10.666 ed evidenza
dell'adattatore in `LUA_RELEASE_TARGET.md`.
Replay in `build/evidence/5g10_671/verification.log`.

### 5G10.672 — Provenienza Rituale nei due trigger di Tributo

I JAL opzionali a `0xACBAC` e `0xACBCC` conservano i delay slot
`0x24060001` e `0x02402821`. Il primo circoscrive la provenienza
alla chiave seriale della carta in Mano sul lato del materiale.
Il secondo usa la maschera nativa dei materiali sul terreno.
Il broker conserva la provenienza nella marca del pacchetto nativo
fino alla promozione FIFO e alla rimozione verificata.

Lua riceve `event.tribute_origin == "ritual"` su
`EVENT.TRIBUTE_REQUEST_ADMITTED` e `EVENT.TRIBUTE_COMMITTED`.
La Mano mantiene il payload senza identità pubblica. Il terreno
riusa la proiezione dell'identità già applicata ai Tributi.
I due hook vengono validati e installati separatamente. La copertura
statica riguarda il resolver analizzato in 5G10.671. Restano da
verificare gli altri resolver Rituale e il completamento dell'Evocazione.

### 5G10.673 — Censimento dei caller diretti dei rilasci Rituale

La scansione della `.text` EU con verifica delle relocazioni
`.rel.text` di tipo 4 trova tre chiamate dirette complessive.
`0xC38D8` ha i JAL `0xACBAC` (modo 1) e `0x28504`
(modo 0, delay `0x00003021`). `0xCA898` ha il solo JAL
`0xACBCC`. Nessun salto diretto J verso questi due ingressi.

Il secondo caller di Mano sta nella routine `0x282FC`,
invocata da `0x2B21C`. Il loop `0x284BC–0x28520`
risolve le chiavi con `0xDEA14`, passa i materiali di Mano
in modo 0 e accumula la maschera del terreno. Il sito
`0x28530 → 0xCA7FC` consuma quella maschera. Entrambi
questi siti conservano la provenienza Lua sconosciuta.
Resta da ricostruire la selezione del dispatcher di `0x2B21C`
e il seguito del rilascio, per attribuire il metodo con evidenze.

REA/Ghidra ha rifiutato l'apertura del PRX relocabile
(`architecture_unsupported`, profilo Allegrex limitato a ET_EXEC).
Censimento quindi verificato direttamente sui byte e sulle relocazioni
con `tests/test_5g10_67_scoped.py`. Ispezione delle istruzioni con
Capstone. La copertura riguarda i salti diretti dei due helper.
Call indiretti e altri helper restano fuori da questa prova.

### 5G10.674 — Materiali di Valkyrion

A `0x2B0B0` il dispatcher confronta l'ID `0x138A`
(5002, Valkyrion Guerriero Magnetico nel catalogo EU).
Il ramo a `0x2B0B4` porta al JAL `0x2B21C → 0x282FC`
con delay slot zero. L'ID adiacente nel dispatcher `0x13E9`
seleziona invece `0x2B22C`. Black Luster Ritual (4676)
oltrepassa entrambi i confronti.

Otto replay del loop `0x284B4–0x28538` coprono entrambi
i controllori con lista vuota, Mano, terreno e lista mista.
Il lookup `0xDEA14` restituisce coordinate controllate.
Il ramo Mano passa lato, indice e modo 0 a `0xC38D8`.
Il ramo terreno accumula la maschera per `0xCA7FC`, il cui
codice nativo inoltra a `0xC9D80` la maschera con destinazione
14 e flag `0x1000`. La condivisione di tali argomenti con
Black Luster Ritual spiega perché serva conservare il caller.

Evidenza locale REA con PSPDEV objdump:
`ev_17c2c01117d317f0c82a6d1119ea93db1f5988915e4011901d06a955efde5b47`.
Replay in `build/evidence/5g10_674/verification.log`.
Il percorso è attribuito a Valkyrion fino ai mover. Rimangono
da esporre la provenienza dei materiali in Lua e da seguire
l'Evocazione fino al commit.

### 5G10.675 — Provenienza Valkyrion nei trigger Lua di Tributo

I due hook opzionali sono `0x28504 → 0xC38D8` dalla Mano
(delay `0x00003021`) e `0x28530 → 0xCA7FC` dal terreno
(delay `0x30440001`). La provenienza è circoscritta al caller
tramite chiave fisica o maschera nativa e segue la marca FIFO
fino al commit. La Mano mantiene il payload senza identità pubblica.

`EVENT.TRIBUTE_REQUEST_ADMITTED` e `EVENT.TRIBUTE_COMMITTED`
espongono `event.tribute_origin == "valkyrion"`.
Il campo descrive i materiali. Il commit dell'Evocazione
richiede ancora una prova separata. Il disassemblato REA e il
replay del dispatcher sono quelli della milestone 5G10.674.

### 5G10.676 — Handoff di Evocazione dopo la procedura materiali

Il ritorno da `0x282FC` confluisce in `0x2B3B8`.
Lo stato 0 resta in attesa. Lo stato negativo invia il comando
`0x29` senza avviare il costruttore. Lo stato 1 esegue il
percorso comune a partire da `0x2B404`. Il JAL
`0x2B438 → 0xE2CCC` cerca uno slot per il lato scelto.
Se lo slot manca, `0x2B4BC` invia il comando `0x29`.

Con slot disponibile, il bit 1 del byte `0x10D0BA` sceglie
`0x2B50C → 0x21BF0` oppure `0x2B54C → 0x2161C`.
Entrambi ricevono lato, chiave fisica a nove bit
(`u16[0x10D0A6] >> 7`) e slot. Nel primo ramo
a3 contiene i bit 6–7 del byte basso di `0x10D0A4`.
Nel secondo a3 legge il conteggio a `0x10D0AC`, che
la routine Valkyrion azzera al completamento a `0x28554`.
Questi callsite sono condivisi dal dispatcher. Il solo indirizzo
del costruttore è quindi insufficiente ad attribuire Valkyrion.

Diciotto replay controllano lato, chiavi limite, flag, slot
e stati di attesa e annullamento. I costruttori e la scelta
dello slot sono endpoint controllati. Restano da seguire la
chiave fino alla posa e il collegamento al broker G1.

Disassemblato locale REA/PSPDEV objdump:
`ev_2330187561f41db072b01e2baf4a8467beefcf350bf88cc4b9afd293e045e893`.
Log in `build/evidence/5g10_676/verification.log`.

### 5G10.677 — Identità e modalità nei due costruttori

`0x2161C` e `0x21BF0` scrivono la chiave di a1 nei nove
bit alti del mezzo word a `0x10D0A6`, rispettivamente
a `0x21784` e `0x21CC8`. L'ID viene letto dalla voce
`0x110458 + 4*key` e inserito nel record a `0x10D0A4`.
Il lato e lo slot occupano i bit 0 e 1–4 dello stesso record.

`0x217DC` produce modalità 1 (Normal). `0x21D2C`
produce modalità 4 (Special). Con conteggio zero e gli
endpoint controllati dal replay, i flag bassi sono 2 e 5
rispettivamente. La modalità 1 conferma che il ramo comune
`0x2B54C → 0x2161C` va escluso da una futura attribuzione
di Special Summon. Occorre provare la provenienza del bit 1
a `0x10D0BA` per l'azione naturale di Valkyrion. Il replay
precedente forniva quel bit come input.

Con slot negativo, entrambi escono senza modificare il record
e senza chiamare `0x213DC`. Con slot valido entrambi
raggiungono `0x213DC`. Il percorso Special chiama
`0xBA284` solo se `0xDF088` restituisce un valore non
negativo. Nei 24 replay, il risultato di quest'ultimo è
controllato a zero. La posa e il broker G1 restano fuori
dalla prova.

REA/PSPDEV objdump:
`ev_0eac8730471207c6328ca9f73dc9951d249d76b4aa0500ed8cb24da529229f4a`.
Log in `build/evidence/5g10_677/verification.log`.

### 5G10.678 — Inizializzazione della procedura materiali

`0x267A0` legge il lato a `0x111CDC` e la chiave a
`0x111CBC`. Al JAL `0x267C8 → 0x26528` passa a2=2
quando il secondo parametro di ingresso è diverso da zero.
Altrimenti passa in a2 il primo parametro di ingresso.
`0x26528` riscrive il bit 1 a `0x10D0BA` e lo imposta
a `0x26748` quando a2 vale 2. `0x26768` imposta il bit 0
che consente al pump `0x20530` di entrare nel dispatcher.

Nel dispatcher indicizzato `0x48B68`, la tabella a
`0x100618` invia il caso 2 a `0x48C08`, che passa
`(1,1,0)` a `0x267A0`. I casi 4 e 6 passano secondo
parametro zero. Anche i wrapper `0x31810` e `0x31848`
passano `(1,1,0)`. I riferimenti in tabella ai wrapper
richiedono ancora attribuzione al punto di scelta naturale.

Otto replay attraversano `0x267A0 → 0x26528 → 0x2AD94`
e il costruttore selezionato. Con la stessa carta, lato
e chiave, il bit impostato dall'inizializzatore distingue
le modalità 1 e 4 anche a fronte di uno stato precedente
con tutti i bit alti. La procedura dei materiali
`0x282FC` restituisce un completamento controllato.
L'esperimento dimostra la continuità del selettore,
mentre l'ingresso UI effettivo e la posa restano da seguire.

REA/PSPDEV objdump:
`ev_aba4ad262fe0a6d92e18c1bddfdb0fc728667cbf29b88434ed4a9d65cb4c7a17`.
Log in `build/evidence/5g10_678/verification.log`.

### 5G10.679 — Selezione di Valkyrion dalla Mano

Lo scanner nativo `0x1C294` percorre i descrittori in Mano
a base giocatore + `0x120`. Il JAL `0x1C4EC → 0x23F90`
passa lato e seriale fisico estratto dal descrittore.
Per ID `0x138A`, il ramo `0x24450 → 0x247FC` chiama
`0x225EC`. Se il controllo restituisce un valore nonzero,
`0x24810` imposta il bit 2 della maschera di fattibilità.

Lo scanner accoda il comando nativo tipo 2 al sito
`0x1C510 → 0x314B8` con zona Mano 11, lato e indice.
Il consumer `0x48D14 → 0x48B68` legge il comando tipo 2
e segue il caso `0x48C08`. L'inizializzatore conserva
lato, ID e seriale e imposta i bit 0 e 1 a `0x10D0BA`.
Questa è una sorgente verificata del selettore Special
per Valkyrion nella routine di scansione della Mano.

Otto replay attraversano scanner, check, staging e consumer
per entrambi i lati, due chiavi e ammissione positiva o negativa.
I controlli foglia, incluso il risultato di `0x225EC`, sono
pilotati. Il replay parte dalla routine di scansione.
Restano da collegare selezione dei materiali, posa e
pubblicazione al broker Lua in un replay continuo.

REA/PSPDEV objdump:
`ev_502208ec81da93a2ff82b9422a7ad3f51bdcd1923cf0fbe44c0c2120f28af82f`.
Log in `build/evidence/5g10_679/verification.log`.

### 5G10.680 — Da selezione Mano a pubblicazione pendente di Valkyrion

Quattro replay positivi di `check_valkyrion_native_hand_selector`
portano lo stesso record dallo scanner della Mano attraverso il
consumer del comando 2 e due tick reali di `0x20530`.
La fixture riprende la fase 2 con tre chiavi materiali già scelte.
La chiave del soggetto evocato proviene invece dallo scanner.
Il lookup dei materiali restituisce una coordinata Mano e due
coordinate terreno. I mover sono endpoint controllati.

Nel primo tick, `0x282FC` visita le tre chiavi, chiama
`0xC38D8` per la Mano e consegna al mover campo la maschera
`0x11 << (side*16)`. La fase a `0x10D0BC` passa da 2 a 3
senza invocare `0x213DC`. Nel secondo tick,
`0x28554` azzera il conteggio e il percorso
`0x2B50C → 0x21BF0 → 0x213DC` prepara l'azione Special,
conserva ID e chiave di Valkyrion e imposta lo stato pendente
locale. La scelta dello slot resta controllata dalla fixture.
Rimangono da eseguire il consumer della posa e il passaggio G1.

REA/PSPDEV objdump:
`ev_13bdfc96deedefc84b0bbdd1f19b6337bce3702d14e7880dc6ec1f264f161aaf`.
Log in `build/evidence/5g10_680/verification.log`.

### 5G10.681 — Dall'azione pendente alla posa fisica di Valkyrion

Quattro replay estendono la traccia 5G10.680 attraverso
`0x20698 → 0x200D0` e l'emissione di CMD `0x2D`
al sito `0x203FC → 0xCD700`. Il pacchetto contiene
lato, slot 2 e la chiave proveniente dallo scanner.

Il test inserisce un'altra copia con lo stesso ID prima
del soggetto in Mano dopo che il producer ha emesso il
pacchetto. Il consumer nativo `0xCD8C4` rimuove soltanto
la copia con la chiave del pacchetto, compatta la Mano
e posa quella carta nello slot. Il tick successivo
emette CMD `0x45` con argomenti slot 2, flag 5 e
conteggio 0. La fase dell'azione avanza a 9.

La consegna del pacchetto `0x2D` è controllata. I mover
dei Tributi, le risposte UI e gli helper foglia restano
controllati come nelle prove precedenti. Il consumo di
`0x45`, la notifica di risultato e l'ammissione G1
restano da eseguire nella stessa traccia.

REA/PSPDEV objdump:
`ev_7c8f605ece6fcce4396f98b832158e1d2aafa3dcaa0872f39a8296f48eecb640`.
Log in `build/evidence/5g10_681/verification.log`.

### 5G10.682 — Risultato Special dopo la posa di Valkyrion

I quattro replay 5G10.681 consegnano la richiesta `0x45`
al consumer nativo. Il campo mantiene la copia evocata e
il consumer libera il flag 2 del record di campo.
Il tick seguente passa per `0x200D0 → 0x1F324` e
avanza da fase 9 a 10. Nel contesto osservato, Valkyrion
non genera una propria richiesta a `0x49E40` in fase 9.

Il tick successivo attraversa il callsite `0x211E8`,
già usato dal plugin per il risultato Special di modo 4.
La notifica nativa 8 porta lato, slot 2 e la chiave
originaria dello scanner anche con l'altra copia in Mano.
Il risultato fornisce dunque un confine verificato per
una futura proiezione della provenienza. Il payload
nativo osservato contiene l'identità fisica. Il nesso
con la procedura materiali deriva dalla traccia e
richiede conservazione esplicita nel plugin.

Consegna dei comandi e alcuni helper foglia controllati.
Il replay esegue pubblicazione nativa e cattura del payload.
Ammissione e resolve Lua non sono stati eseguiti in questo
replay MIPS.

REA/PSPDEV objdump:
`ev_584ebd5c45a431361b36d4d045b90f50c69e13f7fb78327493ed3004d58b1349`.
Log in `build/evidence/5g10_682/verification.log`.

### 5G10.683 — Provenienza dell'Evocazione di Valkyrion per Lua

Il callsite opzionale `0x48320 → 0x20530` (delay NOP)
riconosce la transizione verificata da procedura materiali
in fase 3 ad azione Special pendente in modo 4. La marca
si lega alla singola azione nativa e verifica fase,
lato, slot, ID e seriale. I bit di posizione modificabili
dal motore sono esclusi dal confronto. A fine azione,
sostituzione o reset la marca viene scartata.

Alla notifica 8 di modo 4, il broker già attivo a
`0x211E8` conserva la provenienza nel bit 23 del payload
della singola richiesta G1. L'ammissione verifica il
soggetto fisico con lo stesso controllo degli altri
observer Special. Lua espone `event.summon_method == "valkyrion"`
per gli osservatori `other` e `any` che ricevono il risultato.
La provenienza di un risultato generico resta `nil`.
La coda originale riceve i suoi argomenti invariati.

Il test host confronta due azioni dallo stesso mostro
con e senza la transizione verificata. Soltanto quella
con provenienza supera la condizione Lua su `summon_method`.
Il test MIPS che segue la procedura originale fino alla
notifica 8 resta in `tests/test_native_summon_origin_callers_mips.py`.
REA/PSPDEV objdump:
`ev_81a292e71a1106b0cdfccfa99f17c7540d24a20e28c2dd2677e1a3e4326316c9`.

### 5G10.684 — Identità self nel risultato Special di Valkyrion

Il risultato marcato di 5G10.683 può generare una richiesta G1
alla copia evocata se il suo programma sottoscrive
`SPECIAL_SUMMON` con scope `self` o `any`.
Il payload distingue questa richiesta da quella degli observer.
Il broker verifica lato, ID e seriale del titolare sia nel check
sia nel resolve. La marca è consumata dal risultato, quindi
una ripubblicazione generica non consegna un secondo self.
Il percorso è limitato a Valkyrion, il cui ramo testato in
5G10.682 non emette una richiesta propria da `0x200A0`.
Il guard G1 originale resta applicato alla registrazione.

L'host usa un effetto isolato di Valkyrion che richiede
`event.card == ctx.self` e `event.summon_method == "valkyrion"`.
Il confronto verifica Special generica, Special con
provenienza e ripubblicazione dopo il consumo. L'effetto
di prova è presente solo nello staging della suite host.
Le richieste degli altri osservatori continuano a usare
la registrazione G1 esistente.

REA/PSPDEV objdump:
`ev_c033b30400a73dff611a8ba2b868b02b9074f5708afc355fc53dd46804075a29`.

### 5G10.685 — Resolver condiviso delle Magie Rituali

Il registro primario del PRX EU contiene 27 voci che puntano
a `0xAC4A8`. La scansione automatica verifica l'insieme dei
27 ID, inclusi Rito della Gloria Nera, Rito di Zera, Rituale
del Drago Bianco e Fine del Mondo. I due siti di rilascio
studiati con Rito della Gloria Nera sono nel resolver comune.

In fase `0x63`, `0xAC4F8` legge l'indice della ricetta
da `ctx+8`. `0xACBDC` usa l'indice per leggere la voce
a `0x10AFAC + 4*indice` e passa i 13 bit dell'ID a
`0xEA330`, scanner della Mano. Il JAL `0xACC34 → 0x21BE4`
passa al costruttore il descrittore selezionato con delay
`addiu a1,v0,0x120`. Il costruttore prepara il modo 3 con
flag bassi 5. Il callsite stesso dà una provenienza più
specifica di quei flag.

Venti replay coprono cinque coppie Magia/ricetta, inclusi
entrambi i risultati di Fine del Mondo. Su entrambi i lati,
uno slot con ID estraneo precede due copie con lo stesso ID
e seriali distinti. Lo scanner sceglie la prima copia
ammessa e il seriale attraversa `0x213DC` fino al record
pendente. La fixture fornisce la ricetta già selezionata
e usa uguaglianza controllata per l'import `0xFC148`.
Pose, notifica e proiezione Lua del metodo restano aperte
per la famiglia Rituale.

REA/PSPDEV objdump:
`ev_944130e2516fe4dcdd751652925d78f7c36157ac8a568b73477ff5198ea9a8ef`.
Log in `build/evidence/5g10_685/verification.log`.

### 5G10.686 — Posa e notifica del resolver Rituale condiviso

I venti replay di 5G10.685 ora proseguono dal resolver
`0xAC4A8` al risultato di modo 3. Il motore emette
`0x2D` con il seriale selezionato. Dopo il riordino
della Mano, il consumer nativo posa la copia selezionata
e lascia l'altra copia dello stesso ID in Mano.
Il consumer del comando `0x45` libera il flag 2
del record di campo. Il publisher `0x211E8` emette
il codice 8 con lato, slot e seriale esatti.

Nei cinque risultati testati, fase 9 non invoca
`0x49E40` per il soggetto. La regressione separata
`test_native_special_arrival_vs_g1_mips.py` verifica
che un altro percorso Special possa invece invocarlo.
Il supporto della provenienza può riusare il risultato
di modo 3, conservando il callsite del resolver fino
alla notifica. Questa prova non giustifica una regola
self indiscriminata per tutti i Rituali o tutte le Special.

Ricetta e import di comparazione forniti dalla fixture.
Consegna dei comandi e alcuni helper foglia controllati.
Il replay esegue posa e pubblicazione nativa.
REA/PSPDEV objdump:
`ev_0fb9898b3f5ee6b463367208f1053ba1d3c2abec4e67d6f16d9dbefd5449ff0d`.
Log in `build/evidence/5g10_686/verification.log`.

### 5G10.687 — Metodo Rituale nel risultato Lua

Il hook `0xACC34 → 0x21BE4` delimita il ramo del
resolver condiviso. Il hook `0x21BB8 → 0x213DC` osserva
la creazione dell'azione locale pendente di modo 3.
Quel secondo sito azzera la marca anche quando il
costruttore proviene da un'altra Special. Nel pump
`0x48320` lato, slot, ID, seriale, fase e stato pendente
devono restare coerenti fino a `0x211E8`.
La marca è consumata dal risultato.

Gli observer `other` e `any` ricevono il metodo
`"ritual"` nella richiesta G1 e in Lua.
Il test host confronta un risultato marcato con una
nuova azione generica dello stesso soggetto, che deve
scartare la marca precedente. Rimangono da provare
altri resolver e la consegna self senza duplicare
eventuali richieste originali.

REA/PSPDEV objdump:
`ev_78c9e53a4a18e13b39b92a6359d32f2f84ae4dc0c5b0355cf0a6242e266974e8`.

### 5G10.688 — Provenienza Fusione per Polymerization

Il callsite `0xA1934 → 0x21BE4` (delay `0x24450620`)
passa il descrittore dal Deck Fusione e
`(4837 << 16) | 1` nei flag d'ingresso. Otto replay
avviano il tratto del resolver dopo la scelta del soggetto
e arrivano alla notifica 8 di modo 3 attraverso
i consumer `0x2D` e `0x45`. Il trasferimento risolve
la chiave fisica dopo un riordino fra due copie same-ID
e verifica la zona di partenza 12. Fixture con scelta
del soggetto, consegna dei comandi e helper foglia controllati.

L'hook opzionale del callsite riusa la marca per azione
già introdotta per il Rituale. Il metodo attraversa
`0x21BB8 → 0x213DC` e il publisher `0x211E8`.
Gli observer `other` e `any` ricevono `"fusion"` come
`event.summon_method`. La prova host discrimina
i due metodi sulla stessa identità quando cambia il tag.
Gli altri producer di Fusione e lo scope self restano aperti.

REA/PSPDEV objdump:
`ev_77dc54cd3c96027277f49cdfa4288a03d9082ff5ae5a35579c1e777dcd7bfb31`.

### 5G10.689 — Rianimazione e Special dal Deck

Il callsite `0x84C70 → 0x219D8` di Sepoltura Prematura
passa `$t0=0x20` nel delay slot. I due siti di Germe
Gigante `0x82A34` e `0x82A84` passano il descrittore
del Deck con delay `0x244503A0` e `$t0=0`.
L'alternativa `0x82A84` cambia il quarto argomento
della politica di posizione e mantiene i flag bassi 4.

Sedici replay attraversano i caller, movimento e notifica 8.
Per Sepoltura Prematura verificano la zona 14, sia per
un mostro Fusione sia per un mostro Rituale rianimato.
Per Germe Gigante verificano la zona 13 su entrambi i rami.
Le prove iniziano a selezione avvenuta e controllano
la consegna dei comandi e alcuni helper foglia.

I tre hook opzionali inoltrano cinque argomenti al
costruttore. L'ABI di PSPDEV passa il quinto in `$t0`,
verificato con una funzione C a cinque argomenti e
nel disassemblato del plugin compilato. La marca
attraversa il submit comune di modo 3 e il publisher
del risultato. Lua espone `"revival"` o `"deck"`
agli observer `other` e `any`. Il caso host del mostro
Fusione rianimato verifica che `summon_type(event, "fusion")`
sia falso mentre `summon_type(event, "revival")` è vero.

REA/PSPDEV objdump:
`ev_a13b7bf01699efe9a3d58cfcf249cfab548e94bf9e1363ef79558342808d344b`.
Test e ABI in `build/evidence/5g10_689/`.

### 5G10.690 — Rianimazione e ritorno dalla zona bandita al callsite condiviso

Il registro primario associa nove Magie/Trappole a `0x84A78`.
A `0x84B80` il resolver risolve il seriale con `0xDEA14`.
`0x84B94` distingue Discesa Miracolosa (6710). Il ramo
comune a `0x84BA4` ammette zona 14, mentre il ramo
`0x84BD4` di Discesa Miracolosa ammette zona 15.
Entrambi raggiungono `0x84C70` con `$t0=0x20`.
Questo è un controesempio all'attribuzione indiscriminata
di `"revival"` dal solo callsite introdotta in 5G10.689.

L'hook ora risolve la zona tramite la chiave del descrittore
prima di inoltrare il costruttore. Marca `"revival"` per
il Cimitero e `"banished_return"` per la zona bandita.
Il disassemblato del plugin verifica il salvataggio e
ripristino di `$t0` attraverso il lookup. Gli altri valori
di zona lasciano la provenienza assente.

Dodici replay per tre Magie e due lati verificano la
selezione corretta e quella rifiutata. I sei casi
positivi arrivano a posa e notifica 8. La fixture fornisce
il seriale selezionato e controlla i predicate foglia.
Verificato in host che il ritorno di un mostro Fusione
dalla zona bandita risulti distinto da revival e fusion.

REA/PSPDEV objdump:
`ev_0d2113d4179111e897e28d9711389436a5593d0daa0932b09c6df46b696cb62d`.
Log e ABI in `build/evidence/5g10_690/`.

### 5G10.691 — Resolver di Fusione condiviso e Fusione Futura

Il registro primario lega `0xA10C4` a Polimerizzazione,
Vincolo di Potere e Zona di Connessione Vehicroid, più
la voce 4867. La voce Group3 di Cancello della Fusione
a `0x108CCC` punta allo stesso resolver.
Il callsite `0xA1934` già agganciato conserva nei flag
l'ID del contesto, verificato con ciascuna Magia nominata.

Fusione Futura registra `0xA2534` in primario e G1.
Il frammento finale emette `0x4D` da `0xA2C70`
e prepara il risultato da Deck Fusione a
`0xA2C9C → 0x21BE4` con delay `0x34470001`.
Questo secondo callsite ora marca la provenienza Fusione
tramite lo stesso broker. Il hook è opzionale e ha
verifica di relocazione e delay slot indipendente.

Trentadue replay complessivi sulle cinque Magie arrivano
alla notifica 8. La fixture di Fusione Futura inizia
dopo le fasi di preparazione, controlla il comando
`0x4D` e consegna `0x2D` e `0x45` ai consumer.
La progressione dei turni e il consumo di `0x4D`
restano fuori da questa prova. Il resolver di Fusione
Sovraccarico avvia la selezione con `0xA1ED0 → 0x470F0`
e resta da seguire fino alla posa.

REA/PSPDEV objdump:
`ev_6aded52d3041f1fe2eb4b79ccdc0c54ad44ae1edb7712ceec9a148193150f661`.

### 5G10.692 — Fusione Sovraccarico e Fusione Miracolo

Il registro primario lega Fusione Miracolo (6432),
Specchio del Drago (6433) e Fusione Sovraccarico (6783)
al resolver `0xA1E24`. Alla fase finale `0x63`
il fallback `0xA21C8 → 0xA10C4` raggiunge
`0xA18E4`, che emette `0x4D`, e
`0xA18F4 → 0xDEF2C`, che trova la chiave nel Deck Fusione.
Il risultato passa per `0xA1934`, il callsite già
agganciato per la provenienza `fusion`.

Otto replay confrontano Fusione Miracolo con Uomo Alato
della Fiamma e Fusione Sovraccarico con Drago Supremo
Chimeratech. Entrambi conservano la chiave fino alla
notifica 8. Chimeratech emette inoltre una richiesta
propria a `0x49E40` in fase 9. Il caso Miracolo passa
senza questa richiesta. Il test C/Lua verifica con
Chimeratech che il broker conservi i tre argomenti
della richiesta originale, attenda il risultato per
gli observer e propaghi il metodo una sola volta.

I replay partono dopo la selezione dei materiali.
Il consumer del comando `0x4D` resta fuori dalla prova.
Specchio del Drago è confermato nel registro condiviso,
con replay dedicato ancora da eseguire.

REA/PSPDEV objdump:
`ev_d484e53638e4663512833ae0722233d7d34ab3a1a8fb7a3a78fa658f1b766233`.
Log in `build/evidence/5g10_692/final.log`.

### 5G10.693 — Conferma dedicata di Specchio del Drago

Quattro replay usano il contesto 6433 e Re Dragone (6265).
La fase `0x63` attraversa il resolver `0xA1E24`,
la delega `0xA21C8 → 0xA10C4` e la ricerca del seriale
`0xDEF2C`. Il callsite già agganciato `0xA1934` prepara
la copia corretta dal Deck Fusione. Posa e notifica 8
preservano lato, slot e seriale anche dopo il riordino
delle due copie. Nessuna richiesta propria in fase 9
nel contesto di prova.

Quattro replay isolano il controllo a `0xA2140` con
soglia 2 a `0x10D080` e conteggio 0–3 a `0x10D088`.
Sotto soglia il resolver restituisce `0x7D`. Raggiunta
la soglia restituisce `0x64` e azzera il conteggio.
La lista e la soglia sono inizializzate dalla fixture.
Resta fuori la selezione interattiva dei materiali.

REA/PSPDEV objdump:
`ev_856257a9d201eb1a2c78736ebf982af297f47e8baf61e201b802551f66fd5a21`. Log in `build/evidence/5g10_693/verification.log`.

### 5G10.694 — Risoluzione copiata da Magia in Serie

L'hook opzionale a `0x9BFEC → 0x49744` conserva il
delay slot `0xA4820000`. La routine chiamata riceve
il contesto con l'ID Magia già sostituito. Il
ripristino nativo a `0x9BFF8` resta intatto.
Il wrapper invoca il resolver una volta e restituisce
lo stesso risultato. Pubblica soltanto con risultato
zero, identità del contesto stabile e flag di
negazione assente.

La carta fisica titolare deve essere Magia in Serie
(6206), scoperta, nello slot Magie/Trappole indicato
dal record e con lato e seriale corrispondenti.
Il precedente record di copia deve avere lo stesso
lato e ID della Magia inoltrata. Il payload G1 porta
seriale e lato del titolare, oltre all'ID della
Magia copiata. L'evento conserva l'identità di Magia
in Serie come `event.card` e la routine copiata come
`event.copied_spell_id`.

Il test host confronta ritorno 127, lato diverso,
seriale sostituito e completamento. Solo l'ultimo
consegna una richiesta per ciascuno dei quattro
osservatori di prova. La fixture di reverse verifica
sostituzione, ritorno e ripristino del resolver
con endpoint controllato.
REA/PSPDEV objdump:
`ev_adeccb790f1f713fd9089370452a8a8a6e145855cfb0c554986b8204e02b0875`.

### 5G10.695 — Registrazione nativa dei materiali Fusione

CMD `0x4D` seleziona `0xCDDCC → 0xCBCB4` (delay NOP).
Il pacchetto contiene lato nel bit 15, ID del risultato,
chiave fisica del risultato e numero di materiali.
La fase 0 manda la notifica UI `0x41` con lato e ID.
In fase 1, con `0xF75D0` inattivo, il consumer manda
`0x35` con lato, chiave del risultato e conteggio,
poi percorre i descrittori a `0x10D8EC + 4*i`.

Il JAL `0xCBDA0 → 0xD8DEC` inserisce un record di
classe 3, regola 4837, con la chiave fisica del materiale
a `record+4`. La lista è collegata al risultato a
`0x11045A + 4*chiave_risultato`. La fase 2 attende
l'inattività, chiama `0x48688(0x23,1)` per il lato
corrente e libera il comando attivo.

Dodici replay con entrambi i lati, due chiavi risultato
e liste da zero, uno o tre materiali verificano le
scritture reali al pool, l'isolamento di una lista già
presente su un'altra chiave e le attese nelle fasi 1 e 2.
La fixture prepara i descrittori e controlla le risposte
UI. Il commit della lista è un punto osservabile distinto
dalla posa. Prima di esporlo a Lua resta da definire il
confine di visibilità delle identità e la validazione
della capacità del pool e delle chiavi.

REA/PSPDEV objdump:
`ev_199c18fcb6c5dcfc343fbd648d3956782b0e495de4a29d3f8b00a6b52d95fc6b`.
Log in `build/evidence/5g10_695/verification.log`.

### 5G10.696 — Trigger del commit dei materiali di Fusione

Il hook opzionale di `0xCDDCC → 0xCBCB4` osserva
il passaggio 1→2 del comando attivo `0x4D` con
pacchetto invariato. Il consumer originale viene chiamato
anche sui casi esclusi. La validazione richiede ID e
chiave entro i limiti e conteggio tra 1 e 128.
`0x47138` inizializza `0x200` byte a `0x10D8EC`,
pari a 128 descrittori a quattro byte. Il plugin
usa tale limite per pubblicare, senza iterare
direttamente i descrittori o il pool.

Il broker G1 consegna `FUSION_MATERIALS_RECORDED`
con lato e conteggio, omettendo gli ID e le chiavi
del risultato e dei materiali. La transizione
descrive la registrazione delle relazioni del
comando, distinta dal risultato di posa.
I 12 replay di 5G10.695 sono la prova delle scritture.
Il test host esclude attesa, conteggio 0 o 129,
sostituzione del pacchetto, comando errato e ripetizione
in fase 2.

REA/PSPDEV objdump:
`ev_5f3375de147ca02861556dfc0a82e0fac5b49e7375696561d39d69f8c3d38832`.

### 5G10.697 — Lettura e rianimazione dei materiali tramite Defusione

La voce 51 della tabella `0x10B018` collega Defusione
(5118) a `0xAEAE4` tramite `0xB8BC8`. Il lettore
segue la lista per la chiave del mostro Fusione
da `0x11045A + 4*key` e seleziona i record di
regola 4837 con classe inferiore a 6.
`0xAEB70 → 0xDEFA0` cerca la chiave del materiale
nel Cimitero del controllore. Servono poi il
predicate `0xE9A88` e almeno uno dei bit 15–16
del descrittore per l'inserimento in lista a `0xAEBC0`.

Sedici replay usano i record scritti dal vero consumer
`0x4D` e verificano copia same-ID, materiale presente
solo dall'altro lato, predicate rifiutato e bit assenti.
La scansione, il lookup per chiave e l'inserimento in
lista sono originali. Il predicate `0xE9A88` è controllato.

Quattro replay separati partono da una lista già
preparata, usano il resolver `0x87384` in fase
`0x7C` e seguono ciascun indice fino alla notifica 8.
`0x876A8 → 0x21BE4` (delay `0x24070020`) riusa
il tracker Special per pubblicare `revival` in Lua.
Rimane da seguire una risoluzione completa e consecutiva
di tutti i materiali con la coda nativa.

REA/PSPDEV objdump:
`ev_e0d0ef07c04c28e8ff95f7835f910eea1c7018efecc92307abb738cb793344d2`.

### 5G10.698 — Due risultati consecutivi di Defusione

Il resolver ripete `0x7C` finché l'indice scritto a
`0x876C8` resta sotto il conteggio, poi restituisce
`0x7B`. Il conteggio ora proviene dal codice originale
`0xA0530 → 0xA0454` e dalla ricetta 6344
(Avian 6310 e Burstinatrix 6311).

Quattro replay su entrambi i lati e in entrambi gli
ordini dei seriali eseguono due Evocazioni consecutive
nello stesso stato della fixture. La seconda ricerca
usa il Cimitero già compattato dal primo consumer.
I due risultati occupano slot distinti e pubblicano
due notifiche 8 con le chiavi attese. Un secondo Avian
con una chiave diversa resta nel Cimitero.

La fixture prepara la lista, passa lo stato restituito
dal resolver al tick seguente e consegna i pacchetti
`0x2D` e `0x45` ai consumer. Il replay non esercita
l'intero scheduler della catena né la consegna FIFO
naturale dei comandi.

REA/PSPDEV objdump:
`ev_d1bf4bb0df6438b880ffdbe2ddd2c137185049310219f9706dc9fc916abf11f9`. Log in `build/evidence/5g10_698/verification.log`.

### 5G10.699 — Pubblicazione dell'esito finale del duello

`0x47D40` prepara l'esito relativo al lato di turno
a `0x111C74` e i motivi per lato a `player+0x2C`.
Questi dati precedono la pubblicazione terminale.
`0x483C4` legge la tabella degli stadi a `0x10AC9C`.
Con stadio 2 e coda impegnata, `0x48418 → 0xCE07C`
rimanda la pubblicazione. Nella voce terminale nulla
(stadio 3), `0x4848C` copia l'esito a `0x10C2A4`.
`0x484C4/0x484F4` pubblicano il motivo a `0x10C2A8`
usando il lato opposto al turno per esito 2 e il lato
di turno negli altri casi. I getter `0xF6F8C` e
`0xF6FA4` leggono rispettivamente quei campi.
L'inizializzatore azzera entrambi a `0x45CDC/0x45CE4`.
Sono presenti anche setter separati a `0xF6F80/0xF6F98`.

Sei replay coprono vittoria per LP zero, sconfitta per
shortfall e shortfall simultaneo, per entrambi i lati
di turno. Con coda controllata come impegnata i campi
pubblicati restano a zero. Il tick terminale li rende
osservabili attraverso i getter originali.
La regressione indipendente 5G10.618 verifica che le
richieste G1 già presenti non arrivano al prepare nello
shortfall terminale. Il punto candidato per Lua è quindi
il ciclo di vita, con snapshot in osservazione e senza
dipendere da una coda G1 che il motore ha già fermato.
La 5G10.700 legge questi campi dal segmento caricato nel worker Lua.
Richiede stadio 3, esito pubblico uguale al latch e motivo pubblico
uguale al campo del lato letto dal percorso terminale. Ricontrolla i
campi pubblici e la fase prima della consegna. L'osservatore gira al
massimo una volta per generazione, senza scritture al PRX o richieste G1.
Il test host controlla pubblicazione parziale, immagine corta, esiti
consecutivi, pareggio e chiusura del modulo senza esito.

REA/PSPDEV objdump:
`ev_b7c468135220e3d7fcb4fc73d2ccdca1d238ddb1e235783cc9c81dacd1d252f7`.
Log in `build/evidence/5g10_699/verification.log`.

### 5G10.702 — Comandi terminali 0x05 e 0x23

Il dispatcher `0xCD8C4` legge il comando da `0x10D0C0 & 0x0FFF`.
La voce `0x10A230` per CMD `0x05` porta a
`0xCD94C → 0xD58A4`. Con sottofase zero e lato del pacchetto
opposto al turno, il consumer converte 1 ↔ 2 e conserva 3.
Lo store `0xD5904` aggiorna il latch. Gli store `0xD5918` e
`0xD5924` scrivono due motivi distinti, da `packet+4` e
`packet+6`, a `0x10E518` e `0x10F4C4`. La distanza è
esattamente lo stride giocatore `0xFAC`. Il publisher seleziona
il motivo del lato vincente o del lato di turno nel pareggio.

La voce `0x10A2A8` per CMD `0x23` porta a
`0xCDB2C → 0xCCDC4`. In sottofase 1, se il client è libero
oppure il motivo è 11, `0xCCE90` azzera i LP del lato del
pacchetto. `0xCCEB4` assegna il motivo all'altro lato e
`0xCCED4` scrive l'esito relativo al turno. Il producer
`0x47A1C` prepara l'esito e chiama `0xCD700` con
`(0x23 | loser << 15, 11, 0, 0)`. Il flag `0x110454`
impedisce una seconda emissione. Nei replay del consumer il
client occupato blocca il commit per un motivo diverso da 11.
I replay partono da pacchetti controllati e forniscono lo stadio
terminale al publisher. Non dimostrano l'intero ciclo UI.

I due comandi pubblicano la coppia già letta da
`on_duel_result`. Nessun nuovo codice Lua o mapping del motivo
necessario. La scansione delle istruzioni J/JAL dirette nella
`.text` EU non trova chiamanti dei setter `0xF6F80/0xF6F98`.
Restano fuori da quella scansione chiamate indirette o da altri
moduli. La voce `0x10AC94 → 0x2F334` contiene un ulteriore produttore.
Con sottofase 2, `0x111C78 != 3` e
`0x111C64 == 0x111C68 + 3`, il confronto LP raggiunge
`0x2F514` per l'esito e `0x2F538` per il motivo 9 sul vincitore.
A parità LP o con soglia discordante, il ramo invia CMD `0x04`
e lascia intatto il latch. Otto replay coprono questi contrasti
per entrambi i lati di turno e confermano il motivo 9 nei getter.
Restano da verificare i percorsi di avvio che possono precedere la
registrazione Lua.

- REA, confronto LP e ramo CMD `0x04`:
  `ev_9ac1df5fffca531da38093df69ab398354691bba9364ec9fb9c1c2e5e92cbc4d`.

- REA, consumer CMD `0x23`:
  `ev_a0ff6ad465d82f8909b864ef6680a7ff6753481a182ee3b6224101f316cd2f0e`.
- REA, consumer CMD `0x05`:
  `ev_2ab7aaae411240f988961b8ad39fd7a67fddc601929c5eb78fb13fc6d38aac94`.
- REA, setter e getter:
  `ev_cf80ebef79d79962eb4f774fa718e296d756f74297d76e7e5232cd023fbb32b9`.

### 5G10.703 — Collegamento PSP dei risultati del duello

I sei NID di `libduel_eng` sono stati risolti dalla coppia NID/indirizzo
nel descrittore export a `0xFC91C`.

| NID | Entry | Funzione |
|---|---|---|
| `52FB6BAD` | `0xF6F80` | Setter esito |
| `DE18996F` | `0xF6F8C` | Getter esito |
| `0563BCF7` | `0xF6F98` | Setter motivo |
| `D80437E0` | `0xF6FA4` | Getter motivo |
| `F109A0CE` | `0x483C4` | Tick e pubblicazione |
| `9A4F9E12` | `0x47A1C` | Richiesta terminale CMD 0x23 |

Fra i 22 PRX locali, `libduel_mgr`, `libtutorial` e
`libduel_draw` importano tutti e sei i NID. La scansione della
`.text` non trova J/JAL dirette ai due setter nei tre importatori.
La scansione delle parole allineate in `.data` e `.rodata`
non trova puntatori assoluti agli stub dei setter. La copertura
esclude puntatori costruiti in registri, chiamate indirette e
l'eseguibile principale, assente fra gli ELF originali locali.

- Manager, tick `0xB8C` e `0xBF0` → stub `0x1436C`.
  La tabella a `0x15EA0` seleziona il primo al modo 1
  e il secondo al modo 10 con gate `[0xB17E90] == 1`.
- Manager, `0x1EC0/0x1ED4/0x1FE8/0x1FFC` → stub
  `0x1437C` con argomento 0 o 1 dopo l'esaurimento
  del contatore verificato. Il percorso converge su CMD
  `0x23` già coperto dai replay.
- Tutorial, `0x4B28` legge il motivo via `0x9C14`.
  A motivo diverso da zero, `0x4B38` legge l'esito via
  `0x9C04` e distingue esito 1 dagli altri valori nel suo
  stato 8. Il tutorial ha altre letture del motivo a
  `0x4B74` e `0x5490`.

Evidenze REA salvate in `build/evidence/5g10_703/`:

- Export engine `ev_7b21951e6a03b01fcf5dfba53cb6a32695ba89e0b41884842a349f0853574dfe`.
- Tick manager `ev_4da842dd8c08454a3785a930e8eded396f09275c379da1cf1296cf12e9399c91`.
- Richiesta terminale manager `ev_76e2ad3d00fb97db0dc2c514ca281dad09cd729cd87fc986de1678ac154a65e5`.
- Consumo tutorial `ev_a70fd96c97fbb9f586064d9a891db59e80c1f5bf80f7b413ccca170f261eb6f9`.

### 5G10.705 — Tre richieste G1 con codice zero nel frame di battaglia

La voce a `0x10AB68` punta a `0x38D6C`. Il disassemblato
REA verifica tre JAL `0x0C012790` verso `0x49E40` nello
stesso frame. I replay partono dai rispettivi blocchi, con
la coda reale sostituita da una cattura dei tre argomenti.

| JAL | Provenienza | Gate verificati |
|---|---|---|
| `0x39504` | Lato da `s5`, slot da `0x10C5BC`, seriale da `[s2+12]` | `0x394C4` salta la richiesta se `s3 == 0` |
| `0x39644` | Record a `0x10E4EC+0x276C+8*i`, con lato e slot nel primo halfword | Tag basso 10, ID 6814, campo attivo e flag 1/5 assenti |
| `0x397BC` | Slot 10 di ciascun lato, ID 5182, lato non di turno nel bit 24 dell'header | `0x39734 → 0xE0A38` verifica ID, attività, flag 1/5 e maschera `0x110448` |

L'ultimo percorso esegue il predicato MIPS originale e
controlla la lettura del solo ID via `0xDF3F0`. La richiesta
può uscire per ciascun lato, con il seriale fisico dello slot
corrispondente. In tutti e tre i casi il gruppo è 1, il
codice evento è zero e il payload vale zero. Il codice
zero accomuna richieste di provenienza distinta. Rimangono
da seguire la selezione del ramo a monte nel frame e le
condition/prepare/resolve originali dopo l'accodamento,
prima di assegnare nuovi trigger Lua.

- REA, corpo del frame da `0x38D6C`:
  `ev_b5617e076c17e595ae5f18c13d2e453d40d752f986cdfc93eb96bb711db98dd6`.
- Riproduzione: `python3 tests/test_native_event_zero_battle_mips.py`.

Le righe G1 originali confermano Arena delle Amazzoni
(5182, `0x1056CC`) e Lama Ciclone (6814, `0x10785C`).
Per Arena, lo slot di risoluzione `0x5C820` usa il lato
della richiesta XOR il bit derivato dal contesto come
destinatario. Con LP strettamente maggiori dell'importo,
chiama `0x5C4D8`; solo il ritorno 1 porta a
`0xBD2E8` con lato e importo. Dodici replay coprono
entrambi i lati, entrambi i bit, LP uguali e resolve
rifiutato. Il calcolo dell'importo e le chiamate
di risoluzione e pagamento sono controllati.
REA `ev_9d4623c310e6645f3fe304a4df1e0d4b4c56f3437926ba982d57046c57335cab`.

### 5G10.706 — Commit LP dell'Arena e uscite dallo stadio 11

Il resolve G1 dell'Arena, `0x5C820`, raggiunge
`0xBD2E8` a pagamento autorizzato. Il producer accoda
`(0x25 | player<<15, amount, 2, 0)` a `0xBD324`.
Il replay usa la FIFO reale, attende la fase 4 del
consumer e verifica lo store LP a `0xCD3E8`. Con
client occupato il saldo resta invariato. A importo
zero, LP esattamente pari all'importo o resolve
rifiutato, non parte alcun CMD. La stessa coppia
comando/modo è già osservata da `EVENT.LP_PAID` al
commit. La sua API espone il pagante e il delta,
senza attribuzione all'Arena. Importo e consenso
alla risoluzione restano controllati nel replay.

Il dispatcher `0x3A760` entra nel cleanup a stadio 11
per la voce `0x10AB68 → 0x38D6C`. In sottofase 1, il
ramo a `0x38EE0` raggiunge `0x39A94` e invia CMD
`0x1E`. Dieci replay partono dal dispatcher e
distinguono tre esiti con i predicati esterni
controllati:

- `0x3ECF4` vero fa passare a stadio 12, azzerando
  sottofase e guardia.
- Il ramo della carta 5835 porta a stadio 2 e
  imposta `0x10C5B8 = 1` solo con record, attacco
  legale e flag bit 23 assente.
- Altrimenti `0x39BB0` incrementa la sottofase a 2.
  Al tick seguente `0x39BB4` riscrive stadio 1 e
  azzera la sottofase. Nessuna nuova richiesta G1
  viene emessa in questi tick di uscita.

CMD `0x1E` precede la scelta e da solo non distingue
fine della fase, secondo attacco o ritorno alla selezione.
Lo store finale della coppia stadio/sottofase è la
frontiera candidata per distinguere questi casi.

- REA, producer LP `ev_a9d467c4bb3a6bccaa96870d0c384b8bb6255ac2edc77c5dcb825fb52724c4b7`.
- REA, dispatcher `ev_afb3e939992d7e4781c3bb8a96243b273310800928d9533828bd91bde89f5414`.

### 5G10.707 — Uscita dal cleanup esposta in Lua

`EVENT.BATTLE_CLEANUP_COMPLETED` usa il puntatore in
`0x10AB68`, con rilocazione `R_MIPS_32` al target
`0x38D6C`. Il wrapper opzionale richiede il valore
rilocato all'installazione e chiama l'originale con il
lato intatto, restituendone il risultato. Pubblica solo
dopo le transizioni verificate da (11, 2) a (1, 0) o
da (11, 1) a (2, 0)/(12, 0), con ritorno originale 0.
Il passaggio intermedio (11, 1) → (11, 2) resta interno.

L'ID Lua è `0x6C`. Il codice sul filo è `0x3F` con
payload `0xCC000000 | player<<9 | next_stage`.
Il predicato scarta bit extra e stadi diversi da 1, 2
e 12. Il soggetto è solo il lato. L'originale mantiene
le proprie richieste a codice zero e la pubblicazione
della fine Battle Phase.

REA, uscite native
`ev_a57d8618bd8d2f5c2451f0a2b2e7e82f7fbc7d6253cd6e60902d579625e2e57b`.

### 5G10.708 — Codice zero per Carte Preziose dall'Aldilà

Nel percorso Normal `0x1D910`, il blocco da `0x1E2E0`
conta il primo elemento della lista a `s0+0x10` e
incrementa sui cambi fra halfword adiacenti.
`0x1E320` richiede un conteggio almeno pari a due.
Segue la scansione degli slot 5–9 del lato in `[s0]&1`
tramite `0x1E33C → 0xE0A38`, con ID 5730. A
`0x1E3CC` la JAL `0x0C012790` costruisce G1 codice
zero con payload zero. Il delay `0x3045FFFF`
passa il seriale della singola copia rilevata.
Due copie attive producono richieste distinte.

Il registro G1 associa ID 5730 a `0x79EA0`.
Il ramo `0x79F70 → 0x7A0C4` imposta quantità 2 e
`0x7A240 → 0xBEBFC` inoltra la richiesta di pescata.
I 54 replay coprono i due lati, scelte singole e
ripetute, carta errata, lato errato, maschera, inattività
e la chiamata alla pescata. Sono controllati la lettura
dell'ID del campo, l'accodamento e la funzione di
pescata. Il test copre blocchi distinti del produttore
e del callback. Per un trigger Lua generico serve
collegare il conteggio alla lista effettiva del motore
e verificare l'esito della Normal Summon prima di
pubblicare per osservatori indipendenti dalla carta 5730.

- REA, producer `ev_d2f7c81da654baf09fc136a25d1450e748068610a2b8dd391ab268d6df699cba`.
- REA, ramo pescata `ev_755093526617987f2b52ba0b9d4ef35074672c6eb7770f2fe96b32fdf0e8cfef`.

### 5G10.709 — Conteggio dei tributi fino alla pubblicazione Normal

`0x1D940` lega `s0` al buffer azione `0x10D0A4`.
Nel percorso provato, `0x1DAB0` azzera `action+9`.
Il loop legge gli operandi fisici (lato/slot) da
`action+0x10`, con lunghezza in `action+8`. Per
ciascun operando inoltra CMD `0x4A`. Lo store
`0x1DB1C` incrementa il conteggio per il primo
elemento e ogni cambio adiacente. Il valore
corrisponde al conteggio usato da Carte Preziose
nei casi di lista provati, comprese due selezioni
consecutive dello stesso operando.

Dopo il gate scoperto a `0x1E44C`, la JAL
`0x1E45C → 0xB97F4` riceve lato e slot e
raggiunge il collector già agganciato per Normal.
Il ramo coperto va a `0x1E9AC`, senza collector.
Nel percorso originale self per ID 6611,
`0x1E500` legge `action+9` e `0x1E510`
maschera a due bit. `0x1E514` e lo store a
`0x1E5CC` li inseriscono nel payload agli
offset bit 18–19. `0x1E890` consegna codice 6,
lato, slot, seriale e quel payload.
Ciò stabilisce due punti disponibili per una
prossima estensione Lua. La lista è controllata
in ingresso, il collector e la coda sono intercettati
e il predicato di presenza è controllato. I replay
non dimostrano l'esito di tutti i consumer di tributo
né la copertura di ogni produttore Normal.

- REA, corpo Normal `ev_9705c39fdad7f80b436452cf38a4b33e0c58459b99afb197d2e8c327a00d00bc`.
- Riproduzione: `python3 tests/test_native_event_zero_normal_mips.py`.

### 5G10.710 — Conteggio tributi nel payload Lua Normal

Nel percorso self, il layout confermato dai replay usa
seriale ai bit 0–8, lato al bit 9, slot ai bit 10–13
e marcatore al bit 15. Il decoder confronta questi
campi con il contesto prima di accettare il conteggio
ai bit 18–19. Il payload originale passa intatto nella coda.

Nel collector `0x1E45C`, il wrapper legge `action+9`
prima di chiamare l'originale. Il tag viene emesso
soltanto in modo Normal, con bit scoperto, azione e
soggetto corrispondenti e conteggio 0–3 non superiore al
numero di operandi. La word other usa
`0xB0000000 | count<<23 | identity23` nel codice
evento 6. Il decoder normalizza l'identità prima del
controllo self/other esistente. Payload storici e privi
di metadati continuano a funzionare.

REA, composizione del payload:
`ev_f7c8adf3c10e77b6d2f6f417e6018f2ee26b518da7359fea7208d7c5295574ef`.

### 5G10.711 — Richieste a codice zero da record pendenti sul terreno

| Producer | Selezione | Payload G1 e seguito |
|---|---|---|
| `0xB8FC4 → 0xB90E8` | ID passato dal caller, slot 0–4 o 5–9 da `0xFC150`, presenza a +8 e record a +12 | Word a +12, poi CMD `0x3A` con valore zero |
| `0xBC748 → 0xBC840` | Criosfinge (6322), slot 0–4, stessi due gate | Word a +12, poi CMD `0x3A` con valore zero |
| `0xB92A4 → 0xB93A8` | ID passato dal caller, classe di slot, presenza a +8 e bit 4 della word a +16 | Zero, poi `0xC0B88(side, slot, 4, 0)` |

Gli offset di campo sono relativi al descrittore da 20 byte.
Le tre scansioni visitano prima il lato di turno, accodano
il seriale della prima copia idonea e ritornano 1.
`0xBCED0` passa 5850 alla prima scansione. Tra i
caller della terza, `0xBCEE0` passa 5164. La scansione
di Criosfinge viene chiamata a `0xBCF30`.

Il costruttore `0xC4E64` inoltra CMD `0x3A` con lato,
slot e valore a 32 bit. La voce `0xCDC9C → 0xD183C`
assegna la word a +12 in modo zero (`0xD18E8)) e la
incrementa in modo nonzero (`0xD18B8)). Il ramo a
valore zero consuma quindi il record già inoltrato
nella richiesta G1. I replay controllano la coda e
la lettura dell'ID. Eseguono il costruttore 0x3A
e, separatamente, il dispatcher e il consumer.
Restano da ricostruire i writer che danno significato
al valore accumulato prima di assegnare un trigger Lua.

- REA, scansioni generiche `ev_0643d5045aa4d9bfc620a82eb11bf57ca771be472811cbb5f9c3b628ffcc379a`.
- REA, scansione Criosfinge `ev_22e23b5361e5d17832f47fbd3e35be710462ad4e7e878555bf5852e941f49bed`.
- REA, consumer CMD 0x3A `ev_0a357a1fc73a403dddf61c10a07130cc51dd67b9262e26236470ea633cd4a834`.

### 5G10.712 — Provenienza del record di Criosfinge

Il ramo `0xC7670–0xC76EC` verifica destinazione Mano
(11), slot sorgente inferiore a 5 e classificatore token
falso. `0xC76E4 → 0xB8F0C` passa ID 6322 e
`1 << (8*s3)`. La scansione dei due lati verifica
la presenza idonea di Criosfinge prima di accodare
CMD `0x3A` in modo incremento tramite `0xB8F78`.
Il consumer somma la word nel descrittore della copia
osservatrice. Tre transizioni nei replay (una di
lato 0 e due di lato 1) producono `0x00000201`.
La richiesta originale `0xBC840` consegna quel
payload, poi CMD `0x3A` in modo assegnazione lo azzera.

Lo slot G1 di Criosfinge a `0x9D998` sceglie
il byte tramite XOR fra `0x111C60` e `0x10CF8C`.
Nel modo 127 il byte deve essere diverso da zero,
la copia deve avere seriale corrispondente e il
lato selezionato deve avere carte in Mano.
Allora `0x9DACC` chiede `0x2DE14(side,1,0,0)`.
Il test controlla la richiesta di selezione,
senza simulare un risultato della scelta.
Slot Magia/Trappola, token e destinazione diversa
sono controesempi del produttore.

I replay partono dal ramo interno con i registri
sorgente controllati. Eseguono accumulo, richiesta
e reset come fasi distinte e non attribuiscono una
causa ulteriore al codice zero.

- REA, ramo ritorno in Mano `ev_abff0e0df84dae6a71373914a80437d3f2f854741ed1cc45e702db71472a422b`.
- REA, scansione accumulatore `ev_eb00d18d0be20f726bd0e77518ef0ca27f97fcb6663a847f26860a57f192b96f`.
- REA, callback G1 `ev_086236e40886e34706a6145b06b9de75168cff4a4086a5a60ee1f2002fca7b75`.

### 5G10.713 — Provenienza del ritorno in Mano nel Lua

Il producer `0xC9564` e la pompa reale raggiungono il clear
`0xE07A8` e, per destinazione 11, la JAL
`0xE089C → 0xE9E0C` (delay `0x02002821`). All'append
lo slot è già vuoto e il conteggio Mano ancora invariato.
Completato il consumer, l'append conserva ID e seriale
nel nuovo elemento senza alterare la carta già presente.
Destinazione 14 raggiunge il clear senza questa append.

Sedici replay coprono i due lati, slot 0/4/5/9 e
destinazioni 11/14, senza Criosfinge. Al callsite
`0xE089C` il pacchetto attivo è
`(0x40, slot<<1|side, 11<<1|side, 0)` in fase 0.
Il wrapper di `ADDED_TO_HAND` ricava la classe dello
slot solo con quel pacchetto, slot svuotato e append
effettiva dello stesso descrittore. Due tag preservano
l'identità già filtrata per visibilità. La sottoscrizione
rimane sul codice Lua esistente. Percorsi diversi o
cross-side non vengono classificati da questa prova.

REA `ev_8862ebb0809849c49fb11129c89e612f01d9a9187e579c7ee4f4518698ad60b6`.

### 5G10.714 — Sorgenti fuori campo in ADDED_TO_HAND

CMD `0x40` passa per `0xCF91C`. Il codice estrae
lato dal bit 0, zona dai bit 1–5 e indice dai bit
6–15 del secondo halfword. `0xCFF9C → 0xE0650`
rimuove la sorgente, poi `0xD0030 → 0xE07F8`
entra nella destinazione 11, che usa l'append a
`0xE089C`. Le quattro sorgenti fuori campo
sono Deck Fusione (`0xE06C0`), Deck
(`0xE06D0`), Cimitero (`0xE06E0`) e zona
bandita (`0xE06F8`).

Sedici replay eseguono il dispatcher partendo da
pacchetti controllati e conservano la copia fisica
per entrambi i lati e per indici 0/1 con due carte
di uguale ID. Il conteggio sorgente scende di uno
prima dell'append. Il conteggio Mano sale di uno.

Il tag `0xD2000000 | (zone-12)<<23` conserva la
provenienza nello stesso evento `ADDED_TO_HAND`,
con l'identità già filtrata per visibilità. Lua riceve
`source_zone`; per le sorgenti sul terreno continua
a ricevere `source_field_zone`. La mappatura è
limitata ai trasferimenti CMD `0x40` sullo stesso
lato, con append verificata.

REA `ev_40618d5af0fbdd3b121e7e7d8fa4f462d6bd2580066bbaff9e55caf7a6bb6ca8`.

### 5G10.715 — Lato sorgente distinto dal destinatario in ADDED_TO_HAND

Il consumer `0xCF91C` conserva il lato sorgente in
`s5` (`0xCF9C0`, bit 0 di packet+2) e il destinatario
in `s3` (`0xCF998`, bit 0 di packet+4).
I replay con lati opposti confermano lo svuotamento
dal lato sorgente e l'append nella Mano destinataria,
con identità fisica conservata. Le prove usano il
dispatcher originale e pacchetti CMD 0x40 immessi
direttamente. Coprono quattro slot terreno e le
quattro zone fuori campo per entrambi i lati.

Il payload plugin usa il bit 29 per indicare lato
diverso quando è presente un tag di provenienza.
Il decoder lo esclude dal riconoscimento del tag
e pubblica `event.source_player` dalla relazione
con il lato destinatario. L'ID resta visibile
solo agli effetti del destinatario, anche se
l'osservatore avversario coincide con la sorgente.
I percorsi senza tag continuano a dare `nil`.

REA `ev_c96529a31d3e28e165347a25d929fd81fc362ef63a8e81e5b766c19294d2248a`.

### 5G10.716 — Append in Mano dai comandi 0x31 e 0x46

`0xD2750 → 0xE0650` e `0xD2784 → 0xE07F8`
sono i confini rimozione/destinazione di CMD 0x31.
Per CMD 0x46 i confini sono rispettivamente
`0xD35D4` e `0xD360C`. Entrambi possono raggiungere
`0xE089C → 0xE9E0C`. Il pacchetto di test contiene
`(command|side<<15, slot, 11, serial)`.
Alla JAL di append il comando è attivo. Lo stadio
vale 2 per 0x31 e 3 per 0x46. Lo slot è già vuoto
e il conteggio della Mano è ancora quello iniziale.

Sedici replay percorrono la FIFO e il consumer originale
per i due comandi, lati e slot 0/4/5/9. Il Lua estende la
provenienza al confine verificato quando il seriale
del pacchetto coincide con quello del descrittore.
Un seriale discordante lascia il campo di provenienza
assente e conserva l'evento di append. Le prove non
attribuiscono un significato unico di distruzione o
tributo ai due opcode. Le sorgenti fuori campo dei
due comandi richiedono una verifica dedicata.

- REA, consumer CMD 0x31 `ev_000cf8c8f8a566963458229b969210980e4e13aa5fae8aa1c0ad97e8297d5a6a`.
- REA, consumer CMD 0x46 `ev_d1269d9d4ca6a071a2688bee8a73faead1bcb3e84a31cdf7825de08258b8b6b2`.

### 5G10.717 — Sorgenti fuori campo di CMD 0x31 e 0x46

`0xD203C` legge la zona sorgente dal byte basso del
secondo halfword. Per Deck e Deck Fusione risolve
l'indice con il seriale, via `0xDEEB8` o `0xDEF2C`.
Per Cimitero e zona bandita usa l'indice presente nel
byte alto del secondo halfword. Se indice e chiave
indicano copie differenti, la chiave dichiarata non
autentica l'append. Per CMD 0x46, `0xD3168 → 0xDEA14`
risolve la posizione della chiave e `0xD3248 → 0xD761C`
legge il descrittore nella zona sorgente indicata.

Trentadue replay attraversano la FIFO per i due
comandi e lati, con quattro zone e due copie di
identico ID. All'append `0xE089C` il conteggio
sorgente è già sceso. In Mano compare il seriale
atteso e resta la copia alternativa nella sorgente.
Per il Lua, la corrispondenza seriale, il lato e la
fase richiesti dalla 5G10.716 si applicano anche a
questi quattro valori di `event.source_zone`.
La Mano come sorgente e i percorsi cross-side
dei due comandi restano fuori da questa verifica.

- REA, preambolo CMD 0x31 `ev_000cf8c8f8a566963458229b969210980e4e13aa5fae8aa1c0ad97e8297d5a6a`.
- REA, lookup CMD 0x46 `ev_74be08d6b45c9e6cffad0c1722a5701f9b6dbf95feecc0f11a05b5b0e2b96b9d`.

### 5G10.718 — Provenienza dell'append in Mano da CMD 0x41

Il consumer `0xD0138` legge il seriale dai bit 6–15
del secondo halfword e chiama `0xDEA14` a `0xD018C`.
La rimozione passa da `0xD04EC → 0xE0650`, mentre
la destinazione è consegnata a `0xD051C → 0xE07F8`.
In Mano, il confine `0xE089C` è raggiunto a fase 1
con comando attivo. I campi di lato sono indipendenti
nel secondo e terzo halfword.

Ventiquattro replay attraversano la FIFO per quattro
combinazioni dei lati, due classi di slot terreno e
quattro zone fuori campo. I due descrittori dello stesso
ID nei test fuori campo si distinguono per seriale.
L'append conserva la copia scelta e il lato destinatario.
Il Lua applica il contratto di provenienza verificando
che il seriale del comando coincida con il descrittore.

I rami osservati di CMD 0x4F e 0x50 portano direttamente
a `0xDE6CC` e `0xDE84C`, rispettivamente. CMD 0x32
attraversa invece `0xD2FB8 → 0xE07F8` dopo aver letto
il buffer di battaglia. Il ramo verso la Mano per
0x32 resta da riprodurre prima di assegnare provenienza.

- REA, CMD 0x41 `ev_dcdfde6d48c3ee5dc9935f784e9ae6cfb2aef66d8dc39c63296b099184b73c71`.
- REA, CMD 0x32 `ev_da69d35c4a1757d6b96f525460d2e1da9203e2f875a38512f86a4fb2256897cd`.
- REA, CMD 0x4F `ev_4d96ad7b2ed95e860118a37a4f8a335b4222c58a69a6efbc0ea4c8caccf6b096`.
- REA, CMD 0x50 `ev_24efe0e2bd55200389f09909591ce8761f31f781f0f7351bf8de802b8cc4be54`.

### 5G10.719 — Append in Mano dal buffer di battaglia

Nel consumer di CMD `0x32`, `0xD28F4` seleziona il
record attaccante o difensore a `0x10C664` o
`0x10C678` usando lato e slot virtuale. La rimozione
passa per `0xD2F90 → 0xE0650`, poi l'inserimento per
`0xD2FB8 → 0xE07F8 → 0xE089C`.

Quattro replay FIFO, uno per ruolo e lato, raggiungono
l'append a fase 2 con record svuotato e mantengono
seriale fisico e ID in Mano. Il broker riconosce
questa provenienza solo a fase 2, per lo stesso lato
destinatario, zona nativa 11 e slot virtuale coerente
con i ruoli di battaglia. Il formato del payload
riusa la normalizzazione dell'identità di ADDED_TO_HAND.
Il test Lua verifica anche lo slot virtuale incoerente.

- REA, percorso CMD 0x32 `ev_55e65bc0292a9c07aaa996f4a57740c19335d8dd9491e6a99bfc02054a2d928e`.
- Evidenza locale `build/evidence/5g10_719/cmd32-rea.json`.

### 5G10.720 — Commit CMD 0x50 di SPELL_TRAP_SET

Il replay esegue ora il placement originale `0xDE84C`
dopo la rimozione dalla Mano. REA mostra la ricostruzione
del record da 20 byte a `0xDE898–0xDE8C8`, la scrittura
dell'orientamento da `a3` a `0xDE8F0` (word `0xA6320008`)
e gli aggiornamenti di stato a `0xDE964–0xDE994`.
Nel replay, per entrambi i lati, l'istanza corretta lascia
la Mano e occupa lo slot 5 con lo stesso seriale, ID e
orientamento coperto (halfword `+8 = 0`). L'altra copia
rimane in Mano. L'attesa UI non raggiunge né la rimozione
né il placement e lascia lo slot vuoto.

Il risultato verifica il confine di commit già usato dal
wrapper `SPELL_TRAP_SET` a `0xD748C`. Gli import PSP
restano controllati dalla fixture. La prova non misura
l'ammissione in G1 durante un duello.

- REA, setter `ev_3f47327fe53158436ffeb2324cb58cea58a63a9b85ca018da02ba6cf8a6e0994`.
- Riproduzione `python3 tests/test_native_battle_descriptor_transfer_mips.py`.

### 5G10.721 — Posa CMD 0x41 e controprova CMD 0x44

REA distingue la rimozione originale `0xD04EC → 0xE0650`
dall'inserimento `0xD051C → 0xE07F8` di CMD 0x41.
Quattro replay da Cimitero a slot 7, con ogni combinazione
dei lati, raggiungono una sola volta il sito `0xE08E4`
di SPELL_TRAP_SET. L'istanza scelta arriva coperta con
ID e seriale intatti e la seconda copia resta in Cimitero.

CMD 0x44 usa lo stesso setter da `0xD4BB0` con
descrittore costruito sullo stack (delay `0x27A60028`).
Negli otto casi già esistenti, costruzione e sostituzione
non attraversano i due siti di SPELL_TRAP_SET. Nei
quattro casi di costruzione il test controlla anche il
valore di orientamento scritto dal setter. L'esclusione
evita di trattare una costruzione o sostituzione interna
come posa da trasferimento. La consegna G1 in duello
resta da verificare.

- REA, CMD 0x41 `ev_31adbae930b0fdc476d4f256d3027f82c2553394b0efde66d080edd045ec33ae`.
- REA, CMD 0x44 `ev_27e60c1a6b8dd373672eb304e44b76fced0c10cbc0163b84aeb1232a10ccd398`.
