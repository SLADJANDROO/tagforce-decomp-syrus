#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
#include "tf1_advanced_effects.h"
#include "tf1_modes.h"
#include "tf1_stats.h"
#include "tf1_monster_tools.h"
#include "tf1_usage.h"
#include "tf1_stat_formula_backend.h"
#include "../provider.h"
static int gate(Tf1EffectContext *c,int p,int pos){return pos<5&&!(p==(int)(c->source_event&1u)&&pos==(int)((c->source_event>>1)&31u))&&p==get_effect_controller(c)&&condition_is_targetable_monster(c,p,pos)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP;}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int conditions(Tf1EffectContext *c,int q){return tf1_equipment_formula_ready()&&condition_can_pay_source_counters(c,1,0)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target chosen;Tf1FieldIdentity t;(void)p;if(condition_effect_is_negated(c))return 0;if(get_revalidated_target(c,0,&chosen)!=TF1_STATUS_OK||tf1_capture_field_identity(chosen.player,chosen.position,&t)!=TF1_STATUS_OK)return 0;Tf1FieldIdentity source;if(tf1_equipment_formula_ready()&&tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK)(void)effect_attach_card_relation(c,&source,&t,TF1_RELATION_EQUIPMENT);return 0;}
TF1_CARD_PROGRAM(5649,probe,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark: custom Equipment relation contribution650 DEF",programs);
