# TF1 main-effect ABI

This document records only facts used by the C SDK. Names such as `PRIMARY`
are operational names; no original Konami symbols are available.

## Central lookup

The original lookup is `modduel_eng+0x48D74`. Its first instructions are:

```asm
lbu  a2, 3(a0)
lhu  v1, 0(a0)
sll  a2, a2, 26
srl  a2, a2, 30
```

Therefore:

```c
card_id = *(uint16_t *)(context + 0);
group = (context[3] >> 4) & 3;
```

The former `>> 6` interpretation is rejected. In 32-bit arithmetic,
`(x << 26) >> 30` extracts original bits 4 and 5.

For initial group 2 the lookup additionally computes:

```c
event_code = (*(uint16_t *)(context + 2) >> 6) & 0x3F;
if (event_code == 0x23)
    group = 0;
```

The four sorted native tables are:

| Group | VA | Records | Last index |
|---:|---:|---:|---:|
| 0 | `0x100644` | 765 | 764 |
| 1 | `0x104DFC` | 455 | 454 |
| 2 | `0x1078A4` | 176 | 175 |
| 3 | `0x108924` | 214 | 213 |

They contain 1,610 rows over 1,471 distinct Card IDs. There are 1,333 IDs in
one group, 137 IDs in two groups and one ID in three groups. No native table
contains duplicate rows for the same `(Card ID, group)`.

## Main record

```c
typedef struct Tf1CardEffectEntry {
    uint32_t card_id;
    uint32_t slot0;
    uint32_t slot1;
    uint32_t slot2;
    uint32_t slot3;
    uint32_t slot4;
} Tf1CardEffectEntry; /* 0x18 bytes */
```

## Callback wrappers

| Native field | Public name | Wrapper | Native call | Missing result |
|---|---|---:|---|---:|
| `slot0` | `resolve` | `0x49744` | `fn(current, previous)` | `0` |
| `slot1` | `accept_candidate` | `0x48F1C` | `fn(context, player, position)` | `1` |
| `slot2` | `check_feasibility` | `0x48ED0` | `fn(context, query_argument)` | `1` |
| `slot3` | `prepare_cost` | `0x49644` | `fn(current, previous)` | `1` |
| `slot4` | `select_operands` | `0x496C4` | `fn(current, previous)` | `1` |

The `slot*` labels describe only the native wire record. Card code uses the
public names in the second column. Operational roles:

- slot 0 resolves the effect and may act as a coroutine;
- slot 1 filters enumerated player/position candidates;
- slot 2 determines activation or trigger feasibility;
- slot 3 performs cost/pre-resolution preparation;
- slot 4 selects and persists targets/operands.

The slot-2 matcher interprets `0` as ineligible, `1` as eligible followed by
ordinary slot-1 validation and values `>=2` as immediate eligibility that
bypasses the ordinary slot-1 enumeration requirement.

Slots 0, 3 and 4 participate in outer engine state machines. Their return
value is not itself the outer state. In particular, slot 0 returns zero when
its resolution is complete and nonzero while it must remain/resume.

## Multiple effects

The phrase “multiple effects” maps to several native mechanisms:

1. several non-null slots in one main row;
2. one main row in each of several groups;
3. secondary autonomous-policy registrations;
4. hardcoded branching inside a callback based on context/event state.

Because the main lookup key is only `(Card ID, effective group)`, two logical
effects in the same group cannot be represented by duplicate rows. A custom
card must expose one set of five dispatch callbacks for that group and perform
any finer selection inside those callbacks.

The eight secondary tables are ordered CPU/partner/autonomous action-policy
surfaces, not the mechanical resolution pipeline. They are intentionally
outside the first human-playable Spell-card SDK milestone.

## SDK consequence

Each `card_ID.c` exports one `Tf1Card`. Its `Tf1Effect` fields are `resolve`,
`accept_candidate`, `check_feasibility`, `prepare_cost` and
`select_operands`. The card owns a sparse array of up to four definitions with
unique groups. At duel-module load time the
registry validates the definitions, resolves local functions and duel-relative
offsets, partitions them into four arrays and sorts each array by Card ID. The
assembly hook binary-searches only the effective group and falls back to the
unmodified vanilla lookup on a miss.

## Candidate Enumerator Registry ABI

Off-field list production is a separate native registry from the four main
effect groups. The EU baseline table begins at `modduel_eng+0x10B018` and has
364 strict-sorted eight-byte rows:

```c
typedef struct Tf1NativeCandidateEnumeratorEntry {
    uint32_t card_id;
    uint32_t callback;
} Tf1NativeCandidateEnumeratorEntry;
```

The callback ABI is:

```c
void enumerate_candidates(
    int requesting_player,
    uint32_t effect_card_id,
    uint32_t parameter
);
```

`B8C28` performs Card-ID lookup, invokes the callback via `jalr`, and returns
the number of candidates inserted. Candidate callbacks add physical list
coordinates through `B88B4(player, location, index)`. `A45F8` later owns the
UI/CPU selection and CardRef persistence.

The SDK deliberately leaves this 364-row table and `B8B58` untouched. Instead
it replaces only the entry points of `B8BC8` and `B8C28` with ABI-compatible
C dispatchers. A custom Card ID is resolved against the compiled `Tf1Card`
descriptors; a vanilla Card ID is looked up through the original `B8B58` and
the original table. The reset-count behavior of `B8BC8` and the
preserve/count-delta behavior of `B8C28` are reproduced exactly. This avoids
changing registry identity for unrelated native/UI consumers.

This second registry is intentionally independent of `Tf1CardEffectEntry`.
Adding a card to the main effect registry does not automatically create an
off-field enumerator; a card opts in with
`TF1_DEFINE_*_WITH_CANDIDATES(..., enumerator)`.

Current normalized off-field locations:

| Native location | Semantic zone | Count | Array |
|---:|---|---:|---:|
| `0x0B` | Hand | player `+0x0C` | player `+0x120` |
| `0x0C` | Fusion Deck | player `+0x18` | player `+0x620` |
| `0x0D` | Deck | player `+0x10` | player `+0x3A0` |
| `0x0E` | Graveyard | player `+0x14` | player `+0x710` |
| `0x0F` | Banished | player `+0x1C` | player `+0xA80` |

Every entry is four bytes. Selection persists the physical identity rather
than the mutable index. Resolution uses `A3118` to read the persisted identity
and `DEA14` to recover current `player/location/index`; a missing identity
returns native sentinel location `0x10` and is rejected by the public API.

### Off-field dispatch isolation

Custom off-field enumerators are not installed by replacing the global TF1 candidate dispatchers. Static analysis proved that `0x470F0`/`0x47158` is shared by ordinary zone browsing through system Card ID `0xFFFE -> 0x318F4`. The SDK now uses zero persistent candidate hooks: custom feasibility is evaluated directly in C; `select_off_field_cards()` scopes `A466C/A46CC` only around one native `A45F8` invocation; and the custom A46CC adapter scopes `47158/5A34` only around one native `470F0(mode=6)` invocation. All native words are restored before the custom callback returns, so unrelated UI consumers always execute the pristine vanilla list-builder and dispatchers.


## Runtime relocation rule for scoped JAL patches

The pristine EU `.rel.text` contains `R_MIPS_26` entries at `0x05A34`, `0x47158`, `0x67A70`, `0xA466C`, and `0xA46CC`. Consequently the JAL word read from a loaded `modduel_eng` is not required to equal the file's link-time encoding. The backend must compute the native runtime JAL from `duel_base + target_offset`, both when validating a pristine scope and when restoring it. Link-time words such as `0x0C02E30A`, `0x0C02E2F2`, and `0x0C011C3C` are valid only as static audit anchors.

This rule is now covered by `tests/test_candidate_registry.c`, which simulates a nonzero relocated module base, and by `tools/audit_offfield_probe.py`, which requires `R_MIPS_26` on all five sites.
