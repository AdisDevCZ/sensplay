/* car.c - what the car says about itself. Read only: nothing here changes the car or the unit.
 *
 * Which functions of the unit's own DLLs are asked, what their numbers mean, and the mark on the disk before a first call are from Glance by hex
 * (https://github.com/hex/sensus-glance, host/sources.c, decode.c and mark.c), MIT licence, see qml/licence/glance.txt.
 *
 * These DLLs are the unit's own business: a call may be missing, may write more than it did where this was read, may end the app or never come back.
 *   - The first call of each source in a run stands under a mark on the disk, data\asking-<name>. Whoever finds one at the start leaves that source
 *     out, until the user asks for it once more or a new version is installed.
 *   - The first call also measures how much is written. If that is another size than the known one, nothing of it is used.
 *   - A thread of its own ends the app in good order if a call, or the loading of the DLL, has not come back after 20 seconds, and leaves the mark of that
 *     source, also when it was not the first call.
 *   - A value that is not known is NOT_KNOWN and never 0. */
#include "car.h"
#include "carplay_core.h"
#include "util.h"

enum { ROOM = 1024, RAW = 40, LIVE_BYTES = 40, SETTINGS_BYTES = 12, STUCK_S = 20 };
typedef struct { const wchar_t *name; void *at; } function;
typedef struct source {
  const wchar_t *name, *dll;
  function *needs;
  int known;                                           /* the bytes of its block */
  int (*ask)(struct source *, int first);              /* fills raw. How many bytes there were, or -1 */
  enum { UNTRIED, WORKS, ABSENT, LEFT_OUT, ODD } state;
  u8 raw[RAW];
} source;

car_facts car_is;
static wchar_t folder[300];
static u8 room[ROOM] __attribute__((aligned(8))), other[ROOM] __attribute__((aligned(8)));      /* the unit writes in here only */

/* ---- small files ---- */
static void path_of(const wchar_t *name, wchar_t to[340]) { wsprintfW(to, L"%s%s", folder, name); }
static int file_read(const wchar_t *name, void *to, DWORD most)      /* how many bytes it has, -1: there is none */
{
  wchar_t path[340];
  DWORD got = 0;
  path_of(name, path);
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return -1;
  DWORD size = GetFileSize(f, 0), n = size < most ? size : most;
  int ok = ReadFile(f, to, n, &got, 0) && got == n;
  CloseHandle(f);
  return ok ? (int)size : -1;
}
static int file_write(const wchar_t *name, const void *from, DWORD n)
{
  wchar_t path[340];
  DWORD put = 0;
  path_of(name, path);
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = WriteFile(f, from, n, &put, 0) && put == n;
  FlushFileBuffers(f);                                 /* the unit itself may be gone in a moment */
  CloseHandle(f);
  if (!ok) DeleteFileW(path);                          /* half of it would be worse than nothing */
  return ok;
}
/* ---- 0.7.0: the owner's own picture of the car, from a USB stick ----
 * \\<stick>\\auto.png, a PNG of at most OWN_MOST bytes and OWN_WIDE x OWN_HIGH points, is copied to data\\auto.png, where the page reads it: the stick need
 * not stay. Only its size and the head of the PNG are looked at; whether the rest is a picture is Qt's matter, and the page shows the car it came with if
 * Qt cannot read it. The stick is only read, never written to. On the page's thread: at most a megabyte, once, when somebody taps for it. */
static u32 big(const u8 *a) { return (u32)a[0] << 24 | (u32)a[1] << 16 | (u32)a[2] << 8 | a[3]; }
int car_own_there(void) { wchar_t path[340]; path_of(L"auto.png", path); return GetFileAttributesW(path) != 0xFFFFFFFF; }
void car_own_drop(void) { wchar_t path[340]; path_of(L"auto.png", path); DeleteFileW(path); }
int car_own_take(void)
{
  static WIN32_FIND_DATAW r;
  static const u8 png[8] = { 0x89, 'P', 'N', 'G', 13, 10, 26, 10 };
  int said = OWN_NO_STICK;
  HANDLE h = FindFirstFileW(L"\\UH*", &r);
  if (h == INVALID_HANDLE_VALUE) { LOG("[own] no stick"); return said; }
  do if (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) {
    wchar_t path[340];
    DWORD got = 0;
    if (said == OWN_NO_STICK) said = OWN_NO_FILE;
    wsprintfW(path, L"\\%s\\auto.png", r.cFileName);
    HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
    if (f == INVALID_HANDLE_VALUE) continue;
    DWORD size = GetFileSize(f, 0);
    u8 *all = 0;
    if (size > OWN_MOST) said = OWN_TOO_BIG;
    else if (size < 33) said = OWN_NOT_PNG;              /* the sign and the first chunk's head and numbers */
    else if (!(all = ihu_alloc(size)) || !ReadFile(f, all, size, &got, 0) || got != size) said = OWN_NOT_PNG;
    else if (memcmp(all, png, 8) || big(all + 8) != 13 || memcmp(all + 12, "IHDR", 4) || !big(all + 16) || !big(all + 20) || all[24] > 8) said = OWN_NOT_PNG;      /* the first chunk as it has to be, and no 16 bits a colour: those would be twice the memory */
    else if (big(all + 16) > OWN_WIDE || big(all + 20) > OWN_HIGH) said = OWN_TOO_LARGE;
    else said = file_write(L"auto.png", all, size) ? OWN_TAKEN : OWN_NOT_KEPT;
    LOG("[own] a picture of %u bytes, %u x %u: %d", (unsigned)size, all && got == size && size >= 33 ? (unsigned)big(all + 16) : 0, all && got == size && size >= 33 ? (unsigned)big(all + 20) : 0, said);
    if (all) ihu_free(all);
    CloseHandle(f);
    break;                                             /* the first stick that has one */
  } while (FindNextFileW(h, &r));
  FindClose(h);
  if (said < 0 && said != OWN_NOT_KEPT) LOG("[own] none taken: %d", said);
  return said;
}
int car_kept(const wchar_t *name, int otherwise) { u8 v; return file_read(name, &v, 1) == 1 ? v : otherwise; }
int car_keep(const wchar_t *name, int v) { u8 b = (u8)v; return file_write(name, &b, 1); }

/* ---- the marks. They have the version in them: a new one asks everything once more ---- */
static void mark_name(const source *s, wchar_t to[40]) { wsprintfW(to, L"asking-%s", s->name); }
static int mark_put(const source *s) { wchar_t n[40]; mark_name(s, n); return file_write(n, APP_VERSION, sizeof APP_VERSION - 1); }
static void mark_drop(const source *s) { wchar_t n[40], path[340]; mark_name(s, n); path_of(n, path); if (!DeleteFileW(path)) LOGE("[car] the mark of %S stays: error %u", s->name, GetLastError()); }
static int mark_there(const source *s)
{
  wchar_t n[40];
  char v[sizeof APP_VERSION];
  mark_name(s, n);
  return file_read(n, v, sizeof v) == sizeof APP_VERSION - 1 && !memcmp(v, APP_VERSION, sizeof APP_VERSION - 1);
}

/* ---- a call that does not come back holds the window for ever ---- */
static int found(source *s);
static volatile int calls;                             /* how many there have been */
static source *volatile inside_call;                   /* whom it asks, 0: nobody */
static DWORD watch(void *unused)
{
  int same = 0, last = 0;
  (void)unused;
  for (;; Sleep(1000)) {                               /* rounds are counted, not the clock: that jumps when the unit has slept */
    int now = __atomic_load_n(&calls, __ATOMIC_ACQUIRE);
    source *who = inside_call;
    same = who && now == last ? same + 1 : 0;
    last = now;
    if (same < STUCK_S) continue;
    LOGE("[car] %S has not come back for %d s: the app ends, and leaves it out from now on", who->name, STUCK_S);
    carplay_end();                                     /* the unit gets its own CarPlay back */
    log_sync();
    mark_put(who);                                     /* last, as it may be the disk that is stuck. The first call has its mark already */
    TerminateProcess((HANDLE)0x42 /* this program, on CE */, 1);
  }
  return 0;
}
static int asks(source *s, int first)
{
  DWORD began = GetTickCount();
  __atomic_add_fetch(&calls, 1, __ATOMIC_RELEASE);
  inside_call = s;
  int n = first && !found(s) ? -1 : s->ask(s, first);
  inside_call = 0;
  DWORD took = GetTickCount() - began;
  static int slow;
  if (took > 100 && slow < 20) { slow++; LOG("[car] asking %S took %u ms", s->name, took); }
  return n;
}

/* ---- QVICIFCarSignal of QtVictoriaIF.dll: the range ---- */
typedef void (*getter)(void *self, void *out);         /* a method that returns a struct */

/* How many bytes it writes. With two different fillings: a byte that is written but equals the one differs from the other */
static int measure(getter get, void *car)
{
  int n = ROOM;
  memset(room, 0x5A, ROOM); memset(other, 0xA5, ROOM);
  get(car, room); get(car, other);
  while (n && room[n - 1] == 0x5A && other[n - 1] == 0xA5) n--;
  return n;
}
static int ask_signals(source *s, int first)
{
  static void *car;                                    /* one object for both */
  getter get = (getter)s->needs[2].at;
  int n = s->known;
  if (!car) {
    void *made = ((void *(*)(void))s->needs[0].at)();
    if (!made) return -1;
    ((void (*)(void *))s->needs[1].at)(made);
    car = made;
  }
  if (first) n = measure(get, car);
  else { memset(room, 0, ROOM); get(car, room); }
  memcpy(s->raw, room, (size_t)(n < RAW ? n : RAW));
  return n;
}

/* ---- APS_UserDataSetting of AppSettingLib.dll: tyres and fuel. An object for each question ---- */
static int ask_settings(source *s, int first)
{
  const function *f = s->needs;
  int average, recent;
  (void)first;
  memset(room, 0, ROOM);
  ((void *(*)(void *))f[0].at)(room);
  for (int i = 0; i < TYRES; i++) s->raw[i] = (u8)((int (*)(void *, int))f[2].at)(room, i);      /* only the low byte counts */
  average = ((int (*)(void *))f[3].at)(room);
  recent = ((int (*)(void *))f[4].at)(room);
  ((void (*)(void *))f[1].at)(room);
  memcpy(s->raw + TYRES, &recent, 4);
  memcpy(s->raw + 8, &average, 4);
  return SETTINGS_BYTES;
}

#define INSTANCE { L"?GetInstance@QVICIFCarSignal@@SAPAV1@XZ", 0 }, { L"?Initialize@QVICIFCarSignal@@QAAXXZ", 0 }
static function live_needs[] = { INSTANCE, { L"?GetInfo@QVICIFCarSignal@@QBA?AUQVICIF_CarSignal_Info@@XZ", 0 }, { 0, 0 } };
static function settings_needs[] = { { L"??0APS_UserDataSetting@@QAA@XZ", 0 }, { L"??1APS_UserDataSetting@@UAA@XZ", 0 }, { L"?GetTirePressure@APS_UserDataSetting@@QAAEE@Z", 0 },
                                     { L"?GetAvgFuelConsumption@APS_UserDataSetting@@QAAHXZ", 0 },
                                     { L"?GetCurrentFuelConsumption@APS_UserDataSetting@@QAAHXZ", 0 }, { 0, 0 } };
enum { LIVE, SETTINGS, SOURCES };
static source from[SOURCES] = {
  [LIVE] = { L"live", L"QtVictoriaIF.dll", live_needs, LIVE_BYTES, ask_signals, UNTRIED, { 0 } },
  [SETTINGS] = { L"settings", L"AppSettingLib.dll", settings_needs, SETTINGS_BYTES, ask_settings, UNTRIED, { 0 } },
};

/* ---- what the bytes mean ---- */
static int number(const u8 *b) { int v; memcpy(&v, b, 4); return v; }
static void decode(void)
{
  car_facts f = { CAR_NONE, NOT_KNOWN, NOT_KNOWN, NOT_KNOWN, { NOT_KNOWN, NOT_KNOWN, NOT_KNOWN, NOT_KNOWN } };
  const u8 *live = from[LIVE].raw, *settings = from[SETTINGS].raw;
  int works = 0, waits = 0, left = 0;
  for (int i = 0; i < SOURCES; i++) { works |= from[i].state == WORKS; waits |= from[i].state == UNTRIED; left |= from[i].state == LEFT_OUT; }
  f.state = left ? CAR_LEFT_OUT : works ? CAR_GIVES : waits ? CAR_ASKED : CAR_NONE;
  /* 4, 2 and 2 stand for units that the car has not filled in yet */
  if (from[LIVE].state == WORKS && !(number(live + 12) == 4 && number(live + 16) == 2 && number(live + 20) == 2)) {
    int r = number(live + 36);
    if (r >= 0 && r < 3000) f.range = r;
  }
  if (from[SETTINGS].state == WORKS) {
    int a = number(settings + 8);
    if (a > 0 && a < 1000) f.average = a;              /* 0 is what a car gives that has nothing to say */
    int r = number(settings + TYRES);
    if (r > 0 && r < 1000) f.recent = r;               /* 0: the car stands, or drives on electricity */
    for (int i = 0; i < TYRES; i++) if (settings[i] >= 1 && settings[i] <= 160) f.tyre[i] = settings[i] * 25;      /* 0.025 bar each; 0 and 255 are none, and more than 4 bar is no tyre's */
  }
  car_is = f;
}

/* ---- asking ---- */
static int unit_known(void)                            /* these functions were read in an IHU 3.2, which has this display driver and not the other */
{
  return GetFileAttributesW(L"\\Windows\\DDI_RGX.dll") != 0xFFFFFFFFu && GetFileAttributesW(L"\\Windows\\DDI_SGX.dll") == 0xFFFFFFFFu;
}
static int found(source *s)
{
  HANDLE dll = LoadLibraryW(s->dll);
  if (!dll) { LOG("[car] %S: error %u", s->dll, GetLastError()); return 0; }
  for (function *f = s->needs; f->name; f++) if (!(f->at = GetProcAddressW(dll, f->name))) { LOG("[car] %S has no %S", s->dll, f->name); return 0; }
  return 1;
}
static void first(source *s)
{
  static int watched;
  if (!unit_known()) { s->state = ABSENT; LOG("[car] %S is not asked: this is not an IHU 3.2", s->name); return; }
  if (!watched && !(watched = CreateThread(0, 0, watch, 0, 0, 0) != 0)) { s->state = ABSENT; LOGE("[car] nobody could watch over it: error %u", GetLastError()); return; }
  if (!mark_put(s)) { s->state = ABSENT; LOGE("[car] %S is not asked: the disk takes no mark", s->name); return; }
  int n = asks(s, 1);
  mark_drop(s);
  s->state = n < 0 ? ABSENT : n == s->known ? WORKS : ODD;
  if (n >= 0) LOG("[car] %S: %d bytes%s", s->name, n, s->state == WORKS ? "" : ", another size than the known one: not used");
}

int car_beat(void)
{
  static int turn;
  static unsigned lines[SOURCES], said;
  for (int i = 0; i < SOURCES; i++) {
    source *s = from + (turn + i) % SOURCES;
    if (s->state != UNTRIED && s->state != WORKS) continue;
    turn = (int)(s - from) + 1;
    u8 before[RAW];
    char t[3 * RAW + 12];
    int was = s->state;
    memcpy(before, s->raw, RAW);
    if (was == UNTRIED) first(s);
    else if (asks(s, 0) < 0) s->state = ABSENT;
    if (s->state == was && !memcmp(before, s->raw, RAW)) return 0;
    if (log_more && s->state == WORKS && lines[s - from] < 200) { lines[s - from]++; LOG("[car] %S: %s", s->name, hex_text(t, sizeof t, s->raw, (u32)s->known, RAW)); }
    car_facts had = car_is;
    decode();
    if (memcmp(&had, &car_is, sizeof had) && said < 1000) {
      said++;
      LOG("[car] state %d, range %d, average %d, last km %d (tenths of a litre), tyres %d %d %d %d (thousandths of a bar), -1: not known", car_is.state, car_is.range, car_is.average, car_is.recent, car_is.tyre[0], car_is.tyre[1], car_is.tyre[2], car_is.tyre[3]);
    }
    return 1;
  }
  return 0;
}

void car_again(void)
{
  for (int i = 0; i < SOURCES; i++) if (from[i].state == LEFT_OUT) { mark_drop(from + i); from[i].state = UNTRIED; }
  decode();
}

void car_start(const wchar_t *data)
{
  wsprintfW(folder, L"%s", data);
  for (int i = 0; i < SOURCES; i++) if (mark_there(from + i)) { from[i].state = LEFT_OUT; LOGE("[car] %S is left out: the app ended while it asked for it", from[i].name); }
  decode();
}
