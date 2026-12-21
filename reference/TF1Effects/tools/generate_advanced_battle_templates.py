import sys,ast,zipfile,struct,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import tf1_bridge_assembler
archive=Path('TF1_CODEX_HANDOFF_2026-10-11/evidence/original_archives/TF1_COMPLETE_CUSTOM_EFFECTS_HANDOFF_REV7_R624_FINAL_BUNDLE.zip')
source_hashes={}
def mod(name):
 import types
 with zipfile.ZipFile(archive) as z:
  member=next(n for n in z.namelist() if '/builders/' in n and n.endswith(name+'.py'))
  source=z.read(member)
 source_hashes[member]=hashlib.sha256(source).hexdigest()
 tree=ast.parse(source)
 # Load only declarations/constants. Never execute original main/build/installer.
 tree.body=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.Assign))]
 m=types.SimpleNamespace();m.__dict__.update(tf1_bridge_assembler.__dict__)
 exec(compile(tree,member,'exec'),m.__dict__)
 return m
p=mod('r610');each=mod('r615');equip=mod('r616');gy=mod('r617');cap=mod('r618')
items=[('protect_a',0x43c44,lambda:p.emit_trampoline(0,20,18,0x10c5bc,0x43e18,0x43c50)),('protect_b',0x44998,lambda:p.emit_trampoline(0,19,17,0x10c5c0,0x44b6c,0x449a4))]
items += [(f'each_{name}',site,lambda f=fn:f(0)) for name,site,fn in [('count',0xe4ce8,each.emit_count_tramp),('target',0xe5eb0,each.emit_target_tramp),('history',0x34bb4,each.emit_history_tramp),('direct',0xe69d8,each.emit_direct_tramp)]]
items += [(f'equip_{name}',site,lambda f=fn:f(0)) for name,site,fn in [('count',0xe4cdc,equip.gate_tramp),('record',0xe74a8,equip.record_tramp)]]
items += [(f'gy_{name}',site,lambda f=fn:f(0)) for name,site,fn in [('count',0xe4cd0,gy.gate_tramp),('record',0xe7490,gy.record_tramp)]]
items += [(f'cap_{name}',site,lambda f=fn:f(0)) for name,site,fn in [('count',0xe4cc4,cap.emit_gate),('target',0xe5ea4,cap.emit_target),('history',0x34ba8,cap.emit_history),('direct',0xe69cc,cap.emit_direct),('record',0xe7484,cap.emit_record)]]
native=Path('.private-research/libduel_eng.prx').read_bytes();assert hashlib.sha256(native).hexdigest()=='6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91'
parts=['/* Generated explicit temporary-policy bridges; NO passive installer. */'];rows=[];ledger=[]
for name,site,fn in items:
 b,rel=fn();words=struct.unpack('<'+'I'*(len(b)//4),b);expected=struct.unpack_from('<II',native,96+site)
 parts.append(f'static uint32_t code_{name}[] __attribute__((aligned(16)))={{'+','.join(hex(w)+'u' for w in words)+'};')
 parts.append(f'static const BridgeReloc rel_{name}[]={{'+','.join('{'+hex(a)+','+str(t)+'}' for a,t in rel)+'};')
 rows.append('{'+f'{hex(site)}u,{hex(expected[0])}u,{hex(expected[1])}u,code_{name},sizeof(code_{name}),rel_{name},sizeof(rel_{name})/sizeof(rel_{name}[0])'+'}')
 ledger.append({'name':name,'site':site,'expected':list(expected),'words':list(words),'relocations':rel})
parts.append('static BridgeTemplate bridges[]={'+',\n'.join(rows)+'};')
Path('src/tf1_battle_templates.inc').write_text('\n'.join(parts)+'\n')
Path('research/advanced_battle_templates.json').write_text(json.dumps({'original_sha256':hashlib.sha256(native).hexdigest(),'templates':ledger,'historical_source_sha256':source_hashes},indent=2)+'\n')
print('Generated',len(items),'temporary-only bridges')
