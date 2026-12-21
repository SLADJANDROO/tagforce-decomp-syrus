#ifndef TF1_STATS_H
#define TF1_STATS_H
#include "tf1_relations.h"
typedef enum Tf1Stat { TF1_STAT_ATTACK, TF1_STAT_DEFENSE, TF1_STAT_BOTH } Tf1Stat;
/* Additive record with native class-2 End-Turn lifetime. Source-independent;
 * not an Equip modifier, aura or current/original-stat replacement. */
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *context, const Tf1FieldIdentity *target,
    Tf1Stat stat, int delta);
/* Native class-3 ONLYFACE record on a currently face-up monster. No automatic
 * passive installation/reinstallation; native face-down cleanup retires it.
 * Native lifetime is statically audited, not yet runtime-proven for this API. */
Tf1Status effect_modify_stats_while_face_up(Tf1EffectContext *context,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta);
/* Internal backend lifecycle. Bind patches only the audited unknown-key
 * fallback; restore checks ownership. Forget only after module unload. */
int tf1_stat_backend_bind(uint32_t base);
int tf1_stat_backend_restore(void);
void tf1_stat_backend_forget(void);
#endif
