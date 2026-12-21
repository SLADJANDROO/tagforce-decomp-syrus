#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_capability_extensions.h"
#include "tf1_authoring_protocols.h"
#include "tf1_relations.h"
#include "tf1_monster_tools.h"
#include "tf1_stat_formula_backend.h"
#include "tf1_position.h"
static int gate(Tf1EffectContext *c,int p,int pos){Tf1FieldIdentity s;return tf1_capture_effect_source_identity(c,&s)==TF1_STATUS_OK&&p==s.player&&pos<5&&pos!=s.position&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int conditions(Tf1EffectContext *c,int q){return tf1_equipment_formula_ready()&&condition_can_pay_source_counters(c,1,0)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target chosen;Tf1FieldIdentity t;(void)p;if(condition_effect_is_negated(c))return 0;if(get_revalidated_target(c,0,&chosen)!=TF1_STATUS_OK||tf1_capture_field_identity(chosen.player,chosen.position,&t)!=TF1_STATUS_OK)return 0;Tf1FieldIdentity s;if(tf1_capture_effect_source_identity(c,&s)==TF1_STATUS_OK)(void)effect_attach_card_relation(c,&s,&t,TF1_RELATION_UNION);return 0;}

TF1_CARD_PROGRAM(5648,probe,TF1_CARD_ORIGINAL_GROUP_5648,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5648,"Skilled White: class11 Union contribution450 ATK",programs);
