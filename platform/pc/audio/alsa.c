#include "device.h"
#include <alsa/asoundlib.h>
#include <stdio.h>

HostAudioDevice *host_audio_open(const char *name)
{
    snd_pcm_t *pcm = NULL;
    int error;
    if (!name)
        return NULL;
    error = snd_pcm_open(&pcm, name, SND_PCM_STREAM_PLAYBACK, 0);
    if (error >= 0)
        error = snd_pcm_set_params(pcm, SND_PCM_FORMAT_S16_LE,
                                   SND_PCM_ACCESS_RW_INTERLEAVED, 2, 44100, 1, 120000);
    if (error < 0) {
        fprintf(stderr, "audio: %s: %s\n", name, snd_strerror(error));
        if (pcm)
            snd_pcm_close(pcm);
        return NULL;
    }
    return (HostAudioDevice *)pcm;
}

void host_audio_close(HostAudioDevice *device)
{
    if (device)
        snd_pcm_close((snd_pcm_t *)device);
}

int host_audio_write(HostAudioDevice *device, const short *samples, int frames)
{
    snd_pcm_t *pcm = (snd_pcm_t *)device;
    int retries = 0;
    if (!pcm || !samples || frames < 0 || frames > 0xFFC0)
        return 0;
    while (frames > 0) {
        snd_pcm_sframes_t written = snd_pcm_writei(pcm, samples, frames);
        if (written <= 0) {
            if (!written || ++retries > 3 || snd_pcm_recover(pcm, written, 1) < 0)
                return 0;
            continue;
        }
        retries = 0;
        frames -= written;
        samples += written * 2;
    }
    return 1;
}

int host_audio_drain(HostAudioDevice *device)
{
    return device && snd_pcm_drain((snd_pcm_t *)device) >= 0;
}
