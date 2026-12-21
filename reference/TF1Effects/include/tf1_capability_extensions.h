#ifndef TF1_CAPABILITY_EXTENSIONS_H
#define TF1_CAPABILITY_EXTENSIONS_H
#include "tf1_relations.h"
/* Field-only, face-up, native class2 lifetime. Level1..12; one custom level
 * grant per target at a time (reject overlapping grants). This replaces the
 * effective field Level, never its printed database or Hand Level. */
Tf1Status effect_set_field_level_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *,unsigned level);
/* Database race1..21. Native effect-order stamp competes with D. Tribe and
 * other timestamped Type policies. Not an Attribute or database modification. */
Tf1Status effect_set_field_type_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *,unsigned type);
/* Recipient-specific piercing at the battle damage consumer; other monsters
 * receive no grant. Native battle damage prevention remains authoritative. */
Tf1Status effect_grant_monster_piercing_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *);
int tf1_capability_extensions_bind(uint32_t base);
int tf1_capability_extensions_restore(void);
void tf1_capability_extensions_forget(void);
#endif
