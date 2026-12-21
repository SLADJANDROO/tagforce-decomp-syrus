/* PSP path of the actual overlay code, tested with fake kernel allocations.
 * Checks that the native path needs ONE exact-sized PSP allocation, not malloc.
 */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tf1_card_db_overlay.h"
#include <pspsysmem.h>

static unsigned allocations, releases;
static void *block;
static uint32_t allocated_size;
static int fail_allocation;

SceUID sceKernelAllocPartitionMemory(int partition, const char *name, int type,
                                     SceSize size, void *addr)
{
    assert(partition == PSP_MEMORY_PARTITION_USER);
    assert(type == PSP_SMEM_Low);
    assert(strcmp(name, "TF1CardInfo") == 0);
    assert(addr == NULL && block == NULL);
    ++allocations;
    if (fail_allocation) return -1;
    allocated_size = size;
    block = malloc(size);
    return block ? 123 : -1;
}
void *sceKernelGetBlockHeadAddr(SceUID uid) { assert(uid == 123); return block; }
int sceKernelFreePartitionMemory(SceUID uid)
{
    assert(uid == 123 && block != NULL);
    ++releases;
    free(block);
    block = NULL;
    return 0;
}
void sceKernelDcacheWritebackInvalidateAll(void) {}
int sceKernelPrintf(const char *format, ...) { (void)format; return 0; }
unsigned int sceKernelCpuSuspendIntr(void) { return 0; }
void sceKernelCpuResumeIntr(unsigned int flags) { (void)flags; }

static void put16(uint8_t *p, uint16_t n) { p[0]=(uint8_t)n; p[1]=(uint8_t)(n>>8); }
static void put32(uint8_t *p, uint32_t n) {
    p[0]=(uint8_t)n; p[1]=(uint8_t)(n>>8); p[2]=(uint8_t)(n>>16); p[3]=(uint8_t)(n>>24);
}
static uint16_t get16(const uint8_t *p) { return p[0] | ((uint16_t)p[1]<<8); }
static uint32_t get32(const uint8_t *p) {
    return p[0] | ((uint32_t)p[1]<<8) | ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
static void test_locale(uint32_t n, uint32_t d)
{
    Tf1DbOverlay o={0};
    Tf1DbOriginalTables v={0};
    uint32_t *sizes[8];
    uint8_t **fields[8]={&o.name,&o.description,&o.index,&o.sort,&o.genre,
                          &o.property,&o.password,&o.internal_id};
    unsigned i, prev_alloc=allocations, prev_free=releases;
    const Tf1NewCard *card=tf1_new_card_find(4661u);
    assert(card);
    v.name=calloc(1,n); v.description=calloc(1,d);
    v.index=calloc(1,TF1_DB_INDEX_BYTES);
    v.sort=calloc(1,TF1_DB_SORT_BYTES);
    v.genre=calloc(1,TF1_DB_GENRE_BYTES);
    v.property=calloc(1,TF1_DB_PROPERTY_BYTES);
    v.password=calloc(1,TF1_DB_PASSWORD_BYTES);
    v.internal_id=calloc(1,TF1_DB_INTID_BYTES);
    assert(v.name && v.description && v.index && v.sort && v.genre
           && v.property && v.password && v.internal_id);
    put16((uint8_t*)v.internal_id+14,1);
    put32((uint8_t*)v.property+8,0x80000000u|4007u);
    put32((uint8_t*)v.index+2480u*8u,n);
    put32((uint8_t*)v.index+2480u*8u+4u,d);
    assert(tf1_db_overlay_build(&o,&v,card)==TF1_DB_OK);
    assert(allocations==prev_alloc+1 && releases==prev_free);
    assert(o.arena_uid==123 && o.arena_base==block);
    assert(o.arena_bytes==allocated_size);
    assert(o.arena_bytes==tf1_db_overlay_required_bytes(&o));
    assert(o.arena_bytes> d && o.arena_bytes < 2u*1024u*1024u);
    sizes[0]=&o.name_size; sizes[1]=&o.description_size;
    sizes[2]=&o.index_size; sizes[3]=&o.sort_size;
    sizes[4]=&o.genre_size; sizes[5]=&o.property_size;
    sizes[6]=&o.password_size; sizes[7]=&o.internal_id_size;
    for (i=0;i<8;++i) {
        assert(*fields[i]>= (uint8_t*)block);
        assert(*fields[i] + *sizes[i] <= (uint8_t*)block+allocated_size);
        assert(((uintptr_t)*fields[i] & 3u)==0);
        if(i) assert(*fields[i] == *fields[i-1]+((*sizes[i-1]+3u)&~3u));
    }
    assert(get16(o.internal_id+(4661u-4000u)*2u)==2480u);
    assert(get32(o.password+2480u*4u)==22222222u);
    assert(get16((const uint8_t*)v.internal_id+(4661u-4000u)*2u)==0);
    tf1_db_overlay_free(&o);
    assert(releases==prev_free+1 && block==NULL && !o.arena_uid && !o.name);
    free((void*)v.name);free((void*)v.description);free((void*)v.index);
    free((void*)v.sort);free((void*)v.genre);free((void*)v.property);
    free((void*)v.password);free((void*)v.internal_id);
}
int main(void)
{
    Tf1DbOverlay probe = {0};
    const uint32_t lengths[][2]={{85780,801952},{97132,915728},{97492,912824},
        {93844,965408},{98832,892020},{82964,735008}};
    unsigned i;
    assert(tf1_db_overlay_required_bytes(NULL)==0);
    probe.name_size=UINT32_MAX;
    assert(tf1_db_overlay_required_bytes(&probe)==0);
    for(i=0;i<6;++i) test_locale(lengths[i][0],lengths[i][1]);
    assert(allocations==6 && releases==6);
    /* PSP partition allocator errors must not fall back to libc malloc or
     * publish a half-populated new card. */
    {
        Tf1DbOriginalTables v={0};
        Tf1DbOverlay o={0};
        uint32_t n=85780,d=801952;
        const Tf1NewCard *card=tf1_new_card_find(4661u);
        v.name=calloc(1,n); v.description=calloc(1,d);
        v.index=calloc(1,TF1_DB_INDEX_BYTES); v.sort=calloc(1,TF1_DB_SORT_BYTES);
        v.genre=calloc(1,TF1_DB_GENRE_BYTES);
        v.property=calloc(1,TF1_DB_PROPERTY_BYTES);
        v.password=calloc(1,TF1_DB_PASSWORD_BYTES);
        v.internal_id=calloc(1,TF1_DB_INTID_BYTES);
        put16((uint8_t*)v.internal_id+14,1);
        put32((uint8_t*)v.property+8,0x80000000u|4007u);
        put32((uint8_t*)v.index+2480u*8u,n);
        put32((uint8_t*)v.index+2480u*8u+4u,d);
        fail_allocation=1;
        assert(tf1_db_overlay_build(&o,&v,card)==TF1_DB_NO_MEMORY);
        assert(!o.name && !o.internal_id && !o.arena_base);
        assert(allocations==7 && releases==6);
        fail_allocation=0;
        free((void*)v.name);free((void*)v.description);free((void*)v.index);
        free((void*)v.sort);free((void*)v.genre);free((void*)v.property);
        free((void*)v.password);free((void*)v.internal_id);
    }
    puts("PSP bounded CardInfo arena six locales: OK (one allocation each)");
}
