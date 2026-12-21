#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_stats.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls, flushes, got_key, got_value;
static int got_class;
static int expected_position = 2;
static volatile uint32_t *jit_site;
static uint32_t jit_original, jit_marker;
static unsigned range_invalidations;
static unsigned invalidate_target_on_range;
static Tf1Status validity = TF1_STATUS_OK;
static Tf1FaceState face_state = TF1_FACE_STATE_UP;
Tf1FaceState get_field_face_state(int player, int position)
{ assert(player == 1 && position == expected_position); return face_state; }
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *id)
{ return id ? validity : TF1_STATUS_INVALID_ARGUMENT; }
void sceKernelDcacheWritebackInvalidateAll(void) { ++flushes; }
void sceKernelIcacheInvalidateAll(void) { ++flushes; }
void sceKernelIcacheInvalidateRange(const void *address, unsigned size)
{
    assert(size == 8u); ++range_invalidations;
    if (jit_site && address == (const void *)jit_site && jit_site[0] == jit_marker)
        jit_site[0] = jit_original;
    if (invalidate_target_on_range) validity = TF1_STATUS_TARGET_UNAVAILABLE;
}
int tf1_host_register_stat_record(Tf1EffectContext *ctx, int player, int position, unsigned key, int mode, unsigned value)
{ assert(ctx && player == 1 && position == expected_position); ++calls; got_key = key; got_class = mode; got_value = value; return 1; }
int main(void)
{
    const size_t size = 0x120000;
    void *memory = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    uint32_t *words;
    Tf1FieldIdentity id = {4008, 1, 1, 2};
    Tf1EffectContext ctx = {0};
    unsigned stat;
    assert(memory != MAP_FAILED && (uintptr_t)memory <= UINT32_MAX);
    memset(memory, 0, size);
    g_tf1_duel_text_addr = (uint32_t)(uintptr_t)memory;
    words = (uint32_t *)((unsigned char *)memory + 0xED250);
    assert(effect_modify_stats_until_end_turn(&ctx, &id, TF1_STAT_ATTACK, 500) == TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(calls == 0 && flushes == 0);
    words[0] = 0x10000404;
    for (stat = 0; stat < 3; ++stat) {
        assert(effect_modify_stats_until_end_turn(&ctx, &id, (Tf1Stat)stat, 500) == TF1_STATUS_OK);
        assert(got_key == (0x6000u | ((1u + stat*2u) << 10)) && got_value == 500 && got_class == 2);
        assert(effect_modify_stats_until_end_turn(&ctx, &id, (Tf1Stat)stat, -65535) == TF1_STATUS_OK);
        assert(got_key == (0x6000u | ((2u + stat*2u) << 10)) && got_value == 65535);
    }
    assert(calls == 6 && flushes == 2); /* install once */
    face_state = TF1_FACE_STATE_DOWN;
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_BOTH, 500) == TF1_STATUS_TARGET_UNAVAILABLE);
    face_state = TF1_FACE_STATE_UNKNOWN;
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_BOTH, 500) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 6 && flushes == 2);
    face_state = TF1_FACE_STATE_UP;
    for (stat = 0; stat < 3; ++stat) {
        assert(effect_modify_stats_while_face_up(&ctx, &id, (Tf1Stat)stat, -500) == TF1_STATUS_OK);
        assert(got_key == (0x6000u | ((2u + stat*2u) << 10)) && got_value == 500 && got_class == 3);
    }
    assert(calls == 9 && flushes == 2);
    jit_site = words; jit_original = words[0]; jit_marker = 0x68001234;
    words[0] = jit_marker;
    id.position = expected_position = 3;
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_BOTH, 500) == TF1_STATUS_OK);
    assert(calls == 10 && words[0] == jit_original && got_key == 0x7400 && got_class == 3);
    /* The same target also receives another dispatch after recompilation. */
    words[0] = jit_marker;
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_BOTH, 500) == TF1_STATUS_OK);
    assert(calls == 11 && words[0] == jit_original && flushes == 2 && range_invalidations >= 2);
    words[0] = jit_marker; invalidate_target_on_range = 1;
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_BOTH, 500) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 11); /* replacement during cache normalization is rejected */
    invalidate_target_on_range = 0; validity = TF1_STATUS_OK;
    assert(effect_modify_stats_until_end_turn(&ctx, &id, TF1_STAT_ATTACK, 0) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_modify_stats_until_end_turn(&ctx, &id, TF1_STAT_ATTACK, -2147483647-1) == TF1_STATUS_INVALID_ARGUMENT);
    validity = TF1_STATUS_TARGET_UNAVAILABLE;
    assert(effect_modify_stats_until_end_turn(&ctx, &id, TF1_STAT_ATTACK, 100) == TF1_STATUS_TARGET_UNAVAILABLE);
    validity = TF1_STATUS_OK;
    id.position = 5;
    assert(effect_modify_stats_until_end_turn(&ctx, &id, TF1_STAT_ATTACK, 100) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_modify_stats_while_face_up(&ctx, &id, TF1_STAT_ATTACK, 100) == TF1_STATUS_INVALID_ARGUMENT);
    assert(calls == 11);
    {
        uint32_t owned_jump = words[0];
        words[0] = 123;
        assert(tf1_stat_backend_restore() < 0 && words[0] == 123);
        words[0] = owned_jump;
    }
    assert(tf1_stat_backend_restore() == 0);
    assert(words[0] == 0x10000404 && words[1] == 0 && flushes == 4);
    munmap(memory, size);
    return 0;
}
