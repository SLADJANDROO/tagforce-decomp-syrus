#ifndef TF1_TEST_PSPKERNEL_H
#define TF1_TEST_PSPKERNEL_H
unsigned sceKernelCpuSuspendIntr(void);
void sceKernelCpuResumeIntr(unsigned);
int sceKernelPrintf(const char*, ...);
void sceKernelDcacheWritebackInvalidateAll(void);
void sceKernelIcacheInvalidateAll(void);
#endif
