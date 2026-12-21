#include "tf1_dependent_selection.h"
#include "tf1_engine.h"

static int ready(void)
{
    return g_tf1_duel_text_addr && g_tf1_duel_text_addr <= UINT32_MAX - 0x10CF9Cu;
}
static int valid(const Tf1DependentFieldPlan *plan, const Tf1EffectContext *c)
{
    return plan && plan->accepts && c && c->cardref_count <= 2
        && c->operand_count == c->cardref_count;
}
static int same(const Tf1FieldIdentity *a, const Tf1FieldIdentity *b)
{
    return a->serial == b->serial || (a->player == b->player && a->position == b->position);
}
static int allowed(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    unsigned n, const Tf1FieldIdentity prefix[2], const Tf1FieldIdentity *candidate)
{
    if (n && same(prefix, candidate)) return 0;
    return tf1_revalidate_field_identity(candidate) == TF1_STATUS_OK
        && plan->accepts(c, n, prefix, candidate)
        && tf1_revalidate_field_identity(candidate) == TF1_STATUS_OK;
}
static int read_prefix(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    Tf1FieldIdentity prefix[2])
{
    unsigned i;
    for (i = 0; i < c->cardref_count; ++i) {
        Tf1Target selected;
        Tf1FieldIdentity t;
        /* Native reader validates the stored physical reference. Do not call
         * get_revalidated_target: its candidate callback would recurse here. */
        if (get_selected_target(c, i, &selected) != TF1_STATUS_OK
            || tf1_capture_field_identity(selected.player, selected.position, &t) != TF1_STATUS_OK
            || !allowed(plan, c, i, prefix, &t)) return 0;
        prefix[i] = t;
    }
    return 1;
}
static unsigned collect(Tf1FieldIdentity cards[22])
{
    int p, pos;
    unsigned count = 0;
    for (p = 0; p < 2; ++p)
        for (pos = 0; pos < 11; ++pos)
            if (tf1_capture_field_identity(p, pos, cards + count) == TF1_STATUS_OK) ++count;
    return count;
}
static int completion(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    Tf1FieldIdentity prefix[2], unsigned n, const Tf1FieldIdentity *cards, unsigned count)
{
    unsigned i;
    if (n == 2) return 1;
    for (i = 0; i < count; ++i) {
        if (!allowed(plan, c, n, prefix, cards + i)) continue;
        prefix[n] = cards[i];
        if (completion(plan, c, prefix, n + 1, cards, count)) return 1;
    }
    return 0;
}
int tf1_dependent_field_available(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c)
{
    Tf1FieldIdentity prefix[2], cards[22];
    unsigned count;
    if (!valid(plan, c) || !ready() || !read_prefix(plan, c, prefix)) return 0;
    count = collect(cards);
    return completion(plan, c, prefix, c->cardref_count, cards, count);
}
int tf1_dependent_field_accept(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    int player, int position)
{
    Tf1FieldIdentity prefix[2], cards[22], candidate;
    unsigned i, count, n;
    if (!valid(plan, c) || !ready() || !read_prefix(plan, c, prefix)) return 0;
    n = c->cardref_count;
    if (n == 2) {
        for (i = 0; i < 2; ++i)
            if (prefix[i].player == player && prefix[i].position == position) return 1;
        return 0;
    }
    if (tf1_capture_field_identity(player, position, &candidate) != TF1_STATUS_OK
        || !allowed(plan, c, n, prefix, &candidate)) return 0;
    prefix[n] = candidate;
    count = collect(cards);
    return completion(plan, c, prefix, n + 1, cards, count);
}
int tf1_select_dependent_field(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    Tf1EffectContext *previous)
{
    Tf1FieldIdentity prefix[2];
    unsigned before;
    int result;
    if (!valid(plan, c) || !ready() || !tf1_dependent_field_available(plan, c)) return -1;
    before = c->cardref_count;
    if (before == 2) return 1;
    result = select_target(c, previous);
    if (result != 1) return result;
    if (!valid(plan, c) || c->cardref_count != before + 1 || !read_prefix(plan, c, prefix)) return -1;
    if (c->cardref_count == 2) return 1;
    if (!tf1_dependent_field_available(plan, c)) return -1;
    *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr + 0x10CF98u) = 0;
    return 0;
}
Tf1Status tf1_get_dependent_field_pair(const Tf1DependentFieldPlan *plan, Tf1EffectContext *c,
    Tf1FieldIdentity out[2])
{
    Tf1FieldIdentity prefix[2];
    if (!out || !valid(plan, c) || c->cardref_count != 2) return TF1_STATUS_INVALID_ARGUMENT;
    if (!ready()) return TF1_STATUS_ENGINE_UNAVAILABLE;
    if (!read_prefix(plan, c, prefix)
        || tf1_revalidate_field_identity(prefix) != TF1_STATUS_OK
        || tf1_revalidate_field_identity(prefix + 1) != TF1_STATUS_OK) return TF1_STATUS_TARGET_UNAVAILABLE;
    out[0] = prefix[0];
    out[1] = prefix[1];
    return TF1_STATUS_OK;
}
