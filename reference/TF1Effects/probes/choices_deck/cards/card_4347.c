#include "tf1_card_program.h"
#include "tf1_exchange.h"
static int own_source(Tf1EffectContext *c,Tf1FieldIdentity *out)
{int p=get_effect_controller(c),pos,count=0;for(pos=0;pos<5;++pos)if(get_field_card_id(p,pos)){++count;if(tf1_capture_field_identity(p,pos,out)!=TF1_STATUS_OK)return 0;}return count==1&&condition_can_exchange_control(c,out->player,out->position);}
static int gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_opponent(c)&&condition_is_targetable_monster(c,p,pos)&&condition_can_exchange_control(c,p,pos);}
TF1_CARD_TARGETS_FIELD_STATE(targets,gate,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){Tf1FieldIdentity s;return own_source(c,&s)&&tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target t;Tf1FieldIdentity a,b;(void)p;if(own_source(c,&a)&&get_revalidated_target(c,0,&t)==TF1_STATUS_OK&&tf1_capture_field_identity(t.player,t.position,&b)==TF1_STATUS_OK)(void)effect_exchange_monster_control(c,&a,&b);return 0;}
TF1_CARD_PROGRAM(4347,exchange,TF1_CARD_ORIGINAL_GROUP_4347,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={exchange};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: exchange unique own monster with chosen opponent monster",programs);
