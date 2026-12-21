# Deck mill/shuffle Lua bridge and opposing-cause fix — 2026-11-15

Evidence: **original EU binary/static + real C/Lua host integration**, no PPSSPP.
Original SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Implemented author contract

Resolve-only methods, recipient relative to the effect controller:

```lua
ctx:mill_top_deck(3)                 -- own Deck
ctx:mill_top_deck(3, "opponent")
ctx:shuffle_deck()                   -- own Deck
ctx:shuffle_deck("opponent")
```

Mill amount must be an integer in **1..65535**. Recipient is exactly `self` or
`opponent`; invalid/missing amounts, numeric players and unknown strings are
rejected before native dispatch. Shuffle takes only the optional recipient,
not a count or author-defined RNG seed. Native operations17/18 reuse existing
SDK adapters; their unused signed-value field stays zero.

`mill_top_deck` dispatches original `+0xBEFEC` through the actual C SDK helper.
It allows short and empty Decks: the native core bounds the requested count to
what remains. The original destination and replacement logic stays native,
including possible banish replacements. It does **not** guarantee every card
ends in the GY, and it is not an exact-count activation cost.

`shuffle_deck` dispatches original `+0xC05F8` and CMD54. It uses the original
queue, native saved RNG state, animation/consumer and `+0xDF794` implementation.
There is no private RNG or host-written card array. Empty/single-card Decks are
accepted by the SDK; the native consumer can skip actual reordering. OK means
dispatch, not a proof of order changed or a completed animation.

## Demonstrated regression fixed before exposure

The old C SDK called `BEFEC(recipient,count,get_effect_controller(ctx))`, and
`research/choices_deck_abi.json` incorrectly called the third argument
`sourcePlayer`. Original instructions disprove that contract:

- `+0x844D8/+0x844DC` extract context controller.
- `+0x844E0` computes `a2 = recipient XOR controller`.
- `+0x844E4` calls `+0xBEFEC`, with `+0x844E8` delay converting `a2` to boolean.
- Independent caller `+0xF0B4C/+0xF0B50/+0xF0B54` has the same construction.
- Native core `+0xBEC54` retains this argument; `+0xBECAC` XORs recipient with
  that flag when constructing source/cause data.
- Original opponent mill at `+0x7C8F0` passes constant1, whereas own Deck paths
  such as `+0x9543C` pass0. It is an **opposingCause boolean**, not an absolute
  source-player ID.

The adapter now validates the controller and passes
`recipient != get_effect_controller(ctx)`. This preserves the original
cause/source reconstruction for **both** controllers. Old behavior was wrong
for controller0→opponent1 and controller1→self1; it happened to pass the other
two cases. The old host test also codified the wrong argument and now explicitly
asserts the original opponent-cause flag1 instead of source-player0.

Before changing the implementation, the new real-Lua suite was run with the
binary-derived opposing-cause assertion: it failed at the controller0/opponent
case. After the scoped SDK fix it passes all four combinations. Logs:
`build/evidence/5g10_71/tf1-deck-mill-before-fix.log` and
`tf1-deck-mill-after-fix.log`. This is a demonstrated **host/API regression fix**,
not a claimed real-game observation.

## Original positive and negative evidence

| Address | Original observation |
|---|---|
| File `0x1050FC` | native card4568 registration → resolver `+0x7C894` |
| `+0x7C8F0/+0x7C8F4` | shared original resolver invokes BEFEC for opponent Deck with third argument1 |
| `+0xBEC50..+0xBEC64` | read remaining Deck count; choose min(requested,remaining) |
| `+0xBEC74/+0xBEC7C` | original global destination policy contributes to the command flags |
| `+0xBEC90/+0xBEC94` | original CMD56 queue, carries native opposing-cause argument |
| `+0xBEFEC/+0xBEFF0` | ordinary mill tailcalls BEC04 with force-banish a3=0 |
| `+0xBEFF4/+0xBEFF8` | contrasting force-banish wrapper tailcalls same core with a3=1 |
| `+0x5E030` | original prepare/cost path calls force-banish wrapper, not ordinary mill |
| `+0xBECF0/+0xBECEC` | distinct GY0xE versus banished0xF destination choice |
| `+0xBED18/+0xBED28` | individual native destination permission/replacement can select banished |
| File `0x104F04` | native card4168 registration → resolver `+0x7B36C` |
| `+0x7B378/+0x7B37C` | original resolver invokes C05F8 for context controller |
| `+0xC0600/+0xC0618/+0xC061C` | capture native state word `+0x111C58` into command low/high halves |
| `+0xC0610/+0xC0620` | CMD54 goes to original queue `+0xCD700` |
| `+0xD55A0/+0xD55A4` | consumer reconstructs the native state word |
| `+0xD55DC/+0xD55E0` | Deck-count test distinguishes fewer than2 cards |
| `+0xD5634/+0xD5638` | restore native state and invoke original shuffle `+0xDF794` |

An exact-count mill **cost** additionally preflights sufficient cards and native
eligibility before payment. Reusing that feasibility gate for an **effect**
would reject short Decks or suppress native replacement behavior. This bridge
keeps those protocols separate. It does not invent a symbolic mill event from
a queue entry or infer final G1 delivery.

## Genuine REA instruction evidence

REA6.9.0 calls use local PSPDEV `psp-objdump`, an original read-only mount and
`--network none`; no PRX is modified or sent to a remote service.

- Mill/core/forced-banish range `+0xBEC04..+0xBF028`:
  `build/evidence/5g10_71/rea-deck-mill.json`, Evidence
  `ev_1fc3ba0b124f9dacc2d22bbb706456d9e8333be6d3aa6600f45ce78223c654ae`.
- Shuffle producer `+0xC05F8..+0xC0650`:
  `build/evidence/5g10_71/rea-deck-shuffle.json`, Evidence
  `ev_b0d1735ab2338929f31b57c48ff95d2d965dbabc490e164bac680ab6e2fa43c9`.
- Mill dynamic opposing-cause caller `+0x844C0..+0x84500`:
  `build/evidence/5g10_71/rea-deck-mill-cause.json`, Evidence
  `ev_0a5bd84de882da1c2cef9aa2ae93781fa18d225e669dadbf90e726fcf12f3fd3`.

All completed exit0 with no output truncation and unchanged EU SHA256. Extra
consumer/caller instructions are locally decoded with Capstone and checked as
exact original words in the reproducible audit; they are not misattributed to
the narrower REA ranges. Native Ghidra PRX restrictions remain separate.

## Reproduction and coverage

```sh
python3 scripts/codex/audit_deck_actions_abi.py \
  --original originals/gmodule/libduel_eng.prx
python3 tests/test_deck_actions_abi.py
python3 tests/test_5g10_71_deck_actions_lua.py
```

Static test verifies actual ELF .text mapping, hash, native registrations,
call/delay-slot signatures, mill-vs-force-banish distinction and the cause truth
table. Lua test links actual `tf1_deck_tools.c` and `tf1_field_set.c`; section GC
only removes unrelated SDK helpers, not either tested adapter. Native mutation
calls are mocks that record parameters without implementing a replacement game
engine. Tests cover both controllers, relative recipients, exact cause flags,
65535 boundary, malformed amounts/players, unchanged requested counts for short
and empty Decks, empty-Deck shuffle dispatch, worker command rollback and native
SDK rejection stopping subsequent LP operations. Native count clamping,
replacement outcomes and random order are **static evidence, not host-executed
gameplay**.
