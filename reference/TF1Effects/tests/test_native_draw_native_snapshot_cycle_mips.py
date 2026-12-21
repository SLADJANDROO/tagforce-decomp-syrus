#!/usr/bin/env python3
"""Original outer-pump cycle with native dependencies through step128."""
import native_draw_completion_fixture as f
f.DEPENDENCY_LEVEL=3
assert f.run_cases("complete",outer_pump=True)==64
print("PASS 5G10.128:64 original outer-pump cycle cases,native dependencies level3;controlled imports,no game proof")
# Native47BB0 status ladder. Query providers remain explicitly controlled.
cases=0
for p in (0,1):
 own=f.BASE+p*0xFAC;other=f.BASE+(1-p)*0xFAC
 for case,expected in [('normal',0),('opposite20',2),('own20',0),('five_queries',3),('four_queries',4),('first_rule',6),('first_rule_empty',0),('second_rule',7),('own28',8),('opposite_lp',1),('late_lower_lp',9),('late_equal_lp',0)]:
  f.snapshot_queries.clear()
  for side in (0,1):
   f.put(f.BASE+side*0xFAC,8000);f.put(f.BASE+side*0xFAC+0x20,0);f.put(f.BASE+side*0xFAC+0x28,0)
  f.put(0x111C60,p);f.put(0x111C64,0);f.put(0x111C68,0);f.put(0x110454,0)
  if case=='opposite20':f.put(other+0x20,1)
  if case=='own20':f.put(own+0x20,1)
  if case=='five_queries':f.snapshot_queries[0xEA298]=1
  if case=='four_queries':f.snapshot_queries[0xE0C90]=1
  if case.startswith('first_rule'):
   f.snapshot_queries[(0xDAF9C,(p,11,5406))]=1
   f.snapshot_queries[0xE2354]=1 if case=='first_rule' else 0
  if case=='second_rule':f.snapshot_queries[(0xDAF9C,(p,11,5788))]=1
  if case=='own28':f.put(own+0x28,1)
  if case=='opposite_lp':f.put(other,0)
  if case.startswith('late_'):
   f.put(0x111C64,4);f.put(other,7999 if case=='late_lower_lp' else 8000)
  assert f.invoke(0x47BB0,(p,))==expected,(p,case,f.calls)
  assert f.word(0x110454)==int(case.startswith('first_rule'))
  if case in ('opposite20','own20'):assert not f.calls
  if case=='five_queries':assert [a[1] for pc,a in f.calls]==[4023,4024,4025,4026,4027]
  if case=='four_queries':assert len([pc for pc,a in f.calls if pc==0xE0988])==4
  cases+=1
print(f'PASS 5G10.128:{cases} native snapshot cases,status0/1/2/3/4/6/7/8/9,side selection,guard short-circuit,110454 side effect;query providers controlled')

# 47D40 combines the two side-relative evaluations into a result and reasons.
f.EXTRA_CODE_RANGES += ((0x47D40, 0x47E70),)
f.EXTRA_WRITE_RANGES += ((0x111C74, 0x111C78), (f.BASE+0x2C, f.BASE+0x30), (f.BASE+0xFD8, f.BASE+0xFDC))
for turn_side in (0, 1):
 for own_shortfall, other_shortfall, expected_result in (
  (0, 0, 0), (0, 1, 1), (1, 0, 2), (1, 1, 3),
 ):
  f.snapshot_queries.clear()
  own = f.BASE + turn_side * 0xFAC
  other = f.BASE + (turn_side ^ 1) * 0xFAC
  for address, shortfall in ((own, own_shortfall), (other, other_shortfall)):
   f.put(address, 8000)
   f.put(address + 0x20, shortfall)
   f.put(address + 0x28, 0)
   f.put(address + 0x2C, 0)
  for address, value in ((0x10C084, turn_side), (0x111C60, turn_side),
                         (0x111C64, 0), (0x111C74, 0), (0x111C7C, 0),
                         (0x110454, 0)):
   f.put(address, value)
  assert f.invoke(0x47D40, ()) == int(bool(expected_result))
  assert f.word(0x111C74) == expected_result
  assert f.word(own + 0x2C) == 2 * other_shortfall
  assert f.word(other + 0x2C) == 2 * own_shortfall
  assert f.word(0x110454) == int(bool(expected_result))
print('PASS duel-result evaluation: eight shortfall and no-result cases on both turns')

# Execute the caller branch with the original evaluator, then stop at the
# first instruction of the corresponding continuation.
from unicorn import UC_HOOK_CODE
f.EXTRA_CODE_RANGES += ((0xAAE1C, 0xAAE40), (0xAB220, 0xAB224), (0x4BA18, 0x4BA1C))
for caller, continue_at, exit_at in (
 (0x4AD14, 0x4AD2C, 0x4BA18),
 (0x4B56C, 0x4B584, 0x4BA18),
 (0xAAE1C, 0xAAE3C, 0xAB220),
):
 for shortfall in (0, 1):
  f.snapshot_queries.clear()
  for side in (0, 1):
   address = f.BASE + side * 0xFAC
   f.put(address, 8000)
   f.put(address + 0x20, shortfall if side else 0)
   f.put(address + 0x28, 0)
  for address in (0x10C084, 0x111C60, 0x111C64, 0x111C74, 0x111C7C, 0x110454):
   f.put(address, 0)
  continuations = []

  def stop_at_continuation(uc, pc, size, data):
   continuations.append(pc)
   uc.reg_write(f.UC_MIPS_REG_PC, f.STOP)

  hooks = [f.u.hook_add(UC_HOOK_CODE, stop_at_continuation, begin=pc, end=pc)
           for pc in (continue_at, exit_at)]
  try:
   f.invoke(caller, ())
  finally:
   for hook in hooks:
    f.u.hook_del(hook)
  assert continuations == [exit_at if shortfall else continue_at], continuations
  assert f.word(0x111C74) == shortfall
print('PASS duel-result caller gates: six original continue/exit branches')

# Promote real native requests before setting the terminal flag. Unlike a
# fragment test, the outer pump can advance the selector and reach prepare.
f.USE_OUTER_PUMP = True
for shortfall in (0, 1):
 for side in (0, 1):
  f.snapshot_queries.clear()
  for player in (0, 1):
   for offset in (0x20, 0x28, 0x2C):
    f.put(f.BASE + player * 0xFAC + offset, 0)
  for address in (0x111C64, 0x110454, 0x111C74):
   f.put(address, 0)
  f.put(0x10C380, 0x80000000)
  f.fixture(side, 0)
  f.put(0x10C084, side)
  f.put(0x111C60, side)
  f.put(f.BASE + (side ^ 1) * 0xFAC + 0x20, shortfall)
  assert f.word(0x10CE60) == 2 and f.word(0x10CF7C) == 0
  entries = bytes(f.u.mem_read(0x10CCE0, 48))
  prepared = False
  for tick in range(3):
   f.executed.clear()
   assert f.invoke(0x4AC60, ()) == 1
   assert f.word(0x111C74) == shortfall
   assert f.word(0x10CF7C) == (0 if shortfall else tick + 1)
   prepared |= 0x49644 in f.executed
   if shortfall:
    assert {0x4AD14, 0x47D40} <= f.executed
    assert 0x4AD2C not in f.executed
    assert f.word(0x10CE60) == 2
    assert bytes(f.u.mem_read(0x10CCE0, 48)) == entries
  assert prepared == (not shortfall)
print('PASS terminal shortfall with native G1 entries: four outer-pump contrasts')

# A pending Group1 request is promoted only when the outer pump's original
# busy gate permits it. The fixture controls the busy helper's return.
for busy in (0, 1):
 for side in (0, 1):
  f.snapshot_queries.clear()
  f.reset()
  f.put(0x10CF78, 0)
  f.put(0x10CF80, 0)
  f.put(0x10D064, 0)
  f.put(0x10D8C8, 1)
  packet = f.struct.pack('<4H', 0x55 | side << 15, 1, 1, 0)
  f.u.mem_write(0x10D0C8, packet)
  assert f.invoke(0x49E40, (0x325017CC | side << 31, 258, 0x11112222)) == 1
  f.barrier = busy
  f.executed.clear()
  assert f.invoke(0x4E0A0, ()) == 1
  assert (0x4E108 in f.executed) == (not busy)
  assert f.word(0x10CE60) == (0 if busy else 1)
  assert f.word(0x10CE70) == int(bool(busy))
  assert f.word(0x10D8C8) == 1
  assert bytes(f.u.mem_read(0x10D0C8, 8)) == packet
f.barrier = 0
print('PASS draw FIFO and pending Group1: four outer-pump busy-gate contrasts')

# Execute the real outer-pump gate. With the latch clear, it returns before
# consulting any helper. With the latch set, control the first blocking leaf.
f.NATIVE_HELPERS.add(0xBCCF4)
f.EXTRA_CODE_RANGES += ((0xBCCF4, 0xBCD84), (0xBD1A4, 0xBD1CC))
f.EXTRA_ENDPOINTS.update({0x488E4: 0, 0xC0974: 0, 0x66700: 1, 0xC0A10: 0})
for latch in (0, 1):
 for side in (0, 1):
  f.snapshot_queries.clear()
  f.reset()
  for address in (0x10CF78, 0x10CF80, 0x10D064):
   f.put(address, 0)
  f.put(0x111CAC, latch)
  f.put(0x10D8C8, 1)
  packet = f.struct.pack('<4H', 0x55 | side << 15, 1, 1, 0)
  f.u.mem_write(0x10D0C8, packet)
  assert f.invoke(0x49E40, (0x325017CC | side << 31, 258, 0x11112222)) == 1
  f.executed.clear()
  assert f.invoke(0x4E0A0, ()) == 1
  assert 0xBCCF4 in f.executed
  assert (0xBCD24 in f.executed) == bool(latch)
  assert (0x4E108 in f.executed) == (not latch)
  assert f.word(0x10CE60) == (0 if latch else 1)
  assert f.word(0x10CE70) == latch
  assert f.word(0x10D8C8) == 1
  assert bytes(f.u.mem_read(0x10D0C8, 8)) == packet
print('PASS draw FIFO and Group1: four original latch and gate contrasts')
