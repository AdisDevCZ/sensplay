/* letters.c - reads a file of letters and lays a line of text out of it. See letters.h */
#include "letters.h"
#include "carplay_core.h"
#include "util.h"

enum { MOST = 1 << 20 };
typedef struct { u16 code; u8 wide, over; u32 at; } letter;      /* wide: the step to the next letter. over: how many dots its picture begins before its place (the upper four bits)
                                                                  * and ends behind the step (the lower four), as the caron of a d' reaches over the next letter. 0.7.0 */
#define BEFORE(l) ((l)->over >> 4)
#define BEHIND(l) ((l)->over & 15)
#define ACROSS(l) (BEFORE(l) + (l)->wide + BEHIND(l))

int letters_load(letters *to, const wchar_t *path, int tallest)
{
  DWORD got = 0;
  memset(to, 0, sizeof *to);
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) { LOG("[song] no letters: %S", path); return 0; }
  DWORD n = GetFileSize(f, 0);
  u8 *room = n > 16 && n <= MOST ? ihu_alloc(n) : 0;
  int ok = room && ReadFile(f, room, n, &got, 0) && got == n && !memcmp(room, "PSM1", 4), tall = 0, count = 0;
  CloseHandle(f);
  if (ok) {
    tall = room[4] | room[5] << 8; count = room[6] | room[7] << 8;
    ok = tall > 0 && tall <= tallest && count > 0 && 8 + 8u * (u32)count <= got;
    const letter *l = (const letter *)(room + 8);
    for (int i = 0; ok && i < count; i++) ok = l[i].wide && l[i].at <= got && (u32)ACROSS(l + i) * (u32)tall <= got - l[i].at && (!i || l[i].code > l[i - 1].code);
  }
  if (!ok) { LOGE("[song] the letters cannot be read: %S, %u bytes", path, (unsigned)n); if (room) ihu_free(room); return 0; }
  to->file = room; to->all = room + 8; to->count = count; to->tall = tall;
  return 1;
}
static const letter *letter_of(const letters *f, u16 code)
{
  const letter *all = f->all;
  int a = 0, b = f->count - 1;
  if (code == 0xA0) code = ' ';
  while (a <= b) { int m = (a + b) / 2; if (all[m].code == code) return all + m; if (all[m].code < code) a = m + 1; else b = m - 1; }
  return 0;
}
int letters_wide(const letters *f, const u16 *t)
{
  int n = 0;
  const letter *last = 0;
  for (; f->count && *t; t++) { const letter *l = letter_of(f, *t); if (!l) continue; if (!last) n = BEFORE(l); n += l->wide; last = l; }
  return last ? n + BEHIND(last) : 0;
}
int letters_line(const letters *f, const u16 *t, u8 *to, int wide)
{
  int x = 0, first = 1, used = 0;
  if (wide < 1 || !f->count) return 0;
  memset(to, 0, (size_t)wide * (size_t)f->tall);
  const letter *dots = letter_of(f, 0x2026);
  int fits = letters_wide(f, t) <= wide;
  for (; *t; t++) {
    const letter *l = letter_of(f, *t);
    if (!l) continue;
    int last = !fits && dots && x + l->wide + dots->wide > wide;      /* this one does not fit any more with the dots behind it */
    if (last) l = dots;
    if (first) { x = BEFORE(l); first = 0; }             /* so that nothing of the first one is left of the line */
    if (x + l->wide > wide) break;
    const u8 *d = f->file + l->at;
    int across = ACROSS(l), from = x - BEFORE(l);         /* pictures lie over each other: the larger cover counts. What reaches past the line's end is left out */
    for (int j = 0; j < f->tall; j++) for (int i = 0; i < across; i++) {
      int at = from + i;
      if (at < 0 || at >= wide) continue;
      u8 *o = to + j * wide + at, c = d[j * across + i];
      if (c > *o) *o = c;
    }
    x += l->wide;
    used = x + BEHIND(l) < wide ? x + BEHIND(l) : wide;
    if (last) break;
  }
  return used;
}
