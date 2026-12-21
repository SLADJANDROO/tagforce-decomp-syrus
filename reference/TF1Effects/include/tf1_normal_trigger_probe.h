#ifndef TF1_NORMAL_TRIGGER_PROBE_H
#define TF1_NORMAL_TRIGGER_PROBE_H
#include <stdint.h>
#include "tf1_effect.h"
/* TF1 EU original Breaker compare +1E684/+1E688; exact MIPS byte signature. */
enum { TF1_NTP_BRANCH_OFFSET=0x1E684u, TF1_NTP_MATCH_OFFSET=0x1E84Cu,
       TF1_NTP_FALLTHROUGH_OFFSET=0x1E690u,
       TF1_NTP_ORIG_ADDIU=0x24031617u, TF1_NTP_ORIG_BEQ=0x10430070u };
void tf1_ntp_prepare(void);
unsigned tf1_ntp_count(void);
uint16_t tf1_ntp_card(unsigned i);
int tf1_ntp_is_eligible(uint32_t id);
int tf1_ntp_match(uint32_t id);
int tf1_ntp_check(Tf1EffectContext *ctx,int parameter);
int tf1_ntp_resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous);
int tf1_ntp_install(uintptr_t base,uint32_t text_size);
void tf1_ntp_forget(void);
void tf1_ntp_worker_tick(void);
extern volatile uint32_t g_tf1_ntp_match_pc,g_tf1_ntp_fallthrough_pc;
extern void tf1_ntp_bridge(void);
#endif
