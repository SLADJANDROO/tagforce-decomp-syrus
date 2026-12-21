/* Existing Dian Keto 4348: +500 ATK/DEF while face-up (ONLYFACE probe), live probe. */
#include "tf1_card_program.h"
#include "tf1_stats.h"
#include <pspkernel.h>
TF1_CARD_TARGETS_FIELD_STATE(spell_targets, condition_is_targetable_monster, NULL, NULL, TF1_FIELD_FACE_UP);
static int spell_conditions(Tf1EffectContext *ctx, int query)
{ return tf1_card_check_selection(&spell_targets, ctx, query, NULL); }
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ return tf1_card_select_cards(&spell_targets, ctx, prev); }
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    Tf1Target target = {0};
    Tf1FieldIdentity identity;
    Tf1Status status;
    static unsigned sequence;
    (void)prev;
    ++sequence;
    status = get_revalidated_target(ctx, 0u, &target);
    sceKernelPrintf("[TF1M] onlyface resolve=%u ctx=%08X target_status=%d player=%u pos=%u refs=%u operands=%u\n",
        sequence, (unsigned)(uintptr_t)ctx, (int)status, (unsigned)target.player,
        (unsigned)target.position, (unsigned)ctx->cardref_count, (unsigned)ctx->operand_count);
    if (status != TF1_STATUS_OK) return 0;
    status = tf1_capture_field_identity(target.player, target.position, &identity);
    if (status != TF1_STATUS_OK) {
        sceKernelPrintf("[TF1M] onlyface identity_status=%d\n", (int)status);
        return 0;
    }
    status = effect_modify_stats_while_face_up(ctx, &identity, TF1_STAT_BOTH, 500);
    sceKernelPrintf("[TF1M] onlyface apply=%u card=%u serial=%u status=%d\n",
        sequence, (unsigned)identity.card_id, (unsigned)identity.serial, (int)status);
    return 0;
}
TF1_CARD_PROGRAM(4348, stat_boost, TF1_CARD_ORIGINAL_GROUP_4348,
    spell_targets, spell_conditions, NULL, spell_select, spell_resolve);
static const Tf1Effect programs[] = { stat_boost };
TF1_CARD_REGISTER_PROGRAMS(4348, "Dian Keto: +500 ATK/DEF while face-up (ONLYFACE probe)", programs);
