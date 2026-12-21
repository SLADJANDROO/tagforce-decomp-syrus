#ifndef TF1_OWNERSHIP_GUARD_H
#define TF1_OWNERSHIP_GUARD_H
/* Original EU modehsys ELF: 0x39e3c -> inventory pointer for a Card ID.
 * Its unchecked offset for internal ID 2480 falls beyond the 2480 vanilla
 * ownership records. Route only new external ID 4661 to a four-byte plugin-owned
 * state record; vanilla ownership/save records remain unchanged. Never change original cards. */
#define TF1_OWNERSHIP_LOOKUP_OFFSET 0x00039E3Cu
#define TF1_OWNERSHIP_LOOKUP_CONTINUE 0x00039E44u
#define TF1_OWNERSHIP_LOOKUP_WORD0 0x27BDFFF0u
#define TF1_OWNERSHIP_LOOKUP_WORD1 0xAFBF000Cu
#define TF1_OWNERSHIP_CUSTOM_ID 4661
#endif
