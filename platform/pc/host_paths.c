#include "host_paths.h"
#include <stdio.h>
#include <stdlib.h>

static int compose(char *out, int capacity, const char *root, const char *suffix)
{
    int written;
    if (!out || capacity <= 0)
        return 0;
    written = snprintf(out, capacity, "%s%s", root && *root ? root : ".", suffix);
    if (written < 0 || written >= capacity) {
        out[0] = 0;
        fprintf(stderr, "paths: user directory exceeds host path capacity\n");
        return 0;
    }
    return 1;
}

int host_save_dir(char *out, int capacity)
{
    const char *override = getenv("TAGFORCE_SAVE");
    if (override && *override)
        return compose(out, capacity, override, "");
#if defined(_WIN32)
    return compose(out, capacity, getenv("LOCALAPPDATA"), "/TagForce/ms0");
#elif defined(__APPLE__)
    return compose(out, capacity, getenv("HOME"), "/Library/Application Support/TagForce/ms0");
#else
    /* Keep previously created Linux saves discoverable. */
    return compose(out, capacity, getenv("HOME"), "/.local/share/tagforce/ms0");
#endif
}

int host_cache_dir(char *out, int capacity)
{
#if defined(_WIN32)
    return compose(out, capacity, getenv("LOCALAPPDATA"), "/TagForce/Cache");
#elif defined(__APPLE__)
    return compose(out, capacity, getenv("HOME"), "/Library/Caches/TagForce");
#else
    const char *cache = getenv("XDG_CACHE_HOME");
    if (cache && *cache)
        return compose(out, capacity, cache, "/tagforce");
    return compose(out, capacity, getenv("HOME"), "/.cache/tagforce");
#endif
}
