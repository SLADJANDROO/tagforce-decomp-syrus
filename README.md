# Yu-Gi-Oh! GX Tag Force: decompilation and PC port

*Yu-Gi-Oh! GX Tag Force* (PSP, Konami 2006, ULUS-10136) decompiled back into C, and a port that runs it on a PC
with no emulator, reading the assets from **your own copy of the game**.

The port runs in three ways:

| Way | For | Needs |
|---|---|---|
| **Browser** (WebAssembly) | Windows, macOS, Linux | a Chromium-based browser |
| **Desktop app** (the same build in Electron) | Windows `.exe`, Linux `.AppImage`/`.deb`, macOS `.dmg` | Node.js to build it |
| **Native Linux** (32-bit x86 reference build) | Linux x86_64 | a 32-bit C toolchain |

The decompiled C is checked by recompiling it with the original compiler (Metrowerks `mwccpsp`) and comparing the
result byte for byte with the game. Matching is how the code is verified, not the end goal: the goal is readable,
portable C with the game logic (duel engine, story, menus) separated from the PSP platform layer.

> **Nothing of the game is in this repository**: no ISO, no code, no assets, no binaries. You provide the disc
> image, and everything built from it stays on your machine (see [Legal](#credits-and-legal)).

## Contents

1. [Status](#status)
2. [Before you start: your disc](#before-you-start-your-disc)
3. [Play in the browser](#play-in-the-browser)
4. [Desktop app](#desktop-app)
5. [Native Linux build](#native-linux-build)
6. [Controls, saves and options](#controls-saves-and-options)
7. [Mods](#mods-native-linux-build)
8. [Textures: export and patches](#textures-export-and-patches)
9. [Working on the decompilation](#working-on-the-decompilation)
10. [Repository layout and documentation](#repository-layout-and-documentation)
11. [Credits and legal](#credits-and-legal)

## Status

**Port.** Works: boot, title, menus, story mode, the tutorial, duels (draw, summon, attack, options window),
save and load, sound effects, music and movies. Not played through yet: a full duel with fusions, chains and traps,
and the whole story. The game code is compiled without optimisation for the browser (`-O0`), so a slow machine can
fall behind at high game speeds. If something breaks, open an issue with the steps to reproduce it.

**Decompilation.** Every module rebuilds byte-identical to the original; the few functions that do not match yet are
kept as assembly with their C under `NON_MATCHING` (that C is what the port uses).

| Module | What it is | Code matching | Functions matching |
|---|---|---|---|
| `BOOT` | runtime: init, main loop, VFS, scenes, sound, graphics, EHF animation, network, save data | 97.7% | 2177 / 2205 |
| `libduel_eng` | duel engine: rules, card effects, CPU player | 98.8% | 3424 / 3429 |
| `libduel_draw` | duel presentation | 98.6% | 1606 / 1609 |
| `libstory` | story mode | 99.8% | 675 / 676 |
| the other 19 gmodules | title, field map, shop, deck editor, duel scene, tutorials, card album, … | 100% | 3117 / 3117 |
| **total** | | **99.0%** | **10999 / 11036** |

Numbers from 2026-11-18 (`python3 tools/bytematch.py`). Per-file progress is in
[docs/progress.md](docs/progress.md); the project plan is in [AGENTS.md](AGENTS.md) and what comes next (mouse support, resolution changing) is in
[docs/ROADMAP.md](docs/ROADMAP.md).

## Before you start: your disc

Only the North American release is supported. Check your dump:

| File | Size | SHA-1 | MD5 |
|---|---|---|---|
| the disc image (ULUS-10136) | 701693952 | `2b0ec3ea6bc453c806e4633aeea4ae00287959d2` | `9c84d00f5a4c19c38c38b45ac1be3cff` |
| `PSP_GAME/SYSDIR/BOOT.BIN` inside it | | `88e20f66bffbd76fc1a0fde8533e99577cd1288d` | `929102ff4b1e3a2ff83b025bc100eed0` |

Every way of playing starts by extracting the disc and converting the game modules (Python 3.10+; `pycdlib` is the
only dependency). From the repository root, with your ISO anywhere on disk:

```sh
git clone https://github.com/SyrusKyury/tagforce-decomp.git
cd tagforce-decomp

python3 -m venv .venv && .venv/bin/pip install pycdlib
.venv/bin/python tools/extract_iso.py /path/to/your-disc.iso extracted
mkdir -p build/elf
python3 tools/prx2elf.py extracted/PSP_GAME/SYSDIR/BOOT.BIN build/elf/BOOT.elf
for p in extracted/PSP_GAME/USRDIR/gmodule/*.prx; do
  python3 tools/prx2elf.py "$p" "build/elf/$(basename "$p" .prx).elf"
done
```

`extracted/` and `build/` are gitignored, and so is every `*.iso`: never commit them.

## Play in the browser

Works on any OS. You need the [emsdk](https://emscripten.org/docs/getting_started/downloads.html) (the scripts look
for it in `~/opt/emsdk`, or set `EMSDK`), `git`, and the extraction step above.

```sh
source ~/opt/emsdk/emsdk_env.sh

# once: FFmpeg's Atrac3+ and H.264 decoders for wasm (music and movies); clones FFmpeg into build/ffmpeg
tools/wasm_ffmpeg.sh

# build the game for wasm (ends with "0 undefined, 0 duplicate"), then serve it
python3 tools/wasm_link.py
make wasm-serve
```

Open <http://localhost:8000/index.html>, choose your ISO in the page and play. The disc is read in place; nothing
is uploaded anywhere. Without `tools/wasm_ffmpeg.sh` the game still runs, but music and movies are silent.

Drop the ISO anywhere on the page or choose it with the button. The page follows your system's light or dark theme and has
these extras for playing and testing:

| Control | What it does |
|---|---|
| speed (1x, 2x, 4x, 8x) | fast-forward; music and sounds speed up with the game. Remembered between visits |
| instant text | shows whole dialogs at once instead of letter by letter |
| Tools menu: Save report, Dump memory | diagnostics to attach to an issue |
| Fullscreen | the game screen alone |

Notes:

- The page needs the `Cross-Origin-Opener-Policy` and `Cross-Origin-Embedder-Policy` headers (threads need
  `SharedArrayBuffer`). `make wasm-serve` sends them; a plain static host does not, and the page will say so.
- Saves live in the browser's storage (IndexedDB), per site address.
- Audio starts after your first key press or click (browser rule).
- `make wasm-browser` opens Chrome with remote debugging on port 9222, which is how an agent can drive the page.
- How it works, the pitfalls of the wasm ABI and the audio design: [docs/wasm.md](docs/wasm.md).

## Desktop app

The same page in an Electron window, so there is no browser, server or headers to deal with. Needs Node.js 18+ and
everything from [Play in the browser](#play-in-the-browser).

```sh
make desktop-run     # builds the page, installs Electron, opens the window
make desktop-dist    # installer for the OS you are on, in platform/desktop/dist
```

The installers are `.exe` (NSIS and portable) on Windows, `.AppImage` and `.deb` on Linux, `.dmg` and `.zip` on
macOS. Each OS has to build its own. **Do not publish the result:** the build contains the game modules converted
from your disc, so it is for your own use, like the ISO. Details in [platform/desktop/README.md](platform/desktop/README.md).

## Native Linux build

The original reference port, 32-bit x86 on Linux, using X11, OpenGL, ALSA and FreeType directly.

- `gcc` that builds 32-bit programs and the 32-bit X11, OpenGL, FreeType, ALSA and libpng libraries.
- Python 3.10+, `ffmpeg` (movies and music), and a TTF font (Liberation Sans or DejaVu Sans).

Arch Linux (and CachyOS, Manjaro, EndeavourOS), with `multilib` enabled:

```sh
sudo pacman -S gcc lib32-gcc-libs lib32-glibc lib32-libx11 lib32-mesa lib32-freetype2 lib32-alsa-lib \
  lib32-libpng ffmpeg ttf-liberation python
```

Debian/Ubuntu (package names vary between releases):

```sh
sudo dpkg --add-architecture i386 && sudo apt update
sudo apt install gcc-multilib libx11-dev:i386 libgl-dev:i386 libfreetype-dev:i386 libasound2-dev:i386 \
  libpng-dev:i386 ffmpeg fonts-liberation python3-venv
```

Then, after the extraction step:

```sh
make host-link                              # a few minutes the first time; prints "0 undefined, 0 duplicate"
TAGFORCE_ROOT=extracted build/host/tagforce
```

You do not need the matching toolchain just to play. Run `make host-link` again after a `git pull`.

There is also an experimental build on SDL3 (`TAGFORCE_HOST_BACKEND=sdl make host-link`, with the 32-bit SDL3
development libraries; use a throwaway `TAGFORCE_SAVE` the first time) and standalone host tests that need no game
data and run on Linux, Windows and macOS ([tests/portable-audio](tests/portable-audio/README.md)).
The CI workflow in `.github/workflows/` runs them.

## Controls, saves and options

In the browser and desktop app the defaults below can be changed from the **Controls** menu (keyboard and gamepad,
saved on the device; the left stick always moves the D-pad). While the game runs the top and bottom bars hide;
move the pointer to the top or bottom edge of the screen to bring them back.

| PSP | Keyboard |
|---|---|
| D-pad | arrow keys |
| ✕ (confirm) | `Z` |
| ○ (cancel) | `X` |
| △ (opens the duel menu) | `S` |
| □ | `A` |
| L / R | `Q` / `W` |
| START / SELECT | `Enter` / `Backspace` |

When the game asks for your name, type it and press `Enter` (`Esc` cancels).

The native Linux build keeps saves in `~/.local/share/tagforce/ms0` (the PSP memory stick) and reads these
environment variables:

| Variable | Default | What it does |
|---|---|---|
| `TAGFORCE_ROOT` | current directory | folder with the extracted disc (`PSP_GAME/` inside) |
| `TAGFORCE_SAVE` | `~/.local/share/tagforce/ms0` | save folder |
| `TAGFORCE_SCALE` | `2` | window size per PSP pixel (`3` = 1440×816) |
| `TAGFORCE_RENDER_SCALE` | `TAGFORCE_SCALE` | internal resolution per PSP pixel (`4` = 1920×1088): sharper 3D, and needed for HD texture mods |
| `TAGFORCE_MODS` | `mods` | folder with the mods |
| `TAGFORCE_AUDIO` | default ALSA device | ALSA device name, or `0` for no sound |
| `TAGFORCE_TTF` | Liberation Sans, then DejaVu Sans | font file for the in-game text |

## Mods (native Linux build)

Mods change only what you see, never the game code, and are off unless you install them. Each mod is a folder in
`mods/` (gitignored) holding a texture pack in
[PPSSPP's format](https://www.ppsspp.org/docs/reference/texture-replacement/) (`textures.ini` plus PNGs), so packs
made for the emulator work as they are. Without `mods/mods.txt` every folder is enabled in alphabetical order (the
first wins when two replace the same texture); to turn one off, remove it from `mods.txt` or move its folder out.
Packs with `hash = quick` in their `textures.ini` are not supported yet (`xxh32` and `xxh64` are).

```sh
# protagonist outfit: the "GXTagForce1-Houses Pack" (Ra, Obelisk, or the original Slifer redrawn in HD)
python3 tools/mod_houses.py ~/Downloads/"GXTagForce1-Houses Pack" Ra

# HD textures: the "Tag Force 1 HD" pack, with TCG (official) or anime card art; add --copy to not link the 1.5 GB
python3 tools/mod_hd.py ~/Downloads/"TAG FORCE 1 HD" official
```

HD textures only show at a higher internal resolution: on a 1080p screen use
`TAGFORCE_RENDER_SCALE=4 TAGFORCE_ROOT=extracted build/host/tagforce`. `TAGFORCE_TEXMOD_LOG=1` prints each replaced
texture and the name of each one with no replacement (the name a new pack would use).

## Textures: export and patches

Texture patches are [PPSSPP texture packs](https://www.ppsspp.org/docs/reference/texture-replacement/): a `.zip` with
a `textures.ini` and PNG files named by the hash of the texture they replace. The port finds a texture by that hash when
the game loads it and shows yours instead, so the packs made for the emulator work as they are, and a patch only holds
the textures it changes. Any size works (HD included); replacements are looked up at load time, nothing on the disc is
modified.

In the browser (and the desktop app) the **Textures** menu at the top of the page has:

| Item | What it does |
|---|---|
| Export textures in use | the textures the game has used so far, as a pack: PNG files plus `textures.ini`. Draw over the ones you want and keep only those in the zip: that is a patch |
| Install patch… | installs a texture pack (also one made for PPSSPP); it is stored in the browser and lists below with an on/off switch and a remove button. Reload the page and pick the disc again to apply a change |
| Extract all game images | every image and movie of the disc (about 17,000 PNG and 47 `.h264` videos, 330 MB) named like the game's files, to look at and draw over. It does not replace anything by itself: to patch, redraw the image and export it under its hash name from the first item |

The textures in use are saved the first time the game decodes each one, so they appear as you play (the title screen
first, then each menu, duel or story scene); a file that already exists is never replaced. Patches are limited by the
browser's memory (a pack of a few hundred MB is fine, the 1.5 GB HD pack is not); on the native Linux build use
`mods/` as described above. Set `TAGFORCE_ASSETS=0` to turn the extraction off.

On the native Linux build the same files are plain folders: `assets/textures` (textures in use) and `mods/<name>/` (a
pack unzipped), and `python3 tools/assets_export.py` writes `assets/export` (every image, 20 seconds). The first time
a movie plays there, its H.264 video is copied (not re-encoded) to `assets/movies/<name>.mp4`; replace it with a better
video of the same length and the game plays it. The browser build still plays movies from the disc.

The files are PNG, not AVIF or WebP: lossless, editable everywhere and fast to write while the game runs. Nothing here
is smaller than the original; the point is that every graphic is an ordinary file you can replace.

## Working on the decompilation

You need Linux x86_64 (WSL works), Python 3.10+, `curl`, your extracted disc, and the matching toolchain:

```sh
tools/setup_toolchain.sh   # wibo, mwccpsp 3.0.1 build 219, objdiff-cli in tools/ext/, pspdev in ~/opt/pspdev, .venv

make MODULE=BOOT check     # split with splat, compile src/BOOT, link, compare: prints MATCH
make check-all             # every module: 23 lines ending in MATCH
```

Decompiling a function:

1. Pick a range with no C: `MODULE=libduel_eng python3 tools/list_funcs.py --gaps`.
2. Read the asm (`tools/func_asm.sh func_XXXXXXXX`) and, if you have the Ghidra export, the pseudocode
   (`tools/decomp_view.py LO HI`).
3. Write the C in `src/<module>/<file>.c` with a `// @range LO-HI` header.
4. Name the functions in `symbols/<module>.txt` (`tools/sym_update.py`).
5. Compile and compare the file: `python3 tools/check_file.py <module> src/<module>/<file>.c`, and look at the
   differences with `tools/func_diff.sh src/<module>/<file>.c <function>`.
6. If a function will not match, keep it as asm (`// @asm LO-HI`) with its C under `#ifdef NON_MATCHING`.
7. `make MODULE=<module> verify` must print `ALL MATCH` before every commit.

Changes meant only for the port go in `platform/` or behind `#ifndef __MWERKS__`, so the matching build does not
change. The source shapes that make `mwccpsp` produce the original code are in
[CONTRIBUTING.md](CONTRIBUTING.md) and [docs/build.md](docs/build.md). AI coding agents must follow
[AGENTS.md](AGENTS.md).

## Repository layout and documentation

| Path | Contents |
|---|---|
| `src/<module>/` | reconstructed C, one file per contiguous range of the original |
| `include/` | headers: PSP SDK (`psp.h`), runtime subsystems, duel state (`duel.h`) |
| `symbols/<module>.txt` | names of functions and data (splat format); the source of truth for naming |
| `config/<module>.yaml` | splat configs, generated by `tools/splat_config.py` from the `.c` headers |
| `platform/pc/` | PSP firmware calls on the PC: window, GE → OpenGL, audio, files, movies, texture mods |
| `platform/web/` | the WebAssembly port: page, WebAudio, disc reader, Atrac3+ and H.264 through FFmpeg-wasm |
| `platform/desktop/` | Electron shell around the web build |
| `tools/` | ISO/PRX conversion, data formats (EHP, GIM, CIP), the matching build, the wasm build, progress |
| `tests/` | standalone host tests that need no game data |
| `docs/` | technical documentation (in Brazilian Portuguese) |
| `asm/`, `assets/`, `build/`, `extracted/`, `mods/`, `tools/ext/` | generated, downloaded or yours; gitignored |

| Document | Contents |
|---|---|
| [docs/wasm.md](docs/wasm.md) | the WebAssembly port: build, ABI pitfalls, audio, Atrac3+/H.264, saves |
| [docs/architecture.md](docs/architecture.md) | the BOOT runtime: init, main loop, scenes, module loader, VFS, graphics |
| [docs/gmodules.md](docs/gmodules.md) | each gmodule: entry point, state machine, data, dependencies |
| [docs/formats.md](docs/formats.md) | data formats: EHP, GIM, CIP/CPM, card database |
| [docs/build.md](docs/build.md) | the matching build and what `mwccpsp` does with each source shape |
| [docs/progress.md](docs/progress.md) | per-file progress and ranges still without C |
| [CONTRIBUTING.md](CONTRIBUTING.md) | how to contribute |

How the game itself is built: `PSP_GAME/SYSDIR/BOOT.BIN` is the runtime and loads modules on demand from
`USRDIR/gmodule/*.prx` (title, field, story, shop, deck, `duel_eng`, `duel_draw`, `duel_mgr`, …), which export
their functions by name. All of them are unencrypted relocatable PSP ELFs built with `MW MIPS C Compiler (2.4.1.01)`;
`tools/prx2elf.py` applies the relocations at `0x08804000` so the tools see a static ELF. Game data lives in EHP
archives, card images in CIP files, the card database in `duelsys/cardinfo_*.ehp` and audio in `psp_snddat.bin`.

## Credits and legal

Built on [splat](https://github.com/ethteck/splat), [spimdisasm](https://github.com/Decompollaborate/spimdisasm),
[wibo](https://github.com/decompals/wibo), the [decomp.me](https://decomp.me) compiler collection,
[objdiff](https://github.com/encounter/objdiff), [pspdev](https://github.com/pspdev/pspdev),
[Ghidra](https://github.com/NationalSecurityAgency/ghidra) with
[ghidra-allegrex](https://github.com/kotcrab/ghidra-allegrex), [Emscripten](https://emscripten.org),
[FFmpeg](https://ffmpeg.org) (LGPL, built locally for the browser), [Electron](https://www.electronjs.org), and
[ygo-tf-5-decomp](https://github.com/angelof-exe/ygo-tf-5-decomp). The decompilation started from
[thiago-cipitelli/tagforce-decomp](https://github.com/thiago-cipitelli/tagforce-decomp).

This is an unofficial fan project, not affiliated with or endorsed by Konami. Yu-Gi-Oh! is a trademark of its
respective owners. The repository contains no game code, assets or binaries: you need your own legally obtained
copy of the game, and anything built from it (the extracted files, the wasm build, the desktop installers) is for
your own use and must not be redistributed. The code and tools here are licensed under the
[GNU General Public License v3.0](LICENSE).
