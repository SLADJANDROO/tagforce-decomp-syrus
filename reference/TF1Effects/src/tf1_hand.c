#include "tf1_hand.h"
#include "tf1_engine.h"
Tf1Status effect_send_selected_hand_to_graveyard(Tf1EffectContext *ctx,unsigned index)
{
 typedef void (*Move)(int,int);Move move;Tf1OffFieldCard card;Tf1Status status;
 if(!ctx)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr)return TF1_STATUS_ENGINE_UNAVAILABLE;
 status=get_selected_off_field_card_in_zone(ctx,index,TF1_ZONE_HAND,&card);
 if(status!=TF1_STATUS_OK)return status;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_hand_to_graveyard(int,int);move=tf1_host_hand_to_graveyard;}
#else
 move=(Move)tf1_engine_address(0xC3B18u);
#endif
 move(card.player,card.index);return TF1_STATUS_OK;
}
