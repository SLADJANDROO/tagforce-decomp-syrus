#include <assert.h>
#include <stdint.h>
#include <stdio.h>

#include "tf1_filters.h"

/* Host-only model of the existing public native property getters. */
typedef struct TestCard {
    uint16_t id;
    int monster, atk, def, level, attribute, kind, icon;
} TestCard;

static const TestCard cards[] = {
    { 100, 1, 1700, 1200, 4, 2, 3, 5 },
    { 101, 1, 1701, 1200, 4, 2, 3, 5 },
    { 102, 1, -1,   -1, 4, 1, 1, 0 },
    { 103, 1, 1000, 2000, 5, 2, 3, 5 },
    { 104, 0,    0,    0, 0, 0, 0, 1 },
    { 105, 1,  500,  900,-1, 2, 3, 5 },
    { 6315,1,3000, 3000, 8, 2, 3, 5 }
};

static unsigned getter_calls;
static const TestCard *card(uint16_t id)
{
    unsigned i;
    ++getter_calls;
    for (i=0; i<sizeof(cards)/sizeof(cards[0]); ++i)
        if (cards[i].id == id) return &cards[i];
    return NULL;
}

#define GETTER(fn, field) int fn(uint16_t id) { \
    const TestCard *v = card(id); return v ? v->field : -1; \
}
/* Avoid side effects in unused mock fields; mirrors public Tf1Api signatures. */
int condition_card_is_monster(uint16_t id) {
    const TestCard *v = card(id); return v != NULL && v->monster;
}
GETTER(get_card_base_atk, atk)
GETTER(get_card_base_def, def)
GETTER(get_card_base_level, level)
GETTER(get_card_base_attribute, attribute)
GETTER(get_card_kind, kind)
GETTER(get_card_icon, icon)

int main(void)
{
    const Tf1CardFilter prior_4347 = {
        .flags = TF1_CARD_FILTER_MONSTER | TF1_CARD_FILTER_ATK_MIN
           | TF1_CARD_FILTER_ATK_MAX | TF1_CARD_FILTER_LEVEL_MAX,
        .min_atk = 0, .max_atk = 1700, .max_level = 4
    };
    const Tf1CardFilter exact_4350 = {
        .flags = TF1_CARD_FILTER_ID, .card_id = 6315
    };
    const Tf1CardFilter compound = {
        .flags = TF1_CARD_FILTER_MONSTER | TF1_CARD_FILTER_DEF_MIN
            | TF1_CARD_FILTER_ATTRIBUTE | TF1_CARD_FILTER_KIND
            | TF1_CARD_FILTER_ICON,
        .min_def = 1200, .attribute = 2, .kind = 3, .icon = 5
    };
    const Tf1CardFilter all = {0};
    const Tf1CardFilter inverted_range = {
        .flags = TF1_CARD_FILTER_ATK_MIN | TF1_CARD_FILTER_ATK_MAX,
        .min_atk = 3000, .max_atk = 1000
    };
    const Tf1CardFilter unknown_flags = { .flags = 1u << 30 };

    assert(tf1_card_filter_matches(&prior_4347, 100));
    assert(!tf1_card_filter_matches(&prior_4347, 101));
    assert(!tf1_card_filter_matches(&prior_4347, 102));
    assert(!tf1_card_filter_matches(&prior_4347, 103));
    assert(!tf1_card_filter_matches(&prior_4347, 104));
    /* Do not silently tighten old predicate: Level -1 was <= 4. */
    assert(tf1_card_filter_matches(&prior_4347, 105));
    getter_calls = 0;
    assert(tf1_card_filter_matches(&exact_4350, 6315));
    assert(getter_calls == 0); /* Matching an exact ID reads no native props. */
    assert(!tf1_card_filter_matches(&exact_4350, 100));
    assert(getter_calls == 0);
    assert(tf1_card_filter_matches(&compound, 100));
    assert(!tf1_card_filter_matches(&compound, 102));
    assert(!tf1_card_filter_matches(&compound, 104));
    assert(tf1_card_filter_matches(&all, 100));
    assert(!tf1_card_filter_matches(&all, 0));
    assert(!tf1_card_filter_matches(NULL, 100));
    assert(!tf1_card_filter_matches(&inverted_range, 100));
    assert(!tf1_card_filter_matches(&unknown_flags, 100));
    puts("card-filter host test: OK");
    return 0;
}
