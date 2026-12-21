/* Historical custom-card example, not compiled into the live probe. */

#include "tf1_api.h"
#include "tf1_effect.h"

static int card_7000_resolve(
    Tf1EffectContext *current,
    Tf1EffectContext *previous
)
{
    Tf1Target target;

    (void)previous;
    if (get_revalidated_target(current, 0, &target) != TF1_STATUS_OK) {
        return 0;
    }
    effect_destroy(current, target);
    return 0;
}

static int card_7000_accept_candidate(
    Tf1EffectContext *context,
    int player,
    int position
)
{
    return condition_is_destroyable_monster(context, player, position);
}

static int card_7000_check_feasibility(
    Tf1EffectContext *context,
    int query_argument
)
{
    (void)query_argument;

    return condition_discard_cost_is_feasible(context, 1);
}

static int card_7000_prepare_cost(
    Tf1EffectContext *current,
    Tf1EffectContext *previous
)
{
    (void)previous;
    return cost_discard(current, 1);
}

static int card_7000_select_operands(
    Tf1EffectContext *current,
    Tf1EffectContext *previous
)
{
    return select_target(current, previous);
}

static const Tf1Effect card_7000_effects[] = {
    {
        .group = TF1_EFFECT_GROUP_PRIMARY,
        .resolve = TF1_RESOLVE(card_7000_resolve),
        .accept_candidate = TF1_ACCEPT_CANDIDATE(
            card_7000_accept_candidate
        ),
        .check_feasibility = TF1_CHECK_FEASIBILITY(
            card_7000_check_feasibility
        ),
        .prepare_cost = TF1_PREPARE_COST(card_7000_prepare_cost),
        .select_operands = TF1_SELECT_OPERANDS(
            card_7000_select_operands
        )
    }
};

TF1_DEFINE_CARD(
    7000,
    "Tribute to the Doomed",
    card_7000_effects
);
