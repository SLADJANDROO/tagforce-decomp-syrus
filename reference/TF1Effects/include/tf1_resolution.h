#ifndef TF1_RESOLUTION_H
#define TF1_RESOLUTION_H
#include "tf1_api.h"
/* Caller-owned state for one admitted effect invocation. Keep the callback
 * array alive, reset for each new invocation, and never share state between
 * simultaneous effects. This does not allocate/native-register an invocation. */
typedef struct Tf1ResolveSequence {
    const Tf1ResolveCallback *steps;
    Tf1EffectContext *context;
    unsigned count;
    unsigned next;
    unsigned running;
} Tf1ResolveSequence;
Tf1Status tf1_resolve_sequence_init(Tf1ResolveSequence *sequence,
    const Tf1ResolveCallback *steps, unsigned count);
/* Runs completed steps once; a nonzero native result preserves that step and
 * is returned through native_result unchanged. On OK, propagate native_result
 * as the resolve callback return. Cost/selection have different conventions
 * and must not be used as sequence steps. Validation failure changes neither
 * sequence nor native_result. */
Tf1Status tf1_resolve_sequence_run(Tf1ResolveSequence *sequence,
    Tf1EffectContext *context, Tf1EffectContext *previous, int *native_result);
#endif
