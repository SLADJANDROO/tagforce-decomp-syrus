/* TF1 EU libduel_eng: optional native Fusion/Ritual table bridge.
 * Never edit original files. Fail closed on changed binaries/relocation.
 * Original vanilla lookup remains exactly equivalent for original IDs.
 */
#include "tf1_native_recipes.h"
#include "tf1_new_card.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#include <pspintrman.h>
#endif

#define FUSION_OFFSET 0x10acb4u
#define FUSION_LOOKUP_OFFSET 0x0a0454u
#define FUSION_COUNT 94u
#define FUSION_MAX_CUSTOM TF1_DYNAMIC_MAX_CARDS
#define FUSION_BASE_LO_OFFSET (FUSION_LOOKUP_OFFSET+0xcu)
#define FUSION_LIMIT_OFFSET (FUSION_LOOKUP_OFFSET+0x28u)
#define RITUAL_OFFSET 0x10afacu
#define RITUAL_COUNT 26u
#define RITUAL_MAX_CUSTOM  (TF1_DYNAMIC_MAX_CARDS*TF1_DYNAMIC_MAX_RECIPES)
#define RITUAL_PATCH_COUNT 12u

/* SHA-qualified original EU libduel_eng.prx: 6867fb17d48479a4...
 * FNV-1a fingerprints are on both immutable table sections, not executable code.
 */
#define FUSION_HASH 0x9e3e42fdu
#define RITUAL_HASH 0x0501a681u

/* (LUI offset, ADDIU offset, destination register). In the 0xac598 case,
 * the ADDIU is in the delay slot of a later branch, not adjacent to the LUI.
 * These are verified against the original ELF and checked again at runtime. */
typedef struct RitualBaseReference {
    uint32_t hi, lo;
    uint8_t reg;
} RitualBaseReference;
static const RitualBaseReference s_ritual_refs[RITUAL_PATCH_COUNT] = {
    {0x0ab63cu,0x0ab644u,2}, {0x0ab6c0u,0x0ab6ccu,2},
    {0x0ab984u,0x0ab988u,2}, {0x0ac0acu,0x0ac0b4u,2},
    {0x0ac178u,0x0ac188u,2}, {0x0ac470u,0x0ac478u,2},
    {0x0ac610u,0x0ac614u,3}, {0x0ac598u,0x0ac6b4u,3},
    {0x0ac738u,0x0ac73cu,3}, {0x0ac778u,0x0ac77cu,2},
    {0x0acb10u,0x0acb14u,2}, {0x0acbdcu,0x0acbe4u,2}
};

/* Copy original records, append new entries; native MIPS lookup does all work. */
static Tf1FusionRecipe s_fusion_data[FUSION_COUNT+FUSION_MAX_CUSTOM];
static uint32_t s_ritual_data[RITUAL_COUNT+RITUAL_MAX_CUSTOM+1];
static uint32_t s_duel_base;
static unsigned s_native_fusion;
static unsigned s_native_ritual;

static uint32_t hash_table(const void *data, unsigned len)
{
    const uint8_t *b = (const uint8_t *)data;
    uint32_t h = 2166136261u;
    unsigned i;
    for (i=0; i<len; ++i) h=(h^b[i])*16777619u;
    return h;
}

/* Host-only inspection of the resulting full native table.
 * PSP never executes a plugin-owned Fusion lookup: native MIPS owns the ABI.
 */
#ifdef TF1_HOST_TEST
const Tf1FusionRecipe *tf1_host_fusion_table(unsigned *count)
{
    if(count) *count=FUSION_COUNT+s_native_fusion;
    return s_fusion_data;
}
const uint32_t *tf1_host_ritual_table(unsigned *count)
{
    if(count) *count=RITUAL_COUNT+s_native_ritual;
    return s_ritual_data;
}
#endif

static uint32_t *site(uint32_t base, uint32_t offset)
{
    return (uint32_t *)(uintptr_t)(base+offset);
}

static int prepare(uint32_t base, uint32_t image_size, unsigned *nf, unsigned *nr)
{
    unsigned i,j,k;
    const uint32_t *native_ritual;
    const uint32_t *native_fusion=(const uint32_t *)(uintptr_t)(base+FUSION_OFFSET);
    uint32_t fusion0, fusion1, fusionlo, fusionlimit, lookupptr;
    unsigned placed=0;
    if (!base || (base&3u) || image_size<RITUAL_OFFSET+(RITUAL_COUNT+1u)*4u
        || image_size<FUSION_LIMIT_OFFSET+4u) return -1;
    if (hash_table(native_fusion,FUSION_COUNT*8u)!=FUSION_HASH) return -2;
    native_ritual=(const uint32_t *)(uintptr_t)(base+RITUAL_OFFSET);
    if(hash_table(native_ritual,(RITUAL_COUNT+1u)*4u)!=RITUAL_HASH
       || native_ritual[RITUAL_COUNT]!=0u) return -3;
    fusion0=*site(base,FUSION_LOOKUP_OFFSET);
    fusion1=*site(base,FUSION_LOOKUP_OFFSET+4u);
    fusionlo=*site(base,FUSION_BASE_LO_OFFSET);
    fusionlimit=*site(base,FUSION_LIMIT_OFFSET);
    if ((fusion0&0xffff0000u)!=0x3c050000u || fusion1!=0x00003021u
        || (fusionlo&0xffff0000u)!=0x24a50000u
        || (fusionlimit&0xffff0000u)!=0x2cc20000u
        || (fusionlimit&0xffffu)!=FUSION_COUNT) return -4;
    lookupptr=((fusion0&0xffffu)<<16)+(uint32_t)(int32_t)(int16_t)(fusionlo&0xffffu);
    if (lookupptr!=base+FUSION_OFFSET) return -12;
    /* Check ALL ritual address references before changing even a single word. */
    for (i=0;i<RITUAL_PATCH_COUNT;++i) {
        const RitualBaseReference *r=&s_ritual_refs[i];
        uint32_t hi,lo,src;
        if(r->hi+4u>image_size || r->lo+4u>image_size) return -5;
        hi=*site(base,r->hi);lo=*site(base,r->lo);
        if ((hi&0xffff0000u)!=(0x3c000000u|((uint32_t)r->reg<<16))
            || (lo&0xffff0000u)!=(0x24000000u|((uint32_t)r->reg<<21)
                                  |((uint32_t)r->reg<<16))) return -6;
        src=((hi & 0xffffu)<<16)+(uint32_t)(int32_t)(int16_t)(lo&0xffffu);
        if(src != base+RITUAL_OFFSET) return -7;
    }
    *nf=0;*nr=0;
    memcpy(s_fusion_data,native_fusion,FUSION_COUNT*sizeof(Tf1FusionRecipe));
    for(i=0;i<TF1_DYNAMIC_MAX_CARDS;++i) {
        const Tf1NewCard *c;
#ifdef TF1_DYNAMIC_CARDS
        if (i>=tf1_dynamic_count()) break;
        c=tf1_dynamic_at(i);
#else
        break;
#endif
        if(!c) return -8;
        if(c->fusion_count) {
            if(c->fusion_count!=1 || !c->fusion_recipes
                || c->fusion_recipes[0].fusion_monster_id!=c->card_id)
                return -9;
            if ((c->properties.kind!=2 && c->properties.kind!=3)
                || !c->fusion_recipes[0].material_1
                || !c->fusion_recipes[0].material_2
                || c->card_id<4007u || c->card_id>6957u
                || *nf>=FUSION_MAX_CUSTOM) return -13;
            for(placed=0;placed<FUSION_COUNT+*nf;++placed)
                if(s_fusion_data[placed].fusion_monster_id==c->card_id)
                    return -14; /* fail closed on collisions */
            s_fusion_data[FUSION_COUNT+*nf]=c->fusion_recipes[0];
            ++*nf;
        }
        if(c->ritual_count) {
            if(c->ritual_count>8 || !c->ritual_recipes) return -10;
            for(j=0;j<c->ritual_count;++j) {
                uint32_t packed=0;
                const Tf1RitualRecipe *r=&c->ritual_recipes[j];
                if((c->properties.kind!=4 && c->properties.kind!=5)
                   || c->card_id<4007u || c->card_id>6957u
                   || r->ritual_monster_id!=c->card_id
                   || r->required_level!=c->properties.level
                   || tf1_new_card_pack_ritual(r,&packed)!=TF1_NEW_CARD_OK
                   || *nr>=RITUAL_MAX_CUSTOM) return -11;
                /* Never shadow vanilla rows or install duplicate custom pairs. */
                for(k=0;k<RITUAL_COUNT;++k)
                    if(native_ritual[k]==packed) return -15;
                for(k=0;k<*nr;++k)
                    if(s_ritual_data[RITUAL_COUNT+k]==packed) return -15;
                k=RITUAL_COUNT+*nr;
                s_ritual_data[k]=packed;
                ++*nr;
            }
        }
    }
    memcpy(s_ritual_data,native_ritual,RITUAL_COUNT*sizeof(uint32_t));
    s_ritual_data[RITUAL_COUNT+*nr]=0u;
    return 0;
}

int tf1_native_recipes_install(uint32_t base, uint32_t image_size)
{
    unsigned nf=0,nr=0,i;
    uint32_t fusion_old[3], ritual_hi[RITUAL_PATCH_COUNT],ritual_lo[RITUAL_PATCH_COUNT];
    uint32_t fusion_ptr, ritual_ptr;
    int status;
#ifndef TF1_HOST_TEST
    unsigned intr;
#endif
    if(s_duel_base) return -20;
    status=prepare(base,image_size,&nf,&nr);
#ifndef TF1_HOST_TEST
    if (status < 0) sceKernelPrintf("[TF1M] 5Bdiag preflight FAILED code=%d base=%08X image=%08X\n",
        status,(unsigned)base,(unsigned)image_size);
#endif
    if(status<0) return status;
#ifndef TF1_HOST_TEST
    sceKernelPrintf("[TF1M] 5Bdiag preflight OK fusion=%u ritual=%u; no-recipes=%u\n",
        nf,nr,(!nf&&!nr)?1u:0u);
    for(i=0;i<tf1_dynamic_count();++i) {
        const Tf1NewCard *c=tf1_dynamic_at(i);
        if(!c) continue;
        sceKernelPrintf("[TF1M] 5Bdiag TOML id=%u kind=%u fusion_count=%u\n",
            (unsigned)c->card_id,(unsigned)c->properties.kind,
            (unsigned)c->fusion_count);
        sceKernelPrintf("[TF1M] 5Bdiag TOML ritual_count=%u\n",
            (unsigned)c->ritual_count);
        if(c->fusion_recipes && c->fusion_count)
            sceKernelPrintf("[TF1M] 5Bdiag TOML materials=%u,%u,%u\n",
                (unsigned)c->fusion_recipes[0].material_1,
                (unsigned)c->fusion_recipes[0].material_2,
                (unsigned)c->fusion_recipes[0].material_3);
    }
#endif
    if(!nf && !nr) return 0;
    ritual_ptr=(uint32_t)(uintptr_t)s_ritual_data;
    fusion_ptr=(uint32_t)(uintptr_t)s_fusion_data;
    if(nf && (!fusion_ptr || (fusion_ptr&3u))) return -21;
    for(i=0;i<RITUAL_PATCH_COUNT;++i){
        ritual_hi[i]=*site(base,s_ritual_refs[i].hi);
        ritual_lo[i]=*site(base,s_ritual_refs[i].lo);
    }
    fusion_old[0]=*site(base,FUSION_LOOKUP_OFFSET);
    fusion_old[1]=*site(base,FUSION_BASE_LO_OFFSET);
    fusion_old[2]=*site(base,FUSION_LIMIT_OFFSET);
#ifndef TF1_HOST_TEST
    intr=sceKernelCpuSuspendIntr();
#endif
    /* Reread preflight-sensitive instruction sites before applying patches. */
    for(i=0;i<RITUAL_PATCH_COUNT;++i)
        if(*site(base,s_ritual_refs[i].hi)!=ritual_hi[i]
            || *site(base,s_ritual_refs[i].lo)!=ritual_lo[i]) break;
    if(i!=RITUAL_PATCH_COUNT || *site(base,FUSION_LOOKUP_OFFSET)!=fusion_old[0]
       || *site(base,FUSION_BASE_LO_OFFSET)!=fusion_old[1]
       || *site(base,FUSION_LIMIT_OFFSET)!=fusion_old[2]) {
#ifndef TF1_HOST_TEST
        sceKernelCpuResumeIntr(intr);
#endif
        return -22;
    }
    s_duel_base=base;
    s_native_fusion=nf;
    s_native_ritual=nr;
    if(nr) {
        uint32_t hi=((ritual_ptr+0x8000u)>>16)&0xffffu,lo=ritual_ptr&0xffffu;
        for(i=0;i<RITUAL_PATCH_COUNT;++i) {
            *site(base,s_ritual_refs[i].hi)=(ritual_hi[i]&0xffff0000u)|hi;
            *site(base,s_ritual_refs[i].lo)=(ritual_lo[i]&0xffff0000u)|lo;
        }
    }
    if(nf) {
        /* Change only native array base (LUI/ADDIU) and loop count (SLTIU).
         * Original lookup, caller ABI, and vanilla rows stay unmodified. */
        uint32_t hi=((fusion_ptr+0x8000u)>>16)&0xffffu;
        *site(base,FUSION_LOOKUP_OFFSET)=(fusion_old[0]&0xffff0000u)|hi;
        *site(base,FUSION_BASE_LO_OFFSET)=(fusion_old[1]&0xffff0000u)|(fusion_ptr&0xffffu);
        *site(base,FUSION_LIMIT_OFFSET)=(fusion_old[2]&0xffff0000u)|(FUSION_COUNT+nf);
    }
#ifndef TF1_HOST_TEST
    sceKernelDcacheWritebackInvalidateAll();
    sceKernelIcacheInvalidateAll();
    sceKernelCpuResumeIntr(intr);
#endif
#ifndef TF1_HOST_TEST
    if(nf)
        sceKernelPrintf("[TF1M] 5B1 native Fusion table count=%u custom=%u ptr=%08X\n",
                        FUSION_COUNT+nf,nf,(unsigned)fusion_ptr);
    if(nr) {
        sceKernelPrintf("[TF1M] 5B2 native Ritual table count=%u custom=%u ptr=%08X\n",
                        RITUAL_COUNT+nr,nr,(unsigned)ritual_ptr);
        for(i=0;i<nr;++i) {
            uint32_t word=s_ritual_data[RITUAL_COUNT+i];
            sceKernelPrintf("[TF1M] 5B2 Ritual recipe monster=%u spell=%u level=%u\n",
                (unsigned)(word&0x1fffu),(unsigned)((word>>13)&0x1fffu),
                (unsigned)((word>>26)&0x3fu));
        }
    }
#endif
    return 0;
}

void tf1_native_recipes_forget(void)
{
    /* Only call after libduel_eng is unloaded: its patched instructions are
     * no longer accessible, and the buffer itself is still plugin-owned. */
    s_duel_base=0;s_native_fusion=0;s_native_ritual=0;
}
