#ifndef TF1_TEST_PSPSYSMEM_H
#define TF1_TEST_PSPSYSMEM_H
#include <pspkernel.h>
#define PSP_MEMORY_PARTITION_USER 2
#define PSP_SMEM_Low 0
SceUID sceKernelAllocPartitionMemory(int partition, const char *name, int type,
                                     SceSize size, void *addr);
void *sceKernelGetBlockHeadAddr(SceUID uid);
int sceKernelFreePartitionMemory(SceUID uid);
#endif
