/* menuicon.c - 0.8.0: the app's two icons in the car's own menu of apps.
 *
 * The menu does not take them from the app's folder. The install file puts a copy of app_pane.png at \SD\Qt\APPICON\<id>001.png and of icon.png at \SD\Qt\OTAICON\<id>001.png
 * (carplay-core/ihu/vbf.py; the store for apps does the same, aaayd/SPAppstore, core/store/install.c copy_icon). In a car, 0.7.2 had an empty square in the menu after the unit's
 * next start (1 January 2027), and nobody knows whether the file was gone or the menu did not read it. So at each start the log says for both whether the file is there, how long
 * it is and whether it is the package's, which only reads.
 * And if the driver has turned that on (off as the app comes, never run in a car): an icon that is NOT THERE is put there again, as a copy of the package's. A file that is there is
 * never opened for writing, whatever is in it: CREATE_NEW fails on it. Nothing else in those folders is touched, and no other name than this app's own is ever made.
 * That the files are these and who writes them was also read out of the unit's programs by pengee (github.com/pengee/sensus-ihu-architecture; notes only, nothing of it is here). */
#include "menuicon.h"
#include "carplay_core.h"
#include "util.h"

enum { MOST = 65536, ICON_SAME = 1, ICON_OTHER, ICON_NONE, ICON_PUT, ICON_UNKNOWN, NO_FILE = 2, NO_PATH = 3 };      /* the last two: what GetLastError says of a file that is not there */
static u8 ours[MOST], theirs[MOST];

static int whole(const wchar_t *path, u8 *to, DWORD *err)      /* its bytes, -1: it cannot be opened (*err says why), -2: too long or not read */
{
  DWORD got = 0;
  HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
  if (f == INVALID_HANDLE_VALUE) { *err = GetLastError(); return -1; }
  DWORD size = GetFileSize(f, 0);
  int ok = size <= MOST && ReadFile(f, to, size, &got, 0) && got == size;
  CloseHandle(f);
  return ok ? (int)size : -2;
}

static int put_new(const wchar_t *folder, const wchar_t *path, const u8 *from, DWORD n)
{
  DWORD done = 0;
  CreateDirectoryW(folder, 0);                         /* fails if it is there, which is as it should be */
  HANDLE f = CreateFileW(path, GENERIC_WRITE, 0, 0, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, 0);      /* CREATE_NEW: never over a file that is there */
  if (f == INVALID_HANDLE_VALUE) return 0;
  int ok = WriteFile(f, from, n, &done, 0) && done == n;
  CloseHandle(f);
  if (!ok) DeleteFileW(path);                          /* ours alone: it was made just now. Half a picture would be worse than none */
  return ok;
}

int menu_icons(const wchar_t *base, int fill)
{
  static const struct { const wchar_t *kind, *file; } ICON[2] = { { L"APPICON", L"app_pane.png" }, { L"OTAICON", L"icon.png" } };
  wchar_t path[340], folder[64], name[24];
  int said = 0, n = 0, from;
  while (base[n]) n++;
  for (from = n - 1; from > 0 && base[from - 1] != L'\\'; ) from--;      /* the folder's name is the app's number: 0x0000009C */
  if (n - from != 11 || base[from] != L'0' || (base[from + 1] | 32) != L'x') { LOG("[icon] the app's folder is not named by its number: the menu's icons are not looked at"); return ICON_UNKNOWN * 11; }
  for (int i = 0; i < 10; i++) { wchar_t c = base[from + i]; name[i] = i > 1 && c >= L'a' && c <= L'f' ? c - 32 : c; }      /* as the unit writes it: 0x, then capitals */
  name[1] = L'x'; name[10] = 0;
  for (int i = 0; i < 2; i++) {
    DWORD err = 0;
    int is;
    wsprintfW(path, L"%sapp\\%s", base, ICON[i].file);
    int own = whole(path, ours, &err);
    wsprintfW(folder, L"\\SD\\Qt\\%s", ICON[i].kind);
    wsprintfW(path, L"%s\\%s001.png", folder, name);
    int there = whole(path, theirs, &err);
    if (there >= 0) {
      int same = own == there;
      for (int k = 0; same && k < there; k++) same = ours[k] == theirs[k];
      is = own < 0 ? ICON_UNKNOWN : same ? ICON_SAME : ICON_OTHER;
      LOG("[icon] %S for the car's menu: there, %d bytes, %s", ICON[i].kind, there, own < 0 ? "and the package's own could not be read" : same ? "the same as the package's" : "not the package's");
    } else if (there == -1 && (err == NO_FILE || err == NO_PATH)) {
      is = ICON_NONE;
      if (!fill || own <= 0) LOG("[icon] %S for the car's menu: NOT THERE%s", ICON[i].kind, own <= 0 ? ", and the package's own could not be read" : fill ? "" : ". Left so: putting it there again is not turned on");
      else if (put_new(folder, path, ours, (DWORD)own)) { is = ICON_PUT; LOG("[icon] %S for the car's menu: NOT THERE. Put there again from the package, %d bytes; the menu may show it only after the unit's next start", ICON[i].kind, own); }
      else LOGE("[icon] %S for the car's menu: NOT THERE, and it could not be put there: error %u", ICON[i].kind, (unsigned)GetLastError());
    } else {
      is = ICON_UNKNOWN;
      LOG("[icon] %S for the car's menu: it cannot be read (%s, error %u): left alone", ICON[i].kind, there == -1 ? "not opened" : "too long or cut short", (unsigned)err);
    }
    said = said * 10 + is;
  }
  return said;
}
