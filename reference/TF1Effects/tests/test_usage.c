#include <assert.h>
#include "tf1_usage.h"
volatile uint32_t g_tf1_duel_text_addr;
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1u;}
static uint32_t turn;
uint32_t tf1_host_usage_turn(void){return turn;}
int main(void)
{
 Tf1EffectContext a={.card_id=4349,.runtime_flags=1u<<6},b=a;
 assert(!tf1_usage_is_available(&a,TF1_USAGE_CARD_NAME,1));g_tf1_duel_text_addr=0x09000000;
 assert(tf1_usage_consume(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_OK);
 b.runtime_flags=2u<<6;assert(!tf1_usage_is_available(&b,TF1_USAGE_CARD_NAME,1));
 b.source_event=1;assert(tf1_usage_is_available(&b,TF1_USAGE_CARD_NAME,1));
 assert(tf1_usage_consume(&a,TF1_USAGE_PHYSICAL_CARD,1)==TF1_STATUS_OK);
 assert(tf1_usage_is_available(&b,TF1_USAGE_PHYSICAL_CARD,1));
 a.source_event=1;assert(!tf1_usage_is_available(&a,TF1_USAGE_PHYSICAL_CARD,1));
 assert(tf1_usage_consume(&a,TF1_USAGE_PHYSICAL_CARD,1)==TF1_STATUS_TARGET_UNAVAILABLE);
 tf1_usage_reset();assert(tf1_usage_is_available(&a,TF1_USAGE_CARD_NAME,1));
 assert(tf1_usage_consume(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_OK);
 g_tf1_duel_text_addr=0x09100000;assert(tf1_usage_is_available(&a,TF1_USAGE_CARD_NAME,1));
 assert(!tf1_usage_is_available(&a,TF1_USAGE_CARD_NAME,0));
 assert(tf1_usage_consume(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_OK);
 turn=100;assert(tf1_usage_consume_this_turn(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_OK);
 assert(!tf1_usage_is_available_this_turn(&a,TF1_USAGE_CARD_NAME,1));
 ++turn;assert(tf1_usage_is_available_this_turn(&a,TF1_USAGE_CARD_NAME,1));
 assert(!tf1_usage_is_available(&a,TF1_USAGE_CARD_NAME,1));
 assert(tf1_usage_consume_this_turn(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_OK);
 assert(tf1_usage_consume_this_turn(&a,TF1_USAGE_CARD_NAME,1)==TF1_STATUS_TARGET_UNAVAILABLE);
 ++turn;assert(tf1_usage_consume_this_turn(&a,TF1_USAGE_PHYSICAL_CARD,1)==TF1_STATUS_OK);
 assert(!tf1_usage_is_available_this_turn(&a,TF1_USAGE_PHYSICAL_CARD,1));
 ++turn;assert(tf1_usage_is_available_this_turn(&a,TF1_USAGE_PHYSICAL_CARD,1));
 a.source_event=0;b=a;b.card_id=4347;
 assert(tf1_usage_group_available(&a,4349,1,1));
 assert(tf1_usage_group_consume(&a,4349,1,1)==TF1_STATUS_OK);
 assert(!tf1_usage_group_available(&b,4349,1,1));
 assert(tf1_usage_group_available(&b,4350,1,1));
 b.source_event=1;assert(tf1_usage_group_available(&b,4349,1,1));b.source_event=0;
 ++turn;assert(tf1_usage_group_available(&b,4349,1,1));
 assert(!tf1_usage_group_available(&b,0,1,1));
 assert(tf1_usage_group_consume(&b,0,1,1)==TF1_STATUS_INVALID_ARGUMENT);
 return 0;
}
