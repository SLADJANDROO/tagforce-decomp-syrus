#include "tf1_graphics_ram.h"
#include "tf1_graphics_external.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

/* Non-PIE test ensures static source address fits 32-bit PSP pointer shape. */
static unsigned char ctx[0xAC + 0x30 + 0x5F18 + 16];
static Tf1ExternalArt art;
static void w32(unsigned char *p, uint32_t v) {
    p[0]=(unsigned char)v; p[1]=(unsigned char)(v>>8);
    p[2]=(unsigned char)(v>>16); p[3]=(unsigned char)(v>>24);
}
static uint32_t r32(const unsigned char *p) {
    return (uint32_t)p[0] | (uint32_t)p[1]<<8 |
        (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
static void reset(int medium) {
    unsigned char *h=ctx+0xAC;
    memset(ctx,0,sizeof(ctx));
    ctx[0x88]=1;
    memcpy(h,medium ? "CPM\x1a" : "CIP\x1a",4);
    w32(h+0x10,0x5F18); w32(h+0x14,4007);
    w32(h+0x18,6957); w32(h+0x1c,0x30);
    w32(ctx+0xc8,0x30);
    w32(h+0x30,0x80005C68);
    art.id=4661;
    art.flags=medium ? TF1_ASSET_READY_MED : TF1_ASSET_READY_HIGH;
}
int main(void) {
    unsigned char *h=ctx+0xAC;
    unsigned char *dest=h+0x30+(4661-4007)*8u;
    unsigned char donor[8];
    reset(0); memcpy(donor,h+0x30,8);
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==1);
    assert(r32(dest)==1);
    assert(r32(dest+4)==(uint32_t)(uintptr_t)art.high);
    assert(!memcmp(h+0x30,donor,8));
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==0);
    reset(1); memcpy(donor,h+0x30,8);
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==1);
    assert(r32(dest)==1);
    assert(r32(dest+4)==(uint32_t)(uintptr_t)art.medium);
    assert(!memcmp(h+0x30,donor,8));
    reset(0); art.flags=0;
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==0);
    assert(r32(dest)==0);
    reset(0);
    assert(tf1_graphics_alias_context(ctx,4661,4007)==1);
    assert(!memcmp(dest,h+0x30,8));
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==1);
    assert(r32(dest)==1); /* promotion from donor alias to direct memory */
    reset(0); w32(dest,0x3456);
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==0);
    assert(r32(dest)==0x3456); /* never replace unknown first-party record */
    reset(0); ctx[0x88]=0;
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==0);
    reset(0); h[0]='X';
    assert(tf1_graphics_publish_direct_context(ctx,4661,4007,&art)==0);
    puts("4Q inline-archive custom record, donor integrity, fallback: PASS");
    return 0;
}
