#ifndef PSPINTRMAN_H
#define PSPINTRMAN_H
unsigned sceKernelCpuSuspendIntr(void);
void sceKernelCpuResumeIntr(unsigned state);
#endif
