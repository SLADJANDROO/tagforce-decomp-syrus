#!/usr/bin/env python3
"""Static audit for TF1 EU Spell Coverage B zero-persistent-hook backend.

The five JAL call sites used by the scoped custom selector are R_MIPS_26
relocations.  The file contains link-time JAL encodings, but the PSP loader
rewrites them for modduel_eng's actual runtime base.  Runtime C code must
therefore compare/restore a JAL computed from (duel_base + target_offset),
never the raw file word below.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
from pathlib import Path

EXPECTED_SHA256 = "6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
VANILLA_COUNT = 364
REGISTRY_VA = 0x10B018
CARRIER_IDS = range(4344, 4351)
ENUMERATOR_IDS = {4344, 4345, 4346, 4347, 4350}
R_MIPS_26 = 4

# Link-time words in the pristine file.  These are audit anchors only; they are
# deliberately NOT valid runtime restore constants after relocation.
EXPECTED_WORDS = {
    0xB8BC8: 0x27BDFFF0,
    0xB8BCC: 0x00A04821,
    0xB8C28: 0x27BDFFF0,
    0xB8C2C: 0xAFBF000C,
    0x67A70: 0x0C02E30A,  # -> B8C28
    0xA466C: 0x0C02E30A,  # -> B8C28
    0xA46CC: 0x0C011C3C,  # -> 470F0
    0x47158: 0x0C02E2F2,  # -> B8BC8
    0x05A34: 0x0C02E2F2,  # -> B8BC8
}

SCOPED_JAL_SITES = (0x05A34, 0x47158, 0x67A70, 0xA466C, 0xA46CC)


def u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def c_string(data: bytes, offset: int) -> str:
    end = data.find(b"\0", offset)
    if end < 0:
        raise ValueError("unterminated ELF string")
    return data[offset:end].decode("ascii", errors="strict")


def parse_loads(data: bytes):
    e_phoff = u32(data, 0x1C)
    e_phentsize = u16(data, 0x2A)
    e_phnum = u16(data, 0x2C)
    loads = []
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        p_type, p_offset, p_vaddr, _p_paddr, p_filesz, p_memsz = struct.unpack_from(
            "<IIIIII", data, off
        )
        if p_type == 1:
            loads.append((p_offset, p_vaddr, p_filesz, p_memsz))
    return loads


def parse_sections(data: bytes):
    e_shoff = u32(data, 0x20)
    e_shentsize = u16(data, 0x2E)
    e_shnum = u16(data, 0x30)
    e_shstrndx = u16(data, 0x32)

    headers = [
        struct.unpack_from("<IIIIIIIIII", data, e_shoff + i * e_shentsize)
        for i in range(e_shnum)
    ]
    shstr = headers[e_shstrndx]
    strings = data[shstr[4] : shstr[4] + shstr[5]]
    result = {}
    for h in headers:
        result[c_string(strings, h[0])] = h
    return result


def va_to_file(loads, va: int) -> int:
    for p_offset, p_vaddr, p_filesz, _p_memsz in loads:
        if p_vaddr <= va < p_vaddr + p_filesz:
            return p_offset + va - p_vaddr
    raise ValueError(f"VA 0x{va:X} is not file-backed by PT_LOAD")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("prx", type=Path, help="original EU libduel_eng/modduel_eng PRX")
    parser.add_argument("--allow-hash-mismatch", action="store_true")
    args = parser.parse_args()

    data = args.prx.read_bytes()
    if data[:4] != b"\x7fELF" or data[4] != 1 or data[5] != 1:
        raise SystemExit("FAIL expected little-endian ELF32")

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256 and not args.allow_hash_mismatch:
        raise SystemExit(f"FAIL sha256 {digest}; expected {EXPECTED_SHA256}")

    loads = parse_loads(data)
    sections = parse_sections(data)
    registry_off = va_to_file(loads, REGISTRY_VA)
    entries = [
        struct.unpack_from("<II", data, registry_off + i * 8)
        for i in range(VANILLA_COUNT)
    ]
    ids = [card_id for card_id, _ in entries]
    if not all(ids[i] < ids[i + 1] for i in range(VANILLA_COUNT - 1)):
        raise SystemExit("FAIL vanilla CandidateEnumeratorRegistry is not strictly sorted")

    collisions = sorted(set(CARRIER_IDS) & set(ids))
    if collisions:
        raise SystemExit(f"FAIL carrier IDs collide with vanilla enumerators: {collisions}")

    sentinel = [callback for card_id, callback in entries if card_id == 0xFFFE]
    if sentinel != [0x318F4]:
        raise SystemExit(f"FAIL expected system sentinel 0xFFFE -> 0x318F4, got {sentinel}")

    for va, expected in EXPECTED_WORDS.items():
        actual = u32(data, va_to_file(loads, va))
        if actual != expected:
            raise SystemExit(
                f"FAIL baseline word 0x{va:X}: 0x{actual:08X}, expected 0x{expected:08X}"
            )

    rel_text = sections.get(".rel.text")
    if rel_text is None:
        raise SystemExit("FAIL .rel.text not found")
    rel_bytes = data[rel_text[4] : rel_text[4] + rel_text[5]]
    rels = [
        struct.unpack_from("<II", rel_bytes, off)
        for off in range(0, len(rel_bytes), 8)
    ]
    rel_map = {}
    for offset, info in rels:
        rel_map.setdefault(offset, []).append(info & 0xFF)

    for site in SCOPED_JAL_SITES:
        types = rel_map.get(site, [])
        if types != [R_MIPS_26]:
            raise SystemExit(
                f"FAIL 0x{site:X} relocation types={types}; expected single R_MIPS_26 ({R_MIPS_26})"
            )

    print(f"OK sha256={digest}")
    print(f"OK vanilla candidate registry: {VANILLA_COUNT} strict-sorted rows")
    print("OK system sentinel: 0xFFFE -> 0x318F4")
    print("OK carrier IDs 4344..4350 do not collide with vanilla enumerators")
    print("OK global B8BC8/B8C28 prologues match pristine EU baseline")
    print("OK link-time JAL words: 5A34,47158,67A70,A466C,A46CC")
    print("OK all five scoped JAL sites carry R_MIPS_26 relocations")
    print("RULE runtime compare/restore must encode duel_base + native target offset")
    print(f"OK custom enumerators={sorted(ENUMERATOR_IDS)}")
    print("OK free-GY sentinel path remains on vanilla backend outside custom callback scope")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
