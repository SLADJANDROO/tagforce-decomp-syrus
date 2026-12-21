#ifndef TF1_STAT_FORMULA_H
#define TF1_STAT_FORMULA_H
#include "tf1_relations.h"
typedef enum Tf1StatSourceKind {
    TF1_STAT_SOURCE_CONTINUOUS = 0,
    TF1_STAT_SOURCE_EQUIPMENT = 1,
    TF1_STAT_SOURCE_UNION = 2
} Tf1StatSourceKind;
typedef struct Tf1StatDelta { int attack, defense; } Tf1StatDelta;
typedef struct Tf1StatFormulaInput {
    Tf1FieldIdentity source, target;
    Tf1StatSourceKind kind;
    uint16_t provider_card_id; /* engine's effective provider ID, may differ from physical source */
} Tf1StatFormulaInput;
/* Read-only calculation; no native commands, state mutation or recursive stat
 * queries. Zero deltas express a condition that currently contributes nothing. */
typedef Tf1Status (*Tf1StatFormulaCallback)(const Tf1StatFormulaInput *,
    const void *parameters, Tf1StatDelta *delta);
typedef struct Tf1StatFormulaProvider {
    uint16_t card_id;
    Tf1StatSourceKind kind;
    Tf1StatFormulaCallback calculate;
    const void *parameters;
} Tf1StatFormulaProvider;
typedef struct Tf1StatFormulaPlan {
    const Tf1StatFormulaProvider *providers;
    unsigned count;
} Tf1StatFormulaPlan;
/* Sorted by (card_id,kind), unique, immutable for the plan's lifetime. Failed
 * initialization leaves the plan unchanged. This does not install a hook. */
Tf1Status tf1_stat_formula_plan_init(Tf1StatFormulaPlan *plan,
    const Tf1StatFormulaProvider *providers, unsigned count);
/* Distinguishes an absent provider (vanilla fallback) from a matched formula
 * returning zero deltas. Result is borrowed from the initialized plan. */
const Tf1StatFormulaProvider *tf1_find_stat_formula_provider(
    const Tf1StatFormulaPlan *plan, Tf1StatSourceKind kind, uint16_t provider_card_id);
/* Backend calculation helper; native eligibility/record class mapping and
 * application/combination into stat layers are still separate integration.
 * Missing provider yields zero deltas; failure leaves output unchanged. */
Tf1Status tf1_evaluate_source_stat_formula(const Tf1StatFormulaPlan *plan,
    Tf1StatSourceKind kind, uint16_t provider_card_id, const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *target, Tf1StatDelta *delta);
#endif
