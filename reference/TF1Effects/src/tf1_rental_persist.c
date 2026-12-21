#include "tf1_rental_persist.h"
#include "tf1_custom_card_state.h"
#include <stdint.h>
#include <string.h>

#ifdef TF1_HOST_TEST
#include <stdio.h>
#define PRIMARY "./tf1_test_unlocks.dat"
#define BACKUP "./tf1_test_unlocks.bak"
#define TMP "./tf1_test_unlocks.tmp"
static int file_read(const char *p, void *buf, unsigned len) {
    FILE *f = fopen(p, "rb"); int n; int trailing;
    if (!f) return -1;
    n = (int)fread(buf, 1, len, f); trailing = fgetc(f);
    if (ferror(f)) n = -1;
    fclose(f);
    return n == (int)len && trailing == EOF ? n : -1;
}
static int file_write(const char *p, const void *buf, unsigned len) {
    FILE *f = fopen(p, "wb"); int n;
    if (!f) return -1;
    n = (int)fwrite(buf, 1, len, f);
    { int flushed = fflush(f); int closed = fclose(f); if (flushed != 0 || closed != 0) return -1; }
    return n == (int)len ? n : -1;
}
static int file_remove(const char *p) { return remove(p); }
static int file_move(const char *a, const char *b) { return rename(a,b); }
#else
#include <pspiofilemgr.h>
#define PRIMARY "ms0:/PSP/PLUGINS/TF1Effects/custom_unlocks.dat"
#define BACKUP "ms0:/PSP/PLUGINS/TF1Effects/custom_unlocks.bak"
#define TMP "ms0:/PSP/PLUGINS/TF1Effects/custom_unlocks.tmp"
static int file_read(const char *p, void *buf, unsigned len) {
    SceUID fd = sceIoOpen(p, PSP_O_RDONLY, 0);
    int n; int extra;
    unsigned char c;
    if (fd < 0) return -1;
    n = sceIoRead(fd,buf,len);
    extra = sceIoRead(fd,&c,1);
    sceIoClose(fd);
    return n == (int)len && extra == 0 ? n : -1;
}
static int file_write(const char *p, const void *buf, unsigned len) {
    SceUID fd = sceIoOpen(p,PSP_O_WRONLY|PSP_O_CREAT|PSP_O_TRUNC,0666);
    int n; int rc;
    if (fd < 0) return -1;
    n = sceIoWrite(fd,buf,len);
    rc = sceIoClose(fd);
    return n == (int)len && rc >= 0 ? n : -1;
}
static int file_remove(const char *p) { return sceIoRemove(p); }
static int file_move(const char *a, const char *b) { return sceIoRename(a,b); }
#endif

/* Explicit fixed-size format, v1: only IDs of password-unlocked custom
 * cards. No raw status/limit bytes, original save data or pointers. */
#define MAGIC 0x55314654u /* 'TF1U' little-endian */
#define VERSION 1u
#define MAX_IDS 24u
typedef struct UnlockFile {
    uint32_t magic;
    uint32_t version;
    uint32_t count;
    uint32_t ids[MAX_IDS];
    uint32_t checksum;
} UnlockFile;

typedef char VerifyUnlockFileSize[(sizeof(UnlockFile) == 112u) ? 1 : -1];
static uint32_t last_ids[MAX_IDS];
static uint32_t last_count;
static int initialized;
static int needs_repair;

static uint32_t hash_bytes(const void *data, unsigned size) {
    const unsigned char *p = (const unsigned char *)data;
    uint32_t h=2166136261u;
    unsigned i;
    for(i=0;i<size;++i) { h ^= p[i]; h *= 16777619u; }
    return h;
}
static int valid_file(const UnlockFile *f) {
    unsigned i, j;
    if (f->magic != MAGIC || f->version != VERSION || f->count > MAX_IDS) return 0;
    if (f->checksum != hash_bytes(f,sizeof(*f)-sizeof(f->checksum))) return 0;
    for (i=0;i<f->count;++i) {
        if (f->ids[i] < 4000u || f->ids[i] > 8191u) return 0;
        for(j=0;j<i;++j) if (f->ids[j] == f->ids[i]) return 0;
    }
    return 1;
}
static int load_file(const char *path, UnlockFile *f) {
    if (file_read(path,f,sizeof(*f)) < 0) return -1;
    return valid_file(f) ? 0 : -2;
}
static int id_present(uint32_t id, const uint32_t *ids, uint32_t n) {
    uint32_t j;
    for (j=0;j<n;++j) if(ids[j]==id) return 1;
    return 0;
}
static void collect_current(uint32_t *ids, uint32_t *count) {
    uint32_t i;
    *count=0;
    for(i=0;i<g_tf1_custom_card_state_count && i<MAX_IDS;++i) {
        if (g_tf1_custom_card_states[i].status & 1u)
            ids[(*count)++] = g_tf1_custom_card_states[i].card_id;
    }
}
static int same_ids(const uint32_t *a,uint32_t an,const uint32_t *b,uint32_t bn) {
    uint32_t i;
    if (an!=bn) return 0;
    for(i=0;i<an;++i) if(!id_present(a[i],b,bn)) return 0;
    return 1;
}
int tf1_rental_persist_restore(void) {
    UnlockFile f;
    uint32_t i;
    int result;
    if (initialized) return -3;
    if (g_tf1_custom_card_state_count > MAX_IDS) return -4;
    result=load_file(PRIMARY,&f);
    if (result!=0) {
        result=load_file(BACKUP,&f);
        if (result==0) needs_repair=1;
    }
    if (result==0) {
        for(i=0;i<g_tf1_custom_card_state_count;++i) {
            Tf1CustomCardState *state=&g_tf1_custom_card_states[i];
            if(id_present(state->card_id,f.ids,f.count))
                state->status |= 1u; /* restore only unlock, preserve restrictions */
        }
    }
    collect_current(last_ids,&last_count);
    /* Force rewriting a clean primary if fallback backup was loaded; otherwise
     * preserve an absent file until at least one new card is unlocked. */
    initialized = 1;
    return result==0 ? (int)last_count : 0;
}
int tf1_rental_persist_flush(void) {
    UnlockFile f;
    uint32_t ids[MAX_IDS]; uint32_t count=0;
    uint32_t i;
    if (!initialized || g_tf1_custom_card_state_count > MAX_IDS) return -3;
    collect_current(ids,&count);
    if (!needs_repair && same_ids(ids,count,last_ids,last_count)) return 0;
    memset(&f,0,sizeof(f));
    f.magic=MAGIC;f.version=VERSION;f.count=count;
    for(i=0;i<count;++i) f.ids[i]=ids[i];
    f.checksum=hash_bytes(&f,sizeof(f)-sizeof(f.checksum));
    /* File is written completely before altering an existing primary.
     * Keep last good backup if writing fails. */
    if (file_write(TMP,&f,sizeof(f)) < 0) return -1;
    if (needs_repair) {
        /* Backup is our last good copy; do not overwrite it with the corrupt
         * primary while restoring a damaged installation. */
        file_remove(PRIMARY);
    } else {
        file_remove(BACKUP);
        if (file_move(PRIMARY,BACKUP) < 0) {
            /* Missing primary is fine (first unlock). */
        }
    }
    if (file_move(TMP,PRIMARY) < 0) {
        file_move(BACKUP,PRIMARY);
        return -2;
    }
    needs_repair=0;
    last_count=count;
    memcpy(last_ids,ids,count*sizeof(ids[0]));
    return 1;
}

#ifdef TF1_HOST_TEST
void tf1_rental_persist_test_restart(void) {
    initialized=0;last_count=0;needs_repair=0;
    memset(last_ids,0,sizeof(last_ids));
}
#endif
