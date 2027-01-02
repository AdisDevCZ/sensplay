/* map.c - the iPhone's own map for the driver display (DIM): has inside.c put into the unit's DiPO.exe (into.c), takes from there what the iPhone sends for a
 * second screen, and gives it to a decoder of its own (map_video.c). display.c draws what comes out. See inside.c for how the iPhone is asked.
 * From Lysview 2.0 by Zephyre195. Changed for this core: 60 pictures a second can be asked for, the middle screen keeps its own 60, and the map is
 * turned off when the middle screen falls behind beside it (dim_watch).
 *
 * Everything runs on carplay.c's thread and is in memory only: when the unit restarts, it is as it was. The code stays in DiPO.exe when
 * the app ends, as the iPhone is connected with it; the next start finds it there. If the iPhone cannot connect with it three times, or the unit went
 * down once soon after it had connected, it is turned off by itself (fuse_beat). Nothing of this runs before dim_map() is called. */
#include "internal.h"
#include "h264.h"
#include "inside.h"

volatile int dim_state, dim_rate, dim_far, dim_shows;                      /* DIM_..., and what was chosen last */
static volatile int on, changed;                       /* from the page */
static int stream_now(void);
static int strikes, slow;                              /* see dim_watch */
/* An IHU 3.0 has one decoder, which the middle screen needs, and a weak processor: 14 to 15 a second went well in a car when 15 were asked for, and of 30 it drew 10
 * (Stormbreaker 0.1.8 and 0.1.12). Whatever is chosen counts as "on" there */
enum { RATE_30 = 15 };
static int larger(void);
/* V60 0.6.1: the larger picture, 960 x 576, is decoded on the processor by one thread. In the car (0.6.0, a drive of 31 December 2026) that took 7 to 11 ms a picture while the car stood and 34 to 45 ms while the
 * map moved: 830 to 948 ms of every second for the 21 to 27 pictures it managed of the 28 to 30 that came, so it fell behind, pictures were lost ten times in 76 seconds, and the map ended. Half as many
 * pictures are asked for with it: 15 of 45 ms are 675 ms of a second. That an iPhone sends 15 when told so is known from an IHU 3.0 (above), not from this car */
enum { RATE_LARGER = 15 };
/* V60 0.8.1: that is the processor's limit. When the video chip decodes the map (dim_chip), 30 are asked for. If the chip does not do and the processor takes over (map_chip_failed), or pictures are lost at 30,
 * that is remembered (the mark map-far-calm), and from the next connection on it is 15 again, until the way or the view is chosen anew. A connection that runs keeps the rate it was told */
enum { RATE_LARGER_CHIP = 30 };
static int fast_next, fast_there;                      /* what the next iPhone is to be told, and what the one that is there was: the larger picture at 30 */
static volatile int far_calm;
static u32 asked_rate(void) { return carplay_plane ? RATE_30 : larger() ? fast_next ? RATE_LARGER_CHIP : RATE_LARGER : (u32)dim_rate; }
enum { MAP_W = 640, MAP_H = 384 };                     /* the rows of the driver display that can be seen, in whole blocks of 16 */
/* What can be seen of it between the gauges, measured on a photo of the test colours: 463 of the 640 dots at the narrowest place, in the middle. An
 * iPhone puts the turn card at the side from 660 * 0.153 mm / (115 mm / 640) = 562 dots on, and above the map only if 0.3 of the height is more than
 * 115 * 0.153 / (115 / 640) = 98 dots, so at least 327. */
enum { SAFE_X = 96, SAFE_Y = 16, SAFE_W = 448, SAFE_H = 352 };
/* topAligned: the turn card is above the map. Without it an iPhone puts the card in a column at the side while it navigates, and moves the
 * middle of the map away from that (0.10.1, in a car); it keeps room for the column even where no card is shown. */
/* V60 0.6: more of the map around the car, dim_view(). Two ways, and no car has shown either:
 * 1: a larger picture. The iPhone is told of a display of 960 x 576 dots on 172 x 104 mm, as many dots in a millimetre as before, and what it sends is made two thirds as large (display.c, convert.c).
 *    An app that draws to a scale in points, as Waze is said to, shows one and a half times as much in each direction. It costs 2.25 times the dots to decode. Not on an IHU 3.0, whose decoder has no time for it.
 * 2: only the millimetres, 172 x 103 with the same 640 x 384 dots: it changes something only if the iPhone then draws one dot for a point instead of two. Costs nothing. */
enum { WIDE_MM = 115, HIGH_MM = 69 };                  /* as many dots in a millimetre as on the middle screen */
static volatile int choice = 1;                         /* dim_far or dim_shows may be another than DiPO.exe has: looked at only then, as map_beat() runs very often */
static int low_next;                                   /* V60 0.7.2: dim_low, as far_next */
static int far_next, shows_next, next_set;             /* what DiPO.exe is told: dim_far and dim_shows as they were when no iPhone was connected last (or at the first look), so that nothing of a choice reaches an iPhone that is there */
static int larger(void) { return far_next == 1 && !carplay_plane; }
/* V60 0.7.0: a fuse for the larger picture. If the decoder does not keep up with it, which shows as pictures lost FAR_LOST_MOST times within FAR_LOST_MS or as a rest from asking, that is
 * remembered (the mark map-far-slow), and from the iPhone's next connection on it gets the usual size again, until the driver chooses the larger one anew. The map that is there goes on meanwhile */
enum { FAR_LOST_MOST = 3, FAR_LOST_MS = 60000 };
volatile int dim_far_slow;
static int far_wanted(void) { return dim_far == 1 && dim_far_slow ? 0 : dim_far; }
static int fast_wanted(void) { return far_wanted() == 1 && dim_chip && !map_chip_failed && !far_calm && !carplay_plane; }
static int gave_way;                                   /* 0.7.0, after its review: it gave way while this iPhone is connected. That iPhone keeps the larger picture and its map goes on, so nothing has to be told anew:
                                                        * without this the state was DIM_REPLUG from then on, and the page took its shortcuts for unusable though the map was there */
static void far_too_much(const char *why)
{
  if (!larger() || dim_far_slow) return;
  if (fast_there) {                                    /* V60 0.8.1: first with half as many pictures; only if that is too much as well, the usual size */
    if (!far_calm) { far_calm = 1; keep_mark(L"map-far-calm", 1); choice = 1; LOGE("[map] the larger picture at 30 a second is too much for this unit (%s): 15 from the next connection on", why); }
    return;
  }
  dim_far_slow = 1; gave_way = 1; keep_mark(L"map-far-slow", 1); choice = 1;
  LOGE("[map] the larger picture is too much for this unit (%s): the usual size from the next connection on", why);
}      /* asked_rate() above goes by it too */
static void told_size(u32 *size, u32 *safe)                /* width, height, wide_mm, high_mm; x, y, width, height of what can be seen */
{
  size[0] = MAP_W; size[1] = MAP_H; size[2] = WIDE_MM; size[3] = HIGH_MM;
  safe[0] = SAFE_X; safe[1] = SAFE_Y; safe[2] = SAFE_W; safe[3] = SAFE_H;
  if (larger()) { size[0] = FAR_W; size[1] = FAR_H; size[2] = 172; size[3] = 104; for (int i = 0; i < 4; i++) safe[i] = safe[i] * 3 / 2; }
  else if (far_next == 2) { size[2] = WIDE_MM * 3 / 2; size[3] = HIGH_MM * 3 / 2; }
  if (low_next && !larger()) { size[3] = size[3] * (MAP_H - DIM_LOW_ROWS) / MAP_H; size[1] = MAP_H - DIM_LOW_ROWS; safe[3] = SAFE_H - DIM_LOW_ROWS; }      /* V60 0.7.2: as many dots in a millimetre as before */
}
typedef char order_check[__builtin_offsetof(inside, height) == __builtin_offsetof(inside, width) + 4 && __builtin_offsetof(inside, wide_mm) == __builtin_offsetof(inside, width) + 8 && __builtin_offsetof(inside, high_mm) == __builtin_offsetof(inside, width) + 12 ? 1 : -1];
#define TOLD_NEXT (dim_rate + 1000 * far_next + 100000 * shows_next)       /* what the next /info says */
#define TOLD_NOW (dim_rate + 1000 * (gave_way ? far_next : far_wanted()) + 100000 * dim_shows)           /* what an iPhone has to be told anew */
/* .../map: without the card. It keeps topAligned, as an iPhone leaves room for the column otherwise, card or not. The two without the card are from ps-1985's core (4b60ce6, GPL 2), who has
 * not tried them in a car; here the one with the turn stays what it is if nothing is chosen, with the area it has had. */
static const char *const URL[] = {
  [SHOWS_TURNS] = "maps:/car/instrumentcluster?showETA=yes&maneuverLayout=topAligned",
  [SHOWS_ETA] = "maps:/car/instrumentcluster/map?showETA=yes&maneuverLayout=topAligned",
  [SHOWS_MAP] = "maps:/car/instrumentcluster/map?showETA=no&maneuverLayout=topAligned",
};

static u32 there;                                      /* where our memory is in DiPO.exe (into.c), once it is ready for the map */
static struct { u32 infos, sessions, setups, asked, came, ended, bad, port, error, sealed; } is, was;
#define AT(what) (there + (u32)__builtin_offsetof(inside, what))
typedef char counters_check[__builtin_offsetof(inside, sealed) - __builtin_offsetof(inside, infos) + 4 == sizeof is ? 1 : -1];

/* what the map needs of what into.c puts there. 1: it is ready; 0: not yet; below 0: DIM_... */
static int ready(u32 now)
{
  static u32 room_in;                                  /* the one that has room for the pictures already */
  int r = !dipo_map ? INTO_OTHER : into_ready(now);
  if (r == INTO_OTHER || (r > 0 && !into_has_map)) return DIM_OTHER;
  if (r <= 0) return r ? DIM_CLOSED : 0;
  there = into_at;
  if (room_in == there) return 1;
  u32 room = 0;
  if (!dipo_peek(AT(room), &room, 4)) return 0;
  if (!room) {                                         /* 1.5 MB, so not before it is wanted */
    inside *p = ihu_alloc(sizeof *p);
    u32 first = __builtin_offsetof(inside, width), bytes = __builtin_offsetof(inside, room) - first, texts = __builtin_offsetof(inside, key_url), text_bytes = __builtin_offsetof(inside, on) - texts;
    u32 at = into_room(INSIDE_ROOM + INSIDE_RING), ring = at + INSIDE_ROOM;
    if (!p || !at) { LOGE("[map] no memory in DiPO.exe, error %u", GetLastError()); if (p) ihu_free(p); return DIM_CLOSED; }
    told_size(&p->width, p->safe); p->fps = asked_rate(); p->typed = dim_typed != 0;
    fmt(p->key_url, sizeof p->key_url, "initialURL"); fmt(p->key_features, sizeof p->key_features, "enabledFeatures"); fmt(p->alt, sizeof p->alt, "altScreen");
    fmt(p->areas, sizeof p->areas, "viewAreas"); fmt(p->key_first, sizeof p->key_first, "initialViewArea"); fmt(p->key_safe, sizeof p->key_safe, "safeArea");
    fmt(p->key_x, sizeof p->key_x, "originXPixels"); fmt(p->key_y, sizeof p->key_y, "originYPixels"); fmt(p->show, sizeof p->show, "showUI"); fmt(p->extended, sizeof p->extended, "extendedFeatures"); fmt(p->request, sizeof p->request, "requestUI");
    fmt(p->id, sizeof p->id, "b8000000-5056-4d41-8000-0000000000b8");
    int ok = dipo_poke(AT(width), &p->width, bytes) && dipo_poke(AT(key_url), p->key_url, text_bytes) && dipo_poke(AT(ring), &ring, 4) && dipo_poke(AT(room), &at, 4);      /* room is last: with it, all is there */
    ihu_free(p);
    if (!ok) return DIM_CLOSED;
    LOG("[map] %u KB for its pictures at %x", (INSIDE_ROOM + INSIDE_RING) >> 10, at);
  }
  room_in = there;
  return 1;
}

/* ---- the stream ---- */
static u8 *record;
static u32 at, frames;
static int need_key, running, over;                   /* need_key: only a whole picture helps; over: and none will come before the next connection */
static int wants_key, asks, asks_all, no_asking;       /* wants_key: one has to be asked for; asks: how often it was, without an answer; no_asking: that did harm */
static u32 asked_at, began_at, keys_then;
enum { MOST_ASKS = 3, MOST_ASKS_ALL = 10, ASK_EVERY = 2000, ASK_REST = 60000 };
static int resting;                                    /* V60 0.6.1: asked often enough for now; again after ASK_REST */
static u32 rest_from, eased_at;
static h264_sps shape;

/* An iPhone sends one whole picture of the map by itself, the first, so no picture may be left out: they wait in the ring. If that one is gone, it is
 * asked for another (key_wanted in inside.c). Lysview 2.0 asked in a way that gave one of the middle screen instead, 965 times in a car, and CarPlay's
 * picture ended with that. So it is asked a few times only, and never again once it answers with the middle screen or CarPlay ends.
 * V60 0.6.1: "a few times" was three without an answer or ten in all, and then the map was over until the iPhone was connected anew. A map that falls behind while the car is driven needs a whole picture
 * now and then, and each was answered within a third of a second in the car (0.6.0, ten times in 76 seconds): at the eleventh the map was gone for the rest of the drive. Now an ask that was answered
 * does not count; after three without an answer, or ten of them in all, it rests for a minute and asks again, and of the ten one is forgotten every minute. What did harm still ends it for good. */
static void broken(const char *why) { if (!wants_key && !over) LOG("[map] %s: a whole one is needed", why); need_key = wants_key = 1; }
static void asked_enough(const char *why)
{
  LOGE("[map] %s: no map before the iPhone's next connection", why);
  over = 1; wants_key = 0;
  map_asking(0);
}
static int stream_now(void);
static void ask_for_key(u32 now, int session)
{
  static const u32 yes = 1;
  static int live_was;
  int live = carplay_live, ended = live_was == LIVE_YES && live != LIVE_YES;
  live_was = live;
  /* V60: the camera and a call end the middle screen's picture, and it begins with a whole one after them. That is not the asking's doing, which would never be done again else, and the map would be over */
  if (carplay_lent) { if (asks) { asked_at = now; keys_then = carplay_keys(); } return; }
  if (!wants_key || !stream_now() || over || slow > 1) return;
  if (session != 3 && session != 4) return;            /* the cable was pulled: that ends CarPlay too, and says nothing about the asking */
  if (asks && ended) { no_asking = 1; asked_enough("CarPlay's picture ended after it was asked for"); return; }
  if (asks && now - asked_at >= ASK_EVERY - 500 && live == LIVE_YES && carplay_keys() != keys_then) { no_asking = 1; asked_enough("the iPhone sent a picture of the middle screen instead"); return; }
  if (asks && now - asked_at < ASK_EVERY) return;
  if (no_asking) { asked_enough("asking did harm before"); return; }
  if (asks_all && now - eased_at >= ASK_REST) { asks_all--; eased_at = now; }
  if (resting) {
    if (now - rest_from < ASK_REST) return;
    resting = 0;
    LOG("[map] rested for a minute: it may be asked again");
  }
  if (asks >= MOST_ASKS || asks_all >= MOST_ASKS_ALL) {
    LOGE("[map] %s: not asked for a minute", asks >= MOST_ASKS ? "no whole picture came" : "asked ten times within minutes");
    resting = 1; rest_from = now; asks = 0; far_too_much("a whole picture did not come");
    map_asking(0);
    return;
  }
  if (session != 4 || live == LIVE_ASKED || now - began_at < 1000) return;      /* not while anything connects */
  if (!asks_all) eased_at = now;
  keys_then = carplay_keys(); asked_at = now; asks++; asks_all++;
  map_asking(1);
  LOG("[map] the iPhone is asked for a whole picture, time %d", asks);
  if (!dipo_poke(AT(key_wanted), &yes, 4)) asked_enough("it cannot be asked");
}

static void settings(const u8 *a, u32 n, u32 now)      /* an "avcC" record: the stream's settings, each with its length in two bytes */
{
  static u8 o[INSIDE_SETTINGS + 64];
  u32 m = 0, k = 6;
  h264_sps s;
  char h[120];
  int good = 0;
  LOG("[map] settings, %u bytes: %s", n, hex_text(h, sizeof h, a, n, 38));
  if (n < 8 || n > INSIDE_SETTINGS || a[0] != 1) return;
  for (int set = 0; set < 2; set++) {
    for (int c = set ? k < n ? a[k++] : 0 : a[5] & 31; c > 0; c--) {
      u32 l = k + 2 <= n ? (u32)a[k] << 8 | a[k + 1] : ~0u;
      if (l > n - k - 2 || k + 2 > n || m + 4 + l > sizeof o) { LOGE("[map] settings that cannot be read"); return; }
      if (!set && !good) good = h264_read_sps(&s, a + k + 2, l);
      memset(o + m, 0, 3); o[m + 3] = 1; memcpy(o + m + 4, a + k + 2, l);
      m += 4 + l; k += 2 + l;
    }
  }
  if (!good || s.width < 16 || s.height < 16 || s.width > 1280 || s.height > 1024) { LOGE("[map] a stream that cannot be shown"); return; }
  if (!running || s.width != shape.width || s.height != shape.height) {
    shape = s; running = 1;
    LOG("[map] the iPhone sends %dx%d, profile %d, level %d", s.width, s.height, s.profile, s.level);
    map_start((s.width + 15) & ~15, (s.height + 15) & ~15, 0, 0, s.width, s.height);
  }
  need_key = 1;
  map_push(o, m, now, 1);
}

static void picture(u8 *p, u32 n, u32 now)
{
  h264_info i;
  if (!running) return;
  if (map_lost) { map_lost = 0; broken("a broken picture"); }
  h264_take(&i, p, n);
  if (!i.starts || i.bad) return;
  if (need_key && !(i.types & 1 << 5)) return;
  if (wants_key && asks) {                             /* V60 0.6.1: one that was answered does not count towards the ten */
    LOG("[map] a whole picture came %u ms after it was asked for", now - asked_at); map_asking(0);
    asks_all = asks_all > asks ? asks_all - asks : 0;
    static u32 answered; if (++answered % 10 == 0) LOGE("[map] pictures of the map were lost %u times: its decoder does not keep up", answered);
    static u32 lost_at[FAR_LOST_MOST]; static int lost_n;
    lost_at[lost_n++ % FAR_LOST_MOST] = now | 1;
    if (lost_n >= FAR_LOST_MOST && now - lost_at[lost_n % FAR_LOST_MOST] < FAR_LOST_MS) far_too_much("pictures were lost three times in a minute");
  }
  need_key = over = wants_key = asks = resting = 0; frames++;
  map_push(p, n, now, 0);
}

static int from_ring(u32 from, u8 *to, u32 n)
{
  u32 k = from & (INSIDE_RING - 1), first = INSIDE_RING - k < n ? INSIDE_RING - k : n, ring = 0;
  return dipo_peek(AT(ring), &ring, 4) && ring && dipo_peek(ring + k, to, first) && (first == n || dipo_peek(ring, to + first, n - first));
}

static void begin(u32 now)                             /* a stream that runs already, or a new one */
{
  u32 n = 0, start = 0, put = 0;
  if (!record && !(record = ihu_alloc(INSIDE_ROOM + 8))) return;
  running = 0; frames = 0; need_key = over = wants_key = asks = asks_all = resting = 0; began_at = now;
  if (!dipo_peek(AT(start), &start, 4) || !dipo_peek(AT(put), &put, 4)) return;
  at = start;
  if (put - start <= INSIDE_RING) return;              /* all of it is there still */
  at = put;
  if (dipo_peek(AT(settings_bytes), &n, 4) && n && n <= INSIDE_SETTINGS && dipo_peek(AT(settings), record, n)) settings(record, n, now);
  broken("its first picture is gone");
}

static void take(u32 now)
{
  u32 put, head[2];
  if (!record || !dipo_peek(AT(put), &put, 4)) return;
  while (at != put && !(running && map_room() < 2)) {
    u32 whole = 0;
    int ok = put - at <= INSIDE_RING && from_ring(at, (u8 *)head, 8) && head[0] <= INSIDE_ROOM && (whole = (head[0] + 3) & ~3u) + 8 <= put - at && from_ring(at + 8, record, whole);
    u32 then = put;
    if (!ok || !dipo_peek(AT(put), &then, 4) || then - at > INSIDE_RING) { at = then; broken("too late for a picture"); return; }
    at += 8 + whole;
    if (head[1] == 1) settings(record, head[0], now); else picture(record, head[0], now);
  }
}

static void stop(void) { if (running) map_stop(); running = 0; }

/* ---- */
static void give_up(int why) { LOGE("[map] turned off: %d", why); stop(); on = 0; dim_state = why; map_mark(0); }

static int stream, active, told, lost;                 /* the iPhone sends; `on` has reached DiPO.exe; the rate it was told, -1: none; it was unplugged while it sent */
static int stream_now(void) { return stream; }
static int tell(u32 want)                              /* what the next iPhone is to be told */
{
  u32 rate = asked_rate(), size[4], safe[4];
  told_size(size, safe);
  if (!dipo_poke(AT(width), size, sizeof size) || !dipo_poke(AT(safe), safe, sizeof safe)) return 0;
  char url[sizeof ((inside *)0)->url] = { 0 };
  int shows = shows_next;
  fmt(url, sizeof url, "%s", URL[shows == SHOWS_ETA || shows == SHOWS_MAP ? shows : SHOWS_TURNS]);
  u32 typed = dim_typed != 0;
  return dipo_poke(AT(url), url, sizeof url) && dipo_poke(AT(fps), &rate, 4) && dipo_poke(AT(typed), &typed, 4) && dipo_poke(AT(on), &want, 4);
}

int map_gap(void) { return dim_rate > 30 && !carplay_plane ? 15 : 30; }  /* ms from one picture on the driver display to the next, at least: its chip takes over a new one 60 times a second */

/* The middle screen comes first. Step 1: the map is not drawn any more, and the car's own is there again. Step 2: it is not decoded any more
 * either, which is not to be undone before the iPhone connects anew. */
/* V60 0.6.1: step 1 was for the rest of the connection too. Now the map is drawn again after STEP_BACK_MS in which the middle screen did well, MOST_STEPS_BACK times for each stream; after that it stays as it was */
enum { STEP_BACK_MS = 30000, MOST_STEPS_BACK = 3 };
static u32 stepped_at;
static int steps_back;
static void step_aside(const char *why)
{
  strikes = 0;
  stepped_at = GetTickCount();
  if (!slow++) { LOGE("[map] the middle screen falls behind beside it (%s): not drawn any more", why); display_show(0); }
  else { LOGE("[map] and still does (%s): not decoded any more either", why); stop(); over = 1; }
}
/* at once: pictures of the middle screen wait for their decoder, which loses them, and with them the stream, when 24 do. Not in its first three
 * seconds, as they wait there until the decoder is open */
static void look_at_middle(u32 now)
{
  static u32 live_since, full_since;
  /* V60: after the camera or a call the middle screen's stream begins anew, and pictures wait there just as at its start. In a car (30 December 2026) 21 of 24 places were taken for a moment after the camera, and this
   * would have ended the map. Nothing is drawn on the driver display anyway while six wait (display.c) */
  if (carplay_lent) { live_since = full_since = 0; return; }
  /* From alew3's core (b661bd0; the way is danlovegrove's): the three seconds begin with each stream. An adapter for CarPlay without a cable that takes the screen again sends up to 61 pictures at once, which is no sign of a middle screen that falls behind */
  if (carplay_live != LIVE_YES || !car_streams()) { live_since = full_since = 0; return; }
  if (!live_since) live_since = now | 1;
  if (slow == 1 && steps_back < MOST_STEPS_BACK && now - stepped_at >= STEP_BACK_MS && carplay_waits() <= 2) {
    slow = 0; strikes = 0; steps_back++;
    LOG("[map] %d seconds later the middle screen does well: the map is drawn again, time %d of %d", STEP_BACK_MS / 1000, steps_back, MOST_STEPS_BACK);
  }
  if (!stream || slow > 1 || now - live_since < 3000 || carplay_waits() <= 10) { full_since = 0; return; }
  if (!full_since) full_since = now | 1;
  if ((int)(now - full_since) >= (slow ? 300 : 100)) { full_since = 0; step_aside("its pictures wait"); }
}
/* and every five seconds, how it does on the whole: two bad times in a row are one too many */
void dim_watch(u32 came, u32 decoded, u32 drawn)
{
  int bad = (came >= 10 && decoded * 100 < came * 85) || (came >= 30 && drawn < 20);
  if (!on || !stream || slow > 1 || !bad) { strikes = 0; return; }
  LOG("[map] the middle screen does badly beside it: a second, %u came, %u decoded, %u drawn", came, decoded, drawn);
  if (++strikes == 2) step_aside("on the whole");
}

static void numbers(u32 now)                           /* every five seconds: what it does and what it takes */
{
  static u32 from, frames_then, pictures_then, drawn_then, ms_then, drawing_then;
  u32 t = now - from;
  if (from && t < 5000) return;
  if (from && t < 8000 && stream && frames > frames_then)
    LOG("[map] a second: %u came, %u ready, %u drawn; the processor was at it for %u ms, drawing took %u ms; %d places free", (frames - frames_then) * 1000 / t, (map_pictures - pictures_then) * 1000 / t,
        (display_drawn - drawn_then) * 1000 / t, (map_ms - ms_then) * 1000 / t, (display_ms - drawing_then) * 1000 / t, map_room());
  from = now | 1; frames_then = frames; pictures_then = map_pictures; drawn_then = display_drawn; ms_then = map_ms; drawing_then = display_ms;
}

/* ---- V60: the app's own picture in the map's place while nobody guides ---- */
static const u8 *volatile own_picture;
static volatile int own_turn;
static volatile u32 own_number;
void dim_own(const unsigned char *picture) { own_picture = picture; own_number++; }      /* 0.7.0: counted, as the same memory may come again with another picture in it */
u32 map_own_number(void) { return own_number; }
volatile int dim_own_first;                            /* V60 0.7.0: the app's own picture stays even while the iPhone guides a route, as the driver chose a clock for that */
volatile int map_guided;                               /* 1: the iPhone that is there guides a route, 2: the car's own navigation does */
const u8 *map_own(void) { return own_turn ? own_picture : 0; }

/* V60 0.6.1. When the map is not live for a moment while the iPhone is there, as when a whole picture has to be asked for or its stream begins anew, its last picture stays on the driver display for
 * MAP_STAYS_MS; only if it lasts longer does the clock come, or the car's own picture. In the car (0.6.0, a video of 31 December 2026) the clock was there for about a tenth of a second in the middle of a
 * route. map_holds says so to display.c, which has no picture to draw then and leaves the last one where it is. Why it was not live goes into the log, each time */
enum { MAP_STAYS_MS = 2000 };
volatile int map_holds;
enum { MAPS_TURN, OWN_TURN, CARS_TURN };
static int whose_turn(u32 now, int phone, int live)
{
  static u32 lived;                                    /* when the map was last live */
  static int paused;
  static u32 guided;                                   /* when somebody did last: a new way is worked out, or the next place is set out for, and that is no end */
  static int was;
  int route = !phone && carplay_route == 1 ? 0 : carplay_route, turn = MAPS_TURN;      /* a pulled cable: what the iPhone guided is over */
  if (route) guided = now | 1;
  map_guided = route;
  if (!phone) lived = 0;
  if (lived && (!live) != paused) {
    paused = !live;
    if (paused) LOG("[map] not live any more: its stream %d (come %u, ended %u), %u pictures, a whole one needed %d, asked for %d times, over %d, the decoder failed %d, slow %d, %d places free; a route %d",
                    stream, is.came, is.ended, frames, need_key, asks_all, over, map_failed, slow, map_room(), route);
    else LOG("[map] live again, %u ms after it last was", now - lived);
  }
  if (live) lived = now | 1;
  if (!lived) paused = 0;
  map_holds = !carplay_plane && !slow && phone && !live && lived && now - lived < MAP_STAYS_MS;
  if (own_picture && !carplay_plane) turn = slow || route == 2 ? CARS_TURN : route && dim_own_first ? OWN_TURN : route && (live || map_holds) ? MAPS_TURN : route ? OWN_TURN : guided && now - guided < 3000 ? was : OWN_TURN;
  if (turn != was) { was = turn; LOG("[map] between the dials: %s", turn == OWN_TURN ? "the app's own picture, as nobody guides or no map has come yet" : turn == CARS_TURN ? "the car's own" : "the iPhone's map"); }
  own_turn = turn == OWN_TURN;
  return turn;
}

/* ---- V60: an app on the iPhone, opened from the car's page. A trial: whether an iPhone follows is not known. The command goes by the way that the map's own take,
 * inside DiPO.exe, and only while the map's stream is there, as it is that one's thread that sends it ---- */
static volatile int open_which;
void carplay_open(int which) { open_which = which; }
static void open_app(u32 now, int phone)
{
  static const char *const URLS[] = { 0, "waze:", "music:", "mobilephone:", "comgooglemaps:", "maps:" };      /* V60 0.6.1: 4 and 5, Google Maps and Apple's own, for the choice of what the page's arrow opens. Not tried in a car */
  static u32 sent, looked, then[3];
  u32 is_now[3];
  int which = open_which;
  if (which) {
    open_which = 0; sent = 0;
    if (which < 1 || which > 5) return;
    static const u32 yes = 1;
    char address[sizeof ((inside *)0)->address] = { 0 };
    fmt(address, sizeof address, "%s", URLS[which]);
    if (!on || !active || !stream || !phone) { LOG("[open] %s is not sent: map %d, its stream %d, iPhone %d", URLS[which], on, stream, phone); return; }
    if (!dipo_peek(AT(opens), then, sizeof then) || !dipo_poke(AT(address), address, sizeof address) || !dipo_poke(AT(open_wanted), &yes, 4)) { LOG("[open] %s: DiPO.exe cannot be reached", URLS[which]); return; }
    LOG("[open] %s is to be opened on the iPhone", URLS[which]);
    sent = now | 1; looked = now;
  }
  if (!sent || (int)(now - looked) < 100) return;
  looked = now;
  if (!active || !dipo_peek(AT(opens), is_now, sizeof is_now)) { sent = 0; return; }
  if (is_now[0] != then[0]) { LOG("[open] sent after %u ms", now - sent); then[0] = is_now[0]; }
  if (is_now[1] != then[1]) { LOG("[open] answered after %u ms: %x", now - sent, is_now[2]); then[1] = is_now[1]; }
  if ((int)(now - sent) > 5000) { LOG("[open] watched for 5 seconds"); sent = 0; }
}

/* V60: the map after the camera or a call: told of by others, it is gone then or stands still. What it did in the ten seconds after it goes into the log. An iPhone sends 30 pictures a second even of a map that stands still
 * (seen in the car), so if none has come for three seconds, though they did before the camera, it is told once more to show the map, as at the start of its stream. Once for each time */
static void after_camera(u32 now, int phone)
{
  static u32 over_at, last_came, frames_was, came, ready_then, drawn_then, silent;
  static int lent_was, waits, told_again, sent_before;
  static const u32 yes = 1;
  int lent = carplay_lent;
  if (frames != frames_was) { frames_was = frames; if (last_came && (int)(now - last_came) > (int)silent) silent = now - last_came; last_came = now | 1; }      /* `| 1` may be a moment ahead of now, hence the signs */
  if (lent == 1 && lent_was != 1) { sent_before = stream && last_came && (int)(now - last_came) < 1000; over_at = 0; }
  if (lent_was == 1 && lent != 1) { over_at = now | 1; came = frames; ready_then = map_pictures; drawn_then = display_drawn; waits = told_again = 0; silent = 0; }
  lent_was = lent;
  if (!over_at) return;
  if (!on || !active || !phone) { over_at = 0; return; }
  if (carplay_waits() > waits) waits = carplay_waits();
  if (sent_before && stream && !told_again && (int)(now - over_at) > 3000 && (int)(now - last_came) > 3000) {
    told_again = 1;
    LOGE("[map] the iPhone has sent nothing for %u ms since the camera or a call: told once more to show the map", now - last_came);
    dipo_poke(AT(show_wanted), &yes, 4);
  }
  if ((int)(now - over_at) < 10000) return;
  LOG("[map] ten seconds after the camera or a call: state %d, on the display %d; %u came, %u ready, %u drawn, at most %u ms without one; %d of the middle screen's waited at once; asked for a whole one %d times",
      dim_state, display_state, frames - came, map_pictures - ready_then, display_drawn - drawn_then, silent, waits, asks_all);
  over_at = 0;
}

/* V60 0.8.0: a fuse for all that goes into DiPO.exe, the map and two fingers. From the moment that an iPhone begins to connect, and each time that it asks what the car has, the mark map-try is there, until all has gone well
 * for FUSE_MS. A start that finds it knows that the last run was cut short just then: map_remembered(). If DiPO.exe alone ends within that time, it is known at once.
 * It does not know an adapter for CarPlay without a cable from an iPhone: what such a one does differently comes only after the iPhone has been told of the second screen */
enum { FUSE_MS = 20000 };
static u32 risky;                                      /* since when; 0: not */
static void fuse_set(u32 now) { if (!risky) map_trying(1); risky = now | 1; }
void fuse_beat(u32 now, int session)
{
  static int before;
  int comes = session > 1;
  if (comes != before) { before = comes; if (comes && into_at && (on || pinch_wakes)) fuse_set(now); }
  if (risky && (int)(now - risky) > FUSE_MS) { risky = 0; map_trying(0); }
}
void fuse_blown(void)                                  /* DiPO.exe has ended */
{
  if (!risky) return;
  risky = 0;
  int map = on, pinch = pinch_fell();
  LOGE("[map] DiPO.exe has ended soon after an iPhone had connected: what goes into it is left off");
  on = 0; if (map) dim_state = DIM_WENT_DOWN;
  went_down(map, pinch);
}

void map_beat(u32 now, int session)                    /* session: 3, 4: an iPhone is connected with CarPlay */
{
  static u32 looked, taken, drawn_at, tries_at, held, since;
  static int tries, phone_was;
  static int chip_was;
  if (map_chip_failed && !chip_was) {                  /* V60 0.8.1: told by the decoder's thread. The chip may fail with each start: the next one begins with 15 */
    chip_was = 1; choice = 1;
    if (!far_calm && fast_there) { far_calm = 1; keep_mark(L"map-far-calm", 1); LOG("[map] the video chip did not do: the larger picture comes 15 times a second from the next connection on"); }
  }
  open_app(now, session == 3 || session == 4);
  after_camera(now, session == 3 || session == 4);
  if (choice && (!next_set || (!(session == 3 || session == 4) && !stream))) {      /* V60 0.6: the first look, or no iPhone and none that still sends */
    choice = 0;                                        /* before they are read: one that is made just now is seen the next time */
    static int typed_next;
    int fast = fast_wanted(), other = !next_set || fast_next != fast || far_next != far_wanted() || shows_next != dim_shows || typed_next != dim_typed || low_next != dim_low;
    next_set = 1; fast_next = fast; far_next = far_wanted(); shows_next = dim_shows; typed_next = dim_typed; low_next = dim_low;
    if (other && there) tell((u32)on);
  }
  if (changed) {
    changed = 0; tries = 0; slow = slow > 1 ? slow : 0; strikes = 0;
    if (there) tell((u32)on);
    if (!on) dim_state = DIM_OFF;
    else if (dim_state <= 0) dim_state = DIM_WAITS;
  }
  if (!on) {                                           /* what the iPhone sends already is decoded on, unseen: turned on again, it needs every picture */
    map_holds = 0;
    if (display_state == DISPLAY_MAP) display_show(0);
    if (!active || now - taken < 8) return;
    taken = now;
    if (!dipo_peek(AT(infos), &is, sizeof is) || is.came != was.came || is.came == is.ended) { stop(); active = stream = 0; return; }
    if (stream && slow < 2) take(now);
    return;
  }
  if (!there) {
    int r = ready(now);
    if (r < 0) { give_up(r); return; }
    if (!r) return;
    active = 0; told = TOLD_NEXT; fast_there = fast_next; gave_way = 0;
  }
  into_ready(now);
  if (!active) {
    if (!dipo_peek(AT(infos), &is, sizeof is) || !tell(1)) { map_gone(); return; }
    was = is; active = 1; since = now; lost = 0;
    stream = is.came != is.ended;                      /* turned on again, or the app was started anew, while it is sent */
    if (stream) begin(now); else told = -1;
  }
  int phone = session == 3 || session == 4;
  if (phone_was && !phone) {                           /* a pulled cable does not end the stream inside: it waits on */
    static const u32 no = 0;
    lost = 1;
    dipo_poke(AT(key_wanted), &no, 4);                 /* the session that it would be asked with is gone. The same for the next two */
    dipo_poke(AT(show_wanted), &no, 4); dipo_poke(AT(open_wanted), &no, 4);
    map_asking(0);
  }
  phone_was = phone;
  if (now - looked >= 100) {
    looked = now;
    if (!dipo_peek(AT(infos), &is, sizeof is)) return;
    if (memcmp(&is, &was, sizeof is))
      LOG("[map] told %u times, connected %u, asked for streams %u, for the map %u; the stream has come %u, ended %u; port %u, kind of key %u, bad %u, error %x", is.infos, is.sessions, is.setups, is.asked, is.came, is.ended, is.port, is.sealed, is.bad, is.error);
    if (is.infos != was.infos) {
      told = TOLD_NEXT; fast_there = fast_next; gave_way = 0; since = now;
      LOG("[map] the iPhone has been told of %s picture, %u a second", larger() ? "the larger" : "the usual", asked_rate());
      fuse_set(now);
      if (!phone && (!tries_at || now - tries_at > 5000)) { tries_at = now | 1; tries++; }
    }
    if (!phone) held = 0; else if (!held) held = now | 1; else if (now - held > 20000 && now - held < 21000) tries = 0;
    if (tries > 3) { was = is; tell(0); active = 0; give_up(DIM_GIVEN_UP); return; }
    if (is.came != was.came) { stop(); begin(now); lost = 0; slow = strikes = steps_back = 0; }
    stream = is.came != is.ended && !lost;
    if (!stream) stop();
    was = is;
    int live = stream && frames && !need_key && !map_failed && !slow;
    if (live && phone) tries = 0;                      /* V60 0.7.0, as nis057489 has it since 2aece26: a map that came is no failed try, however short the connection was. Four short ones in a row ended the map for good */
    dim_state = stream && map_failed ? DIM_NO_DECODER : slow ? DIM_TOO_SLOW : !phone && !stream ? DIM_WAITS : told != TOLD_NOW || (stream && over) ? DIM_REPLUG : live ? DIM_LIVE : (stream && (wants_key || resting)) || now - since < 20000 ? DIM_ASKED : DIM_NONE;
    int turn = whose_turn(now, phone, live), wanted = turn == OWN_TURN || ((live || map_holds) && turn == MAPS_TURN);
    if (wanted && display_state <= 0 && (display_state != DISPLAY_NONE || !drawn_at || now - drawn_at > 10000)) { drawn_at = now | 1; display_show(1); }
    if (!wanted && display_state == DISPLAY_MAP) display_show(0);
    numbers(now);
  }
  look_at_middle(now);
  if (stream && slow < 2 && now - taken >= 8) { taken = now; take(now); }
  ask_for_key(now, session);
}

void map_gone(void) { stop(); stream = active = 0; there = 0; if (on) dim_state = DIM_WAITS; }      /* DiPO.exe has ended, and with it all that was in it */
/* From alew3's core (add3977). An orderly end: the unit did not go down, so no mark may tell the next start that it did. The map's decoder takes its own away as it closes, and
 * map_closed() waits for that only if it has been stopped. */
void map_end(void) { stop(); risky = 0; map_trying(0); map_asking(0); }
void dim_map(int rate)
{
  if (rate) dim_rate = rate > 30 ? 60 : 30;
  on = rate != 0; map_mark(rate ? dim_rate : 0); changed = 1;
  keep_mark(L"map-down", 0);
  no_asking = 0; keep_mark(L"key-bad", 0);             /* chosen anew: it may be tried again */
}
void dim_show(int what)
{
  dim_shows = what == SHOWS_ETA || what == SHOWS_MAP ? what : SHOWS_TURNS;
  keep_mark(L"dim-eta", dim_shows == SHOWS_ETA); keep_mark(L"dim-plain", dim_shows == SHOWS_MAP);
  LOG("[map] shows %d, from the next connection on", dim_shows);
  choice = 1;
}
void dim_view(int far)
{
  dim_far = far < 0 ? 0 : far > 2 ? 2 : far;
  keep_mark(L"map-far", dim_far == 1); keep_mark(L"map-far-2", dim_far == 2);
  if (dim_far_slow) { dim_far_slow = 0; keep_mark(L"map-far-slow", 0); }
  far_calm = 0; keep_mark(L"map-far-calm", 0);
  gave_way = 0;      /* chosen anew: it may be tried again */
  LOG("[map] more around the car: %d (1: a larger picture, 2: millimetres only), from the next connection on", dim_far);
  choice = 1;
}
volatile int dim_low;
void dim_lower(int low) { dim_low = low != 0; keep_mark(L"map-low", dim_low); LOG("[map] the iPhone is asked for a map of %d rows, from the next connection on", dim_low ? MAP_H - DIM_LOW_ROWS : MAP_H); choice = 1; }
volatile int dim_typed;
void dim_type(int typed) { dim_typed = typed != 0; keep_mark(L"map-type", dim_typed); LOG("[map] the second screen is said %s its type, from the next connection on", dim_typed ? "with" : "without"); choice = 1; }
void map_calm(void) { far_calm = 1; }                  /* remembered from an earlier start */
void dim_way(int chip) { dim_chip = chip != 0; keep_mark(L"map-chip", dim_chip); far_calm = 0; keep_mark(L"map-far-calm", 0); choice = 1; LOG("[map] decoded by %s, from the next connection on", dim_chip ? "the video chip" : "the processor"); }      /* from the next connection on: another decoder would need a whole picture */
void map_was_on(int rate) { no_asking = has_mark(L"key-bad"); dim_rate = rate; dim_state = DIM_WAITS; on = 1; changed = 1; }
