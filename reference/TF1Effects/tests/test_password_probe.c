#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "tf1_password_probe.h"
#include "tf1_new_card.h"
int main(void)
{
    uint32_t jump = 0;
    const uint32_t ok[] = {TF1_PASSWORD_ORIGINAL_0, TF1_PASSWORD_ORIGINAL_1};
    const uint32_t bad[] = {TF1_PASSWORD_ORIGINAL_0, 0};
    const Tf1NewCard *card;
    assert(tf1_new_cards_validate_all() == TF1_NEW_CARD_OK);
#ifdef TF1_TEST_REAL_CARD
    card = tf1_new_card_find_password(22222222u);
    assert(tf1_new_card_find_password(12345678u) == NULL);
#else
    card = tf1_new_card_find_password(12345678u);
    assert(tf1_new_card_find_password(22222222u) == NULL); /* fixture */
#endif
    assert(card && card->card_id == 4661);
    assert(tf1_new_card_find_password(0) == NULL);
    assert(tf1_new_card_find_password(100000000u) == NULL);
    assert(tf1_password_probe_plan(ok, 0x08800000u, 0x08e00000u, &jump) == 0);
    assert(jump == (0x08000000u | ((0x08e00000u >> 2) & 0x03ffffffu)));
    assert(tf1_password_probe_plan(bad, 0x08800000u, 0x08e00000u, &jump) == -2);
    assert(tf1_password_probe_plan(ok, 0x08800000u, 0x18000000u, &jump) == -3);
#if defined(TF1_PASSWORD_DONOR_TEST)
    assert(tf1_password_probe_route(card->properties.password) == 4348);
#else
    assert(tf1_password_probe_route(card->properties.password) == -1);
#endif
    assert(tf1_password_probe_route(99999999u) == -1);
    puts("EBOOT password hook, registry, donor probe and fallback: OK");
    return 0;
}
