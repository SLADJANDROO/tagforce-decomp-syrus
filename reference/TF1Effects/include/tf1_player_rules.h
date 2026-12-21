#ifndef TF1_PLAYER_RULES_H
#define TF1_PLAYER_RULES_H
#include "tf1_api.h"
/* Precise native policies, not arbitrary player flag access. OK means queued.
 * Waboku protects this player's monsters from battle destruction and prevents
 * this player's battle damage for the current turn. No effect protection.
 * Meteor Rain grants this player's monsters piercing for the current turn.
 * Time Seal skips this player's NEXT normal Draw Phase draw, then clears.
 * Reapplying Time Seal is a boolean flag, not a queue of skipped phases. */
Tf1Status effect_protect_player_in_battle_until_end_turn(Tf1EffectContext *,int player);
Tf1Status effect_grant_player_piercing_until_end_turn(Tf1EffectContext *,int player);
Tf1Status effect_skip_next_normal_draw(Tf1EffectContext *,int player);
#endif
