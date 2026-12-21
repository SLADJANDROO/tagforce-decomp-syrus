#define TF1_HOST_TEST_REAL_EXTENDED_MASS
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include "tf1_extended_tools.h"
#include "tf1_dynamic_cards.h"
static Tf1NewCard custom={.card_id=6831,.properties={.kind=1}};
const Tf1NewCard *tf1_dynamic_find(uint16_t id){return id==6831?&custom:NULL;}
static Tf1FieldIdentity field[2][11];
static unsigned batches,last_mask,last_destroy;
uint16_t get_field_card_id_in_any_zone(int p,int pos){assert(p>=0&&p<2&&pos>=0&&pos<11);return field[p][pos].card_id;}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *out){
 unsigned p=c->source_event&1u,pos=(c->source_event>>1)&31u;
 if(pos>=11||field[p][pos].card_id!=c->card_id||field[p][pos].serial!=((c->runtime_flags>>6)&511u))return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=field[p][pos];return TF1_STATUS_OK;
}
void tf1_host_extended_batch(Tf1EffectContext *c,unsigned mask,int destroy){assert(c==&ctx);++batches;last_mask=mask;last_destroy=(unsigned)destroy;}
static void put(unsigned p,unsigned pos,unsigned id,unsigned serial){field[p][pos]=(Tf1FieldIdentity){(uint16_t)id,(uint16_t)serial,(uint8_t)p,(uint8_t)pos};}
static void begin_mass(unsigned id,unsigned p,unsigned source_pos,const char *body,const char *condition){
 char script[1024];const Tf1LuaNativeProgram *plan;const Tf1CardEffectEntry *row;
 snprintf(script,sizeof(script),"local saved;return effect{card_id=%u,%sresolve=function(ctx)%s end}",id,condition?condition:"",body);
 assert(tf1_lua_start()==0);save(script);assert(tf1_lua_load_card((uint16_t)id,"build/5g81_script.lua")==1);
 plan=tf1_lua_native_program_find((uint16_t)id);assert(plan&&plan->runtime_mode&&!plan->dynamic_target&&!plan->off_field_zone);
 assert(tf1_registry_bind(0x09000000)==TF1_REGISTRY_OK);row=&g_tf1_custom_group_table[plan->group][0];
 assert(row->slot0==(uint32_t)(uintptr_t)tf1_lua_native_resolve&&!row->slot1&&!row->slot3&&!row->slot4);
 tf1_lua_duel_begin(0x09000000);active=1;assert(!pthread_create(&worker_thread,NULL,worker,NULL));
 memset(&ctx,0,sizeof(ctx));ctx.card_id=(uint16_t)id;ctx.source_event=(uint16_t)(p|(source_pos<<1)|(plan->group<<12));ctx.runtime_flags=91u<<6;
 memset(field,0,sizeof(field));g_tf1_duel_text_addr=0x09000000;
 if(source_pos<11)put(p,source_pos,id,91);
}
int main(void){
 unsigned p,op,card,before;int lp_before;
 const char *methods[]={"return_all_spells_traps_to_hand","destroy_all_spells_traps"};
 for(card=0;card<2;++card)for(p=0;p<2;++p)for(op=0;op<2;++op){
  char body[160];unsigned expected=(1u<<5)|(1u<<10)|(1u<<21)|(1u<<26);
  snprintf(body,sizeof(body),"ctx:%s();ctx:gain_lp(77)",methods[op]);
  begin_mass(card?6831:4348,p,card?0:5,body,NULL);
  put(0,5,4348,card||p?18:91);put(0,10,5000,30);put(1,5,4348,!card&&p?91:19);put(1,10,5001,31);
  put(0,1,6312,12);put(1,4,6312,13); /* Monsters never enter mask. */
  if(!card)expected&=~(1u<<(5+16*p));
  before=batches;lp_before=lp[p];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before+1&&last_mask==expected&&last_destroy==op&&lp[p]==lp_before+77);end();
 }
 /* Missing original source: its replacement is a different physical instance. */
 begin_mass(4348,0,5,"ctx:destroy_all_spells_traps()",NULL);put(0,5,4348,92);before=batches;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before+1&&last_mask==(1u<<5));end();
 for(op=0;op<2;++op){
  char body[160];snprintf(body,sizeof(body),"ctx:%s();ctx:gain_lp(77)",methods[op]);
  begin_mass(4348,0,5,body,NULL);before=batches;lp_before=lp[0];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before&&lp[0]==lp_before);end(); /* only source */
  begin_mass(4348,0,5,body,NULL);put(1,6,5183,33);g_tf1_duel_text_addr=0;before=batches;lp_before=lp[0];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before&&lp[0]==lp_before);end();
  snprintf(body,sizeof(body),"ctx:gain_lp(77);ctx:%s('opponent')",methods[op]);
  begin_mass(4348,0,5,body,NULL);put(1,6,5183,33);before=batches;lp_before=lp[0];
  assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before&&lp[0]==lp_before);end();
 }
 begin_mass(4348,0,5,"ctx:return_all_spells_traps_to_hand();ctx:destroy_all_spells_traps()",NULL);put(1,6,5183,33);before=batches;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before+2);end(); /* explicit two native policies */
 begin_mass(4348,0,5,"ctx:gain_lp(77)","condition=function(ctx)ctx:destroy_all_spells_traps();return true end,");before=batches;
 assert(tf1_lua_native_check_cost(&ctx,0)==0&&batches==before);end();
 begin_mass(4348,0,5,"for i=1,9 do ctx:destroy_all_spells_traps() end",NULL);put(1,6,5183,33);before=batches;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before);end(); /* over-budget reply is never dispatched */
 begin_mass(4348,0,5,"saved=ctx.destroy_all_spells_traps","condition=function(ctx)if saved then saved(ctx)end;return true end,");before=batches;
 assert(tf1_lua_native_resolve(&ctx,NULL)==0&&batches==before);
 assert(tf1_lua_native_check_cost(&ctx,0)==0&&batches==before);end(); /* saved method cannot run during CHECK */
 remove("build/5g81_script.lua");puts("PASS mass Spell/Trap Lua+real SDK:both policies,G0/G3,both owners,S/T+Field/source exclusion,same-ID replacement,Monster exclusion,empty/engine/arity/phase failures,following LP and consecutive operations;native batch controlled");return 0;
}
