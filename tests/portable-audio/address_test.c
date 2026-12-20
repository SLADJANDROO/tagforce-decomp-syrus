#include "video/edram.h"
#undef NDEBUG
#include <assert.h>

int main(void)
{
    uintptr_t base = 0x400000;
#if UINTPTR_MAX > UINT32_MAX
    base += UINT64_C(0x100000000);
    assert(!host_edram_contains(base, 0x400000));
    assert(!host_edram_contains(base, base + UINT64_C(0x100000000)));
#endif
    assert(!host_edram_contains(base, base - 1));
    assert(host_edram_contains(base, base));
    assert(host_edram_contains(base, base + 0x3fffff));
    assert(!host_edram_contains(base, base + 0x400000));
    assert(host_edram_offset(base, base + 0x200000) == 0);
    assert(host_edram_offset(base, base + 0x212345) == 0x12345);
    return 0;
}
