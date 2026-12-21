#!/usr/bin/env python3
"""Build a deterministic source/release ZIP using a source-file allowlist.

Private references, emulator profiles, archives and historical card artwork
are deliberately absent. Output is confined to build/distributions/.
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from stage_cards import effect_files, StageError

SOURCE_DIRS = {"src", "include", "tools", "scripts", "tests", "docs", "examples",
               "cards", "vendor", "research", "coverage", "probes"}
TEXT_SUFFIXES = {".c", ".h", ".hpp", ".s", ".py", ".sh", ".lua", ".toml", ".md",
                 ".txt", ".csv", ".json", ".inc", ".exp", ".patch", ".diff", ".html"}
SOURCE_NAMES = {"Makefile", "Makefile.psp", "LICENSE", "LICENSE.PSPModBase",
                "UPSTREAM_README", "UPSTREAM_URL", "SOURCE_SHA256", ".gitignore"}
PRIVATE_DIRS = {"originals", "savedata", "ppsspp_state", "ppsspp-profile", "profiles",
                ".git", ".codex", ".agents", ".aws", "__pycache__"}
PRIVATE_SUFFIXES = {".iso", ".cso", ".chd", ".pbp", ".elf", ".prx", ".bin", ".gim",
                    ".zip", ".7z", ".rar", ".tar", ".gz", ".xz", ".zst", ".o"}
HEROES = ("hero-avian", "hero-burstinatrix", "hero-clayman", "hero-sparkman", "hero-wildheart")
PLUGIN = Path("release/PSP/PLUGINS/TF1Effects")


def source_allowed(relative):
    return (not any(part.lower() in PRIVATE_DIRS or (part.startswith(".") and part != ".gitignore")
                    for part in relative.parts)
            and not any(suffix.lower() in PRIVATE_SUFFIXES for suffix in relative.suffixes)
            and (relative.name in SOURCE_NAMES or relative.suffix.lower() in TEXT_SUFFIXES))


def checked_bytes(project, relative):
    path = project / relative
    for component in (path, *path.parents):
        if component == project:
            break
        if component.is_symlink():
            raise ValueError(f"Symlink refused: {relative}")
    if not path.is_file():
        raise ValueError(f"Required file missing: {relative}")
    return path.read_bytes()


def collect(project, include_prx=False):
    files = {}
    for path in sorted(project.iterdir()):
        relative = path.relative_to(project)
        if path.name in SOURCE_DIRS:
            if path.is_symlink():
                raise ValueError(f"Symlink refused: {relative}")
            if not path.is_dir():
                continue
            for directory, dirs, names in os.walk(path, followlinks=False):
                for name in list(dirs):
                    child = Path(directory) / name
                    if child.is_symlink():
                        raise ValueError(f"Symlink refused: {child.relative_to(project)}")
                    if name.lower() in PRIVATE_DIRS or name.startswith("."):
                        dirs.remove(name)
                for name in sorted(names):
                    candidate = (Path(directory) / name).relative_to(project)
                    if source_allowed(candidate):
                        files[candidate.as_posix()] = checked_bytes(project, candidate)
        elif source_allowed(relative) and (path.is_file() or path.is_symlink()):
            files[relative.as_posix()] = checked_bytes(project, relative)
    files["config/plugin.ini"] = checked_bytes(project, Path("config/plugin.ini"))
    # Ship the active staged authoring files; never copy arbitrary release data.
    staged = project / PLUGIN / "cards"
    if staged.is_symlink():
        raise ValueError("Symlink refused: release cards")
    for folder in sorted(staged.iterdir()):
        if folder.is_symlink():
            raise ValueError(f"Symlink refused: {folder.relative_to(project)}")
        if folder.is_dir() and not folder.name.startswith("."):
            try:
                scripts = effect_files(folder)
            except StageError as exc:
                raise ValueError(str(exc)) from exc
            for name in ["card.toml", *scripts]:
                relative = folder.relative_to(project) / name
                if (project / relative).exists() or (project / relative).is_symlink():
                    files[relative.as_posix()] = checked_bytes(project, relative)
    for hero in HEROES:
        relative = PLUGIN / "cards" / hero / "card.toml"
        if relative.as_posix() not in files:
            raise ValueError(f"Active HERO missing: {relative}")
        if not effect_files(staged / hero):
            raise ValueError(f"Active HERO effect missing: {hero}")
    for name in ("Makefile", "Makefile.psp"):
        if name not in files:
            raise ValueError(f"Required root file missing: {name}")
    files[(PLUGIN / "plugin.ini").as_posix()] = checked_bytes(project, Path("config/plugin.ini"))
    if include_prx:
        built = checked_bytes(project, Path("build/TF1Effects.prx"))
        staged_prx = checked_bytes(project, PLUGIN / "TF1Effects.prx")
        if built != staged_prx:
            raise ValueError("Built and staged TF1Effects.prx differ; run make all")
        files["build/TF1Effects.prx"] = built
        files[(PLUGIN / "TF1Effects.prx").as_posix()] = built
    return files


def package(project, filename="TF1Effects-source.zip", include_prx=False):
    project = Path(project).absolute()
    if project.is_symlink():
        raise ValueError("Project root must not be a symlink")
    if Path(filename).name != filename or not filename.endswith(".zip"):
        raise ValueError("Archive name must be a simple .zip filename")
    files = collect(project, include_prx)
    manifest = {
        "format": 1, "built_plugin_included": include_prx,
        "omissions": ["All original game binaries, game images, archives and emulator saves/configuration.",
                      "All GIM artwork, including historical custom cards 4661/4665; provenance is not established for redistribution.",
                      "Private-reference tests require the user's original EU files supplied separately."],
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    files["PACKAGE_MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    output = project / "build/distributions"
    for path in (project / "build", output):
        if path.is_symlink():
            raise ValueError(f"Output symlink refused: {path}")
    output.mkdir(parents=True, exist_ok=True)
    destination = output / filename
    if destination.is_symlink():
        raise ValueError("Archive destination symlink refused")
    descriptor, temporary = tempfile.mkstemp(prefix=".tf1-package-", suffix=".zip", dir=output)
    os.close(descriptor)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for name, data in sorted(files.items()):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
                archive.writestr(info, data, compresslevel=9)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--name", default="TF1Effects-source.zip")
    parser.add_argument("--include-prx", action="store_true")
    args = parser.parse_args()
    try:
        destination = package(args.project, args.name, args.include_prx)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(destination)


if __name__ == "__main__":
    main()
