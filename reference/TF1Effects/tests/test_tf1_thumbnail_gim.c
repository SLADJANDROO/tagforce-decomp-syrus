#include "tf1_graphics_native.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
int main(int argc,char **argv)
{
    FILE *f;
    long n;
    static unsigned char buf[TF1_EXTERNAL_GIM_CAP];
    if (argc!=2) return 2;
    f=fopen(argv[1],"rb"); assert(f);
    assert(!fseek(f,0,SEEK_END)); n=ftell(f);
    assert(n>0 && n<(long)sizeof(buf)); assert(!fseek(f,0,SEEK_SET));
    assert(fread(buf,1,(size_t)n,f)==(size_t)n); fclose(f);
    assert(tf1_graphic_validate_thumbnail(buf,(unsigned)n)==TF1_GRAPHIC_OK);
    assert(tf1_graphic_validate_thumbnail(buf,(unsigned)n-1u)!=TF1_GRAPHIC_OK);
    buf[0]='X';
    assert(tf1_graphic_validate_thumbnail(buf,(unsigned)n)!=TF1_GRAPHIC_OK);
    puts("22x30 visible / 32x32 DXT1 thumbnail GIM validation: PASS");
    return 0;
}
