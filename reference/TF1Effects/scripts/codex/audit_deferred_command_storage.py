#!/usr/bin/env python3
"""Static EU command staging/readback proof, with exact external import boundary."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from inventory_native_queue import EU_SHA256, text_section

ANCHORS = {
    0xF68C0:0x00809821, 0xF68C4:0x00A09021,
    0xF68CC:0x0C03EF24, 0xF68D4:0x0C03EF28,
    0xF68E4:0x0C03E89E, 0xF68E8:0x24060100,
    0xF68F0:0xA3A20024, 0xF68F4:0x0C03C132,
    0xF68F8:0x96640000, 0xF6908:0x10820012,
    0xF694C:0x10000023, 0xF6950:0x00001021,
    0xF69A8:0x02602821, 0xF69AC:0x26240010,
    0xF69C0:0x02403021, 0xF69C4:0x0C03E8A2,
    0xF69C8:0xAFB2002C, 0xF69CC:0x2645000C,
    0xF69D0:0x0C03F216, 0xF69D4:0x26240004,
    0xF69D8:0x24020001,
    0xF6A10:0x0C03F21A, 0xF6A34:0x0C03E8A2,
    0xF6A38:0x24060104, 0xF6A40:0x2A020004,
    0xF6A4C:0x0C03D9B2, 0xF6A54:0x04430003,
    0xF6A60:0x00001021, 0xF6A84:0x0C03E8A2,
    0xF6A88:0x24060104, 0xF6A8C:0x8E06000C,
    0xF6A94:0x0C03E8A2, 0xF6A98:0x26050010,
    0xF6A9C:0x8E02000C,
}

def audit(blob):
    if hashlib.sha256(blob).hexdigest() != EU_SHA256:
        raise ValueError('Original EU SHA256 mismatch')
    shoff = struct.unpack_from('<I',blob,32)[0]
    count = struct.unpack_from('<H',blob,48)[0]
    sections = [struct.unpack_from('<10I',blob,shoff+40*i) for i in range(count)]
    def read(address, size):
        for section in sections:
            if section[1] != 8 and section[3] <= address and address+size <= section[3]+section[5]:
                return blob[section[4]+address-section[3]:section[4]+address-section[3]+size]
        raise ValueError('Unmapped data address')
    text_section(blob)
    for site,word in ANCHORS.items():
        if struct.unpack('<I',read(site,4))[0] != word:
            raise ValueError(f'Instruction mismatch at {site:#x}')
    # PSP import record: name/version/attributes/entry length/variable count/
    # function count/NID table/function stubs/variable stubs.
    name,version,attrs,length,nvars,nfuncs,nids,stubs,vstubs = struct.unpack('<IHHBBHIII',read(0xFC934,24))
    if (version,attrs,length,nvars,nfuncs,stubs)!=(0x48,1,6,2,1246,0xFA218):
        raise ValueError('Unexpected PSP import descriptor')
    if read(name,9)!=b'libehsys\0':
        raise ValueError('Unexpected import library')
    imports={}
    for address,nid in ((0xFC858,0x0CEF10F0),(0xFC868,0x82249188)):
        index=(address-stubs)//8
        if not 0 <= index < nfuncs or struct.unpack('<I',read(nids+4*index,4))[0]!=nid:
            raise ValueError('Import NID mismatch')
        if read(address,8)!=struct.pack('<II',0x03E00008,0):
            raise ValueError('Unexpected import stub')
        imports[f'0x{address:X}']={'library':'libehsys','nid':f'0x{nid:08X}','index':index}
    return dict(evidence='static original words and PSP import descriptor',sha256=EU_SHA256,
                instruction_anchors=len(ANCHORS), imports=imports,
                envelope=dict(staging_bytes=256,header_bytes=12,payload_offset=16,
                              four_readback_slots=4,readback_slot_stride=260),
                deferred_g1=dict(serialized_bytes=14,submitted_bytes=26),
                limitations=['FC858/FC868 are imported stubs, not local storage implementations.',
                             'F68AC returning1 is not durable-storage acknowledgement.',
                             'Readback staging slots do not establish a four-command queue capacity.',
                             'No arbitrary command-size safety or native queue overflow proof.'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original',type=Path,required=True)
    a=p.parse_args()
    try: print(json.dumps(audit(a.original.read_bytes()),indent=2))
    except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
