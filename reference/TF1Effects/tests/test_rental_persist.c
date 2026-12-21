#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "tf1_custom_card_state.h"
#include "tf1_rental_persist.h"
Tf1CustomCardState g_tf1_custom_card_states[24];
uint32_t g_tf1_custom_card_state_count=2;
extern void tf1_rental_persist_test_restart(void);
static void restart_simulated(void) {
    g_tf1_custom_card_states[0].status=0x00030000;
    g_tf1_custom_card_states[1].status=0x00010000;
    tf1_rental_persist_test_restart();
}
int main(void) {
    FILE *f;
    remove("tf1_test_unlocks.dat");remove("tf1_test_unlocks.bak");remove("tf1_test_unlocks.tmp");
    g_tf1_custom_card_states[0].card_id=6830;
    g_tf1_custom_card_states[1].card_id=6832;
    restart_simulated();
    assert(tf1_rental_persist_restore()==0);
    assert(tf1_rental_persist_flush()==0);
    g_tf1_custom_card_states[0].status |= 1u;
    assert(tf1_rental_persist_flush()==1);
    assert(tf1_rental_persist_flush()==0);
    restart_simulated();
    assert(tf1_rental_persist_restore()==1);
    assert((g_tf1_custom_card_states[0].status & 0x00030001u)==0x00030001u);
    assert(g_tf1_custom_card_states[1].status==0x00010000u);
    assert(tf1_rental_persist_flush()==0);
    g_tf1_custom_card_states[1].status |= 1u;
    assert(tf1_rental_persist_flush()==1);
    /* Corrupt primary; previous primary is a valid backup with 6830. */
    f=fopen("tf1_test_unlocks.dat","wb");assert(f);assert(fwrite("bad",1,3,f)==3);fclose(f);
    restart_simulated();
    assert(tf1_rental_persist_restore()==1);
    assert((g_tf1_custom_card_states[0].status & 1u)==1u);
    assert((g_tf1_custom_card_states[1].status & 1u)==0u);
    assert(tf1_rental_persist_flush()==1); /* Repair from backup. */
    restart_simulated();
    assert(tf1_rental_persist_restore()==1);
    assert((g_tf1_custom_card_states[0].status & 1u)==1u);
    assert((g_tf1_custom_card_states[1].status & 1u)==0u);
    remove("tf1_test_unlocks.dat");remove("tf1_test_unlocks.bak");remove("tf1_test_unlocks.tmp");
    puts("rental unlock persistence and backup recovery: OK");
    return 0;
}
