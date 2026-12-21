#!/usr/bin/env python3
"""Compare the native adjudication latch with terminal result publication."""
import native_constructor_cases as native

f=native.f
TURN=0x10C084
RESULT=0x111C74
TERMINAL_STAGE=0x111C88
PUBLIC_RESULT=0x10C2A4


def run():
    native.enable(0x47D40,0x47BB0,0x47A90,0x47B1C,0x483C4,0xF6F8C,0xF6FA4)
    f.EXTRA_CODE_RANGES += ((0x483C4,0x48508),(0xF6F8C,0xF6FB0))
    f.EXTRA_ENDPOINTS[0xCE07C]=1
    assert f.word(0x10AC9C+3*4)==0
    cases=0
    for turn in (0,1):
        for result,turn_reason,opponent_reason in ((1,1,0),(2,0,2),(3,2,2)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C74,0x111C78),(PUBLIC_RESULT,PUBLIC_RESULT+8))
            f.put(TURN,turn)
            f.put(0x111C60,turn)
            f.put(0x111C64,0)
            f.put(0x111C68,0)
            f.put(0x111C7C,0)
            f.put(0x110454,0)
            f.put(RESULT,0)
            f.put(PUBLIC_RESULT,0)
            f.put(PUBLIC_RESULT+4,0)
            for player in (0,1):
                base=f.BASE+player*0xFAC
                reason=opponent_reason if player==turn else turn_reason
                f.put(base,0 if reason==1 else 8000)
                f.put(base+0x20,int(reason==2))
            assert native.call(0x47D40,())==1
            assert f.word(RESULT)==result,(turn,result,f.word(RESULT),f.calls)
            assert f.word(f.BASE+turn*0xFAC+0x2C)==turn_reason
            assert f.word(f.BASE+(turn^1)*0xFAC+0x2C)==opponent_reason
            f.put(TERMINAL_STAGE,2)
            assert native.call(0x483C4,())==0
            assert f.word(PUBLIC_RESULT)==0 and f.word(PUBLIC_RESULT+4)==0
            f.put(TERMINAL_STAGE,3)
            assert native.call(0x483C4,())==1
            assert f.word(PUBLIC_RESULT)==result
            reason=opponent_reason if result==2 else turn_reason
            assert f.word(PUBLIC_RESULT+4)==reason
            assert native.call(0xF6F8C,())==result
            assert native.call(0xF6FA4,())==reason
            cases+=1
    print(f'PASS duel result publication: {cases} native adjudication-to-output contrasts')


if __name__=='__main__':
    run()
