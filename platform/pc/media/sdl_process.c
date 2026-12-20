#include "sdl_process.h"

SDL_Process *media_start(const char *const *args)
{
    SDL_PropertiesID props;
    SDL_Process *child = NULL;
    if (!args || !args[0])
        return NULL;
    props = SDL_CreateProperties();
    if (props && SDL_SetPointerProperty(props, SDL_PROP_PROCESS_CREATE_ARGS_POINTER, (void *)args) &&
        SDL_SetNumberProperty(props, SDL_PROP_PROCESS_CREATE_STDIN_NUMBER, SDL_PROCESS_STDIO_NULL) &&
        SDL_SetNumberProperty(props, SDL_PROP_PROCESS_CREATE_STDOUT_NUMBER, SDL_PROCESS_STDIO_APP))
        child = SDL_CreateProcessWithProperties(props);
    SDL_DestroyProperties(props);
    return child;
}

bool media_read_exact(SDL_Process *child, void *target, size_t bytes, Uint64 timeout_ms)
{
    Uint64 start = SDL_GetTicks();
    Uint8 *cursor = target;
    SDL_IOStream *stream;
    if (!child || !target || !(stream = SDL_GetProcessOutput(child)))
        return false;
    while (bytes) {
        size_t count;
        if (SDL_GetTicks() - start >= timeout_ms)
            return false;
        count = SDL_ReadIO(stream, cursor, bytes);
        if (!count) {
            if (SDL_GetIOStatus(stream) != SDL_IO_STATUS_NOT_READY)
                return false;
            SDL_Delay(1);
            continue;
        }
        cursor += count;
        bytes -= count;
    }
    return true;
}

void media_stop(SDL_Process *child)
{
    if (!child)
        return;
    if (!SDL_WaitProcess(child, false, NULL) && SDL_KillProcess(child, true))
        SDL_WaitProcess(child, true, NULL);
    SDL_DestroyProcess(child);
}

int media_run(const char *const *args, Uint64 timeout_ms)
{
    SDL_Process *child;
    Uint64 start = SDL_GetTicks();
    int status;
    if (!args || !args[0] || !(child = SDL_CreateProcess(args, false)))
        return -1;
    while (!SDL_WaitProcess(child, false, &status)) {
        if (SDL_GetTicks() - start >= timeout_ms) {
            media_stop(child);
            return -2;
        }
        SDL_Delay(2);
    }
    SDL_DestroyProcess(child);
    return status;
}

/* Read the size and data through one handle. Reject truncated files and
   excessive allocations before presenting bytes to a media parser. */
void *media_load(const char *path, size_t *length)
{
    SDL_IOStream *file;
    Sint64 bytes;
    void *data = NULL;
    if (!length)
        return NULL;
    *length = 0;
    if (!path || !(file = SDL_IOFromFile(path, "rb")))
        return NULL;
    bytes = SDL_GetIOSize(file);
    if (bytes > 0 && bytes <= 256 * 1024 * 1024) {
        data = SDL_malloc((size_t)bytes);
        if (data && SDL_ReadIO(file, data, (size_t)bytes) == (size_t)bytes)
            *length = (size_t)bytes;
        else {
            SDL_free(data);
            data = NULL;
        }
    }
    SDL_CloseIO(file);
    return data;
}
