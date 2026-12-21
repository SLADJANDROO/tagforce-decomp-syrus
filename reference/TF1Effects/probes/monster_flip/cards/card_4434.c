/* Magician of Faith: existing Monster group 1 admission, custom +1000 LP.
 * No synthetic trigger, printed-type changes or secondary override. */
#include "tf1_card_program.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *ctx, int query)
{ return tf1_card_check_selection(&targets, ctx, query, NULL); }
static int resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ (void)previous; (void)effect_gain_lifepoints(ctx, 1000u); return 0; }
TF1_CARD_PROGRAM(4434, flip_gain, TF1_CARD_ORIGINAL_GROUP_4434,
    targets, conditions, NULL, NULL, resolve);
static const Tf1Effect programs[] = { flip_gain };
TF1_CARD_REGISTER_PROGRAMS(4434, "Magician of Faith: native Flip window, gain 1000 LP", programs);
