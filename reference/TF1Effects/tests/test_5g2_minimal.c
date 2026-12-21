/* Real bridge source + actual Lua 5.4 VM. This is a HOST test, not PSP runtime. */
#include "tf1_lua_engine.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static void put(const char *path, const char *source) {
    FILE *f = fopen(path, "wb");
    assert(f && fwrite(source, 1, strlen(source), f) == strlen(source));
    assert(fclose(f) == 0);
}

int main(void) {
    const char *real = "examples/5G2_4348/effect.lua";
    const char *bad = "build/5g2_invalid.lua";
    assert(tf1_lua_minimal_ready() == 0);
    assert(tf1_lua_minimal_lp_amount() == 0);
    assert(tf1_lua_start() == 0);
    put(bad, "return effect {card_id=4348, resolve={gain_lp(1500, 'opponent')} }");
    assert(tf1_lua_load_card(4348, bad) == -6); /* legacy must not ignore requested opponent */
    put(bad, "return effect {card_id=4348, resolve={gain_lp(16001)} }");
    assert(tf1_lua_load_card(4348, bad) == -6);
    assert(!tf1_lua_minimal_ready());
    put(bad, "return effect {card_id=4348, resolve={gain_lp(1000), gain_lp(1000)} }");
    assert(tf1_lua_load_card(4348, bad) == -7);
    assert(!tf1_lua_minimal_ready());
    put(bad, "return effect {card_id=4348, cost={discard(1)}, resolve={gain_lp(1000)} }");
    assert(tf1_lua_load_card(4348, bad) == -6); /* unsupported builder raises */
    assert(!tf1_lua_minimal_ready());
    put(bad, "return effect {card_id=4348, cost={1}, resolve={gain_lp(1000)} }");
    assert(tf1_lua_load_card(4348, bad) == -7);
    assert(!tf1_lua_minimal_ready());
    put(bad, "return effect {card_id=4348, resolve={gain_lp(1000), foo=99} }");
    assert(tf1_lua_load_card(4348, bad) == -7);
    assert(!tf1_lua_minimal_ready());
    assert(tf1_lua_load_card(4348, real) == 1);
    assert(tf1_lua_minimal_ready());
    assert(tf1_lua_minimal_lp_amount() == 1500);
    assert(tf1_lua_load_card(4348, real) == -2);
    for (unsigned i=0; i<3; ++i) {
        tf1_lua_duel_begin(0x09000000u + i * 0x1000u);
        assert(tf1_lua_minimal_lp_amount() == 1500);
        tf1_lua_duel_end();
    }
    assert(tf1_lua_minimal_ready());
    tf1_lua_stop();
    assert(!tf1_lua_minimal_ready() && tf1_lua_minimal_lp_amount() == 0);
    assert(tf1_lua_start() == 0);
    put(bad, "return effect {card_id=4348, resolve={gain_lp(2000)} }");
    assert(tf1_lua_load_card(4348, bad) == 1);
    assert(tf1_lua_minimal_lp_amount() == 2000);
    tf1_lua_stop();
    remove(bad);
    puts("5G.2 Dian Keto Lua->native typed plan test PASS");
    return 0;
}
