#include "tf1_graphics_decode_trace.h"
#include <assert.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    const uintptr_t base=0x08800000u, wrapper=0x0890a000u;
    const size_t bytes=TF1_DECODE_CALLEE_OFFSET+4u;
    uint32_t *text=(uint32_t *)calloc(1,bytes);
    uint32_t patched=0, expected;
    assert(text);
    text[(TF1_DECODE_CALL_OFFSET-4u)/4u]=TF1_DECODE_PREV_WORD;
    text[(TF1_DECODE_CALL_OFFSET+4u)/4u]=TF1_DECODE_ORIG_DELAY;
    text[(TF1_DECODE_CALL_OFFSET+8u)/4u]=TF1_DECODE_NEXT_WORD;
    text[TF1_DECODE_CALLEE_OFFSET/4u]=0x27bdfff0u;
    text[TF1_DECODE_CALL_OFFSET/4u]=0x0c000000u | (((base+TF1_DECODE_CALLEE_OFFSET)>>2)&0x03ffffffu);
    assert(tf1_decode_trace_validate(text,bytes,base,wrapper,&patched)==0);
    expected=0x0c000000u | ((wrapper>>2)&0x03ffffffu);
    assert(patched==expected);
    text[TF1_DECODE_CALL_OFFSET/4u]=patched;
    assert(tf1_decode_trace_validate(text,bytes,base,wrapper,&patched)==1);
    text[(TF1_DECODE_CALL_OFFSET+4u)/4u]=0;
    assert(tf1_decode_trace_validate(text,bytes,base,wrapper,&patched)==-2);
    text[(TF1_DECODE_CALL_OFFSET+4u)/4u]=TF1_DECODE_ORIG_DELAY;
    text[TF1_DECODE_CALL_OFFSET/4u]=0x0c000000u;
    assert(tf1_decode_trace_validate(text,bytes,base,wrapper,&patched)==-3);
    assert(tf1_decode_trace_validate(text,bytes,base,0x19800000u,&patched)==-1);
    free(text);
    puts("Decode-trace callsite validation OK");
    return 0;
}
