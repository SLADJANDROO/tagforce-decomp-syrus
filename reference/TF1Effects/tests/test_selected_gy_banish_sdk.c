#include <assert.h>
#include <stdint.h>
#include "tf1_deck_tools.h"
#include "constants.h"
volatile uint32_t g_tf1_duel_text_addr=0x09000000u;
static Tf1OffFieldCard selected;
static unsigned calls;
static int zone_count=3,valid=1;
static int expected_controller;
int get_effect_controller(const Tf1EffectContext *c){assert(c);return expected_controller;}
int get_off_field_zone_count(int player,Tf1OffFieldZone zone){assert(player==selected.player && zone==TF1_ZONE_GRAVEYARD);return zone_count;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone,Tf1OffFieldCard *out){
 assert(c && i==0 && zone==TF1_ZONE_GRAVEYARD && out);
 if(!valid || selected.zone!=zone)return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=selected;return TF1_STATUS_OK;
}
void tf1_host_gy_banish(int p,const void *entry,int cause){
 assert(p==selected.player && cause==(p!=expected_controller));
 assert((uintptr_t)entry==g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+
        p*TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET+
        selected.index*TF1_DUEL_OFFFIELD_CARD_STRIDE);
 ++calls;
}
int main(void){
 Tf1EffectContext ctx={0};unsigned before;int p;
 for(p=0;p<2;++p){
  selected=(Tf1OffFieldCard){.player=(uint8_t)p,.zone=TF1_ZONE_GRAVEYARD,.index=2,.identity=18};
  expected_controller=p;
  assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_OK);
  selected.index=0; /* same copy, new live position */
  assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_OK);
  expected_controller=1-p;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_OK);
 }
 before=calls;zone_count=0;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 zone_count=-1;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 zone_count=3;valid=0;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 valid=1;selected.zone=TF1_ZONE_DECK;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(effect_banish_selected_graveyard(NULL,0)==TF1_STATUS_INVALID_ARGUMENT);
 g_tf1_duel_text_addr=0;assert(effect_banish_selected_graveyard(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
 assert(calls==before && calls==6);return 0;
}
