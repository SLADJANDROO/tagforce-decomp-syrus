#include "tf1_damage.h"
#include "tf1_engine.h"

Tf1Status effect_deal_damage(Tf1EffectContext *context, int player, unsigned amount)
{
    typedef int (*DamageRouter)(Tf1EffectContext *, int, unsigned);
    DamageRouter damage;
    if (!context || player < 0 || player > 1 || !amount || amount > 65535u)
        return TF1_STATUS_INVALID_ARGUMENT;
    if (!g_tf1_duel_text_addr || g_tf1_duel_text_addr > UINT32_MAX - TF1_DUEL_DAMAGE_INTERCEPTION_ROUTER_OFFSET)
        return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
    {
        extern int tf1_host_effect_damage(Tf1EffectContext *, int, unsigned);
        damage = tf1_host_effect_damage;
    }
#else
    damage = (DamageRouter)tf1_engine_address(TF1_DUEL_DAMAGE_INTERCEPTION_ROUTER_OFFSET);
#endif
    (void)damage(context, player, amount);
    return TF1_STATUS_OK;
}
