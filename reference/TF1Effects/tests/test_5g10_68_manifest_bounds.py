#!/usr/bin/env python3
"""Host-only release/runtime buffer parity and malformed-header regressions."""
from __future__ import annotations
import ctypes
import importlib.util
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('stage_bounds', ROOT/'tools/stage_cards.py')
assert spec and spec.loader
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)
BASE = 'schema_version = 2\nid = 6312\nmode = "vanilla_effect"\n'


def main():
    with tempfile.TemporaryDirectory(prefix='tf1-manifest-bounds-') as tmp:
        root = Path(tmp)
        card = root/'cards'/'hero-clayman'
        card.mkdir(parents=True)
        manifest = card/'card.toml'
        manifest.write_text(BASE)
        (card/'effect.lua').write_text('return effect {}\n')
        out = root/'release'/'cards'
        stage.stage_cards(root, out, False, True)
        sentinel = out/'hero-clayman'/'effect.lua'
        before = sentinel.read_bytes()
        for raw in (
            BASE.encode() + b'#' + b'x'*1023 + b'\n',
            BASE.encode() + (b'#'+b'x'*1000+b'\n')*9,
            BASE.encode() + b'\0id = 6311\n',
            b'',
        ):
            manifest.write_bytes(raw)
            try:
                stage.stage_cards(root, out, False, True)
            except stage.StageError:
                pass
            else:
                raise AssertionError('invalid manifest replaced the release')
            assert sentinel.read_bytes() == before
        manifest.write_text(BASE)
        # The exact runtime name and line limits remain usable.
        card = card.rename(card.parent/('h'*63))
        manifest = card/'card.toml'
        manifest.write_bytes(BASE.encode() + b'#' + b'x'*1022 + b'\n')
        assert stage.stage_cards(root, out, False, True) == [(6312, 'h'*63)]
        card = card.rename(card.parent/('h'*64))
        try:
            stage.stage_cards(root, out, False, True)
        except stage.StageError:
            pass
        else:
            raise AssertionError('runtime-invisible directory staged')
        assert (out/('h'*63)/'effect.lua').read_bytes() == before
        card = card.rename(card.parent/'hero-clayman')
        manifest = card/'card.toml'
        lib = root/'manifest.so'
        subprocess.run(['cc', '-std=c11', '-Wall', '-Wextra', '-Werror',
                        '-fPIC', '-shared', '-DTF1_HOST_TEST', '-Iinclude',
                        'src/tf1_card_manifest.c', '-o', str(lib)], cwd=ROOT, check=True)
        so = ctypes.CDLL(str(lib))
        so.tf1_manifest_scan_once.argtypes = [ctypes.c_char_p]
        so.tf1_manifest_read.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t]
        raw = bytearray(BASE.encode())
        while len(raw) < 8192:
            remaining = 8192-len(raw)
            width = min(1002, remaining)
            raw.extend(b'#' + b'x'*(width-2) + b'\n' if width > 1 else b'\n')
        manifest.write_bytes(raw)
        assert len(raw) == 8192
        assert stage.stage_cards(root, out, False, True) == [(6312, 'hero-clayman')]
        so.tf1_manifest_test_reset()
        assert so.tf1_manifest_scan_once(str(root/'cards').encode()) == 1
        manifest.write_bytes(raw+b'\n')
        try:
            stage.identity(manifest)
        except stage.StageError:
            pass
        else:
            raise AssertionError('8193-byte manifest accepted')
        for suffix, expected in [(' trailing', -2), ('\t# comment', 1), (' # comment', 1)]:
            manifest.write_text(BASE.rstrip('\n') + suffix + '\n')
            so.tf1_manifest_test_reset()
            assert so.tf1_manifest_scan_once(str(root/'cards').encode()) == expected
            # A cached ambiguous scan must not report success on its second use.
            assert so.tf1_manifest_scan_once(str(root/'cards').encode()) == expected
        manifest.write_bytes(BASE.encode()+b'\0id = 6311\n')
        buf = ctypes.create_string_buffer(8193)
        assert so.tf1_manifest_read(str(manifest).encode(), buf, len(buf)) == -1
        print('PASS host-only: manifest byte/line/name bounds, NUL rejection, strict mode tail, persistent scan failure')


if __name__ == '__main__':
    main()
