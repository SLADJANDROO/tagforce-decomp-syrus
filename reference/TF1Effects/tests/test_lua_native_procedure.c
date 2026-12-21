#define TF1_HOST_TEST_COUNTED_NATIVE_PROCEDURE
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include "tf1_dynamic_cards.h"
#include "constants.h"
static Tf1NewCard manual_card={.card_id=6831,.properties={.kind=1}};
const Tf1NewCard *tf1_dynamic_find(uint16_t id){return id==6831?&manual_card:NULL;}
static unsigned delegated;
static int native_result;
static Tf1EffectContext prior;
int tf1_host_native_phased_resolve(uint32_t offset,Tf1EffectContext *c,Tf1EffectContext *previous){
 assert(offset==TF1_DUEL_SHUFFLE_ALL_BANISHED_RESOLVE_OFFSET && c==&ctx && previous==&prior);
 ++delegated;return native_result;
}
static void bad(const char *resolve,const char *extra){
 char script[1024];snprintf(script,sizeof(script),"return effect{card_id=4348,resolve=%s,%s}",resolve,extra?extra:"");
 assert(tf1_lua_start()==0);save(script);
 assert(tf1_lua_load_card(4348,"build/5g81_script.lua")==-7);
 assert(!tf1_lua_native_program_count());tf1_lua_stop();
}
int main(void){
 unsigned id,j,before;const int phases[]={0x7F,0x7E,0x7D,0};
 for(id=0;id<2;++id){
  char script[256];unsigned card=id?6831:4348;
  const Tf1LuaNativeProgram *p;const Tf1CardEffectEntry *row;
  assert(tf1_lua_start()==0);
  snprintf(script,sizeof(script),"return effect{card_id=%u,resolve={native='shuffle_all_banished'}}",card);save(script);
  assert(tf1_lua_load_card((uint16_t)card,"build/5g81_script.lua")==1);
  p=tf1_lua_native_program_find((uint16_t)card);
  assert(p && p->native_procedure==1 && p->group==(id?3:0) && !p->runtime_mode && !p->count);
  assert(tf1_registry_bind(0x09000000u)==TF1_REGISTRY_OK);
  assert(g_tf1_custom_group_count[p->group]==1);row=&g_tf1_custom_group_table[p->group][0];
  assert(row->slot0==(uint32_t)(uintptr_t)tf1_lua_native_resolve);
  assert(!row->slot1 && !row->slot2 && !row->slot3 && !row->slot4);
  memset(&ctx,0,sizeof(ctx));ctx.card_id=(uint16_t)card;ctx.source_event=(uint16_t)(p->group<<12);
  for(j=0;j<4;++j){native_result=phases[j];assert(tf1_lua_native_resolve(&ctx,&prior)==phases[j]);}
  before=delegated;ctx.cardref_count=ctx.operand_count=1;
  assert(tf1_lua_native_resolve(&ctx,&prior)==0 && delegated==before);
  ctx.cardref_count=ctx.operand_count=0;ctx.card_id=0;
  assert(tf1_lua_native_resolve(&ctx,&prior)==0 && delegated==before);
  assert(tf1_lua_native_resolve(NULL,&prior)==0 && delegated==before);
  tf1_lua_stop();
 }
 bad("{native='unknown'}",NULL);
 bad("{native='shuffle_all_banished',gain_lp(5)}",NULL);
 bad("{native='shuffle_all_banished',player='self'}",NULL);
 bad("{native='shuffle_all_banished'}","target={zone='hand',player='self',count=1}");
 bad("{native='shuffle_all_banished'}","cost={pay_lp(5)}");
 bad("{native='shuffle_all_banished'}","condition=function(ctx)return true end");
 bad("{native='shuffle_all_banished\\0extra'}",NULL);
 bad("{native='shuffle_all_banished'}","['cost\\0extra']={pay_lp(5)}");
 puts("PASS native Lua procedure:manual G0/G3,single original resolver,exact phase returns,no worker replay,invalid contexts and mixed descriptors rejected");return 0;
}
