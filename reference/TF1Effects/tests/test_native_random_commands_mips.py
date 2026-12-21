#!/usr/bin/env python3
"""Replay gameplay random outcomes before the presentation commands consume them."""
import native_constructor_cases as native

f = native.f
RNG = 0x111C58
RESULT = 0x111D1C
RANDOM_STAGE = 0x111D08
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
COMMAND_STAGE = 0x10D8D0


def draws(seed, limit, count):
    for _ in range(count):
        seed = (seed * 0x343FD + 0x269EC3) & 0xFFFFFFFF
        yield limit * ((seed >> 16) & 0x7FFF) >> 15


def run():
    native.enable(0xCD8C4, 0x47884, 0x478B8, 0xD6070, 0xD6154)
    f.EXTRA_ENDPOINTS[0xCD700] = 0
    f.EXTRA_CODE_RANGES += ((0x2D3BC,0x2D63C),(0x2D63C,0x2D810),
                            (0x47884,0x478E8),(0xD6070,0xD61FC))
    cases=0
    for side in (0,1):
        for command,producer,limit in ((0x5C,0x2D3BC,2),(0x5D,0x2D63C,6)):
            for seed in (0,0x12345678):
                for count in ((1,3,16) if command==0x5C else (1,3)):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((RNG,RNG+4),(RANDOM_STAGE,RANDOM_STAGE+4),
                                             (RESULT,RESULT+8),(COMMAND_STAGE,COMMAND_STAGE+4))
                    f.put(RNG,seed)
                    f.put(0x111D00,side)
                    f.put(RANDOM_STAGE,0)
                    params=(1<<8)|count if command==0x5C else count-1
                    f.u.mem_write(0x111D0C,f.struct.pack("<2H",37,params))
                    native.call(producer,())
                    packets=[args for pc,args in f.calls if pc==0xCD700]
                    results=list(draws(seed,limit,count))
                    if command==0x5C:
                        packed=0
                        for result in results:
                            packed=(packed<<1)|result
                        assert packets==[(side<<15|command,37,params,packed)]
                        assert f.struct.unpack("<2H",f.u.mem_read(RESULT,4))==(packed,sum(results))
                    else:
                        results=[r+1 for r in results]
                        assert packets==[(side<<15|command,37,result,0) for result in results]
                        assert list(f.struct.unpack(f"<{count}H",f.u.mem_read(RESULT,count*2)))==results
                    assert f.word(RANDOM_STAGE)==1
                    for packet in packets:
                        f.u.mem_write(PACKET,f.struct.pack("<4H",*packet))
                        f.put(ACTIVE,1)
                        f.put(COMMAND_STAGE,0)
                        seed_before_ui=f.word(RNG)
                        results_before_ui=bytes(f.u.mem_read(RESULT,6))
                        native.call(0xCD8C4,())
                        assert f.word(RNG)==(seed_before_ui*0x343FD+0x269EC3)&0xFFFFFFFF
                        assert bytes(f.u.mem_read(RESULT,6))==results_before_ui
                        assert f.word(COMMAND_STAGE)==1 and f.word(ACTIVE)==1
                        ui=[args for pc,args in f.calls if pc==0xF7588]
                        expected=(0x37,side|37<<8,params,packed) if command==0x5C else (0x38,side,37,packet[2])
                        assert ui==[expected], (command,ui,expected)
                        prior_seed=f.word(RNG)
                        f.snapshot_queries[0xF75D0]=1
                        native.call(0xCD8C4,())
                        assert f.word(ACTIVE)==1 and f.word(RNG)==prior_seed
                        f.snapshot_queries[0xF75D0]=0
                        native.call(0xCD8C4,())
                        assert f.word(ACTIVE)==0 and f.word(RNG)==prior_seed
                    cases+=1
    print(f"PASS coin and die producer-to-consumer results: {cases} contrasts")


if __name__=="__main__":
    run()
