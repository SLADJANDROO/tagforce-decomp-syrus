#define TF1_HOST_TEST_COUNTED_SELECTED_FACEUP_SUMMON
#define TF1_HOST_TEST_COUNTED_SELECTED_SUMMON
#define TF1_HOST_OFFFIELD_LIBRARY
#include "test_lua_offfield_selection.c"
static unsigned summons,last_identity;
Tf1Status effect_special_summon_selected(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone,Tf1SpecialSummonAuthorization authorization){
 assert(authorization==TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
 Tf1OffFieldCard t;assert(c==&ctx&&!i);
 assert(get_selected_off_field_card_in_zone(c,i,zone,&t)==TF1_STATUS_OK);
 assert(t.player==(unsigned)get_effect_controller(c));
 if(reject_move||!condition_card_is_monster(t.card_id))return TF1_STATUS_TARGET_UNAVAILABLE;
 ++summons;last_identity=t.identity;return TF1_STATUS_OK;
}
static unsigned facedown_calls;
Tf1Status effect_special_summon_selected_facedown(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone){
 ++facedown_calls;return effect_special_summon_selected(c,i,zone,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
}
int main(void){
 static const unsigned zones[]={TF1_ZONE_HAND,TF1_ZONE_GRAVEYARD,TF1_ZONE_DECK,TF1_ZONE_BANISHED};
 unsigned card,p,z,n,before;int lp_before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 for(card=0;card<2;++card)for(p=0;p<2;++p)for(z=0;z<4;++z){
  begin_kind(card?6831:4348,zones[z],p,"assert(ctx.targets[1]==nil);ctx:special_summon_selected();ctx:gain_lp(77)",NULL,zones[z]==TF1_ZONE_BANISHED?NULL:"monster");
  select_one();live_index=0;before=summons;lp_before=lp[p];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before+1&&lp[p]==lp_before+77&&last_identity==live_serial);finish();
 }
 for(n=0;n<8;++n){
  begin(4348,TF1_ZONE_HAND,0,"ctx:special_summon_selected();ctx:gain_lp(77)",NULL);select_one();before=summons;lp_before=lp[0];
  if(n==0)++live_serial;
  if(n==1)live_player=1;
  if(n==2)live_zone=TF1_ZONE_DECK;
  if(n==3)ctx.cardref_count=0;
  if(n==4)ctx.operand_count=2;
  if(n==5)reject_move=1;
  if(n==6)live_card_id=4348;
  if(n==7)live_card_id=5183;
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before&&lp[0]==lp_before);finish();
 }
 begin(4348,TF1_ZONE_HAND,0,"ctx:gain_lp(77);ctx:special_summon_selected({index=1})",NULL);select_one();before=summons;lp_before=lp[0];
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before&&lp[0]==lp_before);finish();
 begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:special_summon_selected();ctx:special_summon_selected();ctx:gain_lp(77)",NULL);select_one();before=summons;lp_before=lp[0];
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before&&lp[0]==lp_before);finish();
 begin(4348,TF1_ZONE_DECK,0,"ctx:special_summon_selected()",NULL);select_one();before=summons;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before+1&&last_identity==30);
 ++live_serial;ctx.operand[0]=(uint16_t)((live_serial<<5)|(TF1_ZONE_DECK<<1));
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before+2&&last_identity==31);finish();
 begin(4348,TF1_ZONE_HAND,0,"ctx:gain_lp(77)","condition=function(ctx)ctx:special_summon_selected();return true end,");before=summons;
 assert(tf1_lua_native_offfield_check(&ctx,0)==0&&summons==before);finish();
 for(n=0;n<2;++n){
  begin(4348,TF1_ZONE_HAND,0,n?"ctx:special_summon_selected_facedown();ctx:special_summon_selected()":"ctx:special_summon_selected();ctx:special_summon_selected_facedown()",NULL);
  select_one();before=summons;z=facedown_calls;
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before&&facedown_calls==z);finish();
 }
 begin(4348,TF1_ZONE_HAND,0,"ctx:special_summon_selected('ignore')",NULL);select_one();before=summons;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&summons==before);finish();
 reject("{zone='deck',player='opponent',count=1}","resolve=function(ctx)ctx:special_summon_selected()end");
 assert(tf1_lua_native_resolve(NULL,NULL)==0);remove("build/5g81_script.lua");munmap(image,0x120000);
 puts("PASS Lua selected Special-faceup native-position request:16 G0/G3/player/zone cases,monster/filter checks,reindex,wrong key/owner/zone/ref/count/arity/phase,SDK rejection,duplicate reply,consecutive physical copies;host-only");return 0;
}
