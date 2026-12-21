#ifndef TF1_DYNAMIC_CARDS_H
#define TF1_DYNAMIC_CARDS_H
#include "tf1_new_card.h"

/* Bounded, owned memory. Valid cards remain immutable after scan. */
#define TF1_DYNAMIC_MAX_CARDS 24u
#define TF1_DYNAMIC_MAX_TEXT 2048u
#define TF1_DYNAMIC_MAX_RECIPES 8u
#define TF1_DYNAMIC_MAX_ARCHETYPES 8u
#define TF1_DYNAMIC_MAX_TOML 8192u

typedef struct Tf1DynamicEntry {
    Tf1NewCard card;
    char name[128];
    char description[TF1_DYNAMIC_MAX_TEXT];
    Tf1FusionRecipe fusion[TF1_DYNAMIC_MAX_RECIPES];
    Tf1RitualRecipe ritual[TF1_DYNAMIC_MAX_RECIPES];
    uint64_t archetypes[TF1_DYNAMIC_MAX_ARCHETYPES];
    char archetype_names[TF1_DYNAMIC_MAX_ARCHETYPES][64];
} Tf1DynamicEntry;

/* Deliberately strict supported TOML 1.0 subset: strings, ints, arrays,
 * tables and arrays-of-tables as documented in MILESTONE5A1.md. Unsupported
 * TOML constructs fail closed rather than silently misparse. */
int tf1_dynamic_parse(Tf1DynamicEntry *out, const char *toml,
                      unsigned folder_id, unsigned *error_line);
const Tf1NewCard *tf1_dynamic_find(uint16_t id);
unsigned tf1_dynamic_count(void);
const Tf1NewCard *tf1_dynamic_at(unsigned index);
int tf1_dynamic_add_text(const char *toml, unsigned folder_id, unsigned *error_line);
/* Bounded diagnostic ledger; missing card.toml is normal for Lua-only
 * overrides and is deliberately not reported as an error. */
typedef struct Tf1DynamicScanError {
    unsigned card_id;
    int status;        /* parser/add error or -6 for an unreadable/oversize file */
    unsigned line;     /* 0 when unknown */
} Tf1DynamicScanError;
unsigned tf1_dynamic_scan_error_count(void);
const Tf1DynamicScanError *tf1_dynamic_scan_error_at(unsigned index);
int tf1_dynamic_scan_once(void);
void tf1_dynamic_reset(void); /* only before publishing database */
#endif
