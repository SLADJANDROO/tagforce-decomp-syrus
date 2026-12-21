/* Existing Counter Trap: pay 1000 LP, negate/destroy Trap, then gain 500 LP.
 * Probe preserves original database type and uses common four-phase primitives. */
#include "tf1_card_program.h"
#include "tf1_chain.h"
TF1_CARD_TARGETS_NONE(targets);
static const Tf1CardCost pay_lp = { TF1_SPELL_COST_LIFEPOINTS, 1000u };
static int conditions(Tf1EffectContext *ctx, int query)
{
    if (!condition_native_counter_response(ctx, query, TF1_RESPONSE_SOURCE_TRAP)) return 0;
    return tf1_card_check_selection(&targets, ctx, query, &pay_lp);
}
static int cost(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ (void)previous; return tf1_card_prepare_cost(ctx, &pay_lp); }
static int resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{
    int stage;
    if (!previous || condition_effect_is_negated(previous) || condition_effect_is_terminal(previous)) return 0;
    stage = tf1_resolve_negate_and_destroy_previous(ctx, previous);
    if (stage != 0) return stage;
    if (condition_effect_is_negated(previous)) (void)effect_gain_lifepoints(ctx, 500u);
    return 0;
}
TF1_CARD_PROGRAM(4863, counter_program, TF1_CARD_ORIGINAL_GROUP_4863,
    targets, conditions, cost, NULL, resolve);
static const Tf1Effect programs[] = { counter_program };
TF1_CARD_REGISTER_PROGRAMS(4863, "Seven Tools: pay 1000, negate Trap, gain 500", programs);
