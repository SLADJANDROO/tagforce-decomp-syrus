#undef NDEBUG
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

void host_audio_finish_capture(void);
int sceAudioChReserve(int, int, int);
int sceAudioOutputBlocking(int, int, void *);
int sceAudioChRelease(int);
int sceAudioSetChannelDataLen(int, int);

static int unlocked, writes;
static long long deadline;

long long host_now_us(void) { return 100; }
void host_sleep_until(long long value) { deadline = value; }
void host_cpu_leave(void) { assert(!unlocked); unlocked = 1; }
void host_cpu_enter(void) { assert(unlocked); unlocked = 0; writes++; }

int main(int argc, char **argv)
{
    short silence[441 * 2] = {0};
    int channel = sceAudioChReserve(-1, 441, 0);
    (void)argv;
    const char *path = getenv("TAGFORCE_WAV");
    assert(channel >= 0);
    assert(sceAudioChReserve(-1, -1, 0) < 0);
    assert(sceAudioSetChannelDataLen(channel, 0xFFC1) < 0);
    assert(sceAudioOutputBlocking(channel, 32768, silence) == 441);
    assert(sceAudioOutputBlocking(channel, 32768, silence) == 441);
    assert(sceAudioOutputBlocking(channel, 32768, 0) == 0);
    assert(!unlocked);
    if (argc > 1)
        assert(deadline == 20100 && writes == 0);
    else
        assert(deadline == 0 && writes == 2);
    assert(sceAudioChRelease(channel) == 0);
    assert(sceAudioChRelease(channel) < 0);
    host_audio_finish_capture();
    host_audio_finish_capture();
    if (path && *path) {
        unsigned char header[44];
        FILE *file = fopen(path, "rb");
        assert(file);
        assert(fread(header, 1, sizeof header, file) == sizeof header);
        assert(!memcmp(header, "RIFF", 4));
        assert((header[40] | header[41] << 8) == 882 * 4);
        assert(!fseek(file, 0, SEEK_END) && ftell(file) == 44 + 882 * 4);
        fclose(file);
    }
    return 0;
}
