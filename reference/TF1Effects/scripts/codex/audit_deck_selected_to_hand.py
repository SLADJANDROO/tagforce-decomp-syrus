#!/usr/bin/env python3
"""Native Deck-to-hand physical key, explicit shuffle and restricted G1 branch."""
import argparse,hashlib,json,struct
from pathlib import Path
from inventory_native_queue import EU_SHA256,text_section
ANCHORS={
 0xB88D8:0x2407000D,0xB88DC:0x50A7001E,0xB88E0:0x30850001,
 0xB8958:0x24030FAC,0xB8960:0x00062080,0xB896C:0x24A5E88C,
 0xB8980:0xC4A00000,0xB8994:0xE4600000,0xB89B4:0xA4670000,
 0xC4248:0x08031094,0xC424C:0x24060001,
 0xC4268:0x94A20002,0xC426C:0x90A30001,
 0xC4274:0x00021480,0xC4278:0x00031E80,
 0xC427C:0x00021602,0xC4280:0x00031FC2,
 0xC4284:0x00021040,0xC4288:0x00629821,
 0xC42B0:0x8D070010,0xC42C0:0x90A603A1,0xC42C4:0x94A503A2,
 0xC42E0:0x5665003F,0xC42E4:0x24840001,
 0xC4370:0x0C0335C0,0xC4374:0x3046FFFF,
 0xC4378:0x52000005,0xC4384:0x0C030141,
 0xC4390:0x240217CC,0xC4394:0x30631FFF,0xC4398:0x50620003,
 0xC43A0:0x1000000B,0xC43C4:0x0C012790,0xC43C8:0x00622025,
 0xC43D0:0x0C02A7A5,0xC43D4:0x2404001A,
 0xC43DC:0x24020001,0xC43EC:0x00001021,
 0x7AB98:0x0C011CCD,0x7ABA8:0x0C031092,0x7ABAC:0x30640001,
 0x7ABB0:0x50400005,0x7ABBC:0x0C03017E,0x7ABC0:0x30440001,
 0xC3C3C:0x0C03A521,0xC3C44:0x04420074,
 0xC3CEC:0x0C0335C0,0xC3CF0:0x2404003F,
 0xC3CF4:0x0C03F072,0xC3CFC:0x54400046,
 0xC3D5C:0x0C03F0D2,0xC3D64:0x50400029,
 0xC3D98:0x0C03828E,0xC3D9C:0x24061A50,
 0xC3DF0:0x0C012790,0xC3DF4:0x3045FFFF,
 0xC3E0C:0x0C02A7A5,0xC3E10:0x2404001A,
}
def audit(blob):
 if hashlib.sha256(blob).hexdigest()!=EU_SHA256:raise ValueError('Original EU SHA256 mismatch')
 address,offset,size=text_section(blob)
 for site,word in ANCHORS.items():
  if not address<=site<address+size or struct.unpack_from('<I',blob,offset+site-address)[0]!=word:
   raise ValueError(f'Instruction mismatch at {site:#x}')
 return dict(evidence='static original instructions',sha256=EU_SHA256,anchors=len(ANCHORS),
             entry='0xC4248',core='0xC4250',move_command=63,
             notify=dict(code=26,entry='0xA9E94'),g1_branch_card_id=6092,
             graveyard_contrast=dict(entry='0xC3C08',notify_code=26,observer_card=6736),
             explicit_shuffle_caller='0x7ABBC',
             limitations=['No generic Deck-selection Lua extension is implied.',
                          'Notification1A and conditional G1 request are distinct.',
                          'No native queue admission or final movement executed.'])
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);a=p.parse_args()
 try:print(json.dumps(audit(a.original.read_bytes()),indent=2))
 except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
