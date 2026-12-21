#include "tf1_lua_engine.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static void put(const char *path, const char *data) {
    FILE *f=fopen(path,"wb"); assert(f); assert(fwrite(data,1,strlen(data),f)==strlen(data)); assert(!fclose(f));
}
int main(void) {
    const char *path="build/tf1_5f0_host_effect.lua";
    const char *good="tf1.log('hello')\nlocal calls=0; return { card_id=6830, on_duel_start=function(e) assert(e.generation==calls+1); calls=calls+1 end, on_duel_end=function(e) assert(e.generation==calls) end, on_fusion_summoned=function(e) return false end }\n";
    const char *bad="return { card_id=6830, on_fusion_summoned=42 }\n";
    const char *sandbox="assert(io == nil and os == nil and debug == nil and package == nil and dofile == nil and load == nil and require == nil)\nreturn {card_id=6832}";
    const char *loop="while true do end\nreturn {card_id=6833}";
    const char *large="local t={} for i=1,500000 do t[i]=i end return {card_id=6834}";
    const char *syntax="return {card_id = \n";
    const char *observer_loop="return {card_id=6837, on_duel_start=function(e) while true do end end}";
    assert(tf1_lua_start()==0);
    assert(tf1_lua_start()==1);
    put(path,good); assert(tf1_lua_load_card(6830,path)==1);
    assert(tf1_lua_loaded_count()==1);
    assert(tf1_lua_load_card(6830,path)==-2);
    put(path,bad); assert(tf1_lua_load_card(6831,path)==-5);
    put(path,sandbox); assert(tf1_lua_load_card(6832,path)==1);
    put(path,loop); assert(tf1_lua_load_card(6833,path)==-6);
    put(path,large); assert(tf1_lua_load_card(6834,path)==-6);
    put(path,syntax); assert(tf1_lua_load_card(6835,path)==-6);
    put(path,observer_loop); assert(tf1_lua_load_card(6837,path)==1);
    for (unsigned i=0;i<3;++i) { tf1_lua_duel_begin(0x08900000+i*4096); assert(tf1_lua_duel_generation()==i+1); tf1_lua_duel_end(); }
    assert(tf1_lua_loaded_count()==3);
    tf1_lua_stop(); assert(tf1_lua_loaded_count()==0);
    assert(tf1_lua_start()==0); tf1_lua_stop();
    remove(path);
    puts("5F0 resident Lua host integration PASS");
    return 0;
}
