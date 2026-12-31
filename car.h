/* car.h - what the car says about itself: range, fuel use, tyres. Read only. Everything here runs on the window's thread. */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif
enum { TYRES = 4, NOT_KNOWN = -1 };
enum { CAR_LEFT_OUT = -2, CAR_NONE, CAR_ASKED, CAR_GIVES };       /* LEFT_OUT: the app ended while it asked for something, so that is not asked any more; NONE: this unit gives nothing */
typedef struct {
  int state, range, average, recent;                        /* range: in the car's own unit; average: tenths of a litre for 100 km; recent: the same of the last kilometre */
  int tyre[TYRES];                                     /* thousandths of a bar: front left, front right, rear left, rear right */
} car_facts;
extern car_facts car_is;
void car_start(const wchar_t *data);                   /* once: the app's data folder, with a \ at its end */
int car_beat(void);                                    /* once a second, only while the page shows any of it: asks one thing. 1: something has changed */
void car_again(void);                                  /* asks once more for what was left out */
int car_kept(const wchar_t *name, int otherwise);      /* a small number that outlasts the app, 0 to 255 */
enum { OWN_TAKEN = 1, OWN_NO_STICK = -1, OWN_NO_FILE = -2, OWN_TOO_BIG = -3, OWN_NOT_PNG = -4, OWN_TOO_LARGE = -5, OWN_NOT_KEPT = -6 };
enum { OWN_MOST = 1 << 20, OWN_WIDE = 1320, OWN_HIGH = 580 };
int car_own_take(void);                                /* 0.7.0: auto.png of a USB stick is copied to data\\auto.png. One of OWN_; only with OWN_NOT_KEPT is an older one gone. The stick is only read */
int car_own_there(void);                               /* 1: data\\auto.png is there */
void car_own_drop(void);
int car_keep(const wchar_t *name, int v);              /* 0: the disk did not take it */
#ifdef __cplusplus
}
#endif
