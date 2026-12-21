#include "tf1_native_procedures.h"
#include "tf1_deck_tools.h"
#include "tf1_engine.h"
#include "tf1_registry.h"

#define SHEEP_MARKER 0x5348u
#define REDRAW_MARKER 0x5244u
static int ready(void)
{
    return g_tf1_duel_text_addr && g_tf1_duel_text_addr <= UINT32_MAX - 0x111D20u;
}
static unsigned phase(void)
{
    return *(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr + 0x10CF88u);
}
static void batch(int begin)
{
#ifdef TF1_HOST_TEST
    extern void tf1_host_procedure_batch(int);
    tf1_host_procedure_batch(begin);
#else
    ((void (*)(void))tf1_engine_address(begin ? 0xC08C4u : 0xC0A10u))();
#endif
}
int condition_can_summon_sheep_token(Tf1EffectContext *ctx)
{
    int player;
    if (!ctx || !ready()) return 0;
    player = get_effect_controller(ctx);
    if (player < 0 || player > 1) return 0;
#ifdef TF1_HOST_TEST
    extern int tf1_host_token_free_zones(int);
    extern int tf1_host_token_summon_gate(int);
    return tf1_host_token_free_zones(player) > 0 && tf1_host_token_summon_gate(player);
#else
    return ((int (*)(int))tf1_engine_address(0xE2BB0u))(player) > 0 &&
        ((int (*)(int))tf1_engine_address(0xD8574u))(player);
#endif
}
int tf1_resolve_summon_sheep_token(Tf1EffectContext *ctx)
{
    int player;
    uint32_t descriptor;
    unsigned current;
    if (!ctx || !ready() || ctx->cardref_count || ctx->operand_count) return 0;
    player = get_effect_controller(ctx);
    if (player < 0 || player > 1) return 0;
    current = phase();
    if (current == 0x80) {
        if (!condition_can_summon_sheep_token(ctx)) return 0;
        ctx->operand[4] = SHEEP_MARKER;
        batch(1);
        return 0x7F;
    }
    if (ctx->operand[4] != SHEEP_MARKER) return 0;
    if (current == 0x7F) {
        if (!condition_can_summon_sheep_token(ctx)) {
            batch(0);
            ctx->operand[4] = 0;
            return 0;
        }
        /* Same zero-initialized 4-byte descriptor as Scapegoat's producer:
         * ID bits0..12, owner bit13; native creator allocates Token identity. */
        descriptor = 5369u | ((unsigned)player << 13);
#ifdef TF1_HOST_TEST
        extern void tf1_host_create_token(int,const uint32_t *,int,int,int);
        tf1_host_create_token(player, &descriptor, 1, 1, 1);
#else
        ((void (*)(int,const uint32_t *,int,int,int))tf1_engine_address(0x219D8u))(
            player, &descriptor, 1, 1, 1);
#endif
        return 0x7E;
    }
    if (current == 0x7E) {
        batch(0);
        ctx->operand[4] = 0;
    }
    return 0;
}
static void discard(int player, int index, int opposing_cause)
{
#ifdef TF1_HOST_TEST
    extern void tf1_host_procedure_discard(int,int,int);
    tf1_host_procedure_discard(player, index, opposing_cause);
#else
    ((void (*)(int,int,int))tf1_engine_address(0xC37E8u))(player,index,opposing_cause);
#endif
}
int tf1_resolve_redraw_both_hands(Tf1EffectContext *ctx)
{
    int count[2], active, player, index, side;
    unsigned current;
    if (!ctx || !ready() || ctx->cardref_count || ctx->operand_count) return 0;
    current = phase();
    if (current == 0x80) {
        active = *(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr + 0x111C60u);
        if (active < 0 || active > 1) return 0;
        for (player = 0; player < 2; ++player) {
            count[player] = get_off_field_zone_count(player, TF1_ZONE_HAND);
            if (count[player] < 0 || count[player] > 160) return 0;
        }
        ctx->operand[0] = (uint16_t)count[0];
        ctx->operand[1] = (uint16_t)count[1];
        ctx->operand[2] = (uint16_t)active;
        ctx->operand[4] = REDRAW_MARKER;
        for (side = 0; side < 2; ++side) {
            player = active ^ side;
            for (index = count[player] - 1; index >= 0; --index)
                discard(player, index, player != get_effect_controller(ctx));
        }
        return 0x7F;
    }
    if (ctx->operand[4] != REDRAW_MARKER || ctx->operand[2] > 1 ||
        ctx->operand[0] > 160 || ctx->operand[1] > 160) return 0;
    active = ctx->operand[2];
    if (current == 0x7F) {
        batch(1);
        if (ctx->operand[active]) (void)effect_draw_for_player(active, ctx->operand[active]);
        return 0x7E;
    }
    if (current == 0x7E) {
        player = active ^ 1;
        if (ctx->operand[player]) (void)effect_draw_for_player(player, ctx->operand[player]);
        batch(0);
        return 0x7D;
    }
    if (current == 0x7D) ctx->operand[4] = 0;
    return 0;
}
static void visibility(int player, int show)
{
#ifdef TF1_HOST_TEST
    extern void tf1_host_hand_visibility(int,int);
    tf1_host_hand_visibility(player,show);
#else
    ((void (*)(int,int))tf1_engine_address(0xC0528u))(player,show);
#endif
}
int tf1_resolve_inspect_opponent_hand(Tf1EffectContext *ctx)
{
    int player,controller;
    unsigned current;
    if (!ctx || !ready()) return 0;
    player = get_effect_opponent(ctx);
    controller = get_effect_controller(ctx);
    if (player < 0 || player > 1 || controller < 0 || controller > 1) return 0;
    current = phase();
    if (current == 0x80) {
        if (get_off_field_zone_count(player,TF1_ZONE_HAND) <= 0) return 0;
        visibility(player,1);
        if (*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr + 0x10C088u + 4u*controller) == 1) {
#ifdef TF1_HOST_TEST
            extern void tf1_host_inspection_wait(unsigned);
            tf1_host_inspection_wait(30);
#else
            ((void (*)(unsigned))tf1_engine_address(0xC08B0u))(30);
#endif
        } else {
#ifdef TF1_HOST_TEST
            extern void tf1_host_inspection_ui(void);
            tf1_host_inspection_ui();
#else
            /* Vanilla81410 is a stable, pointer-free callback returning0. */
            ((void (*)(uintptr_t))tf1_engine_address(0x30EFCu))(tf1_engine_address(0x81410u));
#endif
        }
        return 0x7F;
    }
    if (current == 0x7F) visibility(player,0); /* recompute native policy */
    return 0;
}
static int delayed_policy_available(void)
{
    const Tf1CardEffectEntry *entries = g_tf1_custom_group_table[1];
    unsigned i, count = g_tf1_custom_group_count[1];
    if (count && !entries) return 0;
    for (i = 0; i < count; ++i)
        if (entries[i].card_id == 5132u) return 0;
    return 1;
}
int condition_can_banish_until_next_standby(Tf1EffectContext *ctx,int player,int position)
{
    uint16_t id;
    int kind;
    if (!ctx || !ready() || !delayed_policy_available() || player != get_effect_controller(ctx) || position < 0 || position >= 5)
        return 0;
    id = get_field_card_id(player,position);
    if (!id || get_field_face_state(player,position) != TF1_FACE_STATE_UP) return 0;
    kind = get_card_kind(id);
    if (kind < 0 || kind == 9 || !condition_is_targetable_monster(ctx,player,position)) return 0;
#ifdef TF1_HOST_TEST
    extern int tf1_host_delayed_banish_gate(int,int);
    return tf1_host_delayed_banish_gate(player,position);
#else
    return ((int (*)(int,int))tf1_engine_address(0xE858Cu))(player,position);
#endif
}
Tf1Status effect_banish_until_next_standby(Tf1EffectContext *ctx,const Tf1FieldIdentity *target)
{
    Tf1Status status;
    int original_controller;
    unsigned value;
    if (!ctx || !target || target->player > 1 || target->position >= 5 || target->serial > 511)
        return TF1_STATUS_INVALID_ARGUMENT;
    if (!ready()) return TF1_STATUS_ENGINE_UNAVAILABLE;
    status = tf1_revalidate_field_identity(target);
    if (status != TF1_STATUS_OK) return status;
    if (!condition_can_banish_until_next_standby(ctx,target->player,target->position))
        return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
    extern int tf1_host_delayed_banish(Tf1EffectContext *,int,int,unsigned);
    extern int tf1_host_original_controller(int,int,int);
    extern void tf1_host_delayed_record(int,unsigned,unsigned,unsigned);
    if (!tf1_host_delayed_banish(ctx,target->player,target->position,0x40u))
        return TF1_STATUS_TARGET_UNAVAILABLE;
    original_controller = tf1_host_original_controller(target->player,target->position,1);
#else
    if (!((int (*)(Tf1EffectContext *,int,int,unsigned))tf1_engine_address(0xCA3B8u))(
        ctx,target->player,target->position,0x40u)) return TF1_STATUS_TARGET_UNAVAILABLE;
    original_controller = ((int (*)(int,int,int))tf1_engine_address(0xE74F4u))(
        target->player,target->position,1);
#endif
    /* Native producer87D58..87D84; scheduler3F130 consumes5132, then
     * invokes vanilla5132 group1 with the physical serial as event payload. */
    value = (unsigned)original_controller + ((unsigned)target->serial << 1);
#ifdef TF1_HOST_TEST
    tf1_host_delayed_record(get_effect_controller(ctx),5132u,0x21u,value);
#else
    ((void (*)(int,unsigned,unsigned,unsigned))tf1_engine_address(0xC04ECu))(
        get_effect_controller(ctx),5132u,0x21u,value);
#endif
    return TF1_STATUS_OK;
}
