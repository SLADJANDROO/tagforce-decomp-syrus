/* Host-only ABI guards; native effects and replacements remain unobserved. */
#include <assert.h>
#include "tf1_resolution_inputs.h"
#include "tf1_deck_tools.h"
volatile uint32_t g_tf1_duel_text_addr = 0x09000000u;
static int hands[2] = {4, 5}, graves[2] = {1, 1};
static unsigned rng_result, rng_calls, discards, exchanges, bound;
static int expected_player, expected_cause;
int get_effect_controller(const Tf1EffectContext *c) { return c->source_event & 1u; }
int get_off_field_zone_count(int p, Tf1OffFieldZone zone) {
    assert(p == 0 || p == 1);
    assert(zone == TF1_ZONE_HAND || zone == TF1_ZONE_GRAVEYARD);
    return zone == TF1_ZONE_HAND ? hands[p] : graves[p];
}
unsigned tf1_host_random(unsigned n) { ++rng_calls; bound=n; return rng_result; }
void tf1_host_discard(int player, int index, int cause) {
    assert(player==expected_player && index==(int)rng_result && cause==expected_cause);
    ++discards;
}
void tf1_host_exchange_decks(void) { ++exchanges; }
void tf1_host_input_request(int m,int p,int a,int b) { (void)m;(void)p;(void)a;(void)b;assert(0); }
void tf1_host_coin_prompt(unsigned prompt) { (void)prompt; assert(0); }
int main(void) {
    Tf1EffectContext ctx={0};
    unsigned controller, player, prior;
    for(controller=0;controller<2;++controller) for(player=0;player<2;++player) {
        ctx.source_event=(uint16_t)controller;
        expected_player=(int)player;expected_cause=player!=controller;
        rng_result=0;
        assert(effect_discard_random_hand_card(&ctx,(int)player)==TF1_STATUS_OK);
        assert(bound==(unsigned)hands[player]);
        rng_result=(unsigned)hands[player]-1u;
        assert(effect_discard_random_hand_card(&ctx,(int)player)==TF1_STATUS_OK);
        prior=discards;rng_result=(unsigned)hands[player];
        assert(effect_discard_random_hand_card(&ctx,(int)player)==TF1_STATUS_TARGET_UNAVAILABLE);
        assert(discards==prior);
    }
    prior=rng_calls;
    hands[0]=0;hands[1]=-1;
    assert(effect_discard_random_hand_card(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(effect_discard_random_hand_card(&ctx,1)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(effect_discard_random_hand_card(NULL,0)==TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_discard_random_hand_card(&ctx,-1)==TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_discard_random_hand_card(&ctx,2)==TF1_STATUS_INVALID_ARGUMENT);
    assert(rng_calls==prior && discards==8);
    /* A single GY card on EACH side suffices: no 15-card or LP cost imported. */
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_OK && exchanges==1);
    graves[0]=0;
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_TARGET_UNAVAILABLE);
    graves[0]=1;graves[1]=0;
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_TARGET_UNAVAILABLE);
    graves[1]=-1;
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(effect_exchange_decks_and_graveyards(NULL)==TF1_STATUS_INVALID_ARGUMENT);
    assert(exchanges==1);
    g_tf1_duel_text_addr=0;
    assert(effect_discard_random_hand_card(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_ENGINE_UNAVAILABLE);
    g_tf1_duel_text_addr=UINT32_MAX;
    assert(effect_discard_random_hand_card(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(effect_exchange_decks_and_graveyards(&ctx)==TF1_STATUS_ENGINE_UNAVAILABLE);
    return 0;
}
