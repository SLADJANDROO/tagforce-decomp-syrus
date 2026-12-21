#!/usr/bin/env python3
"""Replay CMD 49 selection and physical permutation of face-down monsters."""
import native_constructor_cases as native

f = native.f
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
COMMAND_STAGE = 0x10D8D0
SEED = 0x111C58
PRODUCER = 0xC46BC
CONSUMER = 0xCBECC


def field(side, slot):
    return f.BASE + side * 0xFAC + 0x30 + 20 * slot


def prepare(side, mask, seed):
    native.setup()
    f.EXTRA_WRITE_RANGES += ((SEED, SEED + 4), (COMMAND_STAGE, COMMAND_STAGE + 4))
    f.COPY_SIZES={20}
    f.put(SEED, seed)
    f.put(ACTIVE, 1)
    f.put(COMMAND_STAGE, 0)
    for player in (0, 1):
        for slot in (0, 2, 4):
            addr=field(player,slot)
            f.put(addr,f.descriptor(100+player*8+slot))
            f.u.mem_write(addr+6, f.struct.pack("<2H", 1, int(slot==2)))
            f.put(addr+16,0x80+slot)
    f.u.mem_write(PACKET,f.struct.pack("<4H", side<<15 | 0x49, seed&65535,seed>>16,mask))


def run():
    native.enable(PRODUCER,CONSUMER,0xCD8C4,0x478B8,0x47884)
    f.EXTRA_ENDPOINTS[0xCD700]=0
    f.EXTRA_ENDPOINTS[0xD9994]=0
    f.EXTRA_CODE_RANGES += ((PRODUCER,0xC4790),(CONSUMER,0xCC1C4),(0x47884,0x478E8))
    assert f.word(0x10A21C + 4*0x49)==0xCDD8C
    assert f.word(0xCDD8C)==0x0C032FB3
    for side in (0,1):
        for seed in (0,0x138E):
            mask=0x11
            prepare(side,mask,seed)
            native.call(PRODUCER,(side,0x1F))
            assert (0xCD700,(side<<15 | 0x49,seed&65535,seed>>16,mask)) in f.calls
            low,high=(f.word(field(side,slot)) for slot in (0,4))
            next_seed=(seed*0x343FD+0x269EC3)&0xFFFFFFFF
            swaps=((next_seed>>16)&0x7FFF)<0x4000
            native.call(0xCD8C4,())
            assert (f.word(field(side,0)),f.word(field(side,4)))==((high,low) if swaps else (low,high))
            assert f.word(field(side,2))==f.descriptor(102+side*8)
            assert f.word(field(side^1,0))==f.descriptor(100+(side^1)*8)
            assert f.word(SEED)==next_seed
            assert f.word(COMMAND_STAGE)==1 and f.word(ACTIVE)==1
            assert sum(pc==0xD9994 for pc,_ in f.calls)==4
            assert f.calls[-1]==(0xF7588,(0x27,side,mask,0))
            f.snapshot_queries[0xF75D0]=1
            native.call(0xCD8C4,())
            assert f.word(ACTIVE)==1 and not any(pc==0xF7650 for pc,_ in f.calls)
            f.snapshot_queries[0xF75D0]=0
            native.call(0xCD8C4,())
            assert f.word(ACTIVE)==0 and not any(pc==0xF7650 for pc,_ in f.calls)
        prepare(side,1,0)
        native.call(0xCD8C4,())
        assert f.word(ACTIVE)==0 and not any(pc==0xF7650 for pc,_ in f.calls)
    print("PASS CMD 49 native producer and selected field permutation, including identity order and one-slot rejection")


if __name__=="__main__":
    run()
