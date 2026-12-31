/* boot.c - the switch "Start s autem", see boot.h. From Nordlys (src/view/boot.c, GPL 2), changed for this app */
#include "boot.h"

enum { ROOM = 340, MANIFEST_MOST = 32768, TRIES = 10, TRY_MS = 50 };
volatile int boot_state;

static wchar_t *in_data(wchar_t *to, const wchar_t *mark) { wsprintfW(to, L"%s%s", g_data, mark); return to; }
int boot_marked(const wchar_t *mark)
{
  wchar_t path[ROOM];
  HANDLE h = CreateFileW(in_data(path, mark), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (h == INVALID_HANDLE_VALUE) return 0;
  int n = (int)GetFileSize(h, 0);
  CloseHandle(h);
  return n < 0 ? 1 : 1 + n;
}
int boot_mark(const wchar_t *mark, int bytes)
{
  static const char ones[] = "1111";
  wchar_t path[ROOM];
  DWORD put = 0;
  in_data(path, mark);
  if (!bytes) { DeleteFileW(path); return 1; }
  if (bytes > (int)sizeof ones - 1) bytes = sizeof ones - 1;
  HANDLE h = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
  if (h == INVALID_HANDLE_VALUE) return 0;
  int ok = WriteFile(h, ones, (DWORD)bytes, &put, 0) && put == (DWORD)bytes && FlushFileBuffers(h);
  CloseHandle(h);
  return ok;
}

static u8 all[MANIFEST_MOST];
static int find_line(u32 n)                            /* where its first letter is; 0: there is none. The manifest is UTF-16 */
{
  static const char line[] = "erviceProcessName1 = \"" BOOT_PROGRAM "\"";
  for (u32 at = 2; at + 2 * sizeof line <= n; at += 2) {
    u32 i = 0;
    if ((all[at] != 'S' && all[at] != ';') || all[at + 1] || all[at - 2] != '\n' || all[at - 1]) continue;
    while (line[i] && all[at + 2 + 2 * i] == (u8)line[i] && !all[at + 3 + 2 * i]) i++;
    if (!line[i]) return (int)at;
  }
  return 0;
}
int boot_line(int on)
{
  wchar_t path[ROOM];
  DWORD n = 0;
  wsprintfW(path, L"%sapp\\ManifestFile.ini", g_base);
  HANDLE h = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  int read = h != INVALID_HANDLE_VALUE && ReadFile(h, all, sizeof all, &n, 0);
  if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
  int at = read ? find_line(n) : 0, ok = 0;
  if (!at) { if (read && !on) return 1; BOOT_LOGE("[start] the manifest has no line of ours"); return 0; }
  u8 now[2] = { on ? 'S' : ';', 0 };
  if (all[at] == now[0]) return 1;
  for (int i = 0; i < TRIES && !ok; i++) {             /* somebody may be reading it */
    if (i) Sleep(TRY_MS);
    h = CreateFileW(path, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
    if (h == INVALID_HANDLE_VALUE) continue;
    ok = SetFilePointer(h, at, 0, FILE_BEGIN) == (DWORD)at && WriteFile(h, now, sizeof now, &n, 0) && n == sizeof now && FlushFileBuffers(h);
    CloseHandle(h);
  }
  BOOT_LOG("[start] from its next start on the unit %s us by itself%s", on ? "starts" : "does not start", ok ? "" : ": NO, the manifest could not be changed");
  return ok;
}
int boot_set(int on)
{
  if (!on) {
    if (!boot_line(0)) return 0;
    boot_mark(BOOT_TRY, 0); boot_mark(BOOT_WELL, 0); boot_mark(BOOT_ON, 0);
    return !boot_marked(BOOT_ON);
  }
  boot_mark(BOOT_TRY, 0); boot_mark(BOOT_WELL, 0);
  if (boot_mark(BOOT_ON, 1) && boot_line(1)) return 1;
  boot_mark(BOOT_ON, 0);
  return 0;
}

#ifndef V60_START                                      /* ---- only in the app ---- */
/* V60. Before the unit is ever told to start the small program by itself, the app starts it once with the word "probe": it then only says that it could be loaded here (a program that needs something
 * the unit does not have is not started at all, and the unit would wait for it at every start), and whether the unit has the libraries with which the app is opened. */
enum { PROBE_MS = 8000, PROBE_LOADS = 42, PROBE_READY = 43 };
static int probe(void)
{
  wchar_t exe[ROOM], word[8] = L"probe";
  PROCESS_INFORMATION pi;
  DWORD code = 0;
  HANDLE unit = LoadLibraryW(L"coredll.dll");          /* asked for by name: an app that needs what is not there does not start */
  BOOL (*create)(LPCWSTR, LPWSTR, void *, void *, BOOL, DWORD, void *, LPCWSTR, void *, PROCESS_INFORMATION *) = unit ? (BOOL (*)(LPCWSTR, LPWSTR, void *, void *, BOOL, DWORD, void *, LPCWSTR, void *, PROCESS_INFORMATION *))GetProcAddressW(unit, L"CreateProcessW") : 0;
  BOOL (*ended)(HANDLE, DWORD *) = unit ? (BOOL (*)(HANDLE, DWORD *))GetProcAddressW(unit, L"GetExitCodeProcess") : 0;
  if (!create || !ended) { BOOT_LOGE("[start] the unit cannot start a program for us"); return 0; }
  wsprintfW(exe, L"%sapp\\%s", g_base, BOOT_PROGRAM_W);
  memset(&pi, 0, sizeof pi);
  if (!create(exe, word, 0, 0, 0, 0, 0, 0, 0, &pi)) { BOOT_LOGE("[start] the small program does not load in this unit, error %u", GetLastError()); return 0; }
  int over = WaitForSingleObject(pi.hProcess, PROBE_MS) == 0 && ended(pi.hProcess, &code);
  CloseHandle(pi.hProcess); if (pi.hThread) CloseHandle(pi.hThread);
  BOOT_LOG("[start] the small program was tried: %s", !over ? "it did not end in time" : code == PROBE_READY ? "it loads, and the unit has what it needs" : code == PROBE_LOADS ? "it loads, but the unit lacks what it needs" : "it ended in another way");
  return over && code == PROBE_READY;
}

static volatile int tapped_to = -1;                    /* the switch as it was tapped last, -1: that is done */
static DWORD boot_thread(void *unused)
{
  int to;
  (void)unused;
  while ((to = tapped_to) >= 0) {
    BOOT_LOG("[start] the switch: %s", to ? "on" : "off");
    if (to) { boot_state = BOOT_ASKS; if (!probe()) { boot_set(0); boot_state = BOOT_NO_PROGRAM; __sync_bool_compare_and_swap(&tapped_to, to, -1); continue; } }
    int ok = boot_set(to);
    if (!ok) BOOT_LOGE("[start] it stays as it was");
    boot_state = ok ? to ? BOOT_IS_ON : BOOT_OFF : boot_marked(BOOT_ON) ? BOOT_IS_ON : BOOT_NOT;
    __sync_bool_compare_and_swap(&tapped_to, to, -1);  /* a tap meanwhile counts as well */
  }
  return 0;
}
void boot_turn(int on)
{
  int before = tapped_to;
  tapped_to = on != 0;
  if (before >= 0) return;                             /* the thread is still there */
  HANDLE th = CreateThread(0, 0, boot_thread, 0, 0, 0);
  if (th) CloseHandle(th); else tapped_to = -1;
}
static HANDLE sign;                                    /* start/service.c looks for it. The unit takes it back when this program ends, however it does */
static DWORD open_thread(void *unused)
{
  (void)unused;
  if (!boot_marked(BOOT_ON)) { boot_line(0); return 0; }
  /* The app opens, and the last starts were bad: that program did not live to see it, or it was in the way */
  if (!boot_marked(BOOT_WELL) && boot_marked(BOOT_TRY) > BOOT_BAD_MOST) {
    BOOT_LOGE("[start] the unit started us by itself %d times and it did not go well: that goes off", BOOT_BAD_MOST);
    boot_state = boot_set(0) ? BOOT_GAVE_UP : BOOT_IS_ON;
    return 0;
  }
  boot_state = boot_line(1) ? BOOT_IS_ON : BOOT_NOT;   /* an update brings a new manifest, with the line asleep */
  return 0;
}
void boot_open(void)
{
  if (sign) return;
  sign = CreateEventW(0, 1, 0, BOOT_EVENT);
  HANDLE th = CreateThread(0, 0, open_thread, 0, 0, 0);
  if (th) CloseHandle(th);
}
#endif
