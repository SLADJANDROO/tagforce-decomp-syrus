#ifndef TF1_EXTENDED_TOOLS_H
#define TF1_EXTENDED_TOOLS_H
#include "tf1_relations.h"
/* Exact native policies; OK means queued. Not arbitrary flag/record access. */
Tf1Status effect_reduce_hand_monster_levels_until_end_turn(Tf1EffectContext *,int player);
Tf1Status effect_prevent_attack_declarations_until_end_turn(Tf1EffectContext *,int player);
Tf1Status effect_skip_battle_phase_this_turn(Tf1EffectContext *,int player);
/* Cold Wave5127, native lifetime class17; global Spell/Trap activation and
 * Set lock, including controller. Native expiry is retained, not class1. */
Tf1Status effect_apply_cold_wave_lock(Tf1EffectContext *);
/* One native field-mask operation, both players' Spell/Trap/Field zones;
 * excludes the resolving source itself. Native gates/replacements apply.
 * No per-card success count or general simultaneity transaction promised. */
Tf1Status effect_return_all_spells_traps_to_hand(Tf1EffectContext *);
Tf1Status effect_destroy_all_spells_traps(Tf1EffectContext *);
/* Homunculus UI/command policy6203 applied to the physical field source.
 * Propagate return; phase80 requests,7F consumes. Source must remain face-up.
 * Attribute change lasts while the native class3 record remains applicable;
 * this is not an End Turn change and does not replace the source card name. */
int tf1_resolve_choose_source_attribute(Tf1EffectContext *);
/* Generic native optional effect confirmation, without recruiter own-field
 * capacity test. Author must check actual destination/candidates separately. */
int tf1_prepare_optional_activation(Tf1EffectContext *,Tf1EffectContext *);
/* Own Deck -> opponent face-up Defense, then shuffle source Deck after yield.
 * Reserves operand[4], at most4 other operands/CardRefs. */
int tf1_resolve_opponent_deck_recruit(Tf1EffectContext *,unsigned operand);
/* Selected own Deck card -> face-down banish, yield, shuffle source Deck.
 * Reserves operand[4], at most4 other operands/CardRefs. */
int tf1_resolve_hidden_deck_banish(Tf1EffectContext *,unsigned operand);
#endif
