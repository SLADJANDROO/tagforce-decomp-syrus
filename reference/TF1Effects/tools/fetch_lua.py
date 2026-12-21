#!/usr/bin/env python3
"""Vendor a checksum-pinned official Lua source release for PSP/host builds."""
import hashlib
import io
import os
from pathlib import Path
import tarfile
import urllib.request

BASE = Path(__file__).resolve().parents[1]
DEST = BASE / 'vendor' / 'lua54'
VERSION = '5.4.9'
URL = f'https://www.lua.org/ftp/lua-{VERSION}.tar.gz'
SHA256 = '2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6'
FILES = ['lapi.c', 'lapi.h', 'lauxlib.c', 'lauxlib.h', 'lbaselib.c', 'lcode.c',
         'lctype.c', 'ldebug.c', 'ldo.c', 'ldump.c', 'lfunc.c', 'lgc.c',
         'llex.c', 'lmem.c', 'lobject.c', 'lopcodes.c', 'lparser.c', 'lstate.c',
         'lstring.c', 'lstrlib.c', 'ltable.c', 'ltablib.c', 'ltm.c', 'lundump.c',
         'lvm.c', 'lzio.c', 'lmathlib.c', 'lutf8lib.c', 'lua.h', 'luaconf.h',
         'lualib.h', 'lprefix.h', 'lstate.h', 'lobject.h', 'lmem.h']


def ready():
    manifest = DEST / 'SOURCE_SHA256'
    return manifest.is_file() and manifest.read_text().strip() == SHA256 and all((DEST / n).is_file() for n in FILES)


def main():
    if ready():
        print('Lua 5.4.9 source already verified')
        return
    cache = BASE / 'vendor' / f'lua-{VERSION}.tar.gz'
    if cache.exists():
        data = cache.read_bytes()
    else:
        print('Fetching official Lua source from', URL, flush=True)
        try:
            with urllib.request.urlopen(URL, timeout=25) as stream:
                data = stream.read(2_000_000)
        except Exception as exc:
            raise SystemExit(f'Could not fetch Lua: {exc}\nDownload {URL} manually to {cache} and retry.')
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise SystemExit(f'Lua source SHA256 mismatch: {digest} != {SHA256}')
    DEST.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        extracted = set()
        for member in archive:
            if not member.isfile():
                continue
            name = member.name
            prefix = f'lua-{VERSION}/'
            if not name.startswith(prefix):
                raise SystemExit('Unexpected Lua archive path')
            relative = name[len(prefix):]
            if relative == 'doc/contents.html':
                continue
            # Vendor only the official source files, license and README.
            if relative.startswith('src/') and relative.count('/') == 1:
                dest_name = relative[4:]
            elif relative in ('README', 'doc/readme.html', 'doc/license.html'):
                dest_name = 'UPSTREAM_' + relative.split('/')[-1]
            else:
                continue
            f = archive.extractfile(member)
            if f is None:
                continue
            (DEST / dest_name).write_bytes(f.read())
            extracted.add(dest_name)
    missing = [name for name in FILES if name not in extracted]
    if missing:
        raise SystemExit('Lua source missing: ' + ', '.join(missing))
    (DEST / 'SOURCE_SHA256').write_text(SHA256 + '\n')
    (DEST / 'UPSTREAM_URL').write_text(URL + '\n')
    print('Lua 5.4.9 official source installed, checksum verified')


if __name__ == '__main__':
    main()
