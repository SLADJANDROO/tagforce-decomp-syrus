#ifndef TF1_STANDBY_TRIGGER_PROBE_H
#define TF1_STANDBY_TRIGGER_PROBE_H
#include <stdint.h>
/* Original libduel_eng.prx EU SHA256: 6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91
 * Only native whitelist NON-match at 0x3FE3C is patched. Native ID cases
 * remain untouched. The native +0x38 field guard is deliberately preserved.
 * This is a provisional timing adapter pending PPSSPP proof. */
enum {
    TF1_STB_BRANCH_OFFSET=0x3FE3Cu,
    TF1_STB_MATCH_OFFSET=0x3FE44u,
    TF1_STB_FALLTHROUGH_OFFSET=0x3FED4u,
    TF1_STB_ORIG_BRANCH=0x10000025u,
    TF1_STB_ORIG_DELAY=0x00000000u
};
void tf1_stb_prepare(void);
unsigned tf1_stb_count(void);
int tf1_stb_match(uint32_t id);
int tf1_stb_install(uintptr_t base,uint32_t text_size);
void tf1_stb_forget(void);
void tf1_stb_worker_tick(void);
extern volatile uint32_t g_tf1_stb_match_pc,g_tf1_stb_fallthrough_pc;
extern void tf1_stb_bridge(void);
#ifdef TF1_HOST_TEST
void tf1_stb_test_set_installed(unsigned on);
#endif
#endif
