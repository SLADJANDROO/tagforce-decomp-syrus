#define TF1_HOST_TEST_COUNTED_DECK_BANISH
#define TF1_HOST_OFFFIELD_LIBRARY
#include "test_lua_offfield_selection.c"
static unsigned deck_banishes;
Tf1Status effect_banish_selected_deck_facedown(Tf1EffectContext *current,unsigned index) {
    Tf1OffFieldCard card;
    assert(current==&ctx&&index==0);
    assert(get_selected_off_field_card_in_zone(current,index,TF1_ZONE_DECK,&card)==TF1_STATUS_OK);
    assert(card.player==(unsigned)get_effect_controller(current));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++deck_banishes;live_zone=TF1_ZONE_BANISHED;return TF1_STATUS_OK;
}
int main(void) {
    unsigned player,card,before,before_shuffle;int before_lp;
    image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    assert(image!=MAP_FAILED && (uintptr_t)image<=UINT32_MAX-0x120000);
    g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
    for(card=0;card<2;++card)for(player=0;player<2;++player) {
        begin(card?6831:4348,TF1_ZONE_DECK,player,"assert(ctx.targets[1]==nil);ctx:banish_selected_deck_facedown();ctx:shuffle_deck();ctx:gain_lp(77)",NULL);
        select_one();live_index=0;before=deck_banishes;before_shuffle=shuffles;before_lp=lp[player];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_banishes==before+1&&lp[player]==before_lp+77);
        assert(shuffles==before_shuffle+1&&last_shuffle_player==player);finish();
    }
    /* Same ID, different physical key/zone/owner, absent or corrupt reference. */
    for(card=0;card<6;++card) {
        begin(4348,TF1_ZONE_DECK,0,"ctx:banish_selected_deck_facedown();ctx:gain_lp(77)",NULL);
        select_one();before=deck_banishes;before_lp=lp[0];
        if(card==0)++live_serial;
        if(card==1)live_player=1;
        if(card==2)live_zone=TF1_ZONE_HAND;
        if(card==3)ctx.cardref_count=0;
        if(card==4)ctx.operand_count=2;
        if(card==5)reject_move=1;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_banishes==before&&lp[0]==before_lp);finish();
    }
    for(card=0;card<3;++card) {
        unsigned zone=card==0?TF1_ZONE_HAND:card==1?TF1_ZONE_GRAVEYARD:TF1_ZONE_BANISHED;
        begin(4348,zone,0,"ctx:gain_lp(77);ctx:banish_selected_deck_facedown()",NULL);
        select_one();before=deck_banishes;before_lp=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_banishes==before&&lp[0]==before_lp);finish();
    }
    begin(4348,TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:banish_selected_deck_facedown({index=1})",NULL);
    select_one();before=deck_banishes;before_lp=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_banishes==before&&lp[0]==before_lp);finish();
    /* Existing native filters also work; no selected Deck metadata crosses Lua. */
    begin_kind(4348,TF1_ZONE_DECK,1,"assert(ctx.targets[1]==nil);ctx:banish_selected_deck_facedown()",NULL,"trap");
    available=3;live_card_id=5183;select_one();before=deck_banishes;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&deck_banishes==before+1);finish();
    reject("{zone='deck',player='opponent',count=1}","resolve=function(ctx)ctx:banish_selected_deck_facedown()end");
    remove("build/5g81_script.lua");munmap(image,0x120000);
    puts("PASS Lua Deck facedown banish:G0/G3,both owners,physical reindex,wrong key/zone/owner/ref/count/arity,native rejection and following-LP stop,filter support,no fake field targets; host-only");
    return 0;
}
