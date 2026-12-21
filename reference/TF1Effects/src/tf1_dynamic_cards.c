#include "tf1_dynamic_cards.h"
#include "tf1_archetypes.h"
#ifdef TF1_VANILLA_HERO_BATCH
#include "tf1_card_manifest.h"
#endif
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#ifndef TF1_HOST_TEST
#include <pspiofilemgr.h>
#include <pspkernel.h>
#endif

#define CARDS_ROOT "ms0:/PSP/PLUGINS/TF1Effects/cards"
static Tf1DynamicEntry s_cards[TF1_DYNAMIC_MAX_CARDS];
static unsigned s_count;
static int s_scanned;
static Tf1DynamicScanError s_scan_errors[TF1_DYNAMIC_MAX_CARDS];
static unsigned s_scan_errors_total;
unsigned tf1_dynamic_scan_error_count(void) { return s_scan_errors_total; }
const Tf1DynamicScanError *tf1_dynamic_scan_error_at(unsigned index) {
    return index < s_scan_errors_total && index < TF1_DYNAMIC_MAX_CARDS
        ? &s_scan_errors[index] : NULL;
}
#ifndef TF1_HOST_TEST
static void record_scan_error(unsigned id, int status, unsigned line) {
    if (s_scan_errors_total < TF1_DYNAMIC_MAX_CARDS) {
        Tf1DynamicScanError *e = &s_scan_errors[s_scan_errors_total];
        e->card_id=id; e->status=status; e->line=line;
    }
    ++s_scan_errors_total;
}
#endif

static const char *const s_tags[34] = {
    "remove_from_play", "destroy_spell_trap", "destroy_monster",
    "deck_destruction", "hand_destruction", "lv_monster", "toon",
    "spirit", "union", "fusion_material", "token", "flip",
    "change_position", "take_control", "negate_effect", "attribute", "type",
    "return_card", "draw", "search_deck", "recover_from_graveyard",
    "change_atk_def", "pierce", "indestructible", "restrict_attack",
    "direct_attack", "multiple_attack", "damage_lp", "lp_recovery",
    "spell_counter", "gamble", "special_summon", "no_normal_summon",
    "game_original"
};
static char *trim(char *s) {
    size_t n;
    while (*s == ' ' || *s == '\t' || *s == '\r') ++s;
    n = strlen(s);
    while (n && (s[n-1] == ' ' || s[n-1] == '\t' || s[n-1] == '\r')) s[--n] = 0;
    return s;
}
static int decimal(const char *s, int lo, int hi, int *out) {
    long n=0; int sign=1;
    if (*s == '-') { sign=-1; ++s; }
    if (!*s) return -1;
    while (*s) {
        if (*s < '0' || *s > '9') return -1;
        n=n*10+(*s++-'0');
        if (n > 100000000L) return -1;
    }
    n*=sign;
    if (n < lo || n > hi) return -1;
    *out=(int)n; return 0;
}
/* Strict TOML basic strings. Triple-quoted strings may contain real LF;
 * other strings may only contain LF via \n. UTF-8 bytes are preserved. */
static int string_value(const char *src, char *dst, size_t cap) {
    const char *p=src;
    int multiline;
    size_t n=0;
    if (*p!='"') return -1;
    multiline = p[1]=='"' && p[2]=='"';
    p += multiline ? 3 : 1;
    if (multiline && *p=='\n') ++p; /* TOML trims immediate initial LF */
    while (*p) {
        unsigned char c=(unsigned char)*p++;
        if (c=='"') {
            if (!multiline || (p[0]=='"' && p[1]=='"')) {
                if (multiline) p+=2;
                while (*p==' ' || *p=='\t' || *p=='\r') ++p;
                if (*p) return -1;
                dst[n]=0; return 0;
            }
        }
        if (c=='\\') {
            if (!*p) return -1;
            c=(unsigned char)*p++;
            if (c=='n') c='\n';
            else if (c=='r') c='\r';
            else if (c=='t') c='\t';
            else if (c=='b') c='\b';
            else if (c=='f') c='\f';
            else if (c!='"' && c!='\\') return -1;
        } else if (c<32 && !(multiline && (c=='\n'||c=='\r'))) return -1;
        if (n+1>=cap) return -1;
        dst[n++]=(char)c;
    }
    return -1;
}
/* Locate unescaped closing triple quotes. */
static int triple_finished(const char *s) {
    size_t i;
    for (i=3;s[i];++i) {
        unsigned j=0;
        if (s[i]!='"'||s[i+1]!='"'||s[i+2]!='"') continue;
        while (i>j && s[i-1-j]=='\\') ++j;
        if (!(j&1)) return 1;
    }
    return 0;
}
static int string_enum(const char *raw, const char *const *names, size_t count, int *out) {
    char name[64]; size_t i;
    if (string_value(raw,name,sizeof(name))) return -1;
    for (i=0;i<count;++i) if(names[i] && !strcmp(name,names[i])) {
        *out=(int)i;return 0;
    }
    return -1;
}
static const char *const s_kinds[15]={
    "normal","effect","fusion","fusion_effect","ritual","ritual_effect",
    "toon","spirit","union","token",NULL,NULL,NULL,"spell","trap"
};
static const char *const s_attributes[10]={
    "none","light","dark","water","fire","earth","wind","divine","spell","trap"
};
static const char *const s_types[25]={
    "none","dragon","zombie","fiend","pyro","sea_serpent","rock","machine",
    "fish","dinosaur","insect","beast","beast_warrior","plant","aqua",
    "warrior","winged_beast","fairy","spellcaster","thunder","reptile",
    "divine_beast","spell","trap","ticket"
};
static const char *const s_icons[7]={
    "normal","counter","field","equip","continuous","quick_play","ritual"
};
static int list_tokens(const char *src, char values[][96], unsigned capacity, unsigned *n) {
    const char *p=src;
    unsigned count=0;
    if (*p++!='[') return -1;
    for (;;) {
        unsigned len=0, quoted=0, closed=0;
        while (*p==' '||*p=='\t') ++p;
        if (*p==']') { ++p;break; }
        if (!*p||count>=capacity) return -1;
        if (*p=='"') { quoted=1;values[count][len++]=*p++; }
        while (*p) {
            char c=*p;
            if (quoted) {
                if (c=='"') { if(len+1>=96)return -1;values[count][len++]=*p++;closed=1;break; }
                if (c=='\\') {
                    if (len+2>=96 || !p[1]) return -1;
                    values[count][len++]=*p++;
                    values[count][len++]=*p++;
                    continue;
                }
            } else if (c==','||c==']'||c==' '||c=='\t') break;
            if (len+1>=96) return -1;
            values[count][len++]=*p++;
        }
        if (quoted&&!closed) return -1;
        values[count][len]=0;
        ++count;
        while (*p==' '||*p=='\t') ++p;
        if (*p==',') { ++p;while (*p==' '||*p=='\t')++p; if (*p==']')return -1;continue; }
        if (*p==']') { ++p;break; }
        return -1;
    }
    while (*p==' '||*p=='\t') ++p;
    if (*p) return -1;
    *n=count; return 0;
}
static int tag_array(Tf1DynamicEntry *out, const char *src) {
    char tokens[34][96]; unsigned n,i,k; char tag[96];
    if (list_tokens(src,tokens,34,&n)) return -1;
    for (i=0;i<n;++i) {
        if (string_value(tokens[i],tag,sizeof(tag))) return -1;
        for (k=0;k<34 && strcmp(tag,s_tags[k]);++k) {}
        if (k==34 || (out->card.tags & (UINT64_C(1)<<(k+1u)))) return -1;
        out->card.tags |= UINT64_C(1)<<(k+1u);
    }
    return 0;
}
static int archetypes_array(Tf1DynamicEntry *out, const char *src) {
    char tokens[TF1_DYNAMIC_MAX_ARCHETYPES][96];
    unsigned i,j,n=0;
    if (list_tokens(src,tokens,TF1_DYNAMIC_MAX_ARCHETYPES,&n)) return -1;
    for (i=0;i<n;++i) {
        uint64_t key;
        if (string_value(tokens[i],out->archetype_names[i],sizeof(out->archetype_names[i]))) return -1;
        if (tf1_archetypes_resolve(out->archetype_names[i],&key)) return -1;
        for (j=0;j<i;++j) if (out->archetypes[j]==key) return -1;
        out->archetypes[i]=key;
    }
    out->card.archetypes=n?out->archetypes:NULL;
    out->card.archetype_names=n?out->archetype_names:NULL;
    out->card.archetype_count=(uint8_t)n;
    return 0;
}
static int int_array(const char *src, uint16_t out[3], unsigned *n) {
    char tokens[3][96]; unsigned i;
    if (list_tokens(src,tokens,3,n) || (*n!=2 && *n!=3)) return -1;
    for (i=0;i<*n;++i) {
        int v;
        if (tokens[i][0]=='"') {
            char spec[96];
            if (string_value(tokens[i],spec,sizeof(spec)) || strncmp(spec,"type:",5)) return -1;
            /* Vanilla supports monster type selectors 1..20, not 21+. */
            { unsigned j; v=0;
              for(j=1;j<=20;++j) if(!strcmp(spec+5,s_types[j])) { v=(int)j;break; }
              if(!v) return -1;
            }
        } else if (decimal(tokens[i],21,8191,&v)) return -1;
        out[i]=(uint16_t)v;
    }
    return 0;
}

int tf1_dynamic_parse(Tf1DynamicEntry *out, const char *toml,
                      unsigned folder_id, unsigned *error_line) {
    char line[4096]; static char multiline_raw[TF1_DYNAMIC_MAX_TOML+1u]; size_t pos=0; unsigned ln=0, section=0, fusion_n=0, ritual_n=0, k=0;
    int had_properties=0;
    uint64_t root_seen=0, prop_seen=0, recipe_seen=0;
    int value=0, password=0, kind=0;
    if (error_line) *error_line=0;
    if (!out || !toml || folder_id < TF1_NEW_CARD_ID_MIN || folder_id > TF1_NEW_CARD_ID_MAX) return -1;
    memset(out,0,sizeof(*out));
    out->card.card_id=(uint16_t)folder_id;
    out->card.name=out->name;
    out->card.description=out->description;
    out->card.properties.atk=0;
    out->card.properties.def=0;
    while (toml[pos]) {
        char *s,*eq,*key,*val;
        unsigned j=0;
        ++ln;
        while (toml[pos] && toml[pos]!='\n') {
            if (j+1>=sizeof(line)) goto fail;
            line[j++]=toml[pos++];
        }
        if (toml[pos]=='\n') ++pos;
        line[j]=0;
        /* Strip comments only outside TOML basic strings. */
        { int q=0, esc=0; for (j=0;line[j];++j) {
            if (line[j]=='"' && !esc) q=!q;
            if (line[j]=='#' && !q) { line[j]=0; break; }
            if (line[j]=='\\' && q && !esc) esc=1; else esc=0;
        }}
        s=trim(line);
        if (!*s) continue;
        if (s[0]=='[') {
            if (!strcmp(s,"[properties]")) { if(had_properties)goto fail;had_properties=1;section=1;continue; }
            if (!strcmp(s,"[[fusion.recipes]]")) {
                if (fusion_n>=TF1_DYNAMIC_MAX_RECIPES) goto fail;
                out->fusion[fusion_n++].fusion_monster_id=(uint16_t)folder_id;
                section=2; recipe_seen=0; continue;
            }
            if (!strcmp(s,"[[ritual.recipes]]")) {
                if (ritual_n>=TF1_DYNAMIC_MAX_RECIPES) goto fail;
                out->ritual[ritual_n++].ritual_monster_id=(uint16_t)folder_id;
                section=3; recipe_seen=0; continue;
            }
            goto fail;
        }
        eq=strchr(s,'='); if (!eq) goto fail;
        *eq=0; key=trim(s); val=trim(eq+1);
#define SETKEY(BIT) do { if ((BIT) >= 63 || (section==0 ? root_seen : section==1 ? prop_seen : recipe_seen) & (UINT64_C(1)<<(BIT))) goto fail; if (section==0) root_seen|=UINT64_C(1)<<(BIT); else if(section==1)prop_seen|=UINT64_C(1)<<(BIT); else recipe_seen|=UINT64_C(1)<<(BIT); } while(0)
        if (section==0) {
            if (!strcmp(key,"schema_version")) { SETKEY(0); if(decimal(val,2,2,&value))goto fail; }
            else if (!strcmp(key,"id")) { SETKEY(1); if(decimal(val,(int)folder_id,(int)folder_id,&value))goto fail; }
            else if (!strcmp(key,"name")) { SETKEY(2); if(string_value(val,out->name,sizeof(out->name)) || !out->name[0])goto fail; }
            else if (!strcmp(key,"description")) {
                SETKEY(3);
                if (val[0]=='"' && val[1]=='"' && val[2]=='"') {
                    size_t m=strlen(val);
                    if (m>=sizeof(multiline_raw)) goto fail;
                    memcpy(multiline_raw,val,m+1);
                    while (!triple_finished(multiline_raw)) {
                        unsigned z=0;
                        if(!toml[pos]) goto fail;
                        if(m+1>=sizeof(multiline_raw)) goto fail;
                        multiline_raw[m++]='\n';
                        ++ln;
                        while(toml[pos] && toml[pos]!='\n') {
                            if (m+1>=sizeof(multiline_raw)) goto fail;
                            multiline_raw[m++]=toml[pos++];
                            ++z;
                        }
                        if (toml[pos]=='\n') ++pos;
                        multiline_raw[m]=0;
                        (void)z;
                    }
                    val=multiline_raw;
                }
                if(string_value(val,out->description,sizeof(out->description)) || !out->description[0])goto fail;
            }
            else if (!strcmp(key,"password")) { char pwd[16]; unsigned k; SETKEY(4); if(string_value(val,pwd,sizeof(pwd))||strlen(pwd)!=8)goto fail;
                password=0; for(k=0;k<8;++k){if(pwd[k]<'0'||pwd[k]>'9')goto fail; password=password*10+(pwd[k]-'0');} if(!password)goto fail;
                out->card.properties.password=(uint32_t)password;
            }
            else if (!strcmp(key,"restriction")) { char r[24]; SETKEY(5); if(string_value(val,r,sizeof(r)))goto fail;
                if(!strcmp(r,"unlimited"))out->card.restriction=TF1_RESTRICTION_UNLIMITED;
                else if(!strcmp(r,"limited"))out->card.restriction=TF1_RESTRICTION_LIMITED;
                else if(!strcmp(r,"semi_limited"))out->card.restriction=TF1_RESTRICTION_SEMI_LIMITED;
                else if(!strcmp(r,"forbidden"))out->card.restriction=TF1_RESTRICTION_FORBIDDEN;
                else goto fail;
            }
            else if (!strcmp(key,"tags")) { SETKEY(6); if(tag_array(out,val))goto fail; }
            else if (!strcmp(key,"archetypes")) { SETKEY(7); if(archetypes_array(out,val))goto fail; }
            else goto fail;
        } else if (section==1) {
            int *dummy=0; (void)dummy;
            if (!strcmp(key,"kind")) { SETKEY(0); if(string_enum(val,s_kinds,15,&value))goto fail; out->card.properties.kind=(uint8_t)value; }
            else if (!strcmp(key,"attribute")) { SETKEY(1); if(string_enum(val,s_attributes,10,&value))goto fail; out->card.properties.attribute=(uint8_t)value; }
            else if (!strcmp(key,"type")) { SETKEY(2); if(string_enum(val,s_types,25,&value))goto fail; out->card.properties.type=(uint8_t)value; }
            else if (!strcmp(key,"level")) { SETKEY(3); if(decimal(val,0,15,&value))goto fail; out->card.properties.level=(uint8_t)value; }
            else if (!strcmp(key,"icon")) { SETKEY(4); if(string_enum(val,s_icons,7,&value))goto fail; out->card.properties.icon=(uint8_t)value; }
            else if (!strcmp(key,"rarity")) { SETKEY(5); if(decimal(val,0,7,&value))goto fail; out->card.properties.rarity=(uint8_t)value; }
            else if (!strcmp(key,"atk")) { SETKEY(6); if(decimal(val,-1,5100,&value)||(value!=-1 && value%10))goto fail; out->card.properties.atk=(int16_t)value; }
            else if (!strcmp(key,"def")) { SETKEY(7); if(decimal(val,-1,5100,&value)||(value!=-1 && value%10))goto fail; out->card.properties.def=(int16_t)value; }
            else goto fail;
        } else if (section==2) {
            if (strcmp(key,"materials")) goto fail;
            SETKEY(0);
            {uint16_t mat[3]={0}; unsigned n=0;
             if (int_array(val,mat,&n))goto fail;
             out->fusion[fusion_n-1].material_1=mat[0];
             out->fusion[fusion_n-1].material_2=mat[1];
             out->fusion[fusion_n-1].material_3=mat[2];}
        } else if (section==3) {
            if (!strcmp(key,"spell")) { SETKEY(0); if(decimal(val,1,8191,&value))goto fail; out->ritual[ritual_n-1].ritual_spell_id=(uint16_t)value; }
            else if (!strcmp(key,"required_level")) { SETKEY(1); if(decimal(val,0,63,&value))goto fail; out->ritual[ritual_n-1].required_level=(uint8_t)value; }
            else goto fail;
        }
#undef SETKEY
    }
    if ((root_seen & 31u)!=31u || (prop_seen & 1u)==0) goto fail;
    kind=out->card.properties.kind;
    if (kind<=9) {
        if ((prop_seen & (UINT64_C(1)<<1 | UINT64_C(1)<<2 | UINT64_C(1)<<3 |
             UINT64_C(1)<<6 | UINT64_C(1)<<7)) !=
            (UINT64_C(1)<<1 | UINT64_C(1)<<2 | UINT64_C(1)<<3 | UINT64_C(1)<<6 | UINT64_C(1)<<7)) goto fail;
    } else if (prop_seen & ((UINT64_C(1)<<1)|(UINT64_C(1)<<2)|(UINT64_C(1)<<3)|(UINT64_C(1)<<6)|(UINT64_C(1)<<7))) goto fail;
    if (fusion_n && kind!=2 && kind!=3) goto fail;
    if (ritual_n && kind!=4 && kind!=5) goto fail;
    for (k=0;k<fusion_n;++k) if (!out->fusion[k].material_1 || !out->fusion[k].material_2) goto fail;
    for (k=0;k<ritual_n;++k) if (!out->ritual[k].ritual_spell_id || out->ritual[k].required_level!=out->card.properties.level) goto fail;
    out->card.fusion_count=(uint16_t)fusion_n;
    out->card.ritual_count=(uint16_t)ritual_n;
    if (fusion_n) out->card.fusion_recipes=out->fusion;
    if (ritual_n) out->card.ritual_recipes=out->ritual;
    if (tf1_new_card_validate_metadata(&out->card)!=TF1_NEW_CARD_OK) goto fail;
    return 0;
fail:
    if (error_line) *error_line=ln;
    memset(out,0,sizeof(*out));
    return -1;
}

unsigned tf1_dynamic_count(void) { return s_count; }
const Tf1NewCard *tf1_dynamic_at(unsigned i) { return i<s_count ? &s_cards[i].card : 0; }
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    unsigned i; for(i=0;i<s_count;++i) if(s_cards[i].card.card_id==id)return &s_cards[i].card;
    return 0;
}
void tf1_dynamic_reset(void) { if (!s_scanned) { s_count=0; memset(s_cards,0,sizeof(s_cards)); } }
int tf1_dynamic_add_text(const char *toml, unsigned id, unsigned *error_line) {
    unsigned i;
    Tf1DynamicEntry *e;
    if (s_scanned || s_count>=TF1_DYNAMIC_MAX_CARDS) return -1;
    for(i=0;i<s_count;++i) if(s_cards[i].card.card_id==id)return -2;
    e=&s_cards[s_count];
    if (tf1_dynamic_parse(e,toml,id,error_line)) return -3;
    for(i=0;i<s_count;++i)
        if(s_cards[i].card.properties.password==e->card.properties.password) {
            memset(e,0,sizeof(*e)); return -4;
        }
    for(i=0;i<s_count;++i) {
        unsigned a,b;
        const Tf1DynamicEntry *old=&s_cards[i];
        for(a=0;a<e->card.archetype_count;++a) {
            if(!(e->archetypes[a] & TF1_ARCHETYPE_CUSTOM_BIT)) continue;
            for(b=0;b<old->card.archetype_count;++b) {
                if(old->archetypes[b]==e->archetypes[a] &&
                   strcmp(old->archetype_names[b],e->archetype_names[a])) {
                    memset(e,0,sizeof(*e));return -5; /* 64-bit hash collision */
                }
            }
        }
    }
    ++s_count;
    return 0;
}

#ifdef TF1_VANILLA_HERO_BATCH
/* TOML-anchored discovery: names need not be numeric. Vanilla-effect-only
 * manifests are cataloged but NEVER installed as new card database records. */
int tf1_dynamic_scan_once(void) {
    static char text[TF1_MANIFEST_MAX_BYTES+1u];
    unsigned i,added=0;
    int rc;
    if(s_scanned)return (int)s_count;
    rc=tf1_manifest_scan_once(TF1_MANIFEST_ROOT);
    if(rc<0 || tf1_manifest_errors())return -2;
    for(i=0;i<tf1_manifest_count();++i){
        const Tf1Manifest *entry=tf1_manifest_at(i);
        char path[240];unsigned error_line=0;
        int status;
        if(!entry||entry->vanilla_effect)continue;
        if(tf1_manifest_path(path,sizeof(path),TF1_MANIFEST_ROOT,entry->id,"card.toml")<0 ||
           tf1_manifest_read(path,text,sizeof(text))<0){
            #ifndef TF1_HOST_TEST
            record_scan_error(entry?entry->id:0u,-6,0);
#endif
            return -2;
        }
        status=tf1_dynamic_add_text(text,entry->id,&error_line);
        if(status<0){
#ifndef TF1_HOST_TEST
            record_scan_error(entry->id,status,error_line);
#endif
            return -2;}
        ++added;
    }
    s_scanned=1;
#ifndef TF1_HOST_TEST
    sceKernelPrintf("[TF1M] TOML-id catalog=%u custom=%u vanilla_effect=%u\n",
        (unsigned)tf1_manifest_count(),added,(unsigned)(tf1_manifest_count()-added));
#endif
    return (int)s_count;
}
#else
int tf1_dynamic_scan_once(void) {
#ifndef TF1_HOST_TEST
    SceUID dir;
    SceIoDirent ent;
    static char buffer[TF1_DYNAMIC_MAX_TOML+1u];
    int total=0;
    if(s_scanned)return (int)s_count;
    dir=sceIoDopen(CARDS_ROOT);
    if(dir<0){sceKernelPrintf("[TF1M] 5A1 discovery unavailable dir=%s err=%d\n",CARDS_ROOT,(int)dir);s_scanned=1;return -1;}
    while (1) {
        char path[160]; unsigned id=0,err=0; const char *p;
        SceUID file; int n,got=0,result;
        memset(&ent,0,sizeof(ent)); n=sceIoDread(dir,&ent);
        if(n<0) {sceKernelPrintf("[TF1M] 5A1 directory iteration failed=%d\n",n);sceIoDclose(dir);return -2;}
        if(n==0)break;
        p=ent.d_name;
        if(!*p || (*p=='0' && p[1]))continue;
        while(*p){if(*p<'0'||*p>'9'){id=0;break;}id=id*10u+(unsigned)(*p++-'0');if(id>TF1_NEW_CARD_ID_MAX){id=0;break;}}
        if(id<TF1_NEW_CARD_ID_MIN)continue;
        if(s_count>=TF1_DYNAMIC_MAX_CARDS){sceKernelPrintf("[TF1M] 5A1 discovery capacity exceeded; no publish\n");sceIoDclose(dir);return -2;}
        /* ID numeric names only; the file open below also checks the path. */
        {
            const char *prefix=CARDS_ROOT "/";
            char *q=path; unsigned j=0;
            while(prefix[j]) { if(j>=sizeof(path)-16u) break; *q++=prefix[j++]; }
            p=ent.d_name;while(*p && (size_t)(q-path)<sizeof(path)-11u)*q++=*p++;
            memcpy(q,"/card.toml",11);
        }
        file=sceIoOpen(path,PSP_O_RDONLY,0);
        if(file<0){
            sceKernelPrintf("[TF1M] 5A1 skip id=%u missing card.toml\n",id);
            continue;
        }
        while(got<(int)TF1_DYNAMIC_MAX_TOML) {
            n=sceIoRead(file,buffer+got,TF1_DYNAMIC_MAX_TOML-(unsigned)got);
            if(n<=0)break;
            got+=n;
        }
        /* Detect larger input, never parse a truncation. */
        n=sceIoRead(file,buffer+got,1);
        sceIoClose(file);
        if(n!=0 || got<=0){sceKernelPrintf("[TF1M] 5A1 reject id=%u file too big/empty\n",id);record_scan_error(id,-6,0);continue;}
        buffer[got]=0;
        result=tf1_dynamic_add_text(buffer,id,&err);
        sceKernelPrintf("[TF1M] 5A1 card id=%u toml=%d line=%u\n",id,result,err);
        if(result==0)++total;
        else record_scan_error(id,result,err);
    }
    sceIoDclose(dir);
    s_scanned=1;
    sceKernelPrintf("[TF1M] 5A1 discovery complete count=%u added=%d\n",s_count,total);
    return (int)s_count;
#else
    return (int)s_count;
#endif
}

#endif /* TF1_VANILLA_HERO_BATCH */
