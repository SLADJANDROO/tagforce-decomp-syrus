#!/usr/bin/env python3
"""Getter safety regression with local host ABI stubs, no shared build state."""
from pathlib import Path
import argparse
import platform
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--original",type=Path)
args=parser.parse_args()
if platform.machine() not in ("x86_64", "amd64"):
    raise SystemExit("SKIP x86-64 host ABI stub test")
with tempfile.TemporaryDirectory(prefix="tf1-offfield-bounds-") as temporary:
    binary=str(Path(temporary)/"bounds")
    subprocess.run(["cc","-std=c99","-Wall","-Wextra","-Werror","-ffunction-sections",
                    "-fdata-sections","-Wl,--gc-sections","-Iinclude","src/tf1_api.c",
                    "tests/test_offfield_operand_bounds.c","-o",binary],cwd=ROOT,check=True)
    subprocess.run([binary],check=True)
    if args.original:
        sys.path.insert(0,str(ROOT/"tools"))
        from audit_offfield_selection import audit
        result=audit(args.original)
        assert result["anchors"]==62 and result["registrations"]==3
        altered=Path(temporary)/"bad.prx"
        altered.write_bytes(b"incorrect reference")
        try:
            audit(altered)
        except ValueError:
            pass
        else:
            raise AssertionError("Wrong reference hash accepted")
        print("PASS original EU off-field selector: 62 exact anchors + three native registration records")
print("PASS off-field getter: absent/corrupt/count/ring bounds reject before native calls; inline/overflow references retained")
