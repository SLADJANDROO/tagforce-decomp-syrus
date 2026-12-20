#ifndef HOST_EDRAM_H
#define HOST_EDRAM_H
#include <stdint.h>

/* The backing store includes a second 2 MiB for texture overreads. Only
   offsets wrap. Membership must compare the complete native address. */
static inline int host_edram_contains(uintptr_t base, uintptr_t address)
{
    return address >= base && address - base < 0x400000u;
}

static inline uint32_t host_edram_offset(uintptr_t base, uintptr_t address)
{
    return (uint32_t)((address - base) & 0x1fffffu);
}
#endif
