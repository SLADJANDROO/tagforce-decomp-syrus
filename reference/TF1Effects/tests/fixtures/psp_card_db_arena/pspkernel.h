#ifndef TF1_TEST_PSPKERNEL_H
#define TF1_TEST_PSPKERNEL_H
#include <stdint.h>
typedef int32_t SceUID;
typedef uint32_t SceSize;
void sceKernelDcacheWritebackInvalidateAll(void);
int sceKernelPrintf(const char *format, ...);
#endif
