# Portable audio · first integration

The Linux host still defaults to ALSA. Select SDL3 at build time with
`TAGFORCE_AUDIO_BACKEND=sdl make host-link`. This requires SDL3 headers and
a shared 32-bit SDL3 library on the host search path. The default device is
supported. Named ALSA devices require the ALSA build. Runtime settings
TAGFORCE_AUDIO=0 and TAGFORCE_HEADLESS=1 retain clock pacing unless explicitly
overridden by a device selection.

Run standalone tests with a native SDL3 development installation and CMake 3.21+.

    cmake -S tests/portable-audio -B build/audio
    cmake --build build/audio --config Release
    ctest --test-dir build/audio -C Release --output-on-failure

The manual workflow builds pinned SDL 3.2.10. All platforms test the device layer
with dummy and missing drivers. Linux also exercises the existing channel adapter
against scheduler doubles and optionally ALSA null playback. Queue drain means
SDL has consumed input bytes. Hardware completion and audible timing require
separate testing. No game data is used. Linux-specific WAV file operations,
X11/GLX, pthread scheduling, ELF linking and the 32-bit ABI remain outside this
change. Roll back by rebuilding with the default ALSA backend.

The window_input test uses a hidden SDL dummy window without a GL context.
Zero-initialize HostWindow before first use. Open, poll and close on the main
thread. The window component is isolated from the GLX host until a main-thread
event loop, scheduler handoff, text input and GL context ownership are verified.
