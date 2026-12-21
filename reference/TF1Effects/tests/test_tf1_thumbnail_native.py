#!/usr/bin/env python3
"""Validate the *new* descriptor-to-atlas-coordinate hook against the original EU PRXs.
No modifications to originals, no runtime claims. Aborts on any signature drift.
"""
import argparse
import hashlib
import struct
import zipfile
from pathlib import Path

EBOOT_SHA="3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5"
MODULES = {
    "gmodule/libdeck.prx": {
        "sha":"ce86d254681028383e8f63f492f735cc84b74a9fb71d4b0436f317fc051aa7d6",
        "call":0x123D8,"helper":0x12214,"delay":0x27A6002A},
    "gmodule/libselect_card.prx": {
        "sha":"677a7ef62dcf1b5805036e7a8ddeddc5feafa710be87240837e0c2a1fb07f64a",
        "call":0x01BE0,"helper":0x01A1C,"delay":0x27A6002A},
    "gmodule/libdeck_swap.prx": {
        "sha":"a1acb6c3ee3d8e683d96d54000e215970403c39820ce107433751ea8183cdb14",
        "call":0x0F4EC,"helper":0x0F36C,"delay":0x27A6002A},
    "gmodule/librecipe_viewer.prx": {
        "sha":"cf3831ee9002dc6d5a56075fc5485af63747a8e5f9c1d8b8abe71ca9dead63d2",
        "call":0x0109C,"helper":0x00ED8,"delay":0x27A6002A}
}
PREAMBLE=(0x0140B021,0x01608021,0x01203821,0x27A4002E,0x27A5002C)

def word(data,off): return struct.unpack_from('<I',data,off+0x60)[0]

def run(eboot,orig):
    assert hashlib.sha256(eboot).hexdigest()==EBOOT_SHA,"not the verified original EBOOT"
    with zipfile.ZipFile(orig) as z:
        # Original EHP: 12 name/data offset pairs at 0x10. Find CARD_IntID by name.
        c=z.read('duelsys/cardinfo_eng.ehp')
        offsets={}
        for i in range(12):
            a,b=struct.unpack_from('<II',c,0x10+i*8)
            if a:
                name=c[a:c.index(b'\0',a)].decode('ascii')
                offsets[name]=b
        assert 'CARD_IntID.bin' in offsets
        donor=struct.unpack_from('<H',c,offsets['CARD_IntID.bin']+7*2)[0]
        assert donor==1,f"donor 4007 native internal slot is {donor}, not 1"
        for path,s in MODULES.items():
            data=z.read(path)
            assert hashlib.sha256(data).hexdigest()==s['sha'],f"PRX checksum mismatch: {path}"
            assert data[:4]==b'\x7fELF'
            call=s['call']; helper=s['helper']
            assert word(data,call)==0x0C000000|(helper>>2),path
            # PSP proprietary .rel.text entry type 4 = R_MIPS_26:
            # module loader changes on-disk JAL into JAL (base + helper).
            elf_shoff=struct.unpack_from('<I',data,32)[0]
            sh_entsize=struct.unpack_from('<H',data,46)[0]
            sh_count=struct.unpack_from('<H',data,48)[0]
            relocation_found=False
            for si in range(sh_count):
                so=elf_shoff+si*sh_entsize
                if struct.unpack_from('<I',data,so+4)[0] != 0x700000a0: continue
                start,size=struct.unpack_from('<II',data,so+16)
                for ro in range(start,start+size,8):
                    entry,info=struct.unpack_from('<II',data,ro)
                    if entry==call and (info&0xff)==4: relocation_found=True
            assert relocation_found,f"missing R_MIPS_26 relocation for call {path}"
            assert word(data,call+4)==s['delay'],path
            assert tuple(word(data,call-20+j*4) for j in range(5))==PREAMBLE,path
            assert word(data,call+8)==0x50400001,path
            # Helper saves the descriptor pointer ($a3); its two halfwords
            # are actually accessed separately for card ID and atlas slot.
            assert word(data,helper+0x20)==0x94E40000,path # lhu a0,0(a3)
            # Cross-check by opcode: lhu from the saved descriptor's +2.
            snippet=[word(data,o) for o in range(helper,helper+0xE0,4)]
            assert 0x96870002 in snippet or 0x96850002 in snippet, path
            # Ensure this hook intercepts all callers of the coordinate helper.
            expected=0x0C000000|(helper>>2)
            refs=[off for off in range(0, min(len(data)-0x60-4,0x30000),4)
                  if word(data,off)==expected]
            assert refs==[call],(path,refs)
            print(f"PASS {path}: SHA-256, descriptor/atlas helper and unique call {call:#x}")
        print("PASS: original EU binaries, donor slot 1, 4 thumbnail call sites")

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--eboot',required=True)
    p.add_argument('--original-zip',required=True)
    args=p.parse_args()
    run(Path(args.eboot).read_bytes(),args.original_zip)
