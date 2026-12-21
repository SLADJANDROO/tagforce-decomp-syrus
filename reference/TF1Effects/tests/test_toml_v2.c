#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "tf1_dynamic_cards.h"
#include "tf1_archetypes.h"

static const char *header =
    "schema_version=2\nid=6835\nname=\"Shadow Dragon HERO\"\n"
    "password=\"28316835\"\nrestriction=\"unlimited\"\n"
    "archetypes=[\"elemental_hero\", \"shadow_dragon\"]\n";
static const char *properties =
    "[properties]\nkind=\"fusion\"\nattribute=\"dark\"\ntype=\"dragon\"\n"
    "level=8\nicon=\"normal\"\nrarity=0\natk=3000\ndef=2500\n";

static int parse_desc(const char *desc, const char *extra, Tf1DynamicEntry *e) {
    char toml[8192];unsigned ln=0;
    int n=snprintf(toml,sizeof(toml),"%s%s%s%s",header,desc,properties,extra);
    assert(n>=0 && (size_t)n<sizeof(toml));
    return tf1_dynamic_parse(e,toml,6835,&ln);
}
int main(void) {
    Tf1DynamicEntry e;
    uint64_t custom=0, again=0;
    unsigned ln;
    const char *literal = "description=\"A \\\"quoted\\\" dragon.\\nNext line.\\\\path\"\n";
    assert(parse_desc(literal,"[[fusion.recipes]]\nmaterials=[6105, \"type:warrior\"]\n",&e)==0);
    assert(!strcmp(e.description,"A \"quoted\" dragon.\nNext line.\\path"));
    assert(e.card.properties.kind==2 && e.card.properties.attribute==2 && e.card.properties.type==1);
    assert(e.fusion[0].material_1==6105 && e.fusion[0].material_2==15);
    assert(e.card.archetype_count==2 && e.archetypes[0]==9);
    assert(tf1_archetypes_resolve("shadow_dragon",&custom)==0);
    assert(tf1_archetypes_resolve("shadow_dragon",&again)==0 && again==custom);
    assert((custom&TF1_ARCHETYPE_CUSTOM_BIT)!=0 && e.archetypes[1]==custom);
    assert(!strcmp(e.archetype_names[1],"shadow_dragon"));
    assert(parse_desc("description=\"\"\"\nFirst # literal\n\"quoted\" line\nThird line\n\"\"\"\n","",&e)==0);
    assert(!strcmp(e.description,"First # literal\n\"quoted\" line\nThird line\n"));
    assert(parse_desc("description=\"Tab\\tReturn\\rBackspace\\bFormfeed\\f\"\n","",&e)==0);
    assert(!strcmp(e.description,"Tab\tReturn\rBackspace\bFormfeed\f"));
    assert(parse_desc("description=\"Simple\"\n","",&e)==0);
    /* Missing archetypes means no membership, a property of the parsed card. */
    {
        const char *absent =
            "schema_version=2\nid=6835\nname=\"X\"\ndescription=\"Y\"\npassword=\"28316835\"\n"
            "[properties]\nkind=\"normal\"\nattribute=\"dark\"\ntype=\"dragon\"\n"
            "level=4\natk=1000\ndef=1200\n";
        assert(tf1_dynamic_parse(&e,absent,6835,&ln)==0);
        assert(e.card.archetypes==NULL && e.card.archetype_count==0);
    }
    assert(parse_desc("description=\"wrong\\q\"\n","",&e)!=0);
    assert(parse_desc("description=\"unterminated\n","",&e)!=0);
    assert(parse_desc("description=\"\"\"\nunterminated\n","",&e)!=0);
    assert(parse_desc("description=\"Y\"\n","[[fusion.recipes]]\nmaterials=[6105, \"archetype:elemental_hero\"]\n",&e)!=0);
    assert(parse_desc("description=\"Y\"\n","[[fusion.recipes]]\nmaterials=[15, 6105]\n",&e)!=0);
    assert(parse_desc("description=\"Y\"\n","[[fusion.recipes]]\nmaterials=[6105, \"type:ticket\"]\n",&e)!=0);
    assert(parse_desc("description=\"Y\"\n","[[fusion.recipes]]\nmaterials=[6105,6106]\n",&e)==0);
    assert(parse_desc("description=\"Y\"\n","",&e)==0);
    assert(tf1_archetypes_resolve("shadow_dragon!",&custom)!=0);
    assert(tf1_archetypes_resolve("elemental_hero",&custom)==0 && custom==9);
    {
        const char *old = "schema_version=1\nid=6835\nname=\"X\"\ndescription=\"Y\"\n"
            "password=\"28316835\"\n[properties]\nkind=0\nattribute=2\ntype=1\nlevel=4\natk=1000\ndef=1200\n";
        assert(tf1_dynamic_parse(&e,old,6835,&ln)!=0);
    }
    puts("5D3 TOML v2: symbolic enums, native/custom archetypes, optional key, escape/multiline, type fusion selectors PASS");
    return 0;
}
