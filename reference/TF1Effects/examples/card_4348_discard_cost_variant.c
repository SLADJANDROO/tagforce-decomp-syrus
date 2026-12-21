/* Compile-only example, not linked into the PRX:
 * modify the EXISTING Spell 4348 with one discard cost and field destruction.
 */
#include "tf1_spell_program.h"

TF1_SPELL_TARGETS_FIELD(spell_targets, condition_is_destroyable_monster, NULL, NULL);
static const Tf1SpellCost discard_one = { TF1_SPELL_COST_DISCARD, 1u };

/* 1. CONDITIONS */
static int spell_conditions(Tf1EffectContext *ctx, int query)
{
    return tf1_spell_check_selection(&spell_targets, ctx, query, &discard_one);
}

/* 2. COST */
static int spell_cost(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    return tf1_spell_prepare_cost(ctx, &discard_one);
}

/* 3. SELECTION */
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    return tf1_spell_select_cards(&spell_targets, ctx, prev);
}

/* 4. RESOLUTION */
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    return tf1_spell_resolve_field_action(ctx, 0u, TF1_SPELL_FIELD_DESTROY);
}

TF1_SPELL_REGISTER(
    4348, "Example override: discard 1 to destroy a monster",
    spell_targets, spell_conditions, spell_cost, spell_select, spell_resolve
);
