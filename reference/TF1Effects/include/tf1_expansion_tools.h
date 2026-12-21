#ifndef TF1_EXPANSION_TOOLS_H
#define TF1_EXPANSION_TOOLS_H
#include "tf1_resolution_inputs.h"
#include "tf1_relations.h"
/* Exact native policies, not arbitrary permanent rule setters. */
Tf1Status effect_forbid_named_spell_for_duel(Tf1EffectContext *,int player,uint16_t card_id);
Tf1Status effect_set_hand_limit_seven_for_duel(Tf1EffectContext *,int player);
/* Owner's Seal6231 class5 on each revalidated Monster. Native immunity,
 * ownership, control-priority and later overrides are retained. */
Tf1Status effect_return_all_monsters_to_owners(Tf1EffectContext *);
/* Dark Scorpion Combination5795 class2: direct attack and native fixed400
 * battle damage policy. Applies to own live face-up Monster, current turn. */
Tf1Status effect_grant_direct_attack_400_until_end_turn(Tf1EffectContext *,const Tf1FieldIdentity *);
/* Resolution input80 ->7F, native card-name UI policy5789. Consume result
 * immediately; standalone, no nested input and no arbitrary authored text. */
Tf1Status tf1_resolve_declare_card_name(Tf1EffectContext *,Tf1InputResult *);
/* Standalone procedures; propagate result unchanged. Reserves operand4;
 * recruit/set helpers at most4 other operands/CardRefs. */
int tf1_resolve_declare_and_search(Tf1EffectContext *);
int tf1_resolve_set_deck_spell(Tf1EffectContext *,unsigned operand);
/* Three original Ojama IDs5744/5745/5746 to opponent face-up Defense,
 * original creator policy5738. Reserves operands3/4, no operands/CardRefs.
 * Does not claim arbitrary Token construction or atomic all-or-none rollback. */
int condition_can_summon_ojama_trio(Tf1EffectContext *);
int tf1_resolve_summon_ojama_trio(Tf1EffectContext *);
#endif
