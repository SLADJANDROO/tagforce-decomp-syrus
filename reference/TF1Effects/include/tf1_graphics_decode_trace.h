#ifndef TF1_GRAPHICS_DECODE_TRACE_H
#define TF1_GRAPHICS_DECODE_TRACE_H
#include <stdint.h>
#include <stddef.h>

/* EU ULES00600: inside EBOOT+4DD24, after the resource index lookup,
 * EBOOT+4DE58 calls EBOOT+4E4FC with a0=destination, a1=archive context,
 * a2=native payload argument (not assumed to be an integer subindex). The request ID is held in callee-saved s4.
 * This is an observation-only hook. It NEVER substitutes artwork. */
#define TF1_DECODE_CALL_OFFSET 0x0004DE58u
#define TF1_DECODE_CALLEE_OFFSET 0x0004E4FCu
#define TF1_DECODE_PREV_WORD 0x02A02021u /* move a0,s5 */
#define TF1_DECODE_ORIG_DELAY 0x02202821u /* move a1,s1 */
#define TF1_DECODE_NEXT_WORD 0x1000001Du /* b 0x4DED8 */

int tf1_decode_trace_validate(const uint32_t *text, size_t bytes,
    uintptr_t base, uintptr_t wrapper, uint32_t *patched);
void tf1_decode_trace_on_call(uint32_t id, const void *context,
    const void *destination, uint32_t subindex);
void tf1_decode_trace_install(uintptr_t base, uint32_t size);
#endif
