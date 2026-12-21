# Position/reveal/counter Lua bridge — 2026-11-15

Evidence status: **static original binary + real C/Lua host integration**.
No PPSSPP executed and no event admission or actual game-state outcome claimed.
Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Author contract implemented

Only inside `resolve`, only an authenticated entry from `ctx.targets`:

```lua
ctx:set_facedown(ctx.targets[1])
ctx:reveal(ctx.targets[1])
ctx:change_to_attack(ctx.targets[1])
ctx:change_to_defense(ctx.targets[1])
ctx:change_counters(ctx.targets[1], -1)
```

These methods do not take arbitrary player/position tables or card IDs. Names
map to individual native protocols rather than an invented universal enum.
The private worker operation now has an explicit `int16_t value` for the signed
counter delta (size 8 bytes rather than 6); `argument` still identifies the
selected operand and `player` retains its existing recipient meaning.
Delta must be a nonzero integer in **-32768..32767**. No arbitrary counter type
is exposed: the existing native **channel 0** is retained.

The callback resolves the native selected CardRef again, checks snapshot
coordinates and native targetability, captures physical ID/serial/coordinates,
and calls the existing SDK adapter with the actual callback context. The SDK
revalidates the physical identity again before its native operation.

- `set_facedown`: current live face-up Monster, known non-Token kind; Token kind
  9 and unknown kind are rejected by the existing SDK adapter. Native special
  card branches, applicability and possible refusal remain authoritative.
- `reveal`: current live face-down Monster, native mode 1. **Not a manual Flip
  Summon**, and no automatic promise that Flip trigger admission occurs.
- Attack/Defense: current face-up Monster. A change already satisfied is a
  successful no-op. Otherwise use native battle-position toggle with **face XOR
  0** and notification 1. Attack and face-up are different state fields.
- Counters: current face-up physical Monster; dispatch original CMD3C with
  recipient player bit15, position, signed delta encoded in low16, channel0.
  Native count/capacity/animation/replacement rules remain original. OK is a
  dispatch acknowledgment, not an applied-count receipt or atomic transfer.

## Face-down targets really remain selectable

The production `tf1_lua_field.c` bridge collects Monster positions with
`query.face=-1`, keeping private serials for both face states. For face-down
cards it publishes position/player and `face_up=false`, **without ID, ATK, DEF,
level, type or attribute**. The native candidate filter authenticates its
private serial; revealing does not require disclosing that identity in Lua.

The new integration suite links the **actual** `tf1_lua_field.c`, not a second
implementation of masking, as well as actual position and counter adapters.
It selects/reveals face-down targets and asserts `id`, `atk`, `def` stay nil.
Native targetability can still reject a particular candidate; no blanket
admission or hidden-state exemption is installed.

## Native byte evidence and positive/negative comparisons

All module offsets below map through actual ELF .text, not assumed RAM bases.

| Native address | Original fact |
|---|---|
| File `0x1027BC` | card5432 registration → slot0 `+0x8CF70` |
| `+0x8CFEC` | original shared/Book-of-Moon resolver calls `+0xC2A10`; delay supplies target position |
| `+0xC2A6C/+0xC2A7C/+0xC2A94` | native classification, card-specific predicate and applicability calls preserved |
| File `0x1027A4` | card5431 registration → slot0 `+0x8F420` |
| `+0x8F4E0/+0x8F4E4` | original Taiyou route calls `+0xC2038`, mode1 in delay slot |
| `+0xC2038..+0xC205C` | reveal source attribution and arguments forwarded to native helper |
| `+0xC2500/+0xC2504` | save separate face-XOR and notification arguments |
| `+0xC2510` | battle-position applicability gate `+0xE7FD8` |
| `+0xD1048/+0xD1054` | native battle state field+6 is toggled |
| `+0xD1058/+0xD1060` | native face field+8 is separately XORed; negative example for treating a3 as face-up boolean |
| `+0xC501C/+0xC5030` | existing native producer constructs CMD3C and invokes `+0xCD700` |
| `+0xCD724/+0xCD728` | native command queue cap256 admission remains intact |
| `+0xCD740/+0xCD75C/+0xCD778/+0xCD798` | queue stores four low16 command arguments |
| `+0xD1948/+0xD1954/+0xD1960` | consumer extracts player bit15, **signed** delta, separate channel |
| `+0xD1998/+0xD19A0/+0xD19DC` | native channel branch, capacity query and count bound remain intact |

The Book-of-Moon and Taiyou routes are distinct positive examples. Face-up
versus face-down and the independent face-XOR field provide negative cases;
the bridge does not substitute one route for another. A native queue call is
not proof that an operation was finally applied.

## Actual REA evidence

- MCP `inspect_with_objdump(file_headers)` succeeded with system objdump but
  reported architecture `UNKNOWN!`: Evidence
  `ev_bd30528befaff210babde27624d080240ac1c257079072862c79e389ba1e5fd5`.
  This is header evidence, not MIPS instruction decoding.
- Real PSPDEV `psp-objdump` through REA, local read-only mount and network disabled,
  decoded `+0xC2038..+0xC2B50`: Evidence
  `ev_ba5448def0e99d55f8bea55ae981c390c4438dd94610c361d62be4e2b688e614`,
  saved in `build/evidence/5g10_70/rea-position-disassembly.json`.
- Separate REA counter range `+0xCD700..+0xCD7D0`: Evidence
  `ev_8bb863d3938b053cbae0d7339c148009c11cf34cf6eb24f321cde831ecc58eba`,
  saved in `build/evidence/5g10_70/rea-counter-disassembly.json`.

Both PSP disassembly observations complete with exit0, no truncation, unchanged
EU SHA256. Their wrappers are local `build/analysis/psp-objdump-positions` and
`psp-objdump-counters`; no original image is altered or sent remotely. REA
Ghidra PRX rejection remains a separate known provider limit. Additional
consumer anchors are decoded locally with Capstone and checked as exact words.

## Tests and limits

```sh
python3 tests/test_position_counter_abi.py
python3 tests/test_5g10_70_position_counters_lua.py
```

Static suite verifies hash, .text mapping, exact instructions/delay slots and
original registrations. Real-Lua suite links actual field snapshot/position/
counter adapters, mocking only native game operations and observation API.
It covers both controllers, opponent target identity, hidden metadata masking,
Token and wrong-face rejection, replaced serial in the same position, forged
Lua target rollback, native rejection stopping later LP commands, signed16
boundaries and exact channel0 command packing. Errors while building Lua
commands discard those commands before dispatch. Already executed native
mutations have no invented generic undo.

Not implemented here: player/source-bound continuous records, arbitrary counter
channels, arbitrary statistic writes, passive reinstall lifecycle, or new
symbolic events from reveal/position commands. Those require separate ABI and
lifecycle evidence.
