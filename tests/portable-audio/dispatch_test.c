#include "video/dispatch.h"
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#undef NDEBUG
#include <assert.h>

static SDL_ThreadID owner;

static void increment(void *data)
{
    assert(SDL_GetCurrentThreadID() == owner);
    ++*(int *)data;
}

static void nested(void *data)
{
    host_video_call(increment, data);
}

static void worker(void)
{
    int i, count = 0;
    assert(SDL_GetCurrentThreadID() != owner);
    for (i = 1; i <= 1000; ++i) {
        host_video_call(nested, &count);
        assert(count == i);
    }
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    owner = SDL_GetCurrentThreadID();
    assert(host_video_loop(NULL) != 0);
    return host_video_loop(worker);
}
