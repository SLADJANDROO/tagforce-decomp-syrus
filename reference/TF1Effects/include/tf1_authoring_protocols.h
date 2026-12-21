#ifndef TF1_AUTHORING_PROTOCOLS_H
#define TF1_AUTHORING_PROTOCOLS_H
#include "tf1_relations.h"
#include "tf1_modes.h"
/* Additional NORMAL Summon, not Special Summon. Hand serial is re-resolved;
 * native provider handles summon/tribute legality. No forced success/history.
 * Standalone resolver reserves operand4, propagate its native return. */
int tf1_authoring_resolution_phase(void);
unsigned candidates_add_normal_summon_hand(int player,int set);
int condition_can_normal_summon_selected(Tf1EffectContext *,unsigned operand,int set);
int tf1_resolve_normal_summon_selected(Tf1EffectContext *,unsigned operand,int set);
/* Non-Field Spell or Trap -> empty own S/T slot, face down, native placement.
 * No shuffle, no activation permission bypass, no Ancient Gear Drill lock. */
Tf1Status effect_set_selected_spell_trap(Tf1EffectContext *,unsigned,Tf1OffFieldZone);
Tf1Status effect_reveal_selected_off_field(Tf1EffectContext *,unsigned,Tf1OffFieldZone);
/* Ordered mode sequence. Distinct or repeated choices, 1..4 picks from2..4.
 * Same immutable descriptor across resumes; cells2/3/4 reserved, <=2 refs.
 * Native labels only. Result.packed has 2 bits per selected option in order. */
typedef struct Tf1OrderedModes {unsigned ready,next_phase,count,packed;} Tf1OrderedModes;
Tf1Status tf1_resolve_ordered_modes(Tf1EffectContext *,const Tf1ModeMenu *,unsigned enabled,unsigned required,int repeat,Tf1OrderedModes *);
/* Source-bound native class7 rule, explicit invocation only. Backend provider
 * registration must already exist for the source ID. Source may differ from
 * effect source; both identities checked; native source dependency retained. */
Tf1Status effect_attach_continuous_source(Tf1EffectContext *,const Tf1FieldIdentity *source,const Tf1FieldIdentity *target);
/* Complete preflight, including aggregation of duplicate resource debits.
 * A successful return means all native cost requests were dispatched, not a
 * transaction receipt or rollback. Failure reports queued components. */
typedef enum Tf1PaymentKind {TF1_PAY_DECK_MILL,TF1_PAY_FIELD_COUNTERS} Tf1PaymentKind;
typedef struct Tf1PaymentAtom {Tf1PaymentKind kind;unsigned amount;Tf1FieldIdentity resource;} Tf1PaymentAtom;
typedef struct Tf1PaymentReport {unsigned requested,dispatched;} Tf1PaymentReport;
int tf1_payment_plan_available(Tf1EffectContext *,const Tf1PaymentAtom *,unsigned count);
Tf1Status tf1_pay_plan(Tf1EffectContext *,const Tf1PaymentAtom *,unsigned count,Tf1PaymentReport *);
/* FIELD candidate callback + card-owned off-field enumerator must both exist.
 * First choose one field target, then one off-field card, preserving BOTH
 * native CardRefs. Reserves cell4 during selection, releases it when complete. */
int tf1_select_field_then_off_field(Tf1EffectContext *,Tf1EffectContext *);
typedef struct Tf1PaymentAlternative {const Tf1PaymentAtom *atoms;unsigned count;} Tf1PaymentAlternative;
/* Select first fully feasible alternative (1..8); never mixes resources from
 * different plans, never dispatches here. Revalidate with tf1_pay_plan at cost. */
Tf1Status tf1_choose_payment_alternative(Tf1EffectContext *,const Tf1PaymentAlternative *,unsigned count,unsigned *chosen);
#endif
