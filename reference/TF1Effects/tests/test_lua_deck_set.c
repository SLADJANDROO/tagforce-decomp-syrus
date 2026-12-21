#define TF1_HOST_TEST_COUNTED_DECK_SET
#define TF1_HOST_OFFFIELD_LIBRARY
#include "test_lua_offfield_selection.c"
static unsigned deck_sets;
Tf1Status effect_set_selected_deck_spell(Tf1EffectContext *current,unsigned index) {
    Tf1OffFieldCard card;
    assert(current==&ctx&&index==0);
    assert(get_selected_off_field_card_in_zone(current,index,TF1_ZONE_DECK,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(!condition_card_is_nonfield_spell(card.card_id))return TF1_STATUS_TARGET_UNAVAILABLE;
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++deck_sets;live_zone=0;return TF1_STATUS_OK;
}
int main(void) {
    unsigned player,card,before,before_shuffle;int before_lp;
    image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    assert(image!=MAP_FAILED && (uintptr_t)image<=UINT32_MAX-0x120000);
    g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
    for(card=0;card<2;++card)for(player=0;player<2;++player) {
        begin(card?6831:4348,TF1_ZONE_DECK,player,"assert(ctx.targets[1]==nil);ctx:set_selected_deck_spell();ctx:gain_lp(77)",NULL);
        live_card_id=4348;select_one();live_index=0;before=deck_sets;before_shuffle=shuffles;before_lp=lp[player];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before+1&&lp[player]==before_lp+77);
        assert(shuffles==before_shuffle);finish();
    }
    /* Same ID, different physical key/zone/owner, absent or corrupt reference. */
    for(card=0;card<6;++card) {
        begin(4348,TF1_ZONE_DECK,0,"ctx:set_selected_deck_spell();ctx:gain_lp(77)",NULL);
        live_card_id=4348;select_one();before=deck_sets;before_lp=lp[0];
        if(card==0)++live_serial;
        if(card==1)live_player=1;
        if(card==2)live_zone=TF1_ZONE_HAND;
        if(card==3)ctx.cardref_count=0;
        if(card==4)ctx.operand_count=2;
        if(card==5)reject_move=1;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before&&lp[0]==before_lp);finish();
    }
    for(card=0;card<3;++card) {
        unsigned zone=card==0?TF1_ZONE_HAND:card==1?TF1_ZONE_GRAVEYARD:TF1_ZONE_BANISHED;
        begin(4348,zone,0,"ctx:gain_lp(77);ctx:set_selected_deck_spell()",NULL);
        live_card_id=4348;select_one();before=deck_sets;before_lp=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before&&lp[0]==before_lp);finish();
    }
    begin(4348,TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:set_selected_deck_spell({index=1})",NULL);
    live_card_id=4348;select_one();before=deck_sets;before_lp=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before&&lp[0]==before_lp);finish();
    /* Reject duplicate queued Set before dispatch, independent of native timing. */
    begin(4348,TF1_ZONE_DECK,0,"ctx:set_selected_deck_spell();ctx:set_selected_deck_spell();ctx:gain_lp(77)",NULL);
    live_card_id=4348;select_one();before=deck_sets;before_lp=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before&&lp[0]==before_lp);finish();
    /* Native non-Field Spell filter, including resolution-time type change. */
    begin_kind(4348,TF1_ZONE_DECK,1,"ctx:set_selected_deck_spell()",NULL,"nonfield_spell");
    available=3;live_card_id=4348;select_one();before=deck_sets;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before+1);finish();
    for(card=0;card<3;++card) {
        begin(4348,TF1_ZONE_DECK,0,"ctx:set_selected_deck_spell();ctx:gain_lp(77)",NULL);
        live_card_id=4348;select_one();live_card_id=card==0?4340:card==1?6312:5183;
        before=deck_sets;before_lp=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_sets==before&&lp[0]==before_lp);finish();
    }
    reject("{zone='deck',player='opponent',count=1}","resolve=function(ctx)ctx:set_selected_deck_spell()end");
    remove("build/5g81_script.lua");munmap(image,0x120000);
    puts("PASS Lua Deck Spell Set:G0/G3,both owners,physical reindex,wrong key/zone/owner/ref/count/arity,native rejection and following-LP stop,filter/type support,duplicate-Set rejection,no implicit shuffle,no fake field targets; host-only");
    return 0;
}
