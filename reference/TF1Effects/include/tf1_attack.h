#ifndef TF1_ATTACK_H
#define TF1_ATTACK_H
#include "tf1_relations.h"
Tf1Status effect_prevent_attack_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *);
void tf1_attack_backend_forget(void);
int tf1_attack_gate(int player,int position);
#endif
