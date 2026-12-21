#include "tf1_graphics_decode_trace.h"

/* Pure validation; callable by host tests without PSP headers. For the
 * original relocated JAL, the real runtime target is base+0x4E4FC. */
int tf1_decode_trace_validate(const uint32_t *text, size_t bytes,
    uintptr_t base, uintptr_t wrapper, uint32_t *patched)
{
    uint32_t original, replacement, found;
    if (!text || !patched || !base || !wrapper || (base & 3u) ||
        (wrapper & 3u) || bytes < TF1_DECODE_CALLEE_OFFSET + 4u ||
        ((base + TF1_DECODE_CALL_OFFSET + 4u) & 0xf0000000u) !=
        (wrapper & 0xf0000000u)) return -1;
    original = 0x0c000000u | ((uint32_t)((base + TF1_DECODE_CALLEE_OFFSET) >> 2) & 0x03ffffffu);
    replacement = 0x0c000000u | ((uint32_t)(wrapper >> 2) & 0x03ffffffu);
    if (text[(TF1_DECODE_CALL_OFFSET-4u)/4u] != TF1_DECODE_PREV_WORD ||
        text[(TF1_DECODE_CALL_OFFSET+4u)/4u] != TF1_DECODE_ORIG_DELAY ||
        text[(TF1_DECODE_CALL_OFFSET+8u)/4u] != TF1_DECODE_NEXT_WORD ||
        text[TF1_DECODE_CALLEE_OFFSET/4u] != 0x27BDFFF0u) return -2;
    found = text[TF1_DECODE_CALL_OFFSET/4u];
    *patched = replacement;
    if (found == original) return 0;
    if (found == replacement) return 1;
    return -3;
}

#ifdef TF1_GRAPHICS_DECODE_TRACE
#include <pspkernel.h>
#include <pspintrman.h>
#include <string.h>

volatile uint32_t g_tf1_decode_original_addr;
extern void tf1_decode_call_wrapper(void);
static uint32_t read32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) |
           ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
void tf1_decode_trace_on_call(uint32_t id, const void *context,
    const void *destination, uint32_t subindex)
{
    static unsigned n4007, n4661;
    const uint8_t *ctx = (const uint8_t *)context;
    const uint8_t *header;
    unsigned *count;
    char type;
    if (id != 4007u && id != 4661u) return;
    count = id == 4661u ? &n4661 : &n4007;
    if ((*count)++ >= 8u) return;
    if (!ctx) return;
    header = ctx + 0xACu;
    type = memcmp(header, "CIP\x1a",4)==0 ? 'H' :
           (memcmp(header,"CPM\x1a",4)==0 ? 'M' : '?');
    /* PPSSPP's sceKernelPrintf supports %s but not %c, and only a bounded
     * number of argument specifiers per call. Keep both lines grep-friendly.
     * The a2 payload is a native argument, not proven to be a subindex. */
    sceKernelPrintf("[TF1M] native decode trace id=%u type=%s arg6=%08X\n",
        (unsigned)id, type == 'H' ? "H" : (type == 'M' ? "M" : "?"),
        (unsigned)subindex);
    sceKernelPrintf("[TF1M] native decode trace dest=%08X ctx=%08X ready=%X index=%08X\n",
        (unsigned)(uintptr_t)destination, (unsigned)(uintptr_t)context,
        (unsigned)ctx[0x88], (unsigned)read32(header+0x10));
}
void tf1_decode_trace_install(uintptr_t base, uint32_t size)
{
    uint32_t replacement=0, saved, result;
    volatile uint32_t *site;
    unsigned intr;
    if (!base || size < TF1_DECODE_CALLEE_OFFSET+4u) {
        sceKernelPrintf("[TF1M] decode trace install=-1\n");
        return;
    }
    site=(volatile uint32_t *)(base+TF1_DECODE_CALL_OFFSET);
    intr=sceKernelCpuSuspendIntr();
    result=tf1_decode_trace_validate((const uint32_t *)base,size,base,
        (uintptr_t)&tf1_decode_call_wrapper,&replacement);
    if (result==0) {
        saved=*site;
        g_tf1_decode_original_addr = (uint32_t)(base+TF1_DECODE_CALLEE_OFFSET);
        *site=replacement;
        sceKernelDcacheWritebackInvalidateAll();
        sceKernelIcacheInvalidateAll();
        if (tf1_decode_trace_validate((const uint32_t *)base,size,base,
                (uintptr_t)&tf1_decode_call_wrapper,&replacement)!=1) {
            *site=saved;
            g_tf1_decode_original_addr=0;
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            result=(uint32_t)-4;
        } else result=0;
    } else if (result==1) result=0;
    sceKernelCpuResumeIntr(intr);
    sceKernelPrintf("[TF1M] decode trace install=%d site=4DE58 mode=observe-only\n",(int)result);
}
#else
void tf1_decode_trace_on_call(uint32_t id, const void *context,
    const void *destination, uint32_t subindex)
{ (void)id; (void)context; (void)destination; (void)subindex; }
void tf1_decode_trace_install(uintptr_t base, uint32_t size)
{ (void)base; (void)size; }
#endif
