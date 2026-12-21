/* Media decoding on wasm32 (HOST_SDL_MEDIA interface of platform/pc/media/sdl_process.h): there is no child process
   in the browser, so movies and Atrac3+ clips are not decoded yet; atrac.c plays silence of the right length and
   mpeg.c ends the movie. Replace with a WebCodecs/ffmpeg.wasm decoder behind the same five functions. */
#include "media/sdl_process.h"
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>

SDL_Process *media_start(const char *const *args) { (void)args; return NULL; }
bool media_read_exact(SDL_Process *child, void *target, size_t bytes, Uint64 timeout_ms)
{
    (void)child; (void)target; (void)bytes; (void)timeout_ms;
    return false;
}
void media_stop(SDL_Process *child) { (void)child; }
int media_run(const char *const *args, Uint64 timeout_ms) { (void)args; (void)timeout_ms; return -1; }

/* open/read, not fopen/fread: the game's newlib interposes the stdio read side (its own FILE layout) */
void *media_load(const char *path, size_t *length)
{
    int fd = open(path, O_RDONLY);
    void *p = NULL;
    off_t n;
    off_t got = 0;

    if (fd < 0)
        return NULL;
    n = lseek(fd, 0, SEEK_END);
    lseek(fd, 0, SEEK_SET);
    if (n > 0 && (p = malloc(n)) != NULL) {
        while (got < n) {
            ssize_t r = read(fd, (char *)p + got, n - got);

            if (r <= 0)
                break;
            got += r;
        }
        if (got != n) {
            free(p);
            p = NULL;
        }
    }
    close(fd);
    if (p && length)
        *length = n;
    return p;
}
