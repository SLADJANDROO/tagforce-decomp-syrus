#ifndef TF1_EFFECT_H
#define TF1_EFFECT_H

#include <stddef.h>
#include <stdint.h>

#include "constants.h"

/* Exact 0x18-byte context passed by libduel_eng to card callbacks. */
typedef struct __attribute__((packed)) Tf1EffectContext {
    uint16_t card_id;          /* +0x00 external Card ID */
    uint16_t source_event;     /* +0x02 player/location/event packed field */
    uint16_t runtime_flags;    /* +0x04 lifecycle flags and source serial */
    uint8_t cardref_count;     /* +0x06 number of CardRef operands */
    uint8_t operand_count;     /* +0x07 total operands, including overflow */
    uint16_t operand[5];       /* +0x08 .. +0x10 inline operands */
    uint16_t overflow_base;    /* +0x12 base in the global overflow pool */
    uint32_t event_payload;    /* +0x14 event-specific payload */
} Tf1EffectContext;

/* The first four bytes are the complete input read by the main lookup. */
typedef struct __attribute__((packed)) Tf1EffectLookupContext {
    uint16_t card_id;
    uint8_t player_flags;
    uint8_t group_flags;
} Tf1EffectLookupContext;

/* Operational names: the original Konami symbols are unavailable. */
typedef enum Tf1EffectGroup {
    TF1_EFFECT_GROUP_PRIMARY = 0,
    TF1_EFFECT_GROUP_FIELD_REVEAL = 1,
    TF1_EFFECT_GROUP_SPECIAL_PROXY = 2,
    TF1_EFFECT_GROUP_FACEUP_MANUAL = 3
} Tf1EffectGroup;

/*
 * Human-facing lifecycle:
 * check_feasibility -> accept_candidate -> prepare_cost -> select_operands
 * -> resolve.
 *
 * resolve: 0 completes; nonzero remains/resumes.
 * accept_candidate: 0 rejects the candidate.
 * check_feasibility: 0 rejects, 1 requests normal candidate validation,
 *                    >=2 bypasses ordinary candidate enumeration.
 * prepare_cost/select_operands: a positive result means completed.
 */
typedef int (*Tf1ResolveCallback)(Tf1EffectContext *, Tf1EffectContext *);
typedef int (*Tf1AcceptCandidateCallback)(
    Tf1EffectContext *, int player, int position
);
typedef int (*Tf1CheckFeasibilityCallback)(
    Tf1EffectContext *, int query_argument
);
typedef int (*Tf1PrepareCostCallback)(
    Tf1EffectContext *, Tf1EffectContext *
);
typedef int (*Tf1SelectOperandsCallback)(
    Tf1EffectContext *, Tf1EffectContext *
);

/*
 * CandidateEnumeratorRegistry callback. The native list builder supplies the
 * requesting/destination player, owning effect Card ID and an effect-specific
 * parameter. Card code normally delegates to candidates_add_from_zone() or
 * candidates_add_special_summon_from_zone().
 */
typedef void (*Tf1CandidateEnumeratorCallback)(
    int requesting_player, uint32_t effect_card_id, uint32_t parameter
);

typedef enum Tf1CallbackKind {
    TF1_CALLBACK_NONE = 0,
    TF1_CALLBACK_LOCAL = 1,
    TF1_CALLBACK_DUEL_OFFSET = 2
} Tf1CallbackKind;

/* Semantic union members let the compiler type-check author code. */
typedef union Tf1CallbackTarget {
    Tf1ResolveCallback resolve;
    Tf1AcceptCandidateCallback accept_candidate;
    Tf1CheckFeasibilityCallback check_feasibility;
    Tf1PrepareCostCallback prepare_cost;
    Tf1SelectOperandsCallback select_operands;
    void (*raw)(void);
    uint32_t duel_offset;
} Tf1CallbackTarget;

typedef struct Tf1CallbackBinding {
    Tf1CallbackKind kind;
    Tf1CallbackTarget target;
} Tf1CallbackBinding;

#define TF1_NO_CALLBACK \
    { TF1_CALLBACK_NONE, { .duel_offset = 0 } }
#define TF1_RESOLVE(function_name) \
    { TF1_CALLBACK_LOCAL, { .resolve = (function_name) } }
#define TF1_ACCEPT_CANDIDATE(function_name) \
    { TF1_CALLBACK_LOCAL, { .accept_candidate = (function_name) } }
#define TF1_CHECK_FEASIBILITY(function_name) \
    { TF1_CALLBACK_LOCAL, { .check_feasibility = (function_name) } }
#define TF1_PREPARE_COST(function_name) \
    { TF1_CALLBACK_LOCAL, { .prepare_cost = (function_name) } }
#define TF1_SELECT_OPERANDS(function_name) \
    { TF1_CALLBACK_LOCAL, { .select_operands = (function_name) } }
#define TF1_DUEL_CALLBACK(offset_value) \
    { TF1_CALLBACK_DUEL_OFFSET, { .duel_offset = (offset_value) } }

/* One sparse main-effect registration owned by a card. */
typedef struct Tf1Effect {
    Tf1EffectGroup group;
    Tf1CallbackBinding resolve;
    Tf1CallbackBinding accept_candidate;
    Tf1CallbackBinding check_feasibility;
    Tf1CallbackBinding prepare_cost;
    Tf1CallbackBinding select_operands;
} Tf1Effect;

enum {
    TF1_CARD_FLAG_NONE = 0,
    TF1_CARD_FLAG_OVERRIDE_VANILLA = 1u << 0,
    TF1_CARD_FLAG_NEW_CARD = 1u << 1
};

/* One card_XXXX.c exports one descriptor with this exact symbol convention. */
typedef struct Tf1Card {
    uint16_t card_id;
    uint16_t effect_count;
    uint32_t flags;
    const char *debug_name;
    const Tf1Effect *effects;
    Tf1CandidateEnumeratorCallback enumerate_candidates;
} Tf1Card;

#define TF1_ARRAY_COUNT(array_value) \
    (sizeof(array_value) / sizeof((array_value)[0]))

#define TF1_DEFINE_CARD_WITH_CANDIDATES( \
    card_id_value, name_value, effects_value, enumerator_value \
) \
    typedef char tf1_card_id_##card_id_value##_must_be_custom[ \
        ((card_id_value) >= TF1_CUSTOM_CARD_ID_MIN \
            && (card_id_value) <= TF1_CUSTOM_CARD_ID_MAX) ? 1 : -1 \
    ]; \
    const Tf1Card tf1_card_##card_id_value = { \
        (uint16_t)(card_id_value), \
        (uint16_t)TF1_ARRAY_COUNT(effects_value), \
        TF1_CARD_FLAG_NONE, \
        (name_value), \
        (effects_value), \
        (enumerator_value) \
    }

#define TF1_DEFINE_CARD(card_id_value, name_value, effects_value) \
    TF1_DEFINE_CARD_WITH_CANDIDATES( \
        card_id_value, name_value, effects_value, NULL \
    )

#define TF1_DEFINE_VANILLA_OVERRIDE_WITH_CANDIDATES( \
    card_id_value, name_value, effects_value, enumerator_value \
) \
    typedef char tf1_card_id_##card_id_value##_must_fit_u16[ \
        ((card_id_value) >= 0 \
            && (card_id_value) <= TF1_CUSTOM_CARD_ID_MAX) ? 1 : -1 \
    ]; \
    const Tf1Card tf1_card_##card_id_value = { \
        (uint16_t)(card_id_value), \
        (uint16_t)TF1_ARRAY_COUNT(effects_value), \
        TF1_CARD_FLAG_OVERRIDE_VANILLA, \
        (name_value), \
        (effects_value), \
        (enumerator_value) \
    }

#define TF1_DEFINE_VANILLA_OVERRIDE(card_id_value, name_value, effects_value) \
    TF1_DEFINE_VANILLA_OVERRIDE_WITH_CANDIDATES( \
        card_id_value, name_value, effects_value, NULL \
    )

/* Private native ABI record. Card source files never instantiate this type. */
typedef struct Tf1CardEffectEntry {
    uint32_t card_id;
    uint32_t slot0;
    uint32_t slot1;
    uint32_t slot2;
    uint32_t slot3;
    uint32_t slot4;
} Tf1CardEffectEntry;

typedef char Tf1EffectContext_must_be_24_bytes[
    sizeof(Tf1EffectContext) == TF1_NATIVE_EFFECT_CONTEXT_SIZE ? 1 : -1
];
typedef char Tf1EffectLookupContext_must_be_4_bytes[
    sizeof(Tf1EffectLookupContext) == 4 ? 1 : -1
];
typedef char Tf1CardEffectEntry_must_be_24_bytes[
    sizeof(Tf1CardEffectEntry) == TF1_CARD_EFFECT_ENTRY_SIZE ? 1 : -1
];
typedef char Tf1CardEffectEntry_slot0_offset[
    offsetof(Tf1CardEffectEntry, slot0) == 0x04 ? 1 : -1
];
typedef char Tf1CardEffectEntry_slot4_offset[
    offsetof(Tf1CardEffectEntry, slot4) == 0x14 ? 1 : -1
];

#endif
