#!/usr/bin/env python3
"""Static-only numeric request-field evidence and conservative decoder tests."""
from pathlib import Path
import importlib.util
import random
import struct
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_events import analyze, step, known, logical, UNKNOWN, U32


def main():
    blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
    for address,word in {0x49E8C:0x0C0196B8,0x49E90:0x02203021,
                         0x49E94:0x50400007,0x49EA8:0x0C0126EC,
                         0x65B38:0x3C0200E0,0x65B80:0x3C027E00,
                         0x65BDC:0x0C01952C,
                         0x48DC4:0x24E74DFC,0x48DD4:0x24040023,
                         0x48DDC:0x54A40005,0x48DE8:0x24E70644,
                         0x48DF4:0x24E778A4,0x49540:0x0C01235D,
                         0x49558:0x8E23000C,0x49570:0x0060F809,
                         0x4958C:0x28410002,0x495A8:0x8E220008,
                         0x495D4:0x0040F809,0x495F4:0x2A81000B,
                         0x49604:0x2A420002}.items():
        assert struct.unpack_from('<I',blob,address+0x60)[0]==word,hex(address)
    result=analyze(blob)
    rows={r['callsite']:r for r in result['calls']}
    for addr,code,group in [('0x1E890',6,1),('0x1EE20',7,1),('0x1F20C',7,1),
                             ('0x200A0',8,1),('0x3B76C',5,1),('0x3FEB0',2,1),
                             ('0x34E30',0x14,1),('0x38220',0x16,1),
                             ('0xC27DC',0xB,1),('0xC2388',0xC,1),('0x35F40',0xD,1)]:
        assert (rows[addr]['native_event_code'],rows[addr]['group_bits'])==(code,group),addr
    assert rows['0x200A0']['serial']['known_mask']=='0xFFFFFE00'
    assert rows['0x200A0']['payload']['known_mask']=='0x00000000'
    assert result['direct_calls']==146
    # Insertion mode a0 is not a request header: a1 is built across blocks.
    inserts = {r['callsite']: r for r in analyze(blob, 0x49BB0)['calls']}
    assert inserts['0x4B768']['group_bits'] is None
    assert inserts['0x49EA8']['native_event_code'] is None
    assert inserts['0x4A14C']['payload']['known_value'] == '0x00000000'
    assert inserts['0x4A14C']['payload']['known_mask'] == '0xFFFFFFFF'

    # Ensure unproven code 0x12 at the known battle site stays unknown when its
    # constant was constructed across a block/call boundary. No nearby-LUI guess.
    assert rows['0x34658']['native_event_code'] is None
    assert sum(r['native_event_code'] is None for r in result['calls'])>0
    for bad in (b'',blob[:-1]):
        try:analyze(bad)
        except ValueError:pass
        else:raise AssertionError('wrong binary accepted')
    # Known-bit outputs must agree with concrete realizations, including masks.
    rng=random.Random(0x49140)
    for _ in range(500):
        x,y=rng.getrandbits(32),rng.getrandbits(32)
        mx,my=rng.getrandbits(32),rng.getrandbits(32)
        a,b=(x&mx,mx),(y&my,my)
        for kind,actual in [('and',x&y),('or',x|y),('xor',x^y)]:
            v,m=logical(a,b,kind);assert actual&m==v,(kind,a,b)
        for fn in (0,2,3):
            sa=rng.randrange(32);regs=[UNKNOWN]*32;regs[2]=a
            step(regs,(2<<16)|(4<<11)|(sa<<6)|fn)
            actual=((x<<sa)&U32 if fn==0 else x>>sa if fn==2 else ((x if x<0x80000000 else x-0x100000000)>>sa)&U32)
            v,m=regs[4];assert actual&m==v,(fn,sa,a,regs[4])
        sa=rng.randrange(32);regs=[UNKNOWN]*32;regs[2]=a
        step(regs,(1<<21)|(2<<16)|(4<<11)|(sa<<6)|2)
        actual=((x>>sa)|(x<<(32-sa)))&U32
        v,m=regs[4];assert actual&m==v,('rotr',sa,a,regs[4])
    regs=[known(0x10200000)]*32
    step(regs,(35<<26)|(4<<16)) # lw a0 invalidates stale event bits
    assert regs[4]==UNKNOWN
    step(regs,(56<<26)|(5<<16)) # sc writes its status into rt
    assert regs[5]==UNKNOWN
    step(regs,(31<<26)|(6<<16)|(7<<11)|32) # unmodeled special3 clears both possible writers
    assert regs[6]==regs[7]==UNKNOWN
    print('PASS static event inventory: exact numeric fields, delay-slot serial, unknown preservation, 500 seeded known-bit trials')

if __name__=='__main__':main()
