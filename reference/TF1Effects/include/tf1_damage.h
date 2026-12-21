#ifndef TF1_DAMAGE_H
#define TF1_DAMAGE_H
#include "tf1_api.h"
/* Native effect-damage router, retaining prevention/redirection rules and
 * source attribution. Uses the actual native context, including proxy state;
 * a fabricated/copied 24-byte context is not a substitute. Amount 1..65535.
 * OK means dispatch, not damage applied. Not LP cost or battle damage. */
Tf1Status effect_deal_damage(Tf1EffectContext *context, int player, unsigned amount);
#endif
