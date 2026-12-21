#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult input;int n;if(tf1_resolve_declare_card_name(c,&input)!=TF1_STATUS_OK)return 0;if(!input.ready)return (int)input.next_phase;n=get_named_card_count_in_zone(get_effect_controller(c),TF1_ZONE_GRAVEYARD,(uint16_t)input.value);if(n>=0)(void)effect_mill_top_deck(c,get_effect_opponent(c),1u+(n>4?4u:(unsigned)n));return 0;}
TF1_CARD_PROGRAM(4347,named_formula,TF1_CARD_ORIGINAL_GROUP_4347,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={named_formula};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of Pure: declare name then mill opponent1 plus own GY matching copies max5",programs);
