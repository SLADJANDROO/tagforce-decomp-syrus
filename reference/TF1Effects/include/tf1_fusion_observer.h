#ifndef TF1_FUSION_OBSERVER_H
#define TF1_FUSION_OBSERVER_H
#include <stdint.h>
#include <stddef.h>
#include "tf1_fusion_observer_sites.h"
/* All verified direct JAL xrefs in original EU .text to five shared routines.
 * No function prologue is patched; original delay slots are unchanged. */
typedef struct Tf1FobsSite {
    uint32_t offset, callee, expected_delay, stage;
} Tf1FobsSite;
extern const Tf1FobsSite tf1_fobs_sites[TF1_FOBS_SITE_COUNT];
typedef struct Tf1FobsFrame {
    uint32_t ra, a0, a1, a2, a3, v0, v1;
    uint32_t t0,t1,t2,t3,t4,t5,t6,t7,t8,t9;
    uint32_t gp,hi,lo,s0,s1,s2,s3,s4,s5,s6,s7;
} Tf1FobsFrame;
typedef struct Tf1FobsRecord {
    uint32_t seq,generation,stage,site_offset,ra;
    uint32_t a0,a1,a2,a3,t0,t1,s0,s1,s2;
} Tf1FobsRecord;
/* Scope of the optional observer: full catalog or four selected route sites. */
int tf1_fobs_site_is_active(unsigned index);
unsigned tf1_fobs_active_site_count(void);
int tf1_fobs_validate(const uint32_t *text, size_t bytes, uintptr_t base,
                      unsigned site_index, uintptr_t wrapper,
                      uint32_t *original, uint32_t *replacement);
#ifdef TF1_FUSION_OBSERVER
int tf1_fobs_install(uintptr_t text_base, uint32_t text_size);
void tf1_fobs_forget(void);
void tf1_fobs_record(uint32_t stage, const Tf1FobsFrame *frame);
void tf1_fobs_worker_tick(void);
#endif
#endif
