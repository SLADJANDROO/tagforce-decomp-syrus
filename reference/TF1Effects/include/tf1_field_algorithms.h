#ifndef TF1_FIELD_ALGORITHMS_H
#define TF1_FIELD_ALGORITHMS_H
#include "tf1_relations.h"
/* Resolution-time snapshots, NOT targets or auras. sides bit1 own/bit2 foe;
 * face -1 any,0 down,1 up; battle -1 any,0 Attack,1 Defense. No hidden base
 * properties are queried unless the caller explicitly permits face-down cards.
 * No commands are dispatched by collection. */
typedef struct Tf1MonsterQuery {unsigned sides;int face,battle;unsigned exclude_source;} Tf1MonsterQuery;
typedef enum Tf1MonsterMetric {TF1_METRIC_COUNT,TF1_METRIC_BASE_LEVEL,TF1_METRIC_BASE_ATK,TF1_METRIC_BASE_DEF} Tf1MonsterMetric;
Tf1Status tf1_collect_monsters(Tf1EffectContext *,const Tf1MonsterQuery *,Tf1FieldIdentity out[10],unsigned *count);
/* Database values, NOT current effective ATK/DEF/Level. Unknown values fail.
 * Sum checks overflow; extrema retain ALL ties and preserve stable field order.
 * Empty collection: sum0, extrema count0. Output unchanged on invalid input. */
Tf1Status tf1_sum_monster_metric(const Tf1FieldIdentity *,unsigned,Tf1MonsterMetric,int *sum);
Tf1Status tf1_extreme_monsters(const Tf1FieldIdentity *,unsigned,Tf1MonsterMetric,int maximum,Tf1FieldIdentity out[10],unsigned *count);
/* Bounded observed-state procedure; own Hand -> target0..12, draws/discards
 * ONE at a time, yields, stops if count fails to move toward target. Limit12
 * operations. Target remains fixed. Scratch3/4 reserved, no selected operands.
 * Not an atomic transaction or a generic draw/discard success receipt. */
int tf1_resolve_balance_hand(Tf1EffectContext *,unsigned target);
/* Selected own Hand card -> shuffled Deck; wait for same physical copy in
 * Deck, then draw snapshot min(3, own face-up Monsters). Scratch4 reserved.
 * Fusion cards redirected to Fusion Deck do not earn the followup. */
int tf1_resolve_shuffle_hand_then_field_draw(Tf1EffectContext *,unsigned operand);
/* Source GY -> Hand; same source observed there -> own face-up army Defense.
 * Scratch4 reserved; no operands. Native exceptions remain authoritative. */
int tf1_resolve_source_recover_then_defense(Tf1EffectContext *);
#endif
