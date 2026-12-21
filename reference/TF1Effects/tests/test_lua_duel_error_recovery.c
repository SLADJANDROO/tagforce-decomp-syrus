/* A callback failure is scoped to a duel, not the plugin VM lifetime. */
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
int main(void) {
    int before;
    start("local tries=0;return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('opponent'),1)end,resolve=function(ctx)tries=tries+1;if tries==1 then error('first duel failure')end;ctx:gain_lp(77)end}");
    assert(tf1_lua_native_check_cost(&ctx,0)==1);
    assert(tf1_lua_native_select_target(&ctx,NULL)==1);before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before);
    active=0;assert(!pthread_join(worker_thread,NULL));
    tf1_lua_duel_end();tf1_lua_duel_begin(0x09000000);
    active=1;assert(!pthread_create(&worker_thread,NULL,worker,NULL));
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before+77);
    end();remove("build/5g81_script.lua");
    puts("PASS Lua duel recovery: failure disables current duel, next duel retries without discarding private closure state");return 0;
}
