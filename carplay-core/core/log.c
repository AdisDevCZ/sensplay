/* log.c - the log. A line goes into memory and a thread takes it to the disk five times a second, so writing one costs no time
 * where it is written. Every run has a file of its own in data\out, and only the last ones are kept. Nothing private belongs into a line.
 * From SensusMirror. If the app gives a name for it, the lines also go to the folder that all apps share (ihu/applog.h), where a log collector finds them. */
#include "internal.h"
#include "../ihu/applog.h"

#define ROOM (512 * 1024u)
#define FILE_MOST (6u * 1024 * 1024)                   /* then only what matters, and nothing after twice that */
#define RUNS 3
const core_app *core;
static wchar_t g_out[300];
static lock lk;
static char *mem;
static u32 put_at, got_at, lost, written;
static volatile u32 on_disk;                           /* up to where of put_at */
static wchar_t file[340];
static HANDLE out = INVALID_HANDLE_VALUE;
static int started, run;
static HANDLE wake;

void log_line(int level, const char *f, ...)
{
  char t[1100];
  u32 now = GetTickCount();
  va_list ap;
  if (!started) return;
  int n = fmt(t, sizeof t, "%5d.%03d %s ", now / 1000, now % 1000, level == LOG_ERROR ? "ERROR" : level == LOG_INFO ? "     " : "    .");
  va_start(ap, f);
  n += fmt_v(t + n, (int)sizeof t - n - 2, f, ap);
  va_end(ap);
  t[n] = 0;
  lock_in(&lk);
  if ((level != LOG_DETAIL || written < FILE_MOST) && written < 2 * FILE_MOST) {
    t[n++] = '\r'; t[n++] = '\n';
    if (ROOM - (put_at - got_at) < (u32)n) lost++;
    else for (int i = 0; i < n; i++) mem[(put_at + (u32)i) % ROOM] = t[i];
    if (ROOM - (put_at - got_at) >= (u32)n) put_at += (u32)n;
  }
  lock_out(&lk);
}

static void to_disk(void)
{
  static char piece[16384];
  for (;;) {
    u32 n, l;
    lock_in(&lk);
    n = put_at - got_at;
    if (n > sizeof piece) n = sizeof piece;
    for (u32 i = 0; i < n; i++) piece[i] = mem[(got_at + i) % ROOM];
    while (n && piece[n - 1] != '\n') n--;
    got_at += n;
    l = lost; lost = 0;
    lock_out(&lk);
    DWORD put;
    if (l) { char t[80]; int k = fmt(t, sizeof t, "ERROR [log] %u lines lost here: too many at once\r\n", l); WriteFile(out, t, (DWORD)k, &put, 0); applog_write(t, (unsigned)k); }
    if (!n) return;
    if (carplay_plane) trace(PATH_DISK);
    if (out != INVALID_HANDLE_VALUE) { WriteFile(out, piece, n, &put, 0); FlushFileBuffers(out); }
    if (carplay_plane) trace(PATH_DISK_DONE);
    written += n;
    on_disk = got_at;                                  /* log_sync() does not wait for the other file */
    applog_write(piece, n);                             /* does nothing if applog_start() was not called or failed */
  }
}

/* a crash: written straight to the file, as there may be no later. The addresses are counted from ihu_main, whose place is in the log. */
static LONG on_crash(void **info)
{
  static int count;
  static char t[900];
  const DWORD *r = info[0], *c = info[1];              /* EXCEPTION_RECORD; CONTEXT: flags, r0 to r12, sp, lr, pc, psr */
  DWORD put;
  if (r[0] >> 30 == 3 && r[0] != 0xE06D7363) { display_crashed(); carplay_crashed(); }      /* first of all: the driver display is the car's again. Not for a C++ throw, which is caught */
  if (count++ > 5 || out == INVALID_HANDLE_VALUE) return 0;
  int n = fmt(t, sizeof t, "\r\nERROR [crash] code %x at %x, address %x %x\r\n", r[0], r[3], r[4] ? r[5] : 0, r[4] > 1 ? r[6] : 0);
  for (int i = 1; i <= 17; i++) n += fmt(t + n, (int)sizeof t - n, "%s=%x ", i == 14 ? "sp" : i == 15 ? "lr" : i == 16 ? "pc" : i == 17 ? "psr" : i > 10 ? "r1+" : "r", c[i]);
  n += fmt(t + n, (int)sizeof t - n, "\r\nthis program's ihu_main is at %x; stack:", (u32)ihu_main);
  if (c[14] && !(c[14] & 3)) for (int i = 0; i < 24 && ((c[14] + 4u * (u32)i) & 0xFFF || !i); i++) n += fmt(t + n, (int)sizeof t - n, " %x", ((const DWORD *)c[14])[i]);
  n += fmt(t + n, (int)sizeof t - n, "\r\n");
  WriteFile(out, t, (DWORD)n, &put, 0);
  FlushFileBuffers(out);
  applog_write(t, (unsigned)n);
  return 0;                                            /* EXCEPTION_CONTINUE_SEARCH */
}

static DWORD log_thread(void *unused)
{
  (void)unused;
  touch_stack(6);
  for (;; WaitForSingleObject(wake, 200)) to_disk();
  return 0;
}

/* The logs, also to a USB stick on which somebody has made the folder that the app names: nothing goes to any other stick. A thread of its own,
 * as a stick may be slow. Of this run's log only what is new is added; `whole`: the file is written anew. */
static int copied(const wchar_t *from, const wchar_t *path, int whole, u32 most);
static int to_stick(const wchar_t *stick, const wchar_t *from, int whole)      /* 1: all of it is there */
{
  wchar_t path[340];
  wsprintfW(path, L"\\%s\\%s\\%s", stick, core->stick_logs, from + ihu_wcslen(g_out) + 1);
  return copied(from, path, whole, 0);
}
static int copied(const wchar_t *from, const wchar_t *path, int whole, u32 most)      /* most: only so many bytes from its end; 0: all */
{
  static BYTE piece[16384];
  DWORD n = 1, put;
  int ok = 0;
  HANDLE a = CreateFileW(from, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (a == INVALID_HANDLE_VALUE) return 0;
  HANDLE b = CreateFileW(path, GENERIC_WRITE, 0, 0, whole ? CREATE_ALWAYS : OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (b != INVALID_HANDLE_VALUE) {
    u32 all = most ? SetFilePointer(a, 0, 0, 2) : 0;
    SetFilePointer(a, all > most ? (LONG)(all - most) : (LONG)SetFilePointer(b, 0, 0, 2), 0, 0);
    while ((ok = ReadFile(a, piece, sizeof piece, &n, 0)) && n && (ok = WriteFile(b, piece, n, &put, 0) && put == n)) ;
    ok &= FlushFileBuffers(b);
    ok &= CloseHandle(b);
  }
  CloseHandle(a);
  return ok;
}

static void logs_to_stick(const wchar_t *stick)
{
  static wchar_t last[64];                             /* the stick that has the older ones already */
  wchar_t path[340];
  int same = 1;
  wsprintfW(path, L"\\%s\\%s", stick, core->stick_logs);
  if (GetFileAttributesW(path) == 0xFFFFFFFFu) return;
  for (int i = 0; i < 63 && (same = last[i] == stick[i]) && stick[i]; i++) ;
  if (!same) {
    for (int i = 0; i < 63 && (last[i] = stick[i]); i++) ;
    for (int i = 1; i <= RUNS; i++) { wsprintfW(path, L"%s\\view-%04d.log", g_out, run - i); if (run > i) to_stick(stick, path, 1); }
  }
  to_stick(stick, file, !same);
}

/* V60: log_save() makes the folder on every stick that is there, and copies the last runs. After that, while no iphone is there, the stick gets what is new by itself, as one with such a folder always does */
volatile int log_saved;
volatile int log_more;                                 /* V60 0.7.0: 1: what the car itself wrote goes along too. Off unless asked for: nobody here knows all that is in it */
static HANDLE save;

/* V60: what the unit itself wrote down about its last restarts: \HDD6\ScreenShots_log\NNN_<date and time>_R, the four newest, and of each only the files that say which program failed. The rest there, pictures
 * of the screen and the unit's numbers, is left alone. It is only read. Where that is and which files matter is from Enzo's Logs to USB (github.com/Enzo-Amorim/sensus-apps, MIT) */
#define RECORDS L"\\HDD6\\ScreenShots_log"
enum { RESTARTS = 4, RECORD_MOST = 1 << 20 };
static int newer(const wchar_t *a, const wchar_t *b) { int i = 4; while (i < 17 && a[i] == b[i]) i++; return a[i] > b[i]; }      /* by the date: the numbers go round */
static void restarts_to_stick(const wchar_t *stick)
{
  static const wchar_t *const names[] = { L"HL.TXT", L"Exception.log", L"Error.log", L"SER_MSG.LOG" };
  static WIN32_FIND_DATAW r;
  static wchar_t last[RESTARTS][21], from[340], path[340];
  int n = 0, files = 0;
  HANDLE h = FindFirstFileW(RECORDS L"\\*", &r);
  if (h == INVALID_HANDLE_VALUE) { LOG("[log] the unit has written down no restarts"); return; }
  do {
    const wchar_t *f = r.cFileName;
    int ok = (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0, at;
    for (int i = 0; ok && i < 18; i++) ok = i == 3 ? f[i] == '_' : f[i] >= '0' && f[i] <= '9';
    if (!ok || f[18] != '_' || (f[19] != 'R' && f[19] != 'r') || f[20]) continue;      /* other endings are fault codes */
    for (at = 0; at < n && !newer(f, last[at]); at++) ;
    if (at == RESTARTS) continue;
    if (n < RESTARTS) n++;
    for (int k = n - 1; k > at; k--) memcpy(last[k], last[k - 1], sizeof last[0]);
    memcpy(last[at], f, sizeof last[0]);
  } while (FindNextFileW(h, &r));
  FindClose(h);
  for (int i = 0; i < n; i++) for (int k = 0; k < 4; k++) {
    wsprintfW(from, RECORDS L"\\%s\\%s", last[i], names[k]);
    wsprintfW(path, L"\\%s\\%s\\restart-%s-%s", stick, core->stick_logs, last[i] + 4, names[k]);
    files += copied(from, path, 1, RECORD_MOST);
  }
  LOG("[log] the unit's own notes of its restarts: %d, %d files saved", n, files);
}
static void saved_now(void)
{
  static WIN32_FIND_DATAW r;
  int said = LOG_NO_STICK;
  LOG("[log] to be saved on a USB stick");
  log_sync();
  HANDLE h = FindFirstFileW(L"\\UH*", &r);
  if (h != INVALID_HANDLE_VALUE) {
    do if (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) {
      wchar_t path[340];
      wsprintfW(path, L"\\%s\\%s", r.cFileName, core->stick_logs);
      CreateDirectoryW(path, 0);
      for (int i = 1; i < RUNS; i++) if (run > i) { wsprintfW(path, L"%s\\view-%04d.log", g_out, run - i); to_stick(r.cFileName, path, 1); }
      wsprintfW(path, L"%s\\start.log", g_out); to_stick(r.cFileName, path, 1);      /* V60 0.8.2: what the small program of "start with the car" has written, if there is any. Nobody could read it before */
      if (log_more) restarts_to_stick(r.cFileName);    /* before this run's log, which tells of it, and before anything is said */
      log_sync();
      if (to_stick(r.cFileName, file, 1)) said = LOG_SAVED; else if (said != LOG_SAVED) said = LOG_NOT_TAKEN;
    } while (FindNextFileW(h, &r));
    FindClose(h);
  }
  LOG("[log] %s", said == LOG_SAVED ? "saved" : said == LOG_NO_STICK ? "no stick was found" : "the stick does not take it");
  log_saved = said;
}
void log_save(void)
{
  if (log_saved == LOG_SAVING) return;
  log_saved = save ? LOG_SAVING : LOG_NOT_TAKEN;
  if (save) SetEvent(save);
}

static DWORD stick_thread(void *unused)
{
  static WIN32_FIND_DATAW r;
  (void)unused;
  touch_stack(4);
  for (;;) {
    if (WaitForSingleObject(save, 10000) == WAIT_OBJECT_0) { saved_now(); continue; }
    if (phone_plugged()) continue;                     /* after alew3's core (da7a746): a stick that was written to every ten seconds through a drive was found damaged, and nothing explains that yet. So beside an iPhone only what somebody asks for is written */
    HANDLE h = FindFirstFileW(L"\\UH*", &r);
    if (h == INVALID_HANDLE_VALUE) continue;
    do if (r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) logs_to_stick(r.cFileName); while (FindNextFileW(h, &r));
    FindClose(h);
  }
  return 0;
}

static int number_of(const wchar_t *name)              /* "view-0012.log" -> 12, anything else -1 */
{
  int n = 0;
  for (int i = 0; i < 5; i++) if (name[i] != L"view-"[i]) return -1;
  for (int i = 5; i < 9; i++) { if (name[i] < '0' || name[i] > '9') return -1; n = n * 10 + name[i] - '0'; }
  return n;
}

static void log_start(void)
{
  WIN32_FIND_DATAW r;
  int last = 0;
  lock_init(&lk);
  mem = ihu_alloc(ROOM);
  wsprintfW(g_out, L"%sout", core->data);
  CreateDirectoryW(g_out, 0);
  wsprintfW(file, L"%s\\*", g_out);
  for (int pass = 0; pass < 2; pass++) {
    HANDLE h = FindFirstFileW(file, &r);
    if (h == INVALID_HANDLE_VALUE) break;
    do {
      int n = number_of(r.cFileName);
      if (n > last) last = n;
      const wchar_t *kept = L"start.log", *name = r.cFileName;      /* V60 0.8.2: the small program's own log stays; it keeps it short itself. It was deleted here at every start of the app, so nobody ever read it */
      while (*kept && *kept == *name) kept++, name++;
      if (!*kept && !*name) continue;
      if (pass && (n < 0 || n <= last - RUNS) && !(r.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) {      /* old logs */
        wsprintfW(file, L"%s\\%s", g_out, r.cFileName);
        DeleteFileW(file);
      }
    } while (FindNextFileW(h, &r));
    FindClose(h);
  }
  run = last = last % 9999 + 1;
  wsprintfW(file, L"%s\\view-%04d.log", g_out, last);
  out = CreateFileW(file, GENERIC_WRITE, FILE_SHARE_READ, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  started = mem != 0;
  HANDLE unit = LoadLibraryW(L"coredll.dll");
  void *(*fast)(void *, const void *, size_t) = unit ? GetProcAddressW(unit, L"memcpy") : 0;
  void *(*handler)(DWORD, void *) = unit ? GetProcAddressW(unit, L"AddVectoredExceptionHandler") : 0;
  if (fast) copy_fast = fast;
  if (handler) handler(1, on_crash);
  WORD t[8] = { 0 };
  GetLocalTime(t);
  if (core->shared_logs) applog_start(L"\\HDD3", core->shared_logs, L"view");
  LOG("[log] run %d, %04d-%02d-%02d %02d:%02d:%02d by the unit's clock; the numbers in front are seconds since the unit started", last, t[0], t[1], t[3], t[4], t[5], t[6]);
}
void core_start(const core_app *app)
{
  core = app;
  log_start();
  wake = CreateEventW(0, 0, 0, 0);
  thread_start("log", log_thread, 0, 0, 251);
  if (app->stick_logs) save = CreateEventW(0, 0, 0, 0);
  if (save) thread_start("stick", stick_thread, 0, 0, 252);
}

void log_sync(void)
{
  u32 to = put_at, t = GetTickCount();
  if (wake) SetEvent(wake);
  while ((int)(on_disk - to) < 0 && GetTickCount() - t < 1000) Sleep(2);
}

/* ---- small things that need the log ---- */
__attribute__((noinline)) void touch_stack(int pages)
{
  char page[3800];
  page[0] = page[3799] = (char)pages;
  __asm__ volatile("" : : "r"(page) : "memory");       /* or the compiler keeps only the two bytes */
  if (pages > 1) touch_stack(pages - 1);
  __asm__ volatile("" : : "r"(page) : "memory");       /* not a tail call */
}

void *(*copy_fast)(void *, const void *, size_t) = memcpy;

HANDLE thread_start(const char *name, DWORD (*fn)(void *), void *arg, DWORD stack, int priority)
{
  DWORD id = 0;
  HANDLE th = CreateThread(0, stack, fn, arg, stack ? 0x10000 /* STACK_SIZE_PARAM_IS_A_RESERVATION */ : 0, &id);
  if (!th) { LOGE("[thread] %s cannot be started, error %u", name, GetLastError()); return 0; }
  static int (*set)(HANDLE, int);
  if (!set) { HANDLE unit = LoadLibraryW(L"coredll.dll"); if (unit) set = GetProcAddressW(unit, L"CeSetThreadPriority"); }
  int ok = priority != 251 && set ? set(th, priority) : 1;
  LOGD("[thread] %s: %x, priority %d%s", name, id, priority, ok ? "" : " refused");
  return th;
}

HANDLE dll_load(const char *name)
{
  wchar_t w[80];
  int i = 0;
  for (; name[i] && i < 79; i++) w[i] = (wchar_t)name[i];
  w[i] = 0;
  HANDLE h = LoadLibraryW(w);
  if (h) LOGD("[dll] %s loaded", name); else LOGE("[dll] %s cannot be loaded, error %u", name, GetLastError());
  return h;
}

void *dll_function(HANDLE dll, const char *name)
{
  wchar_t w[220];
  int i = 0;
  if (!dll) return 0;
  for (; name[i] && i < 219; i++) w[i] = (wchar_t)name[i];
  w[i] = 0;
  void *p = GetProcAddressW(dll, w);
  if (!p) LOGE("[dll] there is no %s", name);
  return p;
}
