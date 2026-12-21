#include "tf1_spells.h"

static int cost_valid(const Tf1SpellCost *cost)
{
    if (cost == NULL) {
        return 1;
    }
    switch (cost->kind) {
    case TF1_SPELL_COST_NONE:
        return cost->amount == 0u;
    case TF1_SPELL_COST_DISCARD:
    case TF1_SPELL_COST_LIFEPOINTS:
    case TF1_SPELL_COST_RELEASE:
        return cost->amount > 0u;
    default:
        return 0;
    }
}

int tf1_spell_cost_is_feasible(
    const Tf1EffectContext *context, const Tf1SpellCost *cost
)
{
    if (context == NULL || !cost_valid(cost)) {
        return 0;
    }
    if (cost == NULL || cost->kind == TF1_SPELL_COST_NONE) {
        return 1;
    }
    switch (cost->kind) {
    case TF1_SPELL_COST_DISCARD:
        return condition_discard_cost_is_feasible(context, cost->amount);
    case TF1_SPELL_COST_LIFEPOINTS:
        return condition_lifepoint_cost_is_feasible(context, cost->amount);
    case TF1_SPELL_COST_RELEASE:
        return condition_release_cost_is_feasible(context, cost->amount);
    default:
        return 0;
    }
}

int tf1_spell_prepare_cost(
    Tf1EffectContext *current, const Tf1SpellCost *cost
)
{
    if (current == NULL || !cost_valid(cost)) {
        return 0;
    }
    if (cost == NULL || cost->kind == TF1_SPELL_COST_NONE) {
        return 1;
    }
    switch (cost->kind) {
    case TF1_SPELL_COST_DISCARD:
        return cost_discard(current, cost->amount);
    case TF1_SPELL_COST_LIFEPOINTS:
        return cost_pay_lifepoints(current, cost->amount);
    case TF1_SPELL_COST_RELEASE:
        return cost_release(current, cost->amount);
    default:
        return 0;
    }
}

int tf1_spell_off_field_is_feasible(
    Tf1EffectContext *context, int query_argument, const Tf1SpellCost *cost
)
{
    if (!tf1_spell_cost_is_feasible(context, cost)) {
        return 0;
    }
    /* Do not coerce the native 2 into boolean 1. It tells the engine not
     * to re-enter the unpatched vanilla CandidateEnumeratorRegistry. */
    return condition_off_field_selection_is_feasible(context, query_argument);
}

int tf1_spell_resolve_field_action(
    Tf1EffectContext *context, unsigned operand_index,
    Tf1SpellFieldAction action
)
{
    Tf1Target target;
    /* Validate before reading operands. An unknown action must never touch
     * the duel state, even if a valid target is present. */
    if (context == NULL || action < TF1_SPELL_FIELD_DESTROY
        || action > TF1_SPELL_FIELD_SEND_GRAVEYARD) {
        return 0;
    }
    if (get_revalidated_target(context, operand_index, &target)
        != TF1_STATUS_OK) {
        return 0;
    }
    switch (action) {
    case TF1_SPELL_FIELD_DESTROY:
        (void)effect_destroy(context, target);
        break;
    case TF1_SPELL_FIELD_BANISH:
        (void)effect_banish(context, target);
        break;
    case TF1_SPELL_FIELD_RETURN_HAND:
        (void)effect_return_to_hand(context, target);
        break;
    case TF1_SPELL_FIELD_RETURN_DECK_TOP:
        (void)effect_return_to_deck_top(context, target);
        break;
    case TF1_SPELL_FIELD_RETURN_DECK_BOTTOM:
        (void)effect_return_to_deck_bottom(context, target);
        break;
    case TF1_SPELL_FIELD_SEND_GRAVEYARD:
        (void)effect_send_to_graveyard(context, target);
        break;
    default:
        break;
    }
    return 0; /* TF1 slot0: synchronous effect is complete */
}
