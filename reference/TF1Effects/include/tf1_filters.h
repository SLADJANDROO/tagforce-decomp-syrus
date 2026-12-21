#ifndef TF1_FILTERS_H
#define TF1_FILTERS_H

#include <stdint.h>

/*
 * Declarative filter for cards already present in TF1.
 * Each enabled check is combined with logical AND. A zero flag mask accepts
 * any nonzero Card ID. Unset fields are ignored.
 *
 * These are base Card properties, NOT mutable in-duel statistics.
 * For live targets, keep using the native targetability/legality APIs.
 */
typedef enum Tf1CardFilterFlag {
    TF1_CARD_FILTER_MONSTER       = 1u << 0,
    TF1_CARD_FILTER_ID            = 1u << 1,
    TF1_CARD_FILTER_ATK_MIN       = 1u << 2,
    TF1_CARD_FILTER_ATK_MAX       = 1u << 3,
    TF1_CARD_FILTER_DEF_MIN       = 1u << 4,
    TF1_CARD_FILTER_DEF_MAX       = 1u << 5,
    TF1_CARD_FILTER_LEVEL_MIN     = 1u << 6,
    TF1_CARD_FILTER_LEVEL_MAX     = 1u << 7,
    TF1_CARD_FILTER_ATTRIBUTE     = 1u << 8,
    TF1_CARD_FILTER_KIND          = 1u << 9,
    TF1_CARD_FILTER_ICON          = 1u << 10
} Tf1CardFilterFlag;

#define TF1_CARD_FILTER_ALL_FLAGS ((uint32_t)((1u << 11) - 1u))

typedef struct Tf1CardFilter {
    uint32_t flags;
    uint16_t card_id;
    int attribute;
    int kind;
    int icon;
    int min_atk;
    int max_atk;
    int min_def;
    int max_def;
    int min_level;
    int max_level;
} Tf1CardFilter;

/* Pure predicate; no native hook, selector, allocation or retained state.
 * Fails closed for NULL, invalid ranges, unknown flags and invalid IDs.
 */
int tf1_card_filter_matches(const Tf1CardFilter *filter, uint16_t card_id);

#endif
