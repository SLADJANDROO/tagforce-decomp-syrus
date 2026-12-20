#ifndef HOST_AUDIO_DEVICE_H
#define HOST_AUDIO_DEVICE_H

/* One device per channel. All counts are stereo frames at 44.1 kHz.
   The caller serializes access and owns the handle until close. */
typedef struct HostAudioDevice HostAudioDevice;
HostAudioDevice *host_audio_open(const char *name);
void host_audio_close(HostAudioDevice *device);
int host_audio_write(HostAudioDevice *device, const short *samples, int frames);
int host_audio_drain(HostAudioDevice *device);

#endif
