#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#define GL_GLEXT_PROTOTYPES
#include <SDL3/SDL_opengl.h>
#undef NDEBUG
#include <assert.h>
#include <string.h>

int host_gfx_init(void);
void host_gfx_release(void);
void host_gfx_bind(void);
void host_present(void);
unsigned int host_buttons(void);
int host_text_start(const char *, int);
int host_text_poll(char *, int);
unsigned int host_pad_polls;
int ge_rs = 1;

void host_text_bitmap(const char *line, unsigned char *pixels, int width, int height)
{
    (void)line;
    memset(pixels, 0, width * height * 4);
}

int main(int argc, char **argv)
{
    GLuint fb, color;
    char name[64];
    SDL_Event event = {0};
    SDL_WindowID id;
    (void)argc;
    (void)argv;
    assert(host_gfx_init());
    assert(glGetString(GL_VERSION));
    id = SDL_GetWindowID(SDL_GL_GetCurrentWindow());
    assert(id);
    host_gfx_release();
    assert(SDL_GL_GetCurrentContext());
    host_gfx_bind();
    assert(SDL_GL_GetCurrentContext());
    assert(host_text_start("A", 3));
    host_buttons();
    event.type = SDL_EVENT_TEXT_INPUT;
    event.text.windowID = id;
    event.text.text = "BCDE";
    assert(SDL_PushEvent(&event));
    event.type = SDL_EVENT_KEY_DOWN;
    event.key.windowID = id;
    event.key.repeat = false;
    event.key.key = SDLK_RETURN;
    assert(SDL_PushEvent(&event));
    assert(!host_buttons());
    assert(host_text_poll(name, sizeof name) == 1);
    assert(strcmp(name, "ABC") == 0);
    glGenFramebuffers(1, &fb);
    glBindFramebuffer(GL_FRAMEBUFFER, fb);
    glGenTextures(1, &color);
    glBindTexture(GL_TEXTURE_2D, color);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 480, 272, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, color, 0);
    assert(glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE);
    glClearColor(0, 0, 1, 1);
    glClear(GL_COLOR_BUFFER_BIT);
    host_present();
    assert(glGetError() == GL_NO_ERROR);
    glDeleteFramebuffers(1, &fb);
    glDeleteTextures(1, &color);
    host_gfx_release();
    return 0;
}
