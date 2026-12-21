/* Compile-only example: replace an EXISTING Spell with an unconditional
 * single-stage action (draw two, then gain 500 LP). This intentionally does
 * not install an unnecessary selection callback or candidate enumerator.
 * Not linked into the PRX; does not prove the effect is legal for every Spell.
 */
#include "tf1_spell_program.h"

TF1_SPELL_TARGETS_NONE(spell_targets);

static int spell_conditions(Tf1EffectContext *ctx, int query)
{
    return tf1_spell_check_selection(&spell_targets, ctx, query, NULL);
}

static int spell_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{
    (void)previous;
    if (effect_draw(ctx, 2u) != TF1_STATUS_OK) return 0;
    (void)effect_gain_lifepoints(ctx, 500u);
    return 0;
}

TF1_SPELL_REGISTER(4348, "Example: draw then gain LP", spell_targets,
                   spell_conditions, NULL, NULL, spell_resolve);
