/* Port side of the game's newlib on wasm32 (the counterpart of platform/pc/libc.c). The game defines malloc/free/...
   itself; the allocator under it is emscripten's dlmalloc, kept reachable as emscripten_builtin_*; the __libc_*
   names are what platform/pc (kernel.c, texmod.c, module.c) calls on glibc. */
#include <stddef.h>

void *emscripten_builtin_malloc(size_t n);
void emscripten_builtin_free(void *p);
void *emscripten_builtin_realloc(void *p, size_t n);
void *emscripten_builtin_memalign(size_t align, size_t n);

void *__libc_malloc(size_t n) { return emscripten_builtin_malloc(n); }
void __libc_free(void *p) { emscripten_builtin_free(p); }
void *__libc_realloc(void *p, size_t n) { return emscripten_builtin_realloc(p, n); }
void *__libc_memalign(size_t align, size_t n) { return emscripten_builtin_memalign(align, n); }

void *platform_malloc(size_t n) { return emscripten_builtin_malloc(n); }
void platform_free(void *p) { emscripten_builtin_free(p); }
void *platform_realloc(void *p, size_t n) { return emscripten_builtin_realloc(p, n); }
void *platform_memalign(size_t align, size_t n) { return emscripten_builtin_memalign(align, n); }

void libc_init(void) {}
void libc_fini(void) {}
char *libc_thread_reent(void) { return 0; }
