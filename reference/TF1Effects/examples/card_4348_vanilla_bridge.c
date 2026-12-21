/* Historical example: Dian Keto resolves normally, then draws one card. */

#include <stdint.h>

#include "constants.h"
#include "tf1_effect.h"
#include "tf1_engine.h"

typedef int (*Tf1DrawFunction)(int player, int count);

static int dian_keto_resolve(
    Tf1EffectContext *current,
    Tf1EffectContext *previous
)
{
    Tf1ResolveCallback vanilla_resolve;
    Tf1DrawFunction draw;
    int result;
    int player;

    if (g_tf1_duel_text_addr == 0) {
        return 0;
    }

    vanilla_resolve = (Tf1ResolveCallback)tf1_engine_address(
        TF1_DUEL_DIAN_KETO_RESOLVE_OFFSET
    );
    draw = (Tf1DrawFunction)tf1_engine_address(TF1_DUEL_DRAW_OFFSET);

    result = vanilla_resolve(current, previous);
    player = current->source_event & 1;
    draw(player, 1);
    return result;
}

static const Tf1Effect dian_keto_effects[] = {
    {
        .group = TF1_EFFECT_GROUP_PRIMARY,
        .resolve = TF1_RESOLVE(dian_keto_resolve),
        .accept_candidate = TF1_NO_CALLBACK,
        .check_feasibility = TF1_NO_CALLBACK,
        .prepare_cost = TF1_NO_CALLBACK,
        .select_operands = TF1_DUEL_CALLBACK(
            TF1_DUEL_DEFAULT_OPERATION_CONTEXT_OFFSET
        )
    }
};

TF1_DEFINE_VANILLA_OVERRIDE(
    4348,
    "Dian Keto regression fixture",
    dian_keto_effects
);
