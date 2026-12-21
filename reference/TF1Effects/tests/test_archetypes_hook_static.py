#!/usr/bin/env python3
"""Structural guards for the generic 5D.2 import stub hook (not gameplay)."""
from pathlib import Path
src=Path('src/tf1_archetypes.c').read_text()
main=Path('src/main.c').read_text()
make=Path('Makefile.psp').read_text()
assert 'TF1_ARCH_ENTRY(1)' in src and 'TF1_ARCH_ENTRY(25)' in src
assert 'tf1_archetypes_bridge_install' in src and 'tf1_archetypes_bridge_forget' in src
assert 'TF1_IMPORT_NIDS_OFFSET 0xFCE1Cu' in src
assert 'TF1_IMPORT_FIRST_STUB 0xFA218u' in src
assert 'if (nid!=d->nid)' in src
assert '((raw & TF1_MIPS_J_MASK)!=TF1_MIPS_J || stub[1]!=0u)' in src
assert 'h->original_target=target;' in src
assert 'tf1_decode_jump(raw,base+stub_off)' in src
assert 'if (!tf1_archetypes_native_member_count(d->id)) continue;' in src
assert 'stub[0]=h->replacement_instruction;' in src
assert 's_hooks[j].original_instruction;' in src  # rollback
assert 'sceKernelCpuSuspendIntr()' in src
assert 'sceKernelIcacheInvalidateAll()' in src
assert 'int result=0;' in src and 'if (result) return result;' in src
assert 'tf1_archetypes_bridge_install(duel->text_addr,duel->image_size)' in main
assert 'tf1_archetypes_bridge_forget();' in main
assert 'tf1_archetypes_hero_install' not in src + main
assert 'src/tf1_archetypes_bridge.o' not in make
assert 'HERO_ENUM_CALLSITE' not in src
assert 'site[0]=' not in src
print('5D2 native import-stub bridge static guards: PASS')
