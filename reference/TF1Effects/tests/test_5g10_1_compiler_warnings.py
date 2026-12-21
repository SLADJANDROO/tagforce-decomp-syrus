#!/usr/bin/env python3
"""Docker-free guard for warning fixes in PSPModBase and TF1 logging."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
header = (ROOT / 'vendor/pspmodbase/injector.h').read_text()
injector = (ROOT / 'vendor/pspmodbase/injector.c').read_text()
main = (ROOT / 'src/main.c').read_text()

# MakeInline(size_t instrCount, uintptr_t at, ...): va_start MUST use 'at'.
assert 'uintptr_t MakeInline(size_t instrCount, uintptr_t at, ...)' in injector
makeinline = injector.split('uintptr_t MakeInline(size_t instrCount, uintptr_t at, ...)')[1].split('uintptr_t MakeCallStub(')[0]
assert 'va_start(ap, at);' in makeinline
assert 'va_start(ap, instrCount)' not in injector

# The unused variable has no semantics in MakeInlineLI.
inline_li = injector.split('void MakeInlineLI(uintptr_t at, int32_t imm)')[1].split('struct injector_t injector')[0]
assert 'instr_len' not in inline_li

# The PSP SDK typedef for uint32_t can be unsigned long; log casts match %u.
match = re.search(r'"\[TF1M\] registry groups=%u,%u,%u,%u\\n",(?P<args>.*?)\);', main, re.S)
assert match is not None
assert len(re.findall(r'\(unsigned int\)g_tf1_custom_group_count\[[0-3]\]', match['args'])) == 4

# Compile and execute the actual helper/macros from the project header,
# using both float and integer bit representations.
start = header.index('/* Preserve the exact 32-bit representation')
end = header.index('uintptr_t MakeCallStub(', start)
helper = header[start:end]
test_c = '#include <stdint.h>\n#include <string.h>\n' + helper + r'''
int main(void) {
    float one = 1.0f;
    float neg = -2.5f;
    uint32_t word = UINT32_C(0xA1B2C3D4);
    int32_t minus_one = -1;
    if (HIWORD(one) != 0x3f80 || LOWORD(one) != 0x0000) return 1;
    if (HIWORD(neg) != 0xc020 || LOWORD(neg) != 0x0000) return 2;
    if (HIWORD(word) != 0xa1b2 || LOWORD(word) != 0xc3d4) return 3;
    if (HIWORD(minus_one) != 0xffff || LOWORD(minus_one) != 0xffff) return 4;
    return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / 'test.c'
    exe = Path(tmp) / 'test'
    src.write_text(test_c)
    subprocess.run(['cc', '-std=c99', '-O2', '-Wall', '-Wextra', '-Werror',
                    '-Wstrict-aliasing=2', str(src), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)

print('5G10.1 warning hygiene: PASS (native bit patterns, varargs, format, unused)')
