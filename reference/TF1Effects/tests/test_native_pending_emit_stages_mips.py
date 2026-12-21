#!/usr/bin/env python3
from native_pending_cases import emit_stages, mode_four_emit
if __name__ == '__main__':
 count=emit_stages()
 print(f'PASS 5G10.152:{count} original emit_stages cases;explicit controlled endpoints,no game proof')
 count=mode_four_emit()
 print(f'PASS 5G10.474:{count} original mode-4 producer and destination rewrite cases')
