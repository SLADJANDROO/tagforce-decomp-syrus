#include <assert.h>
#include <string.h>
#include "tf1_resolution.h"
static unsigned calls[3];
static int middle_result = 17;
static Tf1EffectContext *expected_previous;
static int first(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ assert(ctx && previous == expected_previous); ++calls[0]; return 0; }
static int middle(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ assert(ctx && previous == expected_previous); ++calls[1]; return middle_result; }
static int last(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{ assert(ctx && previous == expected_previous); ++calls[2]; return 0; }
int main(void)
{
    const Tf1ResolveCallback steps[] = {first, middle, last}, invalid[] = {first, NULL};
    Tf1ResolveSequence sequence = {0}, saved;
    Tf1EffectContext ctx = {0}, other = {0}, previous = {0};
    int result = 99;
    expected_previous = &previous;
    assert(tf1_resolve_sequence_init(&sequence, steps, 3) == TF1_STATUS_OK);
    saved = sequence;
    assert(tf1_resolve_sequence_init(&sequence, invalid, 2) == TF1_STATUS_INVALID_ARGUMENT);
    assert(memcmp(&sequence, &saved, sizeof(sequence)) == 0);
    assert(tf1_resolve_sequence_run(&sequence, NULL, &previous, &result) == TF1_STATUS_INVALID_ARGUMENT);
    assert(result == 99 && calls[0] == 0);
    assert(tf1_resolve_sequence_run(&sequence, &ctx, &previous, &result) == TF1_STATUS_OK);
    assert(result == 17 && calls[0] == 1 && calls[1] == 1 && calls[2] == 0 && sequence.next == 1);
    saved = sequence; result = 99;
    assert(tf1_resolve_sequence_run(&sequence, &other, &previous, &result) == TF1_STATUS_INVALID_ARGUMENT);
    assert(result == 99 && memcmp(&sequence, &saved, sizeof(sequence)) == 0);
    middle_result = -7;
    assert(tf1_resolve_sequence_run(&sequence, &ctx, &previous, &result) == TF1_STATUS_OK);
    assert(result == -7 && calls[0] == 1 && calls[1] == 2 && sequence.next == 1);
    middle_result = 0;
    assert(tf1_resolve_sequence_run(&sequence, &ctx, &previous, &result) == TF1_STATUS_OK);
    assert(result == 0 && calls[0] == 1 && calls[1] == 3 && calls[2] == 1 && sequence.next == 3);
    assert(tf1_resolve_sequence_run(&sequence, &ctx, &previous, &result) == TF1_STATUS_OK);
    assert(result == 0 && calls[0] == 1 && calls[1] == 3 && calls[2] == 1);
    sequence.running = 1;
    assert(tf1_resolve_sequence_run(&sequence, &ctx, &previous, &result) == TF1_STATUS_INVALID_ARGUMENT);
    assert(tf1_resolve_sequence_init(&sequence, NULL, 0) == TF1_STATUS_OK);
    assert(tf1_resolve_sequence_run(&sequence, &other, &previous, &result) == TF1_STATUS_OK && result == 0);
    return 0;
}
