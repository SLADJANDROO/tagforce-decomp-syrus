#!/usr/bin/env python3
"""Execute the manager's route reassignment fragment with controlled imports."""
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (
    UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_PC, UC_MIPS_REG_RA,
    UC_MIPS_REG_S2, UC_MIPS_REG_S3, UC_MIPS_REG_SP, UC_MIPS_REG_V0,
)

ROOT = Path(__file__).resolve().parents[1]
name = 'libduel_mgr.prx'
blob = (ROOT / 'originals/gmodule' / name).read_bytes()
manifest = json.loads((ROOT / 'originals/ORIGINAL_MODULE_SHA256.json').read_text())
assert hashlib.sha256(blob).hexdigest() == manifest[f'gmodule/{name}']['sha256']
cpu = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
cpu.mem_map(0, 0x18000)
cpu.mem_write(0x3000, blob[0x3060:0x3104])
config = 0x1000


def run():
    cases = 0
    for side in (0, 1):
        for linked, local, controller, expected in (
            (1, 0, 0, 2), (1, 1, 0, 2), (1, 1, 1, 0),
            (1, 1, 2, 1), (0, 0, 0, 0), (0, 0, 2, 1),
        ):
            calls = []

            def hook(uc, pc, size, data):
                if pc == 0x140DC:
                    uc.reg_write(UC_MIPS_REG_V0, side if local else side ^ 1)
                elif pc == 0x141FC:
                    calls.append((uc.reg_read(UC_MIPS_REG_A0), uc.reg_read(UC_MIPS_REG_A1)))
                else:
                    return
                uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))

            handle = cpu.hook_add(UC_HOOK_CODE, hook)
            cpu.mem_write(config, struct.pack('<H', controller))
            # Enter after the first import, whose delay slot computes s2.
            cpu.reg_write(UC_MIPS_REG_V0, linked)
            cpu.reg_write(UC_MIPS_REG_S2, config)
            cpu.reg_write(UC_MIPS_REG_S3, side)
            cpu.emu_start(0x3000, 0x30A4, count=100)
            cpu.hook_del(handle)
            assert cpu.reg_read(UC_MIPS_REG_PC) in (0x30A0, 0x30A4)
            assert calls == [(side, expected)], (side, linked, local, controller, calls)
            cases += 1
    print(f'PASS 5G10.430: {cases} original manager route assignment cases')


def manager_notification_dispatch():
    cpu.mem_write(0x45E8, blob[0x4648:0x47EC])
    cpu.mem_write(0x15F48, blob[0x15FA8:0x15FA8 + 75 * 4])
    for notification in (4, 5, 6, 75):
        assignments = []

        def hook(uc, pc, size, data):
            if pc == 0x14294:
                uc.mem_write(uc.reg_read(UC_MIPS_REG_A0), struct.pack('<4I', notification, 0, 0, 0))
            elif pc == 0x2F84:
                assignments.append(uc.reg_read(UC_MIPS_REG_A0))
            elif pc == 0x2D8C:
                uc.emu_stop()
                return
            else:
                return
            uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))

        handle = cpu.hook_add(UC_HOOK_CODE, hook)
        cpu.reg_write(UC_MIPS_REG_SP, 0x17800)
        cpu.reg_write(UC_MIPS_REG_RA, 0x17400)
        cpu.emu_start(0x45E8, 0x17400, count=100)
        cpu.hook_del(handle)
        assert assignments == ([0x177F0] if notification == 5 else [])
        assert cpu.reg_read(UC_MIPS_REG_PC) == (
            {4: 0x2D8C}.get(notification, 0x17400))
    print('PASS 5G10.431: original manager notification 5 selects route reassignment')


if __name__ == '__main__':
    run()
    manager_notification_dispatch()
