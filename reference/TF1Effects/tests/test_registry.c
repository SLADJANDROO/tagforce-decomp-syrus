#include <assert.h>
#include <stdint.h>

#include "constants.h"
#include "tf1_effect.h"
#include "tf1_registry.h"

volatile uint32_t g_tf1_duel_text_addr;

int tf1_host_test_native_list_build(int a,int b,uint32_t c,uint32_t d) { (void)a; (void)b; (void)c; (void)d; return 0; }
int tf1_host_test_native_selector(Tf1EffectContext *a,Tf1EffectContext *b) { (void)a; (void)b; return 0; }
void sceKernelDcacheWritebackInvalidateAll(void) {}
void sceKernelIcacheInvalidateAll(void) {}

int tf1_call_hand_cost_feasibility(
    uintptr_t function_address,
    int player,
    unsigned count,
    int excluded_serial
)
{
    (void)function_address;
    (void)player;
    (void)count;
    (void)excluded_serial;
    return 1;
}

int main(void)
{
    const uint32_t duel_base = 0x08800000u;
    volatile Tf1CardEffectEntry *entry;

    assert(tf1_registry_bind(duel_base) == TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[0] == 7);
    assert(g_tf1_custom_group_count[1] == 0);
    assert(g_tf1_custom_group_count[2] == 0);
    assert(g_tf1_custom_group_count[3] == 0);

    entry = g_tf1_custom_group_table[0];
    assert(entry != 0);

    assert(entry[0].card_id == 4344);
    assert(entry[0].slot0 != 0);
    assert(entry[0].slot1 == 0);
    assert(entry[0].slot2 != 0);
    assert(entry[0].slot3 == 0);
    assert(entry[0].slot4 != 0);

    assert(entry[1].card_id == 4345);
    assert(entry[1].slot0 != 0);
    assert(entry[1].slot1 == 0);
    assert(entry[1].slot2 != 0);
    assert(entry[1].slot3 == 0);
    assert(entry[1].slot4 != 0);

    assert(entry[2].card_id == 4346);
    assert(entry[2].slot0 != 0);
    assert(entry[2].slot1 == 0);
    assert(entry[2].slot2 != 0);
    assert(entry[2].slot3 == 0);
    assert(entry[2].slot4 != 0);

    assert(entry[3].card_id == 4347);
    assert(entry[3].slot0 != 0);
    assert(entry[3].slot1 == 0);
    assert(entry[3].slot2 != 0);
    assert(entry[3].slot3 == 0);
    assert(entry[3].slot4 != 0);

    assert(entry[4].card_id == 4348);
    assert(entry[4].slot0 != 0);
    assert(entry[4].slot1 != 0);
    assert(entry[4].slot2 != 0);
    assert(entry[4].slot3 == 0);
    assert(entry[4].slot4 != 0);

    assert(entry[5].card_id == 4349);
    assert(entry[5].slot0 != 0);
    assert(entry[5].slot1 != 0);
    assert(entry[5].slot2 == 0);
    assert(entry[5].slot3 == 0);
    assert(entry[5].slot4 != 0);

    assert(entry[6].card_id == 4350);
    assert(entry[6].slot0 != 0);
    assert(entry[6].slot1 == 0);
    assert(entry[6].slot2 != 0);
    assert(entry[6].slot3 == 0);
    assert(entry[6].slot4 != 0);

    tf1_registry_clear();
    assert(g_tf1_custom_group_count[0] == 0);
    assert(g_tf1_custom_group_table[0] == 0);
    return 0;
}
