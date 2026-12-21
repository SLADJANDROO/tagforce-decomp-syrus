#include "tf1_stats.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <psputilsforkernel.h>
#define STAT_HOOK_OFFSET 0xED250u
#define NATIVE_REGISTER_RECORD_OFFSET 0xC14E4u
static uint32_t bound_base, hook_jump;
static volatile uint32_t *site(uint32_t base)
{ return (volatile uint32_t *)(uintptr_t)(base + STAT_HOOK_OFFSET); }
static void flush(void)
{ sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll(); }
static int code_matches(uint32_t base, uint32_t first, uint32_t second)
{
    volatile uint32_t *words = site(base);
    if (words[0] != first || words[1] != second) {
#ifdef TF1_STAT_DIAGNOSTIC
        unsigned before = (unsigned)words[0];
#endif
        /* PPSSPP can replace a block's first opcode with an EmuHack marker.
         * Targeted invalidation restores its real opcode before ownership
         * comparison. A genuine foreign patch still fails the comparison. */
        sceKernelIcacheInvalidateRange((void *)(uintptr_t)(base + STAT_HOOK_OFFSET), 8u);
#ifdef TF1_STAT_DIAGNOSTIC
        sceKernelPrintf("[TF1M] stat code before=%08X after=%08X expected=%08X delay=%08X\n",
            before, (unsigned)words[0], (unsigned)first, (unsigned)words[1]);
#endif
    }
    return words[0] == first && words[1] == second;
}
int tf1_stat_backend_bind(uint32_t base)
{
    uintptr_t target;
    volatile uint32_t *words;
    if (!base || base > UINT32_MAX - STAT_HOOK_OFFSET - 8u) return -1;
    if (bound_base) return bound_base == base && code_matches(base, hook_jump, 0) ? 0 : -1;
    words = site(base);
    if (!code_matches(base, 0x10000404u, 0)) return -1;
#ifdef TF1_HOST_TEST
    target = (uintptr_t)base + 0x1000u;
#else
    extern void tf1_stat_additive_hook(void);
    target = (uintptr_t)tf1_stat_additive_hook;
#endif
    if (((target ^ (base + STAT_HOOK_OFFSET + 4u)) & 0xF0000000u) != 0) return -1;
    hook_jump = 0x08000000u | (((uint32_t)target >> 2) & 0x03ffffffu);
    bound_base = base;
    words[0] = hook_jump;
    words[1] = 0;
    flush();
    return 0;
}
int tf1_stat_backend_restore(void)
{
    if (!bound_base || !code_matches(bound_base, hook_jump, 0)) return -1;
    site(bound_base)[0] = 0x10000404u;
    site(bound_base)[1] = 0;
    flush();
    tf1_stat_backend_forget();
    return 0;
}
void tf1_stat_backend_forget(void) { bound_base = 0; hook_jump = 0; }
static Tf1Status modify_stats(Tf1EffectContext *context, const Tf1FieldIdentity *target,
    Tf1Stat stat, int delta, int record_class)
{
    typedef int (*RegisterRecord)(Tf1EffectContext *, int, int, unsigned, int, unsigned);
    RegisterRecord register_record;
    Tf1Status status;
    unsigned operation, magnitude, key;
    if (!context || stat < TF1_STAT_ATTACK || stat > TF1_STAT_BOTH || !delta || delta < -65535 || delta > 65535)
        return TF1_STATUS_INVALID_ARGUMENT;
    status = tf1_revalidate_field_identity(target);
    if (status != TF1_STATUS_OK) return status;
    if (target->position >= TF1_FIELD_MONSTER_POSITION_COUNT) return TF1_STATUS_INVALID_ARGUMENT;
    if (record_class == 3 && get_field_face_state(target->player, target->position) != TF1_FACE_STATE_UP)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    if (tf1_stat_backend_bind(g_tf1_duel_text_addr) != 0) return TF1_STATUS_ENGINE_UNAVAILABLE;
    /* Cache syscalls can yield. Check the instance again after binding or
     * normalizing a JIT block before dispatching to its coordinates. */
    status = tf1_revalidate_field_identity(target);
    if (status != TF1_STATUS_OK) return status;
    if (record_class == 3 && get_field_face_state(target->player, target->position) != TF1_FACE_STATE_UP)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    operation = 1u + (unsigned)stat * 2u + (delta < 0 ? 1u : 0u);
    key = 0x6000u | (operation << 10);
    magnitude = (unsigned)(delta < 0 ? -delta : delta);
#ifdef TF1_HOST_TEST
    {
        extern int tf1_host_register_stat_record(Tf1EffectContext *, int, int, unsigned, int, unsigned);
        register_record = tf1_host_register_stat_record;
    }
#else
    register_record = (RegisterRecord)tf1_engine_address(NATIVE_REGISTER_RECORD_OFFSET);
#endif
    /* C14E4 checks native source applicability via E7FD8 before CMD36.
     * PSP EABI supplies class in t0 and magnitude in t1. */
    return register_record(context, target->player, target->position, key, record_class, magnitude)
        ? TF1_STATUS_OK : TF1_STATUS_TARGET_UNAVAILABLE;
}

Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *context,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta)
{ return modify_stats(context, target, stat, delta, 2); }

Tf1Status effect_modify_stats_while_face_up(Tf1EffectContext *context,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta)
{ return modify_stats(context, target, stat, delta, 3); }
