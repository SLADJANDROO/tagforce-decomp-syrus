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
thread. Select the experimental SDL video path with the following command
after preparing the original Linux host build prerequisites and installing
32-bit SDL3. Omit both variables for the original GLX and ALSA selection.

    TAGFORCE_VIDEO_BACKEND=sdl TAGFORCE_AUDIO_BACKEND=sdl make host-link

The SDL path wraps the ELF entry point, starts the scheduler on a worker and
executes display lists and framebuffer presentation synchronously on the
main thread. Only the scheduler lock holder may submit a job. Game callbacks
remain on the submitting thread. Do not wait for the scheduler from a video job.
The dummy driver tests do not require a GPU. The Linux offscreen test needs
desktop OpenGL 3.3, EGL and Mesa. A passing test does not qualify a game build.
Native Windows and macOS still require host linker, OS and address-layout work.

## Save and cache roots

| Host | Save root | Cache root |
|---|---|---|
| Linux | $HOME/.local/share/tagforce/ms0 | $XDG_CACHE_HOME/tagforce or $HOME/.cache/tagforce |
| Windows | %LOCALAPPDATA%/TagForce/ms0 | %LOCALAPPDATA%/TagForce/Cache |
| macOS | $HOME/Library/Application Support/TagForce/ms0 | $HOME/Library/Caches/TagForce |

TAGFORCE_SAVE overrides the save root. Paths exceeding the caller's buffer
are rejected. Path tests exercise string resolution only. Windows wide-path
file operations and the POSIX media subprocess layer still need adapters.

## Media and address widths

Set TAGFORCE_MEDIA_BACKEND=sdl at build time to replace POSIX decoder process
management and mapped media reads with SDL3. Keep posix for the existing Linux
path. The SDL path caps a loaded file at 256 MiB and requires a complete frame
within 10 seconds. It holds the compressed movie and decoded samples in memory.
Measure peak memory on the 32-bit host before switching defaults.

The media test runs a synthetic child with split output, EOF, a stall and a
nonzero exit. It needs no game assets or installed FFmpeg. It does not test
codec fidelity. The address test covers distinct native pointers with matching
low bits and the emulated video memory mirror. A packed MPEG access unit refuses
an address above UINT32_MAX. A guest address translator is still needed before
enabling 64-bit game execution.

## Scheduler and channel tests

The experimental SDL scheduler runs the priority queue under one mutex.
The video thread stays outside the guest scheduler. Each worker returns to
its own entry point on guest exit and releases its argument copy. Condition
timeouts round up to milliseconds and recheck monotonic deadlines. Check
actual game pacing before changing defaults. The Linux SIGUSR1 debugger
remains specific to the pthread backend.

    TAGFORCE_KERNEL_BACKEND=sdl TAGFORCE_VIDEO_BACKEND=sdl \
    TAGFORCE_AUDIO_BACKEND=sdl TAGFORCE_MEDIA_BACKEND=sdl make host-link

This command still targets the 32-bit Linux game host. The test programs
also run on native Windows and macOS. They exercise priority handoff, explicit
thread exit, semaphores, timeout, aligned memory, RTC override and silent WAV
capture. They do not prove compatibility of packed game data on a 64-bit OS.

## Complete SDL profile and save tests

Use `TAGFORCE_HOST_BACKEND=sdl make host-link` to select all five experimental
backends. A per-service setting takes precedence. TAGFORCE_SAVE_BACKEND selects
posix or sdl independently. TAGFORCE_SAVE always sets the directory.

The SDL save service writes to a sibling temporary file and checks its length
before replacement. Test data uses a dedicated build directory. Round-trip tests
cover binary bytes, overwrite, failed save, undersized read buffer, malformed
filename and deletion. This does not migrate the entire virtual filesystem.

Run `python3 tests/portable-audio/test_backends.py` from the repository root
to verify profile selection and invalid combinations without invoking the linker.

## Host ABI audit

From the repository root, run
`python3 tools/audit_host_width.py > build/host-width.csv` with a Linux x64
GCC toolchain after creating the build directory. The report lists failed
translation units and pointer conversion warnings. Repeated diagnostics in
shared headers must be grouped by source location before estimating work.
Do not disable layout checks to obtain a successful build. The host_varargs
test uses the actual BOOT formatter with renamed symbols on GCC and Clang.
