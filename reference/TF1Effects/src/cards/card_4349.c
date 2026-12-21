/* Existing Spell 4349: Field monster -> Deck bottom. Four-phase authoring API. */
#include "tf1_spell_program.h"

TF1_SPELL_TARGETS_FIELD(spell_targets, condition_is_targetable_monster, NULL, NULL);

/* 3. SELECTION: internally supplies native accept_candidate (slot1). */
static int spell_select(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    return tf1_spell_select_cards(&spell_targets, ctx, prev);
}

/* 4. RESOLUTION: always revalidates the physically selected target. */
static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *prev)
{
    (void)prev;
    return tf1_spell_resolve_field_action(ctx, 0u, TF1_SPELL_FIELD_RETURN_DECK_BOTTOM);
}

TF1_SPELL_REGISTER(4349, "Spell coverage B: Field monster -> Deck bottom", spell_targets, NULL, NULL, spell_select, spell_resolve);

