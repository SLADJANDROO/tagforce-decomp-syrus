#include <assert.h>
#include "tf1_deck_tools.h"
volatile uint32_t g_tf1_duel_text_addr=0x09000000u;
static Tf1OffFieldCard card;
static unsigned moved,shuffled;
static int valid=1,move_ok=1;
static Tf1Status shuffle_status=TF1_STATUS_OK;
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone zone,Tf1OffFieldCard *out){
 assert(c && i==0 && out);
 if(!valid || card.zone!=zone)return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=card;return TF1_STATUS_OK;
}
void tf1_host_hand_deck(int p,int index,int mode){assert(p==card.player && index==card.index && mode==1);++moved;}
int tf1_host_grave_deck(int p,unsigned identity,int mode){assert(p==card.player && identity==card.identity && mode==1);if(!move_ok)return 0;++moved;return 1;}
int tf1_host_banished_deck(int p,unsigned identity){assert(p==card.player && identity==card.identity);if(!move_ok)return 0;++moved;return 1;}
Tf1Status effect_shuffle_deck_for_player(int p){assert(p==card.player);++shuffled;return shuffle_status;}
int main(void){
 Tf1EffectContext ctx={0};unsigned before,before_shuffle;int p;
 for(p=0;p<2;++p){
  card=(Tf1OffFieldCard){.player=(uint8_t)p,.zone=TF1_ZONE_HAND,.index=2,.identity=(uint32_t)(18+p)};
  assert(effect_shuffle_selected_hand_into_deck(&ctx,0)==TF1_STATUS_OK);
  card.index=0;assert(effect_shuffle_selected_hand_into_deck(&ctx,0)==TF1_STATUS_OK);
  card.zone=TF1_ZONE_GRAVEYARD;
  assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_OK);
  card.index=2;assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_OK);
  card.zone=TF1_ZONE_BANISHED;assert(effect_shuffle_selected_banished_into_deck(&ctx,0)==TF1_STATUS_OK);
 }
 card.zone=TF1_ZONE_GRAVEYARD;before=moved;before_shuffle=shuffled;move_ok=0;
 assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(moved==before && shuffled==before_shuffle);
 card.zone=TF1_ZONE_BANISHED;assert(effect_shuffle_selected_banished_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(moved==before && shuffled==before_shuffle);card.zone=TF1_ZONE_GRAVEYARD;move_ok=1;
 valid=0;assert(effect_shuffle_selected_hand_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 valid=1;card.identity=512;assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 card.zone=TF1_ZONE_BANISHED;assert(effect_shuffle_selected_banished_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 card.zone=TF1_ZONE_GRAVEYARD;card.identity=18;shuffle_status=TF1_STATUS_TARGET_UNAVAILABLE;
 assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(moved==before+1 && shuffled==before_shuffle+1); /* movement was already dispatched */
 card.zone=TF1_ZONE_BANISHED;before=moved;before_shuffle=shuffled;
 assert(effect_shuffle_selected_banished_into_deck(&ctx,0)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(moved==before+1 && shuffled==before_shuffle+1);
 assert(effect_shuffle_selected_banished_into_deck(NULL,0)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_shuffle_selected_hand_into_deck(NULL,0)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_shuffle_selected_graveyard_into_deck(NULL,0)==TF1_STATUS_INVALID_ARGUMENT);
 g_tf1_duel_text_addr=0;
 assert(effect_shuffle_selected_graveyard_into_deck(&ctx,0)==TF1_STATUS_ENGINE_UNAVAILABLE);
 return 0;
}
