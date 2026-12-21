#!/usr/bin/env python3
"""Static EU queue inventory checks; no shared build directory or emulator."""
import importlib.util
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("inventory", ROOT / "scripts/codex/inventory_native_queue.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
blob = (ROOT / "originals/gmodule/libduel_eng.prx").read_bytes()
result = module.inventory(blob)
assert result["section"] == {"name": ".text", "address": 0, "file_offset": 0x60, "size": 0xFA218}
assert result["direct_call_count"] == 146
special = [row for row in result["calls"] if row["nearby_lui_1020"]]
assert len(special) == 1 and special[0]["address"] == "0x200A0"
assert special[0]["delay_word"] == "0x304501FF"
assert special[0]["nearby_lui_1020"] == [{"address": "0x20078", "word": "0x3C031020"}]
# Gate evidence: the observer hook is downstream of the native card predicate.
# Positive +1FE9C sets v1; the default path leaves v1 zero and skips +200A0.
for address, expected in {0x1F324: 0x27BDFFE0, 0x1FD48: 0x104000D7,
                          0x1FD64: 0x00001821, 0x1FD74: 0x240419EF,
                          0x1FD78: 0x10440060, 0x1FE94: 0x10000021,
                          0x1FE9C: 0x24030001, 0x1FF1C: 0x10600062,
                          0x20078: 0x3C031020, 0x2009C: 0x8FA6001C}.items():
    assert struct.unpack_from("<I", blob, address + 0x60)[0] == expected, hex(address)
collector = module.inventory(blob, 0xB97F4)
assert {"0x1E45C", "0x1ED68"}.issubset(row["address"] for row in collector["calls"])
for invalid in (b"", blob[:-1], bytes([blob[0] ^ 1]) + blob[1:]):
    try:
        module.inventory(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("wrong/truncated binary accepted")
print("PASS static EU inventory: 146 queue JAL words, bounded Special candidate, hash mismatch rejection")
