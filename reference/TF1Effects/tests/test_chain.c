#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include <stdint.h>
#include "tf1_chain.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls;
static int native_return;
int get_effect_event_code(const Tf1EffectContext *ctx)
{ return ctx ? ((ctx->source_event >> 6) & 63) : -1; }
int tf1_host_negate_destroy(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ assert(ctx && prev && ctx != prev); ++calls; prev->runtime_flags |= 0x0E; return native_return; }
static int source_excluded;
int tf1_host_counter_source_excluded(uint16_t id) { (void)id; return source_excluded; }
int get_card_base_type(uint16_t id) { return id == 100 ? 0x16 : id == 101 ? 0x17 : 0x15; }
int main(void)
{
    Tf1EffectContext ctx = {0}, previous = {0};
    unsigned event;
    assert(get_active_chain_count() == -1);
    assert(get_active_chain_context(0) == NULL);
    for (event = 0; event <= 0x24; ++event) {
        ctx.source_event = (uint16_t)((event << 6) | (3u << 12) | 1u);
        assert(condition_effect_event(&ctx, (Tf1EffectEvent)event));
        assert(!condition_effect_event(&ctx, (Tf1EffectEvent)(event+1)));
    }
    assert(!condition_effect_event(NULL, TF1_EVENT_ATTACK_DECLARED));
    assert(!condition_effect_event(&ctx, (Tf1EffectEvent)63));
    previous.runtime_flags = (511u << 6) | 1u;
    assert(tf1_resolve_negate_and_destroy_previous(&ctx, &previous) == 0);
    assert(calls == 0 && previous.runtime_flags == ((511u << 6) | 1u));
    g_tf1_duel_text_addr = 0x09000000;
    native_return = 17;
    assert(tf1_resolve_negate_and_destroy_previous(&ctx, &previous) == 17); /* lifecycle result preserved */
    assert(calls == 1 && condition_effect_is_negated(&previous) && condition_effect_is_terminal(&previous));
    assert((previous.runtime_flags >> 6) == 511 && (previous.runtime_flags & 1u));
    assert(tf1_resolve_negate_and_destroy_previous(&ctx, &previous) == 0 && calls == 1);
    assert(tf1_resolve_negate_and_destroy_previous(&ctx, &ctx) == 0 && calls == 1);
    assert(tf1_resolve_negate_and_destroy_previous(&ctx, NULL) == 0 && calls == 1);
    assert(!condition_effect_is_negated(NULL) && !condition_effect_is_terminal(NULL));
    {
        const size_t size = 0x120000;
        void *memory = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
        Tf1EffectContext *link;
        uint32_t *count;
        int query;
        assert(memory != MAP_FAILED && (uintptr_t)memory <= UINT32_MAX);
        memset(memory, 0, size);
        g_tf1_duel_text_addr = (uint32_t)(uintptr_t)memory;
        link = (Tf1EffectContext *)((unsigned char *)memory + 0x10CCE0);
        count = (uint32_t *)((unsigned char *)memory + 0x10CE60);
        query = (int)(uint32_t)(uintptr_t)link;
        assert(tf1_get_response_context(query) == NULL);
        assert(get_active_chain_count() == 0);
        assert(get_active_chain_context(0) == NULL);
        *count = 1;
        link->card_id = 100; link->source_event = 2u << 1;
        assert(tf1_get_response_context(query) == link);
        assert(get_active_chain_count() == 1);
        assert(get_active_chain_context(0) == link);
        assert(get_active_chain_context(1) == NULL);
        assert(get_active_chain_context(UINT32_MAX) == NULL);
        assert(tf1_get_response_context(query+1) == NULL);
        assert(tf1_get_response_context(query+24) == NULL);
        assert(tf1_get_response_context(9) == NULL);
        assert(condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_SPELL));
        assert(condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_SPELL_OR_TRAP));
        assert(!condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        link->card_id = 101;
        assert(condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        source_excluded = 1;
        assert(!condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        source_excluded = 0;
        link->source_event = 11u << 1;
        assert(!condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        link->source_event = 2u << 12;
        assert(!condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        link->source_event = 0; link->runtime_flags = 8;
        assert(!condition_native_counter_response(&ctx, query, TF1_RESPONSE_SOURCE_TRAP));
        *count = 16;
        assert(get_active_chain_count() == 16);
        assert(get_active_chain_context(15) == link + 15);
        assert(tf1_get_response_context(query + 15 * 24) == link + 15);
        assert(get_active_chain_context(16) == NULL);
        *count = 17;
        assert(get_active_chain_count() == -1);
        assert(get_active_chain_context(0) == NULL);
        assert(tf1_get_response_context(query) == NULL);
        munmap(memory, size); g_tf1_duel_text_addr = 0;
        assert(get_active_chain_count() == -1);
        g_tf1_duel_text_addr = UINT32_MAX - 1u;
        assert(get_active_chain_count() == -1);
        assert(get_active_chain_context(0) == NULL);
        g_tf1_duel_text_addr = 0;
    }
    return 0;
}
