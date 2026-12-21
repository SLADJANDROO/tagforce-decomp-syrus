#!/usr/bin/env python3
"""Original EU pending notification eligibility table; static, not G1 admission."""
import argparse,hashlib,json,struct
from pathlib import Path
from inventory_native_queue import EU_SHA256,text_section
TABLE=(0xAA5F8,0xAA11C,0xAA13C,0xAA174,0xAA1B8,0xAA570,
       0xAA1D8,0xAA29C,0xAA344,0xAA424,0xAA5F8,0xAA404,
       0xAA5F8,0xAA5F0,0xAA5F0,0xAA5F0,0xAA450,0xAA5F8,
       0xAA47C,0xAA47C,0xAA5F0,0xAA5F0,0xAA5F0,0xAA5B8,
       0xAA484,0xAA4A4,0xAA5F8,0xAA4D0,0xAA5F8,0xAA550,
       0xAA5F8,0xAA5E8,0xAA5E8,0xAA5E8)
ANCHORS={0xAA0D4:0x00809021,0xAA0D8:0x00A08821,0xAA0DC:0x10000147,
         0xAA0E0:0x00008021,0xAA0F0:0x904205D8,0xAA0F4:0x2C410022,
         0xAA0F8:0x50200140,0xAA0FC:0x26100001,
         0xAA108:0x2463A0F8,0xAA110:0x8C420000,0xAA114:0x00400008,
         0xAA118:0x00000000,0xAA47C:0x10000065,0xAA480:0x24020001,
         0xAA484:0x2402134E,0xAA488:0x52220062,0xAA490:0x10000059,
         0xAA4A4:0x2402151C,0xAA4B0:0x24021353,
         0xAA5F8:0x26100001,0xAA600:0x8C42CFB0,
         0xAA604:0x0202102B,0xAA608:0x1440FEB6,0xAA610:0x00001021,
         0xAA624:0x03E00008,0xAA628:0x27BD0010,
         0xA9F08:0x14600040,0xA9F2C:0x2CC10021,0xA9F38:0x24060020,
         0xA9F50:0xA0640000,0xA9F70:0xAC650000,0xA9EF0:0x0C03BEA0,
         0xA9EF4:0x24070006,0xEFCD8:0x9445C6D4,0xEFCE0:0x9443C6D6,
         0xEFCE8:0x9444C6D2,0xEFCF0:0x0C02A7A5,0xEFCF4:0x00A22825}

def audit(blob):
 if hashlib.sha256(blob).hexdigest()!=EU_SHA256:raise ValueError('Original EU SHA256 mismatch')
 address,offset,size=text_section(blob)
 for site,word in ANCHORS.items():
  if not address<=site<address+size or struct.unpack_from('<I',blob,offset+site-address)[0]!=word:
   raise ValueError(f'Instruction mismatch at {site:#x}')
 shoff=struct.unpack_from('<I',blob,32)[0];count=struct.unpack_from('<H',blob,48)[0]
 table=None
 for i in range(count):
  s=struct.unpack_from('<10I',blob,shoff+40*i)
  if s[1]!=8 and s[3]<=0x10A0F8 and 0x10A180<=s[3]+s[5]:
   table=struct.unpack_from('<34I',blob,s[4]+0x10A0F8-s[3])
 if table!=TABLE:raise ValueError('Native eligibility table mismatch')
 replay=None
 for i in range(count):
  s=struct.unpack_from('<10I',blob,shoff+40*i)
  if s[1]!=8 and s[3]<=0x10A5F4 and 0x10A5F8<=s[3]+s[5]:
   replay=struct.unpack_from('<I',blob,s[4]+0x10A5F4-s[3])[0]
 if replay!=0xEFCD4:raise ValueError('Command9 dispatch mismatch')
 return dict(evidence='static native table and exact instruction checks',sha256=EU_SHA256,
             instruction_anchors=len(ANCHORS),table={f'0x{i:02X}':f'0x{v:X}' for i,v in enumerate(table)},
             skipped_codes=[i for i,v in enumerate(table) if v==0xAA5F8],
             limitations=['Eligibility is not G1 admission or resolve.',
                          'Other pending codes may cause true even if1A is skipped.',
                          'Imported predicate branches require separately established semantics.'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);a=p.parse_args()
 try:print(json.dumps(audit(a.original.read_bytes()),indent=2))
 except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
