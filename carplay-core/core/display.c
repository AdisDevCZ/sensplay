/* display.c - the driver display: which part of the unit's screens the car's own map behind the wheel is, and drawing over it.
 *
 * The unit's display chip (Renesas R-Car H2, "DU") has three outputs. Each shows layers ("planes"), and for each plane its registers say
 * where the picture is in memory, how large it is and in which format. The numbers are those of Linux's rcar_du_regs.h. The middle screen is
 * 768 x 1024; what is on another output goes to another screen.
 *
 *   display_show: draws into the pictures of the layers that are not on the middle screen: the
 *                 iPhone's map (map.c) until it ends. What was there is put back.
 *
 * The car goes on drawing its own map. Painted over, each new one of it was seen for a moment. So the layer is led to memory that the
 * car never draws in (`aside`): the car draws and changes its two pictures as before, but neither is on show. Its display driver (DTD.dll) sets
 * the two addresses only when the unit starts; a change of picture is one bit in the layer's mode. While the car
 * has no map it hides the layer: then the output's order is written too, which says that the layer is there. No other register is written.
 *
 * All of this is an IHU 3.2's. display30.c has what a 3.0 needs.
 *
 * Nothing here runs before it is asked for. From Lysview 2.0 by Zephyre195, without its other pictures; how often it draws is map.c's map_gap(). */
#include "internal.h"

volatile int display_state;                            /* DISPLAY_... */
unsigned display_drawn, display_ms;                    /* for the log: how often it was drawn, and all the time that took */

#define SELF ((HANDLE)0x42)                            /* this program, for ReadProcessMemory: a page that is not there is an error then, not a crash */
enum { DU = 0xFEB00000, DU_BYTES = 0x70000, CLOCKS = 0xE6150000, RAM = 0x40000000 };      /* the unit's 2 GB: up to 0xC0000000. The layers begin at 80100000 */
#define RAM_END 0xC0000000u
enum { LAYERS = 8, LAYER_BYTES = 768 * 1024 * 4, GET_BUFFER = 0x80000018, GET_PLANE = 0x80000074 };
enum { MOST_PLANES = 16, MOST_BUFFERS = 12, MOST_BYTES = 8 << 20 };
enum { NOT_DRAWN, RGB565, ARGB1555, ARGB8888 };

/* ---- the memory of the unit, through the library its own video renderer uses; not cached ---- */
static HANDLE memory;
static BOOL (*library)(HANDLE, DWORD, void *, DWORD, void *, DWORD, DWORD *);

static lock memory_lock;                               /* the drawing thread wants memory too (shared.c) */
void pieces_init(void) { lock_init(&memory_lock); }

static int memory_open(void)
{
  if (memory) return 1;
  HANDLE core = dll_load("coredll.dll");
  HANDLE (*load)(const wchar_t *) = dll_function(core, "LoadKernelLibrary");
  library = dll_function(core, "KernelLibIoControl");
  HANDLE m = load && library ? load(L"PhysicalMemory.dll") : 0;
  if (!m || m == INVALID_HANDLE_VALUE) { LOGE("[layer] the unit's memory cannot be had, error %u", GetLastError()); return 0; }
  memory = m;
  return 1;
}
static u8 *map(u32 at, u32 bytes)
{
  u32 where[2] = { at, bytes }, va = 0;
  if (!library(memory, 1, where, sizeof where, &va, sizeof va, 0) || !va) { LOGE("[layer] %x cannot be had, error %u", at, GetLastError()); return 0; }
  return (u8 *)va;
}
static void unmap(u8 *va)
{
  u32 where[2] = { (u32)va, 0 };
  library(memory, 2, where, sizeof where, 0, 0, 0);
}
u8 *memory_map(u32 at, u32 bytes)                      /* for display30.c. Asked through Windows whether it can be read: memory that is not there is an answer then, not a crash */
{
  u32 one;
  DWORD got = 0;
  BOOL (*look)(HANDLE, const void *, void *, DWORD, DWORD *) = dll_function(dll_load("coredll.dll"), "ReadProcessMemory");
  u8 *va = look && memory_open() ? map(at, bytes) : 0;
  if (va && look(SELF, va, &one, 4, &got) && look(SELF, va + bytes - 4, &one, 4, &got)) return va;
  if (va) { LOGE("[layer] %x cannot be read, error %u", at, GetLastError()); unmap(va); }
  return 0;
}
void memory_unmap(u8 *va) { unmap(va); }
static int in_ram(u32 at, u32 bytes) { return !(at & 15) && bytes && bytes <= MOST_BYTES && at >= RAM && at < RAM_END && bytes <= RAM_END - at; }

/* ---- the display chip ---- */
typedef struct { int out, n, w, h, kind, middle, shown, hidden; u32 at, also, start, stride, bytes, mode, format; } plane;
static volatile u8 *du;
#define REG(at) (*(volatile u32 *)(du + (at)))
static const u32 OUT[3] = { 0, 0x30000, 0x40000 }, GROUP[3] = { 0, 0, 0x40000 }, ORDER[3] = { 0x11020, 0x11024, 0x51020 };

static int map_layer;                                  /* the layer that was last seen on the driver display */

static int planes(plane *p, int tell)
{
  static u32 stopped;
  int n = 0;
  if (!du) {
    if (!memory_open()) return 0;
    u8 *c = map(CLOCKS, 4096);
    if (!c) return 0;
    stopped = *(volatile u32 *)(c + 0x1C4);            /* MSTPSR7: bits 24, 23, 22: DU0, DU1, DU2 have no clock, and must not be read */
    unmap(c);
    LOG("[screen] clocks %x", stopped);
    if (stopped >> 24 & 1 || !(du = map(DU, DU_BYTES))) return 0;
  }
  for (int out = 0; out < 3; out++) {
    if (stopped >> (24 - out) & 1) continue;
    u32 order = REG(ORDER[out]), t = OUT[out];
    int hidden = 0;
    if (out == 1 && !order) {                          /* the car hides its map while it has none to show. Which one it was, or the one that every IHU 3.2 so far has for it */
      /* shortcut: a car with the small driver display has this layer too, unseen; ask the car which display it has if one turns up */
      hidden = map_layer ? map_layer : REG(0x210) == 640 && REG(0x214) == 480 && REG(0x220) != REG(0x224) ? 2 : 0;
      if (hidden) order = (u32)hidden << (hidden - 1) * 4;
    } else if (out == 1) for (int i = 0; i < 8; i++) if (order >> (i * 4) & 15) map_layer = (int)(order >> (i * 4) & 15);
    int w = (int)(REG(t + 0x44) - REG(t + 0x40)), h = (int)(REG(t + 0x4C) - REG(t + 0x48));
    if (tell) LOG("[screen] output %d: %d x %d, control %x, order %x, %x", out, w, h, REG(t), order, REG(GROUP[out] + 0x18));
    for (int i = 7; i >= 0 && n < MOST_PLANES; i--) {  /* four bits each: which plane, 0: none. The unit: 50001 for the middle screen, 20 for the other */
      int which = (int)(order >> (i * 4) & 15);
      if (which < 1 || which > 8) continue;
      plane q = { .out = out, .n = which, .middle = (w == 768 && h == 1024) || (w == 1024 && h == 768), .hidden = hidden != 0 };
      u32 r = GROUP[out] + (u32)q.n * 0x100;
      u32 sx = REG(r + 0x30), sy = REG(r + 0x34), deep;
      q.mode = REG(r); q.format = REG(r + 0x90); q.at = REG(r + 0x20) & ~15u; q.w = (int)REG(r + 0x10); q.h = (int)REG(r + 0x14);
      deep = (q.format & 7) >= 1 && (q.format & 7) <= 3;
      q.stride = REG(r + 4) * (deep ? 4 : 2);          /* counted in dots */
      q.also = REG(r + 0x24) & ~15u;                   /* the second picture: the unit changes from one to the other without a new address */
      q.shown = (int)(REG(GROUP[out] + 8) >> (q.n + 15) & 1);      /* DSSR: which of them is on show */
      q.kind = deep ? ARGB8888 : (q.mode & 3) == 1 ? RGB565 : (q.mode & 3) == 2 ? ARGB1555 : NOT_DRAWN;
      if (q.w < 1 || q.w > 2048 || q.h < 1 || q.h > 2048 || q.stride > 16384 || sx > 4096 || sy > 8192) q.bytes = 0;
      else {
        q.start = (deep ? sy / 2 : sy) * q.stride + sx * (deep ? 4 : 2);
        q.bytes = q.start + q.stride * (u32)(q.h - 1) + (u32)q.w * (deep ? 4 : 2);      /* not a byte more: what comes after is not the picture's */
        if (q.stride < (u32)q.w * (deep ? 4 : 2)) q.kind = NOT_DRAWN;
      }
      if (!in_ram(q.at, q.bytes)) { q.kind = NOT_DRAWN; q.bytes = 0; }
      if (q.also == q.at || !in_ram(q.also, q.bytes)) q.also = 0;
      if (tell) LOG("[screen]   plane %d: %d x %d at %d,%d from %u,%u, row %u, mode %x, format %x, alpha %x, pictures at %x %x %x, on show %d: %s", q.n, q.w, q.h, REG(r + 0x18), REG(r + 0x1C), sx, sy, q.stride,
                    q.mode, q.format, REG(r + 8), REG(r + 0x20), REG(r + 0x24), REG(r + 0x28), q.shown, q.kind ? q.middle ? "the middle screen" : "can be drawn" : "cannot be drawn");
      p[n++] = q;
    }
  }
  return n;
}

/* ---- drawing over the other screens ---- */
static struct { u32 at, bytes, stamp; u8 *va, *old; } buffer[MOST_BUFFERS];
static int buffers;
static volatile int wanted;                            /* what display_show was last called with */

static u32 colour(int kind, int r, int g, int b)
{
  if (kind == RGB565) return (u32)(r >> 3 << 11 | g >> 2 << 5 | b >> 3);
  if (kind == ARGB1555) return 0x8000u | (u32)(r >> 3 << 10 | g >> 3 << 5 | b >> 3);
  return 0xFF000000u | (u32)(r << 16 | g << 8 | b);
}
static int byte(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

/* What a layer is to show is first made ready in memory of our own, and then goes over in one piece: the layer is on show meanwhile, so the
 * shorter that takes the less of a half new picture is seen. When the car changes to its other picture only the second step is done again. */
static u32 *ready;
static u32 ready_dots, ready_number;
static int ready_plane = -1;

static int top_of(const plane *p) { return p->h / 12; }      /* above that the display has a line of text of its own (seen in photos of one car) */
static void row_of(u32 *row, const plane *p, int k, const u8 *y, const u8 *uv, int w, int h)      /* row k of the map, dot for dot, with black at both sides; k outside of it: all black */
{
  int left = (p->w - w) / 2, in = k >= 0 && k < h, i = 0;
  int from = in && left > 0 ? left : 0, end = !in ? 0 : left + w < p->w ? left + w : p->w;
  for (; i < from; i++) row[i] = 0xFF000000u;
  if (in) {
    const u8 *l0 = y + k * w, *c0 = uv + (k / 2) * w;
    if (left >= 0) { row_colours(row + i, l0, c0, w); i += w & ~15; }
    for (; i < end; i++) {
      int x = i - left, l = (l0[x] - 16) * 298 + 128, u = c0[x & ~1] - 128, v = c0[x | 1] - 128;
      row[i] = colour(ARGB8888, byte((l + 409 * v) >> 8), byte((l - 100 * u - 208 * v) >> 8), byte((l + 516 * u) >> 8));
    }
  }
  for (; i < p->w; i++) row[i] = 0xFF000000u;
}

/* V60: the app's picture over the map (dim_over in carplay_core.h). Which one, is settled once for each picture of the map, in show_thread() */
const dim_picture *volatile dim_over;
const dim_picture *volatile dim_over_used;             /* the one that is being drawn, or was last */
volatile unsigned dim_over_number;
static const dim_picture *over;
static void over_row(u32 *row, const plane *p, int j)
{
  const dim_picture *s = over;
  if (!s || !s->dots || j < s->y || j >= s->y + s->h || s->x < 0 || s->w < 1 || s->x + s->w > p->w) return;
  const u32 *d = s->dots + (j - s->y) * s->w;
  u32 *o = row + s->x;
  for (int i = 0; i < s->w; i++) {
    u32 c = d[i], a = c >> 24, k = 255 - a, b = o[i];
    if (!a) continue;
    if (!k) { o[i] = c; continue; }
    u32 r = (((b >> 16 & 255) * k + 127) * 0x8081u >> 23) + (c >> 16 & 255), g = (((b >> 8 & 255) * k + 127) * 0x8081u >> 23) + (c >> 8 & 255), l = (((b & 255) * k + 127) * 0x8081u >> 23) + (c & 255);
    o[i] = 0xFF000000u | (r > 255 ? 255 : r) << 16 | (g > 255 ? 255 : g) << 8 | (l > 255 ? 255 : l);
  }
}

static int make_ready(const plane *p, const u8 *y, const u8 *uv, int w, int h)
{
  u32 dots = (u32)p->w * (u32)p->h;
  if (dots > ready_dots) {
    if (ready) ihu_free(ready);
    ready = ihu_alloc(dots * 4); ready_dots = ready ? dots : 0;
    if (!ready) return 0;
  }
  for (int j = 0; j < p->h; j++) { row_of(ready + j * p->w, p, j - top_of(p), y, uv, w, h); over_row(ready + j * p->w, p, j); }
  return 1;
}

static void go_over(const plane *p, u8 *to)
{
  static u16 small[2048];
  if (!to) return;
  for (int j = 0; j < p->h; j++) {
    const u32 *row = ready + j * p->w;
    u8 *o = to + p->start + (u32)j * p->stride;
    if (p->kind == ARGB8888) { copy_large(o, (const u8 *)row, (u32)p->w * 4); continue; }
    for (int i = 0; i < p->w; i++) small[i] = (u16)colour(p->kind, row[i] >> 16 & 255, row[i] >> 8 & 255, row[i] & 255);
    copy_fast(o, small, (u32)p->w * 2);
  }
}

static int buffer_of(const plane *p, u32 at)
{
  int i = 0;
  while (i < buffers && (buffer[i].at != at || buffer[i].bytes != p->bytes)) i++;
  if (i < buffers) return i;
  if (i == MOST_BUFFERS) return -1;
  u8 *old = ihu_alloc(p->bytes), *va = old ? map(at, p->bytes) : 0;
  if (!va) { if (old) ihu_free(old); return -1; }
  copy_fast(old, va, p->bytes);
  buffer[i].at = at; buffer[i].bytes = p->bytes; buffer[i].va = va; buffer[i].old = old; buffer[i].stamp = 0;
  buffers++;
  LOG("[screen] output %d, plane %d has a picture at %x", p->out, p->n, at);
  return i;
}
/* Memory for the two pictures: a piece that the unit's GraphicsLib.dll gives out, as Android Auto+ has it for its map in cars. If it gives none, the
 * first picture of layer 7, or 6, which the unit keeps ready but has never drawn in (blank in every copy from a car).
 * Behind them is noted where the layer was led to before, for a start after this program was ended by force. The library does not take such a piece back then. */
enum { NOTE = 0x4E4F5445 };
static struct { int on, slot, layer, shows, tries, leads, bordered; volatile int let_go; volatile u32 *reg; void *piece; u8 *va; u32 at, room, was[2], *note, led, again; } aside;      /* layer 0: the memory is `piece`; shows: how often the layer was hidden and is shown by us */
static int aside_never;

static int ours(u32 at) { return at == aside.at || at == aside.at + aside.room; }
static void lead(volatile u32 *reg, u32 first, u32 second) { reg[0] = first; reg[1] = second; }      /* DSA0R, DSA1R: taken over by the chip between two pictures */
void display_crashed(void) { display30_crashed(); if (aside.on) { lead(aside.reg, aside.was[0], aside.was[1]); aside.let_go = 1; } }      /* if the program goes on after all, show_thread() leads it aside again */

static int in_use(int layer)
{
  for (int out = 0; out < 2; out++) for (int i = 0; i < 8; i++) if ((int)(REG(ORDER[out]) >> (i * 4) & 15) == layer) return 1;      /* the third output has layers of its own */
  return 0;
}
static int taken_back(void) { return aside.layer && in_use(aside.layer); }

/* ---- the library: surfaces that are on no screen, a row a multiple of 64 bytes, four bytes a dot, in one piece ---- */
static struct { void *(*make)(int, int, u32 *), *(*end)(void *); u32 (*where)(void *); } gfx;
static void *piece_of(u32 stride, u32 all, u32 *at, u32 *about)      /* about: six words, a "native pixmap" for the unit's EGL */
{
  static int tried;
  if (tried < 0 || stride & 63) return 0;
  if (!tried) {
    tried = -1;
    if (has_mark(L"memory-try")) { LOGE("[screen] an earlier start ended while it asked the unit for memory: not asked again"); return 0; }
    HANDLE g = dll_load("GraphicsLib.dll");
    if (!g) return 0;
    gfx.make = dll_function(g, "NGFX_CreatePixmapSurface"); gfx.end = dll_function(g, "NGFX_DeletePixmapSurface"); gfx.where = dll_function(g, "?GetCurrent3DRenderAddress@NSurface@@QAAKXZ");
    if (!gfx.make || !gfx.end || !gfx.where) return 0;
    tried = 1;
  }
  keep_mark(L"memory-try", 1);
  u32 rows = (all + stride - 1) / stride;
  void *piece = gfx.make((int)(stride / 4), (int)rows, about);
  *at = piece ? gfx.where(piece) : 0;
  /* The library cuts its pieces as it has room, not at pages: it mostly gives one that begins with a page, but in a car (V60 0.7.2) the third of four began at ...a00, and so did each try after
   * it, as it gave the same room again. CarPlay then went the slow way for the whole drive. So a piece with a page more is asked for, and used from its first whole page on */
  if (piece && *at & 4095) {
    u32 was = *at;
    gfx.end(piece);
    piece = gfx.make((int)(stride / 4), (int)(rows + (4095 + stride) / stride), about);
    *at = piece ? gfx.where(piece) : 0;
    u32 on = (0u - *at) & 4095;
    LOG("[screen] the unit's memory at %x does not begin with a page: a larger piece at %x, used from %x on", was, *at, *at + on);
    if (piece) { *at += on; about[1] = rows; about[3] += on; about[4] += on; }
  }
  if (piece && (!in_ram(*at, all) || *at & 4095)) { LOG("[screen] the unit's memory at %x cannot be used", *at); gfx.end(piece); piece = 0; }
  keep_mark(L"memory-try", 0);
  return piece;
}
int piece_make(piece *p, u32 stride, u32 rows)
{
  return dll_load("libomxr_core.dll") && piece_make_any(p, stride, rows);      /* not on an IHU 3.0: its graphics are not known */
}
int piece_make_any(piece *p, u32 stride, u32 rows)
{
  memset(p, 0, sizeof *p);
  lock_in(&memory_lock);
  if (memory_open() && (p->it = piece_of(stride, stride * rows, &p->at, p->about))) {
    p->bytes = stride * rows;
    if (!(p->va = map(p->at, p->bytes))) { gfx.end(p->it); p->it = 0; }
  }
  lock_out(&memory_lock);
  return p->it != 0;
}
void piece_end(piece *p)
{
  if (!p->it) return;
  lock_in(&memory_lock);
  unmap(p->va); gfx.end(p->it);
  lock_out(&memory_lock);
  memset(p, 0, sizeof *p);
}

static int aside_from(const plane *p, u8 *va, u32 at, u32 room, int layer, void *piece)
{
  aside.va = va; aside.at = at; aside.room = room; aside.note = (u32 *)(va + room * 2); aside.layer = layer; aside.piece = piece;
  aside.slot = 0; aside.again = 0; aside.bordered = 0; aside.shows = aside.tries = aside.leads = aside.let_go = 0; aside.led = GetTickCount();
  aside.reg = &REG((u32)p->n * 0x100 + 0x20);
  aside.was[0] = p->at; aside.was[1] = p->also;
  aside.note[1] = p->at; aside.note[2] = p->also; aside.note[3] = p->at ^ p->also; aside.note[0] = NOTE;
  aside.on = 1;
  LOG("[screen] output %d, plane %d is led from %x, %x to %s %d, %x", p->out, p->n, p->at, p->also, layer ? "layer" : "memory of our own", layer, at);
  return 1;
}

static int led_before(const plane *p, u32 room)        /* by an earlier start that was ended by force: 1: given back */
{
  volatile u32 *reg = &REG((u32)p->n * 0x100 + 0x20);
  for (u32 k = 1; k <= 2; k++) {                       /* its second picture is on show, or its first */
    u32 at = p->at - (2 - k) * room, all = room * 2 + 16, n[4];
    u8 *va = in_ram(at, all) ? map(p->at + k * room, 16) : 0;
    if (!va) continue;
    memcpy(n, va, 16);
    unmap(va);
    int is = n[0] == NOTE && n[3] == (n[1] ^ n[2]) && n[1] != n[2] && in_ram(n[1], p->bytes) && in_ram(n[2], p->bytes);
    if (!is) continue;
    LOG("[screen] the last start was ended while the layer was led aside: given back to %x, %x", n[1], n[2]);
    lead(reg, n[1], n[2]);
    Sleep(40);
    if ((va = map(at, all))) { memset(va, 0, all); unmap(va); }
    return 1;
  }
  return 0;
}

static int aside_begin(const plane *p)
{
  if (aside.on) return 1;
  if (aside_never || p->kind != ARGB8888 || GROUP[p->out]) return 0;
  u32 room = (p->bytes + 4095) & ~4095u, all = room * 2 + 16, at = 0;
  if (!p->also && led_before(p, room)) return 0;       /* with the next look, from the car's own addresses */
  u32 about[8] = { 0 };
  lock_in(&memory_lock);
  void *it = p->also ? piece_of(p->stride, all, &at, about) : 0;
  u8 *its = it ? map(at, all) : 0;
  if (it && !its) gfx.end(it);
  lock_out(&memory_lock);
  if (its) return aside_from(p, its, at, room, 0, it);
  for (int layer = 7; layer >= 6; layer--) {
    volatile u32 *r = &REG((u32)layer * 0x100);
    at = r[8] & ~15u;
    if (in_use(layer) || r[4] * r[5] * 4 < all || r[4] > 2048 || r[5] > 2048 || !in_ram(at, all)) continue;
    u8 *va = map(at, all);
    if (!va) continue;
    u32 *note = (u32 *)(va + room * 2);
    if (note[0] == NOTE && note[3] == (note[1] ^ note[2])) memset(va, 0, all);      /* left by such a start; the layer is not led there any more */
    if (!p->also) { unmap(va); continue; }              /* what the other picture is, is not known */
    u32 some[256], used = 0;
    for (u32 i = 0; i < all && !used; i += sizeof some) {
      u32 n = all - i < sizeof some ? all - i : sizeof some;
      copy_fast(some, va + i, n);
      for (u32 k = 0; k < n / 4; k++) used |= some[k];
    }
    if (used) { LOG("[screen] layer %d has a picture: not taken", layer); unmap(va); continue; }
    return aside_from(p, va, at, room, layer, 0);
  }
  aside_never = 1;
  LOG("[screen] no memory that is not in use: the car's pictures are painted over");
  return 0;
}

static void aside_end(void)
{
  if (!aside.on) return;
  if (aside.shows) for (int i = 0; i < 2; i++) {       /* the car had hidden it, and an old map of its own is not to come back */
    u8 *va = map(aside.was[i], aside.room);
    if (va) { memset(va, 0, aside.room); unmap(va); }
  }
  lead(aside.reg, aside.was[0], aside.was[1]);
  aside.on = 0;
  Sleep(40);                                           /* the last picture is on show until the chip has taken over the addresses */
  if (!taken_back()) memset(aside.va, 0, aside.room * 2 + 16); else memset(aside.note, 0, 16);
  unmap(aside.va);
  if (aside.piece) { gfx.end(aside.piece); aside.piece = 0; }
}

/* What of the picture is another than in the one before. The display's memory is not cached, and writing a whole picture to it took 5 to 8 ms in a car, more than decoding it. Most of a map is the same
 * as a moment ago, or all of it while the car stands. `now` is what the display shows or is about to: everything is drawn from there, so that a picture that the decoder overwrites meanwhile cannot leave
 * anything behind. The two pictures take turns: each lacks what changed in the last two. A few rows go over in any case, one after the other: whatever else may have written there is gone after seconds */
enum { ANEW_ROWS = 4 };                                /* pairs of rows */
static struct { u8 *now; int w, h, turn; u32 changed[512], before[512]; } same;
static int compare(const u8 *y, const u8 *uv, int w, int h)      /* 0: this picture is drawn as a whole */
{
  enum { ROOM = FAR_W * FAR_H * 2 / 3 };               /* 640 x 384 */
  if (w < 16 || (w & 15) || (h & 1) || h / 2 > 512 || w * h * 3 / 2 > ROOM || (!same.now && !(same.now = ihu_alloc(ROOM)))) { same.w = 0; return 0; }
  int other = same.w != w || same.h != h;
  if (other) { same.w = w; same.h = h; same.turn = 0; aside.bordered = 0; memset(same.changed, 0, sizeof same.changed); }
  for (int k = 0; k < h / 2; k++) {
    same.before[k] = same.changed[k];
    same.changed[k] = rows_changed(same.now + 2 * k * w, same.now + (h + k) * w, y + 2 * k * w, uv + k * w, w);
  }
  if ((same.turn += ANEW_ROWS) >= h / 2 + ANEW_ROWS * 2) same.turn = 0;
  return 1;
}
static u32 to_draw(int k)                              /* of a pair of rows: which blocks. The rows of a turn are drawn in two pictures one after the other, as these take turns */
{
  int at = same.turn & ~(2 * ANEW_ROWS - 1);
  return k >= at && k < at + 2 * ANEW_ROWS ? ~0u : same.changed[k] | same.before[k];
}

/* The map goes where nothing is on show, then the layer is led there: no half picture is seen. Row by row, each from the processor's own fast memory,
 * and the black above and below only once: the whole picture made ready first, and then copied, took 20 ms beside the middle screen. */
static void aside_show(const plane *p, const u8 *y, const u8 *uv, int w, int h)
{
  static u32 row[2048] __attribute__((aligned(64)));
  static int was_h;
  aside.slot ^= 1;
  u8 *to = aside.va + (aside.slot ? aside.room : 0);
  int compared = compare(y, uv, w, h), top = top_of(p), left = (p->w - w) / 2, all = !(aside.bordered >> aside.slot & 1);
  if (h != was_h) { was_h = h; aside.bordered = 0; all = 1; }
  aside.bordered |= 1 << aside.slot;
  if (compared) { y = same.now; uv = y + w * h; }
  for (int j = all ? 0 : top; j < (all || top + h > p->h ? p->h : top + h); j++) {
    u8 *o = to + p->start + (u32)j * p->stride;
    u32 which = compared && !all ? to_draw((j - top) / 2) : ~0u;
    if (!which) continue;
    if (which == ~0u || left < 0 || (over && j >= over->y && j < over->y + over->h)) {
      row_of(row, p, j - top, y, uv, w, h);
      over_row(row, p, j);
      copy_large(o, (const u8 *)row, (u32)p->w * 4);
    } else for (int from = 0, end; from < w; from = end) {      /* blocks beside each other in one go */
      int is = which >> from / 64 & 1;
      for (end = from; end < w && (int)(which >> end / 64 & 1) == is; end += 64) {}
      if (end > w) end = w;
      if (!is) continue;
      row_colours(row, y + (j - top) * w + from, uv + (j - top) / 2 * w + from, end - from);
      copy_large(o + (left + from) * 4, (const u8 *)row, (u32)(end - from) * 4);
    }
  }
  (void)*(volatile u32 *)(to + p->bytes - 4);          /* read back: all has arrived there */
  lead(aside.reg, aside.at + (aside.slot ? aside.room : 0), aside.at + (aside.slot ? aside.room : 0));
  aside.led = GetTickCount(); aside.leads++;
  if (p->hidden && aside.tries < 20 && !REG(ORDER[1])) {      /* shown only now that our picture is there. A car that hides it again and again has its reason */
    aside.shows++; aside.tries++;
    if (aside.shows <= 10 || aside.shows % 100 == 0) LOG("[screen] the car had hidden the layer: shown, time %d", aside.shows);
    REG(ORDER[1]) = (u32)p->n << (p->n - 1) * 4;
  }
}

static void put_back(void)
{
  aside_end();
  while (buffers) {
    buffers--;
    copy_fast(buffer[buffers].va, buffer[buffers].old, buffer[buffers].bytes);
    unmap(buffer[buffers].va);
    ihu_free(buffer[buffers].old);
  }
}

/* A picture of FAR_W x FAR_H, made to fit: once for each that is drawn. In memory of our own, from the processor's own to its own */
static u8 *fitted;
static const u8 *fit(const u8 *y, const u8 **uv, int *w, int *h, int anew, int under)
{
  enum { ROOM = FAR_W * FAR_H * 2 / 3 };               /* a picture of 640 x 384 */
  int far = *w == FAR_W && *h == FAR_H, full_w = far ? FAR_W * 2 / 3 : *w, full_h = far ? FAR_H * 2 / 3 : *h;
  /* V60 0.6.1: room under the map for the app's line: the map was made smaller, 560 x 336, with black at both sides. V60 0.7.2, as that had sharp edges beside the gauges in the car: the map keeps its
   * size and its whole width, and gives up `under` rows, half of them at its top and half at its bottom. A picture that is low enough already (dim_low) is left as it is */
  int cut = under > 0 && under <= full_h / 4 && full_h > 384 - under ? under & ~1 : 0, top = (cut / 2 + 1) & ~1;
  if (!far && !cut) return y;
  if (far) {
    if (!fitted) { if (!(fitted = ihu_alloc(ROOM))) return y; anew = 1; }
    if (anew) { u32 s = GetTickCount(); thirds_off(fitted, y, FAR_W, FAR_H); display_ms += GetTickCount() - s; }
    y = fitted; *uv = fitted + full_w * full_h; *w = full_w;
  }
  *h = full_h - cut; *uv += (top / 2) * full_w;
  return y + top * full_w;
}

static DWORD show_thread(void *unused)
{
  static plane p[MOST_PLANES];
  u32 window = 0, taken = 0, before[MOST_PLANES] = { 0 }, began = GetTickCount(), drawn = 0, changed = 0, spent = 0, number = 1, fitted_number = 0, seen = 0, last = 0, cost = 0, shown = 0;
  int what = (int)(u32)unused, there = 0, end = DISPLAY_OFF;      /* not `wanted`, which may be another by now */
  int was_behind = 0, fell_behind = 0;
  unsigned over_seen = dim_over_number;
  over = dim_over; if (over) dim_over_used = over;
  touch_stack(8);
  ready_plane = -1;
  planes(p, 1);
  for (;;) {
    u32 t = GetTickCount();
    if (wanted != what) break;
    if (t - window >= 10000) { window = t; aside.again = 0; aside.tries = 0; }      /* only a car that does it all the time is given way to */
    const u8 *y = 0, *uv = 0;
    unsigned newest = map_pictures;
    int w = 0, h = 0;
    static const u8 *mine_was;
    const u8 *mine = map_own();                        /* V60: the app's own picture, drawn once */
    static u32 mine_number;
    u32 own_number = map_own_number();                 /* V60 0.7.0: the same memory may hold another picture: the app draws into three in turn, and may draw several times between two looks */
    if (mine != mine_was || (mine && own_number != mine_number)) { mine_was = mine; mine_number = own_number; number++; }
    if (mine) { y = mine; w = 640; h = 384; uv = mine + w * h; }
    else if (!(y = map_look(&uv, &w, &h))) {
      if (map_holds && (buffers || aside.on)) { there = 1; Sleep(10); continue; }      /* V60 0.6.1: what was drawn last stays, for two seconds at most (map.c) */
      if (buffers || aside.on) put_back();
      Sleep(100); continue;
    }
    /* V60 0.6.1: the map's decoder runs on the processor, after everything else, and this thread beside it. When pictures wait for it, eight or more of its 24 places taken, every fourth is drawn only, so that it
     * catches up before the iPhone's pictures are lost and a whole one has to be asked for */
    int behind = !mine && map_room() < 16;
    if (behind != was_behind) { was_behind = behind; if (behind && ++fell_behind <= 5) LOG("[screen] the map's decoder is behind, %d places free: fewer pictures are drawn until it has caught up", map_room()); }
    if (!mine && seen != newest && t - last >= (u32)map_gap() * (behind ? 4 : 1) && t - last >= 2 * cost && carplay_waits() < 6) { number++; last = t; seen = newest; }
    {                                                  /* V60 0.6: the app's picture over the map is another one, or the map has come or gone: drawn anew, map or no new map. Over the app's own picture (the clock) there is none */
      const dim_picture *now_over = mine ? 0 : dim_over;
      if ((over_seen != dim_over_number || over != now_over) && t - last >= 2 * cost) { over_seen = dim_over_number; over = now_over; if (now_over) dim_over_used = now_over; number++; last = t; aside.bordered = 0; }
    }
    if (!mine) y = fit(y, &uv, &w, &h, fitted_number != number, over ? over->under : 0); fitted_number = number;
    int n = planes(p, 0);
    for (int i = 0; i < n; i++) {
      if (p[i].middle || !p[i].kind || (p[i].hidden && aside_never)) continue;      /* a hidden one painted over would show the car's own map at every change */
      there = 1;
      if (aside.on && (taken_back() || p[i].bytes > aside.room || aside.again > 100)) { LOG("[screen] layer %d is given back: %u bytes, set up again %u times", aside.layer, p[i].bytes, aside.again); aside_never = 1; put_back(); break; }      /* with the next look the other way */
      int was_on = aside.on;
      if (aside_begin(&p[i])) {
        if (!was_on) shown = 0;
        if (aside.reg != &REG((u32)p[i].n * 0x100 + 0x20)) continue;      /* one layer is led aside; a car has no second one there */
        int again = 0;
        if (aside.let_go) { aside.let_go = 0; again = 1; }
        /* The chip may give the old addresses until its next picture: after the first time those are the car's, later on our own */
        else if (shown && (aside.leads > 1 || t - aside.led >= 100)) for (int j = 0; j < 2; j++) {      /* after the unit has slept, say: the addresses are the car's again */
          u32 at = aside.reg[j] & ~15u;
          if (!ours(at)) { again = 1; if (in_ram(at, p[i].bytes)) aside.note[1 + j] = aside.was[j] = at; }
        }
        if (again) { aside.note[3] = aside.was[0] ^ aside.was[1]; aside.again++; aside.leads = 0; aside.bordered = 0;
          if (++taken <= 10 || taken % 100 == 0) LOG("[screen] the car has set the layer up again: %x, %x, time %u", aside.was[0], aside.was[1], taken); }
        if (before[i] != 1u + (u32)p[i].shown) { before[i] = 1u + (u32)p[i].shown; changed++; }      /* unseen now */
        if (shown == number && !again && !(p[i].hidden && aside.tries < 20)) continue;
        u32 s = GetTickCount();
        aside_show(&p[i], y, uv, w, h);
        shown = number; drawn++; display_drawn++; cost = GetTickCount() - s; spent += cost; display_ms += cost;
        continue;
      }
      if (aside_never == 0 && p[i].kind == ARGB8888 && !GROUP[p[i].out]) continue;      /* just given back: look again */
      if (p[i].hidden) continue;
      int b = buffer_of(&p[i], p[i].at), c = p[i].also ? buffer_of(&p[i], p[i].also) : -1;
      if (b < 0) continue;
      u32 now = p[i].at + (u32)p[i].shown;
      int flipped = before[i] != now;
      if (flipped) { before[i] = now; changed++; }
      if (!flipped && buffer[b].stamp == number) continue;
      u32 s = GetTickCount();
      if (ready_plane != i || ready_number != number) {
        ready_plane = -1;
        if (!make_ready(&p[i], y, uv, w, h)) continue;
        ready_plane = i; ready_number = number;
      }
      int other = c >= 0 && p[i].shown;                /* the one on show first */
      go_over(&p[i], buffer[other ? c : b].va);
      if (c >= 0) go_over(&p[i], buffer[other ? b : c].va);
      buffer[b].stamp = number;
      drawn++; display_drawn++; cost = GetTickCount() - s; spent += cost; display_ms += cost;      /* never more than half of the time: the middle screen comes first */
    }
    if (!there && t - began > 2000) { end = DISPLAY_NONE; break; }
    Sleep(5);
  }
  put_back();
  LOG("[screen] over: drawn %u times in %u ms, the car's own picture changed %u times in %u ms; it took the layer back %u times", drawn, spent, changed, GetTickCount() - began, taken);
  display_state = end;
  return 0;
}

static DWORD show30_thread(void *what) { display_state = display30_run(&wanted, (int)what); return 0; }

void display_show(int what)                            /* 0: off, 1: the iPhone's map */
{
  if (!what) { wanted = 0; return; }
  if (display_state > 0) return;
  wanted = what;
  display_state = what;
  HANDLE thread = thread_start("driver display", carplay_plane ? show30_thread : show_thread, (void *)what, 0, 252);
  if (thread) CloseHandle(thread); else display_state = DISPLAY_NONE;
}
