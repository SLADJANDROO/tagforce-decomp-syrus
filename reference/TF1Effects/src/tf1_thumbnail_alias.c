#include "tf1_thumbnail_alias.h"
#ifdef TF1_DYNAMIC_CARDS
#include "tf1_dynamic_cards.h"
#endif

/* The PSP graphics atlas has 23 thumbnails per row and 391 per GIM frame.
 * Both IDs are used only for rendering a preview. External ID 4661 remains
 * unchanged for database, effects, passwords, rental and banlist. */
const uint16_t tf1_thumb_donor_descriptor[2] = {
    TF1_THUMB_DONOR_ID, TF1_THUMB_DONOR_SLOT
};
const Tf1ThumbSite tf1_thumb_sites[TF1_THUMB_MODULE_COUNT] = {
    { "moddeck", 0x123D8u, 0x0C004885u, 0x27A6002Au, 0x12214u, 0x1BC7Cu },
    { "modselect_card", 0x01BE0u, 0x0C000687u, 0x27A6002Au, 0x01A1Cu, 0x141D4u },
    { "moddeck_swap", 0x0F4ECu, 0x0C003CDBu, 0x27A6002Au, 0x0F36Cu, 0x12D94u },
    { "modrecipe_viewer", 0x0109Cu, 0x0C0003B6u, 0x27A6002Au, 0x00ED8u, 0x07CDCu }
};
const uint16_t *tf1_thumb_select_descriptor(const uint16_t *d)
{
    if (!d) return 0;
#ifdef TF1_DYNAMIC_CARDS
    return tf1_dynamic_find(d[0]) ? tf1_thumb_donor_descriptor : d;
#else
    return d[0] == TF1_THUMB_CUSTOM_ID ? tf1_thumb_donor_descriptor : d;
#endif
}

int tf1_thumb_validate_patch(const uint32_t *text, size_t size,
    uintptr_t base, const Tf1ThumbSite *site, uintptr_t wrapper,
    uint32_t *new_call)
{
    uint32_t target;
    uint32_t call_i;
    if (!text || !site || !new_call || !base || (base & 3u) ||
        !wrapper || (wrapper & 3u) || (site->call_off & 3u) ||
        site->call_off < 20u || site->call_off + 8u > size ||
        site->helper_off + 4u > size ||
        ((base + site->call_off + 4u) & 0xF0000000u) !=
        (wrapper & 0xF0000000u)) return -1;
    /* Original JAL is R_MIPS_26 in .rel.text (relocation type 4).
     * It is rewritten by the PSP loader to module_base + helper_off.
     * Do not compare the original on-disk JAL against runtime memory. */
    target = (uint32_t)(0x0C000000u | (((base + site->helper_off) >> 2) & 0x03FFFFFFu));
    if (site->original_call !=
        (0x0C000000u | ((site->helper_off >> 2) & 0x03FFFFFFu)) ||
        text[(site->call_off-20u)/4u] != 0x0140B021u ||
        text[(site->call_off-16u)/4u] != 0x01608021u ||
        text[(site->call_off-12u)/4u] != 0x01203821u ||
        text[(site->call_off-8u)/4u] != 0x27A4002Eu ||
        text[(site->call_off-4u)/4u] != 0x27A5002Cu ||
        text[(site->call_off+4u)/4u] != site->original_delay ||
        text[(site->call_off+8u)/4u] != 0x50400001u)
        return -2;
    call_i = (uint32_t)(0x0C000000u | ((wrapper >> 2) & 0x03FFFFFFu));
    *new_call = call_i;
    if (text[site->call_off/4u] == target) return 0;
    if (text[site->call_off/4u] == call_i) return 1;
    return -3;
}

#ifdef TF1_THUMB_DIRECT_GIM
/* EBOOT export libehsys NID 0x1673F2B1 = EBOOT+0x30D34.
 * The scene's original imported stub is the target of the relocated JAL.
 * Only patch when exact surrounding MIPS instructions match. */
int tf1_thumb_validate_bind(const uint32_t *text, size_t size,
    uintptr_t base, const Tf1ThumbSite *site, uintptr_t wrapper,
    uint32_t *new_call)
{
    uint32_t off, original, patch;
    if (!text || !site || !new_call || !base || !wrapper ||
        (base & 3u) || (wrapper & 3u) || (site->bind_stub_off & 3u))
        return -1;
    off=site->call_off+0x24u;
    if (off+12u > size || site->bind_stub_off+8u > size ||
        ((base+off+4u)&0xf0000000u)!=(wrapper&0xf0000000u))
        return -1;
    if (text[(off-4u)/4u] != 0x02A02021u || /* move a0,s5 */
        text[(off+4u)/4u] != 0x02002821u || /* move a1,s0 */
        text[(off+8u)/4u] != 0x0040A821u) /* move s5,v0 */
        return -2;
    original=0x0C000000u |
        (((uint32_t)(base+site->bind_stub_off)>>2)&0x03ffffffu);
    patch=0x0C000000u | (((uint32_t)wrapper>>2)&0x03ffffffu);
    *new_call=patch;
    if (text[off/4u]==original) return 0;
    if (text[off/4u]==patch) return 1;
    return -3;
}
/* A PSP scene can rewrite other instructions after our hooks are installed.
 * Revalidating the original instruction neighborhood then returns -2 even
 * while BOTH of our callsites are still installed. Never turn the routing
 * mask off just for that: the only safe persistent state is the exact pair
 * of JAL instructions at their original offsets.
 * No write is made, and a new module with different text must still pass
 * the full signature checks before being patched. */
int tf1_thumb_pair_is_patched(const uint32_t *text, size_t size,
    uintptr_t base, const Tf1ThumbSite *site,
    uintptr_t coord_wrapper, uintptr_t bind_wrapper)
{
    uint32_t co, bo;
    if (!text || !site || !base || !coord_wrapper || !bind_wrapper ||
        (base & 3u) || (coord_wrapper & 3u) || (bind_wrapper & 3u) ||
        site->call_off > UINT32_MAX - 0x24u) return 0;
    co=site->call_off;
    bo=co+0x24u;
    if (co+4u > size || bo+4u > size ||
        ((base+co+4u)&0xF0000000u)!=(coord_wrapper&0xF0000000u) ||
        ((base+bo+4u)&0xF0000000u)!=(bind_wrapper&0xF0000000u))
        return 0;
    return text[co/4u]==(0x0C000000u|((coord_wrapper>>2)&0x03FFFFFFu)) &&
           text[bo/4u]==(0x0C000000u|((bind_wrapper>>2)&0x03FFFFFFu));
}
#endif

#ifdef TF1_THUMBNAIL_DONOR
#include <pspkernel.h>
#include <pspintrman.h>
#include <string.h>
extern void tf1_thumb_wrapper_deck_select(void);
extern void tf1_thumb_wrapper_deck_swap(void);
#ifdef TF1_THUMB_DIRECT_GIM
extern void tf1_thumb_wrapper_deck(void);
extern void tf1_thumb_wrapper_select(void);
extern void tf1_thumb_wrapper_recipe(void);
extern void tf1_thumb_bind_deck(void);
extern void tf1_thumb_bind_select(void);
extern void tf1_thumb_bind_swap(void);
extern void tf1_thumb_bind_recipe(void);
extern volatile uint32_t g_tf1_thumb_gim_ptr;
volatile uint32_t g_tf1_thumb_bind_mask;
/* Per-scene request handoff: the descriptor is supplied in a3 to the
 * coordinate helper; s2 at the subsequent texture binder is NOT that
 * descriptor. A zero-initialized slot is owned by each scene wrapper.
 * The coordinate hook clears its slot for EVERY card and writes the exact
 * per-ID GIM pointer when ready. The binder consumes it once. */
volatile uint32_t g_tf1_thumb_pending[TF1_THUMB_MODULE_COUNT];
volatile uint32_t g_tf1_thumb_bind_all_hits;
/* Count per-ID coordinate hits and actual custom GIM substitutions,
 * without logging inside the hot render callback. */
volatile uint32_t g_tf1_thumb_coord_custom_hits;
volatile uint32_t g_tf1_thumb_bind_custom_hits;
#endif

/* Query loaded modules by name, not fixed address: the scene PRXs are
 * repeatedly unloaded and reloaded. Never assume an address/UID persists. */
static int lookup_module(const char *name, SceKernelModuleInfo *info, SceUID *uid)
{
    SceUID ids[64]; int count = 0, i;
    if (sceKernelGetModuleIdList(ids, sizeof(ids), &count) < 0) return -1;
    if (count > 64) count = 64;
    for (i=0; i<count; ++i) {
        memset(info,0,sizeof(*info)); info->size=sizeof(*info);
        if (sceKernelQueryModuleInfo(ids[i],info) < 0 || strcmp(info->name,name))
            continue;
        *uid=ids[i];
        return 1;
    }
    return 0;
}

void tf1_thumb_try_install_modules(void)
{
    static SceUID logged_uid[TF1_THUMB_MODULE_COUNT];
    static uintptr_t logged_base[TF1_THUMB_MODULE_COUNT];
    static int logged_result[TF1_THUMB_MODULE_COUNT] = {777,777,777,777};
    int i;
    for (i=0; i<TF1_THUMB_MODULE_COUNT; ++i) {
        SceKernelModuleInfo info;
        SceUID uid=0;
#ifdef TF1_THUMB_DIRECT_GIM
        static void (*const coords[4])(void) = {
            tf1_thumb_wrapper_deck, tf1_thumb_wrapper_select,
            tf1_thumb_wrapper_deck_swap, tf1_thumb_wrapper_recipe
        };
        static void (*const binds[4])(void) = {
            tf1_thumb_bind_deck, tf1_thumb_bind_select,
            tf1_thumb_bind_swap, tf1_thumb_bind_recipe
        };
        uintptr_t wrapper=(uintptr_t)coords[i];
#else
        uintptr_t wrapper=(uintptr_t)(i==2 ?
            &tf1_thumb_wrapper_deck_swap : &tf1_thumb_wrapper_deck_select);
#endif
        uintptr_t base;
        volatile uint32_t *words;
        uint32_t replacement=0;
        int found, status;
        unsigned intr;
#ifdef TF1_THUMB_DIRECT_GIM
        volatile uint32_t *bind_site;
        uint32_t bind_original, bind_replacement;
        int bind_plan;
#endif
        found=lookup_module(tf1_thumb_sites[i].module_name,&info,&uid);
        if (found!=1) {
            logged_uid[i]=0; logged_base[i]=0; logged_result[i]=777;
#ifdef TF1_THUMB_DIRECT_GIM
            g_tf1_thumb_bind_mask &= ~(1u << i);
#endif
            continue;
        }
        base=(uintptr_t)info.text_addr;
        words=(volatile uint32_t *)base;
        intr=sceKernelCpuSuspendIntr();
#ifndef TF1_THUMB_DIRECT_GIM
        status=tf1_thumb_validate_patch((const uint32_t *)base, info.text_size,
                   base, &tf1_thumb_sites[i], wrapper, &replacement);
#else
        bind_site=words + (tf1_thumb_sites[i].call_off+0x24u)/4u;
        if (tf1_thumb_pair_is_patched((const uint32_t *)base,info.text_size,
                base,&tf1_thumb_sites[i],wrapper,(uintptr_t)binds[i])) {
            /* Already installed. The scene's original neighboring instructions
             * need not remain byte-for-byte identical after initialization. */
            status=1;
            bind_plan=1;
        } else {
            status=tf1_thumb_validate_patch((const uint32_t *)base,
                info.text_size,base,&tf1_thumb_sites[i],wrapper,&replacement);
            bind_plan=tf1_thumb_validate_bind((const uint32_t *)base,
                info.text_size,base,&tf1_thumb_sites[i],
                (uintptr_t)binds[i],&bind_replacement);
        }
        /* Fail closed. Do not enable the custom-coordinate path unless
         * the corresponding native GIM texture binder can also be patched. */
        if (bind_plan < 0) status=bind_plan;
        if (status == 1 && bind_plan == 0) status=-6;
        if (status == 0 && bind_plan == 1) status=-7;
        if (status==0) {
            bind_original=*bind_site;
            *bind_site=bind_replacement;
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            if (tf1_thumb_validate_bind((const uint32_t *)base,
                info.text_size,base,&tf1_thumb_sites[i],
                (uintptr_t)binds[i],&bind_replacement)!=1) {
                *bind_site=bind_original;
                sceKernelDcacheWritebackInvalidateAll();
                sceKernelIcacheInvalidateAll();
                status=-8;
            }
        }
#endif
        /* Keep the coordinate hook's branch in both build modes.  When
         * THUMB_DIRECT_GIM=0 this is the original 4Q donor hook path. */
        if (status==0) {
            words[tf1_thumb_sites[i].call_off/4u]=replacement;
            sceKernelDcacheWritebackInvalidateAll();
            sceKernelIcacheInvalidateAll();
            status = tf1_thumb_validate_patch((const uint32_t *)base,
                  info.text_size,base,&tf1_thumb_sites[i],wrapper,&replacement);
            if (status != 1) {
#ifdef TF1_THUMB_DIRECT_GIM
                *bind_site=bind_original;
#endif
                words[tf1_thumb_sites[i].call_off/4u] = 0x0C000000u |
                    (((uint32_t)(base + tf1_thumb_sites[i].helper_off) >> 2) & 0x03FFFFFFu);
                sceKernelDcacheWritebackInvalidateAll();
                sceKernelIcacheInvalidateAll();
                status=-4;
            } else status=0;
        } else if (status==1) {
#ifdef TF1_THUMB_DIRECT_GIM
            if (bind_plan != 1) status=-9;
            else status=0;
#else
            status=0;
#endif
        }
#ifdef TF1_THUMB_DIRECT_GIM
        if (!status) g_tf1_thumb_bind_mask |= 1u << i;
        else g_tf1_thumb_bind_mask &= ~(1u << i);
#endif
        sceKernelCpuResumeIntr(intr);
        if (logged_uid[i]!=uid || logged_base[i]!=base || logged_result[i]!=status) {
#ifdef TF1_THUMB_DIRECT_GIM
            sceKernelPrintf("[TF1M] thumb direct GIM module=%s install=%d targets=dynamic\n",
                            tf1_thumb_sites[i].module_name,status);
            if (status < 0) {
                uint32_t co=tf1_thumb_sites[i].call_off;
                uint32_t bo=co+0x24u;
                uint32_t want_co=0x0C000000u|((wrapper>>2)&0x03FFFFFFu);
                uint32_t want_bo=0x0C000000u|(((uintptr_t)binds[i]>>2)&0x03FFFFFFu);
                sceKernelPrintf("[TF1M] thumb pair module=%s uid=%08X base=%08X "
                    "coord=%08X/%08X bind=%08X/%08X mask=%X\n",
                    tf1_thumb_sites[i].module_name,(unsigned)uid,(unsigned)base,
                    (unsigned)words[co/4u],(unsigned)want_co,
                    (unsigned)words[bo/4u],(unsigned)want_bo,
                    (unsigned)g_tf1_thumb_bind_mask);
            }
#else
            sceKernelPrintf("[TF1M] thumb atlas donor hook module=%s install=%d targets=dynamic donor=4007\n",
                            tf1_thumb_sites[i].module_name,status);
#endif
            logged_uid[i]=uid;logged_base[i]=base;logged_result[i]=status;
        }
    }
#ifdef TF1_THUMB_DIRECT_GIM
    {
        static uint32_t prev_coords, prev_binds;
        static unsigned reports;
        uint32_t coords=g_tf1_thumb_coord_custom_hits;
        uint32_t binds=g_tf1_thumb_bind_custom_hits;
        uint32_t bind_all=g_tf1_thumb_bind_all_hits;
        if ((coords!=prev_coords || binds!=prev_binds) && reports < 12u) {
            sceKernelPrintf("[TF1M] thumb direct hits coord=%u bind=%u bindall=%u mask=%X gim=%08X\n",
                (unsigned)coords,(unsigned)binds,(unsigned)bind_all,
                (unsigned)g_tf1_thumb_bind_mask,(unsigned)g_tf1_thumb_gim_ptr);
            ++reports;
        }
        prev_coords=coords;
        prev_binds=binds;
    }
#endif
}
#else
void tf1_thumb_try_install_modules(void) {}
#endif
