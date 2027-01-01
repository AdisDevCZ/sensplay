/* dial.h - the clock and the date between the dials of the driver display, for as long as nobody guides a route (dim_own in carplay_core.h) */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif
int dial_load(const wchar_t *path);                    /* hodiny.raw, made by obrazky/vyrob.py. 0: there is none, or no memory for it */
const unsigned char *dial_draw(int hour, int minute, int weekday, int day, int month, int with_date);      /* weekday: 0 is Sunday. The picture stays as it is until the call after the next two */
/* 0.7.0 */
enum { DIAL_TINTS = 4 };
void dial_look(int tint, int plain, int english);      /* the colour of the clock and the text, 0 to 3: white, ice, sand, sage; plain 1: black behind it instead of the hills; english 1: the date in English. For what is drawn next */
/* 0.7.2 */
enum { DIAL_INKS = 8, DIAL_FACES = 6, DIAL_WEIGHTS = 5, DIAL_SIZES = 3 };
int dial_face(const wchar_t *path, int id, int size, int colour);      /* the clock's digits out of qml/hodiny/<typeface>-<weight>.bin (obrazky/styl.py); path 0: those of hodiny.raw. 0: it cannot be used */
int dial_letters(const wchar_t *base);                 /* the app's folder: the letters for dial_song. 0: there are none */
const unsigned char *dial_song(const unsigned short *title, const unsigned short *artist, int plays);      /* the song instead of the clock. 0: it cannot be drawn */
#ifdef __cplusplus
}
#endif
