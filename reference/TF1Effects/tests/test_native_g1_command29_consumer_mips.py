#!/usr/bin/env python3
from native_g1_command29_cases import command28_consumer, consumer
if __name__ == '__main__':
 print('PASS 5G10.194:%d original consumer cases;host-only,imports documented' % consumer())
 print('PASS CMD 28: %d dispatcher cases for moved, already last and missing keys' % command28_consumer())
