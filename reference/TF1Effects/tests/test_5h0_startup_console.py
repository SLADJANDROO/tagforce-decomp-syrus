#!/usr/bin/env python3
"""Host validation of startup discovery errors + source integration.
No PSPSDK or emulator is necessary for this test.
"""
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
main = (root / 'src/main.c').read_text()
lua = (root / 'src/tf1_lua_engine.c').read_text()

for expected in (
    '5H.0 STARTUP REPORT', '5H.0 DUEL REPORT',
    'original cards patched=%u', 'new cards TOML accepted=%u rejected=%u',
    'tf1_report_startup(lua_rc,lua_loaded,lua_missing,lua_failed)',
    'tf1_report_native_registration();',
    'CardInfo DB PUBLISHED new_cards=%u',
    'ERROR cards/%u/card.toml', 'ERROR new cards/%u/effect.lua',
    'original_Lua=%u',
):
    assert expected in main, expected
assert 'record_original_scan_error(id,r)' in lua
assert 'tf1_lua_original_scan_error_at' in lua

with tempfile.TemporaryDirectory(prefix='tf1_5h0_') as d:
    temp = Path(d)
    cards = temp / 'cards'
    shutil.copytree(root / 'tests/fixtures/cards', cards)
    # Invalid metadata is an actual error, but a folder with effect.lua only
    # is a valid original-card override directory (never a TOML error).
    (cards / '6834').mkdir()
    (cards / '6834' / 'card.toml').write_text(
        'schema_version = 2\nid = 6834\nname = "Broken"\n'
        'description = "x"\npassword = "22222222"\n'
        '[properties]\nkind = "spell"\nattribute = "broken-attribute"\n'
    )
    (cards / '6835').mkdir()
    (cards / '6835' / 'effect.lua').write_text('return effect { card_id = 6835 }\n')
    exe = temp / 'scanner'
    subprocess.run([
        'cc', '-std=gnu99', '-Wall', '-Wextra', '-Werror', '-Wno-error=type-limits', '-O0',
        '-DTF1_DYNAMIC_CARDS', '-Itests/fixtures/psp_scanner', '-Iinclude',
        'src/tf1_new_card.c', 'src/tf1_dynamic_cards.c', 'src/tf1_archetypes.c',
        'tests/test_scanner_5a1.c', '-o', str(exe)
    ], cwd=root, check=True)
    out = subprocess.run([str(exe), str(cards), '--expect-error'],
                         cwd=root, capture_output=True, text=True, check=True)
    assert '5A1 PSP IO autodiscovery simulation: OK' in out.stdout
    assert 'card id=6834 toml=-3' in out.stderr
    assert 'skip id=6835 missing card.toml' in out.stderr

print('5H.0 console startup audit PASS (malformed TOML + Lua-only directory)')
