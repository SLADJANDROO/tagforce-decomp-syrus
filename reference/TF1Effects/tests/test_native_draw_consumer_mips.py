#!/usr/bin/env python3
"""Original draw consumer and physical Deck->Hand helpers; imports controlled."""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.mips_const import *
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256
binary = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(binary).hexdigest() == EU_SHA256
sh = struct.unpack_from('<I', binary, 32)[0]
sections = [struct.unpack_from('<10I', binary, sh + 40*i) for i in range(struct.unpack_from('<H', binary, 48)[0])]
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KF)
u.mem_map(0, 0x120000)
u.mem_map(0x200000, 0x10000)
for s in sections:
    if s[2] & 2 and s[1] != 8:
        u.mem_write(s[3], binary[s[4]:s[4]+s[5]])
def word(addr): return struct.unpack('<I', u.mem_read(addr, 4))[0]
def put(addr, value): u.mem_write(addr, struct.pack('<I', value))
assert word(0x10A21C+0x55*4)==0xCDE4C
assert word(0xCDE4C)==0x0C03532F and word(0xCDE50)==0
STOP, STACK = 0x203000, 0x208000
calls=[];busy=0;reject_kind=0;redirect_type=0;visibility=0
prevent=0;admission_result=1;free_zone=1;summon_gate=1
native_fusion_append = False
def hook(uc,pc,size,data):
    regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
    if pc == 0xF7650:
        dst, src, length = (uc.reg_read(r) for r in regs[:3])
        assert length == 8
        uc.mem_write(dst, bytes(uc.mem_read(src, length)))
        uc.reg_write(UC_MIPS_REG_V0, dst)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
        return
    if pc in (0xDADC0,0xE1220,0xDB044,0xBD210,0xBD268,0xC08C4,0xC0A10,0xA9E94,0x49E40,0xB8E68,0xE0A38,0xC17DC,0xF7468,0xE2BB0,0xD8574,0x21BE4):
        args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
        value=prevent if pc==0xE1220 else admission_result if pc==0x49E40 else free_zone if pc==0xE2BB0 else summon_gate if pc==0xD8574 else 0
        uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
    if pc in (0xF7588,0xF75D0,0xFC160,0xFC110,0xD7C70,0xD7FD0) or (pc==0xDF730 and not native_fusion_append):
        args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
        value=busy if pc==0xF75D0 else reject_kind if pc==0xFC160 else redirect_type if pc==0xFC110 else visibility if pc==0xD7C70 else 0
        uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
    if not(0xDF730<=pc<0xDF794 or 0xD4CBC<=pc<0xD4FFC or 0xDFAD0<=pc<0xDFB10 or 0xDF934<=pc<0xDF9F4 or 0xE9E0C<=pc<0xE9ED8 or 0xDE644<=pc<0xDE650 or 0xBE2B8<=pc<0xBEC04 or 0xCD700<=pc<0xCD7D8 or 0x9A8BC<=pc<0x9A980 or 0xDF088<=pc<0xDF0FC or 0x46ED8<=pc<0x46F94
           or 0x45DE8<=pc<0x45EC8 or 0xCE07C<=pc<0xCE2D4 or 0xCD8C4<=pc<0xCDF90):
        raise AssertionError(hex(pc))
def write(uc, access, addr, size, value, data):
    assert 0x200000 <= addr < 0x210000 or 0x10C000 <= addr < 0x112000, hex(addr)

u.hook_add(UC_HOOK_CODE, hook)
u.hook_add(UC_HOOK_MEM_WRITE, write)
# Original descriptor copy uses COP1 word loads/stores, not arithmetic.
u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | (1 << 29))


BASE=0x10E4EC
KEYS=(1,2,3,258,511)
CARDS=[6312|((k&1)<<13)|((k>>1)<<22)|0x40000000 for k in KEYS]
def invoke(pc=0xD4CBC,args=()):
    for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
    u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
    for r,v in ((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC)):u.reg_write(r,v)
    calls.clear();u.emu_start(pc,STOP,count=10000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
    assert u.reg_read(UC_MIPS_REG_S0)==0x1234 and u.reg_read(UC_MIPS_REG_S1)==0x5678 and u.reg_read(UC_MIPS_REG_S2)==0x9ABC

def setup(p,n,requested,hand):
    for q in (0,1):
        base=BASE+q*0xFAC
        u.mem_write(base,b'\0'*0xFAC)
        put(base+16,n);put(base+12,hand)
        u.mem_write(base+0x3A0,struct.pack('<5I',*CARDS))
        u.mem_write(base+0x120,struct.pack('<2I',0x12345678,0x87654321))
    u.mem_write(0x10D0C0,struct.pack('<4H',0x55|(p<<15),1,requested,0))
    put(0x10D8D0,0);put(0x10D8CC,1);put(0x110444,0);put(0x111C6C,0)
def hand_words(p,n):return list(struct.unpack('<'+str(n)+'I',u.mem_read(BASE+p*0xFAC+0x120,4*n))) if n else []
assert struct.unpack('<6I',u.mem_read(0x1082F4,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
scenarios=0
for p in (0,1):
 for n in (0,1,2,5):
  for requested in (0,1,2,3,5,6):
   for hand in (0,2):
    for visibility in (0,1):
     setup(p,n,requested,hand)
     other=bytes(u.mem_read(BASE+(1-p)*0xFAC,0xFAC))
     existing=hand_words(p,hand);invoke()
     if requested==0:
         assert word(0x10D8CC)==0 and not calls
     elif n==0:
         assert word(BASE+p*0xFAC+32)==1 and word(0x10D8CC)==0 and not calls
         assert word(0x10D0C4)&0xFFFF==requested
     else:
         assert word(0x10D8D0)==1 and word(0x10D8CC)==1
         assert [(pc,a[:3]) for pc,a in calls]==[(0xF7588,(63,p,requested))]
         busy=1
         for _ in range(2):
             invoke();assert [pc for pc,_ in calls]==[0xF75D0]
             assert word(BASE+p*0xFAC+16)==n and word(BASE+p*0xFAC+12)==hand
         busy=0
         moved=0;iterations=0
         while word(0x10D8CC):
             iterations+=1;assert iterations<=2*requested+2
             invoke()
             if any(pc==0xFC160 for pc,_ in calls):
                 moved+=1
                 assert word(0x10D8D0)==2
                 assert hand_words(p,hand+moved)==existing+CARDS[:moved]
                 assert word(BASE+p*0xFAC+16)==n-moved
                 remaining=list(struct.unpack('<'+str(n-moved)+'I',u.mem_read(BASE+p*0xFAC+0x3A0,4*(n-moved)))) if n>moved else []
                 assert remaining==CARDS[moved:n]
                 ui=[a for pc,a in calls if pc==0xF7588]
                 assert len(ui)==1 and ui[0][:3]==(24,KEYS[moved-1],26|p), (p,n,requested,hand,moved,ui)
                 assert ui[0][3]==(22|p|((hand+moved-1)<<6)|(visibility<<14))
         assert moved==min(n,requested)
         assert word(BASE+p*0xFAC+32)==int(requested>n)
         assert word(0x10D0C4)&0xFFFF==max(requested-n,0)
     assert bytes(u.mem_read(BASE+(1-p)*0xFAC,0xFAC))==other
     scenarios+=1
# Property/redirect endpoints are controlled negative boundaries: removed from
# Deck does not universally mean inserted into the target player's Hand.
for p in (0,1):
 for mode in (1,2):
    setup(p,2,1,0);reject_kind=int(mode==1);redirect_type=3 if mode==2 else 0
    invoke();invoke()
    assert word(BASE+p*0xFAC+16)==1 and word(BASE+p*0xFAC+12)==0
    assert sum(pc==0xDF730 for pc,_ in calls)==int(mode==2)
    invoke();assert word(0x10D8CC)==0
reject_kind=0;redirect_type=0;visibility=0
# Zero count skips all movement; out-of-range consumer phase is inert.
for p in (0,1):
 setup(p,2,1,0);put(0x10D8D0,3);invoke()
 assert not calls and word(BASE+p*0xFAC+16)==2 and word(0x10D8CC)==1
print(f'PASS original CMD55 draw consumer: {scenarios} player/Deck/request/Hand cases,UI-busy retries,full physical Deck->Hand transfer,shortfall flag,zero/unknown-phase/redirect negatives; property/UI/visibility/redirect endpoints controlled,no game/event-admission proof')

# Actual BEBFC producer + core + CD700, without executing consumers. Ordinary
# and native special-card positives distinguish collector25 from native trigger requests.
producer_cases=0
for p in (0,1):
 for n in (0,1,2,5):
  for requested in (0,1,2,5,6):
   setup(p,n,requested,0)
   put(0x10D8C8,0);put(0x10C088,0);put(0x111C6C,1)
   before=bytes(u.mem_read(BASE+p*0xFAC,0xFAC))
   invoke(0xBEBFC,(p,requested,0xDEAD,0xBEEF))
   assert word(0x10D8C8)==requested
   assert bytes(u.mem_read(BASE+p*0xFAC,0xFAC))==before
   for i in range(requested):
       assert bytes(u.mem_read(0x10D0C8+8*i,8))==struct.pack('<4H',0x55|(p<<15),1,1,0)
   collectors=[a for pc,a in calls if pc==0xA9E94]
   assert len(collectors)==(requested if requested<=n else 0)
   for i,a in enumerate(collectors):
       assert a[0]==25 and a[1]&0x1FF==KEYS[i]
       assert (a[1]>>9)&1==p and (a[1]>>10)&1==1
   assert not any(pc==0x49E40 for pc,_ in calls)
   assert u.reg_read(UC_MIPS_REG_V0)==int(0<requested<=n)
   producer_cases+=1
# Preventing native gate exits before command insertion or collector25.
for p in (0,1):
 setup(p,2,1,0);put(0x10D8C8,0);put(0x111C6C,1);prevent=1
 invoke(0xBEBFC,(p,1,0,0))
 assert word(0x10D8C8)==0 and not any(pc==0xA9E94 for pc,_ in calls)
 assert [(a[0],a[1]) for pc,a in calls if pc==0xBD210]==[(1-p,6027)]
 assert u.reg_read(UC_MIPS_REG_V0)==0
prevent=0
# Native card6092 has a group2 main row; queued native trigger uses physical key.
# This is not evidence of custom Group1 admission. By contrast,
# otherwise-identical6312 does not. Not generic custom draw-event admission.
for p in (0,1):
 for admission_result in (0,1):
  setup(p,1,1,0);put(0x10D8C8,0);put(0x111C6C,1)
  put(BASE+p*0xFAC+0x3A0,(CARDS[0]&~0x1FFF)|6092)
  invoke(0xBEBFC,(p,1,0,0))
  requests=[a for pc,a in calls if pc==0x49E40]
  assert len(requests)==1
  assert requests[0][0]==(0x32500000|(p<<31)|6092) and requests[0][1]==KEYS[0]
  assert requests[0][2]&0x1FF==KEYS[0]
print(f'PASS original BEBFC/BE2B8/CD700 producer: {producer_cases} request cases,prevention and native6092 queued-trigger positives/6312 negatives; collector before movement,oversize request schedules but skips collector; queries/batch/trigger admission controlled,no generic draw-event proof')

# The producer return describes eligibility, while the FIFO count proves
# admission of each individual 0x55 packet.
for side in (0, 1):
 for queued, native_state, deck, requested, accepted in (
  (255, 0, 2, 2, 1), (256, 0, 2, 2, 0),
  (0, 3, 2, 2, 0), (0, 0, 1, 2, 2),
 ):
  setup(side, deck, requested, 0)
  put(0x10D8C8, queued)
  put(0x10C088, native_state)
  put(0x111C6C, 1)
  samples = []

  def sample_admission(uc, pc, size, data):
   samples.append((pc, word(0x10D8C8)))

  hooks = [u.hook_add(UC_HOOK_CODE, sample_admission, begin=pc, end=pc)
           for pc in (0xBE454, 0xBE45C)]
  try:
   invoke(0xBEBFC, (side, requested, 0, 0))
  finally:
   for handle in hooks:
    u.hook_del(handle)
  assert word(0x10D8C8) == queued + accepted, (side, samples)
  assert len(samples) == 2*requested, samples
  assert [after - before for (_, before), (_, after) in zip(samples[::2], samples[1::2])] == (
   [1]*accepted + [0]*(requested-accepted)), samples
  assert u.reg_read(UC_MIPS_REG_V0) == int(requested <= deck)
print('PASS draw FIFO admission: eight partial, full, blocked, and overdraw contrasts')

# The card callback at 0x7CD78 requests three draws through the common builder.
for side in (0, 1):
 for queued in (0, 254, 256):
  setup(side, 5, 0, 0)
  put(0x10D8C8, queued)
  invoke(0xBE2B8, (side, 3, 0))
  accepted = min(3, 256 - queued)
  assert word(0x10D8C8) == queued + accepted
  for index in range(accepted):
   packet = struct.unpack('<4H', u.mem_read(0x10D0C8 + 8*(queued + index), 8))
   assert packet == (0x55 | (side << 15), 0, 1, 0)
print('PASS six three-draw builder cases with full and partial FIFO admission')


# Fixed-size opening producer: command 1, then two draws of five.
for first in (0, 1):
 for queued, remote_block in ((0, 0), (254, 0), (0, 1)):
  setup(first, 5, 0, 0)
  put(0x10C090, first)
  put(0x10C088, 2 if remote_block else 0)
  put(0x10C08C, 2 if remote_block else 0)
  put(0x111C7C, remote_block)
  put(0x10D8C8, queued)
  u.reg_write(UC_MIPS_REG_SP, STACK)
  u.emu_start(0x45DE8, 0x45EC8, count=10000)
  assert u.reg_read(UC_MIPS_REG_PC)==0x45EC8
  expected = [] if remote_block else [
   (1, 0, 0, 0), (0x55 | first << 15, 0, 5, 0), (0x55 | (first ^ 1) << 15, 0, 5, 0),
  ][:256-queued]
  assert word(0x10D8C8)==queued+len(expected)
  for index, packet in enumerate(expected, queued):
   assert bytes(u.mem_read(0x10D0C8+8*index, 8))==struct.pack('<4H', *packet)
  assert word(0x111C60)==first
for address in (0x10C088, 0x10C08C, 0x111C7C):
 put(address, 0)
print('PASS fixed opening draws: six ordered, capacity, and remote-gated cases')


# Synthetic queue-produced callback contexts, not actual queue admission.
# Resolver uses physical Hand lookup, never only printed ID.
resolver_cases=0
for p in (0,1):
 for index in (0,1):
  for failure in (0,1,2,3):
   setup(p,0,0,2)
   free_zone=int(failure!=1);summon_gate=int(failure!=2)
   words=[6092|((k&1)<<13)|((k>>1)<<22) for k in (1,511)]
   u.mem_write(BASE+p*0xFAC+0x120,struct.pack('<2I',*words))
   physical=(1,511)[index] if failure!=3 else 258
   ctx=0x201100
   u.mem_write(ctx,struct.pack('<HHHH',6092,p,physical<<6,0)+b'\0'*16)
   invoke(0x9A8BC,(ctx,))
   requests=[a for pc,a in calls if pc==0x21BE4]
   assert len(requests)==int(failure==0)
   if requests:assert requests[0]==(p,BASE+p*0xFAC+0x120+4*index,1,6092<<16)
   assert u.reg_read(UC_MIPS_REG_V0)==0
   resolver_cases+=1
print(f'PASS Watapon original resolver+physical Hand lookup: {resolver_cases} reindex/same-ID/key/capacity/permission cases; synthetic context,constructor controlled,no trigger admission or summon arrival proof')

for first in (0, 1):
    for sizes in ((2, 3), (3, 2)):
        setup(first, 5, 0, 0)
        busy = reject_kind = redirect_type = visibility = 0
        put(0x10C090, first)
        put(0x10C088, 0)
        put(0x10D8C8, 0)
        put(0x10D8CC, 0)
        put(0x111CF4, 0)
        for side, count in enumerate(sizes):
            put(BASE + side * 0xFAC + 0x0C, count)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.emu_start(0x46ED8, 0x46F94, count=2000)
        assert u.reg_read(UC_MIPS_REG_PC) in (0x46F90, 0x46F94)
        assert word(0x10D8C8) == 2
        arrivals = []
        handle = u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data:
                            arrivals.append(uc.reg_read(UC_MIPS_REG_A0)),
                            begin=0xDFAD0, end=0xDFAD0)
        for _ in range(80):
            invoke(0xCE07C)
            if not word(0x10D8C8) and not word(0x10D8CC) and not word(0x111CF4):
                break
        else:
            raise AssertionError('opening draw batches did not drain')
        u.hook_del(handle)
        assert arrivals == [first] * sizes[first] + [first ^ 1] * sizes[first ^ 1]
        for side, count in enumerate(sizes):
            state = BASE + side * 0xFAC
            assert word(state + 0x0C) == count
            assert word(state + 0x10) == 5 - count
            assert hand_words(side, count) == CARDS[:count]
print('PASS 5G10.393: four opening hand batches from native producer through FIFO and draw commit')

# Separate queue admission from the latch write in the original dispatcher.
for side in (0, 1):
    for deck in (0, 1):
        setup(side, deck, 1, 0)
        for address in (0x10D8C8, 0x10D8CC, 0x10C088, 0x111CF4, 0x111CAC):
            put(address, 0)
        put(0x111C6C, 1)
        invoke(0xBEBFC, (side, 1, 0, 0))
        assert word(0x10D8C8) == 1 and word(0x111CAC) == 0
        observed = []

        def observe_draw_dispatch(uc, pc, size, data):
            observed.append((pc, word(0x111CAC), word(0x10D0C0) & 0xFFFF))

        hooks = [u.hook_add(UC_HOOK_CODE, observe_draw_dispatch, begin=pc, end=pc)
                 for pc in (0xCD8C4, 0xD4CBC)]
        try:
            for _ in range(8):
                invoke(0xCE07C)
                if observed:
                    break
        finally:
            for handle in hooks:
                u.hook_del(handle)
        opcode = 0x55 | side << 15
        assert observed == [(0xCD8C4, 0, opcode), (0xD4CBC, 1, opcode)]
        assert word(0x10D8C8) == 0 and word(0x111CAC) == 1
        assert word(BASE + side * 0xFAC + 0x20) == (not deck)
print('PASS draw admission and dispatch latch: four empty/nonempty Deck cases')

# Observe the exact dispatcher boundary used by DRAW_BATCH_COMPLETED.
def check_draw_batch_boundary():
    global redirect_type
    for side in (0, 1):
        for deck, requested, redirect in ((2, 2, 0), (1, 2, 0), (0, 1, 0),
                                          (2, 0, 0), (1, 1, 3)):
            setup(side, deck, requested, 0)
            redirect_type = redirect
            samples = []

            def sample_batch(uc, pc, size, data):
                samples.append((word(0x10D8D0), word(0x10D0C4) & 0xFFFF,
                                word(0x10D8CC)))

            hooks = [u.hook_add(UC_HOOK_CODE, sample_batch, begin=pc, end=pc)
                     for pc in (0xCDE4C, 0xCDE54)]
            try:
                for _ in range(2 * requested + 3):
                    if not word(0x10D8CC):
                        break
                    invoke(0xCD8C4)
                assert word(0x10D8CC) == 0
            finally:
                for handle in hooks:
                    u.hook_del(handle)
            assert len(samples) % 2 == 0
            completed = [(before, after) for before, after in
                         zip(samples[::2], samples[1::2])
                         if before == (2, 1, 1) and after[1:] == (0, 0)]
            assert len(completed) == int(0 < requested <= deck), samples
            assert word(BASE + side * 0xFAC + 12) == (0 if redirect else min(deck, requested))
    redirect_type = 0


check_draw_batch_boundary()
print('PASS draw batch boundary: ten dispatcher cases including redirected completion')

# Run the real Fusion Deck append reached by a redirected draw. The classifier
# is controlled, but the selected destination, descriptor copy and counts are native.
def check_draw_fusion_redirect():
    global redirect_type, native_fusion_append
    redirect_type = 3
    native_fusion_append = True
    try:
        for drawing_side in (0, 1):
            for destination_side in (0, 1):
                setup(drawing_side, 1, 1, 0)
                source = BASE + drawing_side * 0xFAC
                destination = BASE + destination_side * 0xFAC
                other = BASE + (destination_side ^ 1) * 0xFAC
                moved = (CARDS[0] & ~(1 << 13)) | (destination_side << 13)
                put(source + 0x3A0, moved)
                put(destination + 0x18, 1)
                put(destination + 0x620, CARDS[1])
                observed = []

                def capture_boundary(uc, pc, size, data):
                    entry = uc.reg_read(UC_MIPS_REG_A1) if pc == 0xDF730 else 0
                    observed.append((pc, word(source + 0x10), word(destination + 0x18),
                                     uc.reg_read(UC_MIPS_REG_A0) if entry else None,
                                     word(entry) if entry else None))

                handles = [u.hook_add(UC_HOOK_CODE, capture_boundary, begin=pc, end=pc)
                           for pc in (0xDFAEC, 0xDF730)]
                try:
                    invoke()
                    invoke()
                    invoke()
                finally:
                    for handle in handles:
                        u.hook_del(handle)
                assert observed == [(0xDFAEC, 0, 1, None, None),
                                    (0xDF730, 0, 1, destination_side, moved)]
                assert word(source + 0x10) == 0 and word(source + 0x0C) == 0
                assert word(destination + 0x18) == 2 and word(other + 0x18) == 0
                assert word(destination + 0x620) == CARDS[1]
                assert word(destination + 0x624) == moved
                assert word(0x10D8CC) == 0 and word(source + 0x20) == 0
    finally:
        redirect_type = 0
        native_fusion_append = False


check_draw_fusion_redirect()
print('PASS draw redirect: four native Fusion Deck commits including cross-side cases')
