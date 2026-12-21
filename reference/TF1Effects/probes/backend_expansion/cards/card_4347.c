#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_advanced_effects.h"
#include "tf1_monster_tools.h"
#include "tf1_composition_tools.h"
#include "tf1_modes.h"
#include "tf1_stats.h"
#include "tf1_attack.h"
static int gate(Tf1EffectContext *c,int p,int pos){return p==get_effect_controller(c)&&condition_is_targetable_monster(c,p,pos)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP;}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
/* Existing resource labels from native Capsule6706,5BF5C/5C3D0.
 * Texts are borrowed labels, not authored descriptions of this test payload. */
static const Tf1ModeMenu menu={3,{0x1D3,0x1D4,0x1D5}};
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){Tf1Target chosen;Tf1FieldIdentity t;(void)p;if(condition_effect_is_negated(c))return 0;Tf1InputResult r;if(tf1_resolve_distinct_mode_choices(c,&menu,7,2,&r)!=TF1_STATUS_OK)return 0;if(!r.ready)return (int)r.next_phase;if(get_revalidated_target(c,0,&chosen)!=TF1_STATUS_OK||tf1_capture_field_identity(chosen.player,chosen.position,&t)!=TF1_STATUS_OK)return 0;if(r.value&1)(void)effect_modify_stats_until_end_turn(c,&t,TF1_STAT_ATTACK,300);if(r.value&2)(void)effect_modify_stats_until_end_turn(c,&t,TF1_STAT_DEFENSE,500);if(r.value&4)(void)effect_prevent_attack_until_end_turn(c,&t);return 0;}
TF1_CARD_PROGRAM(4347,probe,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul: choose2 DISTINCT out of3 effects with disabled-repeat masks",programs);
