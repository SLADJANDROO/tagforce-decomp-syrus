#include "tf1_thumbnail_alias.h"
#include <assert.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>

#define SPAN 0x20000u
#define BASE 0x08800000u
#define WRAPPER 0x08920000u
static const uint32_t preamble[5] = {
    0x0140B021u, 0x01608021u, 0x01203821u, 0x27A4002Eu, 0x27A5002Cu
};

int main(void)
{
    unsigned i,j;
    uint16_t custom[2] = {4661u, 2480u};
    uint16_t regular[2] = {4012u, 6u};
    uint16_t other[2] = {4007u, 1u};
    assert(tf1_thumb_select_descriptor(custom) == tf1_thumb_donor_descriptor);
    assert(tf1_thumb_select_descriptor(custom)[0] == 4007u);
    assert(tf1_thumb_select_descriptor(custom)[1] == 1u);
    assert(tf1_thumb_select_descriptor(regular) == regular);
    assert(tf1_thumb_select_descriptor(other) == other);
    assert(tf1_thumb_select_descriptor(NULL) == NULL);
    assert(custom[0] == 4661u && custom[1] == 2480u);
    for (i=0; i<TF1_THUMB_MODULE_COUNT; ++i) {
        const Tf1ThumbSite *s=&tf1_thumb_sites[i];
        uint32_t *words = calloc(SPAN/4u, sizeof(*words));
        uint32_t new_call = 0u;
        assert(words);
        for (j=0; j<5u; ++j) words[(s->call_off-20u)/4u+j] = preamble[j];
        words[s->call_off/4u] = 0x0c000000u | (((BASE+s->helper_off)>>2)&0x03ffffffu);
        words[s->call_off/4u+1u] = s->original_delay;
        words[s->call_off/4u+2u] = 0x50400001u;
        assert(tf1_thumb_validate_patch(words, SPAN, BASE, s, WRAPPER, &new_call)==0);
        assert(new_call == (0x0c000000u | ((WRAPPER>>2)&0x03ffffffu)));
        words[s->call_off/4u] = new_call;
        assert(tf1_thumb_validate_patch(words, SPAN, BASE, s, WRAPPER, &new_call)==1);
        /* Defensive: wrong PRX, wrong caller, wrong MIPS region, short text. */
        words[s->call_off/4u+1u] ^= 1u;
        assert(tf1_thumb_validate_patch(words, SPAN, BASE, s, WRAPPER, &new_call)==-2);
        words[s->call_off/4u+1u] ^= 1u;
        words[s->call_off/4u] ^= 1u;
        assert(tf1_thumb_validate_patch(words, SPAN, BASE, s, WRAPPER, &new_call)==-3);
        assert(tf1_thumb_validate_patch(words, SPAN, BASE, s, 0x18810000u, &new_call)==-1);
        assert(tf1_thumb_validate_patch(words, s->call_off+4u, BASE, s, WRAPPER, &new_call)==-1);
        free(words);
    }
    puts("PASS: thumbnail donor descriptor, 4 guarded call-site installers, and regression guards");
    return 0;
}
