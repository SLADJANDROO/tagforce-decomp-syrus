# Original binary provenance, scope and privacy

These files were **provided by the user** in the earlier upload `My PSP Project-selection(2)(2)(1).zip`. This handoff has copied them unchanged; no original game PRX was generated or altered. The original ZIP has SHA256 `1b103a14110bea9696f7b7dc1b9be6b9552d79728028847663977474d8edfebd`.

Included in BOTH handoff editions:
- All 22 `gmodule/*.prx` native modules in `originals/gmodule/` (unmodified extracted bytes).
- Original small `database/*` binary files in `originals/database/`.
- JSON SHA256 manifest: `originals/ORIGINAL_MODULE_SHA256.json` for all extracted files; full original archive listing in `originals/ORIGINAL_FULL_ASSET_INDEX.json`.

Included **ONLY in PRIVATE COMPLETE edition**:
- `originals/USER_SUPPLIED_ORIGINAL_SELECTION.zip`, an untouched byte-identical copy of the user-provided **227.9 MB** original selection archive. It contains `card/`, `database/`, `duel/`, `duelsys/`, `gmodule/`. Use `bash scripts/codex/unpack_original_assets.sh` to extract these under `originals/full_extract/` if required for resource research.

The most important file `originals/gmodule/libduel_eng.prx` is 1,470,794 bytes and has SHA256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`. Static MIPS checks in `tests/test_5g10_67_scoped.py` operate on this exact EU version.

**Not included / not present in user's original selection:** full game ISO, `EBOOT.PBP`, PPSSPP savestates/saves, live PPSSPP logs, precompiled TF1Effects PRX. The `TF1Effects.prx` must be built via `make all` with PSPDEV.

## Keep original assets private
These PRXs and game resource binaries may be copyrighted by their respective rightsholders. The bundle is for the user's private/local reverse-engineering workflow; **do not publish original game files in an open GitHub repository**. The `originals/.gitignore` file prevents accidental `git add` of these binary folders and archive. The smaller DEV edition is still private because it includes PRXs. If migrating to cloud Codex backed by a GitHub repository, separately arrange appropriate private access to reference files; a GitHub commit that excludes `originals/` cannot expose those bytes to remote Codex automatically.
