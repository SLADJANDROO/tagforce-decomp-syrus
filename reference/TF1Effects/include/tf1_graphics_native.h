#ifndef TF1_GRAPHICS_NATIVE_H
#define TF1_GRAPHICS_NATIVE_H
#include <stddef.h>
#include <stdint.h>
#include "tf1_graphics.h"

/* EU Tag Force 1 native card picture slots. These are NOT three GIM files:
 * cardh: 4096-byte truncated 128x64 DXT1 GIM, cardm: 2048-byte raw DXT1.
 * The native thumbnail atlas is separate and needs its own renderer hook.
 */
#define TF1_NATIVE_CARDH_BYTES 4096u
#define TF1_NATIVE_CARDM_BYTES 2048u
#define TF1_EXTERNAL_GIM_CAP 16384u
#define TF1_THUMB_NATIVE_GIM_LEN (0x80u + 32u*32u/2u)
#define TF1_THUMBNAIL_WIDTH 22u
#define TF1_THUMBNAIL_HEIGHT 30u

typedef struct Tf1GimImage {
    uint16_t format, order, width, height;
    uint32_t pixel_offset, pixel_bytes;
    uint32_t declared_end;
} Tf1GimImage;

/* Bounds checked, single-frame PSP GIM. A truncated cardh payload is accepted
 * ONLY by tf1_graphic_native_cardh(), never as a generic complete GIM. */
int tf1_gim_image(const uint8_t *file, uint32_t size, Tf1GimImage *out);
int tf1_graphic_native_cardh(const uint8_t *file, uint32_t size,
                             uint8_t out[TF1_NATIVE_CARDH_BYTES]);
int tf1_graphic_native_cardm(const uint8_t *file, uint32_t size,
                             uint8_t out[TF1_NATIVE_CARDM_BYTES]);

/* Independent 32x32 DXT1 GIM with 22x30 painted content; no atlas. */
int tf1_graphic_validate_thumbnail(const uint8_t *file, uint32_t size);

/* Copy a validated single-frame DXT1 GIM to a native texture buffer.
 * Frame is 32x32; the image occupies its 22x30 top-left region. */
int tf1_graphic_thumbnail_native(const uint8_t *source, uint32_t size,
                                 uint8_t out[TF1_THUMB_NATIVE_GIM_LEN]);
#endif
