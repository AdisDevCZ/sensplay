/* boot.h - "Start s autem": the page's switch (boot.c, in the app) and the small program that the unit starts by itself (start/) both have this.
 *
 * The unit starts a program of an app about a minute after it was switched on, and also before it opens the app, if the app's manifest names it as
 * ServiceProcessName1. Ours names CarPlayV60Start.exe in a line that is a comment as shipped, so nothing runs before somebody wants it: the switch
 * changes the line's first letter in place, in the app's own ManifestFile.ini. No file of the car is touched.
 * That a unit takes such a line at its next start was seen in cars with an IHU 3.2 (SensusCarPlay 1.0.0 and 1.0.6 by klusekP, whose way this is). How it
 * is kept safe, and the code, are from Nordlys by mortymortmort (src/view/boot.c, src/start/, GPL 2: https://github.com/mortymortmort/Nordlys), changed
 * for this app. NOT seen in this car yet.
 *
 * A program that goes wrong there could take the unit down at each start, or keep the app from opening. So:
 *   - the first thing that program does is to put the line to sleep again. It comes back when the app was seen to open beside it.
 *   - after two starts in a row that did not go well the switch goes off by itself; after four, if it has worked before.
 *   - a file or folder on a USB stick whose name begins with CarPlayV60-off turns it off, too. */
#pragma once
#include <ihu/ihu.h>
#include "util.h"
#ifdef __cplusplus
extern "C" {
#endif
#define BOOT_ON    L"start"                            /* marks in data\\: it is wanted */
#define BOOT_WELL  L"start-ok"                         /* the app has opened beside that program once */
#define BOOT_TRY   L"start-try"                        /* as many bytes as starts since the last good one */
#define BOOT_EVENT L"CarPlayV60IsOpen"                 /* it is there as long as the app is */
#define BOOT_PROGRAM "CarPlayV60Start.exe"
#define BOOT_PROGRAM_W L"CarPlayV60Start.exe"
enum { BOOT_BAD_MOST = 2, BOOT_BAD_WELL = 4 };         /* WELL: of one that has worked in this car. A drive that ends within a minute and a half looks like a bad start, too */
enum { BOOT_NO_PROGRAM = -2, BOOT_NOT, BOOT_OFF, BOOT_IS_ON, BOOT_GAVE_UP, BOOT_ASKS };      /* boot_state. GAVE_UP: it has gone off by itself; NOT: the manifest cannot be changed; NO_PROGRAM: the small program does not load in this unit, or the unit
                                                                                         * lacks what it needs, so it was not turned on; ASKS: that is just being found out */

extern wchar_t g_base[260], g_data[300];               /* the app's folder, and its data folder, each with a \ at its end */
void log_line(int level, const char *f, ...);
#define BOOT_LOG(...) log_line(1, __VA_ARGS__)
#define BOOT_LOGE(...) log_line(0, __VA_ARGS__)

int boot_marked(const wchar_t *mark);                  /* 0: it is not there; else 1 + its bytes */
int boot_mark(const wchar_t *mark, int bytes);         /* 1: written. bytes 0: it goes */
int boot_line(int on);                                 /* 1: the manifest's line is as wanted */
int boot_set(int on);                                  /* the switch, with all marks. 1: done */

extern volatile int boot_state;                        /* for the page */
void boot_open(void);                                  /* the app's window is open */
void boot_turn(int on);                                /* a tap */
#ifdef __cplusplus
}
#endif
