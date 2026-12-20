#ifndef HOST_VIDEO_DISPATCH_H
#define HOST_VIDEO_DISPATCH_H

/* Exactly one caller holds the scheduler CPU lock. Borrowed arguments stay
   valid until the synchronous job completes. Jobs must never take that lock. */
void host_video_call(void (*job)(void *), void *argument);
int host_video_loop(void (*start)(void));

#endif
