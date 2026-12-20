#include "sdl_window.h"

static unsigned int button_mask(SDL_Keycode key)
{
    switch (key) {
    case SDLK_BACKSPACE: return 0x0001;
    case SDLK_RETURN: return 0x0008;
    case SDLK_UP: return 0x0010;
    case SDLK_RIGHT: return 0x0020;
    case SDLK_DOWN: return 0x0040;
    case SDLK_LEFT: return 0x0080;
    case SDLK_Q: return 0x0100;
    case SDLK_W: return 0x0200;
    case SDLK_S: return 0x1000;
    case SDLK_X: return 0x2000;
    case SDLK_Z: return 0x4000;
    case SDLK_A: return 0x8000;
    default: return 0;
    }
}

bool host_window_open(HostWindow *view, int scale, bool hidden, bool graphics)
{
    SDL_WindowFlags flags = SDL_WINDOW_RESIZABLE | SDL_WINDOW_HIGH_PIXEL_DENSITY;
    if (!view || view->window || scale < 1 || scale > 32 || !SDL_IsMainThread())
        return false;
    if (!SDL_InitSubSystem(SDL_INIT_VIDEO))
        return false;
    if (hidden)
        flags |= SDL_WINDOW_HIDDEN;
    if (graphics)
        flags |= SDL_WINDOW_OPENGL;
    *view = (HostWindow){0};
    view->window = SDL_CreateWindow("Tag Force", 480 * scale, 272 * scale, flags);
    if (!view->window) {
        SDL_QuitSubSystem(SDL_INIT_VIDEO);
        return false;
    }
    if (!SDL_GetWindowSizeInPixels(view->window, &view->width, &view->height)) {
        host_window_close(view);
        return false;
    }
    return true;
}

/* This loop owns the process event queue. Losing focus must release held keys. */
void host_window_poll(HostWindow *view)
{
    SDL_Event event;
    SDL_WindowID id;
    if (!view || !view->window || view->closed || !SDL_IsMainThread())
        return;
    id = SDL_GetWindowID(view->window);
    while (SDL_PollEvent(&event)) {
        if (event.type == SDL_EVENT_QUIT ||
            (event.type == SDL_EVENT_WINDOW_CLOSE_REQUESTED && event.window.windowID == id)) {
            view->closed = true;
            view->buttons = 0;
            break;
        }
        if (event.type == SDL_EVENT_KEY_DOWN || event.type == SDL_EVENT_KEY_UP) {
            if (event.key.windowID != id || event.key.repeat)
                continue;
            if (event.type == SDL_EVENT_KEY_DOWN)
                view->buttons |= button_mask(event.key.key);
            else
                view->buttons &= ~button_mask(event.key.key);
        } else if (event.type == SDL_EVENT_WINDOW_FOCUS_LOST && event.window.windowID == id) {
            view->buttons = 0;
        } else if (event.type == SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED && event.window.windowID == id) {
            view->width = event.window.data1;
            view->height = event.window.data2;
        }
    }
}

void host_window_close(HostWindow *view)
{
    if (!view || !view->window || !SDL_IsMainThread())
        return;
    SDL_DestroyWindow(view->window);
    SDL_QuitSubSystem(SDL_INIT_VIDEO);
    view->window = NULL;
    view->closed = true;
    view->buttons = 0;
}
