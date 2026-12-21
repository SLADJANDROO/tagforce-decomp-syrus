#ifndef TF1_TEST_PSPINTRMAN_H
#define TF1_TEST_PSPINTRMAN_H
unsigned int sceKernelCpuSuspendIntr(void);
void sceKernelCpuResumeIntr(unsigned int flags);
#endif
