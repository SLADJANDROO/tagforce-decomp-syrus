#include "tf1_card_program.h"
#include "tf1_monster_rules.h"
static int gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_controller(c)&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target t;Tf1FieldIdentity identity;(void)p;
 if(get_revalidated_target(c,0,&t)==TF1_STATUS_OK&&tf1_capture_field_identity(t.player,t.position,&identity)==TF1_STATUS_OK)
 {(void)effect_apply_monster_rule_until_end_turn(c,&identity,TF1_MONSTER_TWO_ATTACKS);}
 return 0;}
TF1_CARD_PROGRAM(4346,rule,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={rule};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: two attacks until End Turn",programs);
