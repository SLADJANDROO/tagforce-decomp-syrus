#ifndef TF1_DYNAMIC_FORMULA_PROBE_H
#define TF1_DYNAMIC_FORMULA_PROBE_H
#include "tf1_stat_formula_backend.h"
/* Count occupied Monster Zones on both fields, including face-down cards.
 * Capture is a bounded RAM-only read: no commands, stat queries or kernel calls. */
static Tf1Status probe_shadow_formula(const Tf1StatFormulaInput *input,
    const void *parameters, Tf1StatDelta *out)
{
    unsigned count = 0;
    int player, position;
    (void)parameters;
    if (!input || !out || input->provider_card_id != 4675
        || input->kind != TF1_STAT_SOURCE_CONTINUOUS)
        return TF1_STATUS_INVALID_ARGUMENT;
    for (player = 0; player < 2; ++player) {
        for (position = 0; position < TF1_FIELD_MONSTER_POSITION_COUNT; ++position) {
            Tf1FieldIdentity identity;
            Tf1Status status = tf1_capture_field_identity(player, position, &identity);
            if (status == TF1_STATUS_OK) ++count;
            else if (status != TF1_STATUS_TARGET_UNAVAILABLE) return status;
        }
    }
    *out = (Tf1StatDelta){(int)count * 200, -(int)count * 100};
    return TF1_STATUS_OK;
}
static const Tf1StatFormulaProvider probe_formula_providers[] = {
    {4675, TF1_STAT_SOURCE_CONTINUOUS, probe_shadow_formula, NULL}
};
static const Tf1StatFormulaPlan probe_formula_plan = {probe_formula_providers, 1};
#endif
