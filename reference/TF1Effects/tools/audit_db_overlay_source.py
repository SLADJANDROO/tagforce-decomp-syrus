#!/usr/bin/env python3
"""Verify unmodified TF1 EU CardInfo resource layout for RAM-only expansion.
No files are modified; this is an optional audit for a user-supplied .ehp.
"""
import argparse
import hashlib
from pathlib import Path
import struct

EXPECTED = {'CARD_Name_I.bin':97132,'CARD_Desc_I.bin':915728,
    'CARD_Indx_I.bin':19848,'CARD_IntID.bin':5916,'CARD_Genre.bin':14880,
    'CARD_Prop.bin':19840,'CARD_Pass.bin':9920,'CARD_Sort_I.bin':4960}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('ehp',type=Path)
    args=ap.parse_args()
    data=args.ehp.read_bytes()
    assert data[:4]==b'EHP\x03', 'Not EHP03'
    n=struct.unpack_from('<I',data,0xc)[0]
    assert 8<=n<=20
    resources={}
    for i in range(n):
        noff,poff=struct.unpack_from('<II',data,0x10+i*8)
        end=data.find(b'\0',noff)
        name=data[noff:end].decode('ascii')
        nextpos=struct.unpack_from('<II',data,0x10+(i+1)*8)[1] if i+1<n else len(data)
        resources[name]=data[poff:nextpos]
    for name,size in EXPECTED.items():
        assert len(resources[name])>=size, (name,'truncated')
    get16=lambda s,idx: struct.unpack_from('<H',resources[s],idx)[0]
    get32=lambda s,idx: struct.unpack_from('<I',resources[s],idx)[0]
    assert get16('CARD_IntID.bin',7*2)==1
    assert get16('CARD_IntID.bin',(4661-4000)*2)==0
    assert get32('CARD_Indx_I.bin',2480*8)==EXPECTED['CARD_Name_I.bin']
    assert get32('CARD_Indx_I.bin',2480*8+4)==EXPECTED['CARD_Desc_I.bin']
    assert get32('CARD_Prop.bin',8)&0x1fff==4007
    print('Card DB source OK: vanilla slot 4661 free, index 2480 terminal, all tables present')
    print('SHA-256:',hashlib.sha256(data).hexdigest())

if __name__=='__main__': main()
