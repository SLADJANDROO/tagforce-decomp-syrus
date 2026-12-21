#!/usr/bin/env python3
"""Static 0x1E banishment counterexample; legacy C alias remains numeric compatible."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_native_event_1e import audit,hand_banish_payload


def main():
    b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
    result=audit(b)
    assert result['notification_code']=='0x1E'
    assert result['field_path']['direct_callers']==['0xC01E4','0xC0240']
    assert result['field_path']['destination_nibbles']==[14,15]
    assert result['command_source_zone']=='0x0B'
    assert result['payload_destination_nibble']=='0x0F'
    assert result['direct_callers']==['0x2EA00','0x7F260','0x96694','0x96D68','0xA169C','0xC3B94','0xF3FA0']
    # Native primary registration rows, not a name-only recollection of effects.
    rows={struct.unpack_from('<I',b,0x100644+0x60+i*24)[0]:
          struct.unpack_from('<I',b,0x100644+0x60+i*24+4)[0] for i in range(0x2FC)}
    assert rows[4808]==0x7F12C and rows[5843]==0x964F8
    for serial in (0,1,2,255,256,510,511):
        for player in (0,1):
            for flags in (0,1,0x80,0x81):
                payload=hand_banish_payload(serial,player,flags)
                assert payload&511==serial
                assert payload>>9&1==player
                assert payload>>10&1==0
                assert payload>>11&1==player^(flags&1)
                assert payload>>12&15==15  # negative: this is not GY destination 14
                assert payload>>16==0
    with tempfile.TemporaryDirectory(prefix='tf1-native-1e-') as td:
        source=Path(td)/'alias.c';target=Path(td)/'alias.o'
        source.write_text('#include "tf1_chain.h"\n'
            '_Static_assert(TF1_EVENT_NATIVE_1E == 0x1E, "native code changed");\n'
            '_Static_assert(TF1_EVENT_SENT_TO_GRAVEYARD == TF1_EVENT_NATIVE_1E, "legacy code changed");\n')
        subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-DTF1_HOST_TEST',
                        '-I'+str(ROOT/'include'),'-c',str(source),'-o',str(target)],check=True)
    for bad in (b'',b[:-1]):
        try:audit(bad)
        except ValueError:pass
        else:raise AssertionError('wrong original accepted')
    print('PASS static native1E: original hand-banish callers/registry, destination15 counterexample, compatible C alias')

if __name__=='__main__':main()
