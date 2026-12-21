#define TF1_HOST_TEST_COUNTED_DECK_SET
#define TF1_HOST_OFFFIELD_LIBRARY
#define effect_shuffle_deck_for_player legacy_shuffle_deck_for_player
#include "test_lua_offfield_selection.c"
#undef effect_shuffle_deck_for_player
static unsigned shuffle_attempts;
static int reject_shuffle;
Tf1Status effect_shuffle_deck_for_player(int player){
    ++shuffle_attempts;assert(!ctx.operand[4]);
    if(reject_shuffle)return TF1_STATUS_TARGET_UNAVAILABLE;
    return legacy_shuffle_deck_for_player(player);
}
static unsigned sets;
Tf1Status effect_set_selected_deck_spell(Tf1EffectContext *c,unsigned i) {
    Tf1OffFieldCard t;
    assert(c==&ctx&&!i);
    assert(get_selected_off_field_card_in_zone(c,i,TF1_ZONE_DECK,&t)==TF1_STATUS_OK);
    assert(t.player==(unsigned)get_effect_controller(c)&&condition_card_is_nonfield_spell(t.card_id));
    if(reject_move)return TF1_STATUS_TARGET_UNAVAILABLE;
    ++sets; /* deliberately do NOT update physical location: queued native action */
    return TF1_STATUS_OK;
}
static void resolution_phase(unsigned value){*(uint32_t *)(image+0x10CF88u)=value;}
static void begin_procedure(unsigned id,unsigned player){
    char script[512];const Tf1LuaNativeProgram *plan;const Tf1CardEffectEntry *row;
    snprintf(script,sizeof(script),"return effect{card_id=%u,target={zone='deck',player='self',count=1,kind='nonfield_spell'},resolve={native='set_deck_spell_and_shuffle'}}",id);
    assert(tf1_lua_start()==0);save(script);
    assert(tf1_lua_load_card((uint16_t)id,"build/5g81_script.lua")==1);
    plan=tf1_lua_native_program_find((uint16_t)id);
    assert(plan&&plan->native_procedure==2&&!plan->runtime_mode&&tf1_lua_native_offfield_zone(plan)==TF1_ZONE_DECK);
    assert(tf1_registry_bind(g_tf1_duel_text_addr)==TF1_REGISTRY_OK);
    row=&g_tf1_custom_group_table[plan->group][0];
    assert(g_tf1_custom_group_count[plan->group]==1 && row->card_id==id);
    assert(row->slot0==(uint32_t)(uintptr_t)tf1_lua_native_resolve);
    assert(!row->slot1&&!row->slot3);
    assert(row->slot2==(uint32_t)(uintptr_t)tf1_lua_native_offfield_check);
    assert(row->slot4==(uint32_t)(uintptr_t)tf1_lua_native_offfield_select);
    assert(tf1_candidate_registry_count()==1&&tf1_candidate_has_custom(id));
    pristine();assert(tf1_candidate_registry_bind(g_tf1_duel_text_addr)==TF1_CANDIDATE_REGISTRY_OK);
    memset(&ctx,0,sizeof(ctx));ctx.card_id=(uint16_t)id;ctx.source_event=(uint16_t)(player|(plan->group<<12));
    live_card_id=4348;reject_move=0;phase=0;available=2;chosen=1;live_serial=30+player;
    live_player=player;live_zone=TF1_ZONE_DECK;live_index=1;missing_reference=corrupt_count=0;
    tf1_lua_duel_begin(g_tf1_duel_text_addr);active=1;
    assert(!pthread_create(&worker_thread,NULL,worker,NULL));
}
int main(void){
    unsigned p,id,before,sbefore,n;Tf1EffectContext previous={0};
    image=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    assert(image!=MAP_FAILED&&(uintptr_t)image<=UINT32_MAX-0x120000);
    g_tf1_duel_text_addr=(uint32_t)(uintptr_t)image;
    /* Legacy function still uses its original immediate reply path. */
    begin(4348,TF1_ZONE_DECK,0,"ctx:selected_to_hand()",NULL);select_one();
    assert(tf1_lua_native_resolve(&ctx,NULL)==0);finish();
    for(id=0;id<2;++id)for(p=0;p<2;++p){
        begin_procedure(id?6831:4348,p);ctx.operand[4]=0x5354u|p;select_one();assert(!ctx.operand[4]);live_index=0;
        before=sets;sbefore=shuffles;resolution_phase(0x80);
        assert(tf1_lua_native_resolve(&ctx,&previous)==0x7F&&sets==before+1&&shuffles==sbefore);
        assert(ctx.cardref_count==1&&ctx.operand_count==1&&ctx.operand[4]);
        /* Retry at entry must not enqueue a second Set, even if still in Deck. */
        assert(tf1_lua_native_resolve(&ctx,&previous)==0x7F&&sets==before+1&&shuffles==sbefore);
        live_zone=0;resolution_phase(0x7F);
        assert(tf1_lua_native_resolve(&ctx,&previous)==0&&shuffles==sbefore+1&&last_shuffle_player==p&&!ctx.operand[4]);
        assert(tf1_lua_native_resolve(&ctx,&previous)==0&&sets==before+1&&shuffles==sbefore+1);
        assert(!memcmp(&previous,&(Tf1EffectContext){0},sizeof(previous)));finish();
    }
    for(n=0;n<7;++n){
        begin_procedure(4348,0);select_one();before=sets;sbefore=shuffles;resolution_phase(0x80);
        if(n==0)++live_serial;
        if(n==1)live_player=1;
        if(n==2)live_zone=TF1_ZONE_HAND;
        if(n==3)ctx.cardref_count=0;
        if(n==4)ctx.operand_count=2;
        if(n==5)reject_move=1;
        if(n==6)live_card_id=4340;
        assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before&&!ctx.operand[4]);
        resolution_phase(0x7F);assert(tf1_lua_native_resolve(&ctx,NULL)==0&&shuffles==sbefore);finish();
    }
    /* Unknown phase, missing marker, changed actor and missing engine fail closed. */
    begin_procedure(4348,0);select_one();before=sets;sbefore=shuffles;resolution_phase(0x7F);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&sets==before&&shuffles==sbefore);
    resolution_phase(0x80);assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);
    ctx.source_event^=1;resolution_phase(0x7F);assert(tf1_lua_native_resolve(&ctx,NULL)==0&&shuffles==sbefore&&!ctx.operand[4]);finish();
    begin_procedure(4348,0);select_one();resolution_phase(0x80);assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);
    sbefore=shuffles;resolution_phase(0x7E);assert(tf1_lua_native_resolve(&ctx,NULL)==0&&!ctx.operand[4]&&shuffles==sbefore);
    {uint32_t saved=g_tf1_duel_text_addr;g_tf1_duel_text_addr=0;assert(tf1_lua_native_resolve(&ctx,NULL)==0);g_tf1_duel_text_addr=saved;}finish();
    begin_procedure(4348,0);select_one();resolution_phase(0x80);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);ctx.source_event^=1;sbefore=shuffles;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&!ctx.operand[4]&&shuffles==sbefore);finish();
    /* Two copied native contexts: same effect/card ID, different physical keys. */
    begin_procedure(4348,0);select_one();resolution_phase(0x80);before=sets;sbefore=shuffles;
    {Tf1EffectContext first,second;
     assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);first=ctx;
     ctx.operand[4]=0;live_serial=31;ctx.operand[0]=(uint16_t)((31u<<5)|(TF1_ZONE_DECK<<1));
     assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);second=ctx;
     assert(sets==before+2&&shuffles==sbefore&&first.operand[4]&&second.operand[4]);
     resolution_phase(0x7F);ctx=first;assert(tf1_lua_native_resolve(&ctx,NULL)==0&&!ctx.operand[4]);
     ctx=second;assert(tf1_lua_native_resolve(&ctx,NULL)==0&&!ctx.operand[4]);
     assert(sets==before+2&&shuffles==sbefore+2);
    }finish();
    /* Failed shuffle is consumed once; no retry of either native request. */
    begin_procedure(4348,0);select_one();resolution_phase(0x80);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0x7F);resolution_phase(0x7F);
    before=shuffle_attempts;sbefore=shuffles;reject_shuffle=1;
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&!ctx.operand[4]&&shuffle_attempts==before+1&&shuffles==sbefore);
    assert(tf1_lua_native_resolve(&ctx,NULL)==0&&shuffle_attempts==before+1);
    reject_shuffle=0;finish();
    reject("nil","resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='hand',player='self',count=1,kind='nonfield_spell'}","resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='deck',player='self',count=1}","resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='deck',player='self',count=1,kind='spell'}","resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='deck',player='self',count=1,kind='nonfield_spell'}","cost=function(ctx)end,resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='deck',player='self',count=1,kind='nonfield_spell'}","condition=function(ctx)return true end,resolve={native='set_deck_spell_and_shuffle'}");
    reject("{zone='deck',player='self',count=1,kind='nonfield_spell'}","resolve={native='set_deck_spell_and_shuffle',extra=true}");
    reject("{zone='deck',player='self',count=1,kind='nonfield_spell'}","resolve={native='shuffle_all_banished'}");
    remove("build/5g81_script.lua");munmap(image,0x120000);
    puts("PASS Set/shuffle descriptor:G0/G3,both owners,native selector,phase80->7F->0,per-context state,no worker replay/duplicate Set/shuffle,wrong identity/zone/owner/count/type/phase/descriptor/engine,legacy compatibility; controlled host queue only");return 0;
}
