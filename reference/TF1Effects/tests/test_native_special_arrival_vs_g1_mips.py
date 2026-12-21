#!/usr/bin/env python3
"""Compare native Special arrival with and without the subject's own G1 request."""
from native_after_move_cases import integrated_sources


if __name__ == '__main__':
    accepted = integrated_sources(6550, 1)
    unmatched = integrated_sources(6092, 0)
    assert accepted == unmatched == 20
    print(f'PASS 5G10.210: {accepted + unmatched} Special arrivals, only {accepted} subject G1 entries')
