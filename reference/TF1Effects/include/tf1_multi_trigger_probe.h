#ifndef TF1_MULTI_TRIGGER_PROBE_H
#define TF1_MULTI_TRIGGER_PROBE_H
#include <stdint.h>
#include "tf1_effect.h"
/* 5G10.50: compile-time diagnostic using one existing on=monster_summoned
 * program and one native G1 entry for code 6 or 8. Not a public Lua DSL. */
void tf1_mtp_prepare(void);
void tf1_mtp_set_ready(int both_installed);
void tf1_mtp_forget(void);
unsigned tf1_mtp_count(void);
uint16_t tf1_mtp_card(void);
uint16_t tf1_mtp_card_at(unsigned index);
int tf1_mtp_is_eligible(uint32_t card_id);
int tf1_mtp_has_event(uint32_t card_id, unsigned code);
int tf1_mtp_check(Tf1EffectContext *ctx,int parameter);
int tf1_mtp_resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous);
void tf1_mtp_worker_tick(void);
#endif
