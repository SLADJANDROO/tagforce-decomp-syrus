#!/usr/bin/env python3
"""Replay CMD 59 deck reversal and the accompanying global bit update."""
import native_constructor_cases as native

f = native.f
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
STAGE = 0x10D8D0
FLAGS = 0x110444


def run():
    native.enable(0xCD8C4, 0xD5670, 0xD7F84, 0xDFE38, 0xDE650)
    f.EXTRA_ENDPOINTS[0xCD700] = 0
    f.EXTRA_CODE_RANGES += ((0xC0658, 0xC066C), (0xD5670, 0xD56EC),
                            (0xD7F84, 0xD7FD0), (0xDFE38, 0xDFEE8))
    assert f.word(0x10A21C + 4*0x59) == 0xCDE8C
    for value in (0, 1):
        for counts in ((0, 1), (2, 5), (5, 2)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((FLAGS, FLAGS+4),)
            f.put(FLAGS, 0x81 | (0 if value else 4))
            native.call(0xC0658, (value,))
            commands=[args for pc,args in f.calls if pc==0xCD700]
            assert commands==[(0x59,value,0,0)]
            f.u.mem_write(PACKET,f.struct.pack("<4H",*commands[0]))
            decks=[]
            for side,count in enumerate(counts):
                state=f.BASE+side*0xFAC
                cards=[f.descriptor(20+side*16+i) for i in range(count)]
                f.put(state+0x10,count)
                for i,card in enumerate(cards):
                    f.put(state+0x3A0+i*4,card)
                decks.append((state,cards))
            f.put(ACTIVE,1)
            f.put(STAGE,1)
            native.call(0xCD8C4,())
            assert f.word(ACTIVE)==1 and 0xD56A0 not in f.executed
            f.put(STAGE,0)
            for repetition in (0,1):
                f.put(ACTIVE,1)
                native.call(0xCD8C4,())
                for state,cards in decks:
                    assert f.word(state+0x10)==len(cards)
                    assert [f.word(state+0x3A0+i*4) for i in range(len(cards))]==(
                        cards[::-1] if repetition==0 else cards)
                assert f.word(FLAGS)==(0x81 | (4 if value else 0))
                assert f.word(ACTIVE)==0
                assert [args for pc,args in f.calls if pc==0xF7588]==[
                    (0x14,0,13,0),(0x14,1,13,0)]
    print("PASS CMD 59 producer and dispatcher: both Deck arrays reverse; stage guard, bit 2 and repeat verified")


if __name__=="__main__":
    run()
