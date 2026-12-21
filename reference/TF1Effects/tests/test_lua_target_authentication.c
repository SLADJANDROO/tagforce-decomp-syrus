/* Regression: editing ctx.targets or retaining a previous ctx must not mint CardRefs. */
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
static void selected_start(const char *body) {
    start(body);
    assert(tf1_lua_native_check_cost(&ctx,0)==1);
    assert(tf1_lua_native_select_target(&ctx,NULL)==1);
}
int main(void) {
    unsigned before;int old_lp;
    selected_start("return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('opponent'),1)end,resolve=function(ctx)ctx:gain_lp(77);ctx.targets[1]={index=1};ctx:destroy(ctx.targets[1])end}");
    before=destroyed;old_lp=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && destroyed==before && lp[0]==old_lp);end();
    selected_start("local saved_ctx,saved_target;return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('opponent'),1)end,resolve=function(ctx)if saved_ctx then ctx:gain_lp(77);saved_ctx:destroy(saved_target)else saved_ctx=ctx;saved_target=ctx.targets[1]end end}");
    before=destroyed;old_lp=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && destroyed==before && lp[0]==old_lp);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && destroyed==before && lp[0]==old_lp);end();
    selected_start("return effect{card_id=4348,target=function(ctx)ctx:select_target(ctx:monsters('opponent'),1)end,resolve=function(ctx)ctx:destroy(ctx.targets[1])end}");
    before=destroyed;assert(tf1_lua_native_resolve(&ctx,NULL)==0 && destroyed==before+1);end();
    remove("build/5g81_script.lua");
    puts("PASS native target authentication: mutable ctx replacement and stale ctx rejected, live authentic selection retained");return 0;
}
