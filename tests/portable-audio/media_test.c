#include "media/sdl_process.h"
#include <SDL3/SDL_main.h>
#include <stdio.h>
#include <string.h>
#undef NDEBUG
#include <assert.h>

int sceMpegInitAu(void *mpeg, void *es, void *au);
int host_io_fd_path(int fd, char *out, int n) { return -1; }

int main(int argc, char **argv)
{
    const char *args[] = {argv[0], "split output", NULL};
    unsigned int au[6] = {0};
    char data[8] = {0};
    size_t size;
    void *copy;
    SDL_Process *child;
    if (argc > 1) {
        if (!strcmp(argv[1], "sleep")) {
            SDL_Delay(3000);
            return 0;
        }
        if (!strcmp(argv[1], "exit"))
            return 7;
        if (strcmp(argv[1], "split output"))
            return 2;
        fputs("abc", stdout);
        fflush(stdout);
        SDL_Delay(15);
        fputs("def", stdout);
        return 0;
    }
    assert(!media_start(NULL));
    assert(!media_read_exact(NULL, data, 1, 200));
    media_stop(NULL);
    child = media_start(args);
    assert(child);
    assert(media_read_exact(child, data, 6, 5000));
    assert(!memcmp(data, "abcdef", 6));
    assert(!media_read_exact(child, data, 1, 1000));
    media_stop(child);
    args[1] = "sleep";
    child = media_start(args);
    assert(child);
    assert(!media_read_exact(child, data, 1, 30));
    media_stop(child);
    assert(media_run(args, 30) == -2);
    args[1] = "exit";
    assert(media_run(args, 5000) == 7);
    assert(!media_load(NULL, &size) && !size);
    assert(SDL_SaveFile("sample bytes.bin", data, 6));
    copy = media_load("sample bytes.bin", &size);
    assert(copy && size == 6 && !memcmp(copy, data, size));
    SDL_free(copy);
    assert(SDL_RemovePath("sample bytes.bin"));
    assert(sceMpegInitAu(NULL, (void *)(uintptr_t)1234, au) == 0);
    assert(au[4] == 1234);
#if UINTPTR_MAX > UINT32_MAX
    assert(sceMpegInitAu(NULL, (void *)(uintptr_t)UINT64_C(0x100000001), au) != 0);
    assert(au[4] == 1234);
#endif
    return 0;
}
