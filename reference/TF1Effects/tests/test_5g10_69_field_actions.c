/* Reuse real Lua/native selection fixture; no engine memory or PPSSPP simulated. */
#define TF1_HOST_TEST_COUNTED_FIELD_ACTIONS
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
static unsigned action_calls[4];
static int fail_action;
static Tf1Status action(unsigned action,Tf1EffectContext *c,Tf1Target t) {
    assert(c && t.player==1 && t.position==0);
    ++action_calls[action];
    return fail_action ? TF1_STATUS_TARGET_UNAVAILABLE : TF1_STATUS_OK;
}
Tf1Status effect_banish(Tf1EffectContext *c,Tf1Target t){return action(0,c,t);}
Tf1Status effect_send_to_graveyard(Tf1EffectContext *c,Tf1Target t){return action(1,c,t);}
Tf1Status effect_return_to_deck_top(Tf1EffectContext *c,Tf1Target t){return action(2,c,t);}
Tf1Status effect_return_to_deck_bottom(Tf1EffectContext *c,Tf1Target t){return action(3,c,t);}
int main(void) {
    const char *methods[]={"banish","send_to_graveyard","return_to_deck_top","return_to_deck_bottom"};
    const char *prefix="return effect{card_id=4348,target=function(ctx) ctx:select_target(ctx:monsters('opponent'),1) end,resolve=function(ctx) ";
    char source[1024];unsigned i,j,previous;int before;
    for(i=0;i<4;++i) {
        memset(action_calls,0,sizeof(action_calls));fail_action=0;
        snprintf(source,sizeof(source),"%sif ctx.targets[1] then ctx:%s(ctx.targets[1]) end end}",prefix,methods[i]);
        start(source);assert(tf1_lua_native_check_cost(&ctx,0)==1);
        assert(tf1_lua_native_select_target(&ctx,NULL)==1);
        previous=destroyed;assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        assert(destroyed==previous);
        for(j=0;j<4;++j)assert(action_calls[j]==(i==j));
        /* Replaced physical copy at same coordinates is not the selected card. */
        field_serial=322;assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        assert(action_calls[i]==1);end();
        /* Worker exceptions discard every queued instruction, including earlier LP. */
        snprintf(source,sizeof(source),"%sctx:gain_lp(77);ctx:%s({index=1}) end}",prefix,methods[i]);
        start(source);assert(tf1_lua_native_check_cost(&ctx,0)==1);
        assert(tf1_lua_native_select_target(&ctx,NULL)==1);
        before=lp[0];previous=action_calls[i];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before && action_calls[i]==previous);
        end();
        /* Native rejection stops following commands; no invented transactional undo. */
        snprintf(source,sizeof(source),"%sctx:%s(ctx.targets[1]);ctx:gain_lp(77) end}",prefix,methods[i]);
        start(source);assert(tf1_lua_native_check_cost(&ctx,0)==1);
        assert(tf1_lua_native_select_target(&ctx,NULL)==1);
        fail_action=1;before=lp[0];previous=action_calls[i];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before && action_calls[i]==previous+1);
        fail_action=0;end();
    }
    remove("build/5g81_script.lua");
    puts("PASS host C/Lua: four exact field actions, selected opponent physical identity, forged-target rollback, native failure isolation");
    return 0;
}
