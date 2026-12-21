# TF1Effects v0.4 — one C interface for existing Spell effects

## Scope, precision, evidence

**Only modify effects of already existing TF1 EU Spell cards.** The card's
normal/quick/continuous/equip/field/ritual subtype is recorded by the game,
not by this C interface. The card's subtype **does not itself implement the
missing native mechanics** for that subtype.

This release provides a reusable C authoring surface, **not full native
compatibility with all existing Spell effects**. Each unsupported mechanism
must first receive a verified native adapter; never reproduce a complex
vanilla effect by silently approximating it.

The build rejects card_XXXX.c sources whose IDs are not verified existing
Spells in `research/effect_map_tf1_eu.csv`; this is a conservative research
allowlist, not an exhaustive card database. The native main-effect group is
**generated from the effect registry map** rather than hardcoded to group 0.
If a card has more than one main group or no recorded primary group, the
current one-effect binding rejects it until a multi-group adapter is proven.


## Four authored phases

| Phase | Native slot | Signature | Optional? |
| --- | --- | --- | --- |
| `spell_conditions` | slot2 | `int (Tf1EffectContext *, int query)` | yes |
| `spell_cost` | slot3 | `int (Tf1EffectContext *, Tf1EffectContext *)` | yes |
| `spell_select` | slot4 | `int (Tf1EffectContext *, Tf1EffectContext *)` | yes |
| `spell_resolve` | slot0 | `int (Tf1EffectContext *, Tf1EffectContext *)` | no |

The fifth internal candidate slot (`slot1`) and optional off-field candidate
enumerator are generated from a selection topology. Selection topology is
**not** a Spell subtype. Missing phases are actually **absent** in the
native registration, rather than replaced by dummy callbacks.

The callback ABI remains: check 0 rejects, 1 allows normal candidate checking,
2 requests the custom off-field bypass; cost and selection use positive stage
completion, and `resolve` returns 0 when synchronously complete. Do not
assume arbitrary action sequencing is transactionally atomic or resumable.

## Example A — no targets, draw 2 then gain 500 LP

```c
#include "tf1_spell_program.h"
TF1_SPELL_TARGETS_NONE(spell_targets);

static int spell_conditions(Tf1EffectContext *ctx, int query) {
    return tf1_spell_check_selection(&spell_targets, ctx, query, NULL);
}
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    (void)previous;
    if (effect_draw(ctx, 2) != TF1_STATUS_OK) return 0;
    (void)effect_gain_lifepoints(ctx, 500);
    return 0;
}
TF1_SPELL_REGISTER(4348, "Example: draw and gain LP", spell_targets,
                   spell_conditions, NULL, NULL, spell_resolve);
```

This example is in `examples/card_4348_no_target_variant.c`; it is NOT
linked into the delivered PRX. No candidate slot and no selection slot
are installed. Writing two calls inside `resolve` does not grant native
chain/event semantics beyond the underlying operations.

## Example B — target a monster, discard one as cost, destroy it

See `examples/card_4348_discard_cost_variant.c`, also compile-only.

```c
TF1_SPELL_TARGETS_FIELD(spell_targets, condition_is_destroyable_monster,
                        NULL, NULL);
static const Tf1SpellCost discard_one = {TF1_SPELL_COST_DISCARD, 1u};

static int spell_conditions(Tf1EffectContext *ctx, int query) {
    return tf1_spell_check_selection(&spell_targets, ctx, query, &discard_one);
}
static int spell_cost(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    (void)previous;
    return tf1_spell_prepare_cost(ctx, &discard_one);
}
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    return tf1_spell_select_cards(&spell_targets, ctx, previous);
}
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous) {
    (void)previous;
    return tf1_spell_resolve_field_action(ctx, 0u, TF1_SPELL_FIELD_DESTROY);
}
TF1_SPELL_REGISTER(4348, "Example target and cost", spell_targets,
                   spell_conditions, spell_cost, spell_select, spell_resolve);
```

The native targetability gate and physical CardRef revalidation are mandatory
for field operations; do not bypass them by using saved positions directly.

## Example C — select from Deck / Graveyard / banished zone

Use `TF1_SPELL_TARGETS_OFFFIELD` with an existing native zone, filter and
(optional) Special Summon authorization. A valid filter is mandatory unless
`ACCEPT_ANY` is explicitly `1u`. Selecting *any* off-field card without a
predicate is opt-in, never silently inferred from NULL.

The `TF1_SPELL_TARGETS_*` macros are only a selection-topology declaration;
they are not effect-specific templates. `TF1_SPELL_REGISTER` is the one
registration API for these three supported topologies.

## Original callback topology preserved

For 4344–4350 the generated slots remain identical to the previous tested
v0.3 source: five off-field carriers need enumerators and slots 0/2/4; two
field carriers need slots 0/1/4. The backend hook, scoped JAL relocation,
vanilla fallback, registry and existing operations have not been modified.

## What is NOT yet generally supported

- complete continuous effect installation/re-evaluation/removal;
- equip relationships and stat modifiers through all relevant registries;
- generic field-wide passive policies;
- Quick-Play chain-window activation legality and correct timing policies;
- Ritual Spell material validation and summon procedure;
- additional/native secondary effect registry authoring;
- all multi-step native resumable selectors, multi-target and full exact-N;
- arbitrary damage, battle, replacement, interception, negation and
  unusual policy semantics.

The game database's Spell subtype cannot substitute for these native adapters.
Those will be added under the **same four authored function signatures**.
When an adapter is not verified, an effect that depends on it is UNSUPPORTED.

## Validation

`make host-test` executes C host regressions, source-ID validation and an
audit of the research map. `make probe` compiles with PSPDEV through Docker,
when Docker is available. PPSSPP/PSP runtime behavior remains to be retested
for this source revision. Host tests are not live-game proof.
