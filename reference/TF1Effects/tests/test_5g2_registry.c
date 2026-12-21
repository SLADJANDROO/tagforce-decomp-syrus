/* Host validation of the real main-effect registry and Card 4348 callback.
 * PSP runtime ABI still requires an emulator run, not asserted by this test. */
#include "tf1_registry.h"
#include "tf1_spell_program.h"
#include "tf1_api.h"
#include <assert.h>
#include <stdio.h>

extern const Tf1Card tf1_card_4348;
static int ready;
static unsigned amount;
static unsigned invocation_count;
static unsigned received_amount;

int tf1_lua_minimal_ready(void) { return ready; }
unsigned tf1_lua_minimal_lp_amount(void) { return ready ? amount : 0; }
Tf1Status effect_gain_lifepoints(Tf1EffectContext *ctx, unsigned gained) {
    assert(ctx && ctx->card_id == 4348);
    received_amount = gained;
    ++invocation_count;
    return TF1_STATUS_OK;
}
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s, Tf1EffectContext *ctx,int p,int pos) {
    (void)s; (void)ctx; (void)p; (void)pos; return 0;
}
int tf1_spell_candidate_matches(const Tf1SpellSelection *s,uint16_t card) {
    (void)s; (void)card; return 0;
}
unsigned tf1_spell_enumerate_candidates(const Tf1SpellSelection *s,int player,Tf1CardPredicate pred) {
    (void)s; (void)player; (void)pred; return 0;
}
int main(void) {
    unsigned g, count=0;
    Tf1EffectContext ctx = { 0 };
    assert(tf1_card_4348.card_id == 4348 && tf1_card_4348.effect_count == 1);
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    for (g=0; g<4; ++g) assert(g_tf1_custom_group_count[g] == 0);
    ready = 1; amount = 1500;
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    for (g=0; g<4; ++g) count += g_tf1_custom_group_count[g];
    assert(count == 1);
    assert(g_tf1_custom_group_count[tf1_card_4348.effects[0].group] == 1);
    ctx.card_id = 4348;
    assert(tf1_card_4348.effects[0].resolve.target.resolve(&ctx,NULL) == 0);
    assert(invocation_count == 1 && received_amount == 1500);
    amount = 2000;
    assert(tf1_card_4348.effects[0].resolve.target.resolve(&ctx,NULL) == 0);
    assert(invocation_count == 2 && received_amount == 2000);
    ready = 0;
    assert(tf1_card_4348.effects[0].resolve.target.resolve(&ctx,NULL) == 0);
    assert(invocation_count == 2);
    tf1_registry_clear();
    for (g=0; g<4; ++g) assert(g_tf1_custom_group_count[g] == 0);
    puts("5G.2 native registry activation/fallback and gain LP callback PASS");
    return 0;
}
