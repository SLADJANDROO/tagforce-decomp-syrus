#ifndef TF1_ARCHETYPES_H
#define TF1_ARCHETYPES_H
#include <stdint.h>

/* The public TOML interface uses canonical names. Native IDs 1..25
 * remain private bridge selectors, custom keys are deterministic 64-bit hashes. */
#define TF1_ARCHETYPE_ELEMENTAL_HERO 9u
#define TF1_ARCHETYPE_CUSTOM_BIT UINT64_C(0x8000000000000000)

typedef struct Tf1NativeArchetype {
    uint16_t id;
    const char *name;
    const char *slug;
    uint32_t eboot_offset;
    uint32_t nid;
    uint32_t prx_stub_offset;
} Tf1NativeArchetype;

/* 0 when id is outside the valid namespace; every TOML item is checked. */
/* ASCII canonical [a-z][a-z0-9_]*, <=63 bytes. Returns native ID as
 * key for native names, else a domain-separated 64-bit custom hash. */
int tf1_archetypes_resolve(const char *name, uint64_t *key);
const Tf1NativeArchetype *tf1_archetypes_native(uint16_t archetype_id);
/* Dynamic custom cards only; absent `archetypes` and [] always return false. */
int tf1_archetypes_has(uint16_t card_id, uint64_t archetype_key);
unsigned tf1_archetypes_custom_candidates(uint64_t archetype_key, uint16_t *out, unsigned capacity);
unsigned tf1_archetypes_native_member_count(uint16_t archetype_id);

/* Unified query: native original (when linked) OR additive custom membership.
 * Without a linked native module, only the custom registry can answer. */
int tf1_archetypes_matches(uint32_t card_id, uint64_t archetype_key);
#ifdef TF1_NATIVE_ARCHETYPES
/* Shared import-stub bridge for all 25 classifiers (on-demand per family).
 * 0 success; negative: guard rejection, no persistent writes. */
int tf1_archetypes_bridge_install(uint32_t duel_base, uint32_t image_size);
unsigned tf1_archetypes_bridge_installed(void);
void tf1_archetypes_bridge_forget(void);
#endif
#endif
