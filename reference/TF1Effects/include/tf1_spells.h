#ifndef TF1_SPELLS_H
#define TF1_SPELLS_H

/* Authoring helpers for overwriting effects of existing TF1 Spell cards.
 * The game engine, not this library, owns selection, target identity and
 * resolution mechanics. No persistent native hooks are installed here.
 */
#include "tf1_api.h"

typedef enum Tf1SpellCostKind {
    TF1_SPELL_COST_NONE = 0,
    TF1_SPELL_COST_DISCARD = 1,
    TF1_SPELL_COST_LIFEPOINTS = 2,
    TF1_SPELL_COST_RELEASE = 3
} Tf1SpellCostKind;

typedef struct Tf1SpellCost {
    Tf1SpellCostKind kind;
    unsigned amount;  /* number of cards or LP, depending on kind */
} Tf1SpellCost;

/* NULL is equivalent to a no-cost spell. Invalid specifications fail closed.
 * Call from native check_feasibility / prepare_cost phases respectively.
 */
int tf1_spell_cost_is_feasible(
    const Tf1EffectContext *context, const Tf1SpellCost *cost
);
int tf1_spell_prepare_cost(
    Tf1EffectContext *current, const Tf1SpellCost *cost
);
/* Retains 2 (custom-enumerator bypass) from the off-field feasibility gate. */
int tf1_spell_off_field_is_feasible(
    Tf1EffectContext *context, int query_argument, const Tf1SpellCost *cost
);

typedef enum Tf1SpellFieldAction {
    TF1_SPELL_FIELD_DESTROY = 1,
    TF1_SPELL_FIELD_BANISH,
    TF1_SPELL_FIELD_RETURN_HAND,
    TF1_SPELL_FIELD_RETURN_DECK_TOP,
    TF1_SPELL_FIELD_RETURN_DECK_BOTTOM,
    TF1_SPELL_FIELD_SEND_GRAVEYARD
} Tf1SpellFieldAction;

/* Always resolves (returns 0 to slot0). Revalidates the physical CardRef
 * before operating; invalid/moved/illegal targets are not acted upon.
 */
int tf1_spell_resolve_field_action(
    Tf1EffectContext *context, unsigned operand_index,
    Tf1SpellFieldAction action
);

/* Card registration is implemented by tf1_spell_program.h.
 * Deliberately no action-specific templates: each effect is authored from
 * conditions, cost, selection, resolution and shared primitive calls.
 */

#endif
