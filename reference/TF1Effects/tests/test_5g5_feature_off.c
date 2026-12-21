#include "tf1_lua_engine.h"
#include "tf1_lua_native.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    FILE *f=fopen("build/5g5_off.lua","wb");
    const char *data="return effect {card_id=4348, resolve=function(ctx) ctx:draw(1) end}";
    assert(f); assert(fwrite(data,1,strlen(data),f)==strlen(data)); assert(!fclose(f));
    assert(tf1_lua_start()==0);
    assert(tf1_lua_load_card(4348,"build/5g5_off.lua")==-7);
    /* Reproduce the exact -7 seen in PPSSPP with the distributed script. */
    assert(tf1_lua_load_card(4348,"examples/5G5_0_4348/effect.lua")==-7);
    assert(tf1_lua_native_program_count()==0);
    tf1_lua_stop();remove("build/5g5_off.lua");
    puts("5G5 flag disabled => original native-plan-only parser PASS");
    return 0;
}
