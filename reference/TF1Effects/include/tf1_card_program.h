#ifndef TF1_CARD_PROGRAM_H
#define TF1_CARD_PROGRAM_H

/* Common authoring surface. Group selects an original dispatch context, not
 * a card type. This layer does not add trigger admission or passive lifetime.
 * Existing selection/cost primitives are shared with the Spell interface.
 */
#include "tf1_spell_program.h"
#include "tf1_card_groups.inc"
#include "tf1_candidate_registry.h"

typedef Tf1SpellSelection Tf1CardSelection;
typedef Tf1SpellCost Tf1CardCost;
#define TF1_CARD_TARGETS_NONE TF1_SPELL_TARGETS_NONE
#define TF1_CARD_TARGETS_FIELD TF1_SPELL_TARGETS_FIELD
#define TF1_CARD_TARGETS_FIELD_STATE TF1_SPELL_TARGETS_FIELD_STATE
#define TF1_CARD_TARGETS_OFFFIELD TF1_SPELL_TARGETS_OFFFIELD
#define tf1_card_check_selection tf1_spell_check_selection
#define tf1_card_select_cards tf1_spell_select_cards
#define tf1_card_prepare_cost tf1_spell_prepare_cost

/* Declare one named program per original context. Multiple FIELD/NONE
 * programs can be registered on one card. OFFFIELD programs must use
 * TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES for context-aware enumeration.
 */
#define TF1_CARD_PROGRAM(ID, KEY, GROUP, SELECTION, CONDITIONS, COST, SELECT, RESOLVE) \
    typedef char KEY##_original_group_required[ \
        ((GROUP) >= 0 && (GROUP) < 4 && \
         (TF1_CARD_ORIGINAL_GROUP_MASK_##ID & (1u << (GROUP)))) ? 1 : -1]; \
    static int KEY##_accept(Tf1EffectContext *ctx, int player, int position) { \
        return tf1_spell_accept_field_candidate(&(SELECTION), ctx, player, position); \
    } \
    static int __attribute__((unused)) KEY##_predicate(uint16_t card_id) { \
        return tf1_spell_candidate_matches(&(SELECTION), card_id); \
    } \
    static void __attribute__((unused)) KEY##_enumerate(int player, uint32_t id, uint32_t parameter) { \
        (void)id; (void)parameter; \
        if ((int)SELECTION##_mode == (int)TF1_SPELL_OFFFIELD_SELECTION) \
            (void)tf1_spell_enumerate_candidates(&(SELECTION), player, KEY##_predicate); \
    } \
    enum { KEY##_group = (GROUP) }; \
    static const Tf1Effect KEY = { \
        .group = (Tf1EffectGroup)(GROUP), \
        .resolve = { TF1_CALLBACK_LOCAL, { .resolve = (RESOLVE) } }, \
        .accept_candidate = { ((int)SELECTION##_mode == (int)TF1_SPELL_FIELD_SELECTION ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), { .accept_candidate = KEY##_accept } }, \
        .check_feasibility = { ((uintptr_t)(CONDITIONS) ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), { .check_feasibility = (CONDITIONS) } }, \
        .prepare_cost = { ((uintptr_t)(COST) ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), { .prepare_cost = (COST) } }, \
        .select_operands = { ((int)SELECTION##_mode != (int)TF1_SPELL_NO_SELECTION && (uintptr_t)(SELECT) ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), { .select_operands = (SELECT) } } \
    }

/* Use an array of named programs, one entry per main group. The registry
 * already sorts each group and rejects duplicate contexts before publishing.
 * Unregistered groups continue to fall back to vanilla.
 */
#define TF1_CARD_REGISTER_PROGRAMS(ID, NAME, PROGRAMS) \
    TF1_DEFINE_VANILLA_OVERRIDE(ID, NAME, PROGRAMS)

/* Same group extraction and group-2/event-0x23 proxy as the lookup assembly. */
static inline unsigned tf1_card_context_group(const Tf1EffectContext *ctx)
{
    unsigned group = (ctx->source_event >> 12) & 3u;
    unsigned event = (ctx->source_event >> 6) & 0x3fu;
    return group == 2u && event == TF1_LOOKUP_GROUP2_PROXY_EVENT_CODE ? 0u : group;
}

typedef struct Tf1CardCandidateRoute {
    unsigned group;
    Tf1CandidateEnumeratorCallback enumerate;
} Tf1CardCandidateRoute;
#define TF1_CARD_CANDIDATE_ROUTE(KEY) { KEY##_group, KEY##_enumerate }

#define TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(ID, NAME, PROGRAMS, ROUTES) \
    static void tf1_card_##ID##_enumerate(int player, uint32_t id, uint32_t parameter) { \
        const Tf1EffectContext *ctx = tf1_candidate_current_context(id); \
        unsigned i; \
        if (ctx == NULL || id != (ID)) return; \
        for (i = 0; i < TF1_ARRAY_COUNT(ROUTES); ++i) { \
            if ((ROUTES)[i].group == tf1_card_context_group(ctx)) { \
                (ROUTES)[i].enumerate(player, id, parameter); \
                return; \
            } \
        } \
    } \
    TF1_DEFINE_VANILLA_OVERRIDE_WITH_CANDIDATES(ID, NAME, PROGRAMS, tf1_card_##ID##_enumerate)

#endif
