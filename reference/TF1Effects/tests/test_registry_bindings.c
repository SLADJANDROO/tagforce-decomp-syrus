#include <assert.h>
#include "tf1_effect.h"
#include "tf1_registry.h"
static Tf1Effect effects[2] = {
    {.group = 0, .resolve = TF1_DUEL_CALLBACK(0x100u)},
    {.group = 2, .resolve = TF1_DUEL_CALLBACK(0x200u)}
};
const Tf1Card tf1_card_7000 = {7000, 2, 0, "binding fixture", effects, NULL};
static void assert_empty(void)
{
    unsigned group;
    for (group = 0; group < 4; ++group) {
        assert(g_tf1_custom_group_count[group] == 0);
        assert(g_tf1_custom_group_table[group] == NULL);
    }
}
int main(void)
{
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[0] == 1 && g_tf1_custom_group_count[2] == 1);
    assert(g_tf1_custom_group_table[0][0].slot0 == 0x09000100u);
    assert(g_tf1_custom_group_table[2][0].slot0 == 0x09000200u);
    assert(g_tf1_custom_group_count[1] == 0 && g_tf1_custom_group_count[3] == 0);
    /* A later invalid effect must not publish the earlier valid group. */
    effects[1].resolve.target.duel_offset = 0x203u;
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_ERROR_BINDING); assert_empty();
    effects[1].resolve.target.duel_offset = 0x200u;
    assert(tf1_registry_bind(0xFFFFFF00u) == TF1_REGISTRY_ERROR_BINDING); assert_empty();
    assert(tf1_registry_bind(0) == TF1_REGISTRY_ERROR_BINDING); assert_empty();
    assert(tf1_registry_bind(0x09000001u) == TF1_REGISTRY_ERROR_BINDING); assert_empty();
    effects[1].group = 0;
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_ERROR_DUPLICATE); assert_empty();
    effects[1].group = 2;
    assert(tf1_registry_bind(0x09000000u) == TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[0] == 1 && g_tf1_custom_group_count[2] == 1);
    tf1_registry_clear(); assert_empty();
    return 0;
}
