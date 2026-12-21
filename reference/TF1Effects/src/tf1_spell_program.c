#include "tf1_spell_program.h"
#include "tf1_deck_tools.h"

static int valid_offfield_zone(Tf1OffFieldZone zone)
{
    return zone == TF1_ZONE_HAND || zone == TF1_ZONE_FUSION_DECK
        || zone == TF1_ZONE_DECK || zone == TF1_ZONE_GRAVEYARD
        || zone == TF1_ZONE_BANISHED;
}

static int valid_field_selection(const Tf1SpellSelection *selection)
{
    return selection->field_gate != NULL
        && selection->face_filter >= TF1_FIELD_FACE_ANY
        && selection->face_filter <= TF1_FIELD_FACE_DOWN;
}

static int has_offfield_matcher(const Tf1SpellSelection *selection)
{
    /* Accidentally missing filters must not silently select every card. */
    return selection != NULL &&
        (selection->filter != NULL || selection->predicate != NULL
         || selection->accept_any == 1u) && selection->opponent_pool<=1u
         && selection->opponent_destination<=1u
         && (!selection->opponent_destination || selection->special_summon)
         && selection->deck_prefix<=32u
         && (!selection->deck_prefix || (selection->zone==TF1_ZONE_DECK&&!selection->special_summon));
}

int tf1_spell_candidate_matches(const Tf1SpellSelection *selection, uint16_t card_id)
{
    if (selection == NULL || selection->kind != TF1_SPELL_OFFFIELD_SELECTION
        || card_id == 0u || !has_offfield_matcher(selection)) {
        return 0;
    }
    if (selection->filter != NULL
        && !tf1_card_filter_matches(selection->filter, card_id)) {
        return 0;
    }
    return selection->predicate == NULL || selection->predicate(card_id);
}

int tf1_spell_accept_field_candidate(const Tf1SpellSelection *selection,
                                     Tf1EffectContext *ctx, int player, int position)
{
    if (selection == NULL || selection->kind != TF1_SPELL_FIELD_SELECTION
        || !valid_field_selection(selection) || ctx == NULL) {
        return 0;
    }
    if (!selection->field_gate(ctx, player, position)) {
        return 0;
    }
    if (selection->face_filter != TF1_FIELD_FACE_ANY) {
        Tf1FaceState state = get_field_face_state(player, position);
        if (state == TF1_FACE_STATE_UNKNOWN
            || (selection->face_filter == TF1_FIELD_FACE_UP && state != TF1_FACE_STATE_UP)
            || (selection->face_filter == TF1_FIELD_FACE_DOWN && state != TF1_FACE_STATE_DOWN))
            return 0;
    }
    if (selection->filter != NULL || selection->predicate != NULL) {
        uint16_t card_id = get_field_card_id(player, position);
        if (card_id == 0u) {
            return 0;
        }
        if (selection->filter != NULL
            && !tf1_card_filter_matches(selection->filter, card_id)) {
            return 0;
        }
        if (selection->predicate != NULL && !selection->predicate(card_id)) {
            return 0;
        }
    }
    return 1;
}

unsigned tf1_spell_enumerate_candidates(const Tf1SpellSelection *selection,
                                         int requesting_player,
                                         Tf1CardPredicate predicate)
{
    if (selection == NULL || selection->kind != TF1_SPELL_OFFFIELD_SELECTION
        || !valid_offfield_zone(selection->zone) || predicate == NULL
        || !has_offfield_matcher(selection)) {
        return 0u;
    }
    if (requesting_player<0 || requesting_player>1) return 0;
    if (selection->deck_prefix) return candidates_add_top_deck(
        selection->opponent_pool ? 1-requesting_player : requesting_player,
        selection->deck_prefix,predicate);
    if (selection->special_summon) {
        if (selection->opponent_destination > 1u) return 0u;
        if (selection->authorization != TF1_SPECIAL_SUMMON_STANDARD_EFFECT
            && selection->authorization != TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS) {
            return 0u;
        }
        return candidates_add_special_summon_from_zone(
            selection->opponent_destination ? 1-requesting_player : requesting_player, selection->opponent_pool ? 1-requesting_player : requesting_player, selection->zone,
            predicate, selection->authorization);
    }
    return candidates_add_from_zone(selection->opponent_pool ? 1-requesting_player : requesting_player, selection->zone, predicate);
}

int tf1_spell_select_cards(const Tf1SpellSelection *selection,
                            Tf1EffectContext *current, Tf1EffectContext *previous)
{
    if (selection == NULL || current == NULL) {
        return 0;
    }
    if (selection->kind == TF1_SPELL_NO_SELECTION) {
        return 1; /* Native slot4 should be absent for this topology. */
    }
    if (selection->kind == TF1_SPELL_FIELD_SELECTION && valid_field_selection(selection)) {
        return select_target(current, previous);
    }
    if (selection->kind == TF1_SPELL_OFFFIELD_SELECTION
        && valid_offfield_zone(selection->zone)
        && has_offfield_matcher(selection)) {
        return select_off_field_cards(current, previous);
    }
    return 0;
}

int tf1_spell_check_selection(const Tf1SpellSelection *selection,
                               Tf1EffectContext *current, int query_argument,
                               const Tf1SpellCost *cost)
{
    if (selection == NULL || current == NULL || !tf1_spell_cost_is_feasible(current, cost)) {
        return 0;
    }
    if (selection->kind == TF1_SPELL_NO_SELECTION) {
        return 1; /* Legal no-target phase; other legality checks are authored. */
    }
    if (selection->kind == TF1_SPELL_FIELD_SELECTION) {
        return valid_field_selection(selection) ? 1 : 0;
    }
    if (selection->kind == TF1_SPELL_OFFFIELD_SELECTION
        && valid_offfield_zone(selection->zone)
        && has_offfield_matcher(selection)) {
        return condition_off_field_selection_is_feasible(current, query_argument);
    }
    return 0;
}
