#undef NDEBUG
#include <assert.h>

int sceAudioChReserve(int, int, int);
int sceAudioOutputBlocking(int, int, void *);
int sceAudioChRelease(int);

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
    assert(channel >= 0);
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
    return 0;
}
