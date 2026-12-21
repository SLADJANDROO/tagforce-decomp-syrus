#ifndef TF1_GRAPHICS_H
#define TF1_GRAPHICS_H

#include <stddef.h>
#include <stdint.h>

/* Card art supplied separately from TF1Effects.prx on ms0:.
 * No rendering or PSP memory allocation happens in this module.
 */
enum Tf1GraphicKind {
    TF1_GRAPHIC_HIGH = 0,
    TF1_GRAPHIC_MEDIUM = 1,
    TF1_GRAPHIC_THUMB = 2
};

enum Tf1GraphicResult {
    TF1_GRAPHIC_OK = 0,
    TF1_GRAPHIC_ARGUMENT = -1,
    TF1_GRAPHIC_NOT_FOUND = -2,
    TF1_GRAPHIC_TOO_LARGE = -3,
    TF1_GRAPHIC_CORRUPT = -4
};

typedef int (*Tf1GraphicRead)(void *userdata, const char *path,
                              uint8_t *dst, uint32_t capacity,
                              uint32_t *written);

/* Caller specifies a complete, trusted directory such as
 * ms0:/PSP/PLUGINS/TF1Effects/cards (not a cwd-relative path).
 */
int tf1_graphic_path(char *dst, size_t capacity, const char *cards_root,
                     uint16_t card_id, int kind);

/* The caller owns storage. For the PSP, allocate it through a bounded kernel
 * partition arena, not newlib malloc(). Never call this from a per-frame hook.
 */
int tf1_graphic_read(Tf1GraphicRead read_cb, void *userdata,
                     const char *cards_root, uint16_t card_id, int kind,
                     uint8_t *storage, uint32_t storage_cap,
                     uint32_t *loaded_size);

/* PSP adapter, built only with EXTERNAL_GIM_IO=1. Reader owns no buffers. */
int tf1_graphic_psp_read(void *userdata, const char *path,
                         uint8_t *dst, uint32_t capacity,
                         uint32_t *written);

/* CIP/CPM native archive index: staged donor alias for artwork only.
 * source/target are EXTERNAL card IDs; identity and CardInfo are unchanged.
 * The pure function works on an archive header/index COPY. It must not be
 * applied to a game's runtime buffer until its provenance and mutability
 * have been verified. No runtime archive hook is installed here.
 */
int tf1_cip_donor_alias(uint8_t *archive_index, size_t buffer_size,
                        uint16_t target, uint16_t donor);

#endif
