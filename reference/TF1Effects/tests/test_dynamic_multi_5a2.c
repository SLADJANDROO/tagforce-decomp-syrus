#include <assert.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tf1_dynamic_cards.h"
#include "tf1_graphics.h"
#include "tf1_graphics_ram.h"
#include "tf1_graphics_external.h"
#include "tf1_thumbnail_alias.h"

static unsigned reads;
static int missing_second_medium;
void sceKernelPrintf(const char *fmt,...) {(void)fmt;}
void sceKernelDcacheWritebackInvalidateAll(void){}

int tf1_graphic_psp_read(void *unused, const char *path,
                         uint8_t *dst, uint32_t capacity, uint32_t *written)
{
    char local[256];
    const char *r = strstr(path,"/cards/");
    FILE *f; long len;
    (void)unused;
    assert(r != NULL && written != NULL);
    snprintf(local,sizeof(local),"cards/%s",r+7);
    ++reads;
    if (missing_second_medium && strstr(local,"4665/cardm.gim"))
        return TF1_GRAPHIC_NOT_FOUND;
    f=fopen(local,"rb");
    if(!f) return TF1_GRAPHIC_NOT_FOUND;
    assert(!fseek(f,0,SEEK_END)); len=ftell(f);
    if(len<0 || (uint64_t)len>capacity) {fclose(f);return TF1_GRAPHIC_TOO_LARGE;}
    assert(!fseek(f,0,SEEK_SET));
    assert(fread(dst,1,(size_t)len,f)==(size_t)len);
    fclose(f);
    *written=(uint32_t)len;
    return TF1_GRAPHIC_OK;
}

static char *load(const char *path) {
    FILE *f=fopen(path,"rb");char *out;long len;
    assert(f);assert(!fseek(f,0,SEEK_END));len=ftell(f);
    assert(len>0 && len<8192);out=malloc((size_t)len+1u);assert(out);
    assert(!fseek(f,0,SEEK_SET));assert(fread(out,1,(size_t)len,f)==(size_t)len);
    out[len]=0;fclose(f);return out;
}
static void add(unsigned id){
    char path[64]; char *toml;unsigned err=0;
    snprintf(path,sizeof(path),"cards/%u/card.toml",id);
    toml=load(path); assert(tf1_dynamic_add_text(toml,id,&err)==0);free(toml);
}
static void write32(uint8_t *p,unsigned v){p[0]=v;p[1]=v>>8;p[2]=v>>16;p[3]=v>>24;}

int main(int argc, char **argv)
{
    const Tf1ExternalArt *a,*b;
    static uint8_t context[0xac + 0x30 + 24344 + 32];
    uint8_t *hdr=context+0xac;
    uint16_t c1[2]={4661,2480}, c2[2]={4665,2481},vanilla[2]={4007,1};
    unsigned donor=0x30, target1=0x30+(4661-4007)*8u;
    unsigned target2=0x30+(4665-4007)*8u;
    missing_second_medium = argc > 1 && strcmp(argv[1],"--missing-medium") == 0;
    add(4665); add(4661); /* Directory iteration order must not matter. */
    assert(tf1_dynamic_count()==2);
    assert(tf1_thumb_select_descriptor(c1)==tf1_thumb_donor_descriptor);
    assert(tf1_thumb_select_descriptor(c2)==tf1_thumb_donor_descriptor);
    assert(tf1_thumb_select_descriptor(vanilla)==vanilla);
    tf1_external_graphics_preflight_once();
    assert(reads==6);
    tf1_external_graphics_preflight_once();
    assert(reads==6);
    assert(tf1_external_graphics_count()==2);
    a=tf1_external_graphics_find(4661);
    b=tf1_external_graphics_find(4665);
    assert(a && b && a!=b);
    assert(a->flags==7 && b->flags==(missing_second_medium ? 5 : 7));
    assert(a->id==4661 && b->id==4665);
    assert(tf1_external_graphics_find(4007)==NULL);
    assert(!memcmp(a->high,b->high,sizeof(a->high))); /* Placeholder copied, ptr distinct. */
    assert(memcmp(a->thumbnail,b->thumbnail,640)!=0); /* Distinct test artwork. */
    assert(tf1_external_graphics_ready_for_site(4661,1));
    assert(tf1_external_graphics_ready_for_site(4665,2)==!missing_second_medium);
    assert(!tf1_external_graphics_ready_for_site(4007,1));
    assert(g_tf1_thumb_registered_by_id[4661-4000]==1);
    assert(g_tf1_thumb_registered_by_id[4665-4000]==1);
    assert(g_tf1_thumb_texture_by_id[4661-4000]!=0);
    assert(g_tf1_thumb_texture_by_id[4665-4000]!=0);
    assert(g_tf1_thumb_texture_by_id[4661-4000]!=g_tf1_thumb_texture_by_id[4665-4000]);
    assert(g_tf1_thumb_texture_by_id[4007-4000]==0);

    /* 4L donor fallback (without graphics-direct) only publishes empty custom
     * records; it cannot alter donor or unrelated original records. */
    context[0x88]=1;
    memcpy(hdr,"CIP\x1a",4);
    write32(hdr+0x10,24344);write32(hdr+0x14,4007);
    write32(hdr+0x18,6957);write32(hdr+0x1c,0x30);
    write32(context+0xc8,0x30);
    write32(hdr+donor,0x80005c68);
    assert(tf1_graphics_alias_context(context,4661,4007)==1);
    assert(tf1_graphics_alias_context(context,4665,4007)==1);
    assert(memcmp(hdr+target1,hdr+donor,8)==0);
    assert(memcmp(hdr+target2,hdr+donor,8)==0);
    assert(tf1_graphics_alias_context(context,4661,4007)==0);
    assert(tf1_graphics_alias_context(context,4665,4007)==0);
    assert(hdr[donor]==0x68 && hdr[donor+3]==0x80);
    puts(missing_second_medium ? "5A2: per-card missing medium fallback isolated: OK" : "5A2: two IDs, independent GIM pointers, thumbnail routing, donor integrity: OK");
    return 0;
}
