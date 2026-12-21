#include <assert.h>
#include "../probes/continuous_formula/provider.h"
int main(void)
{
    Tf1StatFormulaInput input = {.provider_card_id=4675, .kind=TF1_STAT_SOURCE_CONTINUOUS};
    Tf1StatDelta out = {1,2};
    assert(probe_formula_plan.count == 1);
    assert(probe_formula_plan.providers[0].card_id == 4675);
    assert(probe_shadow_formula(&input, NULL, &out) == TF1_STATUS_OK);
    assert(out.attack == 500 && out.defense == 300);
    input.provider_card_id = 4348; out = (Tf1StatDelta){1,2};
    assert(probe_shadow_formula(&input,NULL,&out) == TF1_STATUS_INVALID_ARGUMENT);
    assert(out.attack == 1 && out.defense == 2);
    return 0;
}
