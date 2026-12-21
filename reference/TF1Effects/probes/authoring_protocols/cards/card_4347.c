#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
#include "tf1_advanced_effects.h"
#include "tf1_usage.h"
#include "../provider.h"
static int gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_controller(c)&&pos<5&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static const Tf1ModeMenu menu={2,{0x1D3,0x1D4}};
static int conditions(Tf1EffectContext *c,int q){return tf1_usage_group_available(c,AUTHORING_SHARED_GROUP,1,1)?tf1_card_check_selection(&targets,c,q,NULL):0;}
static int cost(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_usage_group_consume(c,AUTHORING_SHARED_GROUP,1,1)==TF1_STATUS_OK?1:-1;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1OrderedModes result;Tf1Target chosen;Tf1FieldIdentity target;unsigned i;(void)p;
 if(condition_effect_is_negated(c))return 0;
 if(tf1_resolve_ordered_modes(c,&menu,3,2,0,&result)!=TF1_STATUS_OK)return 0;
 if(!result.ready)return result.next_phase;
 if(get_revalidated_target(c,0,&chosen)!=TF1_STATUS_OK||tf1_capture_field_identity(chosen.player,chosen.position,&target)!=TF1_STATUS_OK)return 0;
 for(i=0;i<result.count;++i)(void)effect_transform_stats_until_end_turn(c,&target,((result.packed>>(2*i))&3u)?TF1_SWAP_CURRENT_STATS:TF1_HALF_CURRENT_ATK,0);
 return 0;}
TF1_CARD_PROGRAM(4347,probe,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,cost,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul: ordered distinct choices; order changes calculation; group shared with Curry",programs);
