#!/usr/bin/env python3
"""Source invariant checks for the original-card-only startup route."""
from pathlib import Path
import re
s = (Path(__file__).resolve().parents[1]/'src/main.c').read_text()
block = re.search(r'if \(count == 0\) \{(.*?)\n        \}', s, re.S)
assert block, 'zero custom card guard missing'
z = block.group(1)
assert '#ifdef TF1_LUA_ENGINE' in z
assert 'injector.SetModuleBaseAddress(this_module.text_addr, this_module.text_size);' in z
assert z.index('injector.SetModuleBaseAddress(') < z.index('return MainInit();')
assert '5G2.2 Lua-only mode' in z
assert '#else' in z and 'return -1;' in z
assert re.search(r'if \(count < 0\) \{[^}]*return -1;',s,re.S)
assert s.index('if (count == 0)') < s.index('if (tf1_custom_states_initialize() != 0)')
assert 'tf1_lua_start();' in s and 'tf1_lua_load_card(4348u' in s
assert '5G2.1 lookup trace enabled card=4348' in s
print('5G2.2 Lua-only boot source invariants PASS')
