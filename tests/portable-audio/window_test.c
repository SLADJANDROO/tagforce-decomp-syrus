#include "video/sdl_window.h"
#include <SDL3/SDL_main.h>
#undef NDEBUG
#include <assert.h>

int main(int argc, char **argv)
{
    HostWindow view = {0};
    SDL_Event event = {0};
    SDL_WindowID id;
    (void)argc;
    (void)argv;
    assert(!host_window_open(&view, 0, true, false));
    assert(host_window_open(&view, 2, true, false));
    assert(!host_window_open(&view, 2, true, false));
    assert(view.width == 960 && view.height == 544);
    id = SDL_GetWindowID(view.window);
    host_window_poll(&view);
    event.type = SDL_EVENT_KEY_DOWN;
    event.key.windowID = id;
    event.key.key = SDLK_Z;
    assert(SDL_PushEvent(&event));
    event.key.key = SDLK_UP;
    assert(SDL_PushEvent(&event));
    host_window_poll(&view);
    assert(view.buttons == 0x4010);
    event.type = SDL_EVENT_KEY_UP;
    assert(SDL_PushEvent(&event));
    host_window_poll(&view);
    assert(view.buttons == 0x4000);
    event.type = SDL_EVENT_WINDOW_FOCUS_LOST;
    event.window.windowID = id;
    assert(SDL_PushEvent(&event));
    host_window_poll(&view);
    assert(!view.buttons);
    event.type = SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED;
    event.window.data1 = 1440;
    event.window.data2 = 816;
    assert(SDL_PushEvent(&event));
    host_window_poll(&view);
    assert(view.width == 1440 && view.height == 816);
    event.type = SDL_EVENT_QUIT;
    assert(SDL_PushEvent(&event));
    host_window_poll(&view);
    assert(view.closed);
    host_window_close(&view);
    host_window_close(&view);
    assert(!view.window);
    return 0;
}
