#define TF1_HOST_TEST_COUNTED_SELECTED_REVEAL
#define TF1_HOST_OFFFIELD_LIBRARY
#include "test_lua_offfield_selection.c"
static unsigned reveals,last_identity;
Tf1Status effect_reveal_selected_off_field(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone){
 Tf1OffFieldCard t;assert(c==&ctx&&!i);
 assert(get_selected_off_field_card_in_zone(c,i,zone,&t)==TF1_STATUS_OK);
 assert(t.player==(unsigned)get_effect_controller(c));
 if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
 ++reveals;last_identity=t.identity;return TF1_STATUS_OK;
}
int main(void){
 static const unsigned zones[]={TF1_ZONE_HAND,TF1_ZONE_GRAVEYARD,TF1_ZONE_DECK,TF1_ZONE_BANISHED};
 unsigned card,p,z,n,before;int lp_before;
 image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
 for(card=0;card<2;++card)for(p=0;p<2;++p)for(z=0;z<4;++z){
  begin(card?6831:4348,zones[z],p,"assert(ctx.targets[1]==nil);ctx:reveal_selected();ctx:gain_lp(77)",NULL);
  select_one();live_index=0;before=reveals;lp_before=lp[p];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before+1&&lp[p]==lp_before+77&&last_identity==live_serial);finish();
 }
 for(n=0;n<6;++n){
  begin(4348,TF1_ZONE_HAND,0,"ctx:reveal_selected();ctx:gain_lp(77)",NULL);select_one();before=reveals;lp_before=lp[0];
  if(n==0)++live_serial;
  if(n==1)live_player=1;
  if(n==2)live_zone=TF1_ZONE_DECK;
  if(n==3)ctx.cardref_count=0;
  if(n==4)ctx.operand_count=2;
  if(n==5)reject_move=1;
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before&&lp[0]==lp_before);finish();
 }
 begin_kind(4348,TF1_ZONE_GRAVEYARD,1,"ctx:reveal_selected()",NULL,"trap");available=4;live_card_id=5183;select_one();before=reveals;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before+1);finish();
 begin(4348,TF1_ZONE_HAND,0,"ctx:gain_lp(77);ctx:reveal_selected({index=1})",NULL);select_one();before=reveals;lp_before=lp[0];
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before&&lp[0]==lp_before);finish();
 /* Same printed ID, next physical copy; no global last-revealed identity. */
 for(p=0;p<2;++p){
  begin(4348,TF1_ZONE_DECK,p,"ctx:reveal_selected();ctx:reveal_selected()",NULL);select_one();before=reveals;
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before+2&&last_identity==live_serial);
  if(!p){++live_serial;ctx.operand[0]=(uint16_t)((live_serial<<5)|(TF1_ZONE_DECK<<1));
   assert(tf1_lua_native_resolve(&ctx,NULL)==0&&reveals==before+4&&last_identity==live_serial);
  }finish();
 }
 begin(4348,TF1_ZONE_HAND,0,"ctx:gain_lp(77)","condition=function(ctx)ctx:reveal_selected();return true end,");
 before=reveals;lp_before=lp[0];assert(tf1_lua_native_offfield_check(&ctx,0)==0&&reveals==before&&lp[0]==lp_before);finish();
 reject("{zone='hand',player='opponent',count=1}","resolve=function(ctx)ctx:reveal_selected()end");
 remove("build/5g81_script.lua");munmap(image,0x120000);
 puts("PASS reveal_selected:16 G0/G3/player/zone cases,physical reindex,wrong key/zone/owner/count/ref/arity,SDK failure and following-LP stop,filters,consecutive copies/replies;host-only");return 0;
}
