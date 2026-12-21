#ifndef TF1_CONTROL_H
#define TF1_CONTROL_H
#include "tf1_relations.h"
/* Native temporary-control record policy used by original card4817.
 * This is one audited native policy, not arbitrary ownership/duration rules.
 * OK means requested, not control transferred. Native eligibility/restore and
 * restrictions remain authoritative; exact runtime lifecycle is live pending. */
Tf1Status effect_request_temporary_control(Tf1EffectContext *context,
    const Tf1FieldIdentity *target);
/* Read-only eligibility including opposing instance, free own Monster Zone
 * and native E7B58 control gate. Returns 0 on unavailable/invalid state. */
int condition_can_take_control(Tf1EffectContext *context, int player, int position);
/* Native class5 FOREVER self-bound policy: no End Turn expiry and no live
 * dependency on the authoring source. Not a change of ownership. Native
 * leaving-field cleanup and later control overrides remain authoritative;
 * covering/reveal and stacked policies require separate live validation. */
Tf1Status effect_request_persistent_control(Tf1EffectContext *,const Tf1FieldIdentity *);
#endif
