/* Real Lua worker -> selected CardRef -> actual field-set SDK. Native endpoints
 * are counted; this is not game execution or a new activation cost. */
#define TF1_HOST_TEST_REAL_FIELD_SET
#define tf1_lua_collect_monster_snapshot legacy_collect_snapshot
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#undef tf1_lua_collect_monster_snapshot
#include "tf1_field_set.h"
#include "tf1_card_manifest.h"
#include "tf1_dynamic_cards.h"
static Tf1NewCard example_card={.properties={.kind=13}};
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {return example_card.card_id&&id==example_card.card_id?&example_card:NULL;}
volatile uint32_t g_tf1_duel_text_addr;
static unsigned moves,gates;
static int gate_allowed=1,move_allowed=1,replace_on_gate;
static pthread_t callback_thread;
int tf1_lua_collect_monster_snapshot(Tf1EffectContext *c,Tf1LuaRuntimeSnapshot *s) {
    Tf1LuaMonsterSnapshot *m=&s->monsters[0];(void)c;
    s->monster_count=1;memset(m,0,sizeof(*m));m->player=1;m->position=0;
    m->id=777;m->serial=field_serial;m->face_up=1;m->available=1;return 1;
}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t) {
    Tf1FieldIdentity current;
    if(!t||tf1_capture_field_identity(t->player,t->position,&current)!=TF1_STATUS_OK)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    return current.card_id==t->card_id&&current.serial==t->serial?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}
int tf1_host_effect_release_gate(int actor,int player,int position) {
    assert(pthread_equal(pthread_self(),callback_thread));
    assert(actor==get_effect_controller(&ctx)&&player==1&&position==0);++gates;
    if(replace_on_gate)field_serial=322;
    return gate_allowed;
}
uint32_t tf1_host_field_set(Tf1EffectContext *c,uint32_t mask,unsigned destination,unsigned flags) {
    assert(pthread_equal(pthread_self(),callback_thread));
    assert(c==&ctx && mask==(1u<<16) && destination==0xEu && flags==0x1000u);
    ++moves;return move_allowed?mask:0;
}
void tf1_host_shuffle_deck(int player){(void)player;assert(!"unexpected shuffle");}
static void selected(const char *body,int actor) {
    char script[2048];
    snprintf(script,sizeof(script),"local saved;return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('both'),1)end,resolve=function(ctx)%s end}",body);
    start(script);ctx.source_event=(uint16_t)actor;
    g_tf1_duel_text_addr=0x09000000u;gate_allowed=move_allowed=1;replace_on_gate=0;
    assert(tf1_lua_native_check_cost(&ctx,0)==1);
    assert(tf1_lua_native_select_target(&ctx,NULL)==1);
}
int main(void) {
    unsigned before,old_gate;int before_lp;unsigned i;
    const char *bad[]={"ctx:release({index=1})","ctx.targets[1]={index=1};ctx:release(ctx.targets[1])",
                       "ctx:release(nil)","ctx:release(1)","ctx:release(ctx.targets[1],1)","ctx:release(ctx:monsters('both')[1])"};
    callback_thread=pthread_self();
    for(i=0;i<2;++i){
        selected("ctx:release(ctx.targets[1]);ctx:gain_lp(77)",i);
        before=moves;before_lp=lp[i];assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        assert(moves==before+1&&lp[i]==before_lp+77);end();
    }
    /* Same ID777 at the same coordinates, different physical serial. */
    selected("ctx:release(ctx.targets[1])",0);field_serial=322;before=moves;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&moves==before);end();
    for(i=0;i<sizeof(bad)/sizeof(*bad);++i){
        char body[1024];snprintf(body,sizeof(body),"ctx:gain_lp(77);%s",bad[i]);
        selected(body,0);before=moves;before_lp=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&moves==before&&lp[0]==before_lp);end();
    }
    /* Native refusal, missing module, replacement during gate, zero result. */
    for(i=0;i<4;++i){
        selected("ctx:release(ctx.targets[1]);ctx:gain_lp(77)",0);
        before=moves;old_gate=gates;before_lp=lp[0];
        if(i==0)gate_allowed=0;
        if(i==1)g_tf1_duel_text_addr=0;
        if(i==2)replace_on_gate=1;
        if(i==3)move_allowed=0;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&lp[0]==before_lp);
        assert(moves==before+(i==3));assert(gates==old_gate+(i!=1));end();
    }
    /* Worker error discards instructions; native rejection cannot undo prior LP. */
    selected("ctx:gain_lp(11);ctx:release(ctx.targets[1]);ctx:gain_lp(77)",0);
    gate_allowed=0;before_lp=lp[0];before=moves;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&lp[0]==before_lp+11&&moves==before);end();
    /* Reusing a previous invocation's authenticated token is rejected. */
    selected("if saved then ctx:gain_lp(77);ctx:release(saved)else saved=ctx.targets[1]end",0);
    before=moves;before_lp=lp[0];assert(tf1_lua_native_resolve(&ctx,NULL)==0);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&moves==before&&lp[0]==before_lp);end();
    start("return effect{card_id=4348,condition=function(ctx)ctx:release({index=1});return true end,target=function(ctx)ctx:select_target(ctx:monsters('both'),1)end,resolve=function(ctx)end}");
    before=moves;old_gate=gates;assert(tf1_lua_native_check_cost(&ctx,0)==0&&moves==before&&gates==old_gate);end();
    /* Existing COST release(integer) keeps its original meaning and wire form. */
    start("return effect{card_id=4348,cost=function(ctx)ctx:release(1)end,target=function(ctx)ctx:select_target(ctx:monsters('both'),1)end,resolve=function(ctx)end}");
    {Tf1LuaRuntimeSnapshot request;Tf1LuaRuntimeReply reply;
     memset(&request,0,sizeof(request));request.phase=TF1_LUA_RUNTIME_COST;
     request.card_id=4348;request.controller=0;request.opponent=1;
     request.player_lp=5000;request.opponent_lp=3500;request.generation=tf1_lua_duel_generation();
     before=moves;old_gate=gates;
     assert(tf1_lua_runtime_request(&request,&reply)==1);
     assert(reply.cost_count==1&&reply.cost.kind==TF1_SPELL_COST_RELEASE&&reply.cost.amount==1&&reply.count==0);
     assert(moves==before&&gates==old_gate);
    }end();
    /* Load and run the exact authored example: ID is supplied only by TOML. */
    tf1_manifest_test_reset();
    assert(tf1_manifest_scan_once("examples/5G10_101_release/cards")==1);
    example_card.card_id=tf1_manifest_at(0)->id;
    assert(tf1_lua_start()==0);
    assert(tf1_lua_load_card(example_card.card_id,"examples/5G10_101_release/cards/release-demo/effect.lua")==1);
    assert(tf1_registry_bind(0x09000000u)==TF1_REGISTRY_OK);
    tf1_lua_duel_begin(0x09000000u);active=1;assert(!pthread_create(&worker_thread,NULL,worker,NULL));
    memset(&ctx,0,sizeof(ctx));ctx.card_id=example_card.card_id;ctx.source_event=1;
    field_serial=321;allow_native=1;gate_allowed=move_allowed=1;replace_on_gate=0;g_tf1_duel_text_addr=0x09000000u;
    assert(tf1_lua_native_check_cost(&ctx,0)==1&&tf1_lua_native_select_target(&ctx,NULL)==1);
    before=moves;before_lp=lp[1];assert(tf1_lua_native_resolve(&ctx,NULL)==0);
    assert(moves==before+1&&lp[1]==before_lp+100);end();
    remove("build/5g81_script.lua");
    puts("PASS real Lua release -> actual SDK:both actors,native14/1000 ABI,callback thread,physical identity and mid-gate replacement,forgery/stale/phase/arity rejection,native failure isolation; host-only");
    return 0;
}
