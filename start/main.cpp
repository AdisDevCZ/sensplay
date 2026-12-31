/* main.cpp - CarPlayV60Start.exe, which the unit starts by itself if "Start s autem" is on: see service.c and ../boot.h. From Nordlys (src/start/main.cpp, GPL 2), changed for this app.
 *
 * The unit waits for such a program to report, and opens no window of the app before that (seen on a 3.2 with SensusCarPlay 1.0.0). Its Qt does it when a QCoreApplication is made from the
 * command line that the unit has given, and when that one's loop runs: as in SPAppstore, view/svc_qt.cpp, by aaayd. So the first thread is Qt's, and the work is on another one.
 *
 * V60: started with the word "probe" it does nothing of that. It only says that it could be loaded in this unit, and whether the unit has what open.c needs: the app asks this before it
 * lets the unit start the program by itself. */
#include <ihu/ihu.h>
#include "../args.h"
#include "../boot.h"
#include "service.h"

class QCoreApplication {
public:
  QCoreApplication(int &argc, char **argv, int flags);
  static int exec();
};
inline void *operator new(unsigned int, void *p) { return p; }
void operator delete(void *) noexcept {}
void operator delete(void *, unsigned int) noexcept {}

extern "C" { wchar_t g_base[260], g_data[300]; }

/* ---- its log: data\out\start.log, a line at a time. Few are written ---- */
enum { LOG_MOST = 65536, LINE_ROOM = 400 };
static HANDLE log_file = INVALID_HANDLE_VALUE;
extern "C" void log_line(int level, const char *f, ...)
{
  char line[LINE_ROOM];
  DWORD put;
  if (log_file == INVALID_HANDLE_VALUE) return;
  int n = fmt(line, sizeof line, "%u %s", GetTickCount(), level == 0 ? "ERROR " : "");
  va_list ap;
  va_start(ap, f);
  n += fmt_v(line + n, (int)sizeof line - n - 2, f, ap);
  va_end(ap);
  line[n++] = '\r'; line[n++] = '\n';
  WriteFile(log_file, line, (DWORD)n, &put, 0);
  FlushFileBuffers(log_file);
}
static void log_open(void)
{
  wchar_t path[340];
  wsprintfW(path, L"%sout", g_data);
  CreateDirectoryW(path, 0);
  wsprintfW(path, L"%sout\\start.log", g_data);
  for (int how = OPEN_ALWAYS;; how = CREATE_ALWAYS) {
    log_file = CreateFileW(path, GENERIC_WRITE, FILE_SHARE_READ, 0, how, FILE_ATTRIBUTE_NORMAL, 0);
    if (log_file == INVALID_HANDLE_VALUE) return;
    if (how == CREATE_ALWAYS || GetFileSize(log_file, 0) < LOG_MOST) break;
    CloseHandle(log_file);
  }
  SetFilePointer(log_file, 0, 0, FILE_END);
}

static DWORD work(void *unused)
{
  enum { EACH_MS = 1000 };
  (void)unused;
  for (;; Sleep(EACH_MS)) {
    service_look();
    if (service_ends()) { BOOT_LOG("[start] an update of the app waits: this program makes room"); TerminateProcess((HANDLE)66, 0); }      /* CE's number for this process */
  }
}
static bool is_probe()
{
  const wchar_t *c = ihu_cmdline, *word = L"probe";
  if (!c) return false;
  while (*c == L' ') c++;
  for (; *word; word++, c++) if (*c != *word) return false;
  return !*c || *c == L' ';
}

extern "C" int ihu_main(void)
{
  static prog_args args;
  int n = (int)GetModuleFileNameW(0, g_base, 260);     /* ...\0x0000009C\app\CarPlayV60Start.exe */
  for (int slashes = 0; n > 0; n--) if (g_base[n - 1] == L'\\' && ++slashes == 2) break;
  g_base[n] = 0;
  wsprintfW(g_data, L"%sdata\\", g_base);
  if (is_probe()) {                                    /* 42: it loads here; 43: and the unit has what is needed to open the app */
    log_open();
    int ready = open_ready();
    BOOT_LOG("[start] ==== " APP_NAME " " APP_VERSION ", asked by the app whether it loads: yes; the unit's libraries: %s", ready ? "all there" : "NOT as expected");
    TerminateProcess((HANDLE)66, (UINT)(42 + ready));    /* said to the unit in so many words: the app reads it as this program's last word */
    return 42 + ready;
  }
  if (!boot_marked(BOOT_WELL)) boot_line(0);           /* before anything else, also before the log: see boot.h */
  log_open();
  args_get(&args);
  BOOT_LOG("[start] ==== " APP_NAME " " APP_VERSION ", started by the unit, %d arguments", args.argc - 1);
  int does = service_begin();
  if (does) { HANDLE th = CreateThread(0, 0, work, 0, 0, 0); if (th) CloseHandle(th); else BOOT_LOGE("[start] no thread, error %u", GetLastError()); }
  alignas(8) static unsigned char app[1024];           /* a QCoreApplication, with more room than it takes */
  new (app) QCoreApplication(args.argc, args.argv, 0x050100);
  int rc = QCoreApplication::exec();                   /* if there is nothing to do as well: the unit expects a program that it has started to stay */
  BOOT_LOG("[start] the unit has ended us: %d", rc);
  return rc;
}
