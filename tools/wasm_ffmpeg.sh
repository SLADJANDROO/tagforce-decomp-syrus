#!/bin/sh
# Builds libavcodec's Atrac3+ and H.264 decoders (and the WAV/OMA/MPEG-PS demuxers) for wasm into build/ffmpeg/install (LGPL; nothing of
# it is kept in the repository). tools/wasm_link.py links it when present: without it the game's music is silent.
# Needs git, the emsdk (source ~/opt/emsdk/emsdk_env.sh) and network access once.
set -e
cd "$(dirname "$0")/.."
mkdir -p build/ffmpeg
[ -d build/ffmpeg/src ] || git clone --depth 1 --branch n7.1.1 https://github.com/FFmpeg/FFmpeg.git build/ffmpeg/src
mkdir -p build/ffmpeg/build
cd build/ffmpeg/build
# -pthread: every object of the page is built with atomics (shared memory)
emconfigure ../src/configure --prefix="$PWD/../install" --target-os=none --arch=x86_32 --enable-cross-compile \
  --cc=emcc --cxx=em++ --ar=emar --ranlib=emranlib --nm=llvm-nm --disable-everything --disable-programs --disable-doc \
  --disable-network --disable-asm --disable-x86asm --disable-inline-asm --disable-stripping --disable-debug \
  --disable-autodetect --disable-swscale --disable-swresample --disable-avfilter --disable-avdevice --disable-postproc \
  --disable-pthreads --enable-small --enable-avcodec --enable-avformat --enable-avutil --enable-decoder=atrac3p \
  --enable-decoder=atrac3 --enable-decoder=h264 --enable-parser=h264 --enable-demuxer=mpegps --enable-demuxer=h264 --enable-demuxer=wav --enable-demuxer=oma --enable-protocol=file \
  --extra-cflags="-pthread -O2" --extra-ldflags="-pthread"
make -j"$(nproc)"
make install
