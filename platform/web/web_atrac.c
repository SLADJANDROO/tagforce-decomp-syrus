/* Atrac3+ for the browser: libavcodec's atrac3plus decoder built for wasm (tools/wasm_ffmpeg.sh) decodes the RIFF/AT3
   clip the game hands to sceAtracSetDataAndGetID (or a movie's audio) straight from memory into s16 stereo 44.1 kHz.
   The result is an SDL_malloc block: atrac.c frees it with SDL_free like the PCM files the Linux host maps.
   Without the libraries (no build/ffmpeg/install) the clip is silence, as before. */
#include <SDL3/SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifdef HAVE_FFMPEG_AT3
#include <libavcodec/avcodec.h>
#include <libavformat/avformat.h>
#include <libavutil/channel_layout.h>
#include <libavutil/mem.h>

void ff_aom_uninit_film_grain_params(void *p) { (void)p; }   /* referenced by h2645_sei.o; the AV1 film grain code is not built */

typedef struct { const unsigned char *p; int size, pos; } Mem;

static int mem_read(void *opaque, uint8_t *buf, int n)
{
    Mem *m = opaque;
    int k = m->size - m->pos;

    if (k <= 0)
        return AVERROR_EOF;
    if (k > n)
        k = n;
    memcpy(buf, m->p + m->pos, k);
    m->pos += k;
    return k;
}

static int64_t mem_seek(void *opaque, int64_t off, int whence)
{
    Mem *m = opaque;

    if (whence == AVSEEK_SIZE)
        return m->size;
    whence &= ~AVSEEK_FORCE;
    if (whence == SEEK_CUR)
        off += m->pos;
    else if (whence == SEEK_END)
        off += m->size;
    if (off < 0 || off > m->size)
        return -1;
    m->pos = (int)off;
    return off;
}

static short clip16(float v)
{
    int i = (int)(v * 32768.0f + (v < 0 ? -0.5f : 0.5f));

    return i < -32768 ? -32768 : i > 32767 ? 32767 : i;
}

void *web_at3_decode(const unsigned char *buf, int size, size_t *len)
{
    Mem m = { buf, size, 0 };
    unsigned char *iobuf = av_malloc(32768);
    AVIOContext *io = avio_alloc_context(iobuf, 32768, 0, &m, mem_read, 0, mem_seek);
    AVFormatContext *fc = avformat_alloc_context();
    AVCodecContext *cc = 0;
    AVPacket *pkt = av_packet_alloc();
    AVFrame *fr = av_frame_alloc();
    short *out = 0;
    size_t frames = 0, cap = 0;
    int si, r;

    *len = 0;
    if (!io || !fc || !pkt || !fr)
        goto done;
    fc->pb = io;
    fc->flags |= AVFMT_FLAG_CUSTOM_IO;
    if (avformat_open_input(&fc, "clip.at3", av_find_input_format("wav"), 0) < 0)   /* no find_stream_info: its log arguments format floats through the game's snprintf, which recurses */
        goto done;
    si = av_find_best_stream(fc, AVMEDIA_TYPE_AUDIO, -1, -1, 0, 0);
    if (si < 0)
        goto done;
    {
        const AVCodec *codec = avcodec_find_decoder(fc->streams[si]->codecpar->codec_id);

        if (!codec || !(cc = avcodec_alloc_context3(codec)) ||
            avcodec_parameters_to_context(cc, fc->streams[si]->codecpar) < 0 || avcodec_open2(cc, codec, 0) < 0)
            goto done;
    }
    while (av_read_frame(fc, pkt) >= 0) {
        if (pkt->stream_index == si && avcodec_send_packet(cc, pkt) >= 0)
            while ((r = avcodec_receive_frame(cc, fr)) >= 0) {
                int n = fr->nb_samples, ch = fr->ch_layout.nb_channels, k;

                if (frames + n > cap) {
                    short *grown;

                    cap = (frames + n) * 2 + 4096;
                    if (!(grown = SDL_realloc(out, cap * 4)))
                        goto done;
                    out = grown;
                }
                for (k = 0; k < n; k++) {
                    float l, rr;

                    if (fr->format == AV_SAMPLE_FMT_FLTP) {
                        l = ((float *)fr->data[0])[k];
                        rr = ch > 1 ? ((float *)fr->data[1])[k] : l;
                    } else if (fr->format == AV_SAMPLE_FMT_S16P) {
                        l = ((short *)fr->data[0])[k] / 32768.0f;
                        rr = ch > 1 ? ((short *)fr->data[1])[k] / 32768.0f : l;
                    } else if (fr->format == AV_SAMPLE_FMT_S16) {
                        l = ((short *)fr->data[0])[k * ch] / 32768.0f;
                        rr = ch > 1 ? ((short *)fr->data[0])[k * ch + 1] / 32768.0f : l;
                    } else {
                        l = rr = 0;
                    }
                    out[(frames + k) * 2] = clip16(l);
                    out[(frames + k) * 2 + 1] = clip16(rr);
                }
                frames += n;
                av_frame_unref(fr);
            }
        av_packet_unref(pkt);
    }
    if (frames) {
        *len = frames * 4;
    } else {
        SDL_free(out);
        out = 0;
    }
done:
    if (!*len && out) {
        SDL_free(out);
        out = 0;
    }
    avcodec_free_context(&cc);
    if (fc) {
        avformat_close_input(&fc);
        fc = 0;
    }
    if (io) {
        av_freep(&io->buffer);
        avio_context_free(&io);
    }
    av_packet_free(&pkt);
    av_frame_free(&fr);
    return out;
}

/* --- PMF video: the MPEG-PS part of a movie (from the offset the PSMF header gives) through libavformat's mpegps
   demuxer and the H.264 decoder, converted to RGBA by hand (no swscale). One movie at a time, as the game plays. --- */
static struct {
    unsigned char *data;
    Mem mem;
    AVIOContext *io;
    AVFormatContext *fc;
    AVCodecContext *cc;
    AVPacket *pkt;
    AVFrame *fr;
    int si, flushed, frames;
} V;

void web_video_close(void)
{
    if (V.cc)
        fprintf(stderr, "mpeg: video closed after %d frames\n", V.frames);
    avcodec_free_context(&V.cc);
    if (V.fc)
        avformat_close_input(&V.fc);
    if (V.io) {
        av_freep(&V.io->buffer);
        avio_context_free(&V.io);
    }
    av_packet_free(&V.pkt);
    av_frame_free(&V.fr);
    SDL_free(V.data);
    memset(&V, 0, sizeof V);
}

int web_video_open(const unsigned char *buf, int size)
{
    const AVCodec *codec;
    unsigned char *iobuf;

    memset(&V, 0, sizeof V);
    if (!(V.data = SDL_malloc(size))) {
        fprintf(stderr, "mpeg: no memory for %d bytes\n", size);
        return 0;
    }
    memcpy(V.data, buf, size);
    V.mem = (Mem){ V.data, size, 0 };
    iobuf = av_malloc(65536);
    V.io = avio_alloc_context(iobuf, 65536, 0, &V.mem, mem_read, 0, mem_seek);
    V.fc = avformat_alloc_context();
    V.pkt = av_packet_alloc();
    V.fr = av_frame_alloc();
    if (!V.io || !V.fc || !V.pkt || !V.fr) {
        fprintf(stderr, "mpeg: alloc %p %p %p %p size %d\n", (void *)V.io, (void *)V.fc, (void *)V.pkt, (void *)V.fr, size);
        goto fail;
    }
    V.fc->pb = V.io;
    V.fc->flags |= AVFMT_FLAG_CUSTOM_IO;
    {
        const AVInputFormat *f = av_find_input_format("mpeg");
        int e = avformat_open_input(&V.fc, "movie.pmf", f, 0);

        if (e < 0) {
            fprintf(stderr, "mpeg: open_input %d (fmt %p)\n", e, (void *)f);
            goto fail;
        }
        e = avformat_find_stream_info(V.fc, 0);
        if (e < 0) {
            fprintf(stderr, "mpeg: find_stream_info %d\n", e);
            goto fail;
        }
    }
    V.si = av_find_best_stream(V.fc, AVMEDIA_TYPE_VIDEO, -1, -1, 0, 0);
    if (V.si < 0) {
        fprintf(stderr, "mpeg: no video stream (%d streams)\n", V.fc->nb_streams);
        goto fail;
    }
    codec = avcodec_find_decoder(V.fc->streams[V.si]->codecpar->codec_id);
    if (!codec || !(V.cc = avcodec_alloc_context3(codec))) {
        fprintf(stderr, "mpeg: no decoder for codec %d\n", V.fc->streams[V.si]->codecpar->codec_id);
        goto fail;
    }
    if (avcodec_parameters_to_context(V.cc, V.fc->streams[V.si]->codecpar) < 0 || avcodec_open2(V.cc, codec, 0) < 0) {
        fprintf(stderr, "mpeg: cannot open decoder\n");
        goto fail;
    }
    fprintf(stderr, "mpeg: video %s %dx%d\n", codec->name, V.cc->width, V.cc->height);
    return 1;
fail:
    fprintf(stderr, "mpeg: video open failed\n");
    web_video_close();
    return 0;
}

static unsigned char clamp8(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

/* the next frame as w*h RGBA into dst; 0 at the end of the stream */
int web_video_read(unsigned char *dst, int w, int h)
{
    int r;

    if (!V.cc)
        return 0;
    for (;;) {
        r = avcodec_receive_frame(V.cc, V.fr);
        if (r >= 0) {
            int x, y, cw = V.fr->width < w ? V.fr->width : w, ch = V.fr->height < h ? V.fr->height : h;

            memset(dst, 0, (size_t)w * h * 4);
            for (y = 0; y < ch; y++) {
                const unsigned char *Y = V.fr->data[0] + y * V.fr->linesize[0];
                const unsigned char *U = V.fr->data[1] + (y >> 1) * V.fr->linesize[1];
                const unsigned char *Vv = V.fr->data[2] + (y >> 1) * V.fr->linesize[2];
                unsigned char *o = dst + (size_t)y * w * 4;

                for (x = 0; x < cw; x++) {
                    int c = (Y[x] - 16) * 298, d = U[x >> 1] - 128, e = Vv[x >> 1] - 128;

                    o[x * 4] = clamp8((c + 409 * e + 128) >> 8);
                    o[x * 4 + 1] = clamp8((c - 100 * d - 208 * e + 128) >> 8);
                    o[x * 4 + 2] = clamp8((c + 516 * d + 128) >> 8);
                    o[x * 4 + 3] = 255;
                }
            }
            av_frame_unref(V.fr);
            if (++V.frames == 1)
                fprintf(stderr, "mpeg: video frame %d\n", V.frames);
            return 1;
        }
        if (r != AVERROR(EAGAIN))
            return 0;   /* EOF or an error */
        for (;;) {
            if (V.flushed)
                return 0;
            if (av_read_frame(V.fc, V.pkt) < 0) {
                V.flushed = 1;
                avcodec_send_packet(V.cc, 0);
                break;
            }
            if (V.pkt->stream_index == V.si) {
                avcodec_send_packet(V.cc, V.pkt);
                av_packet_unref(V.pkt);
                break;
            }
            av_packet_unref(V.pkt);
        }
    }
}
#else
void *web_at3_decode(const unsigned char *buf, int size, size_t *len)
{
    (void)buf; (void)size;
    *len = 0;
    return 0;
}
int web_video_open(const unsigned char *b, int n) { (void)b; (void)n; return 0; }
int web_video_read(unsigned char *d, int w, int h) { (void)d; (void)w; (void)h; return 0; }
void web_video_close(void) {}
#endif
