#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_capability_extensions.h"
#include "tf1_authoring_protocols.h"
#include "tf1_relations.h"
#include "tf1_monster_tools.h"
#include "tf1_stat_formula_backend.h"
#include "tf1_position.h"
static int gate(Tf1EffectContext *c,int p,int pos){return p==get_effect_controller(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
#include "tf1_invocation.h"
static int conditions(Tf1EffectContext *c,int q){return tf1_stat_formula_backend_has_provider(5649,TF1_STAT_SOURCE_CONTINUOUS)&&condition_can_pay_source_counters(c,1,0)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return cost_pay_source_counters(c,1,0);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target chosen;Tf1FieldIdentity source,target,old;void *mem;unsigned pos;int player;(void)p;
 if(condition_effect_is_negated(c)){tf1_invocation_end(c);return 0;}
 if(tf1_authoring_resolution_phase()==0x80){if(tf1_capture_effect_source_identity(c,&source)!=TF1_STATUS_OK||tf1_invocation_begin(c,sizeof source,&mem)!=TF1_STATUS_OK)return 0;*(Tf1FieldIdentity *)mem=source;
 for(player=0;player<2;++player)for(pos=0;pos<5;++pos)if(tf1_capture_field_identity(player,pos,&old)==TF1_STATUS_OK)(void)effect_remove_source_bound_records(&source,&old);
 return 0x7F;}
 if(tf1_authoring_resolution_phase()==0x7F&&tf1_invocation_get(c,sizeof source,&mem)==TF1_STATUS_OK){source=*(Tf1FieldIdentity *)mem;if(get_revalidated_target(c,0,&chosen)==TF1_STATUS_OK&&tf1_capture_field_identity(chosen.player,chosen.position,&target)==TF1_STATUS_OK)(void)effect_attach_continuous_source(c,&source,&target);}
 tf1_invocation_end(c);return 0;}

TF1_CARD_PROGRAM(5649,probe,TF1_CARD_ORIGINAL_GROUP_5649,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(5649,"Skilled Dark: replace own continuous assignment, preserving other physical sources",programs);
