#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <dirent.h>
#include "tf1_dynamic_cards.h"
#include <pspiofilemgr.h>
static const char *source;
static DIR *directory;
static FILE *files[8];
void sceKernelPrintf(const char *format,...){
 va_list args;va_start(args,format);vfprintf(stderr,format,args);va_end(args);
}
SceUID sceIoDopen(const char *path){
 assert(strstr(path,"/cards"));directory=opendir(source);return directory?101:-1;
}
int sceIoDread(SceUID fd,SceIoDirent *entry){
 struct dirent *d;assert(fd==101);d=readdir(directory);
 if(!d)return 0;
 strncpy(entry->d_name,d->d_name,sizeof(entry->d_name)-1);return 1;
}
int sceIoDclose(SceUID fd){assert(fd==101);closedir(directory);directory=NULL;return 0;}
SceUID sceIoOpen(const char *path,int flags,int mode){
 const char *p=strstr(path,"/cards/");char target[512];FILE *f;unsigned i;
 (void)mode;assert(flags==PSP_O_RDONLY);
 if(!p)return -1;
 snprintf(target,sizeof(target),"%s/%s",source,p+7);
 f=fopen(target,"rb");if(!f)return -1;
 for(i=0;i<8;++i)if(!files[i]){files[i]=f;return (int)i+200;}
 fclose(f);return -1;
}
int sceIoRead(SceUID fd,void *buf,unsigned n){size_t got;assert(fd>=200&&fd<208);got=fread(buf,1,n,files[fd-200]);return (int)got;}
int sceIoClose(SceUID fd){assert(fd>=200&&fd<208);fclose(files[fd-200]);files[fd-200]=0;return 0;}
int main(int argc,char **argv){assert(argc==2 || argc==3);source=argv[1];
 assert(tf1_dynamic_scan_once()==6);
 assert(tf1_dynamic_count()==6);
 assert(tf1_dynamic_scan_once()==6);
 assert(tf1_dynamic_find(4661)->properties.atk==1800);
 assert(tf1_dynamic_find(4665)->properties.kind==13);
 if (argc==3) {
     const Tf1DynamicScanError *e;
     assert(strcmp(argv[2],"--expect-error")==0);
     assert(tf1_dynamic_scan_error_count()==1);
     e=tf1_dynamic_scan_error_at(0);
     assert(e && e->card_id==6834 && e->status==-3 && e->line>0);
     assert(tf1_dynamic_scan_error_at(1)==NULL);
 } else assert(tf1_dynamic_scan_error_count()==0);
 puts("5A1 PSP IO autodiscovery simulation: OK");return 0;}
