#!/usr/bin/env python3
"""Read-only executable assertions against original TF1 EU PRX."""
from __future__ import annotations
import argparse, hashlib, json, struct
from pathlib import Path
ORIGINAL_HASH="6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
# PSPEL32 text file offset +0x60, confirmed in ELF section table.
EXPECTED={
 0x1E470:0x0C0382CE, # jal 0xe0b38 -- generated below if mismatch caught
 0x1E684:0x24031617,
 0x1E688:0x10430070,
 0x1E68C:0x00000000,
 0x1E690:0x240315D4,
 0x1E720:0x2403128E,
 0x1E724:0x10430049,
 0x1E84C:0x92060000,
 0x1E854:0x3C030C20,
 0x1E890:0x0C012790,
 0x20650:0x0C007644,
 0x20668:0x0C007A7B,
 0x20680:0x0C007CC9,
 0x20698:0x0C008034,
}
def check(path:Path)->dict:
 d=path.read_bytes();h=hashlib.sha256(d).hexdigest();assert h==ORIGINAL_HASH,("original hash",h)
 errors=[]
 for addr,w in EXPECTED.items():
  got=struct.unpack_from('<I',d,addr+0x60)[0]
  if got!=w:errors.append((f'{addr:X}',f'{w:08X}',f'{got:08X}'))
 assert not errors,errors
 assert (EXPECTED[0x1E688]&0xFFFF)==((0x1E84C-0x1E68C)//4)
 assert (0x0C200000>>25)&63==6
 assert (0x0C200000>>21)&3==1
 return {'original_sha256':h,'instructions_checked':len(EXPECTED),'normal_event':6,
         'normal_group':1,'breaker_id':5655,'hannibal_id':4750,
         'branch_site':'0x1E684','branch_target':'0x1E84C'}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--original',type=Path,required=True);a=ap.parse_args()
 print(json.dumps(check(a.original),indent=2))
