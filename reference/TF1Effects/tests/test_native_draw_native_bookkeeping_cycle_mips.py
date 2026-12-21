#!/usr/bin/env python3
"""Original outer-pump cycle with native dependencies through step127."""
import native_draw_completion_fixture as f
f.DEPENDENCY_LEVEL=2
for f.kind in (0,22,23):
 assert f.run_cases("complete",outer_pump=True)==64
print("PASS 5G10.127:192 original cycle cases,native486FC side/route gate and actual packed writes for classification22/23;DB controlled")
