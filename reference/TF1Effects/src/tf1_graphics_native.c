#include "tf1_graphics_native.h"
#include <string.h>

static uint16_t le16(const uint8_t *p)
{
    return (uint16_t)((uint16_t)p[0] | ((uint16_t)p[1] << 8));
}
static uint32_t le32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}
static int add_ok(uint32_t a, uint32_t b, uint32_t cap)
{
    return a <= cap && b <= cap-a;
}

/* Validate canonical, one-frame GIM layout used for native card art.
 * Do not interpret arbitrary file data as an in-memory native texture. */
static int gim_image(const uint8_t *file, uint32_t size, Tf1GimImage *out,
                     int truncated_high)
{
    uint32_t img_header, start, end;
    uint16_t type, fmt, width, height, order;
    uint32_t expected;
    static const char magic[] = "MIG.00.1PSP";
    if (!file || !out || size < 0x80u || size > TF1_EXTERNAL_GIM_CAP ||
        memcmp(file,magic,11) != 0) return TF1_GRAPHIC_CORRUPT;
    if (le16(file+0x10) != 2u || le16(file+0x20) != 3u ||
        le16(file+0x30) != 4u ||
        le32(file+0x18) != 16u || le32(file+0x28) != 16u ||
        le32(file+0x1c) != 16u || le32(file+0x2c) != 16u ||
        le32(file+0x3c) != 16u || le32(file+0x34) < 0x50u)
        return TF1_GRAPHIC_CORRUPT;
    img_header = 0x40u;
    if (le16(file+img_header) != 0x30u) return TF1_GRAPHIC_CORRUPT;
    type=le16(file+img_header+4u);
    order=le16(file+img_header+6u);
    width=le16(file+img_header+8u);
    height=le16(file+img_header+10u);
    fmt=type;
    if (fmt != 8u || order != 0u || !width || !height ||
        (width & 3u) || (height & 3u)) return TF1_GRAPHIC_CORRUPT;
    expected = ((uint32_t)width * height) / 2u;
    start=le32(file+img_header+0x1cu);
    end=le32(file+img_header+0x20u);
    if (start < 0x30u || !add_ok(img_header,start,size) ||
        end < start || end - start != expected ||
        !add_ok(img_header,start,UINT32_MAX) ||
        (uint32_t)(img_header+start) + expected != img_header+end)
        return TF1_GRAPHIC_CORRUPT;
    out->format=fmt;out->order=order;out->width=width;
    out->height=height;out->pixel_offset=img_header+start;
    out->pixel_bytes=expected;out->declared_end=img_header+end;
    if (out->declared_end > size &&
        !(truncated_high && width == 128u && height == 64u &&
          out->pixel_offset == 0x80u && size == TF1_NATIVE_CARDH_BYTES &&
          out->declared_end == 0x1080u)) return TF1_GRAPHIC_CORRUPT;
    return TF1_GRAPHIC_OK;
}

int tf1_gim_image(const uint8_t *file, uint32_t size, Tf1GimImage *out)
{
    return gim_image(file,size,out,0);
}

int tf1_graphic_native_cardh(const uint8_t *file, uint32_t size,
                             uint8_t out[TF1_NATIVE_CARDH_BYTES])
{
    Tf1GimImage img;
    if (!out || gim_image(file,size,&img,1) != TF1_GRAPHIC_OK ||
        img.width != 128u || img.height != 64u || img.pixel_offset != 0x80u ||
        size < TF1_NATIVE_CARDH_BYTES ||
        img.declared_end != 0x1080u) return TF1_GRAPHIC_CORRUPT;
    /* The original 4 KiB archive slot cuts off 128 final GIM bytes. */
    memcpy(out,file,TF1_NATIVE_CARDH_BYTES);
    return TF1_GRAPHIC_OK;
}

int tf1_graphic_native_cardm(const uint8_t *file, uint32_t size,
                             uint8_t out[TF1_NATIVE_CARDM_BYTES])
{
    Tf1GimImage img;
    if (!out || tf1_gim_image(file,size,&img) != TF1_GRAPHIC_OK ||
        img.width != 64u || img.height != 64u ||
        img.pixel_bytes != TF1_NATIVE_CARDM_BYTES) return TF1_GRAPHIC_CORRUPT;
    memcpy(out,file+img.pixel_offset,TF1_NATIVE_CARDM_BYTES);
    return TF1_GRAPHIC_OK;
}

/* Thumbnail is an independent DXT1 GIM, using the same canonical PSP
 * single-frame layout and compression type as the working cardh/cardm art.
 * Source art is 22x30; the converter pads it to a native 32x32 surface.
 * No live atlas copies or shared texture buffers are modified here. */
int tf1_graphic_validate_thumbnail(const uint8_t *file, uint32_t size)
{
    Tf1GimImage img;
    if (size != TF1_THUMB_NATIVE_GIM_LEN ||
        tf1_gim_image(file,size,&img) != TF1_GRAPHIC_OK ||
        img.format != 8u || img.order != 0u ||
        img.width != 32u || img.height != 32u ||
        img.pixel_offset != 0x80u || img.pixel_bytes != 512u ||
        img.declared_end != TF1_THUMB_NATIVE_GIM_LEN)
        return TF1_GRAPHIC_CORRUPT;
    return TF1_GRAPHIC_OK;
}

int tf1_graphic_thumbnail_native(const uint8_t *source, uint32_t size,
                                 uint8_t out[TF1_THUMB_NATIVE_GIM_LEN])
{
    if (!out || tf1_graphic_validate_thumbnail(source,size)!=TF1_GRAPHIC_OK)
        return TF1_GRAPHIC_CORRUPT;
    memcpy(out,source,TF1_THUMB_NATIVE_GIM_LEN);
    return TF1_GRAPHIC_OK;
}
