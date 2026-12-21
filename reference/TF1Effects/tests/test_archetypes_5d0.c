#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "tf1_dynamic_cards.h"
#include "tf1_archetypes.h"

static const char *base =
    "schema_version=2\n"
    "id=6833\n"
    "name=\"Test Custom HERO\"\n"
    "description=\"Simple native archetype test\"\n"
    "password=\"28316833\"\n"
    "restriction=\"unlimited\"\n";
static const char *props =
    "[properties]\nkind=\"normal\"\nattribute=\"dark\"\ntype=\"dragon\"\nlevel=4\n"
    "icon=\"normal\"\nrarity=0\natk=1800\ndef=1200\n";
static int parse(const char *line, Tf1DynamicEntry *entry) {
    char toml[2048]; unsigned ln;
    snprintf(toml,sizeof(toml),"%s%s%s",base,line,props);
    return tf1_dynamic_parse(entry,toml,6833,&ln);
}
int main(void) {
    Tf1DynamicEntry card; char toml[2048]; unsigned ln;
    uint16_t found[2]={0xffff,0xffff};
    uint64_t custom=0, native=0, again=0;
    assert(tf1_archetypes_resolve("elemental_hero",&native)==0 && native==9);
    assert(tf1_archetypes_resolve("shadow_dragon",&custom)==0 && (custom&TF1_ARCHETYPE_CUSTOM_BIT));
    assert(tf1_archetypes_resolve("shadow_dragon",&again)==0 && custom==again);
    assert(tf1_archetypes_resolve("Shadow Dragon",&again)!=0);
    assert(tf1_archetypes_native(9)!=NULL);
    assert(tf1_archetypes_native(9)->nid==0x93517477u);
    assert(tf1_archetypes_native(25)!=NULL);
    assert(tf1_archetypes_native(1000)==NULL);
    assert(parse("",&card)==0);
    assert(card.card.archetype_count==0 && card.card.archetypes==NULL);
    assert(parse("archetypes=[]\n",&card)==0);
    assert(card.card.archetype_count==0 && card.card.archetypes==NULL);
    assert(parse("archetypes=[\"elemental_hero\",\"shadow_dragon\"]\n",&card)==0);
    assert(card.card.archetype_count==2 && card.card.archetypes[0]==9
        && card.card.archetypes[1]==custom);
    assert(strcmp(card.card.archetype_names[1],"shadow_dragon")==0);
    assert(parse("archetypes=[\"elemental_hero\",\"elemental_hero\"]\n",&card)<0);
    assert(parse("archetypes=[26]\n",&card)<0);
    assert(parse("archetypes=[\"invalid archetype\"]\n",&card)<0);
    assert(parse("archetypes=[\"HERO\"]\n",&card)<0);
    assert(parse("archetypes=[\"elemental_hero\",\"elemental_hero\"]\n",&card)<0);
    assert(parse("archetypes=[\"shadow_dragon\",\"shadow_dragon\"]\n",&card)<0);
    assert(parse("archetypes=[\"a\",\"b\",\"c\",\"d\",\"e\",\"f\",\"g\",\"h\",\"i\"]\n",&card)<0);
    assert(parse("archetypes=[\"elemental_hero\"]\narchetypes=[\"elemental_hero\"]\n",&card)<0);
    /* The actual registry is the immutable metadata of valid discovered cards. */
    snprintf(toml,sizeof(toml),"%sarchetypes=[\"elemental_hero\",\"shadow_dragon\"]\n%s",base,props);
    assert(tf1_dynamic_add_text(toml,6833,&ln)==0);
    assert(tf1_archetypes_has(6833,9));
    assert(tf1_archetypes_has(6833,custom));
    assert(!tf1_archetypes_has(6833,11));
    assert(!tf1_archetypes_has(6105,9));
    assert(tf1_archetypes_custom_candidates(9,found,2)==1);
    assert(found[0]==6833 && found[1]==0xffff);
    assert(tf1_archetypes_custom_candidates(custom,NULL,0)==1);
    assert(tf1_archetypes_native_member_count(9)==1);
    assert(tf1_archetypes_native_member_count(11)==0);
    assert(tf1_archetypes_native_member_count(1000)==0);
    puts("5D0 optional native/custom archetype tests: OK");
    return 0;
}
