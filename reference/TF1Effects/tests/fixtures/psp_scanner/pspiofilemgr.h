#ifndef PSP_IO_FILEMGR_H
#define PSP_IO_FILEMGR_H
#define PSP_O_RDONLY 0x0001
#ifndef SCEUID_DEFINED
#define SCEUID_DEFINED
typedef int SceUID;
#endif
typedef struct SceIoDirent {char d_name[256];} SceIoDirent;
SceUID sceIoDopen(const char *path);
int sceIoDread(SceUID fd,SceIoDirent *entry);
int sceIoDclose(SceUID fd);
SceUID sceIoOpen(const char *path,int flags,int mode);
int sceIoRead(SceUID fd,void *buf,unsigned size);
int sceIoClose(SceUID fd);
#endif
