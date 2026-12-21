#ifndef TF1_INVOCATION_H
#define TF1_INVOCATION_H
#include "tf1_api.h"
/* One scratch token in operand4. Begin at resolve phase80, end on all final
 * returns. Up to32 states, each <=128 bytes, no retained borrowed native ctx.
 * Token moves with a copied native context. Identity/signature checked on use;
 * active-chain sweep reclaims abandoned instances before allocating another.
 * Maximum2047 begins per module lifetime; generation exhaustion fails closed.
 * No sharing with protocols reserving operand4; at most4 selected operands. */
Tf1Status tf1_invocation_begin(Tf1EffectContext *,unsigned bytes,void **out);
Tf1Status tf1_invocation_get(Tf1EffectContext *,unsigned bytes,void **out);
void tf1_invocation_end(Tf1EffectContext *);
void tf1_invocation_reset(void);
typedef struct Tf1MoveReceipt {uint16_t card_id,serial;uint8_t owner,source_zone;} Tf1MoveReceipt;
Tf1Status tf1_move_receipt_capture(Tf1EffectContext *,unsigned,Tf1OffFieldZone,Tf1MoveReceipt *);
/* Looks up the SAME serial/card ID, not a same-name replacement or old index.
 * Expected destination is checked physically; returns TARGET_UNAVAILABLE for
 * redirects/no arrival. It does not infer which effect caused the movement. */
Tf1Status tf1_move_receipt_observe(const Tf1MoveReceipt *,Tf1OffFieldZone);
#include "tf1_relations.h"
/* Expected destination player is explicit: a stolen source may return to its
 * owner, not current controller. source_zone0 denotes FIELD in this receipt. */
Tf1Status tf1_move_receipt_capture_field(const Tf1FieldIdentity *,int expected_player,Tf1MoveReceipt *);
/* Up to8 DISTINCT physical receipts and independently specified destinations.
 * OK iff ALL arrive; TARGET_UNAVAILABLE returns the observed subset mask.
 * Invalid/unavailable calls leave mask untouched. Observation, not causality. */
Tf1Status tf1_move_receipts_observe(const Tf1MoveReceipt *,const Tf1OffFieldZone *,unsigned count,unsigned *observed_mask);
#endif
