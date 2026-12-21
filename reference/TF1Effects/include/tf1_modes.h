#ifndef TF1_MODES_H
#define TF1_MODES_H
#include "tf1_api.h"
/* Existing localized native messages; arbitrary authored text is unsupported. */
typedef enum Tf1ModeLabel {
 TF1_MODE_CHANGE_POSITION=0x1BE,
 TF1_MODE_RELEASE_TAKE_CONTROL=0x1BF
} Tf1ModeLabel;
typedef struct Tf1ModeMenu {unsigned count;uint16_t label[4];} Tf1ModeMenu;
/* Call only in cost/activation-choice phase. 0=pending,1=done,-1=invalid.
 * Reserves inline operand[2] and operand[3], following the original native modal protocol.
 * Only programs with <=2 operands/cardrefs and costs not using these cells are
 * supported. Do not combine with unrestricted multi-selection/overflow.
 * Mask bit i enables original option i; no compaction of indices.
 * Choice belongs to this context, not global plugin state. CPU picks first
 * available option; AI-specific strategic policies are outside this adapter. */
int tf1_prepare_mode_choice(Tf1EffectContext *,const Tf1ModeMenu *,unsigned mask);
/* 0-based choice, -1 absent/invalid; valid only for a program reserving cells2/3. */
int tf1_get_chosen_mode(const Tf1EffectContext *,const Tf1ModeMenu *);
/* Resolution-time menu; phase80 emits, return0 pending (caller returns7F),
 * phase7F captures choice, return1 ready. Same operand reservation and CPU
 * policy as activation menu. Consume chosen mode before ending resolution. */
int tf1_resolve_mode_choice(Tf1EffectContext *,const Tf1ModeMenu *,unsigned mask);
/* Resolution-time choose K DISTINCT modes out of N (2..4). Preserves original
 * option indices, disables already chosen modes and yields between prompts.
 * Reserves cells2/3/4; at most2 other operands/CardRefs; immutable menu/mask/K.
 * Result is a bit mask consumed exactly once, not an ordered execution list.
 * Labels are existing native resources; custom authored UI text is not added. */
#include "tf1_resolution_inputs.h"
Tf1Status tf1_resolve_distinct_mode_choices(Tf1EffectContext *,const Tf1ModeMenu *,unsigned enabled,unsigned required,Tf1InputResult *);
#endif
