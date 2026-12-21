#ifndef TF1_POSITION_H
#define TF1_POSITION_H
#include "tf1_relations.h"
/* Original Book of Moon operation. Snapshot must identify a live face-up
 * Monster Zone instance. Native applicability, exceptions, animations and
 * position/event routing remain authoritative. OK means call dispatched,
 * not that the monster changed position. Pass the actual callback context. */
Tf1Status effect_set_monster_facedown(Tf1EffectContext *context,
    const Tf1FieldIdentity *target);
/* Shared selection gate: live face-up Monster, known non-Token kind. */
int condition_can_set_monster_facedown(Tf1EffectContext *context, int player, int position);
/* Native face-up reveal via C2038(ctx,player,position,1). Not a manual
 * Flip Summon and not a promise that every Flip effect will be admitted. */
Tf1Status effect_reveal_monster(Tf1EffectContext *context, const Tf1FieldIdentity *target);
/* Force a face-up Monster into Attack(1) or Defense(0). Uses native
 * C24E4(context,player,position,faceXor0,notification1) only when a toggle is needed, not manual position action. */
Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *,const Tf1FieldIdentity *,int attack);
/* Current battle state: Defense1, Attack0; invalid/unavailable=-1. */
int get_monster_battle_state(int player,int position);
#endif
