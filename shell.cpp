/* CarPlay V60: carplay-core/example/shell.cpp, and marked with V60 what was added: the car's values, what the page has chosen, and the tab in CarPlay that leads home.
 *
 * shell.cpp - the app's dealings with the unit's HMI: where on the screen it may draw, and when. Also what goes
 * between the page (qml/) and the rest: the buttons, and how things stand.
 *
 * From SPAppstore, view/shell.cpp, by way of SensusAuto and SensusMirror. The sequence follows sls13n's sensus-sdk.
 *
 * Built with ihu/toolchain.py and no Qt headers, so the object that receives Qt signals has its
 * meta-object written out by hand below (what moc would generate for a class with a signal and seven slots). */
#include "view.h"
#include "car.h"
#include "dial.h"
#include "song.h"
#include "boot.h"
#include "menuicon.h"

/* ---- meta-object of ViewShell ------------------------------------------------ */

static const struct {
  QByteArrayData data[10];
  char chars[71];
} shell_strings = {
  { /* offset = where the text starts, counted from its own entry */
    { -1, 9, 0, 10 * 16 - 0 * 16 + 0 },       /* 0 "ViewShell" */
    { -1, 6, 0, 10 * 16 - 1 * 16 + 10 },      /* 1 "onWill" */
    { -1, 0, 0, 10 * 16 - 2 * 16 + 17 },      /* 2 "" */
    { -1, 5, 0, 10 * 16 - 3 * 16 + 18 },      /* 3 "onDid" */
    { -1, 7, 0, 10 * 16 - 4 * 16 + 24 },      /* 4 "onFrame" */
    { -1, 6, 0, 10 * 16 - 5 * 16 + 32 },      /* 5 "onFull" */
    { -1, 9, 0, 10 * 16 - 6 * 16 + 39 },      /* 6 "onCommand" */
    { -1, 6, 0, 10 * 16 - 7 * 16 + 49 },      /* 7 "onDraw" */
    { -1, 4, 0, 10 * 16 - 8 * 16 + 56 },      /* 8 "came" */
    { -1, 9, 0, 10 * 16 - 9 * 16 + 61 },      /* 9 "onPicture" */
  },
  "ViewShell\0onWill\0\0onDid\0onFrame\0onFull\0onCommand\0onDraw\0came\0onPicture"
};

static const unsigned shell_data[] = {
  7,        /* revision */
  0,        /* class name */
  0, 0,     /* class info */
  8, 14,    /* methods: count, offset */
  0, 0,     /* properties */
  0, 0,     /* enums */
  0, 0,     /* constructors */
  0,        /* flags */
  1,        /* signal count */
  /* the signal, which has to be first: name, argc, parameters, tag, flags (public signal) */
  8, 0, 54, 2, 0x06,
  /* slots: the same, flags (public slot) */
  1, 0, 55, 2, 0x0a,
  3, 0, 56, 2, 0x0a,
  4, 0, 57, 2, 0x0a,
  5, 0, 58, 2, 0x0a,
  6, 0, 59, 2, 0x0a,
  7, 0, 60, 2, 0x0a,
  9, 0, 61, 2, 0x0a,
  /* parameters: return type only (QMetaType::Void) */
  43, 43, 43, 43, 43, 43, 43, 43,
  0
};

/* 0.6. Five functions of Qt that no version of this app has used in this car. Named in the program's list of imports, a single one that the unit's Qt lacks would keep the whole app from starting.
 * So they are asked for by name once it runs: what is missing turns off only what needs it (lateKeys, lateWords for the page), and the log says which. */
static struct {
  void *(*variant)(void *room, const QString *words);  /* QVariant::QVariant(const QString &) */
  void (*filter)(QObject *of, QObject *filter);        /* QObject::installEventFilter */
  int (*type)(const QEvent *);                         /* QEvent::type */
  int (*key)(const QKeyEvent *);                       /* QKeyEvent::key */
  int (*repeat)(const QKeyEvent *);                    /* QKeyEvent::isAutoRepeat: a bool, so only its lowest byte counts */
} late;
static void load_late()
{
  static const struct { void **slot; const wchar_t *dll, *name; } all[] = {
    { (void **)&late.variant, L"Qt5Core.dll", L"??0QVariant@@QAA@ABVQString@@@Z" },
    { (void **)&late.filter, L"Qt5Core.dll", L"?installEventFilter@QObject@@QAAXPAV1@@Z" },
    { (void **)&late.type, L"Qt5Core.dll", L"?type@QEvent@@QBA?AW4Type@1@XZ" },
    { (void **)&late.key, L"Qt5Gui.dll", L"?key@QKeyEvent@@QBAHXZ" },
    { (void **)&late.repeat, L"Qt5Gui.dll", L"?isAutoRepeat@QKeyEvent@@QBA_NXZ" },
  };
  for (unsigned i = 0; i < sizeof all / sizeof all[0]; i++) {
    HANDLE m = LoadLibraryW(all[i].dll);               /* loaded already: this only finds it */
    *all[i].slot = m ? GetProcAddressW(m, all[i].name) : 0;
    if (!*all[i].slot) LOGE("[view] %S has no %S: what needs it stays off", all[i].dll, all[i].name);
  }
}

class ViewShell;
static void shell_static_metacall(QObject *o, QMetaObject::Call c, int id, void **a);
static QMetaObject shell_meta = { { 0 /* QObject's, set at start */, &shell_strings, shell_data, shell_static_metacall, 0, 0 } };

/* ---- the collapsed tile ----------------------------------------------------------- */

/* What the home screen shows while the app's tile is collapsed, or another app is in it, is what the app itself
 * registers: a name and a picture (QIVIBuiltInSystemUI::registerAppDescriptions). The manifest's icons are for the
 * menu. The unit draws the last description over the open app too, so there it has to be empty. (As in sls13n's
 * sensus-capture, MIT licence, whose tile shows both on a car.)
 * The three strings are passed as addresses, and the function called destroys them. Each text has room for 63 bytes. */
typedef void (*register_fn)(void *ui, void *name, void *spoken, void *picture, int slider, unsigned, unsigned, unsigned, int);
static register_fn register_app;
static wchar_t tile_picture[320];

static void put_text(void *at, const wchar_t *s) { new (at) QString(QString::fromWCharArray((const ushort_t *)s, (int)ihu_wcslen(s))); }

static void describe(QIVIBuiltInSystemUI *ui, bool collapsed)
{
  void *text[3];
  if (!register_app) return;
  put_text(&text[0], collapsed ? L"" APP_NAME : L"");
  put_text(&text[1], L"");
  put_text(&text[2], collapsed ? tile_picture : L"");
  register_app(ui, &text[0], &text[1], &text[2], 0, 0, 0, 0, 0);
  LOG("[view] tile: %s", collapsed ? "name and picture given" : "cleared, the app is open");
}

static bool same(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return *a == *b; }

/* Without anti-aliasing the unit has much less to draw. All apps so far have it on, so it may be that no window comes up without. Hence the
 * mark data\\plain-try, made when the window is first shown and gone with the first frame: a start that finds it has anti-aliasing on again,
 * and leaves the mark for all that follow. */
static bool plain;
static wchar_t plain_mark[300];
bool shell_plain()
{
  wsprintfW(plain_mark, L"%splain-try", g_data);
  plain = GetFileAttributesW(plain_mark) == 0xFFFFFFFFu;
  LOG("[view] anti-aliasing: %s", plain ? "off" : "on, as nothing was drawn without it");
  return plain;
}

/* ---- the handshake --------------------------------------------------------------- */

class ViewShell : public QObject {
public:
  QQuickView *const view;

  ViewShell(QQuickView *v, QIVIBuiltInSystemUI *ui)
    : QObject(0), view(v), sysui(ui), timer(0), ticks(0), changing(false), allowed(false), loaded(false), frames(0), blank(0), beat(0),
      described(0), beats(0), seen(0), shown(0), last() {}

  const QMetaObject *metaObject() const override { return &shell_meta; }
  void *qt_metacast(const char *name) override { return name && same(name, "ViewShell") ? this : QObject::qt_metacast(name); }
  int qt_metacall(QMetaObject::Call c, int id, void **a) override
  {
    id = QObject::qt_metacall(c, id, a);
    if (id < 0) return id;
    if (c == QMetaObject::InvokeMetaMethod) {
      if (id < 8) shell_static_metacall(this, c, id, a);
      id -= 8;
    }
    return id;
  }

  QObject *root() { return reinterpret_cast<QObject *>(view->rootObject()); }
  void set(const char *name, int v) { if (root()) root()->setProperty(name, QVariant(v)); }
  void text(const char *name, const unsigned short *t)
  {
    int n = 0;
    while (t[n]) n++;
    if (!root() || !late.variant) return;              /* without that function the page gets no texts from here: the line on the driver display does not need it */
    alignas(8) char room[sizeof(QVariant)];
    QString words = QString::fromWCharArray(t, n);
    QVariant *v = reinterpret_cast<QVariant *>(late.variant(room, &words));
    root()->setProperty(name, *v);
    v->~QVariant();
  }

  /* 0.6. The buttons on the steering wheel come as keys to the app that is on the screen (QtArbiter passes them on; OpenIHU's system notes). Which ones come, and when, is not known for this car: so each is
   * written into the log, the page shows the last one, and one of them can be taught to change between the home page and CarPlay. Nothing is kept from the unit: this always answers "not mine", so each
   * button does what it does anyway. */
  bool eventFilter(QObject *, QEvent *e) override
  {
    int type = late.type(e);
    if (type != QEvent::KeyPress && type != QEvent::KeyRelease) return false;
    QKeyEvent *k = reinterpret_cast<QKeyEvent *>(e);
    int code = late.key(k);
    if (late.repeat(k) & 0xFF) return false;
    if (keys_logged < 200) { keys_logged++; LOG("[key] %x %s", code, type == QEvent::KeyPress ? "down" : "up"); }
    if (type != QEvent::KeyPress || !code) return false;
    set("keyCode", code); set("keyCount", ++keys_seen);
    if (learning) { learning = 0; key_learnt = code; key_keep(code); set("keyLearnt", code); set("keyLearning", 0); LOG("[key] %x is the one that changes between home and CarPlay", code); }
    else if (key_on && code == key_learnt) set("keyTaps", ++key_taps);
    return false;
  }
  static int key_kept()
  {
    int v = 0;
    for (int i = 0; i < 4; i++) { static const wchar_t *const name[4] = { L"key-0", L"key-1", L"key-2", L"key-3" }; v |= car_kept(name[i], 0) << (8 * i); }
    return v;
  }
  static void key_keep(int v) { for (int i = 0; i < 4; i++) { static const wchar_t *const name[4] = { L"key-0", L"key-1", L"key-2", L"key-3" }; car_keep(name[i], v >> (8 * i) & 255); } }
  /* The HMI is about to change this app's place, or the user has begun to swipe to another pane: say "go
   * ahead" and stay on the screen, as Volvo's own apps do. onDid says how it ended. */
  void onWill()
  {
    LOG("[view] notifyWillSetWidgetState");
    changing = true; changing_at = GetTickCount();
    described = 0;                                     /* given anew after every change, as the unit may have shown another app */
    watch();
    sysui->reportWillSetWidgetStateCompleted(QIVIBuiltInSystemUI::PausingResultNoCapture);
  }

  /* the change is done: take the new place and report at once */
  void onDid()
  {
    LOG("[view] notifyDidSetWidgetState");
    changing = false; settled_at = GetTickCount();
    applyLayout();
    sysui->reportDidSetWidgetStateCompleted(QIVIBuiltInSystemUI::DrawingResultFirstDrawCompleted);
    watch();
  }

  /* A picture of the phone has been decoded: reason to draw the window again. In the window's thread. The mark goes first, so that a
   * picture which comes during this gives a signal of its own. */
  void onPicture()
  {
    __atomic_store_n(&coming, 0, __ATOMIC_SEQ_CST);
    if (shown && allowed && !screen_covered && seen != video_pictures) { seen = video_pictures; view->quickWindow()->update(); }
  }

  /* On the decoder's thread. One signal at a time is on its way: where the window is slower than the phone, it draws the newest picture. */
  void came() { if (!__atomic_exchange_n(&coming, 1, __ATOMIC_SEQ_CST)) QMetaObject::activate(this, &shell_meta, 0, 0); }

  void onFrame() { screen_swapped(); if (!frames++) { LOG("[view] first frame drawn"); if (plain) DeleteFileW(plain_mark); } }

  /* V60. Not while the unit is moving the app, as after the home button, nor right after it: then it is asked as soon as that is done, if the app is still in its tile */
  bool moving() { unsigned now = GetTickCount(); return (changing && now - changing_at < 3000) || now - settled_at < 300; }
  void onFull()
  {
    if (sysui && moving()) { if (!full_later) LOG("[view] full screen is to be asked for, once the unit has moved the app"); full_later = true; return; }
    full_later = false;
    LOG("[view] full screen asked for");
    if (sysui) sysui->requestFullScreenView();
  }

  /* command(int what, int value) of main.qml */
  void onCommand(void **a)
  {
    if (!a || !a[1] || !a[2]) return;
    int what = *(int *)a[1], v = *(int *)a[2];
    LOG("[view] command %d, %d", what, v);
    if (what == 66) { static int saved; saved++; if (saved <= 20 || saved % 20 == 0) LOG("[tap] a press that the unit took back at once counts as a tap: %d in this run", saved); }      /* 0.8.3 */
    if (what == 1) carplay_resize();
    else if (what == 2) carplay_show(v);
    else if (what == 3) carplay_press();
    else if (what == 4) dim_map(v);
    else if (what == 5) dim_way(v);
    else if (what == 48) dim_type(v);
    else if (what == 56) {                               /* 0.8.0: the part for developers. 10000 + the code opens it, 0 hides it. The code is no secret, the source is open: nothing behind it may harm a car whose driver opens it */
      int right = dev_code(v);
      if (right) car_keep(L"set-dev", 1); else if (v == 0) car_keep(L"set-dev", 0);
      set("dev", car_kept(L"set-dev", 0)); set("devSaid", right ? 1 : v ? 2 : 0);
      LOG("[view] the part for developers: %s", right ? "opened" : v ? "a wrong code" : "hidden");
    }
    else if (what == 52) dim_lower(v);                   /* 0.7.2: a lower map of the whole width where the song's line is under it */
    else if (what == 49) {                               /* 0.7.0: the owner's own picture of the car. 1: taken from a stick, 2: the kept one again, 0: the car that the app came with */
      int said = 0;
      if (v == 2) { if (car_own_there()) car_keep(L"set-own", 1); }      /* the one that is kept, which a start turned off as the app had ended while it was read: once more, as its owner asks */
      else if (v) {
        set("ownCar", 0);                                /* so that the page reads the file anew */
        said = car_own_take();
        if (said == OWN_TAKEN) car_keep(L"set-own", 1); else if (said == OWN_NOT_KEPT) car_keep(L"set-own", 0);
      } else { car_keep(L"set-own", 0); car_own_drop(); }
      own_show(); set("ownSaid", said);
    }
    else if (what == 6) carplay_fingers(v);
    /* V60, from here on */
    else if (what == 10) { car_keep(L"set-auto", v != 0); set("autoCarPlay", car_kept(L"set-auto", 0)); }
    else if (what == 11) { car_keep(L"set-tab", v != 0); button = car_kept(L"set-tab", 1); set("homeButton", button); above(0); }
    else if (what == 16) above(1);
    else if (what == 17) { car_keep(L"set-connect2", v != 0); set("autoConnect", car_kept(L"set-connect2", 0)); }
    else if (what == 18) { screen_covered = v != 0; show(); }
    else if (what == 19) { pressed = v != 0; screen_icon_on(last.layoutState == 4 && button, pressed); view->quickWindow()->update(); }
    else if (what == 20) { car_keep(L"set-idle", v ? IDLE_DATE : IDLE_OWN); dials(1); }      /* as 0.5.0 had it: the clock or not */
    else if (what == 40) { car_keep(L"set-idle", v < 0 || v > IDLE_OWN ? IDLE_OWN : v); dials(1); }
    else if (what == 41) {                             /* 0.8.0: 3 is "the map as it was chosen": the icon on the home page goes from the clock back to the map with or without the song's line, whichever it was (0.7.2 always went back to the map alone) */
      int was = car_kept(L"set-guided", car_kept(L"set-song", 0) ? GUIDED_SONG : GUIDED_MAP);
      if (v == 3) { v = car_kept(L"set-map-as", GUIDED_MAP); if (v != GUIDED_SONG) v = GUIDED_MAP; }
      else if (v == GUIDED_CLOCK) { if (was == GUIDED_MAP || was == GUIDED_SONG) car_keep(L"set-map-as", was); }
      else { if (v != GUIDED_SONG) v = GUIDED_MAP; car_keep(L"set-map-as", v); }
      car_keep(L"set-guided", v); dials(1);
    }
    else if (what == 42) { car_keep(L"set-plain", v != 0); dials(1); }
    else if (what == 57) {                               /* 0.8.0: the look of the pages: the theme in bits 0 to 2, its colour in bits 3 to 5 (qml/Skins.js); colour 7: the one that theme had last. Only the page draws by it; a number it does not know is the look of old there */
      int theme = v & 7, tone = v >> 3;
      if (v < 0 || theme >= THEMES) theme = tone = 0;
      else if (tone == 7) tone = car_kept(theme_tone(theme), 0);
      if (tone < 0 || tone >= TONES) tone = 0;
      car_keep(L"set-theme", theme | tone << 3); car_keep(theme_tone(theme), tone); set("theme", theme); set("tone", tone);
      LOG("[view] the look: theme %d, colour %d", theme, tone);
    }
    else if (what == 53) { v = styled(v); car_keep(L"set-face-mid", v & 255); car_keep(L"set-ink-mid", v >> 8); dials(1); }      /* 0.7.2: the clock's typeface, weight, size and colour, on the page and between the dials: styled() */
    else if (what == 54) { v = styled(v); car_keep(L"set-face-dim", v & 255); car_keep(L"set-ink-dim", v >> 8); dials(1); }      /* a kept number is one byte: the colour has its own */
    else if (what == 55) { car_keep(L"set-face-both", v < 0 || v > 2 ? 0 : v); dials(0); }      /* what the page's choice changes: 0 both, 1 the page's clock, 2 the one between the dials */
    else if (what == 43) { car_keep(L"set-tint", v < 0 || v >= DIAL_TINTS ? 0 : v); dials(1); }
    else if (what == 21) carplay_open(v);
    else if (what == 13) { facts_wanted = v != 0; facts_from = beats; }
    else if (what == 14) { car_again(); facts(); }
    else if (what == 15) { summary(); log_save(); saved = log_saved; set("logSaid", saved); }      /* 0.7.0: `saved` too. Without it a second saving in one run ended where the first had, the page was not told, and it said "saving" for good */
    else if (what == 67) { car_keep(L"set-tap-strict", v == 0); set("tapFuse", car_kept(L"set-tap-strict", 0) != 1); }      /* 0.8.3: a press that the unit takes back within 60 ms counts as a tap (Tap.qml). On as the app comes: the mark is there only when it was turned off */
    else if (what == 59) { car_keep(L"set-icon-fill", v != 0); set("iconFill", car_kept(L"set-icon-fill", 0) == 1); }      /* 0.8.0: from the next start of the app; off as the app comes */
    else if (what == 58) { car_keep(L"set-range", v != 0); set("rangeOn", car_kept(L"set-range", 0)); }      /* 0.8.0: the range on fuel next to the date; off as the app comes */
    else if (what == 47) { car_keep(L"set-more", v != 0); log_more = car_kept(L"set-more", 0); set("logFull", log_more); }      /* 0.7.0: the car's own notes go along with the log, only if asked for */
    /* 0.6: each of these is off until it is turned on */
    else if (what == 46) { car_keep(L"set-lang", v < 0 || v > 2 ? 1 : v); language(); dials(0); }
    else if (what == 44) { car_keep(L"set-paint", v < 0 || v > 63 ? 0 : v); set("paint", car_kept(L"set-paint", 0)); }      /* 0.7.0: the car's paint and wheels on the page's pictures. Which numbers there are is the page's matter (Paint.js), and one it does not know is the first */
    else if (what == 45) { car_keep(L"set-wheel", v < 0 || v > 63 ? 0 : v); set("wheel", car_kept(L"set-wheel", 0)); }
    else if (what == 51) { car_keep(L"set-scene", v < 0 || v > 63 ? 0 : v); set("scene", car_kept(L"set-scene", 0)); }      /* 0.7.0: what lies behind the car (Models.js) */
    else if (what == 50) { car_keep(L"set-model", v < 0 || v > 63 ? 0 : v); set("model", car_kept(L"set-model", 0)); }      /* which car is drawn: 0 the basic picture, else a sketch (Models.js). As with the paint, a number the page does not know is the first */
    else if (what == 39) { car_keep(L"set-nav", v == 1 || v == 2 ? v : 0); set("navApp", car_kept(L"set-nav", 0)); }      /* 0.6.1: what the page's arrow opens on the iPhone: 0 Waze, 1 Google Maps, 2 Apple's Maps */
    else if (what == 38) { car_keep(L"set-size", v != 0); carplay_keep_size = car_kept(L"set-size", 0); set("keepSize", carplay_keep_size); }
    else if (what == 37) { car_keep(L"set-back", v != 0); set("cameraBack", car_kept(L"set-back", 0)); }
    else if (what == 30) { car_keep(L"set-guided", v ? GUIDED_SONG : GUIDED_MAP); dials(1); }      /* as 0.6.0 had it: the line under the map or not */
    else if (what == 31) { song_dump(); set("dumpSaid", dumped = song_dump_said); }
    else if (what == 32) { car_keep(L"set-key", v != 0); key_on = car_kept(L"set-key", 0); set("keyOn", key_on); }
    else if (what == 33) { learning = v != 0; set("keyLearning", learning); }
    else if (what == 34) { boot_turn(v); }
    else if (what == 35) { dim_view(v); set("dimFar", far_said = dim_far); }
    else if (what == 36) { dim_show(v); set("dimShows", shows_said = dim_shows); }
  }

  /* the QML is there: show the window if the unit already gave the app its place */
  void start()
  {
    loaded = true;
    if (root() && root()->setProperty("under", QVariant(0))) carplay_under();      /* only a page that declares it is made for a picture that lies under it */
    car_start(g_data);                                 /* V60: before the page is given its place, as it looks at these then */
    { int fill = car_kept(L"set-icon-fill", 0) == 1; set("iconFill", fill); set("iconSaid", menu_icons(g_base, fill)); }      /* 0.8.0: the icons in the car's menu: looked at, and one that is not there is put there again only if that was turned on */
    load_icon();
    button = car_kept(L"set-tab", 1); strip = car_kept(L"set-strip", 0); set("strip", strip);
    if (car_kept(L"own-try", 0)) {                       /* the last run ended within five seconds of giving the page that picture: Qt may not survive reading it. Not again */
      LOGE("[own] the app ended while the page read the owner's picture: the car it came with is shown");
      car_keep(L"set-own", 0); car_keep(L"own-try", 0);
    }
    own_show();
    set("homeButton", button); set("autoCarPlay", car_kept(L"set-auto", 0)); set("autoConnect", car_kept(L"set-connect2", 0)); set("cameraBack", car_kept(L"set-back", 0)); carplay_keep_size = car_kept(L"set-size", 0); set("keepSize", carplay_keep_size); set("navApp", car_kept(L"set-nav", 0)); set("paint", car_kept(L"set-paint", 0)); set("wheel", car_kept(L"set-wheel", 0)); set("model", car_kept(L"set-model", 0)); set("scene", car_kept(L"set-scene", 0));      /* 0.6.1: set-connect2, as 0.5.0 and 0.6.0 had it on unless it was turned off, and it is to be off now unless it is turned on */
    facts();
    /* 0.6 */
    song_start(g_data); strip_start(g_base); dial_letters(g_base);
    language(); dials(1);
    log_more = car_kept(L"set-more", 0); set("logFull", log_more); set("rangeOn", car_kept(L"set-range", 0) == 1); set("tapFuse", car_kept(L"set-tap-strict", 0) != 1); summary();
    { int look = car_kept(L"set-theme", 0); if ((look & 7) >= THEMES || (look >> 3) >= TONES) look = 0; set("theme", look & 7); set("tone", look >> 3); }      /* 0.8.0: the look of old unless another was chosen */
    set("dev", car_kept(L"set-dev", 0)); set("appVer", version_number());      /* 0.8.0 */
    key_on = car_kept(L"set-key", 0); key_learnt = key_kept(); set("keyOn", key_on); set("keyLearnt", key_learnt);
    {                                                  /* 0.6: what the song's words and the wheel's keys need of Qt, asked for by name. An unit that lacks one of them goes without that, and the app starts all the same */
      int keys = late.filter && late.type && late.key && late.repeat;
      if (keys) late.filter(view->object(), this);
      set("lateKeys", keys); set("lateWords", late.variant != 0);
    }
    beat = startTimer(10, Qt::CoarseTimer);
    if (!sysui) {                                      /* no way to ask the unit: just show it */
      boot_open();
      last.x = 10; last.y = 56; last.width = 748; last.height = 856; last.layoutState = 4;
      place(last);
      render(true);
      return;
    }
    applyLayout();
    watch();
  }

  /* The window covers the whole screen and stays there; the app moves inside it (qml/main.qml). */
  void applyLayout()
  {
    if (!sysui) return;
    SystemUI_LayoutInfo l = sysui->getWidgetAttribute();
    int now = l.layoutState == 2 ? 1 : 2;
    if (described != now) { described = now; describe(sysui, now == 1); }
    if (changing && l.layoutState != 3 && l.layoutState != 4) return;      /* on its way out: as it is until onDid */
    if (l.x != last.x || l.y != last.y || l.width != last.width || l.height != last.height || l.secondaryY != last.secondaryY || l.layoutState != last.layoutState) {
      last = l;
      LOG("[view] layout x=%d y=%d w=%d h=%d free from %d,%d state=%u", l.x, l.y, l.width, l.height, l.secondaryX, l.secondaryY, l.layoutState);
      place(l);
    }
    /* 0.8.2: only an app that is to be seen says that it is open. After a cold start the unit starts the app by itself as a tile that is not to be seen (state 2; seen in
     * one car), and up to 0.8.1 that counted as open: the small program of "start with the car" then never asked for the app, and the iPhone that came half a minute later
     * got the car's own CarPlay. It is said once and stays, so an app that the driver has left is not asked for again */
    if (l.layoutState == 3 || l.layoutState == 4) boot_open();
    render(l.layoutState == 3 || l.layoutState == 4);    /* on the home screen, full screen */
  }

  /* Where the part of the tile begins in which touches are the app's. The unit takes those in the strip above, but shows what is drawn there. */
  static int tile_top(const SystemUI_LayoutInfo &l) { return l.layoutState == 3 && l.secondaryY > l.y && l.secondaryY < l.y + l.height - 100 ? l.secondaryY : l.y; }

  void place(const SystemUI_LayoutInfo &l)
  {
    int top = tile_top(l);
    set("safeX", l.x); set("safeY", l.y); set("safeWidth", l.width); set("safeHeight", l.height); set("freeY", top); set("layoutState", (int)l.layoutState);
    show();
  }

  /* V60. The unit has a strip of its own above the app's place. Whether it leaves the app the touches there is not known, so the tab hangs into the picture until one has come. Then it moves up, and hides nothing */
  void above(int comes)
  {
    if (comes != strip) { LOG("[view] a touch above the picture: %s", comes ? "it comes to the app, so the tab moves up there" : "to be found out anew"); strip = comes; car_keep(L"set-strip", comes); set("strip", strip); }
    show();
  }

  bool open() { return last.layoutState == 3 || last.layoutState == 4; }

  /* the phone's picture: in its own size in full view; in the tile on the home screen its lower part, as wide as that: there are the dock, and in a
   * map the car and the time of arrival. The iPhone has only one
   * size for each connection, and the car's CarPlay program cannot tell it another one meanwhile */
  void show()
  {
    bool full = last.layoutState == 4;
    bool tab = full && button && !strip && dock < 0;       /* V60. Where the icon in the Dock is not. Not in the tile: so it goes before the picture does, and comes after it */
    if (!tab) screen_tab(0, 0, 0, 0, 0);
    bool there = carplay_place(full ? PLACE_FULL : open() ? PLACE_TILE : PLACE_NONE, last.x, last.y, last.width, last.height);
    if (tab) screen_tab(TAB_X, FULL_Y, TAB_W, TAB_H, TAB_R);
    screen_icon_on(full && button, pressed);
    shown = there ? carplay_w * 4096 + carplay_h : 0;
    set("live", carplay_live); set("pictureHeight", shown ? carplay_h : 0);
    view->quickWindow()->update();
  }

  /* the icon in the iPhone's Dock: dots ready for the graphics, made by obrazky/vyrob.py. Without the file there is the tab at the top */
  void load_icon()
  {
    enum { BYTES = 2 * DOCK_OWN * DOCK_OWN * 4 };
    wchar_t path[340];
    wsprintfW(path, L"%sapp\\qml\\img\\lista.raw", g_base);
    HANDLE f = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, 0, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, 0);
    DWORD n = 0;
    void *dots = f != INVALID_HANDLE_VALUE ? ihu_alloc(BYTES) : 0;
    if (f != INVALID_HANDLE_VALUE) { if (!dots || !ReadFile(f, dots, BYTES, &n, 0)) n = 0; CloseHandle(f); }
    screen_icon(n == BYTES ? (const unsigned char *)dots : 0);
    if (n != BYTES) LOG("[view] no icon for the Dock: %u bytes of %S", (unsigned)n, path);
  }

  /* V60: what the car says about itself, as the page has it (car.h) */
  void facts()
  {
    static const char *const tyre[TYRES] = { "tyre0", "tyre1", "tyre2", "tyre3" };
    set("carState", car_is.state);      /* the fuel use is only logged: the driver display has it */
    set("range", car_is.range);         /* 0.8.0: the range on fuel (a plug-in hybrid's electric range is not in the unit), next to the date if that is wanted. -1: not known */
    for (int i = 0; i < TYRES; i++) set(tyre[i], car_is.tyre[i]);
  }

  /* V60: the unit's clock, on the page and, if that is wanted, between the dials. A unit that does not know the time yet shows none */
  void tell_time()
  {
    unsigned short t[8];                               /* SYSTEMTIME: year, month, weekday, day, hour, minute, second, ms */
    GetLocalTime(t);
    int now = t[0] < 2024 ? -2 : ((t[1] * 32 + t[3]) * 24 + t[4]) * 60 + t[5];
    if (now != time_is) { set("day", now < 0 ? 0 : t[3]); set("month", t[1]); set("weekday", t[2]); set("clock", now < 0 ? -1 : t[4] * 60 + t[5]); }
    /* 0.7.0: what is between the dials when the map is not. Without a route: the clock and the date, the clock alone, the song that plays, or nothing of ours (the car's own window).
     * With a route of the iPhone's the map, unless the clock was chosen for that too (dim_own_first). Drawn anew only when it would look another way */
    int guides = map_guided == 1, song = idle == IDLE_SONG && !(guides && guided == GUIDED_CLOCK) && playing.is && (playing.title[0] || playing.artist[0]);
    int kind = now < 0 ? 0 : guides && guided == GUIDED_CLOCK ? (idle == IDLE_CLOCK ? 2 : 1) : idle == IDLE_OWN ? 0 : song ? 3 : idle == IDLE_CLOCK ? 2 : 1;
    int key = kind == 3 ? song_number : now;
    if (now == time_is && kind == own_kind && key == own_key && look == look_drawn) return;
    time_is = now; own_kind = kind; own_key = key; look_drawn = look;
    wchar_t path[340];
    wsprintfW(path, L"%sapp\\qml\\img\\hodiny.raw", g_base);
    const unsigned char *picture = 0;
    if (kind && dial_load(path)) {
      dial_look(tint, back, english);
      if (face_dim == STYLE_OLD) dial_face(0, 0, 0, 0);
      else {
        static const wchar_t *const FACES[DIAL_FACES] = { L"dnesni", L"oble", L"patkove", L"vysoke", L"technicke", L"siroke" };
        static const int WEIGHTS[DIAL_WEIGHTS] = { 300, 400, 500, 700, 900 };
        wchar_t digits[340];
        wsprintfW(digits, L"%sapp\\qml\\hodiny\\%s-%d.bin", g_base, FACES[face_dim & 7], WEIGHTS[face_dim >> 3 & 7]);
        dial_face(digits, face_dim & 63, face_dim >> 6 & 3, face_dim >> 8 & 7);      /* where it cannot be read, the digits of old are drawn */
      }
      if (kind == 3) picture = dial_song(playing.title, playing.artist, playing.plays);
      if (!picture) picture = dial_draw(t[4], t[5], t[2], t[3], t[1], kind != 2);
    }
    dim_own(picture);
  }
  /* 0.7.2: a clock's look in one number: the typeface in bits 0 to 2 (0 to 5), the weight in 3 to 5 (0 to 4), the size in 6 and 7 (0 to 2), the colour in 8 to 10. Anything else is the look of old */
  /* The code itself is not written here, only what it hashes to (FNV-1a of "SensPlay/dev/" and its four digits). That keeps it out of sight, not secret: four digits are tried in no time */
  enum { DEV_HASH = 0xcbbfc040 };
  static int dev_code(int v)
  {
    if (v < 10000 || v > 19999) return 0;
    char text[] = "SensPlay/dev/0000"; unsigned h = 0x811c9dc5u;
    for (int i = 0, c = v - 10000; i < 4; i++, c /= 10) text[16 - i] = (char)('0' + c % 10);
    for (int i = 0; i < 17; i++) h = (h ^ (unsigned char)text[i]) * 0x01000193u;
    return h == (unsigned)DEV_HASH;
  }
  enum { THEMES = 4, TONES = 5 };                          /* 0.8.0: how many looks the page has and how many colours one of them may have (qml/Skins.js) */
  static const wchar_t *theme_tone(int theme) { static const wchar_t *const name[THEMES] = { L"set-tone0", L"set-tone1", L"set-tone2", L"set-tone3" }; return name[theme]; }      /* each theme keeps its colour */
static int version_number(void) {                       /* "0.8.0" -> 0 << 16 | 8 << 8 | 0 */
  int n[3] = { 0, 0, 0 }, k = 0;
  for (const char *p = APP_VERSION; *p && k < 3; p++) { if (*p == '.') k++; else if (*p >= '0' && *p <= '9') n[k] = (n[k] * 10 + *p - '0') & 255; else break; }
  return n[0] << 16 | n[1] << 8 | n[2];
}
enum { STYLE_OLD = 0 | 2 << 3 | 1 << 6 };
  static int styled(int v) { return v < 0 || v >> 11 || (v & 7) >= DIAL_FACES || (v >> 3 & 7) >= DIAL_WEIGHTS || (v >> 6 & 3) >= DIAL_SIZES ? (int)STYLE_OLD : v; }
  /* 0.7.0: one line with all that somebody who reads the log would otherwise have to ask for: at the start and with each saving */
  void summary()
  {
    LOG("[view] " APP_NAME " " APP_VERSION ": DiPO.exe %x, IHU %s; home button %d, CarPlay at once %d, with an iPhone %d; map %d at %d, chip %d, far %d (gave way %d), shows %d; dials %d %d, plain %d, colour %d; song %d, keys %d, boot %d, "
        "camera back %d, keep size %d, navigation %d, paint %d, wheels %d, model %d, scene %d, language %d, more in the log %d",
        (unsigned)carplay_sum, carplay_plane ? "3.0" : "3.2", button, car_kept(L"set-auto", 0), car_kept(L"set-connect2", 0), dim_state, dim_rate, dim_chip, dim_far, dim_far_slow, dim_shows, idle, guided, back, tint,
        song_on || idle == IDLE_SONG, key_on, boot_state ? (int)boot_state : boot_marked(BOOT_ON) ? (int)BOOT_IS_ON : 0, car_kept(L"set-back", 0), carplay_keep_size, car_kept(L"set-nav", 0), car_kept(L"set-paint", 0), car_kept(L"set-wheel", 0), car_kept(L"set-model", 0), car_kept(L"set-scene", 0), car_kept(L"set-lang", 1), log_more);
  }
  /* 0.7.0: Czech or English, for the page and for what is drawn between the dials. Chosen, or as the unit has it: Czech if it says so, English for any other language, and Czech if it says none.
   * Whether the unit's own setting of the language reaches Windows at all is not known: what it says is in the log */
  void language()
  {
    static int asked, unit, whole;
    if (!asked++) {                                    /* asked for by name: an app that needs what is not there does not start */
      HANDLE dll = LoadLibraryW(L"coredll.dll");
      unsigned short (*user)(void) = dll ? (unsigned short (*)(void))GetProcAddressW(dll, L"GetUserDefaultUILanguage") : 0, (*all)(void) = dll ? (unsigned short (*)(void))GetProcAddressW(dll, L"GetSystemDefaultLangID") : 0;
      unit = user ? user() : 0; whole = all ? all() : 0;
      LOG("[view] the language: the unit says %x for the user, %x for the system", unit, whole);
    }
    int chosen = car_kept(L"set-lang", 1);
    english = chosen == 2 || (chosen == 0 && unit && (unit & 0x3FF) != 5);
    set("langSet", chosen == 0 || chosen == 2 ? chosen : 1); set("lang", english);
  }
  /* 0.7.0: the choices for the driver display, kept and told to the page. The song is read if either of them shows it */
  void dials(int say)
  {
    idle = car_kept(L"set-idle", car_kept(L"set-clock", 0) ? IDLE_DATE : IDLE_OWN); if (idle < 0 || idle > IDLE_OWN) idle = IDLE_OWN;      /* set-clock and set-song: what 0.5.0 and 0.6.0 kept */
    guided = car_kept(L"set-guided", car_kept(L"set-song", 0) ? GUIDED_SONG : GUIDED_MAP); if (guided < 0 || guided > GUIDED_CLOCK) guided = GUIDED_MAP;
    back = car_kept(L"set-plain", 0) != 0; tint = car_kept(L"set-tint", 0); if (tint < 0 || tint >= DIAL_TINTS) tint = 0;
    song_on = guided == GUIDED_SONG; dim_own_first = guided == GUIDED_CLOCK; song_want(song_on || idle == IDLE_SONG);
    face_mid = styled(car_kept(L"set-face-mid", STYLE_OLD) | car_kept(L"set-ink-mid", 0) << 8); face_dim = styled(car_kept(L"set-face-dim", STYLE_OLD) | car_kept(L"set-ink-dim", 0) << 8);
    int both = car_kept(L"set-face-both", 0);
    set("clockMid", face_mid); set("clockDim", face_dim); set("clockPlace", both < 0 || both > 2 ? 0 : both);
    look++;
    set("dialIdle", idle); set("dialGuided", guided); set("dialPlain", back); set("dialTint", tint); set("dialClock", idle != IDLE_OWN); set("songOn", song_on || idle == IDLE_SONG);
    if (say) LOG("[dial] without a route %d (0 clock and date, 1 clock, 2 the song, 3 the car's own), with one %d (0 map, 1 map and song, 2 clock), plain %d, colour %d", idle, guided, back, tint);
    if (say) LOG("[dial] the clock's look: on the page %x, on the driver display %x (typeface, weight << 3, size << 6, colour << 8; %x is the look of old)", face_mid, face_dim, (int)STYLE_OLD);
    tell_time();
  }

protected:
  /* right after a change the unit may not have settled the place yet: ask again for six seconds */
  void timerEvent(QTimerEvent *e) override
  {
    if (e->timerId() == beat) { onBeat(); return; }
    applyLayout();
    /* shown for two seconds and nothing drawn: the window is hidden and shown again, which brought the first frame of SPAppstore's early versions */
    if (allowed && !frames && ++blank % 8 == 0) {
      LOG("[view] no frame drawn yet: the window is shown again");
      view->window()->hide();
      view->window()->show();
      view->window()->requestActivate();
      if (blank < 40) ticks = 24;
    }
    if (--ticks <= 0 && timer) { killTimer(timer); timer = 0; LOG("[view] settled: state %u, %u frames drawn", last.layoutState, frames); }
  }

private:
  /* a hundred times a second: whether what is shown has changed. Five times a second: how things stand. The phone's
   * pictures do not wait for this: see onPicture */
  /* 0.7.0: the page is given the owner's picture, or not. What Qt 5.1 does with a PNG that is broken behind its head is not known from a car: a mark on the disk stands
   * for five seconds from when the page gets it, and a start that finds the mark shows the car the app came with */
  void own_show()
  {
    int is = car_kept(L"set-own", 0) && car_own_there();
    if (is) { car_keep(L"own-try", 1); own_try_at = GetTickCount() | 1; }
    set("ownCar", is); set("ownKept", !is && car_own_there());      /* kept but not shown: turned off at a start, and the page offers it again */
  }
  void onBeat()
  {
    if (own_try_at && GetTickCount() - own_try_at > 5000) { own_try_at = 0; car_keep(L"own-try", 0); }
    if (full_later && !moving()) { full_later = false; if (last.layoutState == 3) onFull(); }
    if (shown != ((carplay_plane ? last.layoutState == 4 : open()) && carplay_live == LIVE_YES ? carplay_w * 4096 + carplay_h : 0)) show();
    if (!video_came) onPicture();                      /* only where its signal could not be connected */
    if (under != carplay_plane) { under = carplay_plane; set("under", under); }
    /* V60. Once a second, not before the car has driven in on the page (Home.qml), as a call holds the window, and only while the page shows it: while CarPlay is seen the car is not asked at all */
    if (facts_wanted && allowed && (!shown || screen_covered) && beats - facts_from >= FACTS_LATER && (beats - facts_from) % 100 == 0 && car_beat()) facts();
    /* V60. The way home: the icon in the iPhone's Dock, or the tab at the top where the Dock has not been there for a while */
    if (shown && last.layoutState == 4 && button && !screen_covered) {
      if (screen_dock > 0) missed = 0; else if (missed < MISSED) missed++;
      int is = carplay_plane || screen_dock < 0 ? -1 : screen_dock > 0 ? 1 : missed >= MISSED ? -1 : 0;
      if (is != dock) {
        /* 0.8.3: why the car is at the top and not in the Dock could not be told from a log */
        if (dock_said < 30) { dock_said++; LOG("[view] the way home: %s; the Dock is %s, the picture %dx%d%s", is > 0 ? "the icon in the Dock" : is < 0 ? "the tab at the top" : "neither for the moment",
          screen_dock > 0 ? "there" : screen_dock < 0 ? "not looked for (no icon, or the unit cannot mix it in)" : "not found", carplay_w, carplay_h, carplay_plane ? ", an IHU 3.0: always the tab" : ""); }
        dock = is; set("dock", dock); show();
      }
      if (beats % 20 == 0 && screen_waits()) view->quickWindow()->update();
    } else if (missed) missed = 0;
    if (saved != log_saved) { saved = log_saved; set("logSaid", saved); }
    if (beats++ % 20) return;
    {                                                  /* 0.6: the song, for the page and for the line on the driver display */
      static song_now song;
      if (song_get(&song)) {
        set("songState", song.state); set("songIs", song.is); set("songPlays", song.plays); set("songSeconds", song.seconds);
        text("songTitle", song.title); text("songArtist", song.artist);
        if (song.is != playing.is || song.plays != playing.plays || memcmp(song.title, playing.title, sizeof song.title) || memcmp(song.artist, playing.artist, sizeof song.artist)) song_number++;      /* not with each second of it */
        playing = song;
      }
      strip_show(&song, song_on);
      tell_time();                                     /* after the song: it may be what is between the dials */
      if (dumped != song_dump_said) set("dumpSaid", dumped = song_dump_said);
      if (booted != boot_state) set("boot", booted = boot_state);
    }
    if (carplay_link == LINK_OTHER) set("sum", (int)carplay_sum);
    set("car", carplay_link); set("size", carplay_size); set("live", carplay_live);
    set("dim", dim_state); set("dimRate", dim_rate); set("dimChip", dim_chip); set("dimTyped", dim_typed); if (low_said != dim_low) set("dimLow", low_said = dim_low); if (far_said != dim_far) set("dimFar", far_said = dim_far); if (far_slow_said != dim_far_slow) set("dimFarSlow", far_slow_said = dim_far_slow); if (shows_said != dim_shows) set("dimShows", shows_said = dim_shows); set("route", carplay_route); set("lent", carplay_lent);
    if (pinch != pinch_state) { pinch = pinch_state; set("pinch", pinch); }
  }

  void watch()
  {
    ticks = 24;
    if (!timer) timer = startTimer(250, Qt::CoarseTimer);
  }

  void render(bool on)
  {
    if (on == allowed || (on && !loaded)) return;
    allowed = on;
    LOG("[view] window %s", on ? "shown" : "hidden");
    if (!on) { view->window()->hide(); return; }
    if (plain && !frames) {
      HANDLE h = CreateFileW(plain_mark, GENERIC_WRITE, 0, 0, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, 0);
      if (h != INVALID_HANDLE_VALUE) CloseHandle(h);
    }
    view->window()->show();
    view->window()->requestActivate();
  }

  QIVIBuiltInSystemUI *sysui;
  int timer, ticks;
  bool changing, allowed, loaded;
  unsigned frames, blank;
  unsigned own_try_at = 0;
  int beat;                                            /* the timer of onBeat */
  int described;                                       /* the tile: 0 to be given, 1 name and picture, 2 empty */
  unsigned beats, seen;
  int coming = 0;                                      /* 1: the signal of a new picture is on its way to onPicture */
  /* V60: the tab of main.qml is there. Its corners are a little rounder, so that nothing shows between them */
  enum { TAB_X = 226, TAB_W = 92, TAB_H = 28, TAB_R = 14 };
  enum { MISSED = 150 };                               /* beats: so long the Dock may be gone before the tab comes */
  int dock = 0, missed = 0, pressed = 0, dock_said = 0;               /* dock: 1 the icon is there, -1 the tab, 0 neither for the moment */
  enum { FACTS_LATER = 200 };                          /* beats */
  int button = 1, strip = 0, time_is = -1, facts_wanted = 0, saved = 0;
  enum { IDLE_DATE, IDLE_CLOCK, IDLE_SONG, IDLE_OWN, GUIDED_MAP = 0, GUIDED_SONG, GUIDED_CLOCK };
  int face_mid = 0 | 2 << 3 | 1 << 6, face_dim = 0 | 2 << 3 | 1 << 6;      /* 0.7.2: STYLE_OLD */
  int idle = IDLE_OWN, guided = GUIDED_MAP, back = 0, tint = 0, look = 0, look_drawn = -1, own_kind = -1, own_key = -1, song_number = 0;      /* 0.7.0: between the dials */
  song_now playing = {};
  int english = 0;
  int song_on = 0, dumped = 0, booted = 0, key_on = 0, key_learnt = 0, learning = 0, key_taps = 0;      /* 0.6 */
  unsigned keys_logged = 0, keys_seen = 0;
  int far_said = -1, shows_said = -1, far_slow_said = -1;
  int low_said = -1;                                   /* 0.7.2: told to the page when it changes, not each time: each telling is some twenty calls into the system */                   /* dim_far and dim_shows, as the page has them */
  unsigned facts_from = 0;
  unsigned changing_at = 0, settled_at = GetTickCount() - 300;
  bool full_later = false;
  int shown;                                           /* the size of the picture that is on the screen, 0: none */
  int under = 0;                                       /* carplay_plane, as the page has it */
  int pinch = 99;                                      /* pinch_state, as the page has it. 99: it has not been told yet */
  SystemUI_LayoutInfo last;
};

static void shell_static_metacall(QObject *o, QMetaObject::Call c, int id, void **a)
{
  ViewShell *s = static_cast<ViewShell *>(o);
  if (c != QMetaObject::InvokeMetaMethod) return;
  if (id == 1) s->onWill();
  else if (id == 2) s->onDid();
  else if (id == 3) s->onFrame();
  else if (id == 4) s->onFull();
  else if (id == 5) s->onCommand(a);
  else if (id == 6) screen_draw();                     /* on Qt's drawing thread: touches nothing of the object */
  else if (id == 7) s->onPicture();
  else if (id == 0) QMetaObject::activate(o, &shell_meta, 0, 0);
}

static ViewShell *the_shell;
static void picture_came() { the_shell->came(); }

static bool link_signal(QObject *sender, const char *signal, QObject *receiver, const char *slot, const char *what, Qt::ConnectionType how = Qt::AutoConnection)
{
  /* "2" and "1" are what Qt's SIGNAL() and SLOT() macros put in front */
  QMetaObject::Connection c = QObject::connect(sender, signal, receiver, slot, how);
  LOG("[view] connect %s: %s", what, c.d_ptr ? "ok" : "FAILED");
  return c.d_ptr != 0;
}

/* ---- IVIExtension.dll, loaded while running ------------------------------------------ */

struct LateImport { void **slot; const char *name; };
extern "C" LateImport late_IVIExtension[];                /* made by ihu/toolchain.py from qt.imports */

static bool load_ivi()
{
  HANDLE m = LoadLibraryW(L"IVIExtension.dll");
  if (!m) { LOG("[view] IVIExtension.dll cannot be loaded, error %u", GetLastError()); return false; }
  for (LateImport *f = late_IVIExtension; f->slot; f++) {
    wchar_t w[200];
    int i = 0;
    for (; f->name[i] && i < 199; i++) w[i] = (wchar_t)f->name[i];
    w[i] = 0;
    *f->slot = GetProcAddressW(m, w);
    if (!*f->slot) { LOG("[view] IVIExtension.dll has no %s", f->name); return false; }
  }
  register_app = (register_fn)GetProcAddressW(m, L"?registerAppDescriptions@QIVIBuiltInSystemUI@@QAAXVQString@@00W4SliderType@1@III_N@Z");
  if (!register_app) LOG("[view] IVIExtension.dll cannot register a name for the tile");
  wsprintfW(tile_picture, L"%sapp\\tile_icon.png", g_base);
  LOG("[view] IVIExtension.dll loaded");
  return true;
}

/* ---- setting it up ------------------------------------------------------------------- */

ViewShell *shell_start(QQuickView *view)
{
  load_late();
  QIVIBuiltInSystemUI *sysui = load_ivi() ? new (ihu_alloc(1024)) QIVIBuiltInSystemUI() : 0;
  shell_meta.d.superdata = qobject_meta_import;
  ViewShell *shell = new (ihu_alloc(sizeof(ViewShell) + 64)) ViewShell(view, sysui);
  the_shell = shell;
  if (link_signal(shell, "2came()", shell, "1onPicture()", "a new picture", Qt::QueuedConnection)) video_came = picture_came;      /* queued: from the decoder's thread to the window's */
  link_signal(view->object(), "2frameSwapped()", shell, "1onFrame()", "frameSwapped");
  if (screen_start()) link_signal(view->object(), "2afterRendering()", shell, "1onDraw()", "afterRendering", Qt::DirectConnection);
  if (sysui) {
    link_signal(sysui->object(), "2notifyWillSetWidgetState()", shell, "1onWill()", "notifyWillSetWidgetState");
    link_signal(sysui->object(), "2notifyDidSetWidgetState()", shell, "1onDid()", "notifyDidSetWidgetState");
    SystemUI_StartUpInfo st = sysui->requestGetStartUpInformation();
    LOG("[view] start-up info: resume=%u category=%u audio=%u", st.isResume, st.appCategory, st.audioPriority);
    sysui->requestSwitchImageOperationOnTile(true);
  }
  return shell;
}

void shell_qml_loaded(ViewShell *shell)
{
  QObject *root = reinterpret_cast<QObject *>(shell->view->rootObject());
  if (root) {
    link_signal(root, "2fullScreenAsked()", shell, "1onFull()", "fullScreenAsked");
    link_signal(root, "2command(int,int)", shell, "1onCommand()", "command");
  }
  else LOG("[view] the QML did not load");
  shell->start();
}
