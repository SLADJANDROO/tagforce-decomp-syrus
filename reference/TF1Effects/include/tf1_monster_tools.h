#ifndef TF1_MONSTER_TOOLS_H
#define TF1_MONSTER_TOOLS_H
#include "tf1_relations.h"
/* Native source counters as activation cost. Optional self-Release is checked
 * BEFORE either command. All components are queued once in prepare_cost;
 * no generic rollback/transaction or negation refund is promised. */
/* Same check for an already captured policy-source identity; no EffectContext
 * cast or synthetic native event. Actor must control that source. */
int condition_can_pay_field_counter_cost(const Tf1FieldIdentity *,int actor,unsigned count,int release_self);
int condition_can_pay_source_counters(Tf1EffectContext *,unsigned count,int release_self);
/* Captured resource card may differ from the activating source. Actor must
 * control it; face/identity/count/release gates checked before payment. The
 * caller obtains the identity before entering cost; this does not add UI. */
int cost_pay_field_counters(Tf1EffectContext *,const Tf1FieldIdentity *,unsigned count,int release_self);
int cost_pay_source_counters(Tf1EffectContext *,unsigned count,int release_self);
/* Gorgon's Eye policy4799: global effect negation for Defense-position
 * monsters until End Turn. Native exceptions/location rules are retained. */
Tf1Status effect_negate_defense_monsters_until_end_turn(Tf1EffectContext *);
/* Native Eye of Senri inspection UI, top card of opponent Deck, no movement.
 * Use in resolve and propagate result0; native UI suspends scheduler itself.
 * Original5672 enumerator remains authoritative; no shared selector patch. */
int tf1_resolve_inspect_opponent_deck_top(Tf1EffectContext *);
/* Original recruiter optional activation protocol (Mystic Tomato family),
 * preserving pending/accept/decline returns and native Special Summon gate. */
int tf1_prepare_native_recruiter_activation(Tf1EffectContext *,Tf1EffectContext *);
/* Standalone recruit resolution: face-down summon, yield, then shuffle the
 * searched Deck. Reserves operand[4]; supports at most4 other operands. */
int tf1_resolve_facedown_deck_recruit(Tf1EffectContext *,unsigned operand);
#endif
