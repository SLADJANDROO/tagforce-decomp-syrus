#include <assert.h>
#include "tf1_position.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls;
static Tf1Status valid=TF1_STATUS_OK;
static Tf1FaceState face=TF1_FACE_STATE_UP;
static Tf1EffectContext *expected;
static int kind=1;
static unsigned reveals;
int get_card_kind(uint16_t id){assert(id==4008);return kind;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{*out=(Tf1FieldIdentity){4008,511,p,pos};return valid;}
void tf1_host_reveal_monster(Tf1EffectContext *ctx,int p,int pos,int mode)
{assert(ctx==expected && p==1 && pos==4 && mode==1);++reveals;}

Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *target)
{assert(target); return valid;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p==1 && pos==4);return face;}
void tf1_host_set_facedown(Tf1EffectContext *ctx,int p,int pos)
{assert(ctx==expected && p==1 && pos==4);++calls;}
static int battle_defense=1;
static unsigned position_calls;
int tf1_host_battle_state(int p,int pos){assert(p==1&&pos==4);return battle_defense;}
void tf1_host_battle_position(Tf1EffectContext *ctx,int p,int pos,int face,int attack)
{assert(ctx==expected&&p==1&&pos==4&&face==0&&attack==1);++position_calls;}
int main(void)
{
 Tf1EffectContext ctx={0}; Tf1FieldIdentity target={4008,511,1,4}; expected=&ctx;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_ENGINE_UNAVAILABLE);
 g_tf1_duel_text_addr=0x09000000;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_OK && calls==1);
 assert(effect_set_faceup_battle_position(&ctx,&target,1)==TF1_STATUS_OK);
 assert(effect_set_faceup_battle_position(&ctx,&target,0)==TF1_STATUS_OK);
 assert(position_calls==1); /* Defense->Attack, existing Defense no-op. */
 battle_defense=0;
 assert(effect_set_faceup_battle_position(&ctx,&target,1)==TF1_STATUS_OK && position_calls==1);
 assert(effect_set_faceup_battle_position(&ctx,&target,0)==TF1_STATUS_OK && position_calls==2);
 assert(effect_set_faceup_battle_position(&ctx,&target,2)==TF1_STATUS_INVALID_ARGUMENT);
 assert(condition_can_set_monster_facedown(&ctx,1,4));
 kind=9;assert(!condition_can_set_monster_facedown(&ctx,1,4));
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_TARGET_UNAVAILABLE && calls==1);
 kind=-1;assert(!condition_can_set_monster_facedown(&ctx,1,4));kind=1;
 face=TF1_FACE_STATE_DOWN;
 assert(effect_reveal_monster(&ctx,&target)==TF1_STATUS_OK && reveals==1);
 face=TF1_FACE_STATE_UP;
 assert(effect_reveal_monster(&ctx,&target)==TF1_STATUS_TARGET_UNAVAILABLE && reveals==1);
 valid=TF1_STATUS_TARGET_UNAVAILABLE;
 assert(effect_set_monster_facedown(&ctx,&target)==valid && calls==1);
 valid=TF1_STATUS_OK; face=TF1_FACE_STATE_DOWN;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_TARGET_UNAVAILABLE);
 face=TF1_FACE_STATE_UNKNOWN;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(effect_set_monster_facedown(0,&target)==TF1_STATUS_INVALID_ARGUMENT);
 target.position=5; assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_INVALID_ARGUMENT);
 target.position=4; target.player=2;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_INVALID_ARGUMENT);
 target.player=1; g_tf1_duel_text_addr=UINT32_MAX;
 assert(effect_set_monster_facedown(&ctx,&target)==TF1_STATUS_ENGINE_UNAVAILABLE && calls==1);
 return 0;
}
