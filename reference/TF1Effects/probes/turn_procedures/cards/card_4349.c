#include "tf1_card_program.h"
#include "tf1_player_rules.h"
TF1_CARD_TARGETS_NONE(targets);
static int conditions(Tf1EffectContext *c,int q){(void)c;(void)q;return 2;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;(void)effect_skip_next_normal_draw(c,get_effect_opponent(c));return 0;}
TF1_CARD_PROGRAM(4349,rule,TF1_CARD_ORIGINAL_GROUP_4349,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={rule};
TF1_CARD_REGISTER_PROGRAMS(4349,"Sparks: skip opponent next normal draw",programs);
