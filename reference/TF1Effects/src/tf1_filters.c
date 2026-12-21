#include "tf1_filters.h"
#include "tf1_api.h"

static int outside_range(
    int value, uint32_t flags, uint32_t min_flag, uint32_t max_flag,
    int minimum, int maximum
)
{
    return ((flags & min_flag) && value < minimum)
        || ((flags & max_flag) && value > maximum);
}

static int invalid_range(
    const Tf1CardFilter *filter,
    uint32_t min_flag, uint32_t max_flag,
    int minimum, int maximum
)
{
    return (filter->flags & min_flag)
        && (filter->flags & max_flag)
        && minimum > maximum;
}

int tf1_card_filter_matches(const Tf1CardFilter *filter, uint16_t card_id)
{
    uint32_t f;
    int value;

    if (filter == 0 || card_id == 0) return 0;
    f = filter->flags;
    if (f & ~TF1_CARD_FILTER_ALL_FLAGS) return 0;

    if (invalid_range(filter, TF1_CARD_FILTER_ATK_MIN,
            TF1_CARD_FILTER_ATK_MAX, filter->min_atk, filter->max_atk)
        || invalid_range(filter, TF1_CARD_FILTER_DEF_MIN,
            TF1_CARD_FILTER_DEF_MAX, filter->min_def, filter->max_def)
        || invalid_range(filter, TF1_CARD_FILTER_LEVEL_MIN,
            TF1_CARD_FILTER_LEVEL_MAX, filter->min_level, filter->max_level)) {
        return 0;
    }

    if ((f & TF1_CARD_FILTER_ID) && card_id != filter->card_id) return 0;
    if ((f & TF1_CARD_FILTER_MONSTER)
        && !condition_card_is_monster(card_id)) return 0;

    if (f & (TF1_CARD_FILTER_ATK_MIN | TF1_CARD_FILTER_ATK_MAX)) {
        value = get_card_base_atk(card_id);
        if (outside_range(value, f,
            TF1_CARD_FILTER_ATK_MIN, TF1_CARD_FILTER_ATK_MAX,
            filter->min_atk, filter->max_atk)) return 0;
    }
    if (f & (TF1_CARD_FILTER_DEF_MIN | TF1_CARD_FILTER_DEF_MAX)) {
        value = get_card_base_def(card_id);
        if (outside_range(value, f,
            TF1_CARD_FILTER_DEF_MIN, TF1_CARD_FILTER_DEF_MAX,
            filter->min_def, filter->max_def)) return 0;
    }
    if (f & (TF1_CARD_FILTER_LEVEL_MIN | TF1_CARD_FILTER_LEVEL_MAX)) {
        value = get_card_base_level(card_id);
        if (outside_range(value, f,
            TF1_CARD_FILTER_LEVEL_MIN, TF1_CARD_FILTER_LEVEL_MAX,
            filter->min_level, filter->max_level)) return 0;
    }
    if ((f & TF1_CARD_FILTER_ATTRIBUTE)
        && get_card_base_attribute(card_id) != filter->attribute) return 0;
    if ((f & TF1_CARD_FILTER_KIND)
        && get_card_kind(card_id) != filter->kind) return 0;
    if ((f & TF1_CARD_FILTER_ICON)
        && get_card_icon(card_id) != filter->icon) return 0;
    return 1;
}
