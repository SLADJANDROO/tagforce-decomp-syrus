# Desktop (Electron)

The browser build in a native window, for Windows (`.exe`), Linux (`.AppImage`/`.deb`) and macOS (`.dmg`).
Nothing of the game is packaged: on start the page asks for your own disc image, as in the browser.

    make desktop         # wasm build -> platform/desktop/web, npm install
    make desktop-run     # opens the window
    make desktop-dist    # installers for the current OS in platform/desktop/dist

    cd platform/desktop && npm install && npm run dist:win     # or dist:linux, dist:mac; needs build/web, see below

`npm run dist:*` copies `build/web` (made by `make wasm-web`, in the Docker container on Windows) into `web/` with
`copy-web.js`, then runs electron-builder for that target. Step by step for Windows: the README of the repository.

Each OS builds its own installer (electron-builder cannot cross-build macOS from Linux).

**Do not publish the installers.** `build/web/tagforce.data` is made from the game modules of your disc image
(`build/elf`), so the package contains game code: it is for your own use, like the ISO. The repository stays free of any
game binary, and so there is no CI that builds it.
