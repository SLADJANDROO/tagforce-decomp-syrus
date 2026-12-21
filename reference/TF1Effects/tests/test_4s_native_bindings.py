#!/usr/bin/env python3
"""Verify original EU ULES00600 thumbnail texture-binder call sites and NIDs."""
import argparse
import struct
from pathlib import Path
from zipfile import ZipFile

SITES = [
  ("libdeck.prx",0x123D8,0x12214,0x1BC7C,0x9878),
  ("libselect_card.prx",0x01BE0,0x01A1C,0x141D4,0x125c8),
  ("libdeck_swap.prx",0x0F4EC,0x0F36C,0x12D94,0x387c),
  ("librecipe_viewer.prx",0x0109C,0x00ED8,0x07CDC,0x6c14),
]

NID = 0x1673F2B1  # EBOOT libehsys+0x30D34

def u32(data, addr):
    return struct.unpack_from('<I', data, addr+0x60)[0]

def sections(data):
    off, size, count, shstr = (struct.unpack_from('<I',data,32)[0],
        struct.unpack_from('<H',data,46)[0],
        struct.unpack_from('<H',data,48)[0],
        struct.unpack_from('<H',data,50)[0])
    headers=[struct.unpack_from('<IIIIIIIIII',data,off+i*size)
             for i in range(count)]
    names=data[headers[shstr][4]:headers[shstr][4]+headers[shstr][5]]
    return {names[h[0]:].split(b'\0')[0].decode():h for h in headers}

def verify_import(data, stub):
    sec=sections(data)
    si=sec['.lib.stub']; base=si[4]; end=base+si[5]
    for off in range(base,end,24):
        if off+24>end:continue
        name,ver,flags,nids,stubs,var=struct.unpack_from('<IIIIII',data,off)
        n=(flags>>16)&0xffff
        if stubs <= stub < stubs+8*n and (stub-stubs)%8==0:
            assert u32(data,nids+(stub-stubs)//2)==NID
            return
    raise AssertionError(f'No imported NID for stub {stub:#x}')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('game_zip')
    ap.add_argument('--eboot',type=Path)
    args=ap.parse_args()
    if args.eboot:
        e=args.eboot.read_bytes()
        assert u32(e,0x696A0+598*4)==NID
        assert u32(e,0x696A0+(1246+598)*4)==0x30D34
        print('EBOOT libehsys GIM binder export 0x30D34: PASS')
    with ZipFile(args.game_zip) as z:
        for name,site,helper,stub,delta in SITES:
            b=z.read('gmodule/'+name)
            call=site+0x24
            assert u32(b,site)==0x0C000000|(helper>>2),name
            assert u32(b,call)==0x0C000000|(stub>>2),name
            assert u32(b,call-4)==0x02A02021,name
            assert u32(b,call+4)==0x02002821,name
            assert u32(b,call+8)==0x0040A821,name
            assert stub-(call+8)==delta,name
            verify_import(b,stub)
            print(name, 'coordinate hook', hex(site), 'GIM binder',hex(call),
                  'NID',hex(NID),'PASS')
if __name__=='__main__':main()
