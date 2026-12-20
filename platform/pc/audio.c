/* Channel mixing, optional WAV capture and scheduler pacing.
   The selected device backend owns playback and backpressure. */
#define _GNU_SOURCE
#include "audio/device.h"
#ifdef HOST_SDL_AUDIO
#include <SDL3/SDL.h>
#else
#include <fcntl.h>
#include <unistd.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

long long host_now_us(void);
void host_sleep_until(long long deadline);
void host_cpu_leave(void);
void host_cpu_enter(void);

typedef struct {
    int used, len, mono, vol_l, vol_r;
    HostAudioDevice *pcm;
    int pcm_tried;
    long long next;        /* clock pacing: when the last block ends */
    long long cursor;      /* frames written so far (WAV mix position) */
    short buf[0xFFC0 * 2];
} Ch;

static Ch ch[8];
#ifdef HOST_SDL_AUDIO
static SDL_IOStream *capture;
#else
static int wav_fd = -1;
#endif
static long long wav_frames;

/* Finish only at session shutdown. Individual channels can overlap. */
void host_audio_finish_capture(void)
{
#ifdef HOST_SDL_AUDIO
    if (capture) {
        SDL_CloseIO(capture);
        capture = NULL;
    }
#else
    if (wav_fd >= 0) {
        close(wav_fd);
        wav_fd = -1;
    }
#endif
    wav_frames = 0;
}

static const char *device(void)
{
    const char *d = getenv("TAGFORCE_AUDIO");
    const char *h = getenv("TAGFORCE_HEADLESS");

    if (d)
        return strcmp(d, "0") && strcmp(d, "none") ? d : 0;
    return h && !strcmp(h, "1") ? 0 : "default";
}

static void open_pcm(Ch *c)
{
    const char *d = device();

    c->pcm_tried = 1;
    if (d)
        c->pcm = host_audio_open(d);
    if (d && !c->pcm)
        fprintf(stderr, "audio: device unavailable, using clock pacing\n");
}

static void wav_open(void)
{
    const char *p = getenv("TAGFORCE_WAV");
    static const unsigned char hdr[44] = { 'R','I','F','F', 0,0,0,0, 'W','A','V','E', 'f','m','t',' ', 16,0,0,0, 1,0, 2,0,
        0x44,0xAC,0,0, 0x10,0xB1,2,0, 4,0, 16,0, 'd','a','t','a', 0,0,0,0 };

    if (!p || !*p)
        return;
#ifdef HOST_SDL_AUDIO
    if (capture)
        return;
    capture = SDL_IOFromFile(p, "w+b");
    if (!capture || SDL_WriteIO(capture, hdr, sizeof hdr) != sizeof hdr) {
        fprintf(stderr, "audio: cannot initialize WAV capture\n");
        if (capture)
            SDL_CloseIO(capture);
        capture = NULL;
    }
#else
    if (wav_fd >= 0)
        return;
    wav_fd = open(p, O_RDWR | O_CREAT | O_TRUNC, 0644);
    if (wav_fd < 0)
        return;
    write(wav_fd, hdr, 44);
#endif
}

static int capture_write(const void *data, int bytes, long long offset)
{
#ifdef HOST_SDL_AUDIO
    if (SDL_SeekIO(capture, offset, SDL_IO_SEEK_SET) == offset &&
        SDL_WriteIO(capture, data, bytes) == (size_t)bytes && SDL_FlushIO(capture))
        return 1;
#else
    if (pwrite(wav_fd, data, bytes, offset) == bytes)
        return 1;
#endif
    host_audio_finish_capture();
    fprintf(stderr, "audio: capture disabled after write failure\n");
    wav_frames = 0;
    return 0;
}

/* adds a block at a channel's cursor: the file is the running mix of every channel */
static void wav_add(Ch *c, const short *s, int n)
{
    static short old[0xFFC0 * 2];
    long long off = 44 + c->cursor * 4;
    int i, got;

#ifdef HOST_SDL_AUDIO
    if (!capture || SDL_SeekIO(capture, off, SDL_IO_SEEK_SET) != off)
        return;
    got = (int)SDL_ReadIO(capture, old, n * 4);
#else
    if (wav_fd < 0)
        return;
    got = pread(wav_fd, old, n * 4, off);
    if (got < 0)
        got = 0;
#endif
    memset((char *)old + got, 0, n * 4 - got);
    for (i = 0; i < n * 2; i++) {
        int v = old[i] + s[i];
        old[i] = v < -0x8000 ? -0x8000 : v > 0x7FFF ? 0x7FFF : v;
    }
    if (!capture_write(old, n * 4, off))
        return;
    if (c->cursor + n > wav_frames) {
        unsigned int d = (wav_frames = c->cursor + n) * 4, r = d + 36;
        unsigned char b[4];

        b[0] = r; b[1] = r >> 8; b[2] = r >> 16; b[3] = r >> 24;
        if (!capture_write(b, 4, 4))
            return;
        b[0] = d; b[1] = d >> 8; b[2] = d >> 16; b[3] = d >> 24;
        capture_write(b, 4, 40);
    }
}

static Ch *get(int i) { return i >= 0 && i < 8 && ch[i].used ? &ch[i] : 0; }

int sceAudioChReserve(int i, int samples, int format)
{
    if (samples < 0 || samples > 0xFFC0)
        return (int)0x80260002;
    if (i < 0)
        for (i = 0; i < 8 && ch[i].used; i++)
            ;
    if (i >= 8)
        return (int)0x80260003;
    memset(&ch[i], 0, sizeof ch[i]);
    ch[i].used = 1;
    ch[i].len = samples;
    ch[i].mono = format == 1;
    ch[i].vol_l = ch[i].vol_r = 0x8000;
    wav_open();
    return i;
}

int sceAudioChRelease(int i)
{
    Ch *c = get(i);

    if (!c)
        return (int)0x80260001;
    if (c->pcm)
        host_audio_close(c->pcm);
    c->used = 0;
    return 0;
}

int sceAudioSetChannelDataLen(int i, int samples)
{
    Ch *c = get(i);

    if (!c)
        return (int)0x80260001;
    if (samples < 0 || samples > 0xFFC0)
        return (int)0x80260002;
    c->len = samples;
    return 0;
}

int sceAudioChangeChannelConfig(int i, int format)
{
    Ch *c = get(i);

    if (!c)
        return (int)0x80260001;
    c->mono = format == 1;
    return 0;
}

int sceAudioChangeChannelVolume(int i, int l, int r)
{
    Ch *c = get(i);

    if (!c)
        return (int)0x80260001;
    c->vol_l = l;
    c->vol_r = r;
    return 0;
}

int sceAudioGetChannelRestLength(int i) { return 0; }

/* one block: scaled copy, WAV mix, then the device write off the CPU or the clock wait */
static int output(int i, int l, int r, const short *buf)
{
    Ch *c = get(i);
    int n, k;

    if (!c)
        return (int)0x80260001;
    n = c->len;
    if (!buf) {   /* "wait for the channel to drain" */
        if (c->pcm && !host_audio_drain(c->pcm)) {
            fprintf(stderr, "audio: drain failed, using clock pacing\n");
            host_audio_close(c->pcm);
            c->pcm = NULL;
        }
        return 0;
    }
    for (k = 0; k < n; k++) {
        int sl = c->mono ? buf[k] : buf[k * 2], sr = c->mono ? buf[k] : buf[k * 2 + 1];

        c->buf[k * 2] = sl * l >> 15;
        c->buf[k * 2 + 1] = sr * r >> 15;
    }
    wav_add(c, c->buf, n);
    c->cursor += n;
    if (!c->pcm_tried)
        open_pcm(c);
    if (c->pcm) {
        int ok;
        host_cpu_leave();
        ok = host_audio_write(c->pcm, c->buf, n);
        host_cpu_enter();
        if (ok)
            return n;
        fprintf(stderr, "audio: write failed, using clock pacing\n");
        host_audio_close(c->pcm);
        c->pcm = NULL;
    }
    {
        long long now = host_now_us();

        if (c->next < now)
            c->next = now;
        c->next += (long long)n * 1000000 / 44100;
        host_sleep_until(c->next);
    }
    return n;
}

int sceAudioOutputPannedBlocking(int i, int l, int r, void *buf) { return output(i, l, r, buf); }
int sceAudioOutputBlocking(int i, int vol, void *buf) { return output(i, vol, vol, buf); }
int sceAudioOutputPanned(int i, int l, int r, void *buf) { return output(i, l, r, buf); }   /* blocking too */
