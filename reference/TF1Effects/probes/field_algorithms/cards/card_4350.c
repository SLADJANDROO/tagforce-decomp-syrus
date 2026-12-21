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
static int gate(Tf1EffectContext *c,int p,int pos){return condition_is_targetable_monster(c,p,pos)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_can_set_monster_facedown(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult r;Tf1Target t;Tf1FieldIdentity live;int level;if(tf1_resolve_native_input(c,TF1_INPUT_DIE,get_effect_controller(c),&r)!=TF1_STATUS_OK)return 0;if(!r.ready)return (int)r.next_phase;if(get_revalidated_target(c,0,&t)!=TF1_STATUS_OK||tf1_capture_field_identity(t.player,t.position,&live)!=TF1_STATUS_OK)return 0;level=get_card_base_level(live.card_id);if(level<1)return 0;if((unsigned)level<=r.value)(void)effect_send_to_graveyard(c,t);else (void)effect_set_monster_facedown(c,&live);return 0;}
TF1_CARD_PROGRAM(4350,probe,TF1_CARD_ORIGINAL_GROUP_4350,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4350,"Hinotama: die threshold routes chosen Monster GY or face-down",programs);
