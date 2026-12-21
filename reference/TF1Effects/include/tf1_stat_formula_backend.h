#ifndef TF1_STAT_FORMULA_BACKEND_H
#define TF1_STAT_FORMULA_BACKEND_H
#include "tf1_stat_formula.h"
/* Internal opt-in consumer for existing continuous-class records (6..9).
 * Replaces matched native per-provider calculation, preserving native tail.
 * Plan arrays/parameters must remain immutable/alive until restore/unload.
 * At least one Continuous provider is required by this binder; the same plan
 * may include Equipment/Union providers consumed by the separate Eq bridge. */
int tf1_stat_formula_backend_bind(uint32_t base, const Tf1StatFormulaPlan *plan);
int tf1_stat_formula_backend_restore(void);
void tf1_stat_formula_backend_forget(void);
/* Called only by the audited bridge after native source eligibility checks. */
int tf1_stat_continuous_dispatch(int source_player, int source_position,
    int target_player, int target_position, unsigned provider_id, Tf1StatDelta *out);
int tf1_stat_equipment_dispatch(int,int,int,int,unsigned,Tf1StatDelta *,unsigned native_class);
int tf1_stat_formula_backend_has_provider(uint16_t,Tf1StatSourceKind);
int tf1_equipment_formula_bind(uint32_t base);
int tf1_equipment_formula_ready(void);
int tf1_equipment_formula_restore(void);
void tf1_equipment_formula_forget(void);
#endif
