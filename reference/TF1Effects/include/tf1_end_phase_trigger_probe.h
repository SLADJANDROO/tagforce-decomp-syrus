#ifndef TF1_END_PHASE_TRIGGER_PROBE_H
#define TF1_END_PHASE_TRIGGER_PROBE_H
#include <stdint.h>
/* Original libduel_eng.prx EU SHA256: 6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91
 * Only native whitelist NON-match at 0x3B6DC is patched. Native ID cases
 * remain untouched. The native +0x38 field guard is deliberately preserved.
 * This is a provisional timing adapter pending PPSSPP proof. */
enum {
    TF1_END_BRANCH_OFFSET=0x3B6DCu,
    TF1_END_MATCH_OFFSET=0x3B6E4u,
    TF1_END_FALLTHROUGH_OFFSET=0x3B790u,
    TF1_END_ORIG_BRANCH=0x1000002Cu,
    TF1_END_ORIG_DELAY=0x00000000u
};
void tf1_end_prepare(void);
unsigned tf1_end_count(void);
int tf1_end_match(uint32_t id);
int tf1_end_install(uintptr_t base,uint32_t text_size);
void tf1_end_forget(void);
void tf1_end_worker_tick(void);
extern volatile uint32_t g_tf1_end_match_pc,g_tf1_end_fallthrough_pc;
extern void tf1_end_bridge(void);
#ifdef TF1_HOST_TEST
void tf1_end_test_set_installed(unsigned on);
#endif
#endif
