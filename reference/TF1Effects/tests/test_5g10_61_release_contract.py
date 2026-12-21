#!/usr/bin/env python3
"""5G10.61: independent host/PSP manifest & release capacity contract.

All tests are host-only: they do not build a PSP PRX or claim PPSSPP coverage.
"""
from __future__ import annotations

import ctypes
import importlib.util
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('tf1_stager61', ROOT/'tools/stage_cards.py')
assert spec and spec.loader
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)


def fixture(project: Path, name: str, cid: int, *, vanilla: bool = True, lua: bool = True) -> Path:
    folder = project/'cards'/name
    folder.mkdir(parents=True)
    (folder/'card.toml').write_text(f'schema_version = 2\nid = {cid}\n' +
                                     ('mode = "vanilla_effect"\n' if vanilla else ''))
    if lua:
        (folder/'effect.lua').write_text('return effect { on = {EVENT.NORMAL_SUMMON}, resolve = function(ctx) ctx:gain_lp(1) end }\n')
    return folder


def must_fail(project: Path, out: Path, expected: str) -> None:
    try:
        stage.stage_cards(project, out, False, True)
    except stage.StageError as exc:
        assert expected in str(exc), (expected, str(exc))
    else:
        raise AssertionError('invalid release was staged')
    assert (out/'existing/marker.txt').read_text() == 'unchanged'


def check_limits():
    assert stage.LUA_CARD_CAPACITY == 24 and stage.CUSTOM_CARD_CAPACITY == 24
    assert '#define TF1_LUA_MAX_CARDS 24u' in (ROOT/'include/tf1_lua_engine.h').read_text()
    assert '#define TF1_DYNAMIC_MAX_CARDS 24u' in (ROOT/'include/tf1_dynamic_cards.h').read_text()
    with tempfile.TemporaryDirectory(prefix='tf1-61-limit-') as t:
        root = Path(t); (root/'cards').mkdir()
        out = root/'release/cards'; (out/'existing').mkdir(parents=True)
        (out/'existing/marker.txt').write_text('unchanged')
        for i in range(25):
            fixture(root, f'hero-{i:02d}', 6300+i)
        must_fail(root, out, 'Lua card limit exceeded: 25 > 24')
        # The 24-slot boundary is valid, and no previous release is deleted on a rejected 25th card.
        import shutil
        shutil.rmtree(root/'cards/hero-24')
        result = stage.stage_cards(root,out,False,True)
        assert len(result)==24 and len(list(out.iterdir()))==24
        print('PASS Lua capacity: 24 staged, 25 rejected before replacing release')
    with tempfile.TemporaryDirectory(prefix='tf1-61-db-') as t:
        root=Path(t);(root/'cards').mkdir()
        out=root/'release/cards';(out/'existing').mkdir(parents=True)
        (out/'existing/marker.txt').write_text('unchanged')
        for i in range(25):
            fixture(root,f'custom-{i:02d}',6300+i,vanilla=False,lua=False)
        must_fail(root,out,'New-card database limit exceeded: 25 > 24')
        print('PASS custom CardInfo capacity: >24 rejected before replacing release')


def check_vanilla_missing_script():
    with tempfile.TemporaryDirectory(prefix='tf1-61-empty-') as t:
        root=Path(t);(root/'cards').mkdir()
        out=root/'release/cards';(out/'existing').mkdir(parents=True)
        (out/'existing/marker.txt').write_text('unchanged')
        folder=fixture(root,'hero-clayman',6312,lua=False)
        must_fail(root,out,'requires an effect.lua')
        (folder/'effect.lua').write_text('return effect {}')
        assert len(stage.stage_cards(root,out,False,True))==1
        print('PASS vanilla overrides: missing effect.lua rejected even outside examples/')


def check_schema_and_mode_contract():
    with tempfile.TemporaryDirectory(prefix='tf1-61-schema-') as t:
        root=Path(t);(root/'cards').mkdir()
        out=root/'release/cards';(out/'existing').mkdir(parents=True)
        (out/'existing/marker.txt').write_text('unchanged')
        folder=fixture(root,'hero-clayman',6312)
        manifest=folder/'card.toml'
        for text,expected in (
            ('id = 6312\nmode = "vanilla_effect"\n','schema_version'),
            ('schema_version = 3\nid = 6312\nmode = "vanilla_effect"\n','schema_version'),
            ('schema_version = 02\nid = 6312\nmode = "vanilla_effect"\n','schema_version'),
            ('schema_version = 2\nschema_version = 2\nid = 6312\nmode = "vanilla_effect"\n','schema_version'),
            ('schema_version = 2\nid = 6312\nmode = "unsupported"\n','root mode'),
            ('schema_version = 2\nid = 6312\nmode = "vanilla_effect" trailing\n','root mode'),
        ):
            manifest.write_text(text)
            must_fail(root,out,expected)
        print('PASS TOML release preflight: missing/duplicate/invalid schema and mode rejected')


def check_multiline_compatibility():
    with tempfile.TemporaryDirectory(prefix='tf1-61-toml-') as t:
        root=Path(t);(root/'cards').mkdir()
        lib=root/'manifest.so'
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-fPIC','-shared',
                        '-DTF1_HOST_TEST','-Iinclude','src/tf1_card_manifest.c',
                        '-o',str(lib)], cwd=ROOT, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        so=ctypes.CDLL(str(lib));so.tf1_manifest_scan_once.argtypes=[ctypes.c_char_p]
        so.tf1_manifest_scan_once.restype=ctypes.c_int
        so.tf1_manifest_test_reset.argtypes=[]
        so.tf1_manifest_find.argtypes=[ctypes.c_uint16]
        so.tf1_manifest_find.restype=ctypes.c_void_p
        hero=fixture(root,'hero-clayman',6312)
        base=(hero/'card.toml').read_text()
        (hero/'card.toml').write_text('# comment mentioning \"\"\" is not a string\n' + base)
        assert stage.identity(hero/'card.toml') == (6312,'vanilla_effect')
        for quote in ('"""', "'''"):
            (hero/'card.toml').write_text(base + 'description = ' + quote + '\n' +
                'id = 6300  # This is description text, not card identity.\n' + quote + '\n')
            assert stage.identity(hero/'card.toml')==(6312,'vanilla_effect')
            so.tf1_manifest_test_reset()
            assert so.tf1_manifest_scan_once(str(root/'cards').encode())==1, quote
            assert so.tf1_manifest_find(6312), quote
            staged=stage.stage_cards(root,root/'release/cards',False,True)
            assert staged==[(6312,'hero-clayman')], quote
        print('PASS TOML: Python packaging and PSP C reader agree on both multiline descriptions')


if __name__=='__main__':
    check_limits()
    check_vanilla_missing_script()
    check_schema_and_mode_contract()
    check_multiline_compatibility()
