#!/usr/bin/env python3
"""Local, hash-gated EU PRX direct-call inventory; never executes the binary.

This is an instruction-word search, not a control-flow or runtime proof.
Only .text is searched; relocation tables and data cannot become fake callers.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

EU_SHA256 = "6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
QUEUE = 0x49E40


def text_section(blob):
    if blob[:7] != b"\x7fELF\x01\x01\x01":
        raise ValueError("Expected ELF32 little-endian version 1")
    if len(blob) < 52 or struct.unpack_from("<H", blob, 18)[0] != 8:
        raise ValueError("Expected MIPS ELF")
    shoff = struct.unpack_from("<I", blob, 32)[0]
    entsize, count, names_index = struct.unpack_from("<HHH", blob, 46)
    if entsize != 40 or names_index >= count or shoff + entsize * count > len(blob):
        raise ValueError("Invalid section table")
    sections = [struct.unpack_from("<10I", blob, shoff + i * entsize) for i in range(count)]
    names_header = sections[names_index]
    names = blob[names_header[4]:names_header[4] + names_header[5]]
    for section in sections:
        end = names.find(b"\0", section[0])
        if end >= 0 and names[section[0]:end] == b".text":
            _, kind, flags, address, offset, size, *_ = section
            if kind != 1 or not flags & 4 or offset + size > len(blob) or size % 4:
                raise ValueError("Invalid executable .text section")
            return address, offset, size
    raise ValueError("Missing .text section")


def inventory(blob, target=QUEUE):
    digest = hashlib.sha256(blob).hexdigest()
    if digest != EU_SHA256:
        raise ValueError("Reference SHA256 mismatch; EU addresses must be independently validated")
    address, offset, size = text_section(blob)
    words = struct.unpack_from(f"<{size // 4}I", blob, offset)
    calls = []
    for index, word in enumerate(words):
        pc = address + index * 4
        # JAL uses PC+4 high bits; disk words are unrelocated module addresses.
        if word >> 26 != 3 or (((pc + 4) & 0xF0000000) | ((word & 0x03FFFFFF) << 2)) != target:
            continue
        prefixes = []
        for previous in range(max(0, index - 24), index):
            candidate = words[previous]
            if candidate >> 26 == 15 and ((candidate >> 21) & 31) == 0 and candidate & 0xFFFF == 0x1020:
                prefixes.append({"address": f"0x{address + previous * 4:X}",
                                 "word": f"0x{candidate:08X}"})
        calls.append({"address": f"0x{pc:X}", "file_offset": f"0x{offset + index * 4:X}",
                      "word": f"0x{word:08X}",
                      "delay_word": f"0x{words[index + 1]:08X}" if index + 1 < len(words) else None,
                      "nearby_lui_1020": prefixes})
    return {"evidence": "static instruction-word inventory", "sha256": digest,
            "section": {"name": ".text", "address": address, "file_offset": offset, "size": size},
            "target": f"0x{target:X}", "direct_call_count": len(calls), "calls": calls,
            "limitations": ["Direct aligned JAL words only; indirect calls are not enumerated.",
                            "Nearby LUI 0x1020 is a bounded 96-byte candidate search, not value-flow proof.",
                            "No admission, summon method, or runtime coverage is established."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", required=True, type=Path)
    parser.add_argument("--target", type=lambda value: int(value, 0), default=QUEUE)
    args = parser.parse_args()
    if args.target < 0 or args.target > 0xFFFFFFFF or args.target % 4:
        parser.error("target must be an aligned 32-bit address")
    try:
        result = inventory(args.original.read_bytes(), args.target)
    except (OSError, ValueError, struct.error) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
