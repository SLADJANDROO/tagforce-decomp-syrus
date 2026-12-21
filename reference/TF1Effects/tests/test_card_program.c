#include <assert.h>
#include "tf1_card_program.h"
#include "tf1_registry.h"

int tf1_spell_accept_field_candidate(const Tf1SpellSelection *selection,
    Tf1EffectContext *ctx, int player, int position)
{ (void)selection; (void)ctx; (void)player; (void)position; return 0; }
static const Tf1EffectContext *active_context;
static Tf1OffFieldZone enumerated_zone;
static unsigned enumerations;
const Tf1EffectContext *tf1_candidate_current_context(uint32_t id)
{ return active_context && active_context->card_id == id ? active_context : NULL; }
int tf1_spell_candidate_matches(const Tf1SpellSelection *selection, uint16_t id)
{ return selection->kind == TF1_SPELL_OFFFIELD_SELECTION && id != 0; }
unsigned tf1_spell_enumerate_candidates(const Tf1SpellSelection *selection,
    int player, Tf1CardPredicate predicate)
{ (void)player; assert(predicate(100)); enumerated_zone = selection->zone; ++enumerations; return 1; }
TF1_CARD_TARGETS_NONE(no_targets);
static int resolved[2];
static int on_field(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ (void)ctx; (void)prev; ++resolved[0]; return 0; }
static int off_field(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{ (void)ctx; (void)prev; ++resolved[1]; return 0; }
TF1_CARD_PROGRAM(4468, field_program, 1, no_targets, NULL, NULL, NULL, on_field);
TF1_CARD_PROGRAM(4468, grave_program, 2, no_targets, NULL, NULL, NULL, off_field);
static const Tf1Effect programs[] = { field_program, grave_program };
TF1_CARD_REGISTER_PROGRAMS(4468, "Host-only multi-context monster fixture", programs);

TF1_CARD_PROGRAM(4335, trap_program, 0, no_targets, NULL, NULL, NULL, on_field);
static const Tf1Effect trap_programs[] = { trap_program };
TF1_CARD_REGISTER_PROGRAMS(4335, "Host-only Trap fixture", trap_programs);

TF1_CARD_TARGETS_OFFFIELD(deck_selection, TF1_ZONE_DECK, NULL, NULL, 1u, 0, TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
TF1_CARD_TARGETS_OFFFIELD(gy_selection, TF1_ZONE_GRAVEYARD, NULL, NULL, 1u, 0, TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
TF1_CARD_PROGRAM(4310, deck_program, 0, deck_selection, NULL, NULL, NULL, on_field);
TF1_CARD_PROGRAM(4310, gy_program, 2, gy_selection, NULL, NULL, NULL, off_field);
static const Tf1Effect routed_programs[] = { deck_program, gy_program };
static const Tf1CardCandidateRoute routes[] = {
    TF1_CARD_CANDIDATE_ROUTE(deck_program), TF1_CARD_CANDIDATE_ROUTE(gy_program)
};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4310, "Host-only contextual selector fixture", routed_programs, routes);

int main(void)
{
    Tf1EffectContext ctx = {0};
    assert(tf1_card_4468.effect_count == 2);
    assert(tf1_card_4468.effects[0].group == 1);
    assert(tf1_card_4468.effects[1].group == 2);
    assert(tf1_card_4468.enumerate_candidates == NULL);
    assert(tf1_card_4468.effects[0].select_operands.kind == TF1_CALLBACK_NONE);
    assert(tf1_card_4468.effects[0].resolve.target.resolve(&ctx, NULL) == 0);
    assert(tf1_card_4468.effects[1].resolve.target.resolve(&ctx, NULL) == 0);
    assert(resolved[0] == 1 && resolved[1] == 1);
    ctx.card_id = 4310;
    tf1_card_4310.enumerate_candidates(0, 4310, 0);
    assert(enumerations == 0); /* no context: fail closed */
    active_context = &ctx;
    ctx.source_event = 0;
    tf1_card_4310.enumerate_candidates(0, 4310, 0);
    assert(enumerations == 1 && enumerated_zone == TF1_ZONE_DECK);
    ctx.source_event = 2u << 12;
    tf1_card_4310.enumerate_candidates(0, 4310, 0);
    assert(enumerations == 2 && enumerated_zone == TF1_ZONE_GRAVEYARD);
    ctx.source_event = (2u << 12) | (0x23u << 6);
    tf1_card_4310.enumerate_candidates(0, 4310, 0);
    assert(enumerations == 3 && enumerated_zone == TF1_ZONE_DECK);
    ctx.source_event = 1u << 12;
    tf1_card_4310.enumerate_candidates(0, 4310, 0);
    tf1_card_4310.enumerate_candidates(0, 4335, 0);
    assert(enumerations == 3); /* unmapped group or wrong ID */
    active_context = NULL;
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[0] == 1);
    assert(g_tf1_custom_group_table[0][0].card_id == 4335);
    assert(g_tf1_custom_group_count[1] == 1);
    assert(g_tf1_custom_group_count[2] == 1);
    assert(g_tf1_custom_group_count[3] == 0);
    assert(g_tf1_custom_group_table[1][0].card_id == 4468);
    assert(g_tf1_custom_group_table[2][0].card_id == 4468);
    tf1_registry_clear();
    assert(g_tf1_custom_group_count[1] == 0);
    return 0;
}
