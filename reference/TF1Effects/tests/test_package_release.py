#!/usr/bin/env python3
"""Release privacy and reproducibility regression, confined to a temp project."""
import importlib.util
import json
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package_release", ROOT / "scripts/codex/package_release.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def write(root, name, data=b"source\n"):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


with tempfile.TemporaryDirectory(prefix="tf1-package-test-") as temporary:
    project = Path(temporary) / "project"
    project.mkdir()
    build_inputs = {"coverage/native_registration_review.csv",
                    "research/effect_map_tf1_eu.csv", "research/registration_records_tf1_eu.csv",
                    "vendor/lua54/SOURCE_SHA256", "src/lua/tf1_collections.lua", "exports.exp"}
    for name in ("Makefile", "Makefile.psp", "src/main.c", "config/plugin.ini", "vendor/lua54/Makefile", "scripts/codex/psp_objdump_readonly.sh", *build_inputs):
        write(project, name)
    for hero in module.HEROES:
        for name in ("card.toml", "effect.lua"):
            write(project, (module.PLUGIN / "cards" / hero / name).as_posix())
    private = b"PRIVATE_SENTINEL_NEVER_PACKAGE"
    for name in ("originals/gmodule/libduel_eng.prx", "originals/notes.md", "GAME.ISO", "game.cSo",
                 "src/game.CHd", "src/game.ISO.txt", "src/old.ZIP", "src/game.PRX.c",
                 "src/savedata/test.txt", ".codex/config.toml", "build/private.txt",
                 "cards/4661/cardh.gim", "release/PSP/PLUGINS/TF1Effects/cards/hero-avian/cardh.gim",
                 "release/PSP/PLUGINS/TF1Effects/user.ini", "unrelated-directory/secret.txt"):
        write(project, name, private)
    archive_path = module.package(project)
    first = archive_path.read_bytes()
    assert module.package(project).read_bytes() == first, "ZIP output must be deterministic"
    with zipfile.ZipFile(archive_path) as archive:
        names = set(archive.namelist())
        assert {"Makefile", "Makefile.psp", "src/main.c", "vendor/lua54/Makefile"} <= names
        assert archive.getinfo("scripts/codex/psp_objdump_readonly.sh").external_attr >> 16 & 0o111
        assert build_inputs <= names, "Host metadata and offline Lua build inputs must survive packaging"
        assert len([name for name in names if name.startswith(str(module.PLUGIN / "cards"))]) == 10
        for name in names:
            assert private not in archive.read(name), name
        manifest = json.loads(archive.read("PACKAGE_MANIFEST.json"))
        assert manifest["built_plugin_included"] is False
        assert any("GIM artwork" in note for note in manifest["omissions"])
        assert set(manifest["files"]) == names - {"PACKAGE_MANIFEST.json"}
    write(project, "build/TF1Effects.prx", b"own-plugin")
    write(project, str(module.PLUGIN / "TF1Effects.prx"), b"own-plugin")
    built = module.package(project, "with-plugin.zip", True)
    with zipfile.ZipFile(built) as archive:
        assert archive.read("build/TF1Effects.prx") == b"own-plugin"
        assert archive.read(str(module.PLUGIN / "TF1Effects.prx")) == b"own-plugin"
    write(project, str(module.PLUGIN / "TF1Effects.prx"), b"stale-plugin")
    try:
        module.package(project, "mismatch.zip", True)
    except ValueError:
        pass
    else:
        raise AssertionError("Mismatched staged plugin accepted")
    symlink = project / "src/leak.txt"
    symlink.symlink_to(project / "originals/notes.md")
    try:
        module.package(project)
    except ValueError as exc:
        assert "Symlink refused" in str(exc)
    else:
        raise AssertionError("Source symlink accepted")
    assert archive_path.read_bytes() == first, "Failed package must preserve previous ZIP"
    symlink.unlink()
    (project / "docs").symlink_to(project / "originals", target_is_directory=True)
    try:
        module.package(project)
    except ValueError:
        pass
    else:
        raise AssertionError("Directory symlink accepted")
    for name in ("../private.zip", "/tmp/private.zip", "package.tar"):
        try:
            module.package(project, name)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsafe archive name accepted")
print("PASS release ZIP: deterministic, Makefile root + five HERO, private sentinels excluded, symlinks/mismatch rejected")
