#include "tf1_player_rules.h"
#include "tf1_engine.h"

static Tf1Status validate(Tf1EffectContext *ctx, int player)
{
    if (!ctx || player < 0 || player > 1) return TF1_STATUS_INVALID_ARGUMENT;
    if (!g_tf1_duel_text_addr || g_tf1_duel_text_addr > UINT32_MAX - 0x111C80u)
        return TF1_STATUS_ENGINE_UNAVAILABLE;
    return TF1_STATUS_OK;
}
static Tf1Status set_native_flag(Tf1EffectContext *ctx, int player, unsigned flag)
{
    Tf1Status status = validate(ctx, player);
    if (status != TF1_STATUS_OK) return status;
#ifdef TF1_HOST_TEST
    extern void tf1_host_player_flag(int,unsigned,int);
    tf1_host_player_flag(player, flag, 1);
#else
    ((void (*)(int,unsigned,int))tf1_engine_address(0xC0AF4u))(player, flag, 1);
#endif
    return TF1_STATUS_OK;
}
Tf1Status effect_protect_player_in_battle_until_end_turn(Tf1EffectContext *ctx,int player)
{
    return set_native_flag(ctx, player, 0x17u);
}
Tf1Status effect_skip_next_normal_draw(Tf1EffectContext *ctx,int player)
{
    return set_native_flag(ctx, player, 0);
}
Tf1Status effect_grant_player_piercing_until_end_turn(Tf1EffectContext *ctx,int player)
{
    Tf1Status status = validate(ctx, player);
    if (status != TF1_STATUS_OK) return status;
    /* Consumer43188/DADC0 recognizes policy5618 at player position11. */
#ifdef TF1_HOST_TEST
    extern void tf1_host_player_record(int,unsigned,unsigned,unsigned);
    tf1_host_player_record(player, 5618u, 1u, 0);
#else
    ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0xC04ECu))(
        player, 5618u, 1u, 0);
#endif
    return TF1_STATUS_OK;
}
