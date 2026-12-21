/* The game disc in the browser: the user's ISO is a File that only a worker can read synchronously, and the game
   wants POSIX files (platform/pc/io.c opens "<TAGFORCE_ROOT>/PSP_GAME/..."). So TAGFORCE_ROOT is the virtual
   directory /iso, and open/read/lseek/close/stat/access/opendir/readdir/closedir are wrapped (link flags --wrap=...,
   tools/wasm_link.py): a path under /iso is served from the ISO9660 tree below, anything else goes to the real calls.

   Reads go to an I/O worker (platform/web/index.html) that owns the File: the caller writes a request into the
   shared memory (IoReq), wakes the worker with a futex and sleeps until it has copied the bytes straight to the
   destination buffer (FileReaderSync). One request at a time (a lock). Plain ISO9660, 2048-byte sectors, names
   without ";1" (what tools/extract_iso.py extracts). Names compare without case, like the PSP's file systems. */
#define _GNU_SOURCE
#include <dirent.h>
#include <emscripten.h>
#include <emscripten/threading.h>
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/stat.h>
#include <unistd.h>

#define ROOT "/iso"
#define VFD_BASE 100000
#define NFD 64
#define MAXNODE 4096

typedef struct { int state; unsigned off_lo, off_hi, len, dst; int result; } IoReq;   /* word 0..5: the worker's layout */
static IoReq req __attribute__((aligned(16)));
static pthread_mutex_t io_lock = PTHREAD_MUTEX_INITIALIZER;
static int attached;

/* bytes [off, off+len) of the ISO into dst; returns the count read (0 on failure) */
static int iso_read(unsigned long long off, void *dst, int len)
{
    int n;

    if (!attached) {
        attached = 1;
        MAIN_THREAD_EM_ASM({ if (Module.webIoAttach) Module.webIoAttach($0); }, &req);
    }
    pthread_mutex_lock(&io_lock);
    req.off_lo = (unsigned)off;
    req.off_hi = (unsigned)(off >> 32);
    req.len = len;
    req.dst = (unsigned)dst;
    req.result = 0;
    __atomic_store_n(&req.state, 1, __ATOMIC_SEQ_CST);
    emscripten_futex_wake(&req.state, 1);
    while (__atomic_load_n(&req.state, __ATOMIC_SEQ_CST) != 2)
        emscripten_futex_wait(&req.state, 1, 1000.0);
    n = req.result;
    __atomic_store_n(&req.state, 0, __ATOMIC_SEQ_CST);
    pthread_mutex_unlock(&io_lock);
    return n;
}

/* ---- the ISO9660 tree, built once ---- */
typedef struct { char name[48]; unsigned lba, size; int dir, parent, first, count; } Node;
static Node nodes[MAXNODE];
static int nnodes, built;
static pthread_mutex_t tree_lock = PTHREAD_MUTEX_INITIALIZER;

static void read_dir(int idx)
{
    Node *d = &nodes[idx];
    unsigned char *buf = malloc(d->size ? d->size : 1);
    unsigned pos = 0;

    d->first = nnodes;
    d->count = 0;
    if (!buf || iso_read((unsigned long long)d->lba * 2048, buf, d->size) != (int)d->size) {
        free(buf);
        return;
    }
    while (pos < d->size) {
        unsigned len = buf[pos];
        unsigned char *r = buf + pos;
        int nl;
        Node *n;

        if (!len) {   /* records never straddle a sector: skip the padding */
            pos = (pos / 2048 + 1) * 2048;
            continue;
        }
        nl = r[32];
        if (nnodes < MAXNODE && !(nl == 1 && (r[33] == 0 || r[33] == 1))) {   /* not "." and ".." */
            char *semi;

            n = &nodes[nnodes];
            memset(n, 0, sizeof *n);
            memcpy(n->name, r + 33, nl < 47 ? nl : 47);
            semi = strchr(n->name, ';');
            if (semi)
                *semi = 0;
            n->lba = r[2] | r[3] << 8 | r[4] << 16 | (unsigned)r[5] << 24;
            n->size = r[10] | r[11] << 8 | r[12] << 16 | (unsigned)r[13] << 24;
            n->dir = (r[25] & 2) != 0;
            n->parent = idx;
            nnodes++;
            d->count++;
        }
        pos += len;
    }
    free(buf);
}

static void build(void)
{
    unsigned char pvd[2048];
    int i;

    pthread_mutex_lock(&tree_lock);
    if (!built) {
        built = 1;
        if (iso_read(16 * 2048, pvd, 2048) == 2048 && pvd[0] == 1 && !memcmp(pvd + 1, "CD001", 5)) {
            Node *r = &nodes[0];

            memset(r, 0, sizeof *r);
            r->dir = 1;
            r->parent = -1;
            r->lba = pvd[158] | pvd[159] << 8 | pvd[160] << 16 | (unsigned)pvd[161] << 24;
            r->size = pvd[166] | pvd[167] << 8 | pvd[168] << 16 | (unsigned)pvd[169] << 24;
            nnodes = 1;
            read_dir(0);
            for (i = 1; i < nnodes; i++)   /* breadth-first: children are appended as we go */
                if (nodes[i].dir)
                    read_dir(i);
            fprintf(stderr, "disc: %d entries\n", nnodes);
        } else {
            fprintf(stderr, "disc: no ISO9660 volume (is the ISO attached?)\n");
            nnodes = 1;
            nodes[0].dir = 1;
        }
    }
    pthread_mutex_unlock(&tree_lock);
}

/* path under /iso -> node index, or -1 */
static int find(const char *path)
{
    int cur = 0, i;
    char comp[64];

    if (strncmp(path, ROOT, 4) || (path[4] && path[4] != '/'))
        return -1;
    build();
    path += 4;
    while (*path) {
        const char *e;
        int n, hit = -1;

        while (*path == '/')
            path++;
        if (!*path)
            break;
        e = strchr(path, '/');
        n = e ? (int)(e - path) : (int)strlen(path);
        if (n >= (int)sizeof comp || !nodes[cur].dir)
            return -1;
        memcpy(comp, path, n);
        comp[n] = 0;
        for (i = 0; i < nodes[cur].count; i++)
            if (!strcasecmp(nodes[nodes[cur].first + i].name, comp)) {
                hit = nodes[cur].first + i;
                break;
            }
        if (hit < 0)
            return -1;
        cur = hit;
        path += n;
    }
    return cur;
}

static int is_iso(const char *path) { return path && !strncmp(path, ROOT, 4) && (!path[4] || path[4] == '/'); }

/* ---- virtual descriptors ---- */
static struct { int used; int node; long long pos; } vfd[NFD];
static pthread_mutex_t fd_lock = PTHREAD_MUTEX_INITIALIZER;

static int vslot(int fd) { return fd >= VFD_BASE && fd < VFD_BASE + NFD && vfd[fd - VFD_BASE].used ? fd - VFD_BASE : -1; }

int __real_open(const char *path, int flags, ...);
int __real_close(int fd);
ssize_t __real_read(int fd, void *buf, size_t n);
off_t __real_lseek(int fd, off_t off, int whence);
int __real_stat(const char *path, struct stat *st);
int __real_access(const char *path, int mode);
DIR *__real_opendir(const char *path);
struct dirent *__real_readdir(DIR *d);
int __real_closedir(DIR *d);

int __wrap_open(const char *path, int flags, ...)
{
    int node, i;
    unsigned mode = 0;

    if (flags & O_CREAT) {
        va_list ap;
        va_start(ap, flags);
        mode = va_arg(ap, unsigned);
        va_end(ap);
    }
    if (!is_iso(path))
        return __real_open(path, flags, mode);
    if ((flags & O_ACCMODE) != O_RDONLY) {
        errno = EROFS;
        return -1;
    }
    node = find(path);
    if (node < 0 || nodes[node].dir) {
        errno = node < 0 ? ENOENT : EISDIR;
        return -1;
    }
    pthread_mutex_lock(&fd_lock);
    for (i = 0; i < NFD && vfd[i].used; i++)
        ;
    if (i == NFD) {
        pthread_mutex_unlock(&fd_lock);
        errno = EMFILE;
        return -1;
    }
    vfd[i].used = 1;
    vfd[i].node = node;
    vfd[i].pos = 0;
    pthread_mutex_unlock(&fd_lock);
    return VFD_BASE + i;
}

int __wrap_close(int fd)
{
    int s = vslot(fd);

    if (s < 0)
        return __real_close(fd);
    vfd[s].used = 0;
    return 0;
}

ssize_t __wrap_read(int fd, void *buf, size_t n)
{
    int s = vslot(fd), got;
    long long left;

    if (s < 0)
        return __real_read(fd, buf, n);
    left = (long long)nodes[vfd[s].node].size - vfd[s].pos;
    if (left <= 0)
        return 0;
    if ((long long)n > left)
        n = (size_t)left;
    got = iso_read((unsigned long long)nodes[vfd[s].node].lba * 2048 + vfd[s].pos, buf, (int)n);
    vfd[s].pos += got;
    return got;
}

off_t __wrap_lseek(int fd, off_t off, int whence)
{
    int s = vslot(fd);
    long long p;

    if (s < 0)
        return __real_lseek(fd, off, whence);
    p = whence == SEEK_SET ? off : whence == SEEK_CUR ? vfd[s].pos + off : (long long)nodes[vfd[s].node].size + off;
    if (p < 0) {
        errno = EINVAL;
        return -1;
    }
    vfd[s].pos = p;
    return (off_t)p;
}

static void fill_stat(const Node *n, struct stat *st)
{
    memset(st, 0, sizeof *st);
    st->st_mode = n->dir ? S_IFDIR | 0555 : S_IFREG | 0444;
    st->st_size = n->dir ? 0 : n->size;
    st->st_nlink = 1;
    st->st_blksize = 2048;
    st->st_blocks = (n->size + 511) / 512;
}

int __wrap_stat(const char *path, struct stat *st)
{
    int node;

    if (!is_iso(path))
        return __real_stat(path, st);
    node = find(path);
    if (node < 0) {
        errno = ENOENT;
        return -1;
    }
    fill_stat(&nodes[node], st);
    return 0;
}

int __wrap_access(const char *path, int mode)
{
    if (!is_iso(path))
        return __real_access(path, mode);
    if (find(path) < 0) {
        errno = ENOENT;
        return -1;
    }
    if (mode & W_OK) {
        errno = EROFS;
        return -1;
    }
    return 0;
}

/* a virtual DIR is a pointer into this array */
static struct VDir { int used, node, next; struct dirent ent; } vdirs[16];

static int is_vdir(DIR *d) { return (struct VDir *)d >= vdirs && (struct VDir *)d < vdirs + 16; }

DIR *__wrap_opendir(const char *path)
{
    int node, i;

    if (!is_iso(path))
        return __real_opendir(path);
    node = find(path);
    if (node < 0 || !nodes[node].dir) {
        errno = node < 0 ? ENOENT : ENOTDIR;
        return 0;
    }
    pthread_mutex_lock(&fd_lock);
    for (i = 0; i < 16 && vdirs[i].used; i++)
        ;
    if (i == 16) {
        pthread_mutex_unlock(&fd_lock);
        errno = EMFILE;
        return 0;
    }
    vdirs[i].used = 1;
    vdirs[i].node = node;
    vdirs[i].next = 0;
    pthread_mutex_unlock(&fd_lock);
    return (DIR *)&vdirs[i];
}

struct dirent *__wrap_readdir(DIR *d)
{
    struct VDir *v = (struct VDir *)d;
    const Node *n;

    if (!is_vdir(d))
        return __real_readdir(d);
    if (v->next >= nodes[v->node].count)
        return 0;
    n = &nodes[nodes[v->node].first + v->next++];
    memset(&v->ent, 0, sizeof v->ent);
    v->ent.d_type = n->dir ? DT_DIR : DT_REG;
    snprintf(v->ent.d_name, sizeof v->ent.d_name, "%s", n->name);
    return &v->ent;
}

int __wrap_closedir(DIR *d)
{
    if (!is_vdir(d))
        return __real_closedir(d);
    ((struct VDir *)d)->used = 0;
    return 0;
}
