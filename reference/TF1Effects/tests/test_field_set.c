#include <assert.h>
#include "tf1_field_set.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls,shuffle_calls,expected_dest=14,expected_flags=2;
static uint32_t result=0x10001u;
static int stale;
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *target)
{return stale&&target->player==1?TF1_STATUS_TARGET_UNAVAILABLE:TF1_STATUS_OK;}
uint32_t tf1_host_field_set(Tf1EffectContext *ctx,uint32_t mask,unsigned dest,unsigned flags)
{assert(ctx&&mask==0x10001u&&dest==expected_dest&&flags==expected_flags);++calls;return result;}
void tf1_host_shuffle_deck(int player){assert(player==0||player==1);++shuffle_calls;}
int get_effect_controller(const Tf1EffectContext *c){assert(c);return 0;}
int tf1_host_effect_release_gate(int a,int p,int pos){assert(!a&&p>=0&&pos==0);return 1;}
int main(void)
{
 Tf1EffectContext ctx={0};Tf1FieldIdentity ids[2]={{4008,1,0,0},{4009,2,1,0}};uint32_t out=99;
 assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_DESTROY_TO_GRAVEYARD,&out)==TF1_STATUS_ENGINE_UNAVAILABLE&&out==99);
 g_tf1_duel_text_addr=0x09000000;
 assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_DESTROY_TO_GRAVEYARD,&out)==TF1_STATUS_OK&&out==0x10001);
 expected_dest=15;assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_DESTROY_AND_BANISH,&out)==TF1_STATUS_OK);
 expected_dest=11;expected_flags=0;result=1;
 assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_RETURN_TO_OWNER_HAND,&out)==TF1_STATUS_OK&&out==1);
 result=0;assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_RETURN_TO_OWNER_HAND,&out)==TF1_STATUS_TARGET_UNAVAILABLE&&out==0);
 stale=1;out=99;assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_RETURN_TO_OWNER_HAND,&out)==TF1_STATUS_TARGET_UNAVAILABLE&&out==99&&calls==4);stale=0;
 ids[1]=ids[0];assert(effect_move_monster_set(&ctx,ids,2,TF1_SET_RETURN_TO_OWNER_HAND,&out)==TF1_STATUS_INVALID_ARGUMENT&&calls==4);
 assert(effect_shuffle_deck_for_player(0)==TF1_STATUS_OK);
 assert(effect_shuffle_deck_for_player(1)==TF1_STATUS_OK&&shuffle_calls==2);
 assert(effect_shuffle_deck_for_player(2)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_move_monster_set(&ctx,ids,11,TF1_SET_RETURN_TO_OWNER_HAND,&out)==TF1_STATUS_INVALID_ARGUMENT);
 return 0;
}
