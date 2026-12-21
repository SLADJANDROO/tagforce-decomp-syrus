#ifndef TF1_FUSION_TRIGGER_PROBE_H
#define TF1_FUSION_TRIGGER_PROBE_H
#include <stdint.h>
#include "tf1_effect.h"

/* EXPERIMENTAL: native Group 1, no targets/costs; event conditions via worker Lua. */
enum { TF1_FTP_BRANCH_OFFSET=0x1FD74u,
       TF1_FTP_MATCH_OFFSET=0x1FEFCu,
       TF1_FTP_ALT_PREDICATE_OFFSET=0x1FE9Cu,
       TF1_FTP_FALLTHROUGH_OFFSET=0x1FD80u,
       TF1_FTP_ORIG_ADDIU=0x240419EFu,
       TF1_FTP_ORIG_BEQ=0x10440060u };

/* Prepared from validated, already loaded custom Fusion Effect + Lua plans. */
void tf1_ftp_prepare(void);
unsigned tf1_ftp_count(void);
uint16_t tf1_ftp_card(unsigned index);
int tf1_ftp_is_eligible(uint32_t id);
/* 5G10.20 controlled A/B: 0 = original Electrum predicate, 1 = native always-positive predicate. */
unsigned tf1_ftp_ab_variant(void);
uint32_t tf1_ftp_ab_target_offset(void);

/* Invoked by the MIPS branch trampoline only for non-Electrum IDs. */
int tf1_ftp_match(uint32_t id);
int tf1_ftp_check(Tf1EffectContext *ctx, int parameter);
int tf1_ftp_lua_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous);

int tf1_ftp_install(uintptr_t duel_base, uint32_t text_size);
void tf1_ftp_forget(void);
void tf1_ftp_worker_tick(void);

/* Optional 5G10.8 diagnostic. Stage 0 has no effect context or method.
 * All context fields at later stages are UNINTERPRETED native data.
 * The trace does not classify summon methods or modify game callbacks. */
#if defined(TF1_SUMMON_EVENT_TRACE)
typedef struct Tf1FtpTraceSample {
    uint32_t seq;
    uint32_t event_payload;
    int32_t parameter;
    int32_t outcome;
    uint16_t card_id, source_event, runtime_flags, first_operand;
    uint8_t stage, cardref_count, operand_count;
} Tf1FtpTraceSample;
#ifdef TF1_HOST_TEST
/* Host fixture diagnostic introspection only (not used by PSP code). */
unsigned tf1_ftp_trace_count(void);
int tf1_ftp_trace_at(unsigned index, Tf1FtpTraceSample *out);
unsigned tf1_ftp_trace_dropped(void);
void tf1_ftp_test_set_installed(unsigned installed);
#endif
#endif
extern volatile uint32_t g_tf1_ftp_match_pc;
extern volatile uint32_t g_tf1_ftp_fallthrough_pc;
extern void tf1_ftp_bridge(void);
#endif
