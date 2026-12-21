#include <assert.h>
#include "tf1_damage.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls, received_amount;
static int received_player;
static Tf1EffectContext *received_context;
int tf1_host_effect_damage(Tf1EffectContext *ctx, int player, unsigned amount)
{ ++calls; received_context = ctx; received_player = player; received_amount = amount; return player; }
int main(void)
{
    Tf1EffectContext ctx = {0};
    assert(effect_deal_damage(&ctx, 1, 500) == TF1_STATUS_ENGINE_UNAVAILABLE);
    g_tf1_duel_text_addr = 0x09000000u;
    assert(effect_deal_damage(&ctx, 1, 500) == TF1_STATUS_OK);
    assert(calls == 1 && received_context == &ctx && received_player == 1 && received_amount == 500);
    assert(effect_deal_damage(&ctx, 0, 65535) == TF1_STATUS_OK);
    assert(calls == 2 && received_player == 0 && received_amount == 65535);
    assert(effect_deal_damage(NULL, 0, 100) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_deal_damage(&ctx, -1, 100) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_deal_damage(&ctx, 2, 100) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_deal_damage(&ctx, 0, 0) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_deal_damage(&ctx, 0, 65536) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_deal_damage(&ctx, 0, UINT32_MAX) == TF1_STATUS_INVALID_ARGUMENT);
    g_tf1_duel_text_addr = UINT32_MAX - 1u;
    assert(effect_deal_damage(&ctx, 0, 100) == TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(calls == 2);
    return 0;
}
