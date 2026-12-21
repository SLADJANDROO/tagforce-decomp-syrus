#include "tf1_stat_formula.h"

static unsigned provider_key(uint16_t card_id, Tf1StatSourceKind kind)
{ return ((unsigned)card_id << 2) | (unsigned)kind; }

Tf1Status tf1_stat_formula_plan_init(Tf1StatFormulaPlan *plan,
    const Tf1StatFormulaProvider *providers, unsigned count)
{
    unsigned index, previous = 0;
    if (!plan || (count && !providers)) return TF1_STATUS_INVALID_ARGUMENT;
    for (index = 0; index < count; ++index) {
        const Tf1StatFormulaProvider *provider = &providers[index];
        unsigned key;
        if (!provider->card_id || provider->card_id > TF1_CARD_ID_MASK
            || provider->kind < TF1_STAT_SOURCE_CONTINUOUS || provider->kind > TF1_STAT_SOURCE_UNION
            || !provider->calculate) return TF1_STATUS_INVALID_ARGUMENT;
        key = provider_key(provider->card_id, provider->kind);
        if (index && key <= previous) return TF1_STATUS_INVALID_ARGUMENT;
        previous = key;
    }
    *plan = (Tf1StatFormulaPlan){providers, count};
    return TF1_STATUS_OK;
}

const Tf1StatFormulaProvider *tf1_find_stat_formula_provider(
    const Tf1StatFormulaPlan *plan, Tf1StatSourceKind kind, uint16_t provider_card_id)
{
    unsigned low = 0, high, key;
    if (!plan || (plan->count && !plan->providers) || !provider_card_id
        || provider_card_id > TF1_CARD_ID_MASK || kind < TF1_STAT_SOURCE_CONTINUOUS
        || kind > TF1_STAT_SOURCE_UNION) return NULL;
    high = plan->count;
    key = provider_key(provider_card_id, kind);
    while (low < high) {
        unsigned middle = low + (high - low) / 2;
        const Tf1StatFormulaProvider *provider = &plan->providers[middle];
        unsigned current = provider_key(provider->card_id, provider->kind);
        if (key < current) high = middle;
        else if (key > current) low = middle + 1;
        else return provider;
    }
    return NULL;
}

Tf1Status tf1_evaluate_source_stat_formula(const Tf1StatFormulaPlan *plan,
    Tf1StatSourceKind kind, uint16_t provider_card_id, const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *target, Tf1StatDelta *delta)
{
    const Tf1StatFormulaProvider *provider;
    Tf1Status status;
    Tf1StatFormulaInput input;
    Tf1StatDelta result = {0, 0};
    if (!plan || !source || !target || !delta || (plan->count && !plan->providers)
        || !provider_card_id || provider_card_id > TF1_CARD_ID_MASK
        || kind < TF1_STAT_SOURCE_CONTINUOUS || kind > TF1_STAT_SOURCE_UNION
        || target->position >= TF1_FIELD_MONSTER_POSITION_COUNT)
        return TF1_STATUS_INVALID_ARGUMENT;
    status = tf1_revalidate_field_identity(source);
    if (status != TF1_STATUS_OK) return status;
    status = tf1_revalidate_field_identity(target);
    if (status != TF1_STATUS_OK) return status;
    provider = tf1_find_stat_formula_provider(plan, kind, provider_card_id);
    if (provider) {
        input = (Tf1StatFormulaInput){*source, *target, kind, provider_card_id};
        status = provider->calculate(&input, provider->parameters, &result);
        if (status != TF1_STATUS_OK) return status;
        if (result.attack < -65535 || result.attack > 65535
            || result.defense < -65535 || result.defense > 65535)
            return TF1_STATUS_INVALID_ARGUMENT;
        /* Read-only callbacks are required; revalidation also prevents
         * applying a staged result to replaced instances. */
        status = tf1_revalidate_field_identity(source);
        if (status != TF1_STATUS_OK) return status;
        status = tf1_revalidate_field_identity(target);
        if (status != TF1_STATUS_OK) return status;
    }
    *delta = result;
    return TF1_STATUS_OK;
}
