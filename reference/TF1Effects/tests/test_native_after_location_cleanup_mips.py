#!/usr/bin/env python3
from native_after_move_cases import location_cleanup
if __name__ == '__main__':
 count=location_cleanup()
 print(f'PASS 5G10.174:{count} original location_cleanup cases;controlled external leaves,host-only')
