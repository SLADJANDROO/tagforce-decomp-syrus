#!/usr/bin/env python3
"""Verify tagged attack and draw requests through the original G1 queue."""
from test_native_attack_group0_matcher_mips import f, native

ROW = 0x1071E4  # Existing G1 row for 6484, replaced only in fixture memory.
CONDITION = 0x201500


def run(code, private=False, selecting=False, resolving=False, flags=0):
    native.enable(0x49E40)
    f.EXTRA_ENDPOINTS.update({0xC0B88: 0})
    assert f.word(ROW) == 6484
    f.put(ROW + 8, 0)
    f.put(ROW + 12, CONDITION)
    cases = 0
    for owner in (0, 1):
        for owner_key, actor_key in ((258, 511), (511, 258)):
            for allow in (0, 1):
                native.setup()
                pending_prefix = 0
                if selecting or resolving:
                    pending_prefix = 1
                    active = f.struct.pack('<3H14xI', 6484, 0x8000 | owner, 300 << 6, 0x100)
                    pending = f.struct.pack('<3H14xI', 6092, owner ^ 1, 301 << 6, 0x200)
                    f.u.mem_write(0x10CCE0, active)
                    f.u.mem_write(0x10C9E0, pending)
                    f.put(0x10CE60, 1)
                    f.put(0x10CE64, 1)
                    f.put(0x10CF78, int(selecting))
                    f.put(0x10CF80, int(resolving))
                    f.put(0x10CF84, 6 if resolving else 0)
                    f.put(0x10CF7C, 7)
                    f.put(0x10CE70, pending_prefix)
                actor = owner if code in (0x19, 0x2B, 0x2E) and not private else 1 - owner
                native.q.field(owner, 2, 6484)
                if code == 0x19:
                    state = f.BASE + actor * 0xFAC
                    f.put(state + 0x0C, 1)
                    f.put(state + 0x120, (f.descriptor(actor_key) & ~0x1FFF) | 6484)
                else:
                    native.q.field(actor, 2, 6484)
                payload = 0xA5000000 | actor << 9 | flags
                if code==0x18:
                    first=6 | owner<<4 | owner_key<<5
                    second=2 | actor<<4 | actor_key<<5
                    payload=0xD0000000 | first | second<<14
                elif not private:
                    payload |= 6484 << 10 | actor_key

                def condition(uc, args):
                    card, source, serial = f.struct.unpack(
                        '<3H', uc.mem_read(args[0], 6))
                    assert (card, source & 1, (source >> 6) & 63) == (6484, owner, code)
                    assert (serial >> 6) & 511 == owner_key
                    assert f.word(args[0] + 20) == payload
                    return allow

                f.EXTRA_ENDPOINTS[CONDITION] = condition
                header = code << 25 | 1 << 21 | owner << 31 | 2 << 16 | 6484
                assert native.call(0x49E40, (header, owner_key, payload)) == allow, (allow, f.calls)
                assert any(pc == CONDITION for pc, _ in f.calls)
                assert f.word(0x10CE70) == pending_prefix + allow, (allow, f.calls)
                if allow:
                    assert f.word(0x10C9E0 + pending_prefix * 24 + 20) == payload
                if selecting or resolving:
                    assert bytes(f.u.mem_read(0x10CCE0, 24)) == active
                    assert bytes(f.u.mem_read(0x10C9E0, 24)) == pending
                    assert [f.word(addr) for addr in (0x10CE60, 0x10CE64, 0x10CF78, 0x10CF80, 0x10CF84, 0x10CF7C)] == [
                        1, 1, int(selecting), int(resolving), 6 if resolving else 0, 7]
                cases += 1
    print(f'PASS 5G10.231: {cases} original G1 code {code:#x} private={private} selecting={selecting} resolving={resolving} admission cases')


if __name__ == '__main__':
    run(0x12)
    run(0x01, private=True)
    run(0x03, private=True)
    run(0x04, private=True)
    run(0x09)
    run(0x09, private=True)
    run(0x15)
    run(0x15, private=True)
    run(0x12, selecting=True)
    run(0x18)
    run(0x19)
    run(0x19, private=True)
    run(0x24, private=True)
    run(0x25, selecting=True)
    run(0x25, private=True, selecting=True)
    run(0x26, resolving=True)
    run(0x26, private=True, resolving=True)
    run(0x27, resolving=True)
    run(0x27, private=True, resolving=True)
    run(0x28)
    run(0x28, private=True)
    run(0x22)
    run(0x22, private=True)
    run(0x23, private=True)
    run(0x23)
    run(0x29)
    run(0x29, private=True)
    run(0x2A)
    for attempt_code in (0x1F, 0x20, 0x21):
        run(attempt_code)
        run(attempt_code, private=True)
    run(0x2B, selecting=True)
    run(0x2B, private=True, selecting=True)
    run(0x2C, private=True, selecting=True)
    run(0x2D, selecting=True)
    run(0x2D, private=True, selecting=True)
    run(0x2D, selecting=True, flags=0x00800000)
    run(0x2D, private=True, selecting=True, flags=0x00800000)
    run(0x2E, selecting=True)
    run(0x2E, private=True, selecting=True)
    run(0x2E, selecting=True, flags=0x00800000)
