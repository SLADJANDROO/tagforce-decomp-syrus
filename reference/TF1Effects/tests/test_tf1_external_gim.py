#!/usr/bin/env python3
"""Round-trip the real TF1 EU original native payloads against the C parser.
No game resource is modified; fixtures are ephemeral. Requires an original zip.
"""
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    original = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else pathlib.Path('/mnt/data/My PSP Project-selection(2)(2)(1).zip')
    if not original.is_file():
        raise SystemExit('Specify CIP_ORIGINAL_ZIP=/path/to/original_game_resources.zip')
    if not shutil.which('cc'):
        raise SystemExit('Host C compiler unavailable')
    with zipfile.ZipFile(original) as z:
        names = z.namelist()
        hp = next((n for n in names if n.endswith('cardh_e.cip')), None)
        mp = next((n for n in names if n.endswith('cardm_e.cip')), None)
        if hp is None or mp is None:
            raise SystemExit('Original EU cardh_e.cip and cardm_e.cip required')
        h=z.read(hp)
        m=z.read(mp)
    def first_sector(blob):
        entry=struct.unpack_from('<I',blob,0x30)[0]
        assert entry == 0x80005c68
        sector=struct.unpack_from('<I',blob,entry&0x7fffffff)[0]&0x7fffffff
        return sector*2048
    hs=first_sector(h)
    ms=first_sector(m)
    high=bytearray(h[hs:hs+4096]); assert len(high)==4096 and high.startswith(b'MIG.00.1PSP')
    high.extend(b'\0'*128) # complete declared 4224-byte GIM, last 128 absent in native slot
    raw=m[ms:ms+2048]; assert len(raw)==2048
    medium=bytearray(high[:0x80]+raw)
    struct.pack_into('<I',medium,0x14,len(medium)-0x10)
    struct.pack_into('<I',medium,0x24,len(medium)-0x20)
    struct.pack_into('<I',medium,0x34,len(medium)-0x30)
    struct.pack_into('<HH',medium,0x48,64,64)
    struct.pack_into('<I',medium,0x60,0x840)
    with tempfile.TemporaryDirectory(prefix='tf1_gim_native_') as td:
        directory=pathlib.Path(td)
        for name,data in [('high.gim',high),('medium.gim',medium),('native_cardm.bin',raw)]:
            (directory/name).write_bytes(data)
        binary=directory/'gim-test'
        subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror', '-I'+str(ROOT/'include'), str(ROOT/'src/tf1_graphics_native.c'),str(ROOT/'tests/test_tf1_graphics_native.c'),'-o',str(binary)],check=True)
        subprocess.run([str(binary),*(str(directory/n) for n in ['high.gim','medium.gim','native_cardm.bin'])],check=True)
    print('Verified source:',hp,'and',mp)

if __name__ == '__main__':
    main()
