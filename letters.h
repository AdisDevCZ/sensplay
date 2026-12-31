/* letters.h - text for the driver display, where the app draws dot by dot: the letters are pictures made by obrazky/pismena.py, one file for each size */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { NOTE_SIGN = 0xE000 };                           /* the note before a song's title, a sign of its own in each file */
typedef struct { const unsigned char *file; const void *all; int count, tall; } letters;

int letters_load(letters *to, const wchar_t *path, int tallest);      /* 0: it cannot be used, said in the log. tallest: more rows than that are not taken */
int letters_wide(const letters *f, const unsigned short *text);      /* with what the first letter has before its place and the last one behind its step */
/* how much each dot of the text covers, 0 to 255, into `wide` x f->tall bytes, which are cleared first. What does not fit ends in three dots. Gives the width that was used */
int letters_line(const letters *f, const unsigned short *text, unsigned char *to, int wide);
#ifdef __cplusplus
}
#endif
