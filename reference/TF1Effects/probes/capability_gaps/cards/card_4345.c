#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_dependent_selection.h"
#include "tf1_state.h"

/* The second target depends on the CURRENT DEF of the first, not on a fixed
 * threshold selected by the author. No Type/Attribute/stat-changing payload. */
static int relation(Tf1EffectContext *c, unsigned role, const Tf1FieldIdentity *prefix,
    const Tf1FieldIdentity *candidate)
{
    Tf1EffectiveMonsterState first, second;
    if (candidate->position >= 5
        || get_field_face_state(candidate->player, candidate->position) != TF1_FACE_STATE_UP
        || !condition_is_targetable_monster(c, candidate->player, candidate->position)) return 0;
    if (role == 0) return candidate->player == get_effect_controller(c);
    return candidate->player == get_effect_opponent(c)
        && tf1_read_effective_monster_state(prefix, &first) == TF1_STATUS_OK
        && tf1_read_effective_monster_state(candidate, &second) == TF1_STATUS_OK
        && second.attack <= first.defense;
}
static const Tf1DependentFieldPlan pair = { relation };
static int gate(Tf1EffectContext *c, int p, int pos)
{ return tf1_dependent_field_accept(&pair, c, p, pos); }
TF1_CARD_TARGETS_FIELD(targets, gate, NULL, NULL);
static int conditions(Tf1EffectContext *c, int q)
{ (void)q; return tf1_dependent_field_available(&pair, c) ? 2 : 0; }
static int select_cards(Tf1EffectContext *c, Tf1EffectContext *previous)
{ return tf1_select_dependent_field(&pair, c, previous); }
static int resolve(Tf1EffectContext *c, Tf1EffectContext *previous)
{
    Tf1FieldIdentity selected[2];
    Tf1Target first, second;
    (void)previous;
    if (condition_effect_is_negated(c)
        || tf1_get_dependent_field_pair(&pair, c, selected) != TF1_STATUS_OK) return 0;
    first = (Tf1Target){selected[0].player, selected[0].position};
    second = (Tf1Target){selected[1].player, selected[1].position};
    /* Visible indicators only: the tested capability is the dependent pair.
     * Native movement gates/replacements apply; not an atomic transaction. */
    (void)effect_return_to_hand(c, first);
    (void)effect_return_to_deck_bottom(c, second);
    return 0;
}
TF1_CARD_PROGRAM(4345, probe, TF1_CARD_ORIGINAL_GROUP_4345, targets, conditions, NULL, select_cards, resolve);
static const Tf1Effect programs[] = { probe };
TF1_CARD_REGISTER_PROGRAMS(4345, "Red Medicine: dependent FIELD pair, completion pruning and joint revalidation", programs);
