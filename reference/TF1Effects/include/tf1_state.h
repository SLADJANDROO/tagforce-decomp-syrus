#ifndef TF1_STATE_H
#define TF1_STATE_H
#include "tf1_relations.h"
typedef struct Tf1EffectiveMonsterState {
 int attack,defense,level,type,attribute;
} Tf1EffectiveMonsterState;
/* Native full calculation, not database/base values. Field face-up Monsters
 * only. Snapshot at this instant; output unchanged on failure/stale identity.
 * Not callable recursively from a stat/formula provider. */
Tf1Status tf1_read_effective_monster_state(const Tf1FieldIdentity *,Tf1EffectiveMonsterState *);
#endif
