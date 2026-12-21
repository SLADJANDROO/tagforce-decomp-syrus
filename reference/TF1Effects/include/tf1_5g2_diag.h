#ifndef TF1_5G2_DIAG_H
#define TF1_5G2_DIAG_H
#include <stdint.h>
/* Temporary counters only. The duel lookup is a leaf assembly hook. */
extern volatile uint32_t g_tf1_diag_5g2_total;
extern volatile uint32_t g_tf1_diag_5g2_groups[4];
extern volatile uint32_t g_tf1_diag_5g2_match;
extern volatile uint32_t g_tf1_diag_5g2_resolve;
extern volatile uint32_t g_tf1_diag_5g2_bad_context;
extern volatile int32_t g_tf1_diag_5g2_lp_rc;
#if defined(TF1_LUA_RUNTIME_CTX) && defined(TF1_LUA_MINIMAL_TEST)
/* 5G5.1: routing counters (read by worker, never logged from native callback). */
extern volatile uint32_t g_tf1_diag_5g5_enter;
extern volatile uint32_t g_tf1_diag_5g5_bad_ctx;
extern volatile uint32_t g_tf1_diag_5g5_request_ok;
extern volatile uint32_t g_tf1_diag_5g5_request_fail;
extern volatile uint32_t g_tf1_diag_5g5_actions;
extern volatile uint32_t g_tf1_diag_5g5_native_fail;
extern volatile int32_t g_tf1_diag_5g5_last_request;
#endif
#if defined(TF1_LUA_FIELD_QUERY) && defined(TF1_LUA_MINIMAL_TEST)
extern volatile uint32_t g_tf1_diag_5g6_field_ok;
extern volatile uint32_t g_tf1_diag_5g6_field_fail;
#endif
void tf1_diag_5g2_reset(void);
#endif
