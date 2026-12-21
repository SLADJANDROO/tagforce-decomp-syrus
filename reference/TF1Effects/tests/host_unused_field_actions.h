#ifndef TF1_HOST_UNUSED_FIELD_ACTIONS_H
#define TF1_HOST_UNUSED_FIELD_ACTIONS_H
#include "tf1_position.h"
#include "tf1_counters.h"
#include "tf1_field_set.h"
/* Legacy fixtures have no engine image; new phased operations fail closed. */
volatile uint32_t g_tf1_duel_text_addr;
#ifndef TF1_HOST_TEST_REAL_FIELD_SET
Tf1Status effect_release_monster_set(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned count,uint32_t *applied) {
    (void)c;(void)t;(void)count;(void)applied;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_SELECTED_FACEUP_SUMMON
Tf1Status effect_special_summon_selected(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone,Tf1SpecialSummonAuthorization authorization) {
    (void)c;(void)index;(void)zone;(void)authorization;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_SELECTED_SUMMON
Tf1Status effect_special_summon_selected_facedown(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone) {
    (void)c;(void)index;(void)zone;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_REAL_EXTENDED_MASS
Tf1Status effect_return_all_spells_traps_to_hand(Tf1EffectContext *c) {
    (void)c;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_destroy_all_spells_traps(Tf1EffectContext *c) {
    (void)c;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_SELECTED_REVEAL
Tf1Status effect_reveal_selected_off_field(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone) {
    (void)c;(void)index;(void)zone;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_SELECTED_SET
Tf1Status effect_set_selected_spell_trap(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone) {
    (void)c;(void)index;(void)zone;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_DECK_SET
Tf1Status effect_set_selected_deck_spell(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_DECK_BANISH
Tf1Status effect_banish_selected_deck_facedown(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_NATIVE_PROCEDURE
int tf1_host_native_phased_resolve(uint32_t offset,Tf1EffectContext *c,Tf1EffectContext *previous) {
    (void)offset;(void)c;(void)previous;return 0;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_OFFFIELD_KIND
#ifndef TF1_HOST_CHAIN_CARD_CATEGORIES
int condition_card_is_monster(uint16_t id) {(void)id;return 0;}
int condition_card_is_spell(uint16_t id) {(void)id;return 0;}
int condition_card_is_trap(uint16_t id) {(void)id;return 0;}
#endif
int condition_card_is_nonfield_spell(uint16_t id) {(void)id;return 0;}
int condition_card_is_field_spell(uint16_t id) {(void)id;return 0;}
#endif
#ifndef TF1_HOST_TEST_COUNTED_FIELD_ACTIONS
/* Legacy host fixtures exercise other operations. These mocks fail closed if
 * a newly added field action is reached unexpectedly. New action tests supply
 * their own counted implementations instead of including this file. */
Tf1Status effect_banish(Tf1EffectContext *c,Tf1Target t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_send_to_graveyard(Tf1EffectContext *c,Tf1Target t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_return_to_deck_top(Tf1EffectContext *c,Tf1Target t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_return_to_deck_bottom(Tf1EffectContext *c,Tf1Target t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_DAMAGE
Tf1Status effect_deal_damage(Tf1EffectContext *c,int player,unsigned amount) {
    (void)c;(void)player;(void)amount;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_POSITION_COUNTERS
Tf1Status effect_set_monster_facedown(Tf1EffectContext *c,const Tf1FieldIdentity *t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_reveal_monster(Tf1EffectContext *c,const Tf1FieldIdentity *t) {
    (void)c;(void)t;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *c,const Tf1FieldIdentity *t,int attack) {
    (void)c;(void)t;(void)attack;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_change_native_counters(Tf1EffectContext *c,const Tf1FieldIdentity *t,int delta) {
    (void)c;(void)t;(void)delta;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_HAND_ACTIONS
Tf1Status effect_discard_random_hand_card(Tf1EffectContext *c,int player) {
    (void)c;(void)player;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_exchange_decks_and_graveyards(Tf1EffectContext *c) {
    (void)c;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_COUNTED_DECK_ACTIONS
Tf1Status effect_mill_top_deck(Tf1EffectContext *c,int player,unsigned count) {
    (void)c;(void)player;(void)count;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#ifndef TF1_HOST_TEST_REAL_FIELD_SET
Tf1Status effect_shuffle_deck_for_player(int player) {
    (void)player;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#endif
#ifndef TF1_HOST_TEST_COUNTED_OFFFIELD_SELECTION
int condition_has_off_field_candidates(const Tf1EffectContext *c,unsigned count) {
    (void)c;(void)count;return 0;
}
int select_off_field_cards(Tf1EffectContext *c,Tf1EffectContext *previous) {
    (void)c;(void)previous;return -1;
}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone,Tf1OffFieldCard *out) {
    (void)c;(void)index;(void)zone;(void)out;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_move_selected_to_hand(Tf1EffectContext *c,unsigned index,Tf1OffFieldZone zone) {
    (void)c;(void)index;(void)zone;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_banish_selected_hand_facedown(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#ifndef TF1_HOST_TEST_REAL_SELECTED_SHUFFLE
Tf1Status effect_shuffle_selected_banished_into_deck(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_shuffle_selected_hand_into_deck(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
Tf1Status effect_shuffle_selected_graveyard_into_deck(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_REAL_SELECTED_GY_BANISH
Tf1Status effect_banish_selected_graveyard(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#ifndef TF1_HOST_TEST_REAL_SELECTED_DISCARD
Tf1Status effect_discard_selected_hand(Tf1EffectContext *c,unsigned index) {
    (void)c;(void)index;return TF1_STATUS_TARGET_UNAVAILABLE;
}
#endif
#endif
#endif
