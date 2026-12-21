#define _GNU_SOURCE
/* Host x86-64 ABI adapters stand in for two PSP function entrypoints.
 * No original instruction bytes are executed. All memory is disposable. */
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned reads, resolves, expected_index, inserts;
static void candidate_insert(int p,int zone,int index){assert(p==1 && zone==TF1_ZONE_GRAVEYARD && index>=0);++inserts;}
static uint32_t physical;
static uint32_t identity_reader(Tf1EffectContext *ctx,unsigned index) {
    assert(ctx && index==expected_index);++reads;return 42;
}
static uint32_t identity_resolver(uint32_t identity) {
    assert(identity==42);++resolves;return physical;
}
static void host_jump(void *destination,uintptr_t target) {
    unsigned char code[12]={0x48,0xB8,0,0,0,0,0,0,0,0,0xFF,0xE0};
    memcpy(code+2,&target,8);memcpy(destination,code,sizeof(code));
}
int main(void) {
    unsigned char *memory=mmap(NULL,0x120000,PROT_READ|PROT_WRITE|PROT_EXEC,
                              MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
    Tf1EffectContext ctx={0};Tf1OffFieldCard card={0};unsigned i;
    static const unsigned valid[]={0,4,5,132};
    assert(memory!=MAP_FAILED && (uintptr_t)memory<=UINT32_MAX-0x120000);
    g_tf1_duel_text_addr=(uint32_t)(uintptr_t)memory;
    host_jump(memory+TF1_DUEL_IDENTITY_OPERAND_READ_OFFSET,(uintptr_t)&identity_reader);
    host_jump(memory+TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET,(uintptr_t)&identity_resolver);
    host_jump(memory+TF1_DUEL_CANDIDATE_INSERT_OFFSET,(uintptr_t)&candidate_insert);
    assert(get_selected_off_field_card(NULL,0,&card)==TF1_STATUS_INVALID_ARGUMENT);
    assert(get_selected_off_field_card(&ctx,0,NULL)==TF1_STATUS_INVALID_ARGUMENT);
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    ctx.cardref_count=1;ctx.operand_count=0;
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    ctx.cardref_count=2;ctx.operand_count=1;
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    ctx.cardref_count=1;ctx.operand_count=1;
    assert(get_selected_off_field_card(&ctx,1,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(get_selected_off_field_card(&ctx,UINT32_MAX,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    ctx.cardref_count=1;ctx.operand_count=134;
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    ctx.cardref_count=134;ctx.operand_count=134;
    assert(get_selected_off_field_card(&ctx,133,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(reads==0 && resolves==0);
    /* Valid inline and overflow operands retain native resolution. The
     * physical identity can now live at another GY index after compaction. */
    *(uint32_t *)(memory+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_PLAYER_STATE_STRIDE+
                  TF1_DUEL_GRAVEYARD_COUNT_OFFSET)=2;
    *(uint32_t *)(memory+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_PLAYER_STATE_STRIDE+
                  TF1_DUEL_GRAVEYARD_ARRAY_OFFSET+4)=4661;
    physical=1u|((unsigned)TF1_ZONE_GRAVEYARD<<8)|(1u<<16);
    for(i=0;i<sizeof(valid)/sizeof(valid[0]);++i) {
        expected_index=valid[i];ctx.cardref_count=ctx.operand_count=(uint8_t)(expected_index+1);
        assert(get_selected_off_field_card_in_zone(&ctx,expected_index,TF1_ZONE_GRAVEYARD,&card)==TF1_STATUS_OK);
        assert(card.player==1 && card.zone==TF1_ZONE_GRAVEYARD && card.index==1 &&
               card.card_id==4661 && card.identity==42);
    }
    expected_index=0;ctx.cardref_count=ctx.operand_count=1;
    assert(get_selected_off_field_card_in_zone(&ctx,0,TF1_ZONE_HAND,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    physical=UINT32_MAX;
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
    assert(reads==6 && resolves==6);
    /* Corrupt native zone counts must not turn enumeration into an unbounded
     * walk or make the selected getter read outside the zone's allocation. */
    {
        uint32_t *count=(uint32_t*)(memory+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_GRAVEYARD_COUNT_OFFSET);
        unsigned capacity=(TF1_DUEL_BANISHED_ARRAY_OFFSET-TF1_DUEL_GRAVEYARD_ARRAY_OFFSET)/TF1_DUEL_OFFFIELD_CARD_STRIDE;
        *count=capacity+1u;
        physical=1u|((unsigned)TF1_ZONE_GRAVEYARD<<8)|(1u<<16);
        assert(get_off_field_zone_count(1,TF1_ZONE_GRAVEYARD)==-1);
        assert(candidates_add_from_zone(1,TF1_ZONE_GRAVEYARD,NULL)==0 && !inserts);
        assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_TARGET_UNAVAILABLE);
        *count=2;assert(candidates_add_from_zone(1,TF1_ZONE_GRAVEYARD,NULL)==1 && inserts==1);
        assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_OK);
        assert(reads==8 && resolves==8);
    }
    g_tf1_duel_text_addr=0;
    assert(get_selected_off_field_card(&ctx,0,&card)==TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(reads==8 && resolves==8);
    assert(!munmap(memory,0x120000));return 0;
}
