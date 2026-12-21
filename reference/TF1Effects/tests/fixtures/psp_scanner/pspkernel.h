#ifndef PSP_KERNEL_H
#define PSP_KERNEL_H
void sceKernelPrintf(const char *format,...);
void sceKernelDcacheWritebackInvalidateAll(void);
#endif
