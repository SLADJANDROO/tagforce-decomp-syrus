/* 5G.2: existing Spell 4348, registered only when worker compiled effect.lua.
 * Native slot0 uses a read-only scalar plan, never calls Lua during the duel.
 * The original card source under src/cards/ is intentionally untouched. */
#ifndef TF1_LUA_MINIMAL_TEST
#error "Only build this card through LUA_MINIMAL_TEST=1 and CARD_DIR=src/cards_lua"
#endif
#include "tf1_card_program.h"
#include "tf1_lua_engine.h"
#include "tf1_api.h"
#include "tf1_5g2_diag.h"

TF1_CARD_TARGETS_NONE(dian_keto_targets);
static int dian_keto_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{
    unsigned lp_amount;
    (void)previous;
    ++g_tf1_diag_5g2_resolve;
    if (ctx == NULL || ctx->card_id != 4348u) {
        ++g_tf1_diag_5g2_bad_context;
        return 0;
    }
    lp_amount = tf1_lua_minimal_lp_amount();
    if (lp_amount) {
        g_tf1_diag_5g2_lp_rc = (int32_t)effect_gain_lifepoints(ctx, lp_amount);
    }
    return 0; /* native scheduler: resolution complete */
}
TF1_CARD_PROGRAM(4348, lua_dian_keto, TF1_CARD_ORIGINAL_GROUP_4348,
    dian_keto_targets, NULL, NULL, NULL, dian_keto_resolve);
static const Tf1Effect programs[] = { lua_dian_keto };
TF1_CARD_REGISTER_PROGRAMS(4348, "Dian Keto: Lua gain_lp(amount)", programs);
