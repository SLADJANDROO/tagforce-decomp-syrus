#ifndef TF1_COUNTERS_H
#define TF1_COUNTERS_H
#include "tf1_relations.h"
/* Native default counter channel0. Capacity/type eligibility and saturation
 * stay native. Signed delta in -32768..32767, excluding0. Dispatch only. */
Tf1Status effect_change_native_counters(Tf1EffectContext *,const Tf1FieldIdentity *,int delta);
int get_native_counter_capacity(uint16_t card_id);
int get_native_counter_count(int player,int position);
/* All-or-none preflight for one default-channel transfer request. Both copies
 * must be face-up, distinct; destination capacity is checked before either
 * command. Native commands remain authoritative: OK is dispatch, not receipt.
 * No rollback if another native operation intervenes after queuing. */
int condition_can_transfer_native_counters(const Tf1FieldIdentity *,const Tf1FieldIdentity *,unsigned count);
Tf1Status effect_transfer_native_counters(Tf1EffectContext *,const Tf1FieldIdentity *,const Tf1FieldIdentity *,unsigned count);
#endif
