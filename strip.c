/* strip.c - the line with the song under the iPhone's map on the driver display: a note, the title and the artist, in the middle. The core puts it over each picture of the
 * map (dim_over in carplay_core.h); without a map there is no line. Drawn here dot by dot, with letters made by obrazky/pismena.py.
 *
 * The place was 448 x 34 at 96, 346 of the display's 640 x 480, the one Nordlys has its line at (mortymortmort, GPL 2), over the map. In this car (0.6.0, photos of 31 December 2026) it lay over the
 * upper half of Waze's strip with the time of arrival (about y 348 to 407), and higher up it lies over the car's arrow. The owner chose it under the map (31 December): while there is a line, the map is made
 * seven eighths as large by the core, 560 x 336 in rows 40 to 375 (dim_picture.under, 48 rows), and the line is in the rows that this leaves, 378 to 411, where the display is black. What can be
 * seen of the display ends at about row 415.
 * 0.7.2, from the car (0.7.0, 31 December evening): the smaller map had sharp edges beside the gauges and black between them. The owner: the map as large as without a line, cut at its top and its bottom.
 * The core now cuts 20 rows at each (UNDER 40), the map is in rows 40 to 383 in its whole width, and the line is in rows 384 to 417, its letters well above 415. The iPhone is told that its cards
 * belong into rows 16 to 367 of its 384 (SAFE_Y, SAFE_H in the core's map.c), so 4 rows of them can be lost at each end; on the photos Google Maps' card of the turn begins at about row 21.
 *
 * 0.7.0: how it looks is the picture that the owner chose (31 December, "design udělat jinak"): no plate and no time, a note, the title in white and the artist in grey behind it, all of it in the
 * middle. What does not fit loses the end of the artist first, then the artist, then the end of the title. Paused, it is dimmer. */
#include "song.h"
#include "letters.h"
#include "carplay_core.h"
#include "util.h"

enum { W = 448, H = 34, X = 96, Y = 384, UNDER = 40, PAD = 8, NOTE_STEP = 22, GAP = 12, LEAST = 48 };
enum { BLACK = 0xFF000000u, WHITE = 0xFFFFFF, GREY = 0xB2BCC7, NOTE = 0xC5CCD4, DIM = 0x7D8894, DIMMER = 0x5E6873 };      /* the colours of the page */

static letters bold, plain;
static u32 picture[3][W * H];                          /* three: one is named in dim_over, one more may still be read by the display's thread, and the third is free to be drawn into */
static dim_picture named[3];
static u8 cover[3][W * H];

int strip_start(const wchar_t *base)
{
  wchar_t path[340];
  wsprintfW(path, L"%sapp\\qml\\img\\pismena.bin", base);
  if (!letters_load(&bold, path, H)) return 0;
  wsprintfW(path, L"%sapp\\qml\\img\\pismena-4.bin", base);
  if (!letters_load(&plain, path, H) || plain.tall != bold.tall) plain = bold;
  return 1;
}
/* onto black: the dots are as dark as they are covered little */
static void paint(u32 *to, int x, const u8 *c, int wide, int tall, u32 colour)
{
  int top = (H - tall) / 2;
  if (x < 0 || x + wide > W) return;
  for (int j = 0; j < tall; j++) for (int i = 0; i < wide; i++) {
    u32 a = c[j * wide + i];
    if (a) to[(top + j) * W + x + i] = BLACK | ((colour >> 16 & 255) * a + 127) / 255 << 16 | ((colour >> 8 & 255) * a + 127) / 255 << 8 | ((colour & 255) * a + 127) / 255;
  }
}
void strip_show(const song_now *s, int on)
{
  static song_now shown;
  static int was;
  static const u16 note[2] = { NOTE_SIGN, 0 };
  int is = on && bold.count && s && s->is && (s->title[0] || s->artist[0]);
  if (!is) { if (was) { was = 0; dim_over = 0; dim_over_number++; } return; }
  if (was && s->plays == shown.plays && !memcmp(s->title, shown.title, sizeof shown.title) && !memcmp(s->artist, shown.artist, sizeof shown.artist)) return;
  shown = *s; was = 1;
  int slot = 0;
  { const dim_picture *a = dim_over, *b = dim_over_used; while (slot < 2 && (&named[slot] == a || &named[slot] == b)) slot++; }      /* what the display's thread can read now is one of those two, until another is named below */
  u32 *to = picture[slot];
  const u16 *first = s->title[0] ? s->title : s->artist, *second = s->title[0] ? s->artist : (const u16 *)L"";
  const letters *face = s->title[0] ? &bold : &plain;
  int room = W - 2 * PAD - NOTE_STEP, wide1 = letters_wide(face, first), wide2 = letters_wide(&plain, second);
  if (wide1 >= room) { wide1 = room; wide2 = 0; }
  else if (wide2 && wide1 + GAP + wide2 > room) { wide2 = room - wide1 - GAP; if (wide2 < LEAST) wide2 = 0; }
  int stride1 = wide1 > 0 ? wide1 : 1;
  letters_line(&bold, note, cover[0], NOTE_STEP);
  int used1 = letters_line(face, first, cover[1], stride1), used2 = wide2 ? letters_line(&plain, second, cover[2], wide2) : 0;
  int x = (W - (NOTE_STEP + used1 + (used2 ? GAP + used2 : 0))) / 2;
  for (int i = 0; i < W * H; i++) to[i] = BLACK;
  paint(to, x, cover[0], NOTE_STEP, bold.tall, s->plays ? NOTE : DIMMER);
  paint(to, x + NOTE_STEP, cover[1], stride1, face->tall, face == &plain ? (s->plays ? GREY : DIM) : s->plays ? WHITE : GREY);
  if (used2) paint(to, x + NOTE_STEP + used1 + GAP, cover[2], wide2, plain.tall, s->plays ? GREY : DIM);
  named[slot].dots = to; named[slot].x = X; named[slot].y = Y; named[slot].w = W; named[slot].h = H; named[slot].under = UNDER;
  dim_over = &named[slot];
  dim_over_number++;
}
