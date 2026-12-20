#include "device.h"
#include <SDL3/SDL.h>
#include <stdio.h>
#include <string.h>

enum { RATE = 44100, FRAME_BYTES = 4, QUEUE_FRAMES = RATE * 120 / 1000 };

HostAudioDevice *host_audio_open(const char *name)
{
    SDL_AudioSpec format = {SDL_AUDIO_S16LE, 2, RATE};
    SDL_AudioStream *stream;

    if (!name || strcmp(name, "default") != 0) {
        fprintf(stderr, "audio: SDL supports the default device only\n");
        return NULL;
    }
    if (!SDL_InitSubSystem(SDL_INIT_AUDIO)) {
        fprintf(stderr, "audio: init failed: %s\n", SDL_GetError());
        return NULL;
    }
    stream = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &format, NULL, NULL);
    if (!stream || !SDL_ResumeAudioStreamDevice(stream)) {
        fprintf(stderr, "audio: open failed: %s\n", SDL_GetError());
        host_audio_close((HostAudioDevice *)stream);
        if (!stream)
            SDL_QuitSubSystem(SDL_INIT_AUDIO);
        return NULL;
    }
    return (HostAudioDevice *)stream;
}

void host_audio_close(HostAudioDevice *device)
{
    if (device) {
        SDL_DestroyAudioStream((SDL_AudioStream *)device);
        SDL_QuitSubSystem(SDL_INIT_AUDIO);
    }
}

/* Bound both latency and time spent waiting on a disconnected device. */
static int wait_for_space(SDL_AudioStream *stream, int limit)
{
    Uint64 start = SDL_GetTicks();
    for (;;) {
        int queued = SDL_GetAudioStreamQueued(stream);
        if (queued < 0 || SDL_GetTicks() - start >= 1000)
            return 0;
        if (queued <= limit)
            return 1;
        SDL_Delay(1);
    }
}

int host_audio_write(HostAudioDevice *device, const short *samples, int frames)
{
    SDL_AudioStream *stream = (SDL_AudioStream *)device;
    if (!stream || !samples || frames < 0 || frames > 0xFFC0)
        return 0;
    while (frames > 0) {
        int count = frames < 1024 ? frames : 1024;
        if (!wait_for_space(stream, (QUEUE_FRAMES - count) * FRAME_BYTES) ||
            !SDL_PutAudioStreamData(stream, samples, count * FRAME_BYTES))
            return 0;
        samples += count * 2;
        frames -= count;
    }
    return 1;
}

int host_audio_drain(HostAudioDevice *device)
{
    SDL_AudioStream *stream = (SDL_AudioStream *)device;
    return stream && SDL_FlushAudioStream(stream) && wait_for_space(stream, 0);
}
