#!/usr/bin/env python3
"""Independent static/host regression; no shared build directory or PPSSPP."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from audit_hand_exchange import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path)
    parser.add_argument("--rea-evidence", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="tf1-hand-exchange-") as temporary:
        executable = str(Path(temporary) / "contract")
        subprocess.run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-DTF1_HOST_TEST",
                        "-Iinclude", "src/tf1_resolution_inputs.c", "tests/test_hand_exchange_contract.c",
                        "-o", executable], cwd=ROOT, check=True)
        subprocess.run([executable], check=True)
    # Range-reduction arithmetic is monotonic: extreme RNG outputs bound all
    # intervening 15-bit values. No RNG-distribution/runtime claim is made.
    for count in range(1, 81):
        assert (0 * count) >> 15 == 0
        assert ((32767 * count) >> 15) < count
    if args.original:
        print(json.dumps(audit(args.original, args.rea_evidence), sort_keys=True))
        with tempfile.TemporaryDirectory(prefix="tf1-hand-exchange-hash-") as temporary:
            altered = Path(temporary) / "bad.prx"
            altered.write_bytes(b"wrong EU reference")
            try:
                audit(altered)
            except ValueError:
                pass
            else:
                raise AssertionError("Wrong reference hash accepted")
    print("PASS host-only hand/exchange: both controllers/players, bounds, empty zones, no implicit LP/15-card cost")


if __name__ == "__main__":
    main()
