#!/usr/bin/env python3
from native_after_move_cases import reference_cleanup
if __name__ == '__main__':
 count=reference_cleanup()
 print(f'PASS 5G10.170:{count} original reference_cleanup cases;controlled external leaves,host-only')
