#ifndef TF1_SPELL_PROGRAM_H
#define TF1_SPELL_PROGRAM_H

/* Four-function authoring interface for overrides of existing TF1 Spell IDs.
 * The printed Spell subtype is owned by the game's card database; it is NOT
 * specified here. This API wires only native effect callback registrations.
 * Continuous/equip/field/ritual mechanics need separately proven native
 * policies; declaring a Spell subtype never creates those policies.
 */
#include <stdint.h>
#include "tf1_spells.h"
#include "tf1_filters.h"
#include "tf1_spell_groups.inc" /* generated only for unambiguous original groups */

typedef enum Tf1SpellSelectionKind {
    TF1_SPELL_NO_SELECTION = 0,
    TF1_SPELL_FIELD_SELECTION = 1,
    TF1_SPELL_OFFFIELD_SELECTION = 2
} Tf1SpellSelectionKind;

typedef int (*Tf1SpellFieldGate)(Tf1EffectContext *, int, int);
typedef enum Tf1FieldFaceFilter {
    TF1_FIELD_FACE_ANY = 0,
    TF1_FIELD_FACE_UP = 1,
    TF1_FIELD_FACE_DOWN = 2
} Tf1FieldFaceFilter;

typedef struct Tf1SpellSelection {
    Tf1SpellSelectionKind kind;
    /* FIELD: legality remains the responsibility of a proven native gate. */
    Tf1SpellFieldGate field_gate;
    /* OFFFIELD: candidates are enumerated by the game's native backend. */
    Tf1OffFieldZone zone;
    const Tf1CardFilter *filter;
    Tf1CardPredicate predicate;
    /* Explicit opt-in for an unconstrained off-field candidate pool. */
    unsigned accept_any;
    int special_summon;
    Tf1SpecialSummonAuthorization authorization;
    Tf1FieldFaceFilter face_filter; /* FIELD only; live state, not CARD_Prop */
    unsigned opponent_pool; /* OFFFIELD: 0 own, 1 opponent; chooser unchanged */
    unsigned deck_prefix; /* OFFFIELD Deck only: 0 all, otherwise first1..32 */
    unsigned opponent_destination; /* Special Summon: chooser unchanged, destination opponent. */
} Tf1SpellSelection;

/* The only selection declarations. These express selection topology, never a
 * card type or a card-specific recipe. Exactly one declaration per card file.
 * NAME##_mode is a compile-time constant consumed by registration; there is
 * no redundant mode parameter that can disagree with the selection object.
 */
#define TF1_SPELL_TARGETS_NONE(NAME) \
    enum { NAME##_mode = TF1_SPELL_NO_SELECTION }; \
    static const Tf1SpellSelection NAME = { .kind = TF1_SPELL_NO_SELECTION }

#define TF1_SPELL_TARGETS_FIELD(NAME, GATE, FILTER, PREDICATE) \
    enum { NAME##_mode = TF1_SPELL_FIELD_SELECTION }; \
    static const Tf1SpellSelection NAME = { .kind = TF1_SPELL_FIELD_SELECTION, \
        .field_gate = (GATE), .filter = (FILTER), .predicate = (PREDICATE) }

#define TF1_SPELL_TARGETS_OFFFIELD(NAME, ZONE, FILTER, PREDICATE, ACCEPT_ANY, SUMMON, AUTH) \
    enum { NAME##_mode = TF1_SPELL_OFFFIELD_SELECTION }; \
    static const Tf1SpellSelection NAME = { .kind = TF1_SPELL_OFFFIELD_SELECTION, \
        .zone = (ZONE), .filter = (FILTER), .predicate = (PREDICATE), \
        .accept_any = (ACCEPT_ANY), .special_summon = (SUMMON), \
        .authorization = (AUTH) }

#define TF1_SPELL_TARGETS_FIELD_STATE(NAME, GATE, FILTER, PREDICATE, FACE_FILTER) \
    enum { NAME##_mode = TF1_SPELL_FIELD_SELECTION }; \
    static const Tf1SpellSelection NAME = { .kind = TF1_SPELL_FIELD_SELECTION, \
        .field_gate = (GATE), .filter = (FILTER), .predicate = (PREDICATE), \
        .face_filter = (FACE_FILTER) }

int tf1_spell_candidate_matches(const Tf1SpellSelection *selection, uint16_t card_id);
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *selection,
                                      Tf1EffectContext *ctx, int player, int position);
unsigned tf1_spell_enumerate_candidates(const Tf1SpellSelection *selection,
                                         int requesting_player,
                                         Tf1CardPredicate candidate_match);
int tf1_spell_select_cards(const Tf1SpellSelection *selection,
                            Tf1EffectContext *current, Tf1EffectContext *previous);
int tf1_spell_check_selection(const Tf1SpellSelection *selection,
                               Tf1EffectContext *current, int query_argument,
                               const Tf1SpellCost *cost);

/* A card supplies up to four C functions with native semantic signatures:
 *   conditions(ctx, query)        -> slot2, optional
 *   cost(ctx, previous)           -> slot3, optional
 *   select(ctx, previous)         -> slot4, optional
 *   resolve(ctx, previous)        -> slot0, required
 * The fifth callback (slot1) and off-field enumerator are generated.
 * NULL means a phase has no native callback; no dummy handler is installed.
 * No extra persistent hook, card ID or runtime allocation is introduced.
 * The explicit SELECTION object must be declared via TF1_SPELL_TARGETS_*.
 */
#define TF1_SPELL_REGISTER(ID, NAME, SELECTION, CONDITIONS, COST, SELECT, RESOLVE) \
    static int tf1_spell_##ID##_accept(Tf1EffectContext *ctx, int player, int pos) { \
        return tf1_spell_accept_field_candidate(&(SELECTION), ctx, player, pos); \
    } \
    static int tf1_spell_##ID##_predicate(uint16_t candidate_id) { \
        return tf1_spell_candidate_matches(&(SELECTION), candidate_id); \
    } \
    static void tf1_spell_##ID##_enumerate(int player, uint32_t effect_card_id, uint32_t parameter) { \
        (void)parameter; \
        if (effect_card_id == (uint32_t)(ID)) { \
            (void)tf1_spell_enumerate_candidates(&(SELECTION), player, tf1_spell_##ID##_predicate); \
        } \
    } \
    static const Tf1Effect tf1_spell_##ID##_native_effect[] = { { \
        .group = (Tf1EffectGroup)TF1_SPELL_ORIGINAL_GROUP_##ID, \
        .resolve = { TF1_CALLBACK_LOCAL, { .resolve = (RESOLVE) } }, \
        .accept_candidate = { ((int)(SELECTION##_mode) == (int)TF1_SPELL_FIELD_SELECTION ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), \
                              { .accept_candidate = tf1_spell_##ID##_accept } }, \
        .check_feasibility = { ((uintptr_t)(CONDITIONS) != 0u ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), \
                               { .check_feasibility = (CONDITIONS) } }, \
        .prepare_cost = { ((uintptr_t)(COST) != 0u ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), \
                          { .prepare_cost = (COST) } }, \
        .select_operands = { ((int)(SELECTION##_mode) != (int)TF1_SPELL_NO_SELECTION && \
                              (uintptr_t)(SELECT) != 0u ? TF1_CALLBACK_LOCAL : TF1_CALLBACK_NONE), \
                             { .select_operands = (SELECT) } } \
    } }; \
    TF1_DEFINE_VANILLA_OVERRIDE_WITH_CANDIDATES( \
        ID, NAME, tf1_spell_##ID##_native_effect, \
        ((int)(SELECTION##_mode) == (int)TF1_SPELL_OFFFIELD_SELECTION ? tf1_spell_##ID##_enumerate : NULL) \
    )

#endif
