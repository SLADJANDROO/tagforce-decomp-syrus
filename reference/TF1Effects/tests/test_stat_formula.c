#include <assert.h>
#include <string.h>
#include "tf1_stat_formula.h"
static Tf1Status source_status = TF1_STATUS_OK, target_status = TF1_STATUS_OK, callback_status = TF1_STATUS_OK;
static unsigned calls;
static int replace_source, excessive;
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *identity)
{ return identity->position == 10 ? source_status : target_status; }
static Tf1Status calculate(const Tf1StatFormulaInput *input, const void *parameters, Tf1StatDelta *out)
{
    const int *bonus = parameters;
    assert(input->source.card_id == 4348 && input->source.serial == 511);
    assert(input->target.card_id == 4008 && input->target.serial == 9);
    assert(input->kind == TF1_STAT_SOURCE_EQUIPMENT && bonus);
    assert(input->provider_card_id == 4348 || input->provider_card_id == 4390);
    ++calls;
    *out = (Tf1StatDelta){excessive ? 65536 : *bonus, -*bonus};
    if (replace_source) source_status = TF1_STATUS_TARGET_UNAVAILABLE;
    return callback_status;
}
int main(void)
{
    const int bonus = 500;
    const Tf1StatFormulaProvider providers[] = {
        {4348, TF1_STAT_SOURCE_CONTINUOUS, calculate, &bonus},
        {4348, TF1_STAT_SOURCE_EQUIPMENT, calculate, &bonus},
        {4390, TF1_STAT_SOURCE_EQUIPMENT, calculate, &bonus}
    };
    Tf1StatFormulaProvider invalid[2];
    Tf1StatFormulaPlan plan = {0}, saved;
    const Tf1FieldIdentity source = {4348, 511, 1, 10}, target = {4008, 9, 0, 0};
    Tf1StatDelta result = {100, 200};
    assert(tf1_stat_formula_plan_init(&plan, providers, 3) == TF1_STATUS_OK);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_CONTINUOUS, 4348) == &providers[0]);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348) == &providers[1]);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4390) == &providers[2]);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_UNION, 4348) == NULL);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4000) == NULL);
    assert(tf1_find_stat_formula_provider(&plan, TF1_STAT_SOURCE_EQUIPMENT, 5000) == NULL);
    assert(tf1_find_stat_formula_provider(NULL, TF1_STAT_SOURCE_EQUIPMENT, 4348) == NULL);
    saved = plan;
    memcpy(invalid, providers, sizeof(invalid)); invalid[1] = invalid[0];
    assert(tf1_stat_formula_plan_init(&plan, invalid, 2) == TF1_STATUS_INVALID_ARGUMENT);
    assert(memcmp(&plan, &saved, sizeof(plan)) == 0);
    invalid[0] = providers[1]; invalid[1] = providers[0];
    assert(tf1_stat_formula_plan_init(&plan, invalid, 2) == TF1_STATUS_INVALID_ARGUMENT);
    invalid[0] = providers[0]; invalid[0].calculate = NULL;
    assert(tf1_stat_formula_plan_init(&plan, invalid, 1) == TF1_STATUS_INVALID_ARGUMENT);
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_OK);
    assert(calls == 1 && result.attack == 500 && result.defense == -500);
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_UNION, 4348, &source, &target, &result) == TF1_STATUS_OK);
    assert(calls == 1 && result.attack == 0 && result.defense == 0);
    source_status = TF1_STATUS_TARGET_UNAVAILABLE; result = (Tf1StatDelta){100, 200};
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 1 && result.attack == 100 && result.defense == 200);
    source_status = TF1_STATUS_OK; target_status = TF1_STATUS_TARGET_UNAVAILABLE;
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 1 && result.attack == 100);
    target_status = TF1_STATUS_OK; callback_status = TF1_STATUS_ENGINE_UNAVAILABLE;
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(calls == 2 && result.attack == 100);
    callback_status = TF1_STATUS_OK; excessive = 1;
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_INVALID_ARGUMENT);
    assert(calls == 3 && result.attack == 100);
    excessive = 0; replace_source = 1;
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 4 && result.attack == 100);
    assert(tf1_stat_formula_plan_init(&plan, NULL, 0) == TF1_STATUS_OK);
    source_status = TF1_STATUS_OK;
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4348, &source, &target, &result) == TF1_STATUS_OK);
    assert(calls == 4 && result.attack == 0 && result.defense == 0);
    replace_source = 0;
    assert(tf1_stat_formula_plan_init(&plan, providers, 3) == TF1_STATUS_OK);
    assert(tf1_evaluate_source_stat_formula(&plan, TF1_STAT_SOURCE_EQUIPMENT, 4390, &source, &target, &result) == TF1_STATUS_OK);
    assert(calls == 5 && result.attack == 500); /* effective ID differs from physical source */
    return 0;
}
