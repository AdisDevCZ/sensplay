/* song.h - which song CarPlay plays (song.c), and the line with it under the map on the driver display (strip.c). Read only. */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { SONG_ROOM = 64 };
enum { SONG_NOT_FOUND = -2, SONG_OTHER, SONG_OFF, SONG_WAITS, SONG_LOOKS, SONG_READS };      /* NOT_FOUND: looked for a long time while an iPhone was there; OTHER: another program than the one that was looked at; WAITS: for an iPhone;
                                                                                               * LOOKS: for the place, which takes a song that plays; READS: the place is known */
typedef struct {
  int state;                                           /* SONG_... */
  int is, plays;                                       /* there is a song; the iPhone plays */
  int seconds;                                         /* of it so far, counted here. -1: not known, as its beginning was not seen or it was wound */
  unsigned short title[SONG_ROOM], artist[SONG_ROOM];
} song_now;

void song_start(const wchar_t *data);                  /* once: the app's data folder, with a \ at its end. Nothing is read before song_want(1) */
void song_want(int on);                                /* the switch. Remembered by the caller */
int song_get(song_now *to);                            /* the window's thread: 1 if it is another than at the last call */

enum { DUMP_NONE, DUMP_READS, DUMP_WRITES, DUMP_DONE, DUMP_NO_STICK, DUMP_NOT_TAKEN, DUMP_NO_PROGRAM,
       DUMP_KEPT, DUMP_KEPT_NO_STICK, DUMP_KEPT_NOT_TAKEN, DUMP_NO_ROOM, DUMP_COPIES };      /* 0.8.3, from DUMP_KEPT on: the copy waits in the unit for a stick */
extern volatile int song_dump_said;
void song_dump(void);                                  /* a copy of the unit's CarPlay program as it is in memory, to a USB stick, for looking at it at a desk. Only on a tap */

/* strip.c: the window's thread */
int strip_start(const wchar_t *base);                  /* the app's folder: reads the letters. 0: there are none, and so no line */
void strip_show(const song_now *s, int on);            /* draws it anew if it would look another way; on 0 or no song: none */
#ifdef __cplusplus
}
#endif
