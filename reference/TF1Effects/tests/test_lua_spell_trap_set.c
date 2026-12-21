#define TF1_HOST_TEST_COUNTED_SELECTED_SET
#define TF1_HOST_OFFFIELD_LIBRARY
#include "test_lua_offfield_selection.c"
static unsigned sets;
Tf1Status effect_set_selected_spell_trap(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone){
    Tf1OffFieldCard t;assert(c==&ctx&&!i&&(zone==TF1_ZONE_HAND||zone==TF1_ZONE_GRAVEYARD));
    assert(get_selected_off_field_card_in_zone(c,i,zone,&t)==TF1_STATUS_OK);
    assert(t.player==(unsigned)get_effect_controller(c));
    if(reject_move||(!condition_card_is_trap(t.card_id)&&!condition_card_is_nonfield_spell(t.card_id)))return TF1_STATUS_TARGET_UNAVAILABLE;
    ++sets;return TF1_STATUS_OK; /* deliberately queued, no immediate location update */
}
int main(void){
    unsigned card,p,z,type,n,before,sbefore;int lp_before;
    image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
    for(card=0;card<2;++card)for(p=0;p<2;++p)for(z=0;z<2;++z)for(type=0;type<2;++type){
        unsigned zone=z?TF1_ZONE_GRAVEYARD:TF1_ZONE_HAND;
        begin_kind(card?6831:4348,zone,p,"assert(ctx.targets[1]==nil);ctx:set_selected_spell_trap();ctx:gain_lp(77)",NULL,type?"trap":"nonfield_spell");
        available=4;live_card_id=type?5183:4348;select_one();live_index=0;before=sets;sbefore=shuffles;lp_before=lp[p];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before+1&&lp[p]==lp_before+77&&shuffles==sbefore);finish();
    }
    for(n=0;n<8;++n){
        begin(4348,TF1_ZONE_HAND,0,"ctx:set_selected_spell_trap();ctx:gain_lp(77)",NULL);
        live_card_id=4348;select_one();before=sets;lp_before=lp[0];
        if(n==0)++live_serial;
        if(n==1)live_player=1;
        if(n==2)live_zone=TF1_ZONE_DECK;
        if(n==3)ctx.cardref_count=0;
        if(n==4)ctx.operand_count=2;
        if(n==5)reject_move=1;
        if(n==6)live_card_id=4340;
        if(n==7)live_card_id=6312;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before&&lp[0]==lp_before);finish();
    }
    for(z=0;z<2;++z){
        begin(4348,z?TF1_ZONE_BANISHED:TF1_ZONE_DECK,0,"ctx:gain_lp(77);ctx:set_selected_spell_trap()",NULL);
        live_card_id=4348;select_one();before=sets;lp_before=lp[0];
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before&&lp[0]==lp_before);finish();
    }
    begin(4348,TF1_ZONE_HAND,0,"ctx:set_selected_spell_trap({index=1})",NULL);
    live_card_id=4348;select_one();before=sets;assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before);finish();
    begin(4348,TF1_ZONE_GRAVEYARD,0,"ctx:set_selected_spell_trap();ctx:set_selected_spell_trap();ctx:gain_lp(77)",NULL);
    live_card_id=5183;select_one();before=sets;lp_before=lp[0];
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before&&lp[0]==lp_before);finish();
    reject("{zone='hand',player='opponent',count=1}","resolve=function(ctx)ctx:set_selected_spell_trap()end");
    remove("build/5g81_script.lua");munmap(image,0x120000);
    puts("PASS Lua Hand/GY Spell/Trap Set:16 G0/G3/owner/zone/type cases,native filters,physical reindex,wrong identity/owner/zone/count/type/arity,SDK failure,duplicate Set reply discarded,no implicit shuffle; host-only");return 0;
}
