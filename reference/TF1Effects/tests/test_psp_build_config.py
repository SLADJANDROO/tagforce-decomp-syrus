#!/usr/bin/env python3
"""Host-only regression for stale PSP objects when build flags change.

This runs Make with tiny stub rules; it never needs PSPDEV or Docker.
"""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

with tempfile.TemporaryDirectory(prefix="tf1-psp-build-config-") as temp:
    work = Path(temp)
    sdk = work / "sdk"
    (sdk / "lib").mkdir(parents=True)
    (work / "bin").mkdir()
    (work / "src").mkdir()
    shutil.copy2(ROOT / "Makefile.psp", work / "Makefile.psp")
    (work / "src" / "main.c").write_text("int main(void) { return 0; }\n")
    (work / "bin" / "psp-config").write_text(
        "#!/bin/sh\n"
        f"[ \"$1\" = '--pspsdk-path' ] && printf '%s\\n' '{sdk}'\n"
    )
    (work / "bin" / "psp-config").chmod(0o755)
    (sdk / "lib" / "build_prx.mak").write_text(
        "%.o: %.c\n"
        "\t@printf 'build\\n' >> build-log.txt\n"
        "\t@touch $@\n"
    )
    env = os.environ.copy()
    env["PATH"] = str(work / "bin") + os.pathsep + env.get("PATH", "")

    def build(image, swap, password, donor, db=0, image_donor=0):
        cmd = [
            "make", "-r", "-f", "Makefile.psp", "src/main.o",
            "ACTIVE_NEW_CARD_IDS=4661", "PREGENERATED_METADATA=1",
            f"IMAGE_PROBE={image}", f"IMAGE_SWAP_TEST={swap}",
            f"PASSWORD_PROBE={password}", f"PASSWORD_DONOR_TEST={donor}",
            f"CARD_DB_ENABLE={db}", f"IMAGE_NEW_CARD_DONOR={image_donor}",
        ]
        subprocess.run(cmd, cwd=work, env=env, check=True, stdout=subprocess.DEVNULL)
        return len((work / "build-log.txt").read_text().splitlines())

    assert build(1, 1, 0, 0) == 1, "initial image-only build must compile"
    assert build(1, 1, 0, 0) == 1, "same config must not recompile"
    assert build(0, 0, 1, 1) == 2, "image -> password must recompile"
    stamp = (work / "build" / ".tf1-psp-build-config").read_text()
    assert "IMAGE_PROBE=0" in stamp and "PASSWORD_PROBE=1" in stamp
    assert build(0, 0, 1, 1) == 2, "same password config must not recompile"
    assert build(1, 0, 1, 1) == 3, "combined modes must recompile"
    assert build(0, 0, 1, 1) == 4, "return to password-only must recompile"
    assert build(1, 0, 0, 0, 1, 1) == 5, "DB+H/M build must recompile"
    stamp = (work / "build" / ".tf1-psp-build-config").read_text()
    assert "CARD_DB_ENABLE=1" in stamp and "IMAGE_NEW_CARD_DONOR=1" in stamp
    assert build(1, 0, 0, 0, 1, 1) == 5, "unchanged DB+H/M flags must not rebuild"
    assert build(1, 0, 0, 0, 0, 0) == 6, "DB disable must recompile"

print("PSP build flag transitions invalidate stale objects: OK")
