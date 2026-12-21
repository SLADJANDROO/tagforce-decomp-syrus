#ifndef TF1_FLIP_TRIGGER_PROBE_H
#define TF1_FLIP_TRIGGER_PROBE_H
#include <stdint.h>
/* EU libduel_eng.prx, in Flip Summon self-candidate whitelist:
 * after original comparisons (including special ID 0x1005), replace ONLY
 * the non-match 'b 0x1F218; lw v0,0(s0)' path. All vanilla matches bypass us. */
enum {
    TF1_FLP_BRANCH_OFFSET = 0x1F1B4u,
    TF1_FLP_MATCH_OFFSET = 0x1F1C8u,
    TF1_FLP_FALLTHROUGH_OFFSET = 0x1F218u,
    TF1_FLP_ORIG_BRANCH = 0x10000018u,
    TF1_FLP_ORIG_DELAY = 0x8E020000u
};
void tf1_flp_prepare(void);
unsigned tf1_flp_count(void);
int tf1_flp_match(uint32_t id);
int tf1_flp_install(uintptr_t base,uint32_t text_size);
void tf1_flp_forget(void);
void tf1_flp_worker_tick(void);
extern volatile uint32_t g_tf1_flp_match_pc,g_tf1_flp_fallthrough_pc;
extern void tf1_flp_bridge(void);
#ifdef TF1_HOST_TEST
void tf1_flp_test_set_installed(unsigned on);
#endif
#endif
