#ifndef TF1_HAND_H
#define TF1_HAND_H
#include "tf1_api.h"
/* Re-resolve the selected physical Hand operand immediately before native
 * C3B18 dispatch. OK means dispatched, not completed. No discard-event claim. */
Tf1Status effect_send_selected_hand_to_graveyard(Tf1EffectContext *,unsigned index);
#endif
