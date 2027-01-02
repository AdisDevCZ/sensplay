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
enum { STORE = 0, BEGUN = 2, WHICH = 3, ART = 6, PLAYS = 8, FROM_PHONE = 0x2F, MANAGER_WORDS = 12 };      /* in a manager, in words; FROM_PHONE: a byte, the car's sound is CarPlay's */
enum { ENTRIES = 44, EACH = 48, ENTRIES_MOST = 5, KIND = 1, TITLE_AT = 3, ARTIST_AT = 5, IS_MUSIC = 1, KIND_MOST = 16 };      /* in the store; in an entry, in words */
enum { FAR = 5, AFTER_POINTER = 3, WAYS_ALL = FAR + AFTER_POINTER, NOT_YET = -1, LEAST = 2 };      /* a text begins 0, 4, ... 16 bytes behind its place, or where one of the first three words there leads to */
enum { LOOK_MS = 250, FIND_MS = 2000, RARE_MS = 60000, SURE = 2, KEPT_MS = 8000, MOVED_MS = 3000,  ONCE_MS = 2000, LATE_MS = 3250, LONG_MS = 300000, LINES_MOST = 24 };      /* LATE_MS: so long after a song begins its name is there (Nordlys, in a car with an IHU 3.0) */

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
typedef struct { u32 title, artist; int plays, wound, music; u32 begun, art; int read; u32 which, kind, state, from; } entry_now;      /* 0.8.0: begun, art: the manager's words at +8 and +0x18, what it says of its song part and of the cover; read: they were read */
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
  e->begun = m[BEGUN]; e->art = m[ART]; e->read = 1;
  e->which = which; e->kind = now[KIND]; e->state = state; e->from = from_phone;      /* 0.8.0: for the log, when it is no song */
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
 * some minutes in a car): the last one stays while the iPhone plays, and for a while if it does not.
 * 0.8.0, a tester's car: the name of the song before stayed for good. DiPO.exe (read in 4971FD1F, not seen in a car) goes on to the next of its five entries with every other song and empties
 * an entry when its cover or its state fails to come; it then says of the entry it is at that it is no song, while the iPhone plays. So the last name stays only while DiPO.exe is at the entry
 * it was read from; once it has gone on, it stays MOVED_MS and no longer.
 * 0.8.1, the owner's car with 0.8.0: DiPO.exe emptied the entry it was at 21 s into a song (kind 0, no name, play state 1) and wrote nothing for four minutes; the name stayed all that time, as it
 * was kept anew with every look while the iPhone played. In 17 minutes of songs that were read well no entry was emptied while one played. So a name whose place is empty stays KEPT_MS, whether the
 * iPhone plays or not, counted from when it was first found empty. A name read once at the new entry before that was emptied is taken. Why an entry is no song is said in the log, in numbers. */
static void say_why(const entry_now *e, int moved)
{
  u16 t[SONG_ROOM];
  int a = way == NOT_YET ? -2 : text_by(way, e->title, t), b = way == NOT_YET ? -2 : text_by(way, e->artist, t);
  LOG("[song] entry %u is no song now%s: kind %u, title %d and artist %d signs long (-1: none), play state %u, from the iPhone %u", e->which, moved ? ", and DiPO.exe has gone on to it from the one shown" : "",
      e->kind, a, b, e->state, e->from);
}
static void dump_beat(void);
static int kept_any(void);
static void beat(unsigned now, int phone)              /* on the core's thread */
{
  static unsigned looked, found_at, lost_at, phone_since;
  static int kept, held, said_state = 99, bad, known, moved, shown_at = -1, seen_at = -1;
  static unsigned seen_when;
  static u32 said_none; static int none_lines;
  static u32 played;
  static names shown, seen;
  names s;
  entry_now e;
  int another = 0;
  dump_beat();
  if (phone < 0) {                                     /* DiPO.exe has ended: what was read of it is not shown any longer */
    if (kept) LOG("[song] DiPO.exe has ended: no song is shown");
    kept = held = known = moved = 0; seen_at = -1; phone_since = 0; said_state = 99;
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
  if (state != SONG_READS) { kept = held = known = moved = 0; seen_at = -1; said_none = 0; tell(state, 0, 0, -1); return; }
  int is = read_song(&s, &e);
  if (is < 0) {                                        /* it was right once and is not any more: looked for anew */
    if (++bad >= 8) { LOGE("[song] the place %x does not lead to a song's manager any more: looked for anew", info); info = 0; way = NOT_YET; bad = 0; }
    is = 0;
  } else bad = 0;
  if (is) {
    int same = kept && !memcmp(&s, &shown, sizeof s);
    if (!same && memcmp(&s, &seen, sizeof s)) { seen = s; seen_at = (int)e.which; seen_when = now; is = kept; if (kept) s = shown; }      /* seen once: what was there stays */
    else if (!same) {                                  /* twice: it is that one */
      known = kept; played = LATE_MS;                  /* its beginning was seen only if another one was there until now */
      shown = s; kept = 1; another = 1; shown_at = (int)e.which; seen_at = -1;
      LOG("[song] another one%s", known ? "" : ", already begun");
    }
    held = moved = 0; said_none = 0;
  } else {
    if (e.read && seen_at == (int)e.which && now - seen_when < ONCE_MS && !(kept && !memcmp(&seen, &shown, sizeof seen))) {      /* read once, and emptied before the second look */
      shown = seen; shown_at = seen_at; kept = 1; known = 0; played = LATE_MS; another = 1; held = moved = 0;
      LOG("[song] another one, read once before its place was emptied");
    }
    seen_at = -1;
    if (!kept && e.read) {                             /* 0.8.1: why nothing is shown is said also when nothing was shown before, once for each state of things */
      u32 so = 1 + e.which + 8 * e.kind + 64 * e.state + 512 * e.from;
      if (so != said_none && none_lines < LINES_MOST) { said_none = so; none_lines++; LOG("[song] nothing to show"); say_why(&e, 0); }
    }
    if (kept) {
      int gone_on = e.read && (int)e.which != shown_at;
      if (gone_on && !moved) { moved = 1; lost_at = now; say_why(&e, 1); LOG("[song] the last one stays for %d ms only", MOVED_MS); }
      else if (!held) lost_at = now;                   /* 0.8.1: no longer anew with every look while the iPhone plays: see above */
      if (!held) { held = 1; LOG("[song] its place is empty, and the iPhone %s: the last one stays", e.plays ? "plays" : "does not play"); if (e.read && !moved) say_why(&e, 0); }
      if (now - lost_at < (moved ? (unsigned)MOVED_MS : (unsigned)KEPT_MS)) { s = shown; is = 1; } else { kept = moved = 0; LOG("[song] there is none now"); }
    }
  }
  (void)another; (void)e.read;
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
  if (kept_any()) { song_dump_said = DUMP_KEPT; LOG("[song] a copy of the program is kept in the unit, for a stick"); }      /* 0.8.3 */
  if (info) LOG("[song] the place was found before: %x", info);
  carplay_beat = beat;
}
void song_want(int on) { wanted = on != 0; LOG("[song] %s", on ? "wanted" : "not wanted"); }

/* ---- a copy of DiPO.exe as it lies in memory, for looking at it at a desk: 10000 to 190000, where it cannot be read zeros. Read on the core's thread, a piece at each look; written by a thread
 * of its own, as a stick may be slow. Beside it a text with what the places around the expected one hold: numbers only. What a song is called is not in the program itself but elsewhere in memory,
 * which is not copied. ---- */
/* 0.7.2: behind it DipoClient.dll in the same way (LIB_BYTES from where it is), and in the text the words of the iPhone's session, as numbers and as places in the library: the icon among the iPhone's
 * apps needs to know which of them says that the icon was tapped, and that is not known for an IHU 3.2. Nothing is written into DiPO.exe for it. */
/* 0.7.2: and what the cover of the album needs, read in the same way and nothing else. Found by reading the copy of DiPO.exe 4971FD1F (the function at 29600, "writeSharedMem"): the picture that
 * the iPhone sends is copied whole into shared memory with the key "DiPOAppSharedMemoryKey", by an object (UI_ProcSharedSyncMemory, of one of the unit's libraries) that lies 12C behind the
 * beginning of the store with the five songs. What that object holds is NOT KNOWN: so its words go into the text, with the first bytes of what each of them leads to, and if one leads to a
 * JPEG or a PNG, up to ART_BYTES from there go into a file of their own (the program takes pictures up to 399 kB). Besides that the code of that library around its function CAlloc, whose
 * address the program has at C1ACC, so that the object can be understood at a desk. The shared memory itself is not opened: that could create it, and it is the car's. */
enum { DUMP_FROM = 0x10000, DUMP_BYTES = 0x180000, DUMP_EACH = 0x20000, PAGE = 4096, LIB_BYTES = 0x100000, SESSION_WORDS = 32 };
enum { ART_BYTES = 0x64000, SHARED_AT = 0x12C, SHARED_WORDS = 24, CALLOC_SLOT = 0xC1ACC, CODE_BYTES_LIB = 0x8000, CODE_BEFORE = 0x3000, PARTS = 4, ALL_BYTES = DUMP_BYTES + LIB_BYTES + ART_BYTES + CODE_BYTES_LIB };
static u32 lib_at, lib_readable, art_at, art_readable, code_at, code_readable, store_at, shared[SHARED_WORDS];
static u8 led[SHARED_WORDS][16]; static u8 leads[SHARED_WORDS];      /* the first bytes of what each word of the object leads to; leads: 1 they could be read */
static int part;
static u32 shared_fn;
volatile int song_dump_said;
static u8 *copy;
static u32 copied, readable;
static char about[16000];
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
/* 0.8.3: the copy in two steps. With an iPhone connected the car takes no stick, so the copy goes to the app's own folder in the unit, data\\kept\\, under the
 * names it has on the stick. A later tap, with a stick in, copies the files there, reads them back, and only if every byte is the same deletes them in the unit:
 * only files of these names, which this code has written. Nothing else in the unit is touched. */
enum { KEEP_FREE_MB = 64 };                            /* what has to stay free in the unit after the copy */
static const wchar_t *const kept_names[] = { L"dipo-", L"dipoclient-", L"obal-", L"sdilena-" };
static int ours(const wchar_t *name) { for (int i = 0; i < 4; i++) { const wchar_t *a = kept_names[i], *b = name; while (*a && *a == *b) a++, b++; if (!*a) return 1; } return 0; }
static int kept_any(void)
{
  WIN32_FIND_DATAW r;
  wchar_t path[340];
  int n = 0;
  wsprintfW(path, L"%skept\\*", folder);
  HANDLE h = FindFirstFileW(path, &r);
  if (h == INVALID_HANDLE_VALUE) return 0;
  do if (!(r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) && ours(r.cFileName)) n++; while (FindNextFileW(h, &r));
  FindClose(h);
  return n;
}
static void kept_delete(void)
{
  WIN32_FIND_DATAW r;
  wchar_t path[340];
  wsprintfW(path, L"%skept\\*", folder);
  HANDLE h = FindFirstFileW(path, &r);
  if (h == INVALID_HANDLE_VALUE) return;
  do if (!(r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) && ours(r.cFileName)) { wsprintfW(path, L"%skept\\%s", folder, r.cFileName); DeleteFileW(path); } while (FindNextFileW(h, &r));
  FindClose(h);
}
static int keep_here(void)
{
  wchar_t path[340];
  unsigned long long free_bytes = 0;
  if (!GetDiskFreeSpaceExW(folder, &free_bytes, 0, 0) || free_bytes < (unsigned long long)ALL_BYTES + ((unsigned long long)KEEP_FREE_MB << 20)) { LOG("[song] the unit has %u MB free: the copy is not kept there", (u32)(free_bytes >> 20)); return DUMP_NO_ROOM; }
  kept_delete();                                       /* an older copy of ours */
  wsprintfW(path, L"%skept", folder);
  CreateDirectoryW(path, 0);
  wsprintfW(path, L"%skept\\dipo-%08x.bin", folder, carplay_sum);
  int ok = to_file(path, copy, DUMP_BYTES);
  wsprintfW(path, L"%skept\\dipo-%08x.txt", folder, carplay_sum);
  ok = ok && to_file(path, about, (u32)about_n);
  if (ok && lib_at) { wsprintfW(path, L"%skept\\dipoclient-%08x.bin", folder, carplay_sum); ok = to_file(path, copy + DUMP_BYTES, LIB_BYTES); }
  if (ok && art_at && art_readable) { wsprintfW(path, L"%skept\\obal-%08x.bin", folder, carplay_sum); ok = to_file(path, copy + DUMP_BYTES + LIB_BYTES, art_readable); }
  if (ok && code_at && code_readable) { wsprintfW(path, L"%skept\\sdilena-%08x.bin", folder, carplay_sum); ok = to_file(path, copy + DUMP_BYTES + LIB_BYTES + ART_BYTES, CODE_BYTES_LIB); }
  if (!ok) { LOGE("[song] the unit does not take the copy, error %u", GetLastError()); kept_delete(); return DUMP_NO_ROOM; }
  return DUMP_KEPT;
}
static int kept_to(const wchar_t *stick)               /* 1: every kept file is on that stick, byte for byte */
{
  WIN32_FIND_DATAW r;
  wchar_t from[340], to[340];
  int ok = 1, n = 0;
  wsprintfW(to, L"\\%s\\CarPlayV60-zaznam", stick);
  CreateDirectoryW(to, 0);
  wsprintfW(from, L"%skept\\*", folder);
  HANDLE h = FindFirstFileW(from, &r);
  if (h == INVALID_HANDLE_VALUE) return 0;
  do if (!(r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) && ours(r.cFileName)) {
    DWORD size = 0, back_size = 0;
    wsprintfW(from, L"%skept\\%s", folder, r.cFileName);
    wsprintfW(to, L"\\%s\\CarPlayV60-zaznam\\%s", stick, r.cFileName);
    u8 *here = ihu_read_file(from, &size), *back = 0;
    ok = here && size && to_file(to, here, size) && (back = ihu_read_file(to, &back_size)) != 0 && back_size == size && !memcmp(here, back, size);
    if (!ok) LOGE("[song] a kept file is not the same on the stick: %u bytes here, %u there", (u32)size, (u32)back_size);
    if (here) ihu_free(here);
    if (back) ihu_free(back);
    n++;
  } while (ok && FindNextFileW(h, &r));
  FindClose(h);
  return ok && n;
}
static DWORD kept_thread(void *unused)
{
  WIN32_FIND_DATAW r;
  int said = DUMP_KEPT_NO_STICK;
  (void)unused;
  HANDLE h = FindFirstFileW(L"\\UH*", &r);
  if (h != INVALID_HANDLE_VALUE) {
    do if (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) { if (kept_to(r.cFileName)) said = DUMP_DONE; else if (said != DUMP_DONE) said = DUMP_KEPT_NOT_TAKEN; } while (FindNextFileW(h, &r));
    FindClose(h);
  }
  if (said == DUMP_DONE) kept_delete();                /* only now, and only ours */
  LOG("[song] the kept copy: %s", said == DUMP_DONE ? "on the stick, and deleted in the unit" : said == DUMP_KEPT_NO_STICK ? "no stick was found, it stays in the unit" : "the stick does not take it, it stays in the unit");
  song_dump_said = said;
  return 0;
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
      if (ok && lib_at) { wsprintfW(path, L"\\%s\\CarPlayV60-zaznam\\dipoclient-%08x.bin", r.cFileName, carplay_sum); ok = to_file(path, copy + DUMP_BYTES, LIB_BYTES); }
      if (ok && art_at && art_readable) { wsprintfW(path, L"\\%s\\CarPlayV60-zaznam\\obal-%08x.bin", r.cFileName, carplay_sum); ok = to_file(path, copy + DUMP_BYTES + LIB_BYTES, art_readable); }
      if (ok && code_at && code_readable) { wsprintfW(path, L"\\%s\\CarPlayV60-zaznam\\sdilena-%08x.bin", r.cFileName, carplay_sum); ok = to_file(path, copy + DUMP_BYTES + LIB_BYTES + ART_BYTES, CODE_BYTES_LIB); }
      if (ok) said = DUMP_DONE; else if (said != DUMP_DONE) said = DUMP_NOT_TAKEN;
    } while (FindNextFileW(h, &r));
    FindClose(h);
  }
  if (said == DUMP_NO_STICK) said = keep_here();       /* 0.8.3: the car locks the stick while an iPhone is connected, and only then is there anything to read */
  LOG("[song] the copy of the program: %s", said == DUMP_DONE ? "saved" : said == DUMP_KEPT ? "kept in the unit, for a stick later" : said == DUMP_NO_ROOM ? "the unit has no room for it" : "the stick does not take it");
  ihu_free(copy); copy = 0;
  song_dump_said = said;
  return 0;
}
static void describe(void)                             /* numbers only */
{
  u32 w[WINDOW_WORDS], m[MANAGER_WORDS], five[ENTRIES_MOST * EACH / 4 + ENTRIES / 4];
  about_n = 0;
  say(APP_NAME " " APP_VERSION ": DiPO.exe %08x, %u of %u bytes from %x could be read. The place that was found: %x, way %d", carplay_sum, readable, (u32)DUMP_BYTES, (u32)DUMP_FROM, info, way);
  {
    unsigned s[SESSION_WORDS], session = carplay_session(s, SESSION_WORDS);
    if (!lib_at) say("DipoClient.dll: where it is is not known yet (the map on the driver display has to be on, and an iPhone must have been there)");
    else say("DipoClient.dll at %x: %u of %u bytes could be read", lib_at, lib_readable, (u32)LIB_BYTES);
    if (!session) say("no session of an iPhone now");
    else say("session at %x", session);
    if (session) for (int i = 0; i < SESSION_WORDS; i += 4)
      say("session +%x: %x %x %x %x; in the library: %x %x %x %x", i * 4, s[i], s[i + 1], s[i + 2], s[i + 3],
          lib_at && s[i] - lib_at < LIB_BYTES ? s[i] - lib_at : 0, lib_at && s[i + 1] - lib_at < LIB_BYTES ? s[i + 1] - lib_at : 0, lib_at && s[i + 2] - lib_at < LIB_BYTES ? s[i + 2] - lib_at : 0, lib_at && s[i + 3] - lib_at < LIB_BYTES ? s[i + 3] - lib_at : 0);
  }
  if (!store_at) say("the cover of the album: no store of songs is known (the song's name has to have been found: turn on the song between the dials and let one play)");
  else {
    say("the cover of the album: the store of songs at %x, the object for shared memory at %x; picture found at %x, %u bytes of it could be read", store_at, store_at + SHARED_AT, art_at, art_readable);
    for (int i = 0; i < SHARED_WORDS; i++) {
      const u8 *b = led[i];
      if (!leads[i]) say("  +%x: %x", (u32)SHARED_AT + 4u * (u32)i, shared[i]);
      else say("  +%x: %x -> %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x %02x", (u32)SHARED_AT + 4u * (u32)i, shared[i], b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]);
    }
  }
  if (!code_at) say("the library with the shared memory: not looked for (another DiPO.exe than 4971FD1F) or its address at %x is none", (u32)CALLOC_SLOT);
  else say("the library with the shared memory: its CAlloc at %x, copied from %x, %u of %u bytes could be read", shared_fn, code_at, code_readable, (u32)CODE_BYTES_LIB);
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
/* where the cover may be, and the library's code: decided once, after the program and the library were copied */
static void art_look(void)
{
  u32 m[MANAGER_WORDS];
  art_at = art_readable = code_at = code_readable = store_at = shared_fn = 0;
  memset(shared, 0, sizeof shared); memset(leads, 0, sizeof leads);
  if (info && carplay_peek(info, m, 4) && is_pointer(m[0]) && carplay_peek(m[0], m, sizeof m) && is_pointer(m[STORE]) && carplay_peek(m[STORE] + SHARED_AT, shared, sizeof shared)) {
    store_at = m[STORE];
    for (int i = 0; i < SHARED_WORDS; i++) {
      if (!is_pointer(shared[i]) || !carplay_peek(shared[i], led[i], 16)) continue;
      leads[i] = 1;
      const u8 *b = led[i];
      int picture = (b[0] == 0xFF && b[1] == 0xD8 && b[2] == 0xFF) || (b[0] == 0x89 && b[1] == 'P' && b[2] == 'N' && b[3] == 'G');
      if (picture && !art_at) art_at = shared[i];
    }
  }
  if (carplay_sum == KNOWN_SUM && carplay_peek(CALLOC_SLOT, &shared_fn, 4) && is_pointer(shared_fn & ~3u) && (shared_fn & ~(u32)(PAGE - 1)) > CODE_BEFORE) code_at = (shared_fn & ~(u32)(PAGE - 1)) - CODE_BEFORE;
  else shared_fn = 0;
}
/* copies up to DUMP_EACH of one part a look. 1: the part is done */
static int part_beat(u32 from, u32 at_copy, u32 bytes, u32 *done, u32 *could, int stop_at_gap)
{
  for (u32 end = *done + DUMP_EACH; *done < end && *done < bytes; *done += PAGE) {
    if (carplay_peek(from + *done, copy + at_copy + *done, PAGE)) *could += PAGE;
    else { memset(copy + at_copy + *done, 0, PAGE); if (stop_at_gap) { memset(copy + at_copy + *done, 0, bytes - *done); *done = bytes; return 1; } }
  }
  return *done >= bytes;
}
static void dump_beat(void)
{
  if (song_dump_said != DUMP_READS || !copy) return;
  if (carplay_sum == 0) { ihu_free(copy); copy = 0; song_dump_said = DUMP_NO_PROGRAM; return; }
  for (u32 end = copied + DUMP_EACH; copied < end && copied < DUMP_BYTES; copied += PAGE)
    if (carplay_peek(DUMP_FROM + copied, copy + copied, PAGE)) readable += PAGE; else memset(copy + copied, 0, PAGE);
  if (copied < DUMP_BYTES) return;
  if (copied == DUMP_BYTES) { lib_at = carplay_library(); lib_readable = 0; }
  if (lib_at && copied < DUMP_BYTES + LIB_BYTES) {
    for (u32 end = copied + DUMP_EACH; copied < end && copied < DUMP_BYTES + LIB_BYTES; copied += PAGE)
      if (carplay_peek(lib_at + (copied - DUMP_BYTES), copy + copied, PAGE)) lib_readable += PAGE; else memset(copy + copied, 0, PAGE);
    if (copied < DUMP_BYTES + LIB_BYTES) return;
  }
  /* 0.7.2: the cover's picture, as far as it can be read without a gap, and the library's code */
  static u32 art_done, code_done;
  if (part == 0) { art_look(); art_done = code_done = 0; part = 1; }
  if (part == 1) { if (art_at && !part_beat(art_at, DUMP_BYTES + LIB_BYTES, ART_BYTES, &art_done, &art_readable, 1)) return; part = 2; }
  if (part == 2) { if (code_at && !part_beat(code_at, DUMP_BYTES + LIB_BYTES + ART_BYTES, CODE_BYTES_LIB, &code_done, &code_readable, 0)) return; part = 3; }
  describe();
  LOG("[song] the program was read, %u bytes of %u: to a USB stick", readable, (u32)DUMP_BYTES);
  song_dump_said = DUMP_WRITES;
  HANDLE th = CreateThread(0, 0, dump_thread, 0, 0, 0);
  if (th) CloseHandle(th); else { ihu_free(copy); copy = 0; song_dump_said = DUMP_NOT_TAKEN; }
}
void song_dump(void)                                   /* the window's thread */
{
  if (song_dump_said == DUMP_READS || song_dump_said == DUMP_WRITES || song_dump_said == DUMP_COPIES) return;
  if (kept_any()) {                                    /* 0.8.3: the second step */
    LOG("[song] the kept copy is asked for: to a USB stick");
    song_dump_said = DUMP_COPIES;
    HANDLE th = CreateThread(0, 0, kept_thread, 0, 0, 0);
    if (th) CloseHandle(th); else song_dump_said = DUMP_KEPT;
    return;
  }
  if (!carplay_sum || carplay_link < LINK_READY) { song_dump_said = DUMP_NO_PROGRAM; return; }
  u8 *room = ihu_alloc(ALL_BYTES);
  part = 0;
  if (!room) { room = ihu_alloc(DUMP_BYTES + LIB_BYTES); part = 3; art_at = art_readable = code_at = code_readable = store_at = 0; LOG("[song] no memory for the cover's part of the copy: without it"); }      /* 0.7.2: then as 0.7.2 did it */
  if (!room) { song_dump_said = DUMP_NOT_TAKEN; return; }
  copied = readable = 0;
  copy = room;
  song_dump_said = DUMP_READS;
  LOG("[song] a copy of the program is asked for");
}
