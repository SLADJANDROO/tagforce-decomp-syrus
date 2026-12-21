#!/usr/bin/env python3
"""Run the legacy Sakuretsu group-0 condition on the original EU PRX."""
import native_after_move_cases as native


def run():
    f = native.f
    f.EXTRA_CODE_RANGES += ((0x6A070, 0x6A0BC),)
    context = 0x201400
    cases = 0
    for owner in (0, 1):
        for attacker in (0, 1):
            for event in (0, 0x12, 0x13, 0x14, 0x16):
                for payload in (0, 1, 258, 511):
                    native.setup()
                    f.put(0x10C5A0, attacker)
                    f.u.mem_write(context, f.struct.pack(
                        '<HHIIIII', 5799, owner | (event << 6), 0, 0, 0, 0, payload))
                    assert native.call(0x6A070, (context,)) == int(
                        event == 0x12 and payload != 0 and attacker != owner)
                    cases += 1
    print(f'PASS 5G10.212: {cases} original Sakuretsu condition cases')


if __name__ == '__main__':
    run()
