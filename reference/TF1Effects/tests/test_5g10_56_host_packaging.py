#!/usr/bin/env python3
"""5G10.56: catch package scripts inadvertently executed in PSPDEV container."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def test_host_stage_and_recipe():
    mf = (ROOT / "Makefile").read_text()
    pmf = (ROOT / "Makefile.psp").read_text()
    assert re.search(r"(?ms)^all:.*?(?=^package:).*?\$\(MAKE\) --no-print-directory stage-cards", mf)
    assert re.search(r"(?ms)^probe:.*?\$\(MAKE\) --no-print-directory stage-cards.*?(?=^prepare-metadata:)", mf)
    assert "stage_cards.py" not in pmf, "No Python staging may run in PSPDEV"
    assert "stage_cards.py" in mf and "stage-cards:" in mf
    with tempfile.TemporaryDirectory(prefix="tf1-5g1056-host-") as td:
        out = Path(td)
        shutil.copy2(ROOT / "Makefile", out / "Makefile")
        (out / "tools").mkdir()
        shutil.copy2(ROOT / "tools/stage_cards.py", out / "tools/stage_cards.py")
        shutil.copytree(ROOT / "cards", out / "cards")
        ex = Path("examples/5G10_53_vanilla_heroes/cards")
        shutil.copytree(ROOT / ex, out / ex)
        result = subprocess.run(["make", "--no-print-directory", "NATIVE_STANDBY_TRIGGER=0", "HERO_MULTI_EVENT_BATCH=0", "HERO_SYMBOLIC_EVENT_BATCH=0", "HERO_END_PHASE_BATCH=0", "stage-cards"],
                                cwd=out, text=True, capture_output=True)
        assert result.returncode == 0, result.stdout + result.stderr
        cards = out / "release/PSP/PLUGINS/TF1Effects/cards"
        for name in ("hero-avian", "hero-burstinatrix", "hero-clayman", "hero-sparkman"):
            assert {x.name for x in (cards / name).iterdir()} == {"card.toml", "effect.lua"}
        assert "[TF1CARDS] staged=" in result.stdout
        print("PASS: host make stage-cards builds 4 vanilla HERO fixtures")


if __name__ == "__main__":
    test_host_stage_and_recipe()
