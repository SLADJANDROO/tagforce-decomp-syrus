#!/usr/bin/env python3
"""Run only on a disposable built source extraction: verify real PSP header rebuild."""
from pathlib import Path
import argparse,hashlib,os,subprocess,time
p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path);a=p.parse_args()
root=a.project.resolve();original=Path(__file__).resolve().parents[1]
if root==original:raise SystemExit('Refusing to touch primary project header; use disposable extraction')
header=root/'include/tf1_lua_native.h';obj=root/'src/tf1_registry.o';dep=obj.with_suffix('.d')
assert dep.is_file(),'PSP object header dependencies absent'
assert 'include/tf1_lua_native.h' in dep.read_text(),'Registry does not track Lua plan header'
assert obj.is_file() and (root/'build/TF1Effects.prx').is_file()
before=obj.stat().st_mtime_ns;prx=hashlib.sha256((root/'build/TF1Effects.prx').read_bytes()).hexdigest()
stat=header.stat()
try:
 time.sleep(1.1) # Coarse container shared-filesystem mtime resolution.
 header.touch()
 result=subprocess.run(['make','all'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=240)
 (root/'build/header-dependency-test.log').write_text(result.stdout)
 assert result.returncode==0,result.stdout[-3000:]
 assert obj.stat().st_mtime_ns>before,'Registry object not rebuilt after header touch'
 assert hashlib.sha256((root/'build/TF1Effects.prx').read_bytes()).hexdigest()==prx,'Timestamp-only header change altered output'
finally:os.utime(header,ns=(stat.st_atime_ns,stat.st_mtime_ns))
print('PASS actual PSP header rebuild:registry object regenerated after header-only touch; PRX byte-identical')
