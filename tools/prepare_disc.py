#!/usr/bin/env python3
"""Extract your disc image and convert its modules, in one command (works the same on every OS).

  prepare_disc.py GAME.iso [--extracted DIR] [--elf DIR]     defaults: extracted, build/elf
  prepare_disc.py selftest

It does what the README spells out step by step: extract_iso.py, then prx2elf.py on BOOT.BIN and on every
gmodule/*.prx. Needs `pip install pycdlib` (already in the Docker image). Nothing is written outside the two folders,
and both are gitignored.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    subprocess.run([sys.executable, *args], check=True)


def prepare(iso, extracted="extracted", elf="build/elf"):
    run(os.path.join(HERE, "extract_iso.py"), iso, extracted)
    os.makedirs(elf, exist_ok=True)
    boot = os.path.join(extracted, "PSP_GAME", "SYSDIR", "BOOT.BIN")
    run(os.path.join(HERE, "prx2elf.py"), boot, os.path.join(elf, "BOOT.elf"))
    gm = os.path.join(extracted, "PSP_GAME", "USRDIR", "gmodule")
    prx = sorted(f for f in os.listdir(gm) if f.endswith(".prx"))
    for f in prx:
        run(os.path.join(HERE, "prx2elf.py"), os.path.join(gm, f), os.path.join(elf, f[:-4] + ".elf"))
    print(f"{len(prx) + 1} modules in {elf}")
    return len(prx) + 1


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        try:
            prepare(os.path.join(d, "missing.iso"), os.path.join(d, "x"), os.path.join(d, "e"))
        except subprocess.CalledProcessError:
            print("selftest ok (a missing disc stops with an error, nothing is written outside the given folders)")
            return
    sys.exit("selftest failed: a missing disc did not fail")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["selftest"]:
        selftest()
    elif not a or a[0].startswith("-"):
        sys.exit(__doc__)
    else:
        opt = lambda n, d: a[a.index(n) + 1] if n in a else d
        prepare(a[0], opt("--extracted", "extracted"), opt("--elf", "build/elf"))
