#!/usr/bin/env python3
"""Embed checked-in Lua-only helpers in the PSP PRX (no require/io available)."""
from pathlib import Path
import argparse

root = Path(__file__).resolve().parents[1]
source = root / 'src/lua/tf1_collections.lua'
header = root / 'src/tf1_lua_collections.h'


def render(text):
    lines = [
        '/* Generated from src/lua/tf1_collections.lua. Do not edit directly. */',
        '#ifndef TF1_LUA_COLLECTIONS_H',
        '#define TF1_LUA_COLLECTIONS_H',
        'static const char tf1_lua_collections_source[] =',
    ]
    for line in text.splitlines(keepends=True):
        encoded = (line.replace('\\', '\\\\').replace('"', '\\"')
                       .replace('\r', '\\r').replace('\n', '\\n'))
        lines.append(f'    "{encoded}"')
    lines.extend(['    ;', '#endif', ''])
    return '\n'.join(lines)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    expected = render(source.read_text(encoding='utf-8'))
    if args.check:
        if not header.exists() or header.read_text(encoding='utf-8') != expected:
            raise SystemExit('OUTDATED embedded Lua helpers: run python3 tools/embed_lua_collections.py')
        print('Embedded Lua helpers up-to-date')
    else:
        if not header.exists() or header.read_text(encoding='utf-8') != expected:
            header.write_text(expected, encoding='utf-8')
        print('Embedded Lua helpers ready')
