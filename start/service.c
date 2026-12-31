/* service.c - opens CarPlay V60 after the unit has started. boot.h says how the unit comes to start this program, and what happens if that goes wrong.
 * From Nordlys (src/start/service.c, GPL 2), changed for this app.
 *
 * It asks QtArbiter, the unit's app manager, for the app, as Homebrew does for its "Start with car" (SPAppstore, by aaayd). Not before the
 * home screen is up, never over the reversing camera or a call, and not if the app is open already. No command goes to the car. */
#include "../boot.h"
#include "service.h"

enum { BOOT_MS = 180000, OPEN_MS = 75000 };            /* since the unit was switched on: a run that begins later was not started with the unit, but because somebody opens the app; the home screen is up by then */
enum { LATEST_MS = 600000 };                           /* after ten minutes the driver does not wait for it any more */
enum { CLEAR_MS = 4000 };                              /* so long the camera or a call has to be over */
enum { COMES_MS = 25000, ASKS_MOST = 2 };              /* so long the app may take to open. In cars ten seconds were seen while the unit starts */
enum { GOOD_MS = 20000 };                              /* a run that has gone on for so long was a good one */
#define OUR_ID L"0x0000009c"
#define STICKS L"\\UH*"
#define UPDATE L"\\HDD3\\homebrew\\Store\\qta\\0x0000009C.zip"      /* Homebrew puts it there for QtArbiter */

static struct { u32 began, asked_at, busy_at; int opens, well, counted, asks, seen, was_shut, first_update; FILETIME update; } my;

static int app_is_open(void)
{
  static void (*clear)(DWORD);
  if (!clear) { HANDLE unit = LoadLibraryW(L"coredll.dll"); clear = unit ? (void (*)(DWORD))GetProcAddressW(unit, L"SetLastError") : 0; }
  if (!clear) return 0;                                /* an old error would look like an open app */
  clear(0);
  HANDLE h = CreateEventW(0, 1, 0, BOOT_EVENT);
  int is = h && GetLastError() == 183;
  if (h) CloseHandle(h);
  return is;
}
static int stick_says_no(void)
{
  WIN32_FIND_DATAW f, inside;
  wchar_t path[320];
  int no = 0;
  HANDLE h = FindFirstFileW(STICKS, &f);
  if (h == INVALID_HANDLE_VALUE) return 0;
  do {
    if (!(f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) || f.cFileName[2] < '0' || f.cFileName[2] > '9') continue;
    wsprintfW(path, L"\\%s\\CarPlayV60-off*", f.cFileName);
    HANDLE in = FindFirstFileW(path, &inside);
    if (in != INVALID_HANDLE_VALUE) { no = 1; FindClose(in); }
  } while (!no && FindNextFileW(h, &f));
  FindClose(h);
  return no;
}
int service_begin(void)
{
  u32 up = GetTickCount();
  int bad = boot_marked(BOOT_TRY) - 1;
  memset(&my, 0, sizeof my);
  my.began = up; my.first_update = 1;
  if (!boot_marked(BOOT_ON)) { BOOT_LOG("[start] it is not wanted"); boot_line(0); return 0; }
  my.well = boot_marked(BOOT_WELL) != 0;
  if (!my.well && !boot_line(0)) BOOT_LOGE("[start] the line cannot be put to sleep");      /* first of all: whatever goes wrong from here on is over with the next start */
  if (bad >= (my.well ? BOOT_BAD_WELL : BOOT_BAD_MOST)) { BOOT_LOGE("[start] the last %d starts did not go well: it goes off", bad); boot_set(0); return 0; }
  if (stick_says_no()) { BOOT_LOG("[start] the USB stick says no: it goes off"); boot_set(0); return 0; }
  if (!boot_mark(BOOT_TRY, (bad < 0 ? 0 : bad) + 1)) { BOOT_LOGE("[start] nothing can be noted, so nothing is done"); boot_line(0); return 0; }
  my.counted = 1;
  my.opens = up < BOOT_MS;
  BOOT_LOG("[start] %u s after the unit was switched on: the app %s; %d starts did not go well before", up / 1000, my.opens ? "is to be opened" : "is opened by hand", bad < 0 ? 0 : bad);
  return 1;
}
static void open_it(u32 now)
{
  if (now < OPEN_MS || open_busy()) return;
  if (now > LATEST_MS) { BOOT_LOG("[start] the screen was not free for too long: the app is left closed"); my.opens = 0; return; }
  int busy = camera_or_call();
  /* V60: the app is never opened over the camera or a call. So it is not opened either while that cannot be told, and not at all with a DiPO.exe that is not this car's (Nordlys opens it then) */
  if (busy == CAMERA_NEVER) { BOOT_LOG("[start] what is on the screen cannot be told with this DiPO.exe: the app is left closed"); my.opens = 0; return; }
  if (busy) { if (!my.busy_at) BOOT_LOG("[start] %s: it is waited for", busy == CAMERA_UNKNOWN ? "what is on the screen cannot be told yet" : "the camera or a call has the screen"); my.busy_at = now | 1; return; }
  if (my.busy_at && now - my.busy_at < CLEAR_MS) return;
  if (my.asked_at && now - my.asked_at < COMES_MS) return;
  if (my.asks >= ASKS_MOST) { BOOT_LOGE("[start] the app does not open"); my.opens = 0; if (my.well) { my.well = 0; boot_mark(BOOT_WELL, 0); boot_line(0); } return; }
  my.asks++; my.asked_at = now | 1;
  BOOT_LOG("[start] the unit is asked to open the app, %u s after it was switched on: %s", now / 1000, open_app(OUR_ID) ? "sent" : "that cannot be done");
}
void service_look(void)
{
  u32 now = GetTickCount();
  int is = app_is_open();
  if (stick_says_no()) { if (my.opens || my.counted) { BOOT_LOG("[start] the USB stick says no: it goes off"); boot_set(0); my.opens = my.counted = 0; } return; }      /* V60: also a stick that comes later */
  if (!is) my.was_shut = 1;
  if (is && (my.opens || !my.seen)) {
    if (!my.seen) BOOT_LOG("[start] the app is open%s", my.asks ? ", as we have asked" : "");
    my.seen = 1; my.opens = 0;                         /* one that is closed afterwards stays closed */
    if (!my.well && my.was_shut) {                     /* it has opened beside this program: so that is not in its way */
      my.well = boot_mark(BOOT_WELL, 1) && boot_line(1);
    }
  }
  if (my.counted && (my.well || my.seen) && now - my.began >= GOOD_MS) { my.counted = 0; boot_mark(BOOT_TRY, 0); BOOT_LOG("[start] this start was a good one"); }
  if (my.opens) open_it(now);
}
int service_ends(void)
{
  WIN32_FIND_DATAW f;
  HANDLE h = FindFirstFileW(UPDATE, &f);
  int is = h != INVALID_HANDLE_VALUE, first = my.first_update;
  if (is) FindClose(h); else memset(&f.ftLastWriteTime, 0, sizeof f.ftLastWriteTime);
  int new_one = is && !first && memcmp(&f.ftLastWriteTime, &my.update, sizeof my.update);      /* one that lay there from the beginning is an old one */
  my.first_update = 0; my.update = f.ftLastWriteTime;
  return new_one;
}
