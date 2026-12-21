#!/usr/bin/env python3
"""Host-only trace assertions; does not emulate PSP or prove summon method flags."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="tf1-summon-") as temp:
    out = Path(temp) / "test"
    args = ["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-O2", "-Iinclude",
            "-DTF1_HOST_TEST=1", "-DTF1_FUSION_TRIGGER_PROBE=1",
            "-DTF1_LUA_COST_V1=1", "-DTF1_SUMMON_EVENT_TRACE=1",
            "src/tf1_fusion_trigger_probe.c", "tests/test_tf1_native_summon_trace.c",
            "-o", str(out)]
    subprocess.run(args, cwd=root, check=True)
    subprocess.run([str(out)], cwd=root, check=True)
    # A separate build without the probe must preserve the old C wiring.
    args_no_trace = ["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-O2", "-Iinclude",
                     "-DTF1_HOST_TEST=1", "-DTF1_FUSION_TRIGGER_PROBE=1",
                     "src/tf1_fusion_trigger_probe.c", "tests/test_tf1_fusion_trigger_probe.c",
                     "-o", str(out)]
    subprocess.run(args_no_trace, cwd=root, check=True)
    subprocess.run([str(out)], cwd=root, check=True)
print("5G10.7 native Group1 snapshot + no-trace regression PASS")
