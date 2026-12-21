#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"

#include "tf1_monster_tools.h"
static int conditions(Tf1EffectContext *c,int q){(void)q;return condition_can_pay_source_counters(c,1,0)?2:0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int gate(Tf1EffectContext *c,int player,int pos){return player==get_effect_controller(c)&&condition_is_targetable_monster(c,player,pos)&&get_field_face_state(player,pos)==TF1_FACE_STATE_UP;}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1Target chosen;Tf1FieldIdentity target;if(get_revalidated_target(c,0,&chosen)==TF1_STATUS_OK&&tf1_capture_field_identity(chosen.player,chosen.position,&target)==TF1_STATUS_OK)(void)effect_grant_direct_attack_400_until_end_turn(c,&target);return 0;}
TF1_CARD_PROGRAM(5648,direct,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={direct};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White Magician: pay1 counter grant own Monster direct attack fixed400 policy",programs);
