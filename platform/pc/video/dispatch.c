#include "dispatch.h"
#include <SDL3/SDL.h>
#define SDL_MAIN_HANDLED
#include <SDL3/SDL_main.h>
#include <stdio.h>

static SDL_Semaphore *ready, *done;
static void (*pending)(void *);
static void *payload;
static void (*game_entry)(void);

void host_video_call(void (*job)(void *), void *argument)
{
    if (SDL_IsMainThread()) {
        job(argument);
        return;
    }
    pending = job;
    payload = argument;
    SDL_SignalSemaphore(ready);
    SDL_WaitSemaphore(done);
}

static int SDLCALL run_game(void *unused)
{
    (void)unused;
    game_entry();
    pending = NULL;
    SDL_SignalSemaphore(ready);
    return 0;
}

int host_video_loop(void (*start)(void))
{
    SDL_Thread *game = NULL;
    int result = 1;
    SDL_SetMainReady();
    if (!start || !SDL_IsMainThread() || !SDL_InitSubSystem(SDL_INIT_EVENTS))
        return 1;
    ready = SDL_CreateSemaphore(0);
    done = SDL_CreateSemaphore(0);
    game_entry = start;
    if (ready && done)
        game = SDL_CreateThread(run_game, "host-game", NULL);
    if (game) {
        for (;;) {
            if (!SDL_WaitSemaphoreTimeout(ready, 8)) {
                SDL_PumpEvents();
                continue;
            }
            if (!pending)
                break;
            pending(payload);
            SDL_SignalSemaphore(done);
        }
        SDL_WaitThread(game, &result);
    } else {
        fprintf(stderr, "video: cannot start host loop: %s\n", SDL_GetError());
    }
    SDL_DestroySemaphore(done);
    SDL_DestroySemaphore(ready);
    SDL_QuitSubSystem(SDL_INIT_EVENTS);
    return result;
}
