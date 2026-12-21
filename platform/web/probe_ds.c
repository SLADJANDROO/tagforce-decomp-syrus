/* sees one game header only (they are not meant to be included together) */
#include "libdeck_swap.h"
unsigned probe_ds(void) { return sizeof(DsState); }
