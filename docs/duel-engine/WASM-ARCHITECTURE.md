# Web and desktop deployment

## Observed at 1a3c270

The README describes Chromium and an Electron shell for Windows, Linux and macOS. Both consume the Emscripten build. The native i386 path can serve as a regression reference. Treat basic play, complex chains, fusions and traps as separate evidence. This review did not run the game.

In tools/wasm_link.py the game and platform sources use GNU89 and GNU99 respectively. The build uses pthreads and PROXY_TO_PTHREAD. Preserve existing legacy flags. Compile new sources in a separate C17 object list with the same target, threading and ABI options. Keep warnings active there. Verify exact callback prototypes at the legacy wrapper. Do not cast an incompatible function pointer into a table.

Follow the pinned README for local inputs and FFmpeg prerequisites. Run `python3 tools/wasm_link.py`, then `make wasm-serve`. Check cross-origin isolation and SharedArrayBuffer before game startup. Record the browser, SDK, CPU, peak memory and first failing stage. Link success alone says nothing about duels.

## Proposed startup and persistence

1. The host resolves the user storage location. In a browser accept explicit folder or archive import. In Electron use a narrowly scoped picker with context isolation. Keep filesystem privileges outside the page.
2. platform/web/pre.js already handles assets, /saves/ms0 and texture packs under /mods. Stage card data separately under a proposed /cards root. Keep original assets read-only. Validate before exposing a generation to gameplay.
3. Build the manifest off the active path. Publish only after validation and persistence acknowledgement. Retain the previous generation until all sessions release it. Interrupted imports must reopen the previous generation.
4. Send progress and masked findings through a UI feature under platform/web/ui/features/. The UI submits choices against a revision. It never writes duel memory. Keep decoding, storage and JavaScript waits outside the simulation lock.
5. On reload verify generation, manifest and save compatibility. Offer explicit export. Test denied access, quota exhaustion, cold start and an interrupted sync.

platform/desktop/main.js selects a loopback port dynamically. Browser storage keyed by origin can appear empty after a port change. Before claiming persistence, test two launches with different ports. Prefer a desktop-managed stable application data directory and a restricted import/export adapter. Do not migrate or overwrite prior browser data automatically.
