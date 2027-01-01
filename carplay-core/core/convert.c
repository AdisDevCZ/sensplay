/* convert.c - a row of a decoded picture (NV12, BT.601, 16 to 235) into blue, green, red and opaque, sixteen dots at a time with the processor's
 * vector unit: dot by dot the map behind the wheel took 23 ms for each picture. Compiled with -mfpu=neon, this file alone. From Lysview 2.0. */
#include <arm_neon.h>
#include "internal.h"

void row_mixed(u8 *to, const u8 *u, const u8 *v, int n)      /* u and v of their own, as FFmpeg has them -> in turn, as the unit's decoder does */
{
  for (; n >= 16; n -= 16, to += 32, u += 16, v += 16) { uint8x16x2_t c = { { vld1q_u8(u), vld1q_u8(v) } }; vst2q_u8(to, c); }
  for (; n > 0; n--) { *to++ = *u++; *to++ = *v++; }
}

void row_colours(u32 *to, const u8 *y, const u8 *uv, int n)      /* one u and v for two dots; what is left of n over a multiple of 16 is not done */
{
  const uint8x8_t black = vdup_n_u8(16), gain = vdup_n_u8(149);
  const int16x8_t middle = vdupq_n_s16(128);
  uint8x16x4_t out;
  out.val[3] = vdupq_n_u8(255);
  for (; n >= 16; n -= 16, to += 16, y += 16, uv += 16) {
    const uint8x16_t l = vld1q_u8(y);
    const uint8x8x2_t c = vld2_u8(uv);
    const int16x8_t u = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(c.val[0])), middle), v = vsubq_s16(vreinterpretq_s16_u16(vmovl_u8(c.val[1])), middle);
    const int16x8_t a = vreinterpretq_s16_u16(vshrq_n_u16(vmull_u8(vqsub_u8(vget_low_u8(l), black), gain), 1));      /* all in 1/64 */
    const int16x8_t b = vreinterpretq_s16_u16(vshrq_n_u16(vmull_u8(vqsub_u8(vget_high_u8(l), black), gain), 1));
    const int16x8_t blue = vmulq_n_s16(u, 129), red = vmulq_n_s16(v, 102), green = vmlaq_n_s16(vmulq_n_s16(u, -25), v, -52);
    const int16x8x2_t bb = vzipq_s16(blue, blue), gg = vzipq_s16(green, green), rr = vzipq_s16(red, red);
    out.val[0] = vcombine_u8(vqrshrun_n_s16(vqaddq_s16(a, bb.val[0]), 6), vqrshrun_n_s16(vqaddq_s16(b, bb.val[1]), 6));
    out.val[1] = vcombine_u8(vqrshrun_n_s16(vqaddq_s16(a, gg.val[0]), 6), vqrshrun_n_s16(vqaddq_s16(b, gg.val[1]), 6));
    out.val[2] = vcombine_u8(vqrshrun_n_s16(vqaddq_s16(a, rr.val[0]), 6), vqrshrun_n_s16(vqaddq_s16(b, rr.val[1]), 6));
    vst4q_u8((u8 *)to, out);
  }
}

/* Which of a picture's blocks, 64 dots wide and two rows high, are not what `was` has: a bit for each. Those are copied into it. One word from the vector unit for each block: that way is slow */
u32 rows_changed(u8 *was_y, u8 *was_uv, const u8 *y, const u8 *uv, int w)      /* w: a multiple of 16, also the length of a row */
{
  u32 found = 0;
  for (int at = 0, bit = 0; at < w; at += 64, bit++) {
    const int end = at + 64 < w ? at + 64 : w;
    uint8x16_t other = vdupq_n_u8(0);
    for (int i = at; i < end; i += 16) {
      other = vorrq_u8(other, veorq_u8(vld1q_u8(y + i), vld1q_u8(was_y + i)));
      other = vorrq_u8(other, veorq_u8(vld1q_u8(y + w + i), vld1q_u8(was_y + w + i)));
      other = vorrq_u8(other, veorq_u8(vld1q_u8(uv + i), vld1q_u8(was_uv + i)));
    }
    const uint32x2_t half = vreinterpret_u32_u8(vorr_u8(vget_low_u8(other), vget_high_u8(other)));
    if (!vget_lane_u32(vpmax_u32(half, half), 0)) continue;
    found |= 1u << bit;
    for (int i = at; i < end; i += 16) { vst1q_u8(was_y + i, vld1q_u8(y + i)); vst1q_u8(was_y + w + i, vld1q_u8(y + w + i)); vst1q_u8(was_uv + i, vld1q_u8(uv + i)); }
  }
  return found;
}

/* Three dots become two, across and down: each is the mean of the area that it covers, (2a + b) / 3 and (b + 2c) / 3, so that no thin line of the map is lost.
 * One division, by nine, for both directions: 3641 / 32768. */
static inline uint8x8_t ninth(uint16x8_t v) { return vqmovun_s16(vqrdmulhq_n_s16(vreinterpretq_s16_u16(v), 3641)); }
static inline uint16x8_t twice_and(uint8x8_t a, uint8x8_t b) { return vaddw_u8(vshll_n_u8(a, 1), b); }
static inline uint8x16_t both(uint8x16_t a, uint8x16_t b, uint8x16_t a1, uint8x16_t b1)      /* a, b: across, a counts twice; a1, b1: the next row, which counts once */
{
  const uint16x8_t l = twice_and(vget_low_u8(a), vget_low_u8(b)), h = twice_and(vget_high_u8(a), vget_high_u8(b));
  const uint16x8_t l1 = twice_and(vget_low_u8(a1), vget_low_u8(b1)), h1 = twice_and(vget_high_u8(a1), vget_high_u8(b1));
  return vcombine_u8(ninth(vaddq_u16(vaddq_u16(l, l), l1)), ninth(vaddq_u16(vaddq_u16(h, h), h1)));
}
static void two_rows(u8 *to, const u8 *near, const u8 *other, int n, int pairs)      /* near counts twice; pairs: u and v in turn stay together */
{
  for (; n >= 48; n -= 48, to += 32, near += 48, other += 48) {
    uint8x16_t a, b, c, d, e, f;
    if (pairs) {
      const uint16x8x3_t p = vld3q_u16((const uint16_t *)(const void *)near), q = vld3q_u16((const uint16_t *)(const void *)other);
      a = vreinterpretq_u8_u16(p.val[0]); b = vreinterpretq_u8_u16(p.val[1]); c = vreinterpretq_u8_u16(p.val[2]);
      d = vreinterpretq_u8_u16(q.val[0]); e = vreinterpretq_u8_u16(q.val[1]); f = vreinterpretq_u8_u16(q.val[2]);
      const uint16x8x2_t o = { { vreinterpretq_u16_u8(both(a, b, d, e)), vreinterpretq_u16_u8(both(c, b, f, e)) } };
      vst2q_u16((uint16_t *)(void *)to, o);
    } else {
      const uint8x16x3_t p = vld3q_u8(near), q = vld3q_u8(other);
      const uint8x16x2_t o = { { both(p.val[0], p.val[1], q.val[0], q.val[1]), both(p.val[2], p.val[1], q.val[2], q.val[1]) } };
      vst2q_u8(to, o);
    }
  }
}
void thirds_off(u8 *to, const u8 *from, int w, int h)
{
  for (int part = 0; part < 2; part++) {               /* the brightness, then the colours: as wide in bytes, half as high */
    const int rows = part ? h / 2 : h;
    for (int j = 0; j + 3 <= rows; j += 3, from += 3 * w, to += 2 * (w * 2 / 3)) {
      two_rows(to, from, from + w, w, part);
      two_rows(to + w * 2 / 3, from + 2 * w, from + w, w, part);
    }
  }
}

/* V60 0.6.1: NV12 made smaller to any size, for the map that gives up rows to the app's line under it (dim_picture.under). Between two rows first, then between two dots of that row, in 256ths.
 * Plain C: 560 x 336 from 640 x 384 are some 600 000 steps a picture. w, tw: even, at most 960 */
void scale_nv12(u8 *to, const u8 *from, int w, int h, int tw, int th)
{
  static u8 row[960];
  static u16 at[960];
  static u8 part[960];
  if (w < 2 || h < 2 || tw < 2 || th < 2 || w > 960 || tw > 960) return;
  for (int plane = 0; plane < 2; plane++) {             /* the brightness, then the colours: u and v in turn, half as many of each and half as many rows */
    const int n = plane ? w / 2 : w, tn = plane ? tw / 2 : tw, rows = plane ? h / 2 : h, trows = plane ? th / 2 : th, step = plane ? 2 : 1;
    for (int i = 0; i < tn; i++) { u32 x = (u32)i * ((u32)n << 8) / (u32)tn; at[i] = (u16)(x >> 8); part[i] = (u8)x; }
    for (int j = 0; j < trows; j++) {
      u32 yy = (u32)j * ((u32)rows << 8) / (u32)trows, f = yy & 255;
      const u8 *a = from + (yy >> 8) * (u32)w, *b = (int)(yy >> 8) + 1 < rows ? a + w : a;
      for (int i = 0; i < w; i++) row[i] = (u8)((a[i] * (256 - f) + b[i] * f + 128) >> 8);
      for (int i = 0; i < tn; i++) {
        int x = at[i], next = x + 1 < n ? x + 1 : x, g = part[i];
        for (int k = 0; k < step; k++) to[i * step + k] = (u8)((row[x * step + k] * (256 - g) + row[next * step + k] * g + 128) >> 8);
      }
      to += tw;
    }
    from += (u32)w * (u32)h;
  }
}
