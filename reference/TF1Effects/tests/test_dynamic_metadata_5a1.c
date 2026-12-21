#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "tf1_dynamic_cards.h"
#include "tf1_card_db_overlay.h"
static uint32_t r32(const uint8_t *p){return (uint32_t)p[0]|((uint32_t)p[1]<<8)|((uint32_t)p[2]<<16)|((uint32_t)p[3]<<24);}
static uint16_t r16(const uint8_t *p){return (uint16_t)(p[0]|(p[1]<<8));}
static void w32(uint8_t *p,uint32_t n){p[0]=n;p[1]=n>>8;p[2]=n>>16;p[3]=n>>24;}
static void w16(uint8_t *p,uint16_t n){p[0]=n;p[1]=n>>8;}
static char *load(const char *path){
 FILE *f=fopen(path,"rb");char *buf;long n;
 assert(f);assert(!fseek(f,0,SEEK_END));n=ftell(f);assert(n>0&&n<8192);
 assert(!fseek(f,0,SEEK_SET));buf=malloc((size_t)n+1);assert(buf);
 assert(fread(buf,1,(size_t)n,f)==(size_t)n);buf[n]=0;fclose(f);return buf;
}
static void test_parser(const char *root){
 unsigned id;
 for(id=4661;id<=4666;++id){
  char path[256];char *data;Tf1DynamicEntry entry;unsigned line=0;
  snprintf(path,sizeof(path),"%s/%u/card.toml",root,id);
  data=load(path);
  assert(tf1_dynamic_parse(&entry,data,id,&line)==0);
  assert(entry.card.card_id==id);
  assert(entry.card.effects==NULL);
  assert(tf1_new_card_validate_metadata(&entry.card)==TF1_NEW_CARD_OK);
  if(id==4662){assert(entry.card.properties.kind==2);assert(entry.card.fusion_count==1);assert(entry.card.fusion_recipes[0].material_2==4663);}
  if(id==4664){assert(entry.card.properties.kind==4);assert(entry.card.fusion_count==0);}
  if(id==4665){assert(entry.card.properties.kind==13);assert(entry.card.properties.atk==0);}
  if(id==4666){assert(entry.card.properties.kind==14);assert(entry.card.ritual_count==0);}
  assert(tf1_dynamic_parse(&entry,data,id+1,&line)!=0);
  free(data);
 }
 {
  Tf1DynamicEntry e; unsigned line;
  const char *bad[]={
   "schema_version = 2\nid = 4661\nname = \"X\"\ndescription = \"Y\"\npassword = \"22222222\"\n[properties]\nkind = \"spell\"\natk = 1000\n",
   "schema_version = 2\nid = 4661\nname = \"X\"\ndescription = \"Y\"\npassword = \"22222222\"\n[properties]\nkind = \"ritual\"\n[[fusion.recipes]]\nmaterials = [1,2]\n",
   "schema_version = 2\nid = 4661\nid = 4661\nname = \"X\"\ndescription = \"Y\"\npassword = \"22222222\"\n[properties]\nkind = \"spell\"\n",
   "schema_version = 2\nid = 4661\nname = \"X\"\ndescription = \"Y\"\npassword = \"00000000\"\n[properties]\nkind = \"spell\"\n",
   "schema_version = 2\nid = 4661\nname = \"X\"\ndescription = \"Y\"\npassword = \"22222222\"\nunknown = 1\n[properties]\nkind = \"spell\"\n"
  };
  unsigned i;for(i=0;i<sizeof(bad)/sizeof(bad[0]);++i) assert(tf1_dynamic_parse(&e,bad[i],4661,&line)!=0);
 }
}
static void test_registry(const char *root){
 unsigned id;
 for(id=4661;id<=4666;++id){char path[256];char *data;unsigned line=0;
  snprintf(path,sizeof(path),"%s/%u/card.toml",root,id);data=load(path);
  assert(tf1_dynamic_add_text(data,id,&line)==0);free(data);}
 assert(tf1_dynamic_count()==6);
 assert(tf1_dynamic_find(4664)->properties.kind==4);
 assert(!tf1_dynamic_find(5000));
 assert(tf1_dynamic_add_text("",4661,NULL)==-2);
}
static void test_overlay(unsigned cnt, uint32_t name_size, uint32_t desc_size){
 Tf1DbOriginalTables v={0};Tf1DbOverlay o={0};
 const Tf1NewCard *cards[6];unsigned i;
 v.name=calloc(1,name_size);v.description=calloc(1,desc_size);
 v.index=calloc(1,TF1_DB_INDEX_BYTES);v.sort=calloc(1,TF1_DB_SORT_BYTES);
 v.genre=calloc(1,TF1_DB_GENRE_BYTES);v.property=calloc(1,TF1_DB_PROPERTY_BYTES);
 v.password=calloc(1,TF1_DB_PASSWORD_BYTES);v.internal_id=calloc(1,TF1_DB_INTID_BYTES);
 assert(v.name&&v.description&&v.index&&v.sort&&v.genre&&v.property&&v.password&&v.internal_id);
 w16((uint8_t*)v.internal_id+7*2u,1);
 w32((uint8_t*)v.property+8u,0x80000000u|4007u);
 w32((uint8_t*)v.index+2480*8u,name_size);
 w32((uint8_t*)v.index+2480*8u+4u,desc_size);
 for(i=0;i<cnt;++i)cards[i]=tf1_dynamic_find((uint16_t)(4661u+cnt-1u-i));
 assert(tf1_db_overlay_build_many(&o,&v,cards,cnt)==TF1_DB_OK);
 assert(o.index_size==TF1_DB_INDEX_BYTES+cnt*8u);
 assert(o.property_size==TF1_DB_PROPERTY_BYTES+cnt*8u);
 for(i=0;i<cnt;++i){
  unsigned slot=2480+i,id=4661+i;
  assert(r16(o.internal_id+(id-4000)*2u)==slot);
  assert(r32(o.property+slot*8u)%8192==id);
  assert(r32(o.password+slot*4u)==22222222u+i);
  assert(r16(o.name+r32(o.index+slot*8u))=='E'||r16(o.name+r32(o.index+slot*8u))=='C');
 }
 assert(r32(o.index+(2480u+cnt)*8u)==o.name_size);
 assert(r32(o.index+(2480u+cnt)*8u+4u)==o.description_size);
 assert(r16(v.internal_id+(4661-4000)*2u)==0);
 tf1_db_overlay_free(&o);
 /* Regression: actual vanilla TF1 maps external 4662 to internal slot 655.
  * The synthetic fixture originally left this slot zero and hid the bug. */
 cards[0]=tf1_dynamic_find(4661);
 cards[1]=tf1_dynamic_find(4662);
 w16((uint8_t*)v.internal_id+(4662u-4000u)*2u,655u);
 assert(tf1_db_overlay_build_many(&o,&v,cards,2)==TF1_DB_INVALID);
 w16((uint8_t*)v.internal_id+(4662u-4000u)*2u,0u);
 cards[0]=tf1_dynamic_find(4661);
 cards[1]=tf1_dynamic_find(4661);
 assert(tf1_db_overlay_build_many(&o,&v,cards,2)==TF1_DB_INVALID);
 w16((uint8_t*)v.internal_id+(4661-4000)*2u,200);
 assert(tf1_db_overlay_build_many(&o,&v,cards,1)==TF1_DB_INVALID);
 free((void*)v.name);free((void*)v.description);free((void*)v.index);
 free((void*)v.sort);free((void*)v.genre);free((void*)v.property);
 free((void*)v.password);free((void*)v.internal_id);
}
int main(int argc,char **argv){
 static const uint32_t locales[][2]={{85780,801952},{97132,915728},{97492,912824},{93844,965408},{98832,892020},{82964,735008}};
 unsigned i;assert(argc==2);
 test_parser(argv[1]);test_registry(argv[1]);
 for(i=0;i<6;++i)test_overlay(6,locales[i][0],locales[i][1]);
 puts("5A1: 6 TOML families, dynamic registry, 6x6 EU multi-card overlay: OK");return 0;
}
