#ifndef TF1_MONSTER_RULES_H
#define TF1_MONSTER_RULES_H
#include "tf1_relations.h"
typedef enum Tf1MonsterRule {
 TF1_MONSTER_SWAP_ORIGINAL_STATS=0,
 TF1_MONSTER_HALVE_ORIGINAL_ATTACK,
 TF1_MONSTER_TWO_ATTACKS,
 TF1_MONSTER_DRAGON_TYPE,
 TF1_MONSTER_RULE_COUNT
} Tf1MonsterRule;
/* Native class2 policies, face-up Monster only; dispatch, not outcome.
 * Swaps original stat layer (Shield & Sword), halves original ATK using
 * Shrink's native rounding/layers, grants Double Attack's native second
 * attack, or treats as Dragon via D. Tribe with native timestamp priority.
 * Not generic stat arithmetic/type selection or additional-attack stacking.
 * Native cleanup/applicability remain authoritative. User confirmed the
 * monster_rules_probe paths on16 October2026; this does not certify every
 * interaction or arbitrary type/stat policies. */
Tf1Status effect_apply_monster_rule_until_end_turn(Tf1EffectContext *,
    const Tf1FieldIdentity *,Tf1MonsterRule);
#endif
