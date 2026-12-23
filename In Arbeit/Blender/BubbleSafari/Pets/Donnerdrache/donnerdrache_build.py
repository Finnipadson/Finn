"""Donnerdrache (zwei Koepfe) - Bubble-Safari-Pet (Gewitterberge, Legendaer) nach Konzepte/ansichten-donnerdrache.webp. KEINE Plattform. x aus FRONT, y aus SIDE.
Teile je Kopf: HeadL/HeadR (Hals + Kopf, Gelenk am Halsansatz) und JawL/JawR."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _gewitter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(bl="#2D46BC", bl_l="#4260DA", bl_d="#213288", bl_h="#5E82EE", bl_n="#1A2464", we="#C6CADC", we_l="#E8EAF4", we_d="#9498B6", ha="#4FAAF0", ha_l="#7CC6FA", ha_d="#3484D2", gl="#4FDCFF", gl_l="#8CF2FF", gl_d="#1E90C8", la_l="#2FC4FF", lv_l="#9CF4FF", eye="#0E3A5A")
FUR = ("bl", "bl_l", "bl_d", "bl_n"); AZ = 88; bl = pk.ton(("bl", 5), ("bl_l", 3), ("bl_d", 2)); KR = (("go", "go_d"), ("go_l", "go"), ("go_h", "go_l"))
W1 = (("we_d", "we_d"), ("we", "we_d"), ("we_l", "we"), ("we_l", "we"))
BT = pk.dicht(((-104, 66, 112, 27), (-86, 56, 116, 38), (-50, 56, 114, 45), (-20, 56, 105, 42), (12, 56, 93, 38), (42, 54, 83, 30), (56, 50, 75, 25)), 16); BS = pk.dicht(((38, 48, 85, 28), (62, 46, 74, 22), (82, 48, 68, 16), (96, 54, 66, 12)), 14)
def zack(q, a, b, w=8):
    a, b = V(a), V(b); u = b - a; horn(q, [(*(a - u * .08), w * .55), (*(a + u * .22), w), (*(a + u * .6), w * .66), (*b, .8)], (("go_d", "go"), ("go", "go_l"), ("go_l", "go_h")), 6)
def _body():
    leuchten(); gluehen(("la_l", "lv_l")); q, d = part("Body", (0, -30, 85)); pk.ybody(q, BT, bl, n=16, ex=.7, front="bl", back="bl_d")
    for s in (1, -1):
        seitenplatten(q, ((-24, 86, 12, 14, "bl_l"), (0, 80, 11, 13, "bl"), (24, 74, 11, 11, "bl_l"), (-26, 58, 11, 8, "we"), (-6, 56, 10, 8, "we_l"), (14, 54, 10, 7, "we"), (36, 50, 10, 6, "we_l")), s)
        for y, k in ((-22, "bl_h"), (2, "bl_l"), (26, "bl_h")): r = pk.ysurf(BT, y, 62, 1, .7)[0]; kissen(q, (s * r[0], r[1], r[2]), (12, 11, 3.4), k, (s * .5, 0, 1), (0, 1, 0))
        f(q, (15, -98, 122), (17, -108, 84), 13, 7, W1, (1, .3, 0), s, voll=.9); f(q, (15, -98, 98), (14, -100, 64), 12, 7, W1, (1, .3, 0), s, voll=.9)
    for z0, z1, y0, y1, w in ((128, 98, -102, -120, 27), (112, 83, -106, -119, 28), (97, 70, -104, -113, 26), (84, 58, -96, -99, 22)): f(q, (0, y0, z0), (0, y1, z1), w, 10, W1, voll=.9)
    for a, b, w in (((0, -38, 110), (0, -18, 122), 8), ((0, -14, 101), (0, 6, 114), 8), ((0, 10, 93), (0, 29, 106), 8), ((0, 31, 85), (0, 51, 97), 7.6)): zack(q, a, b, w)
def _legs():
    for s in (1, -1):
        dv, dh = (0, 0) if s > 0 else (-7, -57)
        for nm, A, D in (("F", ((46, -60, 106, 23, 28), (54, -62, 84, 25, 30), (62, -64, 60, 22, 23), (68, -68, 36, 22, 20)), (0, .2, .7, 1)), ("B", ((40, 18, 74, 21, 24), (47, 22, 54, 23, 24), (54, 36, 32, 20, 20)), (0, .35, 1))):
            o = dv if nm == "F" else dh; A = [(a[0], a[1] + o * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 12), "Body"); beinkette(q, [(s * a[0], *a[1:]) for a in A], ("bl", "bl_l", "bl")); beinplatten(q, A, s, ("bl_l", "bl"))
            if nm == "F":
                pfote(q, s, 74, -109 + dv, 27, 51, 30, 3, ("bl", "bl_l", "bl_d"), KR, 17, 8); H = Haut(q)
                naht(q, H, "left" if s > 0 else "right", [(-86, 88), (-80, 99), (-72, 96), (-64, 104), (-56, 98), (-42, 99)], 8, (s, 0, .2)); naht(q, H, "front", [(s * x, z) for x, z in ((40, 90), (48, 97), (56, 94), (62, 100), (74, 88))], 8, (0, -1, .2))
            else: pfote(q, s, 54, 21 + dh, 29, 39, 27, 3, ("bl", "bl_l", "bl_d"), KR, 12, 8)
def _hals(h):
    N, x0 = LR(h), h * 38; q, d = part(f"Head{N}", (h * 24, -76, 122), "Body"); X = lambda e, x: x0 + e * x
    NK = ((23, -81, 108, 18, 27), (28, -81, 130, 16, 25), (34, -80, 152, 14, 23), (38, -81, 174, 12.5, 20), (38, -83, 194, 13, 18)); beinkette(q, [(h * x, y, z, a, b) for x, y, z, a, b in NK], ("bl", "bl_l", "bl", "bl_l"), (0, 1, 0))
    at = lambda z: next(tuple(p + (r - p) * (z - a[2]) / (b[2] - a[2]) for p, r in zip(a, b)) for a, b in zip(NK, NK[1:]) if a[2] <= z <= b[2])
    for z, k in ((184, "we"), (168, "we_l"), (152, "we"), (136, "we_l"), (120, "we")): c = at(z); kissen(q, (h * c[0], c[1] - c[4] * .95, z), (c[3] * .92, 5, 8.6), k, (0, -1, .1))
    for z, k in ((182, "bl_h"), (161, "bl_l"), (140, "bl_h"), (120, "bl_l")): c = at(z); kissen(q, (h * c[0], c[1] + c[4] * .94, z), (c[3] * .85, 5, 10), k, (0, 1, .1)); [kissen(q, (h * c[0] + e * c[3] * .95, c[1] + 6, z), (15, 4, 9.6), k if k != "bl_h" else "bl", (e, 0, 0)) for e in (1, -1)]
    for z, x in ((149, 33), (129, 28), (110, 24)):
        horn(q, [(h * (x - 6), -110, z - 5, 3), (h * (x + 8), -109, z + 1, 8), (h * (x + 18), -99, z + 8, 7), (h * (x + 24), -78, z + 17, .8)], (("go", "go_d"), ("go_l", "go"), ("go_h", "go_l")), 6)
    T = pk.dicht(((-116, 192, 207, 16, x0), (-106, 188, 214, 20, x0), (-90, 186, 219, 21, x0), (-74, 188, 215, 20, x0), (-62, 194, 206, 15, x0)), 12); pk.ybody(q, T, bl, n=14, ex=.66, front="bl", back="bl_d")
    L = lambda R, k: pk.bp.loft(q, [[p3(x0 + x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, (z0 + z1) / 2), (.74, z1), (-.74, z1), (-1, (z0 + z1) / 2))] for y, w, z0, z1 in R], M[k])
    L(((-138, 8, 189, 198), (-126, 11.5, 190, 202), (-112, 13, 192, 207)), "bl_l"); L(((-139, 10, 183, 192), (-124, 15, 183, 194), (-104, 19, 184, 197)), "we_l"); L(((-118, 12, 180, 186), (-108, 14, 176, 187), (-96, 15, 173, 188)), "mund")
    kissen(q, (x0, -141, 194), (7, 3, 4.6), "bl", (0, -1, .2)); kissen(q, (x0, -98, 219), (9, 12, 3), "bl_h", (0, -.1, 1), (0, 1, 0)); kissen(q, (x0, -76, 214), (13, 10, 3.4), "bl_l", (0, .4, 1), (0, 1, 0)); kissen(q, (x0, -60, 200), (13, 3.4, 9), "bl_h", (0, 1, .4))
    for e in (1, -1):
        kissen(q, (X(e, 4), -143, 196), (1.6, 1.4, 1.3), "bl_n", (e * .4, -1, .3))
        with grp(q): blick(q, e, 11.5 + e * x0, 203, 6.2, 3.6, 3, .8, ("rimm", "gl", "eye", "dot"), None, pup=None, glanz=False, rand=1.8, vor=2.6, yel2="gl_l")
        balken(q, (X(e, 3), -124, 207), (X(e, 20), -98, 216), (e * .4, -.8, .8), 10, 8, "bl_h", 11)
        for a, b, w, k in (((17, -106, 199), (34, -78, 203), 8, W1), ((16, -106, 189), (34, -82, 191), 8, W1), ((14, -100, 180), (26, -84, 178), 7, W1), ((17, -92, 208), (20, -78, 213), 6, W1)): flamme(q, (X(e, a[0]), a[1], a[2]), (X(e, b[0]), b[1], b[2]), w, 7, ref=(0, -.2, 1), waist=.5, voll=.8, keys=k)
        for x, y, r, l in ((5, -137, 2.4, 6), (10, -133, 3.2, 10), (13, -121, 2.6, 7)): reisszahn(q, (X(e, x), y, 184), (X(e, x), y, 184 - l), r, ("tooth", "zahn_d"))
    blitz(q, (h * 50, -98, 209), (h * 90, -38, 255), (h * -.5, -.3, .8), 8, 1.0); blitz(q, (h * 26, -107, 212), (h * 56, -65, 255), (h * -.6, -.3, .8), 8, 1.0)
    j = kiefer(f"Jaw{N}", [(-129, 162, 169, 9), (-119, 160, 172, 13), (-107, 168, 181, 15), (-94, 178, 191, 16)], "we", (x0, -96, 188), [(-124, 170, 6), (-112, 178, 8), (-100, 186, 8)], ((7.5, -127, 168, 177, 2.4), (11, -118, 171, 179, 2.4)), f"Head{N}", x0=x0)
    kissen(j, (x0, -130, 166), (8.4, 3, 4), "we_l", (0, -1, 0)); [kissen(j, (X(e, 14.5), -108, 174), (11, 3, 5), "we_l", (e, 0, -.2), (0, .5, 1)) for e in (1, -1)]
def _heads(): _hals(1); _hals(-1)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 42, -56, 124), "Body"); WX, WZ, WY = (float(os.environ.get(k, 0)) for k in ('WX', 'WZ', 'WY')); S = lambda P_: [V((s * (a + WX), b + WY, c + WZ)) for a, b, c in P_]
        J = (91, -8, 191); F1 = S((J, (118, 32, 181), (134, 66, 163), (145, 88, 133))); F2 = S((J, (105, 16, 166), (117, 32, 137), (122, 34, 107))); F3 = S((J, (91, -4, 160), (93, -8, 130), (93, -14, 98))); AR = S((J, (77, -30, 147), (62, -46, 122), (62, -50, 107)))
        fl = ("ha_d", "ha", "ha", "ha_l", "ha_l"); flughaut(q, F1, F2, .24, 5, 4, fl, 1.8); flughaut(q, F2, F3, .22, 5, 4, fl, 1.8); flughaut(q, F3, AR, .14, 5, 4, fl, 1.8)
        G = (("go_d", "go"), ("go", "go_l"), ("go_l", "go_h"))
        for F_, r in ((F1, (8, 7.4, 6, 1)), (F2, (6, 5.4, 4.6, 1)), (F3, (5.6, 5, 4.4, 1))): horn(q, [(*p, a) for p, a in zip(pk.bp.resample(F_, 4) if False else F_, r)], G, 6)
        beinkette(q, [(s * (x + WX), y + WY, z + WZ, r, r) for x, y, z, r in ((46, -58, 122, 6), (75, -33, 146, 6), (91, -9, 190, 7))], ("go", "go_l"), (0, 1, 0)); kissen(q, (s * (91 + WX), -8 + WY, 190 + WZ), (11, 11, 10), "go_l", (s * .7, -.7, 0), ch=.3)
TF = [((y - 80) / 60, (z - 85.2) / 60) for y, z in ((88, 50), (115, 63), (102, 70), (128, 84), (117, 92), (140, 121), (82, 97), (95, 92), (80, 72), (91, 68))]
def _tail():
    q, d = part("Tail", (0, 42, 64), "Body"); pk.ybody(q, BS, bl, n=14, ex=.7, front="bl_d", back="bl_d")
    for s in (1, -1): seitenplatten(q, ((52, 66, 9, 9, "bl"), (72, 62, 9, 8, "bl_l"), (52, 54, 9, 4, "we"), (72, 52, 9, 4, "we_l")), s)
    zack(q, (0, 55, 75), (0, 69, 85), 6.4); blitz(q, (0, 80, 85.2), (0, 140, 85.2), (0, 0, 1), 15, 1, ("go_d", "go", "go_l", "go", "go_l", "go_h", "go_l", "go_d", "go", "go_d"), 1, TF, .3)
STEPS = [("body", _body), ("legs", _legs), ("heads", _heads), ("wings", _wings), ("tail", _tail)]
haupt("Donnerdrache", "donnerdrache", COL, FUR, STEPS, HERE, AZ, [("Body", float(os.environ.get("KB", 1))), ("Head", float(os.environ.get("KH", .7))), ("Jaw", float(os.environ.get("KH", .7))), ("Leg", .5), ("Tail", float(os.environ.get("KT", 0))), ("Wing", float(os.environ.get("KW", 1)))], [((0, -110, 195), 0, 5, 210), ((38, -100, 195), 70, 5, 200), ((60, -30, 120), 40, 10, 330), ((0, 60, 110), 150, 18, 380)], dict(LEU, gl=1.2, gl_l=1.8, la_l=1.0, lv_l=1.7), .4, runden=4)
