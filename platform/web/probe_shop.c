/* sees one game header only (they are not meant to be included together) */
#include "libshop.h"
unsigned probe_shop(void) { return sizeof(ShopState); }
