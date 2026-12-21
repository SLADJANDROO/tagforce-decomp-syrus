#!/usr/bin/env python3
"""5G10.54: validate no-argument make all and Lua event symbols.

Static make dry-run is intentional: Docker/PSPDEV is optional on the host.
Use test_5g10_53_vanilla_heroes.py for real C/Lua integration.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PROFILE = {
    'VANILLA_HERO_BATCH': '1',
    'NATIVE_TRIGGER_SUBSCRIPTIONS': '1',
    'NATIVE_FLIP_TRIGGER_PROBE': '1',
    'NATIVE_NORMAL_TRIGGER_PROBE': '1',
    'NATIVE_MULTI_TRIGGER_PROBE': '0',
    'FUSION_TRIGGER_PROBE': '1',
    'FUSION_AB_VARIANT': '1',
    'FUSION_OBSERVER': '0',
    'SUMMON_ROUTE_PROBE': '0',
    'SUMMON_EVENT_TRACE': '0',
    'LUA_COST_V1': '1',
}


def main():
    dry = subprocess.run(['make', '-n', 'all'], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout
    package_line = next(l for l in dry.splitlines()
                        if 'make -f Makefile.psp ' in l and ' package' in l)
    for name, value in PROFILE.items():
        assert re.search(r'(?<![A-Z_])' + name + '=' + value + r'(\s|$)', package_line), (name, value)
    assert 'make -f Makefile.psp' in package_line
    assert 'build/TF1Effects.prx' in dry and 'release/PSP/PLUGINS/TF1Effects/' in dry
    print('PASS: make all invokes PSP package with expected internal profile and no CLI flags')

    header = (ROOT/'include/tf1_lua_native.h').read_text()
    engine = (ROOT/'src/tf1_lua_engine.c').read_text()
    samples = {
        'hero-avian': 'NORMAL_SUMMON',
        'hero-burstinatrix': 'SPECIAL_SUMMON',
        'hero-clayman': 'FLIP_SUMMON',
    }
    for name, (symbol, code) in {
        'NORMAL': ('NORMAL_SUMMON', 6),
        'FLIP': ('FLIP_SUMMON', 7),
        'SPECIAL': ('SPECIAL_SUMMON', 8),
    }.items():
        assert f'#define TF1_NATIVE_EVENT_{symbol} {code}u' in header, name
        assert f'"{symbol}"' in engine
    for card, symbol in samples.items():
        script = (ROOT/'examples/5G10_53_vanilla_heroes/cards'/card/'effect.lua').read_text()
        assert f'event.native_code == EVENT.{symbol}' in script
        assert not re.search(r'event\.native_code\s*==\s*\d',script)
        assert 'card_id' not in script
    for p in (ROOT/'examples').rglob('effect.lua'):
        assert not re.search(r'event\.native_code\s*==\s*[678](?!\d)',p.read_text()),p
    spark = (ROOT/'examples/5G10_53_vanilla_heroes/cards/hero-sparkman/effect.lua').read_text()
    assert 'return true' in spark  # Subscribes to all three native summon events
    print('PASS: per-script Lua EVENT constants are mapped to native 6/7/8; examples are symbolic')


if __name__ == '__main__':
    main()
