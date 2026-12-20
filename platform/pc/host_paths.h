#ifndef HOST_PATHS_H
#define HOST_PATHS_H
/* Return zero on overflow. A partial path must never be used for writes. */
int host_save_dir(char *out, int capacity);
int host_cache_dir(char *out, int capacity);
#endif
