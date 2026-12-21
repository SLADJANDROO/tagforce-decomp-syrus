#ifndef TF1_USAGE_H
#define TF1_USAGE_H
#include "tf1_api.h"
typedef enum Tf1UsageScope {TF1_USAGE_CARD_NAME=0,TF1_USAGE_PHYSICAL_CARD=1} Tf1UsageScope;
/* Counts successful author-chosen dispatches, not automatic activations.
 * CARD_NAME is per controller/CardID; PHYSICAL_CARD per native serial/CardID.
 * Engine-session lifetime; main resets on duel-module unload/rebind. Negated
 * effects do not consume unless the author explicitly consumes earlier. */
int tf1_usage_is_available(const Tf1EffectContext *,Tf1UsageScope,unsigned limit);
Tf1Status tf1_usage_consume(const Tf1EffectContext *,Tf1UsageScope,unsigned limit);
/* Native turn sequence: resets on either player entering a new turn.
 * The consumption point is still chosen by the author. Duel quotas coexist. */
int tf1_usage_is_available_this_turn(const Tf1EffectContext *,Tf1UsageScope,unsigned limit);
Tf1Status tf1_usage_consume_this_turn(const Tf1EffectContext *,Tf1UsageScope,unsigned limit);
/* Logical resource shared across DIFFERENT card IDs, per controller. A group
 * is an author-owned nonzero32-bit key, separate from the card-name namespace.
 * Same author-chosen consumption and reset conventions as existing quotas. */
int tf1_usage_group_available(const Tf1EffectContext *,uint32_t group,unsigned limit,int per_turn);
Tf1Status tf1_usage_group_consume(const Tf1EffectContext *,uint32_t group,unsigned limit,int per_turn);
void tf1_usage_reset(void);
#endif
