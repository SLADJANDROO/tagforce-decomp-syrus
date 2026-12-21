#!/usr/bin/env python3
"""Validate the 5G.6.2 host Makefile without requiring Docker or PSPDEV."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dry_run(*args):
    proc = subprocess.run(
        ['make', '--no-print-directory', '-n', *args],
        cwd=ROOT, text=True, capture_output=True, check=True,
    )
    lines = proc.stdout.splitlines()
    psp = [line for line in lines if 'make -f Makefile.psp ' in line]
    return lines, psp


def check_flags(line, expected):
    for flag, value in expected.items():
        assert re.search(r'(?<![A-Z_])' + re.escape(flag) + r'=' + re.escape(value) + r'(?=\s|$)', line), (flag, value, line)


def run():
    defaults = {
        'LUA_ENGINE':'1', 'LUA_MINIMAL_TEST':'1', 'LUA_NATIVE_V2':'1',
        'LUA_RUNTIME_CTX':'1', 'LUA_FIELD_QUERY':'1', 'LUA_COST_V1':'1',
        'ACTIVE_CARD_IDS':'""', 'ACTIVE_NEW_CARD_IDS':'""',
        'CARD_DB_ENABLE':'1', 'DYNAMIC_CARDS':'1',
        'NATIVE_RECIPES':'1', 'RENTAL_PERSIST':'1',
        'NATIVE_ARCHETYPES':'1', 'IMAGE_NEW_CARD_DONOR':'1',
        'IMAGE_PROBE':'1', 'GRAPHICS_RAM_ALIAS':'1', 'GRAPHICS_IO':'1',
        'THUMBNAIL_DONOR':'1', 'THUMB_DIRECT_GIM':'1',
        'EXTERNAL_GIM_PREFLIGHT':'1', 'GRAPHICS_DIRECT_GIM':'1',
        'GRAPHICS_DECODE_TRACE':'0', 'PASSWORD_DONOR_TEST':'0',
        'PADDING_SIZE':'0x400000', 'PREGENERATED_METADATA':'1',
    }
    lines, psp = dry_run('all')
    assert len(psp) == 1, f'all must invoke one PSP sub-make: {psp}'
    assert psp[0].endswith(' package'), psp[0]
    check_flags(psp[0], defaults)
    assert any('python3 tools/fetch_lua.py' in x for x in lines), 'Lua setup missing'
    assert any('python3 tools/embed_lua_collections.py' in x for x in lines), 'collections missing'

    # `make package` must reuse the exact same path, not repackage twice.
    _, pkg = dry_run('package')
    assert len(pkg) == 1 and pkg[0] == psp[0], pkg
    _, clean = dry_run('clean')
    assert len(clean) == 1 and clean[0].endswith(' clean'), clean
    check_flags(clean[0], defaults)
    _, probe = dry_run('probe')
    assert len(probe) == 2 and probe[0].endswith(' clean') and probe[1].endswith(' package'), probe
    check_flags(probe[1], defaults)

    # Developer overrides are still respected.
    _, dev = dry_run('LUA_FIELD_QUERY=0', 'LUA_COST_V1=1', 'all')
    assert len(dev) == 1
    check_flags(dev[0], {'LUA_RUNTIME_CTX':'1','LUA_FIELD_QUERY':'0','LUA_COST_V1':'1'})
    print('5G.6.2 Makefile unified all/package/clean/probe and overrides: PASS')


if __name__ == '__main__':
    run()
