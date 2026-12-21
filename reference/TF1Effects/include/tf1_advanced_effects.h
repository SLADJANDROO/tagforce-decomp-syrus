#ifndef TF1_ADVANCED_EFFECTS_H
#define TF1_ADVANCED_EFFECTS_H
#include "tf1_relations.h"
/* Native current-stat layer, distinct from additive deltas or printed stats.
 * SET consumes previously collected accumulators; HALF/DOUBLE consume the
 * current accumulator groups at the native transform layer. Later records can
 * still modify the result. Native copy guards and clamping remain in force. */
typedef enum Tf1StatTransform {TF1_SET_CURRENT_ATK,TF1_SET_CURRENT_DEF,
 TF1_HALF_CURRENT_ATK,TF1_DOUBLE_CURRENT_ATK,TF1_HALF_CURRENT_DEF,TF1_SWAP_CURRENT_STATS,TF1_STAT_TRANSFORM_COUNT} Tf1StatTransform;
Tf1Status effect_transform_stats_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *,Tf1StatTransform,unsigned value);
/* Distinct native attack protocols, not a single generic attack counter.
 * Explicit temporary records only; NO automatic passive installation.
 * Other custom attack policies on the same recipient are rejected. Applying
 * a protocol after attacks already occurred does not reconstruct missing
 * history. Do not combine with intrinsic multi-attack monsters or other
 * attack-number effects: precedence is not provided by this API. */
typedef enum Tf1BattlePolicy {TF1_BATTLE_SURVIVE_DESTRUCTION,
 TF1_BATTLE_ATTACK_EACH_MONSTER,TF1_BATTLE_ATTACK_PER_EQUIPMENT,
 TF1_BATTLE_ATTACK_PER_SAME_NAME_GY,TF1_BATTLE_MAX_MONSTER_ATTACKS,
 TF1_BATTLE_POLICY_COUNT} Tf1BattlePolicy;
Tf1Status effect_grant_battle_policy_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *,Tf1BattlePolicy,unsigned maximum);
int tf1_advanced_battle_restore(void);
void tf1_advanced_battle_forget(void);
#endif
