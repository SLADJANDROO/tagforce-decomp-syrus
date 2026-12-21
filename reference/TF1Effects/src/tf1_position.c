#include "tf1_position.h"
#include "tf1_engine.h"
#define NATIVE_SET_FACEDOWN 0xC2A10u
Tf1Status effect_set_monster_facedown(Tf1EffectContext *context,
    const Tf1FieldIdentity *target)
{
    typedef void (*SetFacedown)(Tf1EffectContext *, int, int);
    Tf1Status status;
    SetFacedown operation;
    if (!context || !target || target->player > 1
        || target->position >= TF1_FIELD_MONSTER_POSITION_COUNT)
        return TF1_STATUS_INVALID_ARGUMENT;
    if (!g_tf1_duel_text_addr || g_tf1_duel_text_addr > UINT32_MAX - NATIVE_SET_FACEDOWN)
        return TF1_STATUS_ENGINE_UNAVAILABLE;
    status = tf1_revalidate_field_identity(target);
    if (status != TF1_STATUS_OK) return status;
    if (get_card_kind(target->card_id) < 0 || get_card_kind(target->card_id) == 9)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    if (get_field_face_state(target->player, target->position) != TF1_FACE_STATE_UP)
        return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
    { extern void tf1_host_set_facedown(Tf1EffectContext *, int, int); operation = tf1_host_set_facedown; }
#else
    operation = (SetFacedown)tf1_engine_address(NATIVE_SET_FACEDOWN);
#endif
    operation(context, target->player, target->position);
    return TF1_STATUS_OK;
}

int condition_can_set_monster_facedown(Tf1EffectContext *ctx,int player,int position)
{
    Tf1FieldIdentity target;
    int kind;
    if (!ctx || position<0 || position>=TF1_FIELD_MONSTER_POSITION_COUNT
        || tf1_capture_field_identity(player,position,&target)!=TF1_STATUS_OK) return 0;
    kind=get_card_kind(target.card_id);
    return kind>=0 && kind!=9 && get_field_face_state(player,position)==TF1_FACE_STATE_UP;
}
Tf1Status effect_reveal_monster(Tf1EffectContext *ctx,const Tf1FieldIdentity *target)
{
    typedef void (*Reveal)(Tf1EffectContext *,int,int,int);
    Reveal reveal;
    Tf1Status status;
    if(!ctx || !target || target->player>1 || target->position>=5)
        return TF1_STATUS_INVALID_ARGUMENT;
    if(!g_tf1_duel_text_addr || g_tf1_duel_text_addr>UINT32_MAX-0xC2038u)
        return TF1_STATUS_ENGINE_UNAVAILABLE;
    status=tf1_revalidate_field_identity(target);
    if(status!=TF1_STATUS_OK)return status;
    if(get_field_face_state(target->player,target->position)!=TF1_FACE_STATE_DOWN)
        return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
    {extern void tf1_host_reveal_monster(Tf1EffectContext *,int,int,int);reveal=tf1_host_reveal_monster;}
#else
    reveal=(Reveal)tf1_engine_address(0xC2038u);
#endif
    reveal(ctx,target->player,target->position,1);
    return TF1_STATUS_OK;
}

Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *ctx,const Tf1FieldIdentity *target,int attack)
{
 typedef void (*Position)(Tf1EffectContext *,int,int,int,int);
 Position operation;Tf1Status status;
 if(!ctx||!target||target->player>1||target->position>=5||(attack!=0&&attack!=1))return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0xC24E4u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
 if(get_field_face_state(target->player,target->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_battle_position(Tf1EffectContext *,int,int,int,int);operation=tf1_host_battle_position;}
#else
 operation=(Position)tf1_engine_address(0xC24E4u);
#endif
 /* CMD34 toggles battle state; a3 is the face-XOR mask, not faceUp.
  * Field+6: Defense1/Attack0. Preserve face with mask0. */
 {
 int defense;
#ifdef TF1_HOST_TEST
 extern int tf1_host_battle_state(int,int);defense=tf1_host_battle_state(target->player,target->position);
#else
 uintptr_t entry=tf1_engine_address(0x10E4ECu)+(unsigned)target->player*0xFACu+0x30u+(unsigned)target->position*0x14u;
 defense=*(const volatile uint16_t *)(entry+6u)!=0;
#endif
 if(defense==!attack)return TF1_STATUS_OK;
 }
 operation(ctx,target->player,target->position,0,1);return TF1_STATUS_OK;
}

int get_monster_battle_state(int player,int position)
{
 #ifndef TF1_HOST_TEST
 uintptr_t entry;
 #endif
 if(player<0||player>1||position<0||position>=5||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x110000u)return -1;
#ifdef TF1_HOST_TEST
 {extern int tf1_host_battle_state(int,int);return tf1_host_battle_state(player,position);}
#else
 entry=tf1_engine_address(0x10E4ECu)+(unsigned)player*0xFACu+0x30u+(unsigned)position*0x14u;
 return *(const volatile uint16_t *)(entry+6u)!=0;
#endif
}
