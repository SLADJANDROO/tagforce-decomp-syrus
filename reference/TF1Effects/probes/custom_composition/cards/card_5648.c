#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_composition_tools.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"

static unsigned price(Tf1EffectContext *c){return tf1_monster_count_counter_price(c,3);}
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,price(c),0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_prepare_monster_count_counter_cost(c,3);}
static int gate(Tf1EffectContext *c,int p,int pos){return p==get_effect_controller(c)&&condition_is_targetable_monster(c,p,pos)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP;}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1Target chosen;Tf1FieldIdentity target;unsigned n=tf1_get_paid_count_counter_cost(c);if(n<1||n>3)return 0;tf1_clear_count_counter_cost(c);if(get_revalidated_target(c,0,&chosen)==TF1_STATUS_OK&&tf1_capture_field_identity(chosen.player,chosen.position,&target)==TF1_STATUS_OK){(void)effect_modify_stats_until_end_turn(c,&target,TF1_STAT_ATTACK,150*(int)n);(void)effect_modify_stats_until_end_turn(c,&target,TF1_STAT_DEFENSE,250*(int)n);}return 0;}
TF1_CARD_PROGRAM(5648,variable_cost,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={variable_cost};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White: pay own Monster count max3 counters scaled stats to selected own Monster",programs);
