#include "host_paths.h"
#undef NDEBUG
#include <assert.h>
#include <string.h>

int main(int argc, char **argv)
{
    char path[512];
    (void)argv;
    assert(!host_save_dir(NULL, 1));
    assert(!host_cache_dir(path, 0));
    assert(!host_save_dir(path, 2) && !path[0]);
    assert(!host_cache_dir(path, 2) && !path[0]);
    assert(host_save_dir(path, sizeof path));
    if (argc > 1) {
        assert(!strcmp(path, "custom saves"));
        return 0;
    }
#if defined(_WIN32)
    assert(!strcmp(path, "profile/TagForce/ms0"));
    assert(host_cache_dir(path, sizeof path) && !strcmp(path, "profile/TagForce/Cache"));
#elif defined(__APPLE__)
    assert(!strcmp(path, "home/Library/Application Support/TagForce/ms0"));
    assert(host_cache_dir(path, sizeof path) && !strcmp(path, "home/Library/Caches/TagForce"));
#else
    assert(!strcmp(path, "home/.local/share/tagforce/ms0"));
    assert(host_cache_dir(path, sizeof path) && !strcmp(path, "cache/tagforce"));
#endif
    return 0;
}
