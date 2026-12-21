#!/usr/bin/env python3
"""Local read-only PSP ELF export library inventory; output contains no code bytes."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

def inventory(blob):
    if len(blob)<52 or blob[:7]!=b'\x7fELF\x01\x01\x01' or struct.unpack_from('<H',blob,18)[0]!=8:
        raise ValueError('Expected ELF32 little-endian MIPS')
    off=struct.unpack_from('<I',blob,32)[0]
    size,count,names_index=struct.unpack_from('<HHH',blob,46)
    if size!=40 or names_index>=count or off+size*count>len(blob):
        raise ValueError('Invalid section table')
    sections=[struct.unpack_from('<10I',blob,off+size*i) for i in range(count)]
    def file_range(start,length):
        if start+length>len(blob):raise ValueError('Truncated section')
        return blob[start:start+length]
    names_section=sections[names_index]
    names=file_range(names_section[4],names_section[5])
    def string(data,start):
        end=data.find(b'\0',start)
        if end<0:raise ValueError('Unterminated string')
        return data[start:end].decode('ascii')
    def mapped_name(address):
        for s in sections:
            if s[1]!=8 and s[3]<=address<s[3]+s[5]:
                return string(file_range(s[4],s[5]),address-s[3])
        raise ValueError('Unmapped export name')
    libraries=[]
    for s in sections:
        if string(names,s[0])!='.lib.ent':continue
        data=file_range(s[4],s[5]);index=0
        while index<len(data):
            if index+16>len(data):raise ValueError('Truncated export descriptor')
            address,version,attributes,length,nvars,nfuncs,table=struct.unpack_from('<IHHBBHI',data,index)
            if length<4 or index+4*length>len(data):raise ValueError('Invalid export descriptor length')
            libraries.append(mapped_name(address) if address else '<anonymous>')
            index+=4*length
    return dict(sha256=hashlib.sha256(blob).hexdigest(),exported_libraries=libraries)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);a=p.parse_args()
    try:
        result=[dict(module=f.name,**inventory(f.read_bytes())) for f in sorted(a.directory.glob('*.prx'))]
        if not result:raise ValueError('No local PRX files')
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,struct.error,UnicodeError) as exc:p.exit(1,f'ERROR: {exc}\n')
