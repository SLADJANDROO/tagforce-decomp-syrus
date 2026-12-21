#ifndef TF1_NATIVE_PROCEDURES_H
#define TF1_NATIVE_PROCEDURES_H
#include "tf1_relations.h"
/* Standalone resolve helpers: propagate return unchanged. Native phase80
 * begins; other returned phases resume. No retained ctx/descriptor pointers.
 * These procedures cannot be interleaved inside the same native resolution. */
int condition_can_summon_sheep_token(Tf1EffectContext *);
/* One native Sheep Token5369, face-up Defense0/0, to controller's field.
 * Obeys native free-zone/Special Summon gates. Does not impose Scapegoat's
 * four-token requirement or its independent turn-wide summon restrictions.
 * Reserves operand[4] as procedure marker, requires no operands/CardRefs. */
int tf1_resolve_summon_sheep_token(Tf1EffectContext *);
/* Card Destruction order: snapshot both Hand sizes at resolution, discard all
 * in descending index order, yield, then each player draws its old Hand size.
 * Reserves all five inline scratch operands; requires no operands/CardRefs.
 * Draw amount is old Hand size, not proof of actual discarded-card count.
 * Native destination replacement and draw prevention remain authoritative. */
int tf1_resolve_redraw_both_hands(Tf1EffectContext *);
/* Temporary opponent-Hand inspection, native confirm UI, then restore native
 * visibility policy. No selection, discard, shuffle, or permanent reveal. */
int tf1_resolve_inspect_opponent_hand(Tf1EffectContext *);
/* Dimension Hole native delayed policy5132: own live face-up non-Token
 * Monster is banished now, then returned during controller's next Standby.
 * Uses native scheduled return, not a Special Summon or plugin frame timer.
 * Returning card must still be banished and native return conditions apply.
 * Rejects a custom5132 group1 override; vanilla5132 must remain available. */
int condition_can_banish_until_next_standby(Tf1EffectContext *,int player,int position);
Tf1Status effect_banish_until_next_standby(Tf1EffectContext *,const Tf1FieldIdentity *);
#endif
