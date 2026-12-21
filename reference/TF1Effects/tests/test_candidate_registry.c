#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>

#include "constants.h"
#include "tf1_api.h"
#include "tf1_deck_tools.h"
#include "tf1_candidate_registry.h"

typedef struct CandidateEntry {
    uint32_t card_id;
    uint32_t callback;
} CandidateEntry;

volatile uint32_t g_tf1_duel_text_addr;
static unsigned g_cache_flushes;
static uint32_t g_test_base;
static unsigned g_native_list_calls;
static unsigned g_native_selector_calls;

int tf1_call_hand_cost_feasibility(
    uintptr_t function_address,
    int player,
    unsigned count,
    int excluded_serial
)
{
    (void)function_address;
    (void)player;
    (void)count;
    (void)excluded_serial;
    return 1;
}

void sceKernelDcacheWritebackInvalidateAll(void)
{
    ++g_cache_flushes;
}

void sceKernelIcacheInvalidateAll(void)
{
    ++g_cache_flushes;
}

static uint32_t *word_at(uint32_t base, uint32_t offset)
{
    return (uint32_t *)(uintptr_t)(base + offset);
}

static uint32_t make_jal_address(uintptr_t target)
{
    return 0x0C000000u
        | (((uint32_t)target >> 2) & 0x03FFFFFFu);
}

static uint32_t make_jal(const void *target)
{
    return make_jal_address((uintptr_t)target);
}

static uint32_t native_jal(uint32_t base, uint32_t target_offset)
{
    return make_jal_address((uintptr_t)base + target_offset);
}

static unsigned top_added;
void tf1_host_top_add(int p,int z,int index)
{assert(p==0&&z==TF1_ZONE_DECK);assert(index==0||index==2);++top_added;}
static int prefix_predicate(uint16_t id){return id!=4002;}

int tf1_host_test_native_list_build(
    int requesting_player,
    int mode,
    uint32_t effect_card_id,
    uint32_t parameter
)
{
    (void)requesting_player;
    (void)parameter;
    ++g_native_list_calls;

    assert(mode == 6 || mode == 8 || mode == 41 || mode == 9);
    assert(effect_card_id == 4344u);
    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET)
        == make_jal((const void *)&tf1_candidate_dispatch_reset_custom));
    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET)
        == make_jal((const void *)&tf1_candidate_dispatch_reset_custom));

    return 77;
}

int tf1_host_exact2_selector(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{
 (void)previous;
 assert(tf1_candidate_current_context(ctx->card_id)==ctx);
 return tf1_candidate_dispatch_effect_list_custom(0,8,ctx->card_id,0);
}
int tf1_host_up_to2_selector(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{(void)previous;assert(tf1_candidate_current_context(ctx->card_id)==ctx);return tf1_candidate_dispatch_effect_list_custom(0,41,ctx->card_id,0);}
int tf1_host_test_native_selector(
    Tf1EffectContext *current,
    Tf1EffectContext *previous
)
{
    (void)previous;
    ++g_native_selector_calls;
    assert(current != NULL && current->card_id == 4344u);
    assert(tf1_candidate_current_context(4344u) == current);
    assert(tf1_candidate_current_context(4345u) == NULL);

    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET)
        == make_jal((const void *)&tf1_candidate_dispatch_delta_custom));
    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET)
        == make_jal((const void *)&tf1_candidate_dispatch_effect_list_custom));

    /* Simulate A45F8 reaching its A46CC call. */
    assert(tf1_candidate_dispatch_effect_list_custom(0, 6, 4344u, 123u) == 77);

    /* Deep 470F0 call sites must already be vanilla again after A46CC returns. */
    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET)
        == native_jal(g_test_base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    assert(*word_at(g_test_base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET)
        == native_jal(g_test_base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    return 88;
}

int main(void)
{
    const size_t image_size = 0x00120000u;
    void *mapping;
    uint32_t base;
    CandidateEntry *vanilla;
    CandidateEntry vanilla_copy[TF1_DUEL_CANDIDATE_REGISTRY_VANILLA_COUNT];
    Tf1EffectContext context;
    unsigned index;

#ifdef MAP_32BIT
    mapping = mmap(NULL, image_size, PROT_READ | PROT_WRITE,
        MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
#else
    mapping = mmap((void *)0x10000000u, image_size, PROT_READ | PROT_WRITE,
        MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED, -1, 0);
#endif
    assert(mapping != MAP_FAILED);
    assert((uintptr_t)mapping <= UINT32_MAX);
    base = (uint32_t)(uintptr_t)mapping;
    g_test_base = base;
    memset(mapping, 0, image_size);
    {
        uint16_t *field = (uint16_t *)((unsigned char *)mapping + TF1_DUEL_PLAYER_STATE_OFFSET
            + TF1_DUEL_PLAYER_STATE_STRIDE + TF1_DUEL_FIELD_CARD_ARRAY_OFFSET
            + 10u * TF1_DUEL_FIELD_CARD_STRIDE);
        assert(get_field_face_state(1, 10) == TF1_FACE_STATE_UNKNOWN); /* unbound */
        g_tf1_duel_text_addr = base;
        assert(get_field_face_state(1, 10) == TF1_FACE_STATE_UNKNOWN); /* empty */
        field[0] = 4348;
        field[4] = 0;
        assert(get_field_face_state(1, 10) == TF1_FACE_STATE_DOWN);
        field[4] = 1;
        assert(get_field_face_state(1, 10) == TF1_FACE_STATE_UP);
        field[4] = 2;
        assert(get_field_face_state(1, 10) == TF1_FACE_STATE_UNKNOWN);
        assert(get_field_face_state(1, 11) == TF1_FACE_STATE_UNKNOWN);
        assert(get_field_face_state(-1, 0) == TF1_FACE_STATE_UNKNOWN);
        g_tf1_duel_text_addr = 0;
        field[0] = field[4] = 0;
    }
    {
     unsigned *n=word_at(base,TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_DECK_COUNT_OFFSET);
     uint32_t *cards=word_at(base,TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_DECK_ARRAY_OFFSET);
     g_tf1_duel_text_addr=base;*n=4;cards[0]=4001;cards[1]=4002;cards[2]=4003;cards[3]=4004;
     assert(candidates_add_top_deck(0,3,prefix_predicate)==2&&top_added==2);
     *n=1000;assert(get_off_field_zone_count(0,TF1_ZONE_DECK)==-1);
     assert(candidates_add_top_deck(0,3,prefix_predicate)==0&&top_added==2);
     *n=0;g_tf1_duel_text_addr=0;
    }
    memset(&context, 0, sizeof(context));
    context.card_id = 4344u;

    vanilla = (CandidateEntry *)(uintptr_t)(base
        + TF1_DUEL_CANDIDATE_REGISTRY_BASE_OFFSET);
    for (index = 0; index < TF1_DUEL_CANDIDATE_REGISTRY_VANILLA_COUNT; ++index) {
        vanilla[index].card_id = 5000u + index;
        vanilla[index].callback = base + 0x100u + index * 4u;
    }
    /* A custom override may have an existing native enumerator. Its row is
     * preserved byte-for-byte; no global dispatch/table replacement occurs. */
    vanilla[0].card_id = 4344u;
    memcpy(vanilla_copy, vanilla, sizeof(vanilla_copy));

    *word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET) = 0x27BDFFF0u;
    *word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET + 4) = 0x00A04821u;
    *word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET) = 0x27BDFFF0u;
    *word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET + 4) = 0xAFBF000Cu;
    /* Model the PSP loader: all five JAL sites are R_MIPS_26 relocated. */
    *word_at(base, TF1_DUEL_CANDIDATE_FEASIBILITY_CALL_OFFSET) =
        native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET);
    *word_at(base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET) =
        native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET);
    *word_at(base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET) =
        native_jal(base, TF1_DUEL_GENERIC_LIST_BUILD_OFFSET);
    *word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET) =
        native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET);
    *word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET) =
        native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET);

    /* Regression guard: runtime JAL words are not the link-time file words. */
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET)
        != 0x0C02E30Au);
    assert(*word_at(base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET)
        != 0x0C011C3Cu);

    assert(tf1_candidate_registry_bind(base) == TF1_CANDIDATE_REGISTRY_OK);
    assert(tf1_candidate_registry_count() == 5u);
    assert(tf1_candidate_has_custom(4344u));
    assert(tf1_candidate_has_custom(4345u));
    assert(tf1_candidate_has_custom(4346u));
    assert(tf1_candidate_has_custom(4347u));
    assert(!tf1_candidate_has_custom(4348u));
    assert(!tf1_candidate_has_custom(4349u));
    assert(tf1_candidate_has_custom(4350u));

    /* Bind itself MUST NOT patch a single candidate/list call site. */
    assert(*word_at(base, TF1_DUEL_CANDIDATE_FEASIBILITY_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_GENERIC_LIST_BUILD_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));

    assert(tf1_candidate_current_context(4344u) == NULL);
    assert(tf1_candidate_dispatch_context_count(NULL, 0, 0) == TF1_CANDIDATE_REGISTRY_ERROR_ARGUMENT);
    /* Simulate one custom select_operands callback. */
    assert(tf1_candidate_dispatch_selector_custom(&context, NULL) == 88);
    assert(tf1_candidate_current_context(4344u) == NULL);
    assert(g_native_selector_calls == 1u);
    assert(g_native_list_calls == 1u);
    assert(tf1_candidate_dispatch_selector_exact2(&context,NULL)==77);
    assert(tf1_candidate_current_context(4344u)==NULL);
    assert(g_native_list_calls==2u);
    assert(tf1_candidate_dispatch_selector_up_to2(&context,NULL)==77);
    assert(tf1_candidate_dispatch_order_list(&context,3)>=0);
    assert(tf1_candidate_current_context(context.card_id)==NULL);
    assert(tf1_candidate_dispatch_effect_list_custom(0,9,context.card_id,0)==TF1_CANDIDATE_REGISTRY_ERROR_SCOPED_PATCH);
    assert(tf1_candidate_dispatch_order_list(&context,33)==TF1_CANDIDATE_REGISTRY_ERROR_ARGUMENT);
    assert(tf1_candidate_current_context(4344u)==NULL);
    assert(g_native_list_calls==4u);
    assert(tf1_candidate_dispatch_effect_list_custom(0,41,4344u,0)==TF1_CANDIDATE_REGISTRY_ERROR_SCOPED_PATCH);
    assert(tf1_candidate_dispatch_effect_list_custom(0,8,4344u,0)==TF1_CANDIDATE_REGISTRY_ERROR_SCOPED_PATCH);

    /* Every native instruction is vanilla again before the C callback returns. */
    assert(*word_at(base, TF1_DUEL_CANDIDATE_FEASIBILITY_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_GENERIC_LIST_BUILD_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));

    /* Vanilla table and global dispatchers are untouched. */
    assert(*word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET) == 0x27BDFFF0u);
    assert(*word_at(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET) == 0x27BDFFF0u);
    assert(memcmp(vanilla, vanilla_copy, sizeof(vanilla_copy)) == 0);

    tf1_candidate_registry_restore(base);
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SELECTOR_COUNT_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_COUNT_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_EFFECT_LIST_CALL_OFFSET)
        == native_jal(base, TF1_DUEL_GENERIC_LIST_BUILD_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_0_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    assert(*word_at(base, TF1_DUEL_CANDIDATE_SCOPED_RESET_CALL_1_OFFSET)
        == native_jal(base, TF1_DUEL_CANDIDATE_ENUMERATE_RESET_OFFSET));
    assert(g_cache_flushes >= 10u);

    munmap(mapping, image_size);
    puts("candidate zero-persistent-hook host test: OK");
    return 0;
}

int tf1_host_append1_selector(Tf1EffectContext *c,Tf1EffectContext *p)
{(void)c;(void)p;return -1;}
