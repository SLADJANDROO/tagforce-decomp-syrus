/* Host simulation of the existing-Spell authoring layer, not PSP runtime. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "tf1_spells.h"
#include "tf1_spell_program.h"
#include "tf1_filters.h"
#include "tf1_stats.h"

typedef char test_original_spell_group_4828_is_1[
    TF1_SPELL_ORIGINAL_GROUP_4828 == 1 ? 1 : -1];
typedef char test_original_spell_group_5174_is_3[
    TF1_SPELL_ORIGINAL_GROUP_5174 == 3 ? 1 : -1];

extern const Tf1Card tf1_card_4344, tf1_card_4345, tf1_card_4346;
extern const Tf1Card tf1_card_4347, tf1_card_4348, tf1_card_4349;
extern const Tf1Card tf1_card_4350;

static unsigned api_calls;
static unsigned action_calls;
static int last_player,last_destination;
static unsigned last_amount;
static Tf1OffFieldZone last_zone;
static Tf1SpecialSummonAuthorization last_auth;
static Tf1CardPredicate last_predicate;
static unsigned last_operand;
static int gate_ok = 1;
static int last_action;

enum { ACTION_DESTROY = 1, ACTION_BANISH, ACTION_HAND, ACTION_TOP, ACTION_BOTTOM, ACTION_GY };

static Tf1FaceState field_face = TF1_FACE_STATE_UP;
Tf1FaceState get_field_face_state(int player, int position)
{ (void)player; (void)position; return field_face; }
uint16_t get_field_card_id(int player, int position)
{
    (void)player; (void)position;
    return 6315u;
}
int condition_card_is_monster(uint16_t id) { return id == 6315 || id == 100 || id == 101 || id == 102; }
int get_card_base_atk(uint16_t id) { return id == 101 ? 1750 : id == 102 ? -1 : 1500; }
int get_card_base_level(uint16_t id) { return id == 100 || id == 101 || id == 102 ? 4 : 8; }
int get_card_base_def(uint16_t id) { (void)id; return 2000; }
int get_card_base_attribute(uint16_t id) { (void)id; return 0; }
int get_card_kind(uint16_t id) { (void)id; return 0; }
int get_card_icon(uint16_t id) { (void)id; return 0; }

unsigned candidates_add_from_zone(int source_player, Tf1OffFieldZone zone, Tf1CardPredicate predicate)
{
    ++api_calls; last_player = source_player; last_zone = zone; last_predicate = predicate;
    return 1;
}
unsigned candidates_add_top_deck(int p,unsigned count,Tf1CardPredicate predicate)
{++api_calls;last_player=p;last_zone=TF1_ZONE_DECK;last_amount=count;last_predicate=predicate;return count;}
unsigned candidates_add_special_summon_from_zone(
    int destination_player, int source_player, Tf1OffFieldZone zone,
    Tf1CardPredicate predicate, Tf1SpecialSummonAuthorization auth
)
{
    last_destination=destination_player;
    ++api_calls; last_player = source_player; last_zone = zone;
    last_predicate = predicate; last_auth = auth;
    return 1;
}
int condition_off_field_selection_is_feasible(Tf1EffectContext *ctx, int query)
{
    assert(ctx != NULL); ++api_calls; last_amount = (unsigned)query; return 2;
}
int select_off_field_cards(Tf1EffectContext *current, Tf1EffectContext *previous)
{
    assert(current != NULL && previous == NULL); ++api_calls; return 77;
}
Tf1Status effect_move_selected_to_hand(Tf1EffectContext *ctx, unsigned i, Tf1OffFieldZone zone)
{
    assert(ctx != NULL); ++action_calls; last_zone = zone; last_operand = i; return TF1_STATUS_OK;
}
Tf1Status effect_special_summon_selected(
    Tf1EffectContext *ctx, unsigned i, Tf1OffFieldZone zone,
    Tf1SpecialSummonAuthorization auth
)
{
    assert(ctx != NULL); ++action_calls; last_zone = zone; last_operand = i;
    last_auth = auth; return TF1_STATUS_OK;
}
int condition_is_targetable_monster(Tf1EffectContext *ctx, int player, int position)
{
    assert(ctx != NULL); ++api_calls; last_player = player;
    last_amount = (unsigned)position; return gate_ok;
}
int condition_is_destroyable_monster(Tf1EffectContext *ctx, int player, int position)
{
    return condition_is_targetable_monster(ctx, player, position);
}
int select_target(Tf1EffectContext *cur, Tf1EffectContext *prev)
{
    assert(cur != NULL && prev == NULL); ++api_calls; return 67;
}
Tf1Status get_revalidated_target(Tf1EffectContext *ctx, unsigned index, Tf1Target *target)
{
    assert(ctx != NULL && target != NULL); ++api_calls; last_operand = index;
    if (!gate_ok) return TF1_STATUS_TARGET_UNAVAILABLE;
    target->player = 1; target->position = 3;
    return TF1_STATUS_OK;
}
#define MOCK_ACTION(NAME, VALUE) \
    Tf1Status NAME(Tf1EffectContext *ctx, Tf1Target t) { \
        assert(ctx != NULL && t.player == 1 && t.position == 3); \
        ++action_calls; last_action = (VALUE); return TF1_STATUS_OK; \
    }
MOCK_ACTION(effect_destroy, ACTION_DESTROY)
MOCK_ACTION(effect_banish, ACTION_BANISH)
MOCK_ACTION(effect_return_to_hand, ACTION_HAND)
MOCK_ACTION(effect_return_to_deck_top, ACTION_TOP)
MOCK_ACTION(effect_return_to_deck_bottom, ACTION_BOTTOM)
MOCK_ACTION(effect_send_to_graveyard, ACTION_GY)

Tf1Status effect_draw(Tf1EffectContext *ctx, unsigned count)
{ assert(ctx != NULL); ++action_calls; last_action = 20; last_amount = count; return TF1_STATUS_OK; }
Tf1Status effect_gain_lifepoints(Tf1EffectContext *ctx, unsigned amount)
{ assert(ctx != NULL); ++action_calls; last_action = 21; last_amount = amount; return TF1_STATUS_OK; }

int condition_discard_cost_is_feasible(const Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; return gate_ok; }
int condition_lifepoint_cost_is_feasible(const Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; return gate_ok; }
int condition_release_cost_is_feasible(const Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; return gate_ok; }
int cost_discard(Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; last_action = 11; return 1; }
int cost_pay_lifepoints(Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; last_action = 12; return 1; }
int cost_release(Tf1EffectContext *ctx, unsigned n)
{ assert(ctx); ++api_calls; last_amount = n; last_action = 13; return 1; }

static Tf1EffectContext effect_ctx;
const Tf1EffectContext *tf1_candidate_current_context(uint32_t id)
{ return effect_ctx.card_id == id ? &effect_ctx : NULL; }

/* v0.3: exactly four authored phase functions, a single generic binding. */
static const Tf1SpellCost program_cost_spec = {
    TF1_SPELL_COST_DISCARD, 1u
};
TF1_SPELL_TARGETS_FIELD(program_selection, condition_is_targetable_monster, NULL, NULL);
static int program_conditions(Tf1EffectContext *ctx, int query)
{
    return tf1_spell_check_selection(&program_selection, ctx, query, &program_cost_spec);
}
static int program_cost(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    return tf1_spell_prepare_cost(ctx, &program_cost_spec);
}
static int program_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    return tf1_spell_select_cards(&program_selection, ctx, prev);
}
static int program_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    return tf1_spell_resolve_field_action(ctx, 0u, TF1_SPELL_FIELD_DESTROY);
}
TF1_SPELL_REGISTER(4342, "test four phases", program_selection,
                   program_conditions, program_cost, program_select, program_resolve);

/* A no-target, no-cost card needs neither slot1, slot3 nor slot4. The
 * database owns the Spell subtype; only slot0 + optional slot2 are ours.
 * This host-only override is NOT included in the PSP build.
 */
TF1_SPELL_TARGETS_NONE(untargeted_selection);
static int untargeted_conditions(Tf1EffectContext *ctx, int query)
{
    return query >= 0 && tf1_spell_check_selection(&untargeted_selection, ctx, query, NULL);
}
static int untargeted_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    if (effect_draw(ctx, 2u) != TF1_STATUS_OK) return 0;
    (void)effect_gain_lifepoints(ctx, 500u);
    return 0;
}
TF1_SPELL_REGISTER(4341, "test no selection: draw then gain LP", untargeted_selection,
                   untargeted_conditions, NULL, NULL, untargeted_resolve);

TF1_SPELL_TARGETS_OFFFIELD(any_card_selection, TF1_ZONE_DECK, NULL, NULL,
                            1u, 0, TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int any_card_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ return tf1_spell_select_cards(&any_card_selection, ctx, prev); }
static int any_card_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ (void)prev; (void)ctx; return 0; }
TF1_SPELL_REGISTER(4343, "test explicit any-card selection", any_card_selection,
                   NULL, NULL, any_card_select, any_card_resolve);

static void check_no_target_and_unfiltered(void)
{
    const Tf1Card *card = &tf1_card_4341;
    const Tf1Effect *fx = &card->effects[0];
    const Tf1Card *unfiltered = &tf1_card_4343;
    const Tf1Effect *ux = &unfiltered->effects[0];
    static const Tf1SpellSelection missing_filter = {
        .kind = TF1_SPELL_OFFFIELD_SELECTION, .zone = TF1_ZONE_DECK
    };
    unsigned before = api_calls;
    assert(card->effect_count == 1 && card->enumerate_candidates == NULL);
    assert(fx->accept_candidate.kind == TF1_CALLBACK_NONE);
    assert(fx->check_feasibility.kind == TF1_CALLBACK_LOCAL);
    assert(fx->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(fx->select_operands.kind == TF1_CALLBACK_NONE);
    assert(fx->resolve.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, 0) == 1);
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, -1) == 0);
    assert(tf1_spell_select_cards(&untargeted_selection, &effect_ctx, NULL) == 1);
    assert(tf1_spell_accept_field_candidate(&untargeted_selection, &effect_ctx, 1, 3) == 0);
    assert(api_calls == before);
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before + 2 && last_action == 21 && last_amount == 500u);

    assert(unfiltered->enumerate_candidates != NULL);
    assert(ux->accept_candidate.kind == TF1_CALLBACK_NONE);
    assert(ux->select_operands.kind == TF1_CALLBACK_LOCAL);
    assert(ux->check_feasibility.kind == TF1_CALLBACK_NONE);
    assert(!tf1_spell_candidate_matches(&missing_filter, 100));
    assert(tf1_spell_candidate_matches(&any_card_selection, 100));
    assert(tf1_spell_candidate_matches(&any_card_selection, 6315));
    assert(!tf1_spell_candidate_matches(&any_card_selection, 0));
    unfiltered->enumerate_candidates(0, 4343u, 0);
    assert(last_predicate != NULL && last_predicate(100) && last_predicate(6315));
    assert(ux->select_operands.target.select_operands(&effect_ctx, NULL) == 77);
}

static void check_four_phase_program(void)
{
    const Tf1Card *card = &tf1_card_4342;
    const Tf1Effect *fx = &card->effects[0];
    unsigned before;
    assert(card->flags == TF1_CARD_FLAG_OVERRIDE_VANILLA);
    assert(card->enumerate_candidates == NULL);
    assert(fx->accept_candidate.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.kind == TF1_CALLBACK_LOCAL);
    assert(fx->prepare_cost.kind == TF1_CALLBACK_LOCAL);
    assert(fx->select_operands.kind == TF1_CALLBACK_LOCAL);
    assert(fx->resolve.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, 3) == 1);
    assert(fx->accept_candidate.target.accept_candidate(&effect_ctx, 1, 3));
    assert(fx->prepare_cost.target.prepare_cost(&effect_ctx, NULL) == 1);
    assert(last_action == 11 && last_amount == 1);
    assert(fx->select_operands.target.select_operands(&effect_ctx, NULL) == 67);
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before + 1 && last_action == ACTION_DESTROY);
    gate_ok = 0;
    before = api_calls;
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, 3) == 0);
    assert(api_calls == before + 1); /* failed cost: do not advance */
    gate_ok = 1;
}

static void check_selection_safety(void)
{
    static const Tf1SpellSelection bad = { .kind = TF1_SPELL_OFFFIELD_SELECTION,
        .zone = TF1_ZONE_DECK };
    static const Tf1SpellSelection invalid_zone = {
        .kind = TF1_SPELL_OFFFIELD_SELECTION,
        .zone = (Tf1OffFieldZone)0xFF,
        .predicate = condition_card_is_monster };
    static const Tf1CardFilter monster = { .flags = TF1_CARD_FILTER_MONSTER };
    static const Tf1SpellSelection valid = {
        .kind = TF1_SPELL_OFFFIELD_SELECTION,
        .zone = TF1_ZONE_DECK, .filter = &monster };
    static const Tf1CardFilter exact = { .flags = TF1_CARD_FILTER_ID, .card_id = 6315u };
    static const Tf1CardFilter wrong = { .flags = TF1_CARD_FILTER_ID, .card_id = 999u };
    const Tf1SpellSelection permitted_field = {
        .kind = TF1_SPELL_FIELD_SELECTION,
        .field_gate = condition_is_targetable_monster,
        .filter = &exact
    };
    const Tf1SpellSelection rejected_field = {
        .kind = TF1_SPELL_FIELD_SELECTION,
        .field_gate = condition_is_targetable_monster,
        .filter = &wrong
    };
    unsigned before = api_calls;
    assert(tf1_spell_accept_field_candidate(&permitted_field, &effect_ctx, 1, 3));
    assert(!tf1_spell_accept_field_candidate(&rejected_field, &effect_ctx, 1, 3));
    before = api_calls;
    assert(!tf1_spell_candidate_matches(&bad, 100));
    assert(!tf1_spell_candidate_matches(NULL, 100));
    assert(!tf1_spell_candidate_matches(&valid, 0));
    assert(tf1_spell_candidate_matches(&valid, 100));
    assert(!tf1_spell_candidate_matches(&valid, 7777));
    assert(tf1_spell_enumerate_candidates(&bad, 0, condition_card_is_monster) == 0);
    assert(tf1_spell_enumerate_candidates(&invalid_zone, 0, condition_card_is_monster) == 0);
    assert(tf1_spell_enumerate_candidates(&valid, 0, NULL) == 0);
    assert(!tf1_spell_accept_field_candidate(&bad, &effect_ctx, 0, 0));
    assert(!tf1_spell_select_cards(&bad, &effect_ctx, NULL));
    assert(!tf1_spell_check_selection(&bad, &effect_ctx, 0, NULL));
    assert(api_calls == before);
    assert(tf1_spell_enumerate_candidates(&valid, 0, condition_card_is_monster) == 1);
    assert(last_predicate == condition_card_is_monster);
}


static void check_offfield(const Tf1Card *card, Tf1OffFieldZone zone, int summon)
{
    const Tf1Effect *fx = &card->effects[0];
    unsigned before;
    assert(card->flags == TF1_CARD_FLAG_OVERRIDE_VANILLA);
    assert(card->effect_count == 1 && card->enumerate_candidates != NULL);
    assert(fx->resolve.kind == TF1_CALLBACK_LOCAL);
    assert(fx->accept_candidate.kind == TF1_CALLBACK_NONE);
    assert(fx->check_feasibility.kind == TF1_CALLBACK_LOCAL);
    assert(fx->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(fx->select_operands.kind == TF1_CALLBACK_LOCAL);
    card->enumerate_candidates(1, card->card_id, 0);
    assert(last_player == 1 && last_zone == zone && last_predicate != NULL);
    if (summon) {
        if (card->card_id == 4347) {
            assert(last_predicate(100) != 0);
            assert(last_predicate(101) == 0);
            assert(last_predicate(102) == 0);
            assert(last_predicate(6315) == 0);
            assert(last_auth == TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
        } else {
            assert(last_predicate(6315) != 0);
            assert(last_predicate(100) == 0);
            assert(last_auth == TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS);
        }
    } else {
        assert(last_predicate(100));
        assert(!last_predicate(7777));
    }
    before = api_calls;
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, 9) == 2);
    assert(api_calls == before + 1 && last_amount == 9);
    assert(fx->select_operands.target.select_operands(&effect_ctx, NULL) == 77);
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before + 1);
    assert(last_zone == zone && last_operand == 0);
}

static void check_field(const Tf1Card *card, int action)
{
    const Tf1Effect *fx = &card->effects[0];
    unsigned before;
    assert(card->flags == TF1_CARD_FLAG_OVERRIDE_VANILLA);
    assert(card->effect_count == 1 && card->enumerate_candidates == NULL);
    assert(fx->resolve.kind == TF1_CALLBACK_LOCAL);
    assert(fx->accept_candidate.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.kind == TF1_CALLBACK_NONE);
    assert(fx->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(fx->select_operands.kind == TF1_CALLBACK_LOCAL);
    assert(fx->accept_candidate.target.accept_candidate(&effect_ctx, 1, 3));
    assert(fx->select_operands.target.select_operands(&effect_ctx, NULL) == 67);
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before + 1 && last_action == action);
    gate_ok = 0;
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before);  /* stale target must not be moved */
    gate_ok = 1;
}


Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out)
{ out->player=player; out->position=position; out->card_id=4008; out->serial=1; return TF1_STATUS_OK; }
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *ctx,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta)
{ assert(ctx && target->player == 1 && target->position == 3 && stat == TF1_STAT_BOTH && delta == 500); ++action_calls; last_action=22; return TF1_STATUS_OK; }
static void check_face_selection(void)
{
    Tf1SpellSelection up = { .kind = TF1_SPELL_FIELD_SELECTION,
        .field_gate = condition_is_targetable_monster, .face_filter = TF1_FIELD_FACE_UP };
    Tf1SpellSelection down = up;
    down.face_filter = TF1_FIELD_FACE_DOWN;
    field_face = TF1_FACE_STATE_UP;
    assert(tf1_spell_accept_field_candidate(&up, &effect_ctx, 1, 3));
    assert(!tf1_spell_accept_field_candidate(&down, &effect_ctx, 1, 3));
    field_face = TF1_FACE_STATE_DOWN;
    assert(!tf1_spell_accept_field_candidate(&up, &effect_ctx, 1, 3));
    assert(tf1_spell_accept_field_candidate(&down, &effect_ctx, 1, 3));
    field_face = TF1_FACE_STATE_UNKNOWN;
    assert(!tf1_spell_accept_field_candidate(&up, &effect_ctx, 1, 3));
    assert(!tf1_spell_accept_field_candidate(&down, &effect_ctx, 1, 3));
    up.face_filter = (Tf1FieldFaceFilter)99;
    assert(!tf1_spell_accept_field_candidate(&up, &effect_ctx, 1, 3));
    assert(!tf1_spell_check_selection(&up, &effect_ctx, 0, NULL));
    field_face = TF1_FACE_STATE_UP;
}

static void check_stat_card(void)
{
    const Tf1Effect *fx = &tf1_card_4348.effects[0];
    unsigned before;
    assert(tf1_card_4348.enumerate_candidates == NULL);
    assert(fx->accept_candidate.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.kind == TF1_CALLBACK_LOCAL);
    assert(fx->prepare_cost.kind == TF1_CALLBACK_NONE);
    assert(fx->select_operands.kind == TF1_CALLBACK_LOCAL);
    assert(fx->check_feasibility.target.check_feasibility(&effect_ctx, 0) == 1);
    assert(fx->accept_candidate.target.accept_candidate(&effect_ctx, 1, 3));
    assert(fx->select_operands.target.select_operands(&effect_ctx, NULL) == 67);
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before+1 && last_action == 22);
    gate_ok = 0;
    before = action_calls;
    assert(fx->resolve.target.resolve(&effect_ctx, NULL) == 0);
    assert(action_calls == before);
    gate_ok = 1;
}

static void check_costs(void)
{
    const Tf1SpellCost costs[] = {
        {TF1_SPELL_COST_NONE, 0}, {TF1_SPELL_COST_DISCARD, 2},
        {TF1_SPELL_COST_LIFEPOINTS, 800}, {TF1_SPELL_COST_RELEASE, 1}
    };
    const Tf1SpellCost bad[] = {
        {TF1_SPELL_COST_NONE, 1}, {TF1_SPELL_COST_DISCARD, 0},
        {TF1_SPELL_COST_LIFEPOINTS, 0}, {TF1_SPELL_COST_RELEASE, 0},
        {(Tf1SpellCostKind)99, 1}
    };
    unsigned i, before;
    assert(tf1_spell_cost_is_feasible(&effect_ctx, NULL) == 1);
    assert(tf1_spell_prepare_cost(&effect_ctx, NULL) == 1);
    assert(tf1_spell_cost_is_feasible(NULL, NULL) == 0);
    assert(tf1_spell_prepare_cost(NULL, NULL) == 0);
    for (i = 0; i < sizeof(bad)/sizeof(bad[0]); ++i) {
        before = api_calls;
        assert(!tf1_spell_cost_is_feasible(&effect_ctx, &bad[i]));
        assert(!tf1_spell_prepare_cost(&effect_ctx, &bad[i]));
        assert(api_calls == before);
    }
    for (i = 0; i < sizeof(costs)/sizeof(costs[0]); ++i) {
        assert(tf1_spell_cost_is_feasible(&effect_ctx, &costs[i]));
        assert(tf1_spell_prepare_cost(&effect_ctx, &costs[i]));
        if (i) assert(last_amount == costs[i].amount);
    }
    assert(tf1_spell_off_field_is_feasible(&effect_ctx, 8, NULL) == 2);
    assert(last_amount == 8);
    assert(tf1_spell_off_field_is_feasible(&effect_ctx, 5, &costs[1]) == 2);
    gate_ok = 0;
    before = api_calls;
    assert(tf1_spell_off_field_is_feasible(&effect_ctx, 5, &costs[1]) == 0);
    assert(api_calls == before + 1); /* cost failure -> skip enumerator */
    gate_ok = 1;
}

static void check_pool_extensions(void)
{
 Tf1SpellSelection s={.kind=TF1_SPELL_OFFFIELD_SELECTION,.zone=TF1_ZONE_HAND,.accept_any=1,.opponent_pool=1};
 assert(tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster)==1&&last_player==1);
 assert(tf1_spell_enumerate_candidates(&s,1,condition_card_is_monster)==1&&last_player==0);
 s.opponent_pool=2;assert(!tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster));s.opponent_pool=0;
 s.deck_prefix=3;assert(!tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster));s.zone=TF1_ZONE_DECK;
 assert(tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster)==3&&last_amount==3);
 s.deck_prefix=33;assert(!tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster));
 s.deck_prefix=0;s.special_summon=1;s.opponent_destination=1;
 assert(tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster)==1&&last_player==0&&last_destination==1);
 assert(tf1_spell_enumerate_candidates(&s,1,condition_card_is_monster)==1&&last_player==1&&last_destination==0);
 s.opponent_pool=1;assert(tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster)==1&&last_player==1&&last_destination==1);
 s.opponent_destination=2;assert(!tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster));
 s.opponent_destination=1;s.special_summon=0;assert(!tf1_spell_enumerate_candidates(&s,0,condition_card_is_monster));
}

int main(void)
{
    const Tf1Card *offfield[] = {
        &tf1_card_4344, &tf1_card_4345, &tf1_card_4346,
        &tf1_card_4347, &tf1_card_4350
    };
    const Tf1OffFieldZone zones[] = {
        TF1_ZONE_DECK, TF1_ZONE_GRAVEYARD, TF1_ZONE_BANISHED,
        TF1_ZONE_DECK, TF1_ZONE_DECK
    };
    unsigned i, before;
    memset(&effect_ctx, 0, sizeof(effect_ctx));
    for (i = 0; i < sizeof(offfield)/sizeof(offfield[0]); ++i) {
        effect_ctx.card_id = offfield[i]->card_id;
        check_offfield(offfield[i], zones[i], i >= 3);
    }
    effect_ctx.card_id = 4348;
    check_stat_card();
    check_face_selection();
    check_field(&tf1_card_4349, ACTION_BOTTOM);
    check_costs();
    check_four_phase_program();
    check_no_target_and_unfiltered();
    check_selection_safety();
    for (i = TF1_SPELL_FIELD_DESTROY; i <= TF1_SPELL_FIELD_SEND_GRAVEYARD; ++i) {
        before = action_calls;
        assert(tf1_spell_resolve_field_action(&effect_ctx, 3, (Tf1SpellFieldAction)i) == 0);
        assert(action_calls == before + 1 && last_action == (int)i);
        assert(last_operand == 3);
    }
    before = api_calls;
    assert(tf1_spell_resolve_field_action(&effect_ctx, 0, (Tf1SpellFieldAction)100) == 0);
    assert(tf1_spell_resolve_field_action(NULL, 0, TF1_SPELL_FIELD_DESTROY) == 0);
    assert(api_calls == before); /* fail closed before touching backend */
    check_pool_extensions();
    puts("existing-spell authoring host test: OK");
    return 0;
}
