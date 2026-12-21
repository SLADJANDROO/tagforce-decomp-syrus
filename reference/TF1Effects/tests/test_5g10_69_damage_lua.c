/* Actual damage SDK adapter + real Lua worker, with a non-mutating native router. */
#define TF1_HOST_TEST_COUNTED_DAMAGE
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include "tf1_damage.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned damage_calls,received_amount;
static int received_player;
static Tf1EffectContext *received_context;
int tf1_host_effect_damage(Tf1EffectContext *context,int player,unsigned amount) {
    ++damage_calls;received_context=context;received_player=player;received_amount=amount;
    return 0; /* Native interception/prevention outcome is deliberately opaque. */
}
static void damage_start(const char *resolve,unsigned owner) {
    char source[1024];
    snprintf(source,sizeof(source),"return effect{card_id=4348,target=function(ctx) ctx:select_target(ctx:monsters('opponent'),1) end,resolve=function(ctx) %s end}",resolve);
    start(source);ctx.source_event=(uint16_t)owner;
    g_tf1_duel_text_addr=0x09000000u;
}
int main(void) {
    unsigned owner,previous;int before0,before1;
    for(owner=0;owner<2;++owner) {
        damage_start("ctx:deal_damage(500)",owner);previous=damage_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        assert(damage_calls==previous+1 && received_context==&ctx && received_player==(int)owner && received_amount==500);end();
        damage_start("ctx:deal_damage(65535,'opponent')",owner);previous=damage_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        assert(damage_calls==previous+1 && received_context==&ctx && received_player==(int)(owner^1u) && received_amount==65535);end();
        damage_start("ctx:deal_damage(1,'self')",owner);previous=damage_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && damage_calls==previous+1 && received_player==(int)owner);end();
    }
    {const char *bad[]={"0","65536","-1","1.5","'500'","500,'other'","500,1"};unsigned i;
     for(i=0;i<sizeof(bad)/sizeof(*bad);++i) {
        char resolve[256];snprintf(resolve,sizeof(resolve),"ctx:gain_lp(77);ctx:deal_damage(%s)",bad[i]);
        damage_start(resolve,0);previous=damage_calls;before0=lp[0];before1=lp[1];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && damage_calls==previous && lp[0]==before0 && lp[1]==before1);end();
     }}
    /* No fake damage amount is inferred from OK or native return 0. */
    damage_start("ctx:deal_damage(500,'opponent');ctx:gain_lp(77)",0);
    previous=damage_calls;before0=lp[0];before1=lp[1];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && damage_calls==previous+1);
    assert(lp[0]==before0+77 && lp[1]==before1 && received_context==&ctx);end();
    /* SDK availability failure stops subsequent operations. */
    damage_start("ctx:deal_damage(500);ctx:gain_lp(77)",0);
    g_tf1_duel_text_addr=0;previous=damage_calls;before0=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && damage_calls==previous && lp[0]==before0);end();
    remove("build/5g81_script.lua");
    puts("PASS host Lua damage: owner0/1 relative recipients, 1..65535 bounds, real context forwarding, worker rollback and opaque native outcome");
    return 0;
}
