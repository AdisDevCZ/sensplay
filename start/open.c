/* open.c - asks QtArbiter to open an app: IPI_QtArbiter::RequestActivateQtApplication(NString id, int), which takes the text apart itself.
 * From Nordlys (src/start/open.c, GPL 2); how it is done is from SPAppstore, core/platform/unit_ihu.c, by aaayd */
#include "../boot.h"
#include "service.h"

static volatile int busy;
static int (*activate)(void *, int);
static void *(*text)(void *, const wchar_t *);
static void *(*instance)(void);
static void (*make)(void *);
static u32 text_of_theirs[16];                         /* an NString, with more room than it takes */
static DWORD ask(void *unused)                         /* the call waits for the other side, however long that takes */
{
  (void)unused;
  int e = activate(text_of_theirs, 0);
  BOOT_LOG("[start] the unit's answer: %d (0 is good)", e);
  busy = 0;
  return 0;
}
int open_busy(void) { return busy; }
int open_ready(void)
{
  if (activate) return 1;
  HANDLE s = LoadLibraryW(L"NStandardLib.dll"), i = LoadLibraryW(L"IPILib.dll");
  if (!s || !i) { BOOT_LOGE("[start] the unit's libraries cannot be loaded, error %u", GetLastError()); return 0; }
  instance = (void *(*)(void))GetProcAddressW(i, L"?GetInstance@IPI_ExternalInterface@@KAPAV1@XZ");
  make = (void (*)(void *))GetProcAddressW(i, L"??_FIPI_ExternalInterface@@QAAXXZ");
  text = (void *(*)(void *, const wchar_t *))GetProcAddressW(s, L"??0NString@@QAA@PB_W@Z");
  int (*fn)(void *, int) = (int (*)(void *, int))GetProcAddressW(i, L"?RequestActivateQtApplication@IPI_QtArbiter@@SA?AW4IPI_RESULT@@VNString@@H@Z");
  if (!instance || !make || !text || !fn) { BOOT_LOGE("[start] the unit's libraries lack a function"); return 0; }
  activate = fn;
  return 1;
}
int open_app(const wchar_t *id)
{
  static u32 interface_of_theirs[512];                 /* 0x600 bytes are enough for it */
  if (busy || !open_ready()) return 0;
  if (!instance()) make(interface_of_theirs);          /* without it the call would end this program */
  if (!instance()) { BOOT_LOGE("[start] the unit's libraries do not get ready"); return 0; }
  text(text_of_theirs, id);
  busy = 1;
  HANDLE th = CreateThread(0, 0, ask, 0, 0, 0);
  if (!th) { busy = 0; return 0; }
  CloseHandle(th);
  return 1;
}
