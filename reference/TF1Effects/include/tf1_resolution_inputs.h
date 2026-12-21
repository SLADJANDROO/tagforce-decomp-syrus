#ifndef TF1_RESOLUTION_INPUTS_H
#define TF1_RESOLUTION_INPUTS_H
#include "tf1_api.h"
/* Standalone resolution inputs: call at native phase80, propagate the
 * returned next_phase while pending; consume result immediately when ready.
 * Never nest two requests or retain the shared result across a yield.
 * No context operands are consumed. Numeric declaration is Level1..12
 * (Reasoning policy), not an arbitrary integer/string UI. */
typedef enum Tf1ResolutionInput {TF1_INPUT_COIN,TF1_INPUT_DIE,TF1_INPUT_LEVEL} Tf1ResolutionInput;
typedef struct Tf1InputResult {int ready;unsigned next_phase;unsigned value;} Tf1InputResult;
Tf1Status tf1_resolve_native_input(Tf1EffectContext *,Tf1ResolutionInput,int player,Tf1InputResult *);
/* Coin value: 0=wrong guess,1=correct guess. Human chooses heads/tails;
 * CPU uses native random guess. Die1..6; human Level1..12, CPU4..7. */
Tf1Status effect_discard_random_hand_card(Tf1EffectContext *,int player);
/* Original Exchange of Spirit operation for BOTH players; includes its
 * native token/special-card handling. No LP cost/GY threshold is imposed.
 * Requires a nonempty Graveyard for each player to avoid an empty new Deck. */
Tf1Status effect_exchange_decks_and_graveyards(Tf1EffectContext *);
#endif
