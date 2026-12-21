#include "tf1_resolution.h"

Tf1Status tf1_resolve_sequence_init(Tf1ResolveSequence *sequence,
    const Tf1ResolveCallback *steps, unsigned count)
{
    unsigned index;
    if (!sequence || (count && !steps)) return TF1_STATUS_INVALID_ARGUMENT;
    for (index = 0; index < count; ++index)
        if (!steps[index]) return TF1_STATUS_INVALID_ARGUMENT;
    *sequence = (Tf1ResolveSequence){steps, NULL, count, 0, 0};
    return TF1_STATUS_OK;
}

Tf1Status tf1_resolve_sequence_run(Tf1ResolveSequence *sequence,
    Tf1EffectContext *context, Tf1EffectContext *previous, int *native_result)
{
    int result;
    if (!sequence || !context || !native_result || sequence->running
        || sequence->next > sequence->count || (sequence->count && !sequence->steps)
        || (sequence->context && sequence->context != context))
        return TF1_STATUS_INVALID_ARGUMENT;
    sequence->context = context;
    sequence->running = 1;
    while (sequence->next < sequence->count) {
        result = sequence->steps[sequence->next](context, previous);
        if (result != 0) {
            sequence->running = 0;
            *native_result = result;
            return TF1_STATUS_OK;
        }
        ++sequence->next;
    }
    sequence->running = 0;
    *native_result = 0;
    return TF1_STATUS_OK;
}
