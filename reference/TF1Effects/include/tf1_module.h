#ifndef TF1_MODULE_H
#define TF1_MODULE_H

#include <pspkerneltypes.h>

typedef struct Tf1Module {
    SceUID uid;
    unsigned int text_addr;
    unsigned int text_size;
    unsigned int image_size; /* one contiguous native load segment, or zero */
} Tf1Module;

/* Returns 1 when found, 0 when absent, or a negative PSP error. */
int tf1_module_find(const char *name, Tf1Module *out_module);

/* Returns 1 only if the same module is still loaded at the same address. */
int tf1_module_is_same(const char *name, const Tf1Module *expected);

#endif
