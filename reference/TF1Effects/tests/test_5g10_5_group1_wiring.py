#!/usr/bin/env python3
"""Structural regression: Group 1 Lua wiring and the default header include."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
main=(root/'src/main.c').read_text()
reg=(root/'src/tf1_registry.c').read_text()
probe=(root/'src/tf1_fusion_trigger_probe.c').read_text()
make=(root/'Makefile').read_text()
assert '#ifdef TF1_FUSION_OBSERVER\n#include "tf1_fusion_observer.h"\n#endif\n#ifdef TF1_FUSION_TRIGGER_PROBE\n#include "tf1_fusion_trigger_probe.h"\n#endif' in main
assert 'e->slot0=(uint32_t)(uintptr_t)&tf1_ftp_lua_resolve;' in reg
assert 'e->slot2=(uint32_t)(uintptr_t)&tf1_ftp_check;' in reg
assert 'e->slot1=0u;' in reg and 'e->slot3=e->slot4=0u;' in reg
assert 'tf1_lua_native_resolve(ctx, previous)' in probe
assert 'plan->dynamic_target || plan->dynamic_cost' in probe
assert '(plan->dynamic_condition && plan->on_kind!=TF1_LUA_ON_MONSTER_SUMMONED)' in probe
assert 'FUSION_TRIGGER_PROBE ?= 1' in make
assert (root/'examples/6830/effect.lua').exists()
print('5G10.5 wiring / default feature flags PASS')
