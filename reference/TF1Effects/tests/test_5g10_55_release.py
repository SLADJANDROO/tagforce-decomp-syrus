#!/usr/bin/env python3
"""5G10.55: stage a real deployable card release, with no PSPDEV/Docker.

This specifically catches the 5G10.54 bug: make all excluded all four
named vanilla HERO fixture directories (only cards/[0-9]* was packaged).
"""
from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = {
    "hero-avian": 6310,
    "hero-burstinatrix": 6311,
    "hero-clayman": 6312,
    "hero-sparkman": 6313,
}

spec = importlib.util.spec_from_file_location("stage_cards", ROOT / "tools/stage_cards.py")
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


def verify_release():
    with tempfile.TemporaryDirectory(prefix="tf1-5g1055-") as td:
        output = Path(td) / "release/cards"
        staged = module.stage_cards(ROOT, output, include_heroes=True, lua_engine=True)
        ids = dict((folder, cid) for cid, folder in staged)
        assert len(staged) >= 6, staged
        for name, cid in SAMPLES.items():
            assert ids[name] == cid
            assert set(x.name for x in (output / name).iterdir()) == {"card.toml", "effect.lua"}
            text = (output / name / "card.toml").read_text()
            assert re.search(rf"(?m)^id\s*=\s*{cid}\s*$", text), name
            lua = (output / name / "effect.lua").read_text()
            assert "card_id" not in lua, name
        for name in ("4661", "4665"):
            assert "card.toml" in [f.name for f in (output / name).iterdir()]
            assert "README.md" not in [f.name for f in (output / name).iterdir()]
            assert "cardh.gim" in [f.name for f in (output / name).iterdir()]
        # The vanilla-fixture profile is scoped: excluded when flag is false.
        other = Path(td) / "standalone/cards"
        normal = module.stage_cards(ROOT, other, include_heroes=False, lua_engine=True)
        assert len(normal) >= 2, normal
        assert not (other / "hero-avian").exists()
        # The default, flag-free make all profile selects the HERO fixture mode.
        mf = (ROOT / "Makefile").read_text()
        sub = (ROOT / "Makefile.psp").read_text()
        assert re.search(r"(?m)^VANILLA_HERO_BATCH\s*\?=\s*1\s*$", mf)
        assert "tools/stage_cards.py --project ." in mf
        assert "--include-heroes $(VANILLA_HERO_BATCH)" in mf
        assert "--lua-engine $(LUA_ENGINE)" in mf
        assert "tools/stage_cards.py" not in sub, "PSPDEV container must not need Python"
        print("PASS: deployable release contains 4 named vanilla HERO scripts and 2 custom cards")


def verify_fail_closed():
    with tempfile.TemporaryDirectory(prefix="tf1-5g1055-neg-") as td:
        project = Path(td) / "project"
        (project / "cards").mkdir(parents=True)
        fixture = project / "examples/5G10_53_vanilla_heroes/cards"
        fixture.mkdir(parents=True)
        original = ROOT / "examples/5G10_53_vanilla_heroes/cards"
        for src in original.iterdir():
            if src.is_dir():
                shutil.copytree(src, fixture / src.name)
        out = Path(td) / "out/cards"
        module.stage_cards(project, out, True, True)
        assert (out / "hero-avian").exists()
        # Duplicate card id under a second, differently named TOML directory.
        duplicate = project / "cards/second-avian"
        duplicate.mkdir()
        (duplicate / "card.toml").write_text('schema_version=2\nid=6310\nmode="vanilla_effect"\n')
        (duplicate / "effect.lua").write_text("return effect {}\n")
        try:
            module.stage_cards(project, out, True, True)
        except module.StageError as e:
            assert "Card id 6310" in str(e)
        else:
            raise AssertionError("duplicate ID accepted")
        assert (out / "hero-avian").exists(), "failed staging must preserve previous release"
        shutil.rmtree(duplicate)
        mismatch = project / "cards/6314"
        mismatch.mkdir()
        (mismatch / "card.toml").write_text('schema_version=2\nid=6310\n')
        try:
            module.stage_cards(project, out, True, True)
        except module.StageError as e:
            assert "disagrees" in str(e)
        else:
            raise AssertionError("numeric folder mismatch accepted")
        shutil.rmtree(mismatch)
        (fixture / "hero-avian/effect.lua").unlink()
        try:
            module.stage_cards(project, out, True, True)
        except module.StageError as e:
            assert "requires an effect.lua" in str(e)
        else:
            raise AssertionError("missing test effect accepted")
        shutil.copy2(original / "hero-avian/effect.lua", fixture / "hero-avian/effect.lua")
        avian_manifest = fixture / "hero-avian/card.toml"
        avian_manifest.write_text(
            avian_manifest.read_text()
            + '\n' + 'description = """' + '\n'
            + 'id = 5000  # description text, not a second root id' + '\n'
            + '"""' + '\n'
        )
        module.stage_cards(project, out, True, True)
        assert (out / "hero-avian/card.toml").exists()
        print("PASS: duplicate ID, numeric mismatch and missing Lua fail closed; multiline text safe")


def verify_actual_recipe():
    # Smoke-test the same CLI used by the PSP package recipe, without Docker.
    with tempfile.TemporaryDirectory(prefix="tf1-5g1055-cli-") as td:
        output = Path(td) / "cards"
        cmd = [sys.executable, str(ROOT / "tools/stage_cards.py"),
               "--project", str(ROOT), "--output", str(output),
               "--include-heroes", "1", "--lua-engine", "1"]
        r = subprocess.run(cmd, check=True, capture_output=True, text=True)
        assert "[TF1CARDS] staged=" in r.stdout
        assert len(list(output.iterdir())) >= 6
        assert all((output / d / "effect.lua").is_file() for d in SAMPLES)
        print("PASS: real release-packaging CLI works without Docker")


if __name__ == "__main__":
    verify_release()
    verify_fail_closed()
    verify_actual_recipe()
