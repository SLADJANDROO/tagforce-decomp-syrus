#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_DECK)>=4&&condition_can_mill_top_deck_cost(c,3);}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_mill_top_deck(c,3);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(!condition_effect_is_negated(c))effect_draw(c,1);return 0;}
TF1_CARD_PROGRAM(4348,mill_cost,TF1_CARD_ORIGINAL_GROUP_4348,targets,conditions,cost,NULL,resolve);
static const Tf1Effect programs[]={mill_cost};
TF1_CARD_REGISTER_PROGRAMS(4348,"Dian Keto: mill3 as activation cost then draw1",programs);
