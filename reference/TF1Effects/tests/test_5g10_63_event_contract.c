/* End Phase-only subscriptions must never implicitly enable Summon or Standby. */
#include "tf1_lua_native.h"
#include <assert.h>
#include <stdio.h>
int main(void) {
    Tf1LuaNativeProgram p={0};
    p.on_kind=TF1_LUA_ON_END_PHASE;
    p.event_mask=TF1_LUA_EVENT_MASK_END;
    assert(tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_END_PHASE));
    assert(!tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_STANDBY_PHASE));
    assert(!tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_NORMAL_SUMMON));
    assert(!tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_FLIP_SUMMON));
    assert(!tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_SPECIAL_SUMMON));
    p.event_mask=0;
    assert(tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_END_PHASE));
    assert(!tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_NORMAL_SUMMON));
    p.on_kind=TF1_LUA_ON_MAX;
    p.event_mask=TF1_LUA_EVENT_MASK_ALL_WITH_END;
    assert(tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_NORMAL_SUMMON));
    assert(tf1_lua_native_subscribes(&p,TF1_NATIVE_EVENT_END_PHASE));
    assert(!tf1_lua_native_subscribes(&p,0x12)); /* Battle not enabled. */
    assert(TF1_LUA_EVENT_MASK_ALL==(TF1_LUA_EVENT_MASK_SUMMON|TF1_LUA_EVENT_MASK_STANDBY));
    puts("PASS 5G10.63 exact End-only subscription and legacy masks");
    return 0;
}
