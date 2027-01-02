/* adapter.c - see adapter.h. From Sensus-CarPlay-Core (GPL-2.0), by alew3 and nis057489; the names are those of this older core */
#include "adapter.h"

int adapter_met;                                         /* an adapter has been in this car: data\adapter. Before that nothing is noted for one, so a car with a cable only is dealt with as ever */

/* What is connected. Only what it does tells: one that takes the screen by itself is an adapter, one that waits to be asked is an iPhone. UNKNOWN: it has done neither yet, or was there before this app */
enum { UNKNOWN, IPHONE, ADAPTER };
static struct {
  int what;
  int sent;                                            /* it has sent pictures since it connected */
  int cars;                                            /* not met: the car has had the screen since it connected, and nobody has asked for it since */
  int counted;                                         /* not met: it has taken the screen by itself once since it connected, and that is noted */
} phone;

/* What may come next. In all but NOTHING the screen is noted as the phone's: turn_ahead()
 *   NOTHING
 *   CONNECTS  one is connecting or has just connected, and the page waits for its picture
 *   RETURNS   the car has the screen, and it may take that again by itself
 *   LET_GO    the same, but it has given the screen away itself, so it is not asked meanwhile
 * NOTHING -> CONNECTS or RETURNS; any -> LET_GO; and back to NOTHING: its picture comes, or has not come in time, or the phone is asked for it, or the menu shows something that needs the screen, or it is unplugged. */
enum { NOTHING, CONNECTS, RETURNS, LET_GO };
static struct {
  int state;
  u32 since;                                           /* in this state */
  u32 comes;                                           /* since when its picture comes, which nobody has asked for yet; 0: it does not */
  int ran;                                             /* the stream that it had before has not ended yet */
} next;
int adapter_wakes;

static int calm(void) { return is.status == SAID_MEDIA || is.status == SAID_OTHER; }      /* neither the camera nor a call, and not the car's own CarPlay page */
static void next_to(int state, u32 now)
{
  next.state = state; next.since = now; next.comes = 0; next.ran = is.stream != 0;
  adapter_wakes = state ? 2 : 0;
}
static void not_ahead(void) { next_to(NOTHING, 0); turn_not_ahead(1); }
static void ahead(int state, u32 now, const char *why)
{
  LOG("[car] %s: the screen is noted as the phone's, as an adapter takes it without being asked", why);
  next_to(state, now);
  turn_ahead();
}

/* SensPlay 0.8.2, after the review of its first candidate. data\adapter changes how every later phone in this car is dealt with, and nothing took it away. So:
 *   - it is kept only when a phone has taken the screen by itself while this app was on the screen and its page wanted CarPlay, and only the second time, in another connection (ONCE is the note
 *     of the first). A unit that starts its own CarPlay page when an iPhone is plugged in does the same as an adapter, as far as can be seen here (seen in one car, by cable,
 *     with this app as a tile that was not to be seen): that is not counted, as this app is not on the screen then, and there is nothing of it to end
 *   - it goes again when three phones in a row have waited to be asked from the time they connected until they were unplugged, as an iPhone by cable does (CABLE_1, CABLE_2: the first two) */
#define ONCE L"adapter-1"
#define CABLE_1 L"adapter-c1"
#define CABLE_2 L"adapter-c2"
static void no_cable_notes(void) { if (has_mark(CABLE_1)) keep_mark(CABLE_1, 0); if (has_mark(CABLE_2)) keep_mark(CABLE_2, 0); }
static void is_adapter(const char *how)
{
  if (phone.what != ADAPTER) { LOG("[car] this is no iPhone but an adapter: %s", how); if (adapter_met) no_cable_notes(); }
  phone.what = ADAPTER;
  if (!adapter_met) keep_mark(L"adapter", adapter_met = 1);
}
/* a phone is gone that has only ever waited to be asked */
static void was_cable(void)
{
  if (!has_mark(CABLE_1)) { keep_mark(CABLE_1, 1); return; }
  if (!has_mark(CABLE_2)) { keep_mark(CABLE_2, 1); return; }
  no_cable_notes(); keep_mark(L"adapter", adapter_met = 0);
  LOG("[car] three phones in a row have waited to be asked for the screen, as an iPhone by cable does: this car is not dealt with as one with an adapter any more");
}
void adapter_remembered(void)
{
  adapter_met = has_mark(L"adapter");
  if (adapter_met) LOG("[car] an adapter has been in this car (data\\adapter): the screen may be noted as the phone's before it is asked");
}
/* The first ones in this car: the screen goes from the car to the phone, though neither this app nor the menu has asked for that. The car's own page comes up these two times */
static void meets(int here)
{
  if (is.session < 3 || !calm() || !here || (menu_was_last() && menu_word() != (int)is.status)) phone.cars = 0;
  else if (is.owner == OWNER_CAR) phone.cars = 1;
  else if (phone.cars && is.owner == OWNER_PHONE) {
    phone.cars = 0;
    if (phone.counted) return;
    phone.counted = 1;
    if (has_mark(ONCE)) { keep_mark(ONCE, 0); is_adapter("it has taken the screen by itself while this app showed, for the second time in this car"); }
    else { keep_mark(ONCE, 1); LOG("[car] the phone has taken the screen by itself while this app showed: once is no adapter yet, a second connection that does so is"); }
  }
}

/* ---- what carplay.c asks and tells ---- */
int adapter_has_it(void) { return next.state && !next.ran && is.session == 4 && is.stream; }
int adapter_comes(void) { return next.state == LET_GO; }
void adapter_waited(void) { if (phone.what == UNKNOWN && !phone.sent) phone.what = IPHONE; }
void adapter_asked(int had) { if (had) is_adapter("it has taken the screen by itself, and is not asked"); next_to(NOTHING, 0); }
void adapter_gone(int ends) { next_to(NOTHING, 0); turn_not_ahead(ends); if (!ends) phone.what = UNKNOWN; }

static int may_return(void) { return adapter_met && phone.what != IPHONE && is.session == 4 && calm(); }
void adapter_returns(u32 now) { if (may_return()) ahead(RETURNS, now, "the car has taken the screen"); }
int adapter_lets_go(u32 now, int seen)
{
  if (!may_return() || (phone.what == UNKNOWN && !seen)) return 0;
  ahead(LET_GO, now, "it has let go of the screen");
  return 1;
}
int adapter_stays(void)
{
  if (phone.what != ADAPTER || is.session != 4 || !is.stream || !turn_leave()) return 0;
  LOG("[car] the adapter keeps the screen: given back, it would take that again by itself, and call up the car's own CarPlay page");
  return 1;
}

/* ---- the steps of adapter_beat() ---- */
/* NOTHING: 1 if one may take the screen from now on */
static int begins(u32 now, int here)
{
  enum { FRESH_MS = 5000 };                            /* it has connected no longer ago */
  adapter_wakes = is.session == 2 && here;
  if (is.session < 3 || !calm()) return 0;
  if (phase == WAITING) {
    if (!may_return()) return 0;
    ahead(RETURNS, now, "the phone is to be asked");
    return 1;
  }
  int connects = is.session == 3 || (connected && (int)(now - connected) < FRESH_MS);
  if (phone.what != UNKNOWN || !here || !connects || is.stream || is.owner != OWNER_CAR || !open_ring()) return 0;      /* the ring: a stream begins with its only whole picture */
  ahead(CONNECTS, now, "one connects while this app is on the screen");
  return 1;
}
/* Its picture is there: carplay.c goes on from here as soon as the page asks. If it does not, the note is right all the same */
static void nobody_asks(u32 now, int here)
{
  enum { UNSEEN_MS = 3000 };
  if (!next.comes) next.comes = now | 1;
  if (here && (int)(now - next.comes) <= UNSEEN_MS) return;
  is_adapter("it has taken the screen by itself, and nobody here shows it");
  next_to(NOTHING, now);
}
/* A new stream has begun within 1.2 seconds in cars, each time. An adapter is given more, one that may be an iPhone is not */
static u32 waited_for(void)
{
  enum { CONNECTS_MS = 5000, ADAPTER_MS = 5000, PERHAPS_MS = 1200 };
  return next.state == CONNECTS ? CONNECTS_MS : phone.what == ADAPTER ? ADAPTER_MS : PERHAPS_MS;
}
void adapter_beat(u32 now, int fresh, int here)
{
  if (build->kind->way->under) return;
  if (is.session < 3) {
    if (phone.what == IPHONE && adapter_met) was_cable();
    phone.what = UNKNOWN; phone.sent = 0; phone.counted = 0;
  }
  if (is.stream) phone.sent = 1; else next.ran = 0;
  if (phase >= OURS) {                            /* what is noted there is for turn.c */
    if (next.state) next_to(NOTHING, now);
    phone.cars = 0;
    return;
  }
  if (!adapter_met) { meets(here); return; }
  if (!next.state && !begins(now, here)) return;
  if (is.session < 3 || !calm()) { not_ahead(); return; }
  if (adapter_has_it()) { nobody_asks(now, here); return; }
  if (!fresh || now - next.since <= waited_for()) { turn_ahead(); return; }      /* fresh: it may have taken the screen since the last look */
  if (next.state == CONNECTS) adapter_waited();
  not_ahead();
}
