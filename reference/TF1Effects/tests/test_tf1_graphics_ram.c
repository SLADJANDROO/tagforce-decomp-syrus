#include "tf1_graphics_ram.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static void write32(uint8_t *p, unsigned x)
{
    p[0] = x & 255u; p[1] = (x >> 8) & 255u;
    p[2] = (x >> 16) & 255u; p[3] = (x >> 24) & 255u;
}
int main(void)
{
    static uint8_t context[0xac + 0x30 + 24344 + 32];
    uint8_t *h = context + 0xac;
    unsigned target = 0x30 + (4661 - 4007) * 8;
    context[0x88] = 1;
    memcpy(h, "CIP\x1a", 4);
    write32(h + 0x10, 24344); write32(h + 0x14, 4007);
    write32(h + 0x18, 6957); write32(h + 0x1c, 0x30);
    write32(context + 0xc8, 0x30);
    write32(h + 0x30, 0x80005c68);
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 1);
    assert(memcmp(h + target, h + 0x30, 8) == 0);
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    memset(h + target, 0, 8);
    context[0x88] = 0; /* asynchronous load not ready */
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    assert(h[target] == 0);
    context[0x88] = 1 | 0x10; /* busy state */
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    context[0x88] = 1;
    h[target] = 0x5a; /* do not overwrite real custom art */
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    h[target] = 0;
    h[0] = 'X'; /* unrelated archive not touched */
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    h[0] = 'C'; h[1] = 'P'; h[2] = 'M';
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 1);
    assert(tf1_graphics_alias_context(context, 4661, 4007) == 0);
    puts("graphics RAM archive alias host checks: PASS");
    return 0;
}
