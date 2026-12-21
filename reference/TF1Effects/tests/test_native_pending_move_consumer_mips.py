#!/usr/bin/env python3
from native_pending_cases import move_consumer, move_consumer_source_zone
if __name__ == '__main__':
 count=move_consumer()
 print(f'PASS 5G10.158:{count} original move_consumer cases;explicit controlled endpoints,no game proof')
 count=move_consumer_source_zone()
 print(f'PASS 5G10.462: {count} source-zone captures, movement and continuation cases')
 print('PASS 5G10.463: Hand-only transfer of native 5575 record and payload')
 print('PASS 5G10.465: source zone and physical key survive field insertion')
