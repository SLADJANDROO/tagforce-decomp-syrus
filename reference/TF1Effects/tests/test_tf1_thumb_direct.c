#include "tf1_graphics_native.h"
#include "tf1_thumbnail_alias.h"
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>

static unsigned rd32(const uint8_t *p) {
    return (unsigned)p[0]|((unsigned)p[1]<<8)|
        ((unsigned)p[2]<<16)|((unsigned)p[3]<<24);
}
static void test_native_dxt1(const char *path) {
    uint8_t input[TF1_EXTERNAL_GIM_CAP];
    uint8_t native[TF1_THUMB_NATIVE_GIM_LEN];
    FILE *f=fopen(path,"rb");long n;
    assert(f);n=fread(input,1,sizeof(input),f);fclose(f);
    assert(n==640);
    assert(tf1_graphic_thumbnail_native(input,(uint32_t)n,native)==TF1_GRAPHIC_OK);
    assert(memcmp(native,"MIG.00.1PSP",11)==0);
    assert(rd32(native+0x14)==TF1_THUMB_NATIVE_GIM_LEN-16);
    assert(rd32(native+0x24)==TF1_THUMB_NATIVE_GIM_LEN-32);
    assert(rd32(native+0x60)==0x40+512);
    assert(native[0x44]==8 && native[0x48]==32 && native[0x4a]==32);
    assert(memcmp(input,native,640)==0);
    assert(tf1_graphic_thumbnail_native(input,19,native)==TF1_GRAPHIC_CORRUPT);
    puts("direct thumbnail 32x32 native DXT1 GIM: PASS");
}
static void test_bind(void) {
    uint32_t words[0x1c010/4]={0};
    const Tf1ThumbSite *site=&tf1_thumb_sites[0];
    uintptr_t base=0x08000000u,wrapper=0x08801234u;
    uint32_t value;
    size_t off=site->call_off+0x24;
    words[(off-4)/4]=0x02A02021u;
    words[(off+4)/4]=0x02002821u;
    words[(off+8)/4]=0x0040A821u;
    words[off/4]=0x0C000000u|(((uint32_t)(base+site->bind_stub_off)>>2)&0x03ffffffu);
    assert(tf1_thumb_validate_bind(words,sizeof(words),base,site,wrapper,&value)==0);
    words[off/4]=value;
    assert(tf1_thumb_validate_bind(words,sizeof(words),base,site,wrapper,&value)==1);
    words[(off+4)/4]=0;
    assert(tf1_thumb_validate_bind(words,sizeof(words),base,site,wrapper,&value)==-2);
    /* The JAL pair must remain authoritative even if unrelated instructions
     * in the scene change after initialization. */
    {
        const uintptr_t coords=0x08802340u;
        size_t co=site->call_off, bo=site->call_off+0x24u;
        words[co/4]=0x0C000000u|((coords>>2)&0x03ffffffu);
        assert(tf1_thumb_pair_is_patched(words,sizeof(words),base,site,
                 coords,wrapper)==1);
        words[bo/4]=0;
        assert(tf1_thumb_pair_is_patched(words,sizeof(words),base,site,
                 coords,wrapper)==0);
        words[bo/4]=value;
        words[co/4]=0;
        assert(tf1_thumb_pair_is_patched(words,sizeof(words),base,site,
                 coords,wrapper)==0);
        words[co/4]=0x0C000000u|((coords>>2)&0x03ffffffu);
        assert(tf1_thumb_pair_is_patched(words,sizeof(words),base,site,
                 coords,wrapper)==1);
    }
    puts("guarded libehsys GIM binding + persistent pair: PASS");
}
int main(int argc,char **argv){
    assert(argc==2);test_native_dxt1(argv[1]);test_bind();return 0;
}
