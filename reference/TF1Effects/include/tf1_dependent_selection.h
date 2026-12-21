#ifndef TF1_DEPENDENT_SELECTION_H
#define TF1_DEPENDENT_SELECTION_H
#include "tf1_relations.h"

/* Ordered pair of DISTINCT physical FIELD cards. Unlike independent roles,
 * the predicate for role1 receives the accepted role0 identity. Pure queries:
 * no commands, context mutation, recursion into this selector or retained
 * pointers. The plan is immutable across callbacks; no cost-added operands.
 * Face/zone/targetability restrictions belong to the predicate. */
typedef int (*Tf1DependentFieldGate)(Tf1EffectContext *context, unsigned role,
    const Tf1FieldIdentity *prefix, const Tf1FieldIdentity *candidate);
typedef struct Tf1DependentFieldPlan {
    Tf1DependentFieldGate accepts;
} Tf1DependentFieldPlan;

/* Feasibility searches complete pairs, not independent per-role matches.
 * At most22 physical field candidates; no global/static selection memory. */
int tf1_dependent_field_available(const Tf1DependentFieldPlan *, Tf1EffectContext *);
/* During selection, excludes first choices with no legal continuation.
 * At a complete pair, accepts only its members if the whole pair still holds. */
int tf1_dependent_field_accept(const Tf1DependentFieldPlan *, Tf1EffectContext *, int player, int position);
/* 0 pending,1 complete,-1 invalid/stale/no completion. Native CardRefs survive
 * the yield between choices. No permanent selector hook or source-ID change. */
int tf1_select_dependent_field(const Tf1DependentFieldPlan *, Tf1EffectContext *, Tf1EffectContext *previous);
/* Re-resolves BOTH native references and rechecks ordered relation at current
 * state before publishing either result. Output unchanged on failure. Later
 * commands still have native applicability; this is not atomic movement. */
Tf1Status tf1_get_dependent_field_pair(const Tf1DependentFieldPlan *, Tf1EffectContext *, Tf1FieldIdentity out[2]);
#endif
