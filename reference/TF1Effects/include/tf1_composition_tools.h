#ifndef TF1_COMPOSITION_TOOLS_H
#define TF1_COMPOSITION_TOOLS_H
#include "tf1_relations.h"
/* Configurable effective stats over native Sheep base0/0. Identity/name/race/
 * Attribute and native Token restrictions remain Sheep, NOT arbitrary Tokens.
 * count1..5, relative destination0 own/1 opponent, face-up Attack0/1.
 * Modifiers use class3, lasting while face-up; all five inline cells reserved. */
typedef struct Tf1TokenBatchPlan {unsigned count,to_opponent,attack;int attack_value,defense_value;} Tf1TokenBatchPlan;
int tf1_token_batch_available(Tf1EffectContext *,const Tf1TokenBatchPlan *);
int tf1_resolve_token_batch(Tf1EffectContext *,const Tf1TokenBatchPlan *);
/* Coefficients applied to counts at resolution, NOT a continuously updating
 * aura. Each zone player and recipient relative to effect controller. */
typedef struct Tf1CountStatPlan {
 Tf1OffFieldZone attack_zone,defense_zone;
 unsigned attack_opponent,defense_opponent,recipient_opponent;
 int attack_per_card,defense_per_card;
} Tf1CountStatPlan;
Tf1Status effect_snapshot_zone_count_stats(Tf1EffectContext *,const Tf1CountStatPlan *);
unsigned tf1_count_faceup_monsters(int player);
/* Variable native source-counter cost from own face-up Monster count capped
 * at maximum1..5. Reserves operand4 (at most4 refs/operands); stored payment
 * survives selection and field changes.0 absent, positive actual queued N. */
unsigned tf1_monster_count_counter_price(Tf1EffectContext *,unsigned maximum);
int tf1_prepare_monster_count_counter_cost(Tf1EffectContext *,unsigned maximum);
unsigned tf1_get_paid_count_counter_cost(const Tf1EffectContext *);
void tf1_clear_count_counter_cost(Tf1EffectContext *);
/* Both procedures reserve operand4, at most4 other CardRefs/operands. Native
 * nonzero phase must be propagated. Followup requires same serial in expected
 * destination AFTER a yield; OK dispatch alone never earns the followup. */
int tf1_resolve_banish_hand_then_draw(Tf1EffectContext *,unsigned operand,unsigned draw_count);
int tf1_resolve_recover_then_disrupt(Tf1EffectContext *,unsigned operand);
int tf1_resolve_recover_then_summon_source(Tf1EffectContext *);
int tf1_resolve_source_defense_then_mill(Tf1EffectContext *);
int tf1_resolve_set_then_count_buff(Tf1EffectContext *,unsigned operand,const Tf1CountStatPlan *);
#endif
