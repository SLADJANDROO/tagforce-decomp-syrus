#include "tf1_card_db_overlay.h"
#include <string.h>
#ifdef TF1_HOST_TEST
#include <stdlib.h>
#else
#include <pspkernel.h>
#include <pspintrman.h>
#include <pspsysmem.h>
#endif

static uint16_t read16(const uint8_t *p) { return (uint16_t)((unsigned)p[0] | ((unsigned)p[1] << 8)); }
static uint32_t read32(const uint8_t *p) { return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24); }
static void write16(uint8_t *p, uint16_t n) { p[0]=(uint8_t)n; p[1]=(uint8_t)(n >> 8); }
static void write32(uint8_t *p, uint32_t n) { p[0]=(uint8_t)n; p[1]=(uint8_t)(n >> 8); p[2]=(uint8_t)(n >> 16); p[3]=(uint8_t)(n >> 24); }

/* Verified from the original EU EHP archives (CARD_Name_*, CARD_Desc_*).
 * The final CARD_Indx entry stores these two exact payload lengths.  It is
 * not safe to trust an arbitrary value read from RAM as a buffer size. */
typedef struct { uint32_t name_size, description_size; } Tf1TextSizes;
static const Tf1TextSizes s_original_text_sizes[] = {
    {85780u, 801952u}, /* ENG */
    {97132u, 915728u}, /* ITA */
    {97492u, 912824u}, /* FRA */
    {93844u, 965408u}, /* GER */
    {98832u, 892020u}, /* SPA */
    {82964u, 735008u}  /* JPN */
};

int tf1_db_original_text_sizes(const uint8_t *index, uint32_t *name_size,
                               uint32_t *description_size)
{
    uint32_t name, description;
    size_t i;
    if (!index || !name_size || !description_size) return TF1_DB_INVALID;
    name = read32(index + TF1_DB_ORIGINAL_RECORDS*8u);
    description = read32(index + TF1_DB_ORIGINAL_RECORDS*8u + 4u);
    for (i = 0; i < sizeof(s_original_text_sizes)/sizeof(s_original_text_sizes[0]); ++i) {
        if (name == s_original_text_sizes[i].name_size
            && description == s_original_text_sizes[i].description_size) {
            *name_size = name;
            *description_size = description;
            return TF1_DB_OK;
        }
    }
    return TF1_DB_INVALID;
}

/* Convert UTF-8 authoring strings to UTF-16LE, the original CardInfo
 * text format. Reject overlong/invalid encodings and surrogates. */
static int encode_utf16(uint8_t *dest, const char *utf8, size_t capacity, size_t *used)
{
    const unsigned char *s = (const unsigned char *)utf8;
    size_t pos = 0;
    if (!dest || !utf8 || !used) return -1;
    while (*s) {
        uint32_t cp;
        unsigned count, j;
        if (*s < 0x80) { cp = *s; count = 1; }
        else if (*s >= 0xC2 && *s <= 0xDF) { cp = *s & 31u; count = 2; }
        else if (*s >= 0xE0 && *s <= 0xEF) { cp = *s & 15u; count = 3; }
        else if (*s >= 0xF0 && *s <= 0xF4) { cp = *s & 7u; count = 4; }
        else return -1;
        for (j = 1; j < count; ++j) {
            if (!s[j] || (s[j] & 0xC0u) != 0x80u) return -1;
            cp = (cp << 6) | (s[j] & 63u);
        }
        if (cp == 0 || cp > 0x10FFFFu || (cp >= 0xD800u && cp <= 0xDFFFu)
            || (count == 2 && cp < 0x80u) || (count == 3 && cp < 0x800u)
            || (count == 4 && cp < 0x10000u)) return -1;
        if (cp < 0x10000u) {
            if (pos + 4 > capacity) return -1;
            write16(dest + pos, (uint16_t)cp); pos += 2;
        } else {
            if (pos + 6 > capacity) return -1;
            cp -= 0x10000u;
            write16(dest + pos, (uint16_t)(0xD800u | (cp >> 10))); pos += 2;
            write16(dest + pos, (uint16_t)(0xDC00u | (cp & 0x3FFu))); pos += 2;
        }
        s += count;
    }
    if (pos + 2 > capacity) return -1;
    write16(dest + pos, 0); pos += 2;
    *used = pos;
    return 0;
}

/* One contiguous arena prevents invoking PSP newlib's first-malloc _sbrk,
 * which otherwise reserves almost ALL available RAM as "heap_block".  It also
 * avoids eight kernel allocations and makes memory use proportional to the
 * actual language data. Padding remains enabled for scalability testing. */
uint32_t tf1_db_overlay_required_bytes(const Tf1DbOverlay *o)
{
    const uint32_t capacities[8] = {
        o ? o->name_size : 0, o ? o->description_size : 0,
        o ? o->index_size : 0, o ? o->sort_size : 0,
        o ? o->genre_size : 0, o ? o->property_size : 0,
        o ? o->password_size : 0, o ? o->internal_id_size : 0
    };
    uint32_t total = 0;
    unsigned i;
    if (!o) return 0;
    for (i = 0; i < 8u; ++i) {
        uint32_t aligned;
        if (capacities[i] == 0u || capacities[i] > UINT32_MAX - 3u)
            return 0;
        aligned = (capacities[i] + 3u) & ~3u;
        if (aligned > UINT32_MAX - total) return 0;
        total += aligned;
    }
    return total;
}

#ifdef TF1_HOST_TEST
static uint8_t *clone_grow(const uint8_t *source, size_t old_size, size_t capacity)
{
    uint8_t *p;
    if (!source || capacity < old_size) return NULL;
    p = (uint8_t *)malloc(capacity);
    if (!p) return NULL;
    memcpy(p, source, old_size);
    memset(p + old_size, 0, capacity - old_size);
    return p;
}
#else
static int native_alloc_tables(Tf1DbOverlay *o, const Tf1DbOriginalTables *v,
                               uint32_t name_bytes, uint32_t desc_bytes)
{
    const uint8_t *sources[8] = {v->name, v->description, v->index, v->sort,
        v->genre, v->property, v->password, v->internal_id};
    const uint32_t originals[8] = {name_bytes, desc_bytes, TF1_DB_INDEX_BYTES,
        TF1_DB_SORT_BYTES, TF1_DB_GENRE_BYTES, TF1_DB_PROPERTY_BYTES,
        TF1_DB_PASSWORD_BYTES, TF1_DB_INTID_BYTES};
    const uint32_t sizes[8] = {o->name_size, o->description_size, o->index_size,
        o->sort_size, o->genre_size, o->property_size, o->password_size,
        o->internal_id_size};
    uint8_t **targets[8] = {&o->name, &o->description, &o->index, &o->sort,
        &o->genre, &o->property, &o->password, &o->internal_id};
    uint32_t offset = 0;
    uint32_t capacity = tf1_db_overlay_required_bytes(o);
    uint8_t *base;
    SceUID uid;
    unsigned i;
    if (!capacity) return TF1_DB_OVERFLOW;
    /* PSP_SMEM_Low keeps pointers in the standard PSP user address range.
     * Exact sizing prevents consuming the large game/module load regions. */
    uid = sceKernelAllocPartitionMemory(PSP_MEMORY_PARTITION_USER, "TF1CardInfo",
                                        PSP_SMEM_Low, capacity, NULL);
    if (uid < 0) return TF1_DB_NO_MEMORY;
    base = (uint8_t *)sceKernelGetBlockHeadAddr(uid);
    if (!base || (uintptr_t)base == (uintptr_t)-1) {
        sceKernelFreePartitionMemory(uid);
        return TF1_DB_NO_MEMORY;
    }
    o->arena_base = base;
    o->arena_bytes = capacity;
    o->arena_uid = uid;
    for (i = 0; i < 8u; ++i) {
        *targets[i] = base + offset;
        memcpy(*targets[i], sources[i], originals[i]);
        memset(*targets[i] + originals[i], 0, sizes[i] - originals[i]);
        offset += (sizes[i] + 3u) & ~3u;
    }
    return TF1_DB_OK;
}
#endif

void tf1_db_overlay_free(Tf1DbOverlay *o)
{
    if (!o) return;
#ifdef TF1_HOST_TEST
    free(o->name); free(o->description); free(o->index); free(o->sort);
    free(o->genre); free(o->property); free(o->password); free(o->internal_id);
#else
    if (o->arena_uid > 0) sceKernelFreePartitionMemory((SceUID)o->arena_uid);
#endif
    memset(o, 0, sizeof(*o));
}

/* Multi-card extension. Immutable root snapshots, all native table sizes
 * scaled by count. Original CardInfo memory and card IDs are never modified. */
#ifndef TF1_HOST_TEST
/* Fail closed on conflicts, but explain the otherwise opaque INVALID (-1).
 * The worker retries while the original database is active: log once per ID. */
static void native_report_occupied_id(uint16_t id, uint16_t vanilla_slot)
{
    static uint16_t last_logged = 0;
    if (last_logged == id) return;
    last_logged = id;
    sceKernelPrintf("[TF1M] CardInfo REFUSED id=%u: vanilla CARD_IntID already maps to slot=%u; choose a free ID\n",
                    (unsigned)id, (unsigned)vanilla_slot);
}
#endif
int tf1_db_overlay_build_many(Tf1DbOverlay *out, const Tf1DbOriginalTables *v,
                              const Tf1NewCard *const *cards, unsigned count)
{
    Tf1DbOverlay o = {0};
    const Tf1NewCard *ordered[TF1_DB_MAX_CUSTOM_RECORDS];
    uint32_t name_bytes=0, desc_bytes=0, name_total, desc_total;
    uint32_t name_cursor, desc_cursor;
    unsigned i, j;
    if (!out || !v || !cards || !count || count > TF1_DB_MAX_CUSTOM_RECORDS
        || !v->name || !v->description || !v->index || !v->sort || !v->genre
        || !v->property || !v->password || !v->internal_id
        || tf1_db_original_text_sizes(v->index,&name_bytes,&desc_bytes)!=TF1_DB_OK)
        return TF1_DB_INVALID;
    if (read16(v->internal_id + 7u*2u) != 1u
        || (read32(v->property+8u) & 0x1fffu)!=4007u
        || !(read32(v->property+8u)&0x80000000u)) return TF1_DB_INVALID;
    name_total=name_bytes; desc_total=desc_bytes;
    for (i=0;i<count;++i) {
        const Tf1NewCard *card=cards[i];
        size_t n,d;
        if (!card || tf1_new_card_validate_metadata(card)!=TF1_NEW_CARD_OK
            || card->card_id<4007u || card->card_id>6957u)
            return TF1_DB_INVALID;
        {
            const uint16_t vanilla_slot = read16(v->internal_id +
                (card->card_id-TF1_DB_EXTERNAL_ID_BASE)*2u);
            if (vanilla_slot != 0u) {
#ifndef TF1_HOST_TEST
                native_report_occupied_id(card->card_id, vanilla_slot);
#endif
                return TF1_DB_INVALID;
            }
        }
        for(j=0;j<i;++j)
            if(cards[j]->card_id==card->card_id
                || cards[j]->properties.password==card->properties.password)
                return TF1_DB_INVALID;
        /* CARD_Pass is an original record array; reject collisions instead
         * of letting the native password lookup resolve to an old card. */
        for(j=0;j<TF1_DB_ORIGINAL_RECORDS;++j)
            if(card->properties.password && read32(v->password+j*4u)==card->properties.password)
                return TF1_DB_INVALID;
        n=strlen(card->name)*2u+2u;
        d=strlen(card->description)*2u+2u;
        if(n>65536u||d>65536u||n>UINT32_MAX-name_total||d>UINT32_MAX-desc_total)
            return TF1_DB_OVERFLOW;
        name_total+=(uint32_t)n;desc_total+=(uint32_t)d;
        ordered[i]=card;
    }
    /* Fixed deterministic ordering, independent of filesystem directory order. */
    for(i=1;i<count;++i){
        const Tf1NewCard *k=ordered[i];j=i;
        while(j && ordered[j-1]->card_id>k->card_id){ordered[j]=ordered[j-1];--j;}
        ordered[j]=k;
    }
    o.name_size=name_total;
    o.description_size=desc_total;
    o.index_size=TF1_DB_INDEX_BYTES+8u*count;
    o.sort_size=TF1_DB_SORT_BYTES+2u*count;
    o.genre_size=TF1_DB_GENRE_BYTES+6u*count;
    o.property_size=TF1_DB_PROPERTY_BYTES+8u*count;
    o.password_size=TF1_DB_PASSWORD_BYTES+4u*count;
    o.internal_id_size=TF1_DB_INTID_BYTES;
    if (!tf1_db_overlay_required_bytes(&o)) return TF1_DB_OVERFLOW;
#ifdef TF1_HOST_TEST
    o.name=clone_grow(v->name,name_bytes,o.name_size);
    o.description=clone_grow(v->description,desc_bytes,o.description_size);
    o.index=clone_grow(v->index,TF1_DB_INDEX_BYTES,o.index_size);
    o.sort=clone_grow(v->sort,TF1_DB_SORT_BYTES,o.sort_size);
    o.genre=clone_grow(v->genre,TF1_DB_GENRE_BYTES,o.genre_size);
    o.property=clone_grow(v->property,TF1_DB_PROPERTY_BYTES,o.property_size);
    o.password=clone_grow(v->password,TF1_DB_PASSWORD_BYTES,o.password_size);
    o.internal_id=clone_grow(v->internal_id,TF1_DB_INTID_BYTES,o.internal_id_size);
    if(!o.name||!o.description||!o.index||!o.sort||!o.genre||!o.property
        ||!o.password||!o.internal_id){tf1_db_overlay_free(&o);return TF1_DB_NO_MEMORY;}
#else
    {
        int rc=native_alloc_tables(&o,v,name_bytes,desc_bytes);
        if(rc!=TF1_DB_OK)return rc;
    }
#endif
    name_cursor=name_bytes;desc_cursor=desc_bytes;
    for(i=0;i<count;++i) {
        const Tf1NewCard *card=ordered[i];
        const uint32_t slot=TF1_DB_NEW_INTERNAL_ID+i;
        uint32_t prop[2];size_t n=0,d=0;
        if(encode_utf16(o.name+name_cursor,card->name,o.name_size-name_cursor,&n)
          ||encode_utf16(o.description+desc_cursor,card->description,o.description_size-desc_cursor,&d)
          ||tf1_new_card_pack_prop(card,prop)!=TF1_NEW_CARD_OK) {
            tf1_db_overlay_free(&o);return TF1_DB_INVALID;
        }
        write32(o.index+slot*8u,name_cursor);
        write32(o.index+slot*8u+4u,desc_cursor);
        write16(o.sort+slot*2u,(uint16_t)slot);
        {unsigned x;for(x=0;x<6u;++x)o.genre[slot*6u+x]=(uint8_t)(card->tags>>(x*8u));}
        write32(o.property+slot*8u,prop[0]);
        write32(o.property+slot*8u+4u,prop[1]);
        write32(o.password+slot*4u,card->properties.password);
#ifdef TF1_DB_DIAG_HIDE_ID
        write16(o.internal_id+(card->card_id-4000u)*2u,0u);
#else
        write16(o.internal_id+(card->card_id-4000u)*2u,(uint16_t)slot);
#endif
        name_cursor+=(uint32_t)n;desc_cursor+=(uint32_t)d;
    }
    write32(o.index+(TF1_DB_NEW_INTERNAL_ID+count)*8u,name_cursor);
    write32(o.index+(TF1_DB_NEW_INTERNAL_ID+count)*8u+4u,desc_cursor);
    o.source_name_size=name_bytes;
    o.source_description_size=desc_bytes;
    *out=o;
    return TF1_DB_OK;
}

int tf1_db_overlay_build(Tf1DbOverlay *out, const Tf1DbOriginalTables *v,
                         const Tf1NewCard *card)
{
    const Tf1NewCard *single[1];
    /* Legacy API retains 4V image validation. Dynamic TOML cards use
     * build_many(), which validates metadata and reads artwork externally. */
    if (tf1_new_card_validate(card)!=TF1_NEW_CARD_OK) return TF1_DB_INVALID;
    single[0]=card;
    return tf1_db_overlay_build_many(out,v,single,1u);
}

/* All eight pointers must remain attached: the original two-pointer
 * shortcut missed partial CardInfo reloads and allowed mixed generations. */
uint32_t tf1_db_overlay_attached_mask(const Tf1DbOverlay *o,
                                      volatile const Tf1CardDbRoot *root)
{
    uint32_t mask = 0;
    if (!o || !root) return 0;
    if (o->name && root->name == (uint32_t)(uintptr_t)o->name) mask |= 1u;
    if (o->description && root->description == (uint32_t)(uintptr_t)o->description) mask |= 2u;
    if (o->index && root->index == (uint32_t)(uintptr_t)o->index) mask |= 4u;
    if (o->sort && root->sort == (uint32_t)(uintptr_t)o->sort) mask |= 8u;
    if (o->genre && root->genre == (uint32_t)(uintptr_t)o->genre) mask |= 16u;
    if (o->property && root->property == (uint32_t)(uintptr_t)o->property) mask |= 32u;
    if (o->password && root->password == (uint32_t)(uintptr_t)o->password) mask |= 64u;
    if (o->internal_id && root->internal_id == (uint32_t)(uintptr_t)o->internal_id) mask |= 128u;
    return mask;
}

int tf1_db_overlay_is_attached(const Tf1DbOverlay *o,
                               volatile const Tf1CardDbRoot *root)
{
    return tf1_db_overlay_attached_mask(o, root) == 0xffu;
}

#ifndef TF1_HOST_TEST
/* All native pointers in this unit are PSP 32-bit user pointers. The
 * installer is deliberately separate from the host-side overlay builder. */
static int native_user_pointer(uint32_t addr)
{
    return addr >= 0x08800000u && addr < 0x0C000000u && (addr & 3u) == 0;
}

static int native_source_ready(const volatile Tf1CardDbRoot *root)
{
    const uint8_t *intid, *prop, *index;
    uint32_t name_bytes, desc_bytes;
    if (!root || !native_user_pointer(root->name)
        || !native_user_pointer(root->description)
        || !native_user_pointer(root->index)
        || !native_user_pointer(root->sort)
        || !native_user_pointer(root->genre)
        || !native_user_pointer(root->property)
        || !native_user_pointer(root->password)
        || !native_user_pointer(root->internal_id))
        return TF1_DB_NOT_READY;
    intid = (const uint8_t *)(uintptr_t)root->internal_id;
    prop = (const uint8_t *)(uintptr_t)root->property;
    index = (const uint8_t *)(uintptr_t)root->index;
    /* Until all the EHP members are loaded the root may contain only
     * partially-populated tables. Do NOT mark that as a permanent error. */
    if (read16(intid + 7u*2u) != 1u
        || (read32(prop + 8u) & 0x1fffu) != 4007u
        || (read32(prop + 8u) & 0x80000000u) == 0
        || tf1_db_original_text_sizes(index, &name_bytes, &desc_bytes) != TF1_DB_OK)
        return TF1_DB_NOT_READY;
    return TF1_DB_OK;
}

/* Publish all cloned records before the map, whose publication exposes ID
 * 4661 to the rest of the EBOOT. Both the first attach and re-attach follow
 * precisely this order; no new heap copy is made for a resource reload. */
static int native_publish(const Tf1DbOverlay *o, volatile Tf1CardDbRoot *root)
{
    uint32_t previous[8];
    unsigned intr;
    if (!o || !root || !o->name || !o->description || !o->index || !o->sort
        || !o->genre || !o->property || !o->password || !o->internal_id)
        return TF1_DB_INVALID;
    /* The eight global pointers form ONE logical database generation.
     * Never let another PSP thread observe a half-updated root.  This is
     * the same interrupt-paired patch pattern used by existing PSPModBase
     * native hooks; no work is performed while the lock is held beyond a
     * handful of word stores and verification. */
    intr = sceKernelCpuSuspendIntr();
    previous[0] = root->name;
    previous[1] = root->description;
    previous[2] = root->index;
    previous[3] = root->sort;
    previous[4] = root->genre;
    previous[5] = root->property;
    previous[6] = root->password;
    previous[7] = root->internal_id;
    root->name = (uint32_t)(uintptr_t)o->name;
    root->description = (uint32_t)(uintptr_t)o->description;
    root->index = (uint32_t)(uintptr_t)o->index;
    root->sort = (uint32_t)(uintptr_t)o->sort;
    root->genre = (uint32_t)(uintptr_t)o->genre;
    root->property = (uint32_t)(uintptr_t)o->property;
    root->password = (uint32_t)(uintptr_t)o->password;
    root->internal_id = (uint32_t)(uintptr_t)o->internal_id;
    if (!tf1_db_overlay_is_attached(o, root)) {
        root->internal_id = previous[7];
        root->name = previous[0];
        root->description = previous[1];
        root->index = previous[2];
        root->sort = previous[3];
        root->genre = previous[4];
        root->property = previous[5];
        root->password = previous[6];
        sceKernelDcacheWritebackInvalidateAll();
        sceKernelCpuResumeIntr(intr);
        return TF1_DB_INVALID;
    }
    sceKernelDcacheWritebackInvalidateAll();
    sceKernelCpuResumeIntr(intr);
    return TF1_DB_OK;
}

int tf1_db_overlay_rebind(const Tf1DbOverlay *o,
                          volatile Tf1CardDbRoot *root)
{
    int status;
    if (!o || !o->internal_id || !root) return TF1_DB_INVALID;
    uint32_t name_bytes, desc_bytes;
    if (tf1_db_overlay_is_attached(o, root)) return TF1_DB_OK;
    status = native_source_ready(root);
    if (status != TF1_DB_OK) return status;
    /* Do not substitute a previous language's text into newly loaded EHP
     * tables. Switching language in an active session requires a restart. */
    if (tf1_db_original_text_sizes((const uint8_t *)(uintptr_t)root->index,
                                   &name_bytes, &desc_bytes) != TF1_DB_OK)
        return TF1_DB_NOT_READY;
    if (name_bytes != o->source_name_size
        || desc_bytes != o->source_description_size)
        return TF1_DB_INVALID;
    return native_publish(o, root);
}

int tf1_db_overlay_install_many(Tf1DbOverlay *o, volatile Tf1CardDbRoot *root,
                                const Tf1NewCard *const *cards, unsigned count)
{
    Tf1DbOriginalTables v;
    int status;
    if (!o || !root) return TF1_DB_INVALID;
    status = native_source_ready(root);
    if (status != TF1_DB_OK) return status;
    v.name = (const uint8_t *)(uintptr_t)root->name;
    v.description = (const uint8_t *)(uintptr_t)root->description;
    v.index = (const uint8_t *)(uintptr_t)root->index;
    v.sort = (const uint8_t *)(uintptr_t)root->sort;
    v.genre = (const uint8_t *)(uintptr_t)root->genre;
    v.property = (const uint8_t *)(uintptr_t)root->property;
    v.password = (const uint8_t *)(uintptr_t)root->password;
    v.internal_id = (const uint8_t *)(uintptr_t)root->internal_id;
    status = tf1_db_overlay_build_many(o, &v, cards, count);
    if (status != TF1_DB_OK) return status;
    return native_publish(o, root);
}
int tf1_db_overlay_install(Tf1DbOverlay *o, volatile Tf1CardDbRoot *root,
                           const Tf1NewCard *card)
{
    const Tf1NewCard *single[1]={card};
    return tf1_db_overlay_install_many(o,root,single,1);
}

#endif
