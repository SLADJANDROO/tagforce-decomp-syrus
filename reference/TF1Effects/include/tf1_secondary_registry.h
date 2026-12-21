#ifndef TF1_SECONDARY_REGISTRY_H
#define TF1_SECONDARY_REGISTRY_H
#include <stdint.h>
#include <stddef.h>

/* Backend-private policy surface. This context is not EffectContext: keep it
 * opaque until field meanings are recovered. Original ABI is (context, arg).
 * No callback slot or offset is required in card authoring code.
 */
typedef struct Tf1SecondaryContext Tf1SecondaryContext;
typedef int (*Tf1SecondaryPolicy)(Tf1SecondaryContext *, int);
/* Read-only source identity recovered from the two original scanner helpers.
 * Location 0..10 is a field position; 11 is the Hand source sentinel.
 * This is a policy candidate, not an admitted activation/chain context.
 */
typedef struct Tf1SecondarySource {
    uint16_t card_id;
    uint16_t serial;
    unsigned player;
    unsigned location;
} Tf1SecondarySource;
int tf1_secondary_get_source(const Tf1SecondaryContext *context,
    Tf1SecondarySource *source);
enum {
    TF1_SECONDARY_OK = 0,
    TF1_SECONDARY_ERROR_ARGUMENT = -1,
    TF1_SECONDARY_ERROR_IMAGE = -2,
    TF1_SECONDARY_ERROR_PLAN = -3,
    TF1_SECONDARY_ERROR_STATE = -4
};
typedef struct Tf1SecondaryOverride {
    uint16_t card_id;
    uint8_t group;
    uint16_t alternative; /* ordinal among rows of this card in this group */
    Tf1SecondaryPolicy policy; /* NULL suppresses only this alternative */
} Tf1SecondaryOverride;

/* Caller supplies the entire mapped image span, not only executable text.
 * All 941 original rows are verified before any override is installed.
 * Non-overridden rows and original ordered alternatives remain unchanged.
 * This manager is not installed by the current bootstrap: LIVE PENDING.
 */
int tf1_secondary_apply(uint32_t base, uint32_t image_size,
    const Tf1SecondaryOverride *plan, size_t count);
int tf1_secondary_restore(void);
void tf1_secondary_forget(void); /* only after native module unload */
int tf1_secondary_disabled(Tf1SecondaryContext *context, int argument);
#endif
