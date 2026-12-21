#!/usr/bin/env python3
"""Negative cases for the 5G10.53 TOML-authoritative directory catalog."""
from __future__ import annotations
import ctypes
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run():
    with tempfile.TemporaryDirectory(prefix='tf1-manifest-') as temp:
        tmp = Path(temp)
        lib = tmp/'libmanifest.so'
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-fPIC','-shared',
                        '-DTF1_HOST_TEST','-Iinclude','src/tf1_card_manifest.c',
                        '-o',str(lib)],cwd=ROOT,check=True)
        so=ctypes.CDLL(str(lib))
        so.tf1_manifest_scan_once.argtypes=[ctypes.c_char_p]
        so.tf1_manifest_scan_once.restype=ctypes.c_int
        so.tf1_manifest_errors.restype=ctypes.c_uint
        so.tf1_manifest_find.argtypes=[ctypes.c_uint16]
        so.tf1_manifest_find.restype=ctypes.c_void_p
        so.tf1_manifest_path.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_char_p,ctypes.c_uint16,ctypes.c_char_p]
        so.tf1_manifest_path.restype=ctypes.c_int
        so.tf1_manifest_test_reset.restype=None

        def write(dirname: str, body: str):
            folder=tmp/'cards'/dirname
            folder.mkdir(parents=True,exist_ok=True)
            (folder/'card.toml').write_text(body)

        def scan():
            so.tf1_manifest_test_reset()
            return so.tf1_manifest_scan_once(str(tmp/'cards').encode())

        def clean():
            if (tmp/'cards').exists():
                for p in (tmp/'cards').rglob('*'):
                    if p.is_file(): p.unlink()
                for p in sorted((tmp/'cards').rglob('*'),key=lambda p:len(p.parts),reverse=True):
                    if p.is_dir(): p.rmdir()
        base='schema_version = 2\nid = 6310\nmode = "vanilla_effect"\n'
        write('hero-avian',base)
        assert scan()==1 and so.tf1_manifest_find(6310)
        dest=ctypes.create_string_buffer(256)
        assert so.tf1_manifest_path(dest,256,str(tmp/'cards').encode(),6310,b'effect.lua')==0
        assert dest.value.decode().endswith('/hero-avian/effect.lua')
        for bad in (b'../effect.lua',b'/effect.lua',b'bad/effect.lua',b'..',b''):
            assert so.tf1_manifest_path(dest,256,str(tmp/'cards').encode(),6310,bad)<0
        print('PASS name-alias directory -> TOML id; traversal and invalid filenames blocked')
        write('duplicate-avian',base)
        assert scan()==-2 and so.tf1_manifest_errors()>=1
        print('PASS duplicate card ID rejected across two alias directories')
        clean()
        write('6311',base)
        assert scan()==-2
        print('PASS numeric folder containing inconsistent TOML ID rejected')
        for variant in ('id = 6310\nmode = "vanilla_effect"\n',
                        'schema_version = 2\nmode = "vanilla_effect"\n',
                        'schema_version = 2\nid = 6310\nid = 6310\nmode = "vanilla_effect"\n',
                        'schema_version = 2\nid = 6310\nmode = "other"\n',
                        'schema_version = 2\nid = 99999\nmode = "vanilla_effect"\n',
                        'schema_version = 2\nid = 6310\nmode = "vanilla_effect"\nmode = "vanilla_effect"\n'):
            clean()
            write('hero-avian',variant)
            assert scan()==-2, variant
        print('PASS missing/duplicate ID, invalid schema/mode, out-of-range values rejected')
        clean()
        write('hero-avian',base)
        write('hero-burstinatrix','schema_version = 2\nid = 6311\nmode = "vanilla_effect"\n')
        write('hero-clayman','schema_version = 2\nid = 6312\nmode = "vanilla_effect"\n')
        write('hero-sparkman','schema_version = 2\nid = 6313\nmode = "vanilla_effect"\n')
        assert scan()==4 and so.tf1_manifest_errors()==0
        print('PASS all four distinct original HERO TOML ids in semantic directories')

if __name__=='__main__':
    run()
