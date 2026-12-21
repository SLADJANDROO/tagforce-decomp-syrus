/* Audio device on wasm32 (platform/pc/audio/device.h): one lock-free ring of 44.1 kHz stereo S16 frames per device in
   shared memory, drained by a Web Audio ScriptProcessor on the browser's main thread (Module.webAudioAdd in pre.js).
   The writer (a game thread) blocks while the ring is full, which paces the game like the PSP's blocking output.
   While nothing drains it (the AudioContext is still suspended before the first key press) the audio is dropped and
   the writer sleeps the block's duration instead, so the game keeps its speed. */
#include "audio/device.h"
#include <emscripten.h>
#include <string.h>
#include <unistd.h>

#define RING_FRAMES 8192   /* power of two: ~186 ms */
#define NRINGS 8

typedef struct {
    volatile unsigned rd;       /* +0  frames consumed (written by the browser) */
    volatile unsigned wr;       /* +4  frames produced */
    volatile int active;        /* +8  1 while the device is open */
    int stalled;                /* +12 nobody consumed: the audio is dropped (game thread only) */
    short buf[RING_FRAMES * 2]; /* +16 */
} Ring;

static Ring rings[NRINGS] __attribute__((aligned(16)));

HostAudioDevice *host_audio_open(const char *name)
{
    int i;

    (void)name;
    for (i = 0; i < NRINGS; i++)
        if (!__atomic_load_n(&rings[i].active, __ATOMIC_ACQUIRE)) {
            Ring *r = &rings[i];

            __atomic_store_n(&r->rd, __atomic_load_n(&r->wr, __ATOMIC_RELAXED), __ATOMIC_RELEASE);
            r->stalled = 0;
            __atomic_store_n(&r->active, 1, __ATOMIC_RELEASE);
            MAIN_THREAD_ASYNC_EM_ASM({ if (Module.webAudioAdd) Module.webAudioAdd($0); }, (int)r);
            return (HostAudioDevice *)r;
        }
    return 0;
}

void host_audio_close(HostAudioDevice *device)
{
    if (device)
        __atomic_store_n(&((Ring *)device)->active, 0, __ATOMIC_RELEASE);
}

int host_audio_write(HostAudioDevice *device, const short *samples, int frames)
{
    Ring *r = (Ring *)device;
    int waited = 0;

    if (!r || !samples || frames < 0)
        return 0;
    if (r->stalled) {   /* drop and pace; resume when the browser consumes again */
        unsigned rd = __atomic_load_n(&r->rd, __ATOMIC_ACQUIRE), wr = __atomic_load_n(&r->wr, __ATOMIC_RELAXED);

        if (wr - rd < RING_FRAMES / 2)
            r->stalled = 0;
        else {
            usleep((long long)frames * 1000000 / 44100);
            return 1;
        }
    }
    while (frames > 0) {
        unsigned rd = __atomic_load_n(&r->rd, __ATOMIC_ACQUIRE), wr = __atomic_load_n(&r->wr, __ATOMIC_RELAXED);
        int space = RING_FRAMES - (int)(wr - rd), n, k;

        if (space <= 0) {
            if (waited > 200) {   /* ms without progress: the context is suspended */
                r->stalled = 1;
                usleep((long long)frames * 1000000 / 44100);
                return 1;
            }
            usleep(1000);
            waited++;
            continue;
        }
        waited = 0;
        n = frames < space ? frames : space;
        for (k = 0; k < n; k++) {
            unsigned at = (wr + k) & (RING_FRAMES - 1);

            r->buf[at * 2] = samples[k * 2];
            r->buf[at * 2 + 1] = samples[k * 2 + 1];
        }
        __atomic_store_n(&r->wr, wr + n, __ATOMIC_RELEASE);
        samples += n * 2;
        frames -= n;
    }
    return 1;
}

int host_audio_drain(HostAudioDevice *device)
{
    Ring *r = (Ring *)device;
    int i;

    if (!r)
        return 0;
    for (i = 0; i < 1000 && !r->stalled && __atomic_load_n(&r->rd, __ATOMIC_ACQUIRE) != __atomic_load_n(&r->wr, __ATOMIC_ACQUIRE); i++)
        usleep(1000);
    return 1;
}
