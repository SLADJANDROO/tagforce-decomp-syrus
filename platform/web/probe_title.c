/* sees one game header only (they are not meant to be included together) */
#include "libtitle.h"
unsigned probe_title(void) { return sizeof(Title); }
