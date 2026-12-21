#ifndef TF1_RESTRICTIONS_H
#define TF1_RESTRICTIONS_H
#include "tf1_relations.h"
typedef enum Tf1Restriction {
 TF1_RESTRICT_MANUAL_POSITION=0,
 TF1_RESTRICT_RELEASE,
 TF1_RESTRICT_EFFECT_DESTRUCTION,
 TF1_RESTRICT_CONTROL_CHANGE,
 TF1_RESTRICT_TARGETING,
 TF1_RESTRICT_BANISH,
 TF1_RESTRICTION_COUNT
} Tf1Restriction;
/* Monster only, native class2 lifetime. Intercepts the named native legality
 * gate; does not claim protection from commands bypassing that gate.
 * RELEASE covers both tribute and other release eligibility checks.
 * DESTRUCTION covers E8290 mode1 only. TARGETING is not effect immunity.
 * Native source applicability/lifetime remain in force. Live validation pending. */
Tf1Status effect_restrict_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *,Tf1Restriction);
void tf1_restrictions_backend_forget(void);
int tf1_restrict_position_gate(int,int);
int tf1_restrict_release_gate(int,int,int);
int tf1_restrict_destruction_gate(Tf1EffectContext *,int,int,int);
int tf1_restrict_control_gate(int,int);
int tf1_restrict_banish_gate(int,int);
int tf1_restrict_target_gate(Tf1EffectContext *,int,int);
#endif
