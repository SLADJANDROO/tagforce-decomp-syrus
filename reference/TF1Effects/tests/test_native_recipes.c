/* Linux host dry-run of the opt-in RAM patch. Original copyrighted PRX is
 * read from user-supplied path; never copied into the distributable project.
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_native_recipes.h"
#include "tf1_dynamic_cards.h"

static const Tf1FusionRecipe fusion={6831,4148,4299,0};
static const Tf1RitualRecipe ritual={6832,6617,8};
static Tf1NewCard custom[2];
static int ritual_only;
unsigned tf1_dynamic_count(void) {return ritual_only?1u:2u;}
const Tf1NewCard *tf1_dynamic_at(unsigned i) {return ritual_only ? (i==0?&custom[1]:NULL) : (i<2?&custom[i]:NULL);}
const Tf1FusionRecipe *tf1_new_fusion_find(uint16_t id,uint16_t *count) {
    if(count) *count=(id==6831);
    return id==6831 ? &fusion : NULL;
}
int tf1_new_card_pack_ritual(const Tf1RitualRecipe *r,uint32_t *word) {
    if(!r||!word||!r->ritual_monster_id||r->ritual_monster_id>8191
        ||!r->ritual_spell_id||r->ritual_spell_id>8191||r->required_level>63)
        return TF1_NEW_CARD_ERROR_RITUAL;
    *word=(uint32_t)r->ritual_monster_id|((uint32_t)r->ritual_spell_id<<13)
        |((uint32_t)r->required_level<<26);
    return TF1_NEW_CARD_OK;
}
extern const Tf1FusionRecipe *tf1_host_fusion_table(unsigned *count);
extern const uint32_t *tf1_host_ritual_table(unsigned *count);
#define IMAGE_SIZE 0x112910u
static const unsigned pair[][2]={
 {0xab63c,0xab644},{0xab6c0,0xab6cc},{0xab984,0xab988},
 {0xac0ac,0xac0b4},{0xac178,0xac188},{0xac470,0xac478},
 {0xac610,0xac614},{0xac598,0xac6b4},{0xac738,0xac73c},
 {0xac778,0xac77c},{0xacb10,0xacb14},{0xacbdc,0xacbe4}
};
static uint32_t get(const uint8_t *p,size_t offset) {
 uint32_t v;memcpy(&v,p+offset,4);return v;
}
static void put(uint8_t *p,size_t offset,uint32_t word){memcpy(p+offset,&word,4);}
static void die(const char *message){fprintf(stderr,"Native recipe test FAIL: %s\n",message);exit(1);}
int main(int argc,char **argv)
{
 FILE *f;uint8_t *mod,*before;size_t n;unsigned i,j;
 uint32_t base,hi,lo,got,orig;
 if(argc!=2 && argc!=3)die("expected original libduel_eng.prx path [--ritual-only]");
 ritual_only=(argc==3 && strcmp(argv[2],"--ritual-only")==0);
 if(argc==3&&!ritual_only)die("unknown test mode");
 custom[0].card_id=6831;custom[0].properties.kind=2;custom[0].fusion_count=1;custom[0].fusion_recipes=&fusion;
 custom[1].card_id=6832;custom[1].properties.kind=4;custom[1].properties.level=8;
 custom[1].ritual_count=1;custom[1].ritual_recipes=&ritual;
 f=fopen(argv[1],"rb");if(!f)die("cannot open original PRX");
 if(fseek(f,0x60,SEEK_SET))die("cannot seek to ELF PT_LOAD");
 mod=mmap(0,IMAGE_SIZE,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 if(mod==MAP_FAILED)die("32-bit host test mapping failed");
 n=fread(mod,1,0x10c080,f);fclose(f);
 if(n!=0x10c080)die("wrong original load segment length");
 base=(uint32_t)(uintptr_t)mod;
 before=malloc(IMAGE_SIZE);if(!before)die("malloc failed");
 hi=((base+0x10afac+0x8000u)>>16)&0xffffu;
 for(i=0;i<sizeof(pair)/sizeof(pair[0]);++i){
    uint32_t h=get(mod,pair[i][0]);
    put(mod,pair[i][0],(h&0xffff0000u)|hi);
    put(mod,pair[i][1],(get(mod,pair[i][1])&0xffff0000u)|((base+0x10afac)&0xffffu));
 }
 put(mod,0xa0454, (get(mod,0xa0454)&0xffff0000u)|
               (((base+0x10acb4+0x8000u)>>16)&0xffffu));
 put(mod,0xa0460,(get(mod,0xa0460)&0xffff0000u)|((base+0x10acb4)&0xffffu));
  memcpy(before,mod,IMAGE_SIZE);
 /* Audit is fail-closed: corrupted source data must not cause any patch. */
 mod[0x10acb4]^=1u;
 if(tf1_native_recipes_install(base,IMAGE_SIZE)>=0)die("corrupt Fusion source accepted");
 mod[0x10acb4]^=1u;
 if(memcmp(before,mod,IMAGE_SIZE))die("failed preflight changed memory");
 {int ret=tf1_native_recipes_install(base,IMAGE_SIZE);if(ret!=0){fprintf(stderr,"install returned %d\n",ret);die("valid install rejected");}}
 {
    unsigned count=0;
    const Tf1FusionRecipe *table=tf1_host_fusion_table(&count);
    if(count!=(ritual_only?94u:95u))die("expanded Fusion count wrong");
    if(!ritual_only && (table[94].fusion_monster_id!=6831 || table[94].material_1!=4148
        || table[94].material_2!=4299 || table[94].material_3!=0))
        die("custom Fusion row incorrect");
    if(table[0].fusion_monster_id!=4021 || table[0].material_1!=4148)
        die("original Fusion table changed");
 }
 {
    unsigned count=0;
    const uint32_t *table=tf1_host_ritual_table(&count);
    uint32_t recipe=(uint32_t)6832u | ((uint32_t)6617u<<13) | (8u<<26);
    unsigned originals_for_spell=0;
    if(count!=27u)die("expanded Ritual count wrong");
    if(table[26]!=recipe || table[27]!=0u)die("custom Ritual row/terminator incorrect");
    for(i=0;i<26;++i){
        uint32_t orig=get(before,0x10afac+4*i);
        if(orig!=table[i])die("original Ritual recipe modified");
        if(((orig>>13)&8191u)==6617u)++originals_for_spell;
    }
    if(originals_for_spell!=2u)die("unexpected original Ritual spell 6617 coverage");
 }
 if(get(mod,0xa0458)!=0x00003021u)die("native lookup entry corrupted");
 if((get(mod,0xa0454)&0xffff0000u)!=0x3c050000u ||
    (get(mod,0xa0460)&0xffff0000u)!=0x24a50000u ||
    get(mod,0xa047c)!=(ritual_only?0x2cc2005eu:0x2cc2005fu))
    die("native Fusion instruction patch invalid");
 got=((get(mod,0xa0454)&0xffffu)<<16)+(uint32_t)(int32_t)(int16_t)(get(mod,0xa0460)&0xffffu);
 if(ritual_only ? got!=base+0x10acb4 : got==base+0x10acb4)
    die("Fusion pointer unexpectedly changed");
 orig=0;
 for(i=0;i<sizeof(pair)/sizeof(pair[0]);++i){
    uint32_t a=get(mod,pair[i][0]),b=get(mod,pair[i][1]);
    lo=b&0xffffu;
    got=((a&0xffffu)<<16)+(uint32_t)(int32_t)(int16_t)lo;
    if(got==base+0x10afac || (orig && orig!=got))die("ritual sites disagree");
    orig=got;
 }
 for(j=0;j<IMAGE_SIZE;j++){
    if(mod[j]==before[j])continue;
    if(!ritual_only && ((j>=0xa0454 && j<0xa0458) ||
       (j>=0xa0460 && j<0xa0464) ||
       (j>=0xa047c && j<0xa0480)))continue;
    for(i=0;i<sizeof(pair)/sizeof(pair[0]);++i)
       if((j>=pair[i][0]&&j<pair[i][0]+4)||
          (j>=pair[i][1]&&j<pair[i][1]+4))break;
    if(i==sizeof(pair)/sizeof(pair[0]))die("memory modified outside approved patch sites");
 }
 tf1_native_recipes_forget();
 free(before);munmap(mod,IMAGE_SIZE);
 puts(ritual_only ? "Native Ritual-only host patch dry-run: PASS (26+1 native Ritual entries, 12 ritual sites, untouched Fusion path)" :
    "Native Fusion+Ritual host patch dry-run: PASS (94+1 Fusion, 26+1 Ritual, 12 ritual sites, write audit)");
 return 0;
}
