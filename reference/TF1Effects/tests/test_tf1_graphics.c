#include "tf1_graphics.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static int mock_read(void *ignored, const char *path, uint8_t *dst,
                     uint32_t cap, uint32_t *written)
{
    (void)ignored;
    assert(strstr(path, "/4661/cardm.gim") != NULL);
    if (cap < 36u) return TF1_GRAPHIC_TOO_LARGE;
    memset(dst, 0, 36);
    memcpy(dst, "MIG.00.1PSP", 11);
    *written = 36u;
    return TF1_GRAPHIC_OK;
}
static int mock_missing(void *unused, const char *path, uint8_t *dst,
                        uint32_t cap, uint32_t *written)
{
    (void)unused; (void)path; (void)dst; (void)cap; (void)written;
    return TF1_GRAPHIC_NOT_FOUND;
}
static void put32(unsigned char *p, unsigned v)
{
    p[0] = v & 255; p[1] = (v >> 8) & 255;
    p[2] = (v >> 16) & 255; p[3] = (v >> 24) & 255;
}
int main(void)
{
    char path[128];
    unsigned char data[0x14A8] = {0}, out[64];
    unsigned size = 99u;
    assert(tf1_graphic_path(path, sizeof(path),
        "ms0:/PSP/PLUGINS/TF1Effects/cards", 4661, TF1_GRAPHIC_HIGH) == 0);
    assert(strcmp(path, "ms0:/PSP/PLUGINS/TF1Effects/cards/4661/cardh.gim") == 0);
    assert(tf1_graphic_path(path, 9u, "ms0:/PSP/PLUGINS/TF1Effects/cards", 4661, 1) < 0);
    assert(tf1_graphic_path(path, sizeof(path), "../bad", 4661, 1) < 0);
    assert(tf1_graphic_path(path, sizeof(path), "ms0:/x", 4661, 9) < 0);
    assert(tf1_graphic_read(mock_read, NULL, "ms0:/PSP/PLUGINS/TF1Effects/cards",
                             4661, TF1_GRAPHIC_MEDIUM, out, sizeof(out), &size) == 0);
    assert(size == 36u);
    assert(tf1_graphic_read(mock_missing, NULL, "ms0:/PSP/PLUGINS/TF1Effects/cards",
                             4661, TF1_GRAPHIC_MEDIUM, out, sizeof(out), &size)
           == TF1_GRAPHIC_NOT_FOUND);
    assert(size == 0u);
    memcpy(data, "CIP\x1a", 4);
    put32(data + 0x10, 24344);
    put32(data + 0x14, 4007);
    put32(data + 0x1c, 48);
    put32(data + 0x30, 0x80005c68);
    assert(tf1_cip_donor_alias(data, sizeof(data), 4661, 4007) == 0);
    assert(memcmp(data + 0x30, data + 0x14a0, 8) == 0);
    assert(tf1_cip_donor_alias(data, sizeof(data), 4661, 4007) == TF1_GRAPHIC_CORRUPT);
    memset(data + 0x14a0, 0, 8);
    data[1] = 'P'; data[2] = 'M';
    assert(tf1_cip_donor_alias(data, sizeof(data), 4661, 4007) == 0);
    assert(tf1_cip_donor_alias(data, 64, 4661, 4007) == TF1_GRAPHIC_TOO_LARGE);
    puts("tf1 graphics foundation: PASS");
    return 0;
}
