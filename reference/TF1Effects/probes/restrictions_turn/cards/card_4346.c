#include "tf1_card_program.h"
#include "tf1_restrictions.h"
TF1_CARD_TARGETS_FIELD_STATE(targets,condition_is_targetable_monster,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target t;Tf1FieldIdentity identity;(void)p;
 if(get_revalidated_target(c,0,&t)==TF1_STATUS_OK&&tf1_capture_field_identity(t.player,t.position,&identity)==TF1_STATUS_OK)
 { (void)effect_restrict_until_end_turn(c,&identity,TF1_RESTRICT_EFFECT_DESTRUCTION ); }
 return 0;}
TF1_CARD_PROGRAM(4346,restriction,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={restriction};
TF1_CARD_REGISTER_PROGRAMS(4346,"Goblin Secret Remedy: prevent effect destruction until End Turn",programs);
