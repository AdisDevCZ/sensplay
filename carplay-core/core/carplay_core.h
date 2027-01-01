/* carplay_core.h - all that an app needs to show CarPlay by itself on a Volvo Sensus head unit (IHU 3.2, or 3.0).
 *
 * The unit's own programs go on doing the talking with the iPhone. This makes them ask it for a larger picture at up to 60 a second, reads the
 * H.264 stream along with them, decodes it, draws it into your window and passes touches on. docs/how-it-works.md says how.
 *
 * In the order in which example/ uses it:
 *
 *   core_start(&app);                    the log. First of all, as everything else writes into it
 *   carplay_start();                     as early as you can, before Qt: the iPhone may connect meanwhile
 *   screen_start();                      then connect screen_draw to QQuickWindow::afterRendering, as a direct connection
 *                                        and screen_swapped to QQuickWindow::frameSwapped
 *   video_came = f;                      f: have the window drawn again
 *   carplay_show(1);                     you want CarPlay on the screen
 *   carplay_place(PLACE_FULL, ...);      each time that your app's place on the screen, or carplay_live, has changed
 *   carplay_press();                     from your MouseArea's onPressed
 *   carplay_end();                       when your app ends: the unit gets its own size back
 *
 * Everything is C and may be called from the window's thread; none of it waits, except carplay_end (5 seconds at most; on a 3.0 it can take longer, as
 * the unit's display has to be put back, and up to two minutes if the app is closed just when the iPhone is to connect once more) and log_sync. */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif

/* ---- start ---- */
typedef struct {
  const wchar_t *data;                                 /* a folder that your app may write to, with a \ at its end. It has to be there already */
  const wchar_t *stick_logs;                           /* the logs are copied to a USB stick that has a folder of this name; 0: never */
  const wchar_t *shared_logs;                          /* the log also goes to \HDD3\homebrew\logs\<this name>\view.log, which other apps can read. Letters and digits; 0: never */
} core_app;
void core_start(const core_app *app);                  /* app has to stay where it is */

/* ---- how things stand. Read them whenever you like; nothing calls you when they change ---- */
enum {
  LINK_RIVAL = -3,                                     /* another app shows CarPlay in this way already. Goes on by itself when that has ended */
  LINK_OTHER,                                          /* this unit has another DiPO.exe than the one this was made for. Nothing was changed */
  LINK_CLOSED,                                         /* DiPO.exe cannot be read or written */
  LINK_NONE, LINK_READY, LINK_PHONE                    /* not found yet; there; there, with an iPhone */
};
extern volatile int carplay_link;
extern volatile unsigned carplay_sum;                  /* the checksum of the unit's DiPO.exe once it has been read, also of one that is not known: show it with LINK_OTHER, as it is what has to be reported */
extern volatile int carplay_size;                      /* the iPhone's picture. 0: the unit's own size; 1: large from the next connection on; 2: large; 3: the unit's own from the next connection on */
enum { LIVE_NOT_BACK = -5, LIVE_NO_DECODER, LIVE_NO_PICTURE, LIVE_NO_ANSWER, LIVE_NO_RING, LIVE_NO, LIVE_ASKED, LIVE_YES, LIVE_REJOIN };
extern volatile int carplay_keep_size;                 /* V60 0.6.1, set by the app, 0 unless chosen. 1: when the app ends, iPhones that come later are still told the large size (not on an IHU 3.0); the size in the settings, which scales touches, is the unit's again as ever */
extern volatile int carplay_lent;                      /* 1: the camera, a call or a dark screen has the screen; 2: for three seconds after that. The unit may bring the app back on the home screen */
extern volatile int carplay_live;                      /* LIVE_YES: there is a picture. Below 0: why it ended; carplay_show(1) tries once more.
                                                        * LIVE_REJOIN: the iPhone connects once more, see carplay_rejoin; LIVE_NOT_BACK: it did not come back, and has to be unplugged and connected */
extern volatile int carplay_x, carplay_y, carplay_w, carplay_h;      /* the picture, and where it is in full view. carplay_w 0: there is none */
/* 1: an IHU 3.0. The picture is on the unit's video plane, UNDER your window, and only in full view: your page has to be see-through where the picture
 * is while carplay_live is LIVE_YES (example/qml/main.qml), and there is nothing for screen_draw to draw. video_came is not called, and there is no
 * tile and no screen_hole. */
extern volatile int carplay_plane;

/* ---- CarPlay ---- */
void carplay_start(void);
void carplay_under(void);                              /* once: your page is made for a picture that lies under it, see carplay_plane. Without it an IHU 3.0 is LINK_OTHER, and nothing is changed there */
void carplay_resize(void);                             /* the large size from the next connection on. carplay_start does it too, unless the last start ended badly */
/* 1: an iPhone that was connected before your app was opened, and so has the unit's own size, is made to connect once more without being unplugged. It takes about
 * 10 seconds; not during a call. Off until you ask for it. Only for an IHU 3.0: nothing happens on another. It has the car's CarPlay program end and begin the
 * iPhone's session. If that goes wrong, carplay_live is LIVE_NOT_BACK. */
void carplay_rejoin(int on);
void carplay_show(int on);                             /* 1: shown whenever your app is on the screen, until 0 or until it fails */
void carplay_end(void);

/* ---- the picture ---- */
enum { FULL_X = 10, FULL_Y = 56, FULL_W = 748, FULL_H = 856 };       /* the place that an app gets in full view, and the size that the iPhone is asked for */
enum { PLACE_NONE, PLACE_TILE, PLACE_FULL };           /* not on the screen, opened on the home screen, full view */

/* Where the picture goes, in pixels of the screen; gives 1 if there is one now.
 * PLACE_FULL: the whole picture, in the middle of the full view, whatever x, y, w and h are.
 * PLACE_TILE: as wide as w, and as much of its lower part as fits into h, because the iPhone cannot be asked for another shape before it connects
 * anew. No touches are passed on there: the unit turns the pages of its home screen with the same swipes (docs/how-it-works.md). */
int carplay_place(int place, int x, int y, int w, int h);
int screen_start(void);                                /* 0: OpenGL ES cannot be had */
void screen_draw(void);                                /* on the drawing thread, with Qt's context: draws over what Qt has drawn, and leaves its settings alone */
void screen_swapped(void);                             /* from QQuickWindow::frameSwapped: what was drawn is on the screen. For the times in the log, and to find the faster way */
enum { LOG_SAVING = 1, LOG_SAVED, LOG_NO_STICK, LOG_NOT_TAKEN };
extern volatile int log_saved;                         /* V60: how the last log_save() went, 0: there was none */
void log_save(void);                                   /* V60: the logs of the last runs to a USB stick, on a thread of its own */
void screen_hole(int x, int y, int r);                 /* a round place left out of the picture, for a button of yours; r 0: none */
enum { TAB_MORE = 30, TAB_BELOW = 8 };                 /* V60: a tab of the page that hangs into the picture from its upper edge and is left out of the picture. w 0: none. It takes touches this much beside and below it too */
void screen_tab(int x, int y, int w, int h, int r);    /* on the screen; r: its two lower corners */
/* V60. A picture of yours as one more icon in the Dock of the iPhone, behind its four, drawn over the iPhone's picture. The iPhone does not say whether its Dock is there or how many icons it has: that is
 * looked for in the picture (screen.c), and where the Dock is not as it is known, nothing is drawn. The places are the picture's own, measured in photos of a car with iOS 26 */
enum { DOCK_ICON = 58, DOCK_X = 532, DOCK_Y = 778, DOCK_TOUCH_X = 524, DOCK_TOUCH_Y = 762, DOCK_TOUCH_W = 74, DOCK_TOUCH_H = 90 };      /* DOCK_ICON, DOCK_X, DOCK_Y: where the iPhone's own icons are looked for, and the free place */
/* Where the app's icon is drawn. In the car (photos of 31 December 2026, made straight and measured against the four icons beside it) one of 58 at 532,778 lay 2 dots too far right and 3 too low; the
 * iPhone's own are 58 too, with their middle at about 559,804. Said to be right to a dot */
enum { DOCK_OWN = 58, DOCK_OWN_X = 530, DOCK_OWN_Y = 775 };
void screen_icon(const unsigned char *rgba);           /* two pictures of DOCK_OWN x DOCK_OWN one after the other, as it is and pressed, colours times opacity. They have to stay. Before screen_draw() is called; 0: none */
void screen_icon_on(int on, int pressed);              /* whether it is wanted in this view */
extern volatile int screen_dock;                       /* 1: the Dock is there with a free place, and the icon in it; 0: not, or not known yet; -1: there cannot be an icon */
int screen_waits(void);                                /* 1: the newest picture has not been looked at, as no other came after it: draw once more, please */
extern volatile int screen_covered;                    /* V60. 1: the page is shown over the picture. All goes on, but nothing is drawn, and no touch is the iPhone's */
int screen_tabbed(int x, int y);                       /* whether a touch there is the tab's: one that begins there is none of the iPhone's */
extern void (*volatile video_came)(void);              /* called for each decoded picture, on the decoder's thread: only pass a signal on */
extern volatile unsigned video_pictures, screen_drawn; /* how many have been decoded, and drawn */

/* ---- two fingers on the picture in full view: zoom, where the iPhone's app has that (Apple Maps from iOS 26 on). Off until you ask for it;
 * from the iPhone's next connection on. Works in a car with an IHU 3.2. If CarPlay takes no touches with it, turn it off and connect the iPhone again. ---- */
enum {
  PINCH_WENT_DOWN = -3,                                /* V60 0.8.0: as DIM_WENT_DOWN */
  PINCH_ONE,                                      /* this iPhone could not be told of two fingers: it has one, as ever */
  PINCH_OTHER,                                         /* this unit's DipoClient.dll is not known. Nothing was changed */
  PINCH_OFF, PINCH_WAITS,                              /* WAITS: for the iPhone to connect */
  PINCH_REPLUG,                                        /* it had connected before: it has to be unplugged and connected again */
  PINCH_TWO                                            /* this iPhone knows of two */
};
extern volatile int pinch_state;
void carplay_fingers(int fingers);                     /* 2 or 1. Remembered for the next starts */

/* ---- the iPhone's own map on the driver display (DIM), whatever is open on the middle screen. Off until you ask for it. EXPERIMENTAL: it may
 * stutter, freeze or stop CarPlay, and the unit may restart. It is there from the iPhone's next connection on, in the place of the car's own map,
 * which the driver has to have on show there. The middle screen comes first: when it falls behind, the map is turned off by itself. ---- */
enum {
  DIM_WENT_DOWN = -6,                                  /* V60 0.8.0: this app, DiPO.exe or the whole unit ended soon after an iPhone had connected with it: off until it is chosen anew */
  DIM_TOO_SLOW,                                   /* the middle screen fell behind: off until the iPhone's next connection */
  DIM_NO_DECODER,
  DIM_OTHER,                                           /* this unit has another DiPO.exe or DipoClient.dll than those it was made for. Nothing was changed */
  DIM_CLOSED,                                          /* DiPO.exe cannot be written */
  DIM_GIVEN_UP,                                        /* the iPhone did not connect with it, or the unit went down with it */
  DIM_OFF, DIM_WAITS,                                  /* WAITS: for an iPhone */
  DIM_REPLUG,                                          /* the iPhone was connected before: unplug it and connect it again */
  DIM_ASKED, DIM_NONE,                                 /* NONE: this iPhone sends no map */
  DIM_LIVE
};
extern volatile int dim_state, dim_rate, dim_chip;
extern volatile int carplay_route;                     /* who guides a route: 0 nobody, 1 the iPhone, 2 the car's own navigation. Only one can: the one that starts ends the other's */
void dim_map(int rate);                                /* pictures a second, 30 or 60; 0: off. Remembered for the next starts. An IHU 3.0 asks for 15, whatever is given here */
enum { SHOWS_TURNS, SHOWS_ETA, SHOWS_MAP };            /* V60 0.6, from ps-1985's core (4b60ce6): the map with the next turn, as it has been; with the time of arrival and no turn; nothing but the map. The iPhone's app draws them, so it has the last word */
extern volatile int dim_shows;
void dim_show(int what);                               /* SHOWS_..., from the iPhone's next connection on. Remembered too */
extern volatile int log_more;                          /* V60 0.7.0. 1: the log on the stick comes with the unit's own notes of its restarts, and with what the car's values looked like byte by byte. 0 after installing:
                                                        * those are the car's words, not the app's, and may hold numbers of the unit or names of telephones */
extern volatile int dim_far_slow;                      /* V60 0.7.0. 1: the larger picture (dim_far 1) was too much for the unit, so the usual size is told until dim_view() is called again */
extern volatile int dim_far;                           /* V60 0.6: how far the map is seen from. 0: as the display is, 1: a quarter farther, 2: a half */
void dim_view(int far);                                /* remembered too; from the next connection of the iPhone on */
extern volatile int dim_low;                           /* V60 0.7.2. 1: the iPhone is asked for a map DIM_LOW_ROWS rows lower, 640 x 336, so that the app's line (dim_picture.under) has its room under a map of the whole width, which is then not made smaller. From the next connection on. No car has shown it */
void dim_lower(int low);
enum { DIM_LOW_ROWS = 48 };
extern volatile int dim_typed;
void dim_type(int typed);                              /* V60 0.7.0: 1: the iPhone is told the type of the second screen (111), which some adapters for CarPlay without a cable need. Remembered, from the next connection on */
void dim_way(int chip);                                /* what decodes it. 0: the processor, so that the video chip is the middle screen's alone; 1: the video chip. Remembered too */

/* V60. A picture of the app's own in the map's place, while the map is turned on and nobody guides a route: 640 x 384, the brightnesses, then u and v by turns for
 * each two by two dots, as video has them (16 to 235). It takes the map's place, and gives it back as soon as the iPhone guides; while the car's own navigation does, the display is the car's.
 * It is on show without an iPhone too. The memory stays as it is until another picture has been given and that one has been on show. 0: none, the map is always there. Only on an IHU 3.2 */
void dim_own(const unsigned char *picture);
extern volatile int dim_own_first;                     /* V60 0.7.0. 1: that picture stays while the iPhone guides a route too, instead of its map. The car's own navigation still shows its own */
extern volatile int map_guided;                        /* read only. 1: the iPhone that is there guides a route, 2: the car's own navigation does, 0: nobody */

/* V60. EXPERIMENTAL: asks the iPhone to open an app. 1: Waze, 2: music, 3: the telephone. Only while the map is on and its stream is there; what came of it is in the log ("[open]") */
void carplay_open(int which);
/* ---- V60, 0.6: for what an app reads and draws by itself. Nothing of it does anything until the app sets it ---- */
extern void (*volatile carplay_beat)(unsigned now, int phone);      /* called on the core's own thread after each look at the unit's CarPlay program, some ten times a second, once that program is known. phone: 1 an iPhone is connected with CarPlay, 0 none, -1 (said once) that program has ended */
unsigned carplay_library(void);                        /* V60 0.7.2: where DipoClient.dll is in that program, 0: not known (yet). From carplay_beat only */
unsigned carplay_session(unsigned *to, unsigned words);      /* the first words of the iPhone's session there, and where it is; 0: none */
int carplay_peek(unsigned at, void *to, unsigned n);  /* that program's memory, read only; 0: it cannot be read there. From carplay_beat only */
/* A picture of the app's over the iPhone's map on the driver display: w x h dots at x, y of the display's 640 x 480, each alpha, red, green, blue with the colours times alpha already. It has to stay as it is while
 * it is named here; to change it, name another one and raise dim_over_number. 0: none. It is seen only while the map is */
typedef struct { const unsigned *dots; int x, y, w, h; int under; } dim_picture;      /* under, 0.6.1: so many rows of the display the map gives up at its lower end while this picture is there: it is made smaller, to the same shape, and the picture can lie under it instead of over it. 0: none */
extern const dim_picture *volatile dim_over;
extern const dim_picture *volatile dim_over_used;      /* the one that the display's thread draws from, or drew from last: a picture may be written to only while it is neither this nor dim_over */
extern volatile unsigned dim_over_number;

/* ---- touches ---- */
void carplay_press(void);                              /* a finger has come down on the picture in full view; where, the core finds out itself */

/* ---- the log: <data>out\view-NNNN.log, of the last three runs. %d %u %x %s %c, and %S for 16-bit text ---- */
enum { LOG_ERROR, LOG_INFO, LOG_DETAIL };
void log_line(int level, const char *f, ...);          /* from any thread, never waits for the disk. Nothing private belongs into it */
void log_sync(void);                                   /* waits until all of it is on the disk, a second at most: before a step that may end badly */
#define LOGE(...) log_line(LOG_ERROR, __VA_ARGS__)
#define LOG(...) log_line(LOG_INFO, __VA_ARGS__)
#define LOGD(...) log_line(LOG_DETAIL, __VA_ARGS__)
#ifdef __cplusplus
}
#endif
