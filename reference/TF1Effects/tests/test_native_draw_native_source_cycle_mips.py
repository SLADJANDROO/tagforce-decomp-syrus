#!/usr/bin/env python3
"""Original outer-pump cycle with native dependencies through step129."""
import native_draw_completion_fixture as f
f.DEPENDENCY_LEVEL=4
assert f.run_cases("complete",outer_pump=True)==64
print("PASS 5G10.129:64 original outer-pump cycle cases,native dependencies level4;controlled imports,no game proof")
# Native source-policy counterexamples at imported rule-query boundaries.
CTX=0x201018;cases=0
for p in (0,1):
 for position in (11,14,16,31):
  for enabled in (0,1):
   f.snapshot_queries.clear();f.snapshot_queries[(0xE0F04,6073)]=enabled
   ctx=bytearray(24);f.struct.pack_into('<H',ctx,0,6092)
   ctx[2]=p|(position<<1);ctx[3]=2<<4
   f.u.mem_write(CTX,bytes(ctx))
   assert f.invoke(0x66ED0,(CTX,))==int(position==14 and enabled)
   assert bytes(f.u.mem_read(CTX,24))==ctx
   ids=[a[0] for pc,a in f.calls if pc==0xE0F04]
   assert ids==([5533,6073] if position==14 else [5533])
   cases+=1
# A distinct native5533 branch needs both rule presence and relationship/query
# failure. Presence alone with zero relationship does not force rejection.
for relation,allowed,expected in ((0,0,0),(1,0,1),(1,1,0)):
 f.snapshot_queries.clear();f.snapshot_queries[(0xE0F04,5533)]=1
 f.snapshot_queries[0xDDB88]=relation;f.snapshot_queries[0xE0C90]=allowed
 assert f.invoke(0x66ED0,(CTX,))==expected
 cases+=1
print(f'PASS 5G10.129:{cases} source-policy cases,group2 position14/rule6073 and5533 relationship gate;actual66ED0,classification/rule providers controlled')
