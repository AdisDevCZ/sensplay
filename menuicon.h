/* menuicon.h - 0.8.0: the app's two icons in the car's own menu of apps. See menuicon.c */
#pragma once
#include <ihu/ihu.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Once, at the start. base: the app's folder, "...\0x0000009C\" with a \ at its end. fill 1: an icon that is NOT THERE is put there from the package; one that is there is never written to.
 * The log says what was found either way. What it returns: for each of the two a digit, tens the menu's icon and ones the store's: 1 there and the package's, 2 there and another, 3 not there, 4 not there and now put there, 5 could not be told */
int menu_icons(const wchar_t *base, int fill);
#ifdef __cplusplus
}
#endif
