/* Integration carrier: native effect damage followed by own LP recovery.
 * Synchronous dispatch composition, not a resumable native sequence. */
#include "tf1_card_program.h"
#include "tf1_damage.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *ctx, int query)
{ return tf1_card_check_selection(&targets, ctx, query, NULL); }
static int resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{
    (void)previous;
    /* Keep the actual callback context for native proxy/source metadata.
     * Dispatch success does not imply damage survived native prevention. */
    if (effect_deal_damage(ctx, get_effect_opponent(ctx), 700u) == TF1_STATUS_OK)
        (void)effect_gain_lifepoints(ctx, 300u);
    return 0;
}
TF1_CARD_PROGRAM(4348, damage_recover, TF1_CARD_ORIGINAL_GROUP_4348,
    targets, conditions, NULL, NULL, resolve);
static const Tf1Effect programs[] = { damage_recover };
TF1_CARD_REGISTER_PROGRAMS(4348, "Dian Keto: deal 700 to opponent, recover 300", programs);
