#ifndef TF1_EXCHANGE_H
#define TF1_EXCHANGE_H
#include "tf1_relations.h"
/* Native eligibility without a free-zone requirement, for occupied swaps. */
int condition_can_exchange_control(Tf1EffectContext *,int player,int position);
/* Both live Monster identities must have opposing controllers. Native class5
 * control records use native policy5162 (Creature Swap), independently of the
 * carrier CardID; the command follows original Creature Swap. Source
 * applicability/eligibility are rechecked before any dispatch; not a general
 * stacked-control policy manager. OK=dispatch, live validation pending. */
Tf1Status effect_exchange_monster_control(Tf1EffectContext *,const Tf1FieldIdentity *,const Tf1FieldIdentity *);
#endif
