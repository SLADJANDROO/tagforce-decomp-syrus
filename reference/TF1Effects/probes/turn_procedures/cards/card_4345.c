#include "tf1_card_program.h"
#include "tf1_native_procedures.h"
TF1_CARD_TARGETS_FIELD_STATE(targets,condition_can_banish_until_next_standby,NULL,NULL,TF1_FIELD_FACE_UP);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{
    Tf1Target t;
    Tf1FieldIdentity id;
    (void)p;
    if(get_revalidated_target(c,0,&t)==TF1_STATUS_OK &&
       tf1_capture_field_identity(t.player,t.position,&id)==TF1_STATUS_OK)
        (void)effect_banish_until_next_standby(c,&id);
    return 0;
}
TF1_CARD_PROGRAM(4345,delayed,TF1_CARD_ORIGINAL_GROUP_4345,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={delayed};
TF1_CARD_REGISTER_PROGRAMS(4345,"Red Medicine: banish own monster until next own Standby",programs);
