/* service.h - what CarPlayV60Start.exe does, once a second. Nothing of Qt is here */
#pragma once
#ifdef __cplusplus
extern "C" {
#endif
int service_begin(void);                               /* at once. 0: there is nothing to do in this run */
void service_look(void);                               /* about once a second */
int service_ends(void);                                /* 1: an update of the app waits, and this program has to make room */
int open_app(const wchar_t *id);                       /* open.c: 1 the unit was asked; it does not wait for the answer */
int open_busy(void);                                   /* an earlier request has not come back */
int open_ready(void);                                  /* 1: the unit's libraries are there, with all that is needed. Asks nothing of the unit */
enum { CAMERA_UNKNOWN = -1, CAMERA_NEVER = -2 };
int camera_or_call(void);                              /* camera.c: 1 the reversing camera or a call has the screen; 0 no; UNKNOWN: that cannot be told now; NEVER: nor later */
#ifdef __cplusplus
}
#endif
