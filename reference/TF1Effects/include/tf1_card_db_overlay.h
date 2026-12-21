#ifndef TF1_CARD_DB_OVERLAY_H
#define TF1_CARD_DB_OVERLAY_H

#include <stdint.h>
#include <stddef.h>
#include "tf1_new_card.h"

/* Exact TF1 EU EBOOT/CardInfo layout, not a general PSP/CardInfo API.
 * Runtime copies live in a bounded PSP kernel block, NOT in newlib malloc heap.
 * No ISO or original game resource is written to disk. */
enum {
    TF1_DB_ROOT_PTR_OFFSET = 0x000E9718,
    TF1_DB_ORIGINAL_RECORDS = 2480,
    TF1_DB_NEW_INTERNAL_ID = 2480,
    TF1_DB_EXTERNAL_ID_BASE = 4000,
    TF1_DB_ID_ENTRIES = 2958,
    /* Italian test fixture only. Production sizes are selected from the
     * verified language-specific CARD_Indx terminal offsets. */
    TF1_DB_NAME_BYTES = 97132,
    TF1_DB_DESC_BYTES = 915728,
    TF1_DB_INDEX_BYTES = 19848,
    TF1_DB_GENRE_BYTES = 14880,
    TF1_DB_SORT_BYTES = 4960,
    TF1_DB_PASSWORD_BYTES = 9920,
    TF1_DB_PROPERTY_BYTES = 19840,
    TF1_DB_INTID_BYTES = 5916
};

/* The original EBOOT reads pointers from a root object, whose pointer is at
 * (modehsys.text_addr + 0xE9718). Each member offset was proved in 0x471A0. */
typedef struct Tf1CardDbRoot {
    uint32_t reserved00;
    uint32_t name;           /* +04: CARD_Name_I.bin */
    uint32_t reserved08;
    uint32_t index;          /* +0C: CARD_Indx_I.bin */
    uint32_t reserved10;
    uint32_t description;    /* +14: CARD_Desc_I.bin */
    uint32_t sort;           /* +18: CARD_Sort_I.bin */
    uint32_t reserved1c;
    uint32_t reserved20;
    uint32_t genre;          /* +24: CARD_Genre.bin */
    uint32_t reserved28;
    uint32_t reserved2c;
    uint32_t property;       /* +30: CARD_Prop.bin */
    uint32_t password;       /* +34: CARD_Pass.bin */
    uint32_t internal_id;    /* +38: CARD_IntID.bin */
} Tf1CardDbRoot;

typedef char Tf1CardDbRoot_size_check[(sizeof(Tf1CardDbRoot) == 0x3c) ? 1 : -1];

/* Host tests supply a synthetic vanilla root. PSP passes the runtime root.
 * Native pointer words are 32-bit and are never dereferenced in host tests. */
typedef struct Tf1DbOriginalTables {
    const uint8_t *name;
    const uint8_t *description;
    const uint8_t *index;
    const uint8_t *sort;
    const uint8_t *genre;
    const uint8_t *property;
    const uint8_t *password;
    const uint8_t *internal_id;
} Tf1DbOriginalTables;

typedef struct Tf1DbOverlay {
    uint8_t *name;
    uint8_t *description;
    uint8_t *index;
    uint8_t *sort;
    uint8_t *genre;
    uint8_t *property;
    uint8_t *password;
    uint8_t *internal_id;
    uint32_t name_size;
    uint32_t description_size;
    uint32_t index_size;
    uint32_t sort_size;
    uint32_t genre_size;
    uint32_t property_size;
    uint32_t password_size;
    uint32_t internal_id_size;
    uint32_t source_name_size;
    uint32_t source_description_size;
    /* PSP: one exact-sized sceKernelAllocPartitionMemory arena. Host: malloc
     * fixtures retain individual ownership. Zero denotes no PSP arena. */
    void *arena_base;
    uint32_t arena_bytes;
    int32_t arena_uid;
} Tf1DbOverlay;

enum {
    TF1_DB_OK = 0,
    TF1_DB_NOT_READY = 1,
    TF1_DB_INVALID = -1,
    TF1_DB_NO_MEMORY = -2,
    TF1_DB_OVERFLOW = -3
};

/* Validates the terminal CARD_Indx offsets against six original TF1 EU EHP
 * language files. Never infer arbitrary buffer lengths from untrusted RAM. */
int tf1_db_original_text_sizes(const uint8_t *index, uint32_t *name_size,
                               uint32_t *description_size);

/* Exact arena bytes required for the eight card tables, 4-byte aligned.
 * Returns 0 when the layout would overflow. */
uint32_t tf1_db_overlay_required_bytes(const Tf1DbOverlay *overlay);

#define TF1_DB_MAX_CUSTOM_RECORDS 24u
int tf1_db_overlay_build_many(Tf1DbOverlay *out, const Tf1DbOriginalTables *vanilla,
                              const Tf1NewCard *const *cards, unsigned count);
int tf1_db_overlay_build(Tf1DbOverlay *out, const Tf1DbOriginalTables *vanilla,
                         const Tf1NewCard *card);
void tf1_db_overlay_free(Tf1DbOverlay *overlay);
/* Bit mask of all eight attached table pointers (1=matching).
 * Independent of platform so the root consistency rule is host-tested. */
uint32_t tf1_db_overlay_attached_mask(const Tf1DbOverlay *overlay,
                                      volatile const Tf1CardDbRoot *root);
int tf1_db_overlay_is_attached(const Tf1DbOverlay *overlay,
                               volatile const Tf1CardDbRoot *root);
/* PSP-only integration: build all copies and publish map LAST. */
#ifndef TF1_HOST_TEST
int tf1_db_overlay_install_many(Tf1DbOverlay *overlay, volatile Tf1CardDbRoot *root,
                                const Tf1NewCard *const *cards, unsigned count);
int tf1_db_overlay_install(Tf1DbOverlay *overlay, volatile Tf1CardDbRoot *root,
                           const Tf1NewCard *card);
int tf1_db_overlay_rebind(const Tf1DbOverlay *overlay,
                          volatile Tf1CardDbRoot *root);
#endif
#endif
