/* song.c - which song CarPlay plays. Read only: nothing is written into the unit, and nothing is asked of the iPhone.
 *
 * The car's own CarPlay program, DiPO.exe, gets the title and the artist from the iPhone for the car's own media page and keeps the last five. That this is so, where
 * it is in the DiPO.exe of an IHU 3.0 (a pointer at C9280 leads to a manager; that to a store with five entries), what is in a manager and in an entry, and that a text
 * begins in one of a few ways which only a readable title settles, was found by mortymortmort (Nordlys, src/view/song.c, GPL 2: https://github.com/mortymortmort/Nordlys).
 * The code here is written anew for this app.
 *
 * NOT KNOWN for an IHU 3.2 (DiPO.exe 4971FD1F): where that pointer is. Nobody has published it, and this was written without that program at hand. What is known:
 * the eight places that the core uses lie 723C higher in a 3.2 than in a 3.0, each of them. So the pointer is looked for at C9280 + 723C = D04BC first, and then in
 * the words around it. A place counts only if
 *   - it leads to something that has the shape of a manager and a store, with all five entries,
 *   - the entry that counts is a song whose title can be read as text, the same way twice,
 *   - it is the only such place, twice in a row,
 *   - and the program's code uses that address.
 * Otherwise nothing is shown. All reading goes through Windows (ReadProcessMemory), which answers "no" for memory that is not there: a wrong address is an error here,
 * not a crash. What a song is called is never written into the log. */
#include "song.h"
#include "carplay_core.h"
#include "util.h"

/* 0.6.1: in the car (0.6.0, 31 December 2026) the place was not at C9280 + 723C = D04BC but at D0574, found by the search below after some 90 seconds, most of them until a song with a name was
 * there ("the place is d0574 (expected d04bc), names begin in way 3 of 8, the code uses it 1 times"). So that is where it is looked for first now. All that is asked of a place is asked of this one too */
enum { KNOWN_SUM = 0x4971FD1F, GUESS = 0xD0574 };
enum { WINDOW = 0xD0300, WINDOW_WORDS = 0x500 / 4 };  /* D0300 to D0800: the places that the core knows are at D038C to D03ED */
enum { CODE = 0x1E000, CODE_BYTES = 0x1A000 };         /* as in the core: the part of the program whose checksum is known */
enum { STORE = 0, WHICH = 3, PLAYS = 8, FROM_PHONE = 0x2F, MANAGER_WORDS = 12 };      /* in a manager, in words; FROM_PHONE: a byte, the car's sound is CarPlay's */
enum { ENTRIES = 44, EACH = 48, ENTRIES_MOST = 5, KIND = 1, TITLE_AT = 3, ARTIST_AT = 5, IS_MUSIC = 1, KIND_MOST = 16 };      /* in the store; in an entry, in words */
enum { FAR = 5, AFTER_POINTER = 3, WAYS_ALL = FAR + AFTER_POINTER, NOT_YET = -1, LEAST = 2 };      /* a text begins 0, 4, ... 16 bytes behind its place, or where one of the first three words there leads to */
enum { LOOK_MS = 250, FIND_MS = 2000, RARE_MS = 60000, SURE = 2, KEPT_MS = 8000, LATE_MS = 3250, LONG_MS = 300000, LINES_MOST = 24 };      /* LATE_MS: so long after a song begins its name is there (Nordlys, in a car with an IHU 3.0) */

static wchar_t folder[300];
static volatile int wanted;
static u32 info;                                       /* the place, once it is sure */
static int way = NOT_YET;
static volatile unsigned turn;                         /* odd while `out` is written */
static song_now out;
static unsigned taken = ~0u;

static int is_pointer(u32 v) { return v >= 0x10000 && v < 0x80000000u && !(v & 3); }

/* ---- texts ---- */
static int text_by(int how, u32 at, u16 *to)           /* how long it is; -1: none */
{
  u16 t[SONG_ROOM];
  int n = 0;
  if (!is_pointer(at)) return -1;
  if (how < FAR) at += 4u * (u32)how; else if (!carplay_peek(at + 4u * (u32)(how - FAR), &at, 4) || !is_pointer(at & ~3u)) return -1;
  if (at & 1) return -1;
  for (int done = 0; done < SONG_ROOM; done += 16) {  /* in pieces: it may end near the end of what can be read */
    if (!carplay_peek(at + 2u * (u32)done, t + done, 32)) { if (!done) return -1; t[done] = 0; break; }
    int k = done;
    while (k < done + 16 && t[k]) k++;
    if (k < done + 16) break;
  }
  t[SONG_ROOM - 1] = 0;
  for (; t[n]; n++) {
    u16 c = t[n];
    if (c < 32 || (c >= 0x7F && c < 0xA0) || (c >= 0xE000 && c < 0xF900) || c >= 0xFFF0) return -1;
    if (c >= 0xD800 && c < 0xDC00) { if (t[n + 1] < 0xDC00 || t[n + 1] >= 0xE000) return -1; n++; }      /* a pair, as of a small picture in a name, has to be whole */
    else if (c >= 0xDC00 && c < 0xE000) return -1;
  }
  memcpy(to, t, 2u * (u32)(n + 1));
  return n;
}
static int is_letter(u16 c)                            /* of the writings that names of songs are in. Other numbers are far more often something else read as a text */
{
  return (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= 0xC0 && c < 0x250 && c != 0xD7 && c != 0xF7) || (c >= 0x370 && c < 0x530) ||
         (c >= 0x5D0 && c < 0x6D4) || (c >= 0x900 && c < 0x980) || (c >= 0xE01 && c < 0xE5C) || (c >= 0x1E00 && c < 0x2000) || (c >= 0x3041 && c < 0x3100) || (c >= 0x4E00 && c < 0xA000) ||
         (c >= 0xAC00 && c < 0xD7A4) || (c >= 0xFF10 && c < 0xFFA0);
}
static int reads_like_one(const u16 *t, int n, int strictly)      /* letters or digits, not signs alone; and not an address: two of them read as a text are an address if memory is there */
{
  int good = 0;
  u32 as_address = n >= 1 ? (u32)t[0] | (u32)t[1] << 16 : 0, there;
  for (int i = 0; i < n; i++) good += is_letter(t[i]);
  if (n < LEAST || good * 2 < n) return 0;
  if (!strictly && n > LEAST) return 1;                /* "The Beatles", "Dido", "Hello": their first two letters are an address as well, and memory may be there */
  return !(is_pointer(as_address) && carplay_peek(as_address, &there, 4));
}
static int best_way(u32 title, u32 artist)             /* by which both read best; NOT_YET: by none */
{
  int best = NOT_YET, longest = 0;
  u16 t[SONG_ROOM];
  for (int strictly = 1; strictly >= 0 && best == NOT_YET; strictly--) for (int i = 0; i < WAYS_ALL; i++) {      /* only when none fits strictly: also those that begin like an address */
    int a = text_by(i, title, t), b;
    if (a < LEAST || !reads_like_one(t, a, strictly)) continue;
    b = text_by(i, artist, t);
    if (b < 0 || (b > 0 && !reads_like_one(t, b, strictly))) continue;      /* a song may have no artist; if it has one, he reads as well */
    if (a + b > longest) { longest = a + b; best = i; }
  }
  return best;
}

/* ---- the shape ---- */
typedef struct { u32 title, artist; int plays, wound, music; } entry_now;
static int shape(u32 manager, entry_now *e, int closely)      /* 1: that is a manager with its store; closely: all five entries are looked at */
{
  u32 m[MANAGER_WORDS], five[ENTRIES_MOST * EACH / 4];
  memset(e, 0, sizeof *e);
  if (!is_pointer(manager) || !carplay_peek(manager, m, sizeof m)) return 0;
  u32 store = m[STORE], which = m[WHICH], state = m[PLAYS], from_phone = ((const u8 *)m)[FROM_PHONE];
  if (!is_pointer(store) || which >= ENTRIES_MOST || state > 4 || from_phone > 1) return 0;
  if (!carplay_peek(store + ENTRIES, five, sizeof five)) return 0;
  if (closely) for (int i = 0; i < ENTRIES_MOST; i++) {
    const u32 *one = five + i * (EACH / 4);
    if (one[KIND] > KIND_MOST) return 0;
    if (one[KIND] == IS_MUSIC && !is_pointer(one[TITLE_AT])) return 0;
  }
  const u32 *now = five + which * (EACH / 4);
  e->plays = state == 1 || state == 3 || state == 4;   /* 0 stopped, 1 plays, 2 paused, 3 and 4 it is wound */
  e->wound = state == 3 || state == 4;
  e->music = now[KIND] == IS_MUSIC && (from_phone || e->plays);
  e->title = now[TITLE_AT]; e->artist = now[ARTIST_AT];
  return 1;
}

/* ---- finding the place ---- */
static int used_by_code(u32 place)                     /* how often the program's code has that address */
{
  static u32 part[1024];
  int n = 0;
  for (u32 at = CODE; at < CODE + CODE_BYTES; at += sizeof part) {
    if (!carplay_peek(at, part, sizeof part)) return 0;
    for (u32 i = 0; i < 1024; i++) n += part[i] == place;
  }
  return n;
}
static void remember(u32 place)
{
  wchar_t path[340];
  u32 note[2] = { KNOWN_SUM, place };
  DWORD put = 0;
  wsprintfW(path, L"%ssong-at", folder);
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return;
  WriteFile(f, note, sizeof note, &put, 0);
  CloseHandle(f);
}
static u32 remembered(void)
{
  wchar_t path[340];
  u32 note[2] = { 0, 0 };
  DWORD got = 0;
  wsprintfW(path, L"%ssong-at", folder);
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = ReadFile(f, note, sizeof note, &got, 0) && got == sizeof note && note[0] == KNOWN_SUM && note[1] >= WINDOW && note[1] < WINDOW + 4 * WINDOW_WORDS && !(note[1] & 3);
  CloseHandle(f);
  return ok ? note[1] : 0;
}
static int find(void)                                  /* one look at all places. 1: found */
{
  static u32 window[WINDOW_WORDS];
  static u32 last_place;
  static int last_way = NOT_YET, times, lines;
  entry_now e;
  u32 place = 0;
  int shapes = 0, fits = 0, by = NOT_YET;
  if (!carplay_peek(WINDOW, window, sizeof window)) { if (lines++ < LINES_MOST) LOG("[song] the program's own notes cannot be read"); return 0; }
  for (int k = -1; k < WINDOW_WORDS; k++) {             /* the expected one first */
    u32 at = k < 0 ? GUESS : WINDOW + 4u * (u32)k;
    if (k >= 0 && at == GUESS) continue;
    u32 v = window[(at - WINDOW) / 4];
    if (!is_pointer(v) || !shape(v, &e, 1)) continue;
    shapes++;
    int w = e.music ? best_way(e.title, e.artist) : NOT_YET;
    if (w == NOT_YET) continue;
    if (!fits++) { place = at; by = w; }
  }
  if (fits == 1 && place == last_place && by == last_way) times++; else times = fits == 1;
  last_place = fits == 1 ? place : 0; last_way = by;
  if (lines < LINES_MOST && (fits || !(lines % 4))) LOG("[song] looked: the expected place %x holds %x; %d places have the shape, %d of them a song with a name", GUESS, window[(GUESS - WINDOW) / 4], shapes, fits);
  lines++;
  if (times < SURE) return 0;
  int used = used_by_code(place);
  LOG("[song] the place is %x (expected %x), names begin in way %d of %d, the code uses it %d times", place, GUESS, by, WAYS_ALL, used);
  if (!used) { LOGE("[song] the code does not use that place: it is not taken"); times = 0; return 0; }
  info = place; way = by;
  remember(place);
  return 1;
}

/* ---- reading ---- */
static int name_at(u32 at, u16 *to)
{
  int n = way == NOT_YET ? -1 : text_by(way, at, to);
  if (n >= 0) return n;                                /* also an empty one: a song without an artist has no other */
  for (int i = 0; i < WAYS_ALL; i++) { int k; if (i != way && (k = text_by(i, at, to)) >= LEAST && reads_like_one(to, k, 0)) return k; }
  to[0] = 0;
  return n;
}
typedef struct { u16 title[SONG_ROOM], artist[SONG_ROOM]; } names;
static int read_song(names *s, entry_now *e)           /* 1: there is one; 0: none now; -1: the place does not lead to a manager any more */
{
  u32 manager = 0;
  if (!carplay_peek(info, &manager, 4)) return -1;
  if (!manager) { memset(e, 0, sizeof *e); return 0; } /* before the first iPhone */
  if (!shape(manager, e, 0)) return -1;
  if (!e->music) return 0;
  if (way == NOT_YET && (way = best_way(e->title, e->artist)) == NOT_YET) return 0;
  memset(s, 0, sizeof *s);
  name_at(e->title, s->title); name_at(e->artist, s->artist);
  return s->title[0] || s->artist[0];
}
static void tell(int state, const names *s, int plays, int seconds)
{
  song_now n;
  memset(&n, 0, sizeof n);
  n.state = state; n.is = s != 0; n.plays = plays; n.seconds = s ? seconds : -1;
  if (s) { memcpy(n.title, s->title, sizeof n.title); memcpy(n.artist, s->artist, sizeof n.artist); }
  if (!memcmp(&n, &out, sizeof n)) return;
  __atomic_add_fetch(&turn, 1, __ATOMIC_SEQ_CST);
  out = n;
  __atomic_add_fetch(&turn, 1, __ATOMIC_SEQ_CST);
}
int song_get(song_now *to)
{
  unsigned t;
  for (int i = 0; i < 100; i++) {
    t = __atomic_load_n(&turn, __ATOMIC_SEQ_CST);
    if (t & 1) continue;
    if (t == taken) return 0;                          /* nothing new: what the caller has stays */
    *to = out;
    if (t == __atomic_load_n(&turn, __ATOMIC_SEQ_CST)) { int is_new = t != taken; taken = t; return is_new; }
  }
  return 0;
}

/* The place is read while DiPO.exe may be writing it. So another song counts once it was read twice the same. DiPO.exe also empties a song's place in the middle of it (Nordlys saw the line go after
 * some minutes in a car): the last one stays while the iPhone plays, and for a while if it does not. */
static void dump_beat(void);
static void beat(unsigned now, int phone)              /* on the core's thread */
{
  static unsigned looked, found_at, lost_at, phone_since;
  static int kept, held, said_state = 99, bad, known;
  static u32 played;
  static names shown, seen;
  names s;
  entry_now e;
  dump_beat();
  if (phone < 0) {                                     /* DiPO.exe has ended: what was read of it is not shown any longer */
    if (kept) LOG("[song] DiPO.exe has ended: no song is shown");
    kept = held = known = 0; phone_since = 0; said_state = 99;
    tell(!wanted ? SONG_OFF : carplay_sum != KNOWN_SUM ? SONG_OTHER : SONG_WAITS, 0, 0, -1);
    return;
  }
  if (now - looked < LOOK_MS) return;
  u32 passed = now - looked > 1000 ? 1000 : now - looked;
  looked = now;
  if (!wanted && said_state == SONG_OFF && out.state == SONG_OFF && !out.is) { phone_since = 0; return; }      /* switched off, and said so: nothing to do, 4 times a second. The long look for the place counts from the switch */
  memset(&e, 0, sizeof e);
  int state = !wanted ? SONG_OFF : carplay_sum != KNOWN_SUM ? SONG_OTHER : !phone ? SONG_WAITS : info ? SONG_READS : SONG_LOOKS;
  if (!phone) phone_since = 0; else if (!phone_since) phone_since = now | 1;
  if (state == SONG_LOOKS) {
    int long_ago = now - phone_since > LONG_MS;         /* not found for so long: looked for only once a minute from then on, as a song may still come */
    if (now - found_at >= (long_ago ? RARE_MS : FIND_MS)) { found_at = now; if (find()) state = SONG_READS; }
    if (state == SONG_LOOKS && long_ago) state = SONG_NOT_FOUND;
  }
  if (state != said_state) { LOG("[song] state %d", state); said_state = state; }
  if (state != SONG_READS) { kept = held = known = 0; tell(state, 0, 0, -1); return; }
  int is = read_song(&s, &e);
  if (is < 0) {                                        /* it was right once and is not any more: looked for anew */
    if (++bad >= 8) { LOGE("[song] the place %x does not lead to a song's manager any more: looked for anew", info); info = 0; way = NOT_YET; bad = 0; }
    is = 0;
  } else bad = 0;
  if (is) {
    int same = kept && !memcmp(&s, &shown, sizeof s);
    if (!same && memcmp(&s, &seen, sizeof s)) { seen = s; is = kept; if (kept) s = shown; }      /* seen once: what was there stays */
    else if (!same) {                                  /* twice: it is that one */
      known = kept; played = LATE_MS;                  /* its beginning was seen only if another one was there until now */
      shown = s; kept = 1;
      LOG("[song] another one%s", known ? "" : ", already begun");
    }
    held = 0;
  } else if (kept) {
    if (!held || e.plays) lost_at = now;
    if (!held) { held = 1; LOG("[song] its place is empty, and the iPhone %s: the last one stays", e.plays ? "plays" : "does not play"); }
    if (now - lost_at < KEPT_MS) { s = shown; is = 1; } else { kept = 0; LOG("[song] there is none now"); }
  }
  if (is && e.wound) known = 0;
  if (is && known && e.plays) played += passed;
  tell(state, is ? &s : 0, e.plays, is && known ? (int)(played / 1000) : -1);
}

void song_start(const wchar_t *data)
{
  int i = 0;
  for (; data[i] && i < 299; i++) folder[i] = data[i];
  folder[i] = 0;
  info = remembered();
  if (info) LOG("[song] the place was found before: %x", info);
  carplay_beat = beat;
}
void song_want(int on) { wanted = on != 0; LOG("[song] %s", on ? "wanted" : "not wanted"); }

/* ---- a copy of DiPO.exe as it lies in memory, for looking at it at a desk: 10000 to 190000, where it cannot be read zeros. Read on the core's thread, a piece at each look; written by a thread
 * of its own, as a stick may be slow. Beside it a text with what the places around the expected one hold: numbers only. What a song is called is not in the program itself but elsewhere in memory,
 * which is not copied. ---- */
enum { DUMP_FROM = 0x10000, DUMP_BYTES = 0x180000, DUMP_EACH = 0x20000, PAGE = 4096 };
volatile int song_dump_said;
static u8 *copy;
static u32 copied, readable;
static char about[6000];
static int about_n;

static void say(const char *f, ...)
{
  va_list ap;
  va_start(ap, f);
  if (about_n < (int)sizeof about - 200) { about_n += fmt_v(about + about_n, (int)sizeof about - about_n - 2, f, ap); about[about_n++] = '\r'; about[about_n++] = '\n'; }
  va_end(ap);
}
static int to_file(const wchar_t *path, const void *from, u32 n)
{
  DWORD put = 0;
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = 1;
  for (u32 at = 0; ok && at < n; at += put) { u32 k = n - at < 65536 ? n - at : 65536; ok = WriteFile(f, (const u8 *)from + at, k, &put, 0) && put == k; }
  FlushFileBuffers(f);
  CloseHandle(f);
  if (!ok) DeleteFileW(path);
  return ok;
}
static DWORD dump_thread(void *unused)
{
  WIN32_FIND_DATAW r;
  wchar_t path[340];
  int said = DUMP_NO_STICK;
  (void)unused;
  HANDLE h = FindFirstFileW(L"\\UH*", &r);
  if (h != INVALID_HANDLE_VALUE) {
    do if (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) {
      wsprintfW(path, L"\\%s\\CarPlayV60-zaznam", r.cFileName);
      CreateDirectoryW(path, 0);
      wsprintfW(path, L"\\%s\\CarPlayV60-zaznam\\dipo-%08x.bin", r.cFileName, carplay_sum);
      int ok = to_file(path, copy, DUMP_BYTES);
      wsprintfW(path, L"\\%s\\CarPlayV60-zaznam\\dipo-%08x.txt", r.cFileName, carplay_sum);
      ok = ok && to_file(path, about, (u32)about_n);
      if (ok) said = DUMP_DONE; else if (said != DUMP_DONE) said = DUMP_NOT_TAKEN;
    } while (FindNextFileW(h, &r));
    FindClose(h);
  }
  LOG("[song] the copy of the program: %s", said == DUMP_DONE ? "saved" : said == DUMP_NO_STICK ? "no stick was found" : "the stick does not take it");
  ihu_free(copy); copy = 0;
  song_dump_said = said;
  return 0;
}
static void describe(void)                             /* numbers only */
{
  u32 w[WINDOW_WORDS], m[MANAGER_WORDS], five[ENTRIES_MOST * EACH / 4 + ENTRIES / 4];
  about_n = 0;
  say("CarPlay V60 " APP_VERSION ": DiPO.exe %08x, %u of %u bytes from %x could be read. The place that was found: %x, way %d", carplay_sum, readable, (u32)DUMP_BYTES, (u32)DUMP_FROM, info, way);
  if (!carplay_peek(WINDOW, w, sizeof w)) { say("the words from %x cannot be read", (u32)WINDOW); return; }
  for (int k = 0; k < WINDOW_WORDS; k++) {
    u32 at = WINDOW + 4u * (u32)k, v = w[k];
    if (!is_pointer(v) || !carplay_peek(v, m, sizeof m)) continue;
    if (at != GUESS && (!is_pointer(m[STORE]) || m[WHICH] >= ENTRIES_MOST)) continue;
    say("%x -> %x: %x %x %x %x %x %x %x %x %x %x %x %x", at, v, m[0], m[1], m[2], m[3], m[4], m[5], m[6], m[7], m[8], m[9], m[10], m[11]);
    if (is_pointer(m[STORE]) && carplay_peek(m[STORE], five, sizeof five)) for (u32 i = 0; i < sizeof five / 4 && about_n < (int)sizeof about - 400; i += 12)
      say("  +%x: %x %x %x %x %x %x %x %x %x %x %x %x", i * 4, five[i], five[i + 1], five[i + 2], five[i + 3], five[i + 4], five[i + 5], five[i + 6], five[i + 7], five[i + 8], five[i + 9], five[i + 10], five[i + 11]);
  }
}
static void dump_beat(void)
{
  if (song_dump_said != DUMP_READS || !copy) return;
  if (carplay_sum == 0) { ihu_free(copy); copy = 0; song_dump_said = DUMP_NO_PROGRAM; return; }
  for (u32 end = copied + DUMP_EACH; copied < end && copied < DUMP_BYTES; copied += PAGE)
    if (carplay_peek(DUMP_FROM + copied, copy + copied, PAGE)) readable += PAGE; else memset(copy + copied, 0, PAGE);
  if (copied < DUMP_BYTES) return;
  describe();
  LOG("[song] the program was read, %u bytes of %u: to a USB stick", readable, (u32)DUMP_BYTES);
  song_dump_said = DUMP_WRITES;
  HANDLE th = CreateThread(0, 0, dump_thread, 0, 0, 0);
  if (th) CloseHandle(th); else { ihu_free(copy); copy = 0; song_dump_said = DUMP_NOT_TAKEN; }
}
void song_dump(void)                                   /* the window's thread */
{
  if (song_dump_said == DUMP_READS || song_dump_said == DUMP_WRITES) return;
  if (!carplay_sum || carplay_link < LINK_READY) { song_dump_said = DUMP_NO_PROGRAM; return; }
  u8 *room = ihu_alloc(DUMP_BYTES);
  if (!room) { song_dump_said = DUMP_NOT_TAKEN; return; }
  copied = readable = 0;
  copy = room;
  song_dump_said = DUMP_READS;
  LOG("[song] a copy of the program is asked for");
}
