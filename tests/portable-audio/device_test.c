#include "audio/device.h"
#ifndef TEST_DEVICE
#define TEST_DEVICE "default"
#endif
#undef NDEBUG
#include <assert.h>

int main(int argc, char **argv)
{
    short silence[8192 * 2] = {0};
    HostAudioDevice *first, *second;
    (void)argv;

    assert(!host_audio_open(0));
    assert(!host_audio_write(0, silence, 1));
    assert(!host_audio_drain(0));
    host_audio_close(0);
    first = host_audio_open(TEST_DEVICE);
    if (argc > 1) {
        assert(!first);
        return 0;
    }
    assert(first);
    second = host_audio_open(TEST_DEVICE);
    assert(second);
    assert(!host_audio_write(first, silence, -1));
    assert(!host_audio_write(first, silence, 0xFFC1));
    assert(!host_audio_write(first, 0, 1));
    assert(host_audio_write(first, silence, 8192));
    assert(host_audio_drain(first));
    host_audio_close(first);
    assert(host_audio_write(second, silence, 512));
    assert(host_audio_drain(second));
    host_audio_close(second);
    return 0;
}
