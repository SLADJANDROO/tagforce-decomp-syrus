#ifndef TF1_FIELD_SET_H
#define TF1_FIELD_SET_H
#include "tf1_relations.h"
typedef enum Tf1MonsterSetAction {
 TF1_SET_DESTROY_TO_GRAVEYARD=0, TF1_SET_RETURN_TO_OWNER_HAND=1,
 TF1_SET_DESTROY_AND_BANISH=2
} Tf1MonsterSetAction;
/* One native mask dispatch, not a loop of independent moves. All snapshots
 * must be unique/live Monster Zone occupants; invalid inputs dispatch nothing.
 * Native protection/replacement may affect only a subset. Output mask uses
 * bit(player*16+position); requested is not a damage/destruction event proof. */
Tf1Status effect_move_monster_set(Tf1EffectContext *,const Tf1FieldIdentity *,unsigned,
 Tf1MonsterSetAction,uint32_t *applied_mask);
/* Native C05F8 -> CMD54 -> D5568/DF794; retains engine RNG/animation. */
Tf1Status effect_shuffle_deck_for_player(int player);
/* Release during resolution, not destruction or a paid activation cost.
 * One native masked operation; identity and release gates preflight each copy.
 * Applied mask means native accepted requests, not final destination receipt. */
int condition_can_release_field_identity(Tf1EffectContext *,const Tf1FieldIdentity *);
Tf1Status effect_release_monster_set(Tf1EffectContext *,const Tf1FieldIdentity *,unsigned count,uint32_t *applied);
#endif
