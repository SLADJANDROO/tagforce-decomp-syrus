/* Real Lua worker -> actual native resolution-input adapters, no PSP execution. */
#define TF1_HOST_TEST_COUNTED_HAND_ACTIONS
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include "tf1_resolution_inputs.h"
volatile uint32_t g_tf1_duel_text_addr;
static int hands[2]={4,4},graves[2]={3,3};
static unsigned rng_index,rng_calls,discard_calls,exchange_calls,last_bound;
static int last_player,last_index,last_cause;
int get_off_field_zone_count(int p,Tf1OffFieldZone zone) {
    assert(p==0 || p==1);
    if(zone==TF1_ZONE_HAND)return hands[p];
    assert(zone==TF1_ZONE_GRAVEYARD);return graves[p];
}
void tf1_host_input_request(int mode,int p,int a,int b) {
    (void)mode;(void)p;(void)a;(void)b;assert(!"interactive input must not run");
}
void tf1_host_coin_prompt(unsigned p) {(void)p;assert(!"coin prompt must not run");}
unsigned tf1_host_random(unsigned bound) {++rng_calls;last_bound=bound;return rng_index;}
void tf1_host_discard(int p,int index,int cause) {
    ++discard_calls;last_player=p;last_index=index;last_cause=cause;
}
void tf1_host_exchange_decks(void) {++exchange_calls;}
static void hand_start(const char *body,unsigned owner) {
    char source[2048];
    snprintf(source,sizeof(source),"return effect{card_id=4348,target=function(ctx) ctx:select_target(ctx:monsters('opponent'),1) end,resolve=function(ctx) %s end}",body);
    start(source);ctx.source_event=(uint16_t)owner;g_tf1_duel_text_addr=0x09000000;
    hands[0]=hands[1]=4;graves[0]=graves[1]=3;rng_index=2;
}
int main(void) {
    unsigned owner,before,rng_before;int lp_before;
    for(owner=0;owner<2;++owner) {
        hand_start("ctx:discard_random_hand_card()",owner);before=discard_calls;rng_before=rng_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls==before+1 && rng_calls==rng_before+1);
        assert(last_player==(int)owner && last_index==2 && last_cause==0 && last_bound==4);end();
        hand_start("ctx:discard_random_hand_card('opponent')",owner);before=discard_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls==before+1);
        assert(last_player==(int)(owner^1u) && last_cause==1);end();
        hand_start("ctx:exchange_decks_and_graveyards()",owner);before=exchange_calls;lp_before=lp[owner];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && exchange_calls==before+1 && lp[owner]==lp_before);end();
    }
    hand_start("ctx:discard_random_hand_card();ctx:gain_lp(77)",0);hands[0]=0;before=discard_calls;rng_before=rng_calls;lp_before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls==before && rng_calls==rng_before && lp[0]==lp_before);end();
    hand_start("ctx:discard_random_hand_card('opponent');ctx:gain_lp(77)",0);rng_index=4;before=discard_calls;lp_before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls==before && lp[0]==lp_before);end();
    for(owner=0;owner<2;++owner) {
        hand_start("ctx:exchange_decks_and_graveyards();ctx:gain_lp(77)",0);graves[owner]=0;before=exchange_calls;lp_before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && exchange_calls==before && lp[0]==lp_before);end();
    }
    {const char *bad[]={"ctx:discard_random_hand_card(1)","ctx:discard_random_hand_card('other')",
      "ctx:discard_random_hand_card('self',1)","ctx:exchange_decks_and_graveyards(1)"};unsigned i;
     for(i=0;i<sizeof(bad)/sizeof(*bad);++i) {
        char body[256];snprintf(body,sizeof(body),"ctx:gain_lp(77);%s",bad[i]);
        hand_start(body,0);before=discard_calls+exchange_calls;lp_before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls+exchange_calls==before && lp[0]==lp_before);end();
     }}
    hand_start("ctx:discard_random_hand_card();ctx:gain_lp(77)",0);g_tf1_duel_text_addr=0;before=discard_calls;lp_before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && discard_calls==before && lp[0]==lp_before);end();
    remove("build/5g81_script.lua");
    puts("PASS Lua hand/Deck-GY: actual adapters, native RNG, both recipients/cause flags, empty-zone guards, no imported costs, worker rollback");
    return 0;
}
