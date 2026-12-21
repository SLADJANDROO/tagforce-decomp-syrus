#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_field_algorithms.h"
#include "tf1_composition_tools.h"
#include "tf1_field_set.h"
#include "tf1_deck_tools.h"
#include "tf1_position.h"
#include "tf1_stats.h"
#include "tf1_resolution_inputs.h"
#include "tf1_expansion_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_counters.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult r;int own,foe;Tf1FieldIdentity list[10];unsigned n;uint32_t mask;Tf1MonsterQuery q={1,1,-1,0};if(tf1_resolve_declare_card_name(c,&r)!=TF1_STATUS_OK)return 0;if(!r.ready)return (int)r.next_phase;own=get_named_card_count_in_zone(get_effect_controller(c),TF1_ZONE_GRAVEYARD,(uint16_t)r.value);foe=get_named_card_count_in_zone(get_effect_opponent(c),TF1_ZONE_GRAVEYARD,(uint16_t)r.value);if(own<0||foe<0||own==foe)return 0;q.sides=own>foe?1:2;if(tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK&&n)(void)effect_move_monster_set(c,list,n,TF1_SET_RETURN_TO_OWNER_HAND,&mask);return 0;}
TF1_CARD_PROGRAM(4347,probe,TF1_CARD_ORIGINAL_GROUP_4347,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul: compare declared-name GY counts and return richer side army",programs);
