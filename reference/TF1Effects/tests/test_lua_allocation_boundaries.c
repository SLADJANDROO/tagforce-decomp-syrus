/* Deterministic failures across construction, not only author callbacks. */
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include <stdlib.h>
int main(int argc,char **argv) {
    const char *text="return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('opponent'),1)end,resolve=function(ctx)ctx:gain_lp(77)end}";
    int after,status,before;
    assert(argc==3);after=atoi(argv[2]);
    if(!strcmp(argv[1],"load")) {
        assert(tf1_lua_start()==0);save(text);
        tf1_lua_test_allocation_failure(after);
        status=tf1_lua_load_card(4348,"build/5g81_script.lua");
        tf1_lua_test_allocation_failure(-1);
        if(status<0) {
            assert(!tf1_lua_loaded_count() && !tf1_lua_native_program_count());
            assert(tf1_lua_load_card(4348,"build/5g81_script.lua")==1);
            assert(tf1_lua_loaded_count()==1 && tf1_lua_native_program_count()==1);
        }
        else assert(status==1 && tf1_lua_loaded_count()==1 && tf1_lua_native_program_count()==1);
        tf1_lua_stop();
    } else if(!strcmp(argv[1],"observer")) {
        assert(tf1_lua_start()==0);
        save("return {card_id=65500,on_duel_start=function(ctx)end}");
        assert(tf1_lua_load_card(65500,"build/5g81_script.lua")==1);
        tf1_lua_test_allocation_failure(after);tf1_lua_duel_begin(0x09000000);
        tf1_lua_test_allocation_failure(-1);tf1_lua_duel_end();tf1_lua_stop();
    } else {
        start(text);assert(tf1_lua_native_check_cost(&ctx,0)==1);
        assert(tf1_lua_native_select_target(&ctx,NULL)==1);before=lp[0];
        tf1_lua_test_allocation_failure(after);
        assert(tf1_lua_native_resolve(&ctx,NULL)==0);
        tf1_lua_test_allocation_failure(-1);
        assert(lp[0]==before || lp[0]==before+77);
        if(lp[0]==before)assert(tf1_lua_native_resolve(&ctx,NULL)==0 && lp[0]==before);
        end();
    }
    remove("build/5g81_script.lua");return 0;
}
