#include "tf1_graphics.h"
#include <pspiofilemgr.h>

/* Exact file read into caller-owned bounded storage. No heap and no cache.
 * This is a PSP-side IO adapter, NOT a native GIM renderer.
 */
int tf1_graphic_psp_read(void *unused, const char *path,
                         uint8_t *dst, uint32_t capacity,
                         uint32_t *written)
{
    SceUID fd;
    int len;
    uint32_t done = 0;
    (void)unused;
    if (!path || !dst || !capacity || !written) return TF1_GRAPHIC_ARGUMENT;
    *written = 0;
    fd = sceIoOpen(path, PSP_O_RDONLY, 0);
    if (fd < 0) return TF1_GRAPHIC_NOT_FOUND;
    len = sceIoLseek32(fd, 0, PSP_SEEK_END);
    if (len < 0) { sceIoClose(fd); return TF1_GRAPHIC_CORRUPT; }
    if ((uint32_t)len > capacity) { sceIoClose(fd); return TF1_GRAPHIC_TOO_LARGE; }
    if (sceIoLseek32(fd, 0, PSP_SEEK_SET) < 0) {
        sceIoClose(fd); return TF1_GRAPHIC_CORRUPT;
    }
    while (done < (uint32_t)len) {
        int got = sceIoRead(fd, dst + done, (uint32_t)len - done);
        if (got <= 0) { sceIoClose(fd); return TF1_GRAPHIC_CORRUPT; }
        done += (uint32_t)got;
    }
    sceIoClose(fd);
    *written = done;
    return TF1_GRAPHIC_OK;
}
