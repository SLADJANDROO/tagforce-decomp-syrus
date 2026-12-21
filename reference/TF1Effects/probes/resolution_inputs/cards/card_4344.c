#include "tf1_card_program.h"
#include "tf1_resolution_inputs.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)q;return get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_DECK)>0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1InputResult r;(void)p;if(tf1_resolve_native_input(c,TF1_INPUT_COIN,get_effect_controller(c),&r)!=TF1_STATUS_OK)return 0;
 if(!r.ready)return (int)r.next_phase;
 if(r.value)(void)effect_draw(c,1);else (void)effect_mill_top_deck(c,get_effect_controller(c),1);return 0;}
TF1_CARD_PROGRAM(4344,input,TF1_CARD_ORIGINAL_GROUP_4344,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={input};
TF1_CARD_REGISTER_PROGRAMS(4344,"Mooyan Curry: native coin during resolution",programs);
