#!/usr/bin/env python3
"""Hash-gated native G1 queue copy/admission boundaries, static only."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from inventory_native_queue import EU_SHA256, text_section

ANCHORS = {
    0x49CD4: 0x0C03DD91, 0x49CD8: 0x24050018,
    0x49DB0: 0xAE120014,
    0x49E8C: 0x0C0196B8, 0x49E90: 0x02203021,
    0x49E94: 0x50400007, 0x49E98: 0x00001021,
    0x49EA8: 0x0C0126EC, 0x49EAC: 0x00002021,
    0x49EB0: 0x24020001,
    0x4DE68: 0xAC40CE60, 0x4DE80: 0x2442C9E0,
    0x4DE88: 0x24A40300, 0x4DE8C: 0x0C03DD94,
    0x4DE90: 0x24060018, 0x4DEA4: 0x28610010,
    0x4DEA8: 0x10200007, 0x4DEAC: 0xAC43CE60,
    0x4DEB0: 0x26310001, 0x4DEB8: 0x8C42CE70,
    0x4DECC: 0x8C42CE70, 0x4DF0C: 0x0C03DD94,
    0x4DF10: 0x24060018, 0x4DF34: 0x8C44CE70,
    0x4DF3C: 0x00912023, 0x4DF40: 0xAC64CE70,
    0x4DFAC: 0x0C036EC3, 0x4DFB0: 0x96240000,
    0x4DFB4: 0x50400028, 0x4DFB8: 0x26100001,
    0x4DFF0: 0x0C03DD94, 0x4DFF4: 0x24060018,
    0x4E028: 0x0C03DD94, 0x4E02C: 0x24060018,
    0x4E054: 0xAC43CE70, 0x4E108: 0x0C013795,
    0x49C58: 0x24040014, 0x49C5C: 0x2405FFFF,
    0x49C60: 0x27A60024, 0x49C64: 0x2407000C,
    0x49C74: 0x0C03BEA0, 0x49C78: 0xA7B2002A,
    0xEFAD8: 0x0C03DD94, 0xEFADC: 0x02203021,
    0xEFAFC: 0x0C03DA2B, 0xEFB00: 0x27A40010,
    0xEFEE4: 0x9444C6D2, 0xEFEEC: 0x9445C6D4,
    0xEFEF4: 0x9443C6D6, 0xEFEFC: 0x9447C6D8,
    0xEFF0C: 0x9443C6DA, 0xEFF14: 0x9446C6DC,
    0xEFF1C: 0x0C0126EC, 0xEFF20: 0x00E23825,
}

def audit(blob):
    if hashlib.sha256(blob).hexdigest() != EU_SHA256:
        raise ValueError('Original EU SHA256 mismatch')
    address, offset, size = text_section(blob)
    for site, word in ANCHORS.items():
        if not address <= site < address + size:
            raise ValueError('Anchor outside text')
        if struct.unpack_from('<I', blob, offset + site - address)[0] != word:
            raise ValueError(f'Instruction mismatch at {site:#x}')
    # Dispatch table is data: map its own ELF section, never assume text offset.
    shoff = struct.unpack_from('<I', blob, 32)[0]
    count = struct.unpack_from('<H', blob, 48)[0]
    binding = None
    for index in range(count):
        section = struct.unpack_from('<10I', blob, shoff + index * 40)
        if section[3] <= 0x10A620 < section[3] + section[5]:
            binding = struct.unpack_from('<I', blob, section[4] + 0x10A620 - section[3])[0]
    if binding != 0xEFEE0:
        raise ValueError('Command14 dispatch binding mismatch')
    return dict(evidence='static original instructions, not game execution',
                sha256=EU_SHA256, anchors=len(ANCHORS), stride=24,
                pending='0x10C9E0', active='0x10CCE0',
                active_count='0x10CE60', pending_count='0x10CE70',
                promotion_limit=16, admission='0x65AE0', insert='0x49BB0',
                result='49E40 returns boolean, not a stable queue handle',
                deferred_command=dict(code=20, bytes=12, consumer='0xEFEE0', reinserts='0x49BB0'),
                limitations=['No global queue capacity proof.',
                             'No complete deferred-command lifecycle proof.',
                             'Raw queue addresses cannot identify persistent origin metadata.'])

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.original.read_bytes()), indent=2))
    except (OSError, ValueError, struct.error) as exc:
        parser.exit(1, f'ERROR: {exc}\n')
