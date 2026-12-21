#include "tf1_graphics_native.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static uint8_t high[4224], med[2176], raw[2048], out[4096];
static uint32_t load(const char *file, uint8_t *buf, size_t cap)
{
    FILE *f=fopen(file,"rb"); size_t size;
    if (!f) return 0;
    size=fread(buf,1,cap,f);
    if (fgetc(f)!=EOF) size=0;
    fclose(f);
    return (uint32_t)size;
}
static int require(int x,const char *what)
{
    if (!x) fprintf(stderr,"FAIL %s\n",what);
    return x;
}
int main(int argc,char **argv)
{
    Tf1GimImage img;
    uint32_t highsize, medsize;
    int ok=1;
    if (argc!=4) return 2;
    highsize=load(argv[1],high,sizeof(high));
    medsize=load(argv[2],med,sizeof(med));
    ok &= require(highsize==4224,"high fixture size");
    ok &= require(medsize==2176,"medium fixture size");
    ok &= require(tf1_gim_image(high,highsize,&img)==0,"complete high GIM");
    ok &= require(img.width==128 && img.height==64 && img.pixel_offset==0x80,"high fields");
    ok &= require(tf1_graphic_native_cardh(high,highsize,out)==0,"high slot");
    ok &= require(memcmp(out,high,4096)==0,"high native bytes match");
    ok &= require(tf1_graphic_native_cardh(high,4096,out)==0,"native truncated high input");
    ok &= require(tf1_gim_image(high,4096,&img)!=0,"generic rejects truncated GIM");
    ok &= require(tf1_graphic_native_cardh(high,4095,out)!=0,"high short rejected");
    ok &= require(tf1_gim_image(med,medsize,&img)==0,"medium GIM");
    ok &= require(img.width==64 && img.height==64 && img.pixel_bytes==2048,"medium fields");
    ok &= require(tf1_graphic_native_cardm(med,medsize,out)==0,"medium slot");
    ok &= require(load(argv[3],raw,sizeof(raw))==2048,"raw fixture size");
    ok &= require(memcmp(out,raw,2048)==0,"native medium DXT bit-exact");
    med[0x44] = 5; /* INDEX8 instead of DXT1 */
    ok &= require(tf1_graphic_native_cardm(med,medsize,out)!=0,"non-DXT1 rejected");
    med[0x44] = 8;
    med[0x48] = 128;
    ok &= require(tf1_graphic_native_cardm(med,medsize,out)!=0,"wrong dimensions rejected");
    med[0x48] = 64;
    ok &= require(tf1_graphic_native_cardm(med,medsize-1,out)!=0,"truncated medium rejected");
    high[0]=0;
    ok &= require(tf1_graphic_native_cardh(high,highsize,out)!=0,"bad magic rejected");
    if (ok) printf("External GIM native payload tests PASS (verified 4 KiB/2 KiB output)\n");
    return ok ? 0 : 1;
}
