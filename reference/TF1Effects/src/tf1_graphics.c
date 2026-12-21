#include "tf1_graphics.h"
#ifdef TF1_VANILLA_HERO_BATCH
#include "tf1_card_manifest.h"
#endif
#include <stdio.h>
#include <string.h>

int tf1_graphic_path(char *dst, size_t capacity, const char *root,
                     uint16_t card_id, int kind)
{
    static const char *const files[3] = {
        "cardh.gim", "cardm.gim", "thumbnail.gim"
    };
    int n;
    size_t root_len;
    if (!dst || !capacity || !root || card_id < 4007u || card_id > 6957u
        || kind < TF1_GRAPHIC_HIGH || kind > TF1_GRAPHIC_THUMB) return TF1_GRAPHIC_ARGUMENT;
    root_len = strlen(root);
    if (!root_len || root_len > 180u || root[root_len - 1u] == '/'
        || strstr(root, "..") != NULL || root[0] == '/') return TF1_GRAPHIC_ARGUMENT;
    /* Absolute PSP path; read_cb may be replaced by a host mock in tests. */
    if (strncmp(root, "ms0:/", 5) != 0) return TF1_GRAPHIC_ARGUMENT;
    #ifdef TF1_VANILLA_HERO_BATCH
    { const char *dir=tf1_manifest_dirname(card_id);
      if(dir)n=snprintf(dst,capacity,"%s/%s/%s",root,dir,files[kind]);
      else n=snprintf(dst,capacity,"%s/%u/%s",root,(unsigned)card_id,files[kind]); }
#else
    n = snprintf(dst, capacity, "%s/%u/%s", root, (unsigned)card_id, files[kind]);
#endif
    return n < 0 || (size_t)n >= capacity ? TF1_GRAPHIC_ARGUMENT : TF1_GRAPHIC_OK;
}

int tf1_graphic_read(Tf1GraphicRead read_cb, void *userdata,
                     const char *root, uint16_t card_id, int kind,
                     uint8_t *storage, uint32_t capacity,
                     uint32_t *loaded_size)
{
    char path[256];
    uint32_t size = 0;
    static const uint8_t gim_magic[11] = {'M','I','G','.','0','0','.','1','P','S','P'};
    int status;
    if (loaded_size) *loaded_size = 0;
    if (!read_cb || !storage || capacity < 32u || !loaded_size)
        return TF1_GRAPHIC_ARGUMENT;
    status = tf1_graphic_path(path, sizeof(path), root, card_id, kind);
    if (status != TF1_GRAPHIC_OK) return status;
    status = read_cb(userdata, path, storage, capacity, &size);
    if (status != TF1_GRAPHIC_OK) return status;
    if (size < 32u || size > capacity || memcmp(storage, gim_magic, sizeof(gim_magic)) != 0)
        return TF1_GRAPHIC_CORRUPT;
    *loaded_size = size;
    return TF1_GRAPHIC_OK;
}

static uint32_t get32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

int tf1_cip_donor_alias(uint8_t *index, size_t size,
                        uint16_t target, uint16_t donor)
{
    uint32_t start, index_bytes, index_offset;
    size_t target_offset, donor_offset;
    const uint8_t *source;
    uint8_t *destination;
    if (!index || size < 48u || target < 4007u || target > 6957u
        || donor < 4007u || donor > 6957u || target == donor)
        return TF1_GRAPHIC_ARGUMENT;
    /* Both original cardh and cardm begin with CIP/CPM followed by 0x1a. */
    if (memcmp(index, "CIP\x1a", 4) && memcmp(index, "CPM\x1a", 4))
        return TF1_GRAPHIC_CORRUPT;
    start = get32(index + 0x14);
    index_bytes = get32(index + 0x10);
    index_offset = get32(index + 0x1c);
    if (start != 4007u || index_offset != 0x30u || index_bytes < 8u)
        return TF1_GRAPHIC_CORRUPT;
    target_offset = (size_t)index_offset + (size_t)(target - start) * 8u;
    donor_offset = (size_t)index_offset + (size_t)(donor - start) * 8u;
    if (target_offset + 8u > size || donor_offset + 8u > size
        || target_offset + 8u > (size_t)index_offset + index_bytes
        || donor_offset + 8u > (size_t)index_offset + index_bytes)
        return TF1_GRAPHIC_TOO_LARGE;
    source = index + donor_offset;
    destination = index + target_offset;
    if (get32(source) == 0u || !(get32(source) & 0x80000000u)
        || get32(source + 4u) != 0u /* verified donor 4007 layout */
        || get32(destination) != 0u || get32(destination + 4u) != 0u)
        return TF1_GRAPHIC_CORRUPT;
    memcpy(destination, source, 8u);
    return TF1_GRAPHIC_OK;
}
