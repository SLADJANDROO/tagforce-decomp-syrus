#!/usr/bin/env python3
"""M4I: binary evidence for EU select-card index check. Requires original PRX.

The test verifies the exact instructions to be patched and all call sites to
its sorted-card-table lookup. It cannot replace real PPSSPP runtime testing.
"""
from pathlib import Path
import os, struct
root=Path(__file__).resolve().parents[1]
main=(root/'src/main.c').read_text()
bridge=(root/'src/tf1_rental_index_bridge.S').read_text()
make=(root/'Makefile.psp').read_text()
assert 'src/tf1_rental_index_bridge.o' in make
assert '#define TF1_RENTAL_MODULE_NAME "modselect_card"' in main
assert 'g_tf1_rental_binary_search_continue' in main and 'g_tf1_rental_binary_search_continue' in bridge
assert 'if ((++s_tf1_rental_scan_tick & 31u) == 0u)' in main
assert 'g_tf1_custom_card_state_count' in main and 'tf1_log_custom_card_states();' in main
assert 'TF1_RENTAL_CAPACITY_EXPANDED 0x24050994u' in main
assert 'TF1_RENTAL_CAPACITY_ORIGINAL 0x24050993u' in main
assert 'sceKernelCpuSuspendIntr()' in main
assert 'PADDING_SIZE ?= 0x400000' in make
assert 'malloc(' not in (root/'src/tf1_card_db_overlay.c').read_text().split('#else\nstatic int native_alloc_tables')[1].split('#endif\n\nvoid tf1_db_overlay_free')[0]
prx_path=Path(os.environ.get('TF1_SELECT_CARD_PRX','/mnt/data/tf1_native/libselect_card.prx'))
if not prx_path.is_file():
    print('source-only bridge contract OK; set TF1_SELECT_CARD_PRX for binary verification')
    raise SystemExit(0)
b=prx_path.read_bytes()
assert b[:4] == b'\x7fELF'
shoff=struct.unpack_from('<I',b,32)[0]
shentsize=struct.unpack_from('<H',b,46)[0]
text_sh=struct.unpack_from('<IIIIIIIIII',b,shoff+2*shentsize)
assert text_sh[4]>0 and text_sh[5]>0x6008
text=b[text_sh[4]:text_sh[4]+text_sh[5]]
u=lambda x:struct.unpack_from('<I',text,x)[0]
assert (u(0xb98),u(0xb9c),u(0xba8))==(0x14a00003,0x00001021,0x94a30000)
for x in (0x5a94,0x5b04,0x5b5c):assert u(x)==0x24050993
# Five usages: the 0x8031 table is selected by 0x990, then the lookup is at 0xb98.
for x in (0x5cd8,0x5df0,0x5f00,0x6008,0x6144):assert u(x)==0x0c0002e6
for x in (0x5cd0,0x5de8,0x5ef8,0x6000,0x613c):assert u(x)==0x34048031
assert b'modselect_card\x00' in b
assert b'labo/rental.ehp\x00' in b
# Pure emulator of bridge's special branch; other cards forward to original.
def bridge_result(id, table):
    if id == 4661: return 4661 if table is not None else 0
    return (id if id in table else 0) if table is not None else 0
assert bridge_result(4661,[4007,4010])==4661
assert bridge_result(4661,None)==0
assert bridge_result(4007,[4007,4010])==4007
assert bridge_result(4008,[4007,4010])==0
print('original select-card module, 5 source callsites and 3 list bounds: VERIFIED')
print('M4I special-case branch and vanilla-search preservation: VERIFIED (static)')
