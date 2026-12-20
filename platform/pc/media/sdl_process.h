#ifndef HOST_SDL_PROCESS_H
#define HOST_SDL_PROCESS_H
#include <SDL3/SDL.h>

/* The caller owns the child. No command shell or command-line concatenation. */
SDL_Process *media_start(const char *const *args);
bool media_read_exact(SDL_Process *child, void *target, size_t bytes, Uint64 timeout_ms);
void media_stop(SDL_Process *child);
int media_run(const char *const *args, Uint64 timeout_ms);
void *media_load(const char *path, size_t *length);
#endif
