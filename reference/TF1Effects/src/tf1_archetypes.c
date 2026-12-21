#include "tf1_archetypes.h"
#include "tf1_dynamic_cards.h"
#include <stddef.h>
#include <string.h>

/* Verified on the supplied EU EBOOT/relocated-control PRX. These addresses
 * are metadata, not unconditional patch destinations. They are distinct even
 * when a native subset overlaps another archetype. */
static const Tf1NativeArchetype s_native[25] = {
    {1,"Toon","toon",0x4824c,0x84f43a88,0xfc180},
    {2,"Archfiend","archfiend",0x482fc,0x58223517,0xfc188},
    {3,"Gravekeeper","gravekeeper",0x48430,0xab8cf7cc,0xfc190},
    {4,"Guardian","guardian",0x484bc,0xb86a0894,0xfc2d8},
    {5,"Dark Scorpion","dark_scorpion",0x48584,0xe65115b6,0xfc198},
    {6,"Amazoness","amazoness",0x48604,0x4db996f6,0xfc1a0},
    {7,"Ninja","ninja",0x48690,0x6eaf1121,0xfc1a8},
    {8,"LV monsters","lv",0x486ec,0x46f3c6a2,0xfc1b0},
    {9,"Elemental HERO","elemental_hero",0x48808,0x93517477,0xfc2d0},
    {10,"Elemental HERO subset","elemental_hero_subset",0x48960,0xdcce7aaa,0xfc340},
    {11,"Destiny HERO","destiny_hero",0x489a4,0x914562b0,0xfc320},
    {12,"Ojama","ojama",0x48a30,0xc2235bfa,0xfc2e0},
    {13,"Batteryman","batteryman",0x48ac8,0xa8cd2fb9,0xfc2c0},
    {14,"Dark World","dark_world",0x48b00,0xe1a3f0ea,0xfc2c8},
    {15,"B.E.S.","b_e_s",0x48b80,0x86a6704d,0xfc2b8},
    {16,"Ancient Gear","ancient_gear",0x48bc4,0xfe08b1fc,0xfc310},
    {17,"Sphinx","sphinx",0x48c38,0xfa8128d9,0xfc318},
    {18,"Machina","machina",0x48c94,0x57e56fd3,0xfc330},
    {19,"Harpie","harpie",0x48cd8,0xb1ba3637,0xfc328},
    {20,"Roid","roid",0x48d64,0xe7bedd6e,0xfc348},
    {21,"Vehicroid","vehicroid",0x48e50,0xcdc79758,0xfc350},
    {22,"Chrysalis","chrysalis",0x48e7c,0x556194e7,0xfc360},
    {23,"Neo-Spacian","neo_spacian",0x48e94,0xbb4f3954,0xfc368},
    {24,"White Knight","white_knight",0x48f0c,0xb06082bc,0xfc358},
    {25,"Phantom Beast","phantom_beast",0x48f50,0x51b8dde5,0xfc370}
};
int tf1_archetypes_resolve(const char *name, uint64_t *key) {
    uint64_t hash=UINT64_C(14695981039346656037);
    const char *domain="tf1effects/archetype/v1:";
    size_t n=0,i;
    if(!name||!key) return -1;
    while(name[n]) {
        unsigned char c=(unsigned char)name[n];
        if (n>=63 ||
            (!(c>='a' && c<='z') && !(n>0 && ((c>='0' && c<='9') || c=='_')))) return -1;
        ++n;
    }
    if(!n || name[n-1]=='_') return -1;
    for(i=0;i<25;++i) if(!strcmp(name,s_native[i].slug)) { *key=s_native[i].id;return 0; }
    while(*domain) { hash^=(uint8_t)*domain++;hash*=UINT64_C(1099511628211); }
    for(i=0;i<n;++i) { hash^=(uint8_t)name[i];hash*=UINT64_C(1099511628211); }
    *key=(hash & ~TF1_ARCHETYPE_CUSTOM_BIT)|TF1_ARCHETYPE_CUSTOM_BIT;
    return 0;
}
const Tf1NativeArchetype *tf1_archetypes_native(uint16_t id) {
    return id>=1 && id<=25 ? &s_native[id-1u] : NULL;
}
int tf1_archetypes_has(uint16_t card_id, uint64_t archetype_key) {
    const Tf1NewCard *c;
    unsigned i;
    if (!archetype_key || ((archetype_key>25) && !(archetype_key&TF1_ARCHETYPE_CUSTOM_BIT))) return 0;
    c=tf1_dynamic_find(card_id); /* only cards successfully scanned/published */
    if (!c || !c->archetypes || !c->archetype_count) return 0;
    for (i=0;i<c->archetype_count;++i)
        if (c->archetypes[i]==archetype_key) return 1;
    return 0;
}
unsigned tf1_archetypes_custom_candidates(uint64_t archetype_key, uint16_t *out, unsigned capacity) {
    unsigned i,n=0;
    if (!archetype_key || ((archetype_key>25) && !(archetype_key&TF1_ARCHETYPE_CUSTOM_BIT))) return 0;
    for (i=0;i<tf1_dynamic_count();++i) {
        const Tf1NewCard *c=tf1_dynamic_at(i);
        if (c && tf1_archetypes_has(c->card_id,archetype_key)) {
            if (out && n<capacity) out[n]=c->card_id;
            ++n;
        }
    }
    return n; /* full count; caller must check capacity before reading */
}
unsigned tf1_archetypes_native_member_count(uint16_t id) {
    return tf1_archetypes_native(id) ? tf1_archetypes_custom_candidates(id,NULL,0) : 0;
}

#ifdef TF1_NATIVE_ARCHETYPES
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#include <pspintrman.h>
#endif

/* 5D.2: hook ONE resolved import stub per classifier, not individual card
 * effects/callsites. PSP imports are 8-byte stubs; an already-linked direct J
 * with a NOP delay slot is required. Non-direct / unresolved imports fail
 * closed, never guessed or routed through a patched stub. */
#define TF1_ARCHETYPES_NATIVE_COUNT 25u
#define TF1_IMPORT_FIRST_STUB 0xFA218u
#define TF1_IMPORT_NIDS_OFFSET 0xFCE1Cu
#define TF1_IMPORT_STUB_SIZE 8u
#define TF1_IMPORT_NID_COUNT 0x4DEu
#define TF1_MIPS_J 0x08000000u
#define TF1_MIPS_J_MASK 0xFC000000u
#define TF1_MIPS_J_TARGET 0x03FFFFFFu

typedef int (*Tf1Predicate)(uint32_t);
typedef struct {
    uint32_t original_target;
    uint32_t stub_addr;
    uint32_t original_instruction;
    uint32_t replacement_instruction;
    uint8_t requested;
    uint8_t patched;
} Tf1ArchetypeHook;

static Tf1ArchetypeHook s_hooks[TF1_ARCHETYPES_NATIVE_COUNT];
static uint32_t s_bound_base;
static unsigned s_patched_count;

static uint32_t tf1_encode_jump(uint32_t target) {
    return TF1_MIPS_J | ((target >> 2) & TF1_MIPS_J_TARGET);
}
static uint32_t tf1_decode_jump(uint32_t instruction, uint32_t site) {
    return ((site + 4u) & 0xF0000000u) |
        ((instruction & TF1_MIPS_J_TARGET) << 2);
}

/* Called by 25 tiny C entrypoints. The original EBOOT predicate is called
 * directly by its saved target, never through the stub we patched. The original
 * value (including a non-1 truthy value) is preserved. */
static int tf1_archetype_dispatch(uint32_t card_id, unsigned id) {
    int result=0;
    if (id>=1 && id<=TF1_ARCHETYPES_NATIVE_COUNT) {
        uint32_t original=s_hooks[id-1u].original_target;
        if (original)
            result=((Tf1Predicate)(uintptr_t)original)(card_id);
    }
    if (result) return result;
    return card_id<=65535u && tf1_archetypes_has((uint16_t)card_id,(uint16_t)id) ? 1 : 0;
}

/* Intentionally keep the entrypoints as normal ABI-compatible C functions.
 * Every imported classifier is an observed scalar CardID predicate; no
 * redirection is attempted for the 19 other non-boolean EBOOT functions. */
#define TF1_ARCH_ENTRY(N) static int tf1_archetype_entry_##N(uint32_t id) { return tf1_archetype_dispatch(id,N); }
TF1_ARCH_ENTRY(1)  TF1_ARCH_ENTRY(2)  TF1_ARCH_ENTRY(3)
TF1_ARCH_ENTRY(4)  TF1_ARCH_ENTRY(5)  TF1_ARCH_ENTRY(6)
TF1_ARCH_ENTRY(7)  TF1_ARCH_ENTRY(8)  TF1_ARCH_ENTRY(9)
TF1_ARCH_ENTRY(10) TF1_ARCH_ENTRY(11) TF1_ARCH_ENTRY(12)
TF1_ARCH_ENTRY(13) TF1_ARCH_ENTRY(14) TF1_ARCH_ENTRY(15)
TF1_ARCH_ENTRY(16) TF1_ARCH_ENTRY(17) TF1_ARCH_ENTRY(18)
TF1_ARCH_ENTRY(19) TF1_ARCH_ENTRY(20) TF1_ARCH_ENTRY(21)
TF1_ARCH_ENTRY(22) TF1_ARCH_ENTRY(23) TF1_ARCH_ENTRY(24)
TF1_ARCH_ENTRY(25)
#undef TF1_ARCH_ENTRY
#define TF1_ARCH_PTR(N) tf1_archetype_entry_##N
static const Tf1Predicate s_entries[TF1_ARCHETYPES_NATIVE_COUNT] = {
    TF1_ARCH_PTR(1),  TF1_ARCH_PTR(2),  TF1_ARCH_PTR(3),
    TF1_ARCH_PTR(4),  TF1_ARCH_PTR(5),  TF1_ARCH_PTR(6),
    TF1_ARCH_PTR(7),  TF1_ARCH_PTR(8),  TF1_ARCH_PTR(9),
    TF1_ARCH_PTR(10), TF1_ARCH_PTR(11), TF1_ARCH_PTR(12),
    TF1_ARCH_PTR(13), TF1_ARCH_PTR(14), TF1_ARCH_PTR(15),
    TF1_ARCH_PTR(16), TF1_ARCH_PTR(17), TF1_ARCH_PTR(18),
    TF1_ARCH_PTR(19), TF1_ARCH_PTR(20), TF1_ARCH_PTR(21),
    TF1_ARCH_PTR(22), TF1_ARCH_PTR(23), TF1_ARCH_PTR(24),
    TF1_ARCH_PTR(25)
};
#undef TF1_ARCH_PTR

/* Allows future custom effects to consult both vanilla and custom membership,
 * but only after native binding. The existing tf1_archetypes_has() remains
 * custom-only, safe before module initialization and independent of EBOOT. */
int tf1_archetypes_matches(uint32_t card_id, uint64_t archetype_key) {
    if (!archetype_key || card_id>65535u) return 0;
    if (archetype_key<=TF1_ARCHETYPES_NATIVE_COUNT)
        return tf1_archetype_dispatch(card_id,(unsigned)archetype_key);
    return tf1_archetypes_has((uint16_t)card_id,archetype_key);
}

unsigned tf1_archetypes_bridge_installed(void) { return s_patched_count; }

/* Called AFTER libduel_eng unload. Addresses become stale at module unload. */
void tf1_archetypes_bridge_forget(void) {
    unsigned i;
    for (i=0;i<TF1_ARCHETYPES_NATIVE_COUNT;++i) {
        Tf1ArchetypeHook *h=&s_hooks[i];
        h->original_target=0;
        h->stub_addr=0;
        h->original_instruction=0;
        h->replacement_instruction=0;
        h->patched=0;
        h->requested=0;
    }
    s_patched_count=0;
    s_bound_base=0;
}

/* Return 0 on success (including 0 required hooks), negative on a guard
 * failure. All active stubs are checked before any patching takes place. */
int tf1_archetypes_bridge_install(uint32_t base, uint32_t size) {
    unsigned i, requested=0, intr=0;
    uint32_t max_offset=TF1_IMPORT_NIDS_OFFSET+TF1_IMPORT_NID_COUNT*4u;
    if (s_bound_base) return s_bound_base==base ? 0 : -1;
    if (!base || (base&3u) || size<max_offset) return -2;
    tf1_archetypes_bridge_forget();
    /* Preflight: ensure exact import NID and resolved jump for EVERY native
     * classifier that custom cards actually declare. All other stubs are
     * left intact, even though their native pointers may be cached. */
    for (i=0;i<TF1_ARCHETYPES_NATIVE_COUNT;++i) {
        const Tf1NativeArchetype *d=&s_native[i];
        Tf1ArchetypeHook *h=&s_hooks[i];
        uint32_t stub_off=d->prx_stub_offset;
        unsigned index;
        uint32_t nid,raw,target,replacement;
        volatile uint32_t *stub;
        if (stub_off<TF1_IMPORT_FIRST_STUB ||
            ((stub_off-TF1_IMPORT_FIRST_STUB)%TF1_IMPORT_STUB_SIZE))
            goto guard_bad_offset;
        index=(stub_off-TF1_IMPORT_FIRST_STUB)/TF1_IMPORT_STUB_SIZE;
        if (index>=TF1_IMPORT_NID_COUNT || size<stub_off+8u)
            goto guard_bad_offset;
        nid=*(volatile uint32_t *)(uintptr_t)(base+TF1_IMPORT_NIDS_OFFSET+4u*index);
        if (nid!=d->nid) {
#ifndef TF1_HOST_TEST
            sceKernelPrintf("[TF1M] 5D2 NID mismatch id=%u actual=%08X expected=%08X\n",
                (unsigned)d->id,(unsigned)nid,(unsigned)d->nid);
#endif
            tf1_archetypes_bridge_forget();
            return -3;
        }
        stub=(volatile uint32_t *)(uintptr_t)(base+stub_off);
        raw=stub[0];
        if ((raw & TF1_MIPS_J_MASK)!=TF1_MIPS_J || stub[1]!=0u) {
            if (tf1_archetypes_native_member_count(d->id)) {
#ifndef TF1_HOST_TEST
                sceKernelPrintf("[TF1M] 5D2 unresolved/unsupported stub id=%u opcode=%08X delay=%08X\n",
                    (unsigned)d->id,(unsigned)raw,(unsigned)stub[1]);
#endif
                tf1_archetypes_bridge_forget();
                return -4;
            }
            continue;
        }
        target=tf1_decode_jump(raw,base+stub_off);
        /* Never use self-recursive or clearly invalid imports as fallback. */
        if (
#ifndef TF1_HOST_TEST
            target<0x08000000u || target>=0x0C000000u ||
#endif
            target==(base+stub_off) || target==(base+stub_off+4u)) {
            if (tf1_archetypes_native_member_count(d->id)) {
                tf1_archetypes_bridge_forget();
                return -5;
            }
            continue;
        }
        h->original_target=target;
        if (!tf1_archetypes_native_member_count(d->id)) continue;
        replacement=(uint32_t)(uintptr_t)s_entries[i];
        if ((replacement&3u) ||
            ((base+stub_off+4u)&0xF0000000u)!=(replacement&0xF0000000u)) {
            tf1_archetypes_bridge_forget();
            return -6;
        }
        h->requested=1;
        h->stub_addr=base+stub_off;
        h->original_instruction=raw;
        h->replacement_instruction=tf1_encode_jump(replacement);
        ++requested;
    }
    /* NID check and all original targets completed: publish the hooks
     * with interrupts disabled, then flush PSP D/I caches. */
#ifndef TF1_HOST_TEST
    intr=sceKernelCpuSuspendIntr();
#endif
    for (i=0;i<TF1_ARCHETYPES_NATIVE_COUNT;++i) {
        Tf1ArchetypeHook *h=&s_hooks[i];
        volatile uint32_t *stub;
        if (!h->requested) continue;
        stub=(volatile uint32_t *)(uintptr_t)h->stub_addr;
        if (stub[0]!=h->original_instruction || stub[1]!=0u) {
            unsigned j;
            for (j=0;j<TF1_ARCHETYPES_NATIVE_COUNT;++j)
                if (s_hooks[j].patched)
                    *(volatile uint32_t *)(uintptr_t)s_hooks[j].stub_addr=s_hooks[j].original_instruction;
#ifndef TF1_HOST_TEST
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            sceKernelCpuResumeIntr(intr);
#endif
            tf1_archetypes_bridge_forget();
            return -7;
        }
        stub[0]=h->replacement_instruction;
        h->patched=1;
    }
#ifndef TF1_HOST_TEST
    sceKernelDcacheWritebackInvalidateAll();
    sceKernelIcacheInvalidateAll();
#endif
    /* Verify every modified stub, rollback atomically on mismatch. */
    for (i=0;i<TF1_ARCHETYPES_NATIVE_COUNT;++i) {
        Tf1ArchetypeHook *h=&s_hooks[i];
        volatile uint32_t *stub;
        if (!h->patched) continue;
        stub=(volatile uint32_t *)(uintptr_t)h->stub_addr;
        if (stub[0]!=h->replacement_instruction || stub[1]!=0u) {
            unsigned j;
            for(j=0;j<TF1_ARCHETYPES_NATIVE_COUNT;++j)
                if(s_hooks[j].patched)
                    *(volatile uint32_t *)(uintptr_t)s_hooks[j].stub_addr=s_hooks[j].original_instruction;
#ifndef TF1_HOST_TEST
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            sceKernelCpuResumeIntr(intr);
#endif
            tf1_archetypes_bridge_forget();
            return -8;
        }
    }
#ifndef TF1_HOST_TEST
    sceKernelCpuResumeIntr(intr);
    sceKernelPrintf("[TF1M] 5D2 native archetype bridge installed=%u\n",requested);
    for (i=0;i<TF1_ARCHETYPES_NATIVE_COUNT;++i)
        if (s_hooks[i].patched)
            sceKernelPrintf("[TF1M] 5D2 native id=%u stub=%08X original=%08X\n",
                i+1u,(unsigned)s_hooks[i].stub_addr,(unsigned)s_hooks[i].original_target);
#else
    (void)intr;
#endif
    s_patched_count=requested;
    s_bound_base=base;
    return 0;

guard_bad_offset:
    tf1_archetypes_bridge_forget();
    return -9;
}
#else
/* Even without native hooks, custom archetype queries are always available. */
int tf1_archetypes_matches(uint32_t card_id, uint64_t archetype_key) {
    if (!archetype_key || card_id>65535u) return 0;
    return tf1_archetypes_has((uint16_t)card_id,archetype_key);
}
#endif
