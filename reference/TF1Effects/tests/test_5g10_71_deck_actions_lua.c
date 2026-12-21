#define TF1_HOST_TEST_REAL_FIELD_SET
/* Real Lua worker -> actual mill/shuffle SDK wrappers, native effects mocked. */
#define TF1_HOST_TEST_COUNTED_DECK_ACTIONS
#define TF1_HOST_TEST_REAL_SELECTED_GY_BANISH
#define TF1_HOST_TEST_REAL_SELECTED_SHUFFLE
#define TF1_HOST_TEST_REAL_SELECTED_DISCARD
#define main legacy_selection_main
#include "test_5g8_1_selection.c"
#undef main
#include "tf1_deck_tools.h"
#include "tf1_field_set.h"
volatile uint32_t g_tf1_duel_text_addr;
/* Shared resolver now links the actual release SDK too; this deck fixture
 * fails closed for field-release paths outside its scope. */
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t) {(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;}
int tf1_host_effect_release_gate(int a,int p,int z) {(void)a;(void)p;(void)z;return 0;}
uint32_t tf1_host_field_set(Tf1EffectContext *c,uint32_t m,unsigned d,unsigned f) {(void)c;(void)m;(void)d;(void)f;return 0;}

static int decks[2]={4,4};
static unsigned mill_calls,shuffle_calls,last_count;
static int last_player,last_cause;
int get_off_field_zone_count(int p,Tf1OffFieldZone zone) {
    assert(p==0 || p==1);assert(zone==TF1_ZONE_DECK);return decks[p];
}
void tf1_host_mill(int player,unsigned count,int cause) {
    ++mill_calls;last_player=player;last_count=count;last_cause=cause;
    /* Record the requested count unchanged. Native clamping/replacements are
     * not reimplemented or misrepresented as host-observed game behavior. */
}
int tf1_host_banished_deck(int p,unsigned identity) {(void)p;(void)identity;assert(!"unexpected Banished return");return 0;}
void tf1_host_hand_deck(int p,int index,int mode) {(void)p;(void)index;(void)mode;assert(!"unexpected Hand return");}
int tf1_host_grave_deck(int p,unsigned identity,int mode) {(void)p;(void)identity;(void)mode;assert(!"unexpected GY return");return 0;}
void tf1_host_gy_banish(int player,const void *entry,int cause) {
    (void)player;(void)entry;(void)cause;assert(!"unexpected selected GY banish in Deck-only fixture");
}
void tf1_host_shuffle_deck(int player){++shuffle_calls;last_player=player;}
static void deck_start(const char *body,unsigned owner) {
    char text[2048];
    snprintf(text,sizeof(text),"return effect{card_id=4348,target=function(ctx) ctx:select_target(ctx:monsters('opponent'),1) end,resolve=function(ctx) %s end}",body);
    start(text);ctx.source_event=(uint16_t)owner;g_tf1_duel_text_addr=0x09000000;
    decks[0]=decks[1]=4;
}
int main(void) {
    unsigned owner,previous;int before;
    for(owner=0;owner<2;++owner) {
        deck_start("ctx:mill_top_deck(3)",owner);previous=mill_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous+1);
        assert(last_player==(int)owner && last_cause==0 && last_count==3);end();
        deck_start("ctx:mill_top_deck(65535,'opponent')",owner);previous=mill_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous+1);
        assert(last_player==(int)(owner^1u) && last_cause==1 && last_count==65535);end();
        deck_start("ctx:shuffle_deck()",owner);previous=shuffle_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && shuffle_calls==previous+1 && last_player==(int)owner);end();
        deck_start("ctx:shuffle_deck('opponent')",owner);previous=shuffle_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && shuffle_calls==previous+1 && last_player==(int)(owner^1u));end();
        /* Effect mill is not an exact-count activation cost. Pass short/empty
         * Deck to the original native path with the original requested count. */
        deck_start("ctx:mill_top_deck(3,'opponent')",owner);decks[owner^1u]=1;previous=mill_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous+1 && last_count==3);end();
        deck_start("ctx:mill_top_deck(3,'opponent')",owner);decks[owner^1u]=0;previous=mill_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous+1 && last_count==3);end();
        deck_start("ctx:shuffle_deck('self')",owner);decks[owner]=0;previous=shuffle_calls;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && shuffle_calls==previous+1 && last_player==(int)owner);end();
    }
    {const char *bad[]={"0","-1","65536","1.5","'1'","1,'other'","1,1"};unsigned i;
     for(i=0;i<sizeof(bad)/sizeof(*bad);++i) {
        char body[256];snprintf(body,sizeof(body),"ctx:gain_lp(77);ctx:mill_top_deck(%s)",bad[i]);
        deck_start(body,0);previous=mill_calls;before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous && lp[0]==before);end();
     }}
    {const char *bad[]={"1","'other'","nil","'self',1"};unsigned i;
     for(i=0;i<sizeof(bad)/sizeof(*bad);++i) {
        char body[256];snprintf(body,sizeof(body),"ctx:gain_lp(77);ctx:shuffle_deck(%s)",bad[i]);
        deck_start(body,0);previous=shuffle_calls;before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0 && shuffle_calls==previous && lp[0]==before);end();
     }}
    deck_start("ctx:mill_top_deck(3);ctx:gain_lp(77)",0);decks[0]=-1;previous=mill_calls;before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && mill_calls==previous && lp[0]==before);end();
    deck_start("ctx:shuffle_deck();ctx:gain_lp(77)",0);g_tf1_duel_text_addr=0;previous=shuffle_calls;before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0 && shuffle_calls==previous && lp[0]==before);end();
    remove("build/5g81_script.lua");
    puts("PASS host Lua + actual Deck adapters: both controllers, source attribution,1..65535/players, short-empty native dispatch, worker rollback/rejection stop");
    return 0;
}

/* The actual deck SDK now also links the selected-discard adapter. This suite
 * has no selected Hand operand; reaching its native command is a regression. */
void tf1_host_discard(int player,int index,int cause) {
    (void)player;(void)index;(void)cause;assert(!"unexpected selected-hand discard");
}
