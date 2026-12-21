#ifndef TF1_CONTINUOUS_FORMULA_PROBE_H
#define TF1_CONTINUOUS_FORMULA_PROBE_H
#include "tf1_stat_formula_backend.h"
/* Preserve native Shadow Spell admission, target and source records.
 * Only replace its numeric continuous contribution. */
static Tf1Status probe_shadow_formula(const Tf1StatFormulaInput *input,
    const void *parameters, Tf1StatDelta *out)
{
    (void)parameters;
    if (!input || !out || input->provider_card_id != 4675
        || input->kind != TF1_STAT_SOURCE_CONTINUOUS)
        return TF1_STATUS_INVALID_ARGUMENT;
    *out = (Tf1StatDelta){500, 300};
    return TF1_STATUS_OK;
}
static const Tf1StatFormulaProvider probe_formula_providers[] = {
    {4675, TF1_STAT_SOURCE_CONTINUOUS, probe_shadow_formula, NULL}
};
static const Tf1StatFormulaPlan probe_formula_plan = {probe_formula_providers, 1};
#endif
