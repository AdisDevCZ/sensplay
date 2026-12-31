/* dial.c - draws the clock and the date for the driver display out of pictures that are ready: a background, and how much each digit, day and month covers of it.
 *
 * It runs on the window's thread, once a minute. The core's thread shows it.
 *
 * 0.7.0: how it looks can be chosen (dial_look): the hills behind it or black, as the display's layer is not see-through, and one of four colours for the clock and the text. The clock can be
 * alone, without the date, and instead of the clock there can be the song that plays (dial_song), with letters of two sizes (letters.h). A colour needs the picture's other half too: besides how
 * bright each dot is (Y), what colour each four of them have (U and V). */
#include "dial.h"
#include "letters.h"
#include "carplay_core.h"
#include "util.h"

enum { W = 640, H = 384, PICTURE = W * H * 3 / 2, DIGIT = 0, COLON = 10, WEEKDAY = 11, DAY = 18, MONTH = 49, SIGNS = 61, MOST = 2 << 20 };
enum { MIDDLE = 320, CLOCK_Y = 102, DATE_Y = 209, ALONE = 26 /* rows lower, a clock without its date */, SEEN = 380 /* dots across that the driver sees, less a margin */ };
enum { NOTE_Y = 92, TITLE_Y = 160, ARTIST_Y = 208, TITLE_TALL = 52, LINE_WIDE = 480 };
typedef struct { u8 y, u, v; } ink;
static const u8 TINTS[DIAL_TINTS][3] = { { 255, 255, 255 }, { 0xA6, 0xCC, 0xF7 }, { 0xF0, 0xD3, 0xA0 }, { 0xB2, 0xDC, 0xC3 } };      /* white, ice, sand, sage: the proposal of 31 December */
static int tint, plain, english;      /* the part that the driver sees goes from 122 to 518, and from row 20 to 375 */
typedef struct { u32 at; u16 w, h, step, none; } sign;

static u8 *file, *drawn[3];                            /* three: the core may still read the last one or the one before it */
static letters large, small;

/* the colour as the pictures have it (BT.601, 16 to 235), `part` of 256 as bright */
static ink ink_of(const u8 *c, int part)
{
  int r = c[0] * part / 256, g = c[1] * part / 256, b = c[2] * part / 256;
  ink k = { (u8)(16 + (66 * r + 129 * g + 25 * b + 128) / 256), (u8)(128 + (-38 * r - 74 * g + 112 * b) / 256), (u8)(128 + (112 * r - 94 * g - 18 * b) / 256) };
  return k;
}
void dial_look(int tint_, int plain_, int english_) { tint = tint_ < 0 || tint_ >= DIAL_TINTS ? 0 : tint_; plain = plain_ != 0; english = english_ != 0; }
/* lays `c`, how much of each dot is covered, onto the picture at x, y in that colour. The colour of each four dots goes by how much of the four is covered */
static void cover(u8 *to, int x, int y, const u8 *c, int w, int h, int stride, ink k)
{
  if (x < 0 || y < 0 || x + w > W || y + h > H) return;
  for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) {
    u8 *o = to + (y + j) * W + x + i;
    int a = c[j * stride + i];
    if (a) *o = (u8)(*o + (k.y - *o) * a / 255);
  }
  u8 *uv = to + W * H;
  for (int j = y & ~1; j < y + h; j += 2) for (int i = x & ~1; i < x + w; i += 2) {
    int a = 0;
    for (int n = 0; n < 4; n++) { int jj = j + (n >> 1) - y, ii = i + (n & 1) - x; if (jj >= 0 && jj < h && ii >= 0 && ii < w) a += c[jj * stride + ii]; }
    if (!a) continue;
    u8 *o = uv + (j / 2) * W + i;
    o[0] = (u8)(o[0] + (k.u - o[0]) * a / 1020); o[1] = (u8)(o[1] + (k.v - o[1]) * a / 1020);
  }
}
static u8 *fresh(void)
{
  static int turn;
  u8 *to = drawn[turn = (turn + 1) % 3];
  if (plain) { memset(to, 16, W * H); memset(to + W * H, 128, W * H / 2); }
  else memcpy(to, file, PICTURE);
  return to;
}

int dial_load(const wchar_t *path)
{
  static int bad;                                      /* it is asked for each minute; once is enough for the log */
  if (file) return 1;
  if (bad) return 0;
  bad = 1;
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) { LOGE("[dial] no %S: error %u", path, GetLastError()); return 0; }
  DWORD n = GetFileSize(f, 0), got = 0;
  u8 *p = n > PICTURE + SIGNS * sizeof(sign) && n <= MOST ? ihu_alloc(n + 3 * PICTURE) : 0;
  int ok = p && ReadFile(f, p, n, &got, 0) && got == n;
  CloseHandle(f);
  const sign *s = (const sign *)(p + PICTURE);
  u32 room = n - PICTURE - SIGNS * (u32)sizeof(sign);
  for (int i = 0; ok && i < SIGNS; i++) ok = s[i].w && s[i].w < W && s[i].h && s[i].h < 128 && s[i].at < room && (u32)s[i].w * s[i].h <= room - s[i].at;
  if (!ok) { LOGE("[dial] %S cannot be used: %u bytes", path, n); if (p) ihu_free(p); return 0; }
  drawn[0] = p + n; drawn[1] = drawn[0] + PICTURE; drawn[2] = drawn[1] + PICTURE; file = p;
  return 1;
}

static void line(u8 *to, const int *which, int n, int y, ink k)
{
  const sign *s = (const sign *)(file + PICTURE);
  const u8 *all = (const u8 *)(s + SIGNS);
  int x = 0;
  for (int i = 0; i < n; i++) x += s[which[i]].step;
  x = MIDDLE - x / 2 - 2;                              /* each picture begins two dots before its sign */
  for (int i = 0; i < n; x += s[which[i++]].step) {
    const sign *g = s + which[i];
    cover(to, x, y, all + g->at, g->w, g->h, g->w, k);
  }
}

const u8 *dial_draw(int hour, int minute, int weekday, int day, int month, int with_date)
{
  if (!file || hour < 0 || hour > 23 || minute < 0 || minute > 59 || weekday < 0 || weekday > 6 || day < 1 || day > 31 || month < 1 || month > 12) return 0;
  u8 *to = fresh();
  int clock[5] = { hour / 10, hour % 10, COLON, minute / 10, minute % 10 }, date[3] = { WEEKDAY + weekday, DAY + day - 1, MONTH + month - 1 };
  line(to, clock, 5, CLOCK_Y + (with_date ? 0 : ALONE), ink_of(TINTS[tint], 256));
  if (with_date && english && small.count) {           /* the pictures of the days and months are Czech: in English the date is written with the letters that the song's artist has */
    static const char *const DAYS[7] = { "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday" };
    static const char *const MONTHS[12] = { "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December" };
    static u8 room[SEEN * TITLE_TALL];
    u16 text[40]; int n = 0;
    for (const char *c = DAYS[weekday]; *c; c++) text[n++] = (u16)*c;
    text[n++] = ' '; if (day >= 10) text[n++] = (u16)('0' + day / 10); text[n++] = (u16)('0' + day % 10); text[n++] = ' ';
    for (const char *c = MONTHS[month - 1]; *c; c++) text[n++] = (u16)*c;
    text[n] = 0;
    int w = letters_line(&small, text, room, SEEN);
    cover(to, MIDDLE - w / 2, DATE_Y - 4, room, w, small.tall, SEEN, ink_of(TINTS[tint], 204));
  }
  else if (with_date) line(to, date, 3, DATE_Y, ink_of(TINTS[tint], 204));
  return to;
}

/* ---- the song instead of the clock: a note, under it the title, under that the artist, each in the middle ---- */
int dial_letters(const wchar_t *base)
{
  wchar_t path[340];
  wsprintfW(path, L"%sapp\\qml\\img\\pismena-40.bin", base);
  if (!letters_load(&large, path, TITLE_TALL)) return 0;
  wsprintfW(path, L"%sapp\\qml\\img\\pismena-24.bin", base);
  if (!letters_load(&small, path, TITLE_TALL)) { large.count = 0; return 0; }
  return 1;
}
const u8 *dial_song(const unsigned short *title, const unsigned short *artist, int plays)
{
  static u8 room[LINE_WIDE * TITLE_TALL];
  static const u16 note[2] = { NOTE_SIGN, 0 };
  static const u8 GREY[3] = { 0xB2, 0xBC, 0xC7 };
  if (!file || !large.count || !(title[0] || artist[0])) return 0;
  u8 *to = fresh();
  int part = plays ? 256 : 150, w;
  w = letters_line(&large, note, room, 64); cover(to, MIDDLE - w / 2, NOTE_Y, room, w, large.tall, 64, ink_of(TINTS[tint], part));
  if (title[0]) { w = letters_line(&large, title, room, SEEN); cover(to, MIDDLE - w / 2, TITLE_Y, room, w, large.tall, SEEN, ink_of(TINTS[tint], part)); }
  if (artist[0]) { w = letters_line(&small, artist, room, SEEN); cover(to, MIDDLE - w / 2, title[0] ? ARTIST_Y : TITLE_Y + 8, room, w, small.tall, SEEN, ink_of(GREY, part)); }
  return to;
}
