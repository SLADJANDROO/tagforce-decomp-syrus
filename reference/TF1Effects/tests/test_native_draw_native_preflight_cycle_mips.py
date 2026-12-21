#!/usr/bin/env python3
"""Original outer-pump cycle with native dependencies through step126."""
import native_draw_completion_fixture as f
f.DEPENDENCY_LEVEL=1
assert f.run_cases("complete",outer_pump=True)==64
print("PASS 5G10.126:64 original outer-pump cycle cases,native dependencies level1;controlled imports,no game proof")
# Original65BF0 checks: independent context data, no instruction changes.
CTX=0x201018
cases=0
for p in (0,1):
 for f.category in (0,2,3,4):
  for group in (0,2):
   for key in (257,258):
    for rejected in (0,1):
     ctx=bytearray(24)
     f.struct.pack_into('<H',ctx,0,6825 if group==0 else 6092);ctx[2]=p;ctx[3]=group<<4
     f.struct.pack_into('<H',ctx,4,(key<<6)|(rejected<<1))
     f.u.mem_write(CTX,bytes(ctx))
     field=bytearray(20);field[1]=0;f.struct.pack_into('<H',field,2,129<<6)
     f.u.mem_write(f.BASE+p*0xFAC+0x30,bytes(field))
     expected=not rejected and (f.category==0 or group==2 or key==258)
     result=f.invoke(0x65BF0,(CTX,))
     assert result==int(expected),(p,f.category,group,key,rejected,result,expected,f.calls)
     assert bytes(f.u.mem_read(CTX,24))==ctx
     if rejected:assert not f.calls
     cases+=1
# A registry row lacking slot0 must fail before classification.
f.category=0;f.struct.pack_into('<H',ctx,0,6092);ctx[4]=0;ctx[5]=0;f.u.mem_write(CTX,bytes(ctx))
saved=f.word(f.ROW+4)
try:
 f.put(f.ROW+4,0)
 assert f.invoke(0x65BF0,(CTX,))==0 and not f.calls
finally:f.put(f.ROW+4,saved)
print(f'PASS 5G10.126:{cases}+1 preflight counterexamples:flag,actual registry slot0,classification,group2 and9-bit physical signature')

#6092 has a group2 row but no group0 row: lookup itself must reject.
ctx[3]=0;f.u.mem_write(CTX,bytes(ctx))
assert f.invoke(0x65BF0,(CTX,))==0 and not f.calls
print('PASS missing native group0 row for6092 rejected before classification')
