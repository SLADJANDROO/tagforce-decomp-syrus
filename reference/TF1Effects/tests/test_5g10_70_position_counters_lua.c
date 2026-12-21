/* Real Lua worker plus actual position/counter adapters; native commands mocked. */
#define TF1_HOST_TEST_COUNTED_POSITION_COUNTERS
#define tf1_lua_collect_monster_snapshot legacy_collect_snapshot
#define tf1_capture_field_identity legacy_capture_identity
#define get_selected_target legacy_get_selected_target
#define condition_is_targetable_monster legacy_targetable
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#undef condition_is_targetable_monster
#undef get_selected_target
#undef tf1_capture_field_identity
#undef tf1_lua_collect_monster_snapshot
#include "tf1_position.h"
#include "tf1_counters.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned target_player=1,down_calls,reveal_calls,position_calls,counter_calls;
static Tf1FaceState face=TF1_FACE_STATE_UP;
static int kind=1,defense=1;
static unsigned last_counter_command,last_counter_value,last_counter_channel;
/* Exercise the real tf1_lua_field.c bridge, including its hidden-state mask. */
#include "tf1_field_algorithms.h"
#include "tf1_state.h"
Tf1Status tf1_collect_monsters(Tf1EffectContext *c,const Tf1MonsterQuery *q,Tf1FieldIdentity out[10],unsigned *count) {
    (void)c;assert(q->sides==3 && q->face==-1 && q->battle==-1);
    out[0]=(Tf1FieldIdentity){777,field_serial,(uint8_t)target_player,0};*count=1;return TF1_STATUS_OK;
}
int get_card_base_atk(uint16_t id){assert(id==777);return 2500;}
int get_card_base_def(uint16_t id){assert(id==777);return 1800;}
Tf1Status tf1_read_effective_monster_state(const Tf1FieldIdentity *t,Tf1EffectiveMonsterState *out) {
    assert(t->card_id==777);memset(out,0,sizeof(*out));out->attack=2500;out->defense=1800;return TF1_STATUS_OK;
}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out) {
    if(!out || p!=(int)target_player || pos!=0 || !field_serial)return TF1_STATUS_TARGET_UNAVAILABLE;
    *out=(Tf1FieldIdentity){777,field_serial,(uint8_t)p,(uint8_t)pos};return TF1_STATUS_OK;
}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t) {
    Tf1FieldIdentity live;
    if(!t || tf1_capture_field_identity(t->player,t->position,&live)!=TF1_STATUS_OK)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    return live.card_id==t->card_id && live.serial==t->serial ? TF1_STATUS_OK : TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status get_selected_target(Tf1EffectContext *c,unsigned i,Tf1Target *out) {
    if(!c || !out || i || c->cardref_count!=1 || field_serial!=321)return TF1_STATUS_TARGET_UNAVAILABLE;
    out->player=(uint8_t)target_player;out->position=0;return TF1_STATUS_OK;
}
int condition_is_targetable_monster(Tf1EffectContext *c,int p,int pos) {
    (void)c;return allow_native && p==(int)target_player && pos==0 && field_serial!=0;
}
Tf1FaceState get_field_face_state(int p,int pos){assert(p==(int)target_player && pos==0);return face;}
int get_card_kind(uint16_t id){assert(id==777);return kind;}
static void actual_context(Tf1EffectContext *c,int p,int pos){assert(c==&ctx && p==(int)target_player && pos==0);}
void tf1_host_set_facedown(Tf1EffectContext *c,int p,int pos){actual_context(c,p,pos);++down_calls;}
void tf1_host_reveal_monster(Tf1EffectContext *c,int p,int pos,int mode){actual_context(c,p,pos);assert(mode==1);++reveal_calls;}
int tf1_host_battle_state(int p,int pos){assert(p==(int)target_player && pos==0);return defense;}
void tf1_host_battle_position(Tf1EffectContext *c,int p,int pos,int face_xor,int notification){
    actual_context(c,p,pos);assert(face_xor==0 && notification==1);++position_calls;
}
void tf1_host_counter_command(unsigned command,unsigned pos,unsigned value,unsigned channel){
    assert(pos==0);++counter_calls;last_counter_command=command;last_counter_value=value;last_counter_channel=channel;
}
int tf1_host_counter_capacity(unsigned id){(void)id;return 3;}
static void position_start(const char *body,unsigned owner) {
    char text[2048];
    snprintf(text,sizeof(text),"return effect{card_id=4348,target=function(ctx) local cards=ctx:monsters('both');for _,m in ipairs(cards) do if not m.face_up then assert(m.id==nil and m.atk==nil and m.def==nil) end end;ctx:select_target(cards,1) end,resolve=function(ctx) %s end}",body);
    start(text);ctx.source_event=(uint16_t)owner;g_tf1_duel_text_addr=0x09000000;
    assert(tf1_lua_native_check_cost(&ctx,0)==1);
    assert(tf1_lua_native_accept_target(&ctx,(int)target_player,0)==1);
    assert(tf1_lua_native_select_target(&ctx,NULL)==1);
}
int main(void) {
    unsigned owner,previous;int before;
    assert(sizeof(Tf1LuaNativeOperation)==8);
    for(owner=0;owner<2;++owner) {
        target_player=owner^1u;face=TF1_FACE_STATE_UP;kind=1;
        position_start("ctx:set_facedown(ctx.targets[1])",owner);previous=down_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && down_calls==previous+1);end();
        face=TF1_FACE_STATE_DOWN;
        position_start("ctx:reveal(ctx.targets[1])",owner);previous=reveal_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && reveal_calls==previous+1);end();
        face=TF1_FACE_STATE_UP;defense=1;
        position_start("ctx:change_to_attack(ctx.targets[1])",owner);previous=position_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && position_calls==previous+1);end();
        defense=0;
        position_start("ctx:change_to_defense(ctx.targets[1])",owner);previous=position_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && position_calls==previous+1);end();
        position_start("ctx:change_to_attack(ctx.targets[1])",owner);previous=position_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && position_calls==previous);end();
        position_start("ctx:change_counters(ctx.targets[1],-32768)",owner);previous=counter_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && counter_calls==previous+1);
        assert(last_counter_command==(0x3cu|(target_player<<15)) && last_counter_value==0x8000 && last_counter_channel==0);end();
        position_start("ctx:change_counters(ctx.targets[1],32767)",owner);previous=counter_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && counter_calls==previous+1 && last_counter_value==0x7fff);end();
    }
    target_player=1;kind=9;face=TF1_FACE_STATE_UP;
    position_start("ctx:set_facedown(ctx.targets[1]);ctx:gain_lp(77)",0);previous=down_calls;before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && down_calls==previous && lp[0]==before);end();
    kind=1;face=TF1_FACE_STATE_DOWN;
    position_start("ctx:change_counters(ctx.targets[1],1);ctx:gain_lp(77)",0);previous=counter_calls;before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && counter_calls==previous && lp[0]==before);end();
    face=TF1_FACE_STATE_UP;
    position_start("ctx:reveal(ctx.targets[1]);ctx:gain_lp(77)",0);previous=reveal_calls;before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && reveal_calls==previous && lp[0]==before);end();
    {const char *methods[]={"set_facedown","reveal","change_to_attack","change_to_defense","change_counters"};unsigned i;
     for(i=0;i<5;++i) {
        char body[256];snprintf(body,sizeof(body),"ctx:gain_lp(77);ctx:%s({index=1}%s)",methods[i],i==4 ? ",1" : "");
        position_start(body,0);before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before);end();
        snprintf(body,sizeof(body),"if ctx.targets[1] then ctx:%s(ctx.targets[1]%s) end",methods[i],i==4 ? ",1" : "");
        position_start(body,0);field_serial=322;previous=down_calls+reveal_calls+position_calls+counter_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && down_calls+reveal_calls+position_calls+counter_calls==previous);end();
     }}
    {const char *bad[]={"0","-32769","32768","1.5","'1'"};unsigned i;
     for(i=0;i<sizeof(bad)/sizeof(*bad);++i) {
        char body[256];snprintf(body,sizeof(body),"ctx:gain_lp(77);ctx:change_counters(ctx.targets[1],%s)",bad[i]);
        position_start(body,0);before=lp[0];previous=counter_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before && counter_calls==previous);end();
     }}
    remove("build/5g81_script.lua");
    puts("PASS host Lua + real adapters: position/reveal masked targets, both controllers, Token/face/stale rejection, signed channel0 counters, rollback");
    return 0;
}
