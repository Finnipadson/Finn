"""Mumien-Schakal - Bubble-Safari-Pet (Verwuestete Ruinen, ungewoehnlich) nach Konzepte/ansichten-mumienschakal.webp. KEINE Plattform. x aus FRONT, y aus SIDE."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _ruinen import *
los()
COL = dict(FARBEN, **GOLD); COL.update(na="#3E4354", na_l="#545A6E", na_d="#2B2F3C", na_n="#1D2029", cr="#D9C8A0", cr_l="#EFE0BC", cr_d="#B29E74", gr="#7E848E", gr_l="#A0A6AE", tk="#22CFC4", tk_l="#7CF4E8", tk_d="#149A94", gl="#2FE0D4", gl_l="#96FFF4", gl_d="#18A8A0", rimm="#161A22", nase="#20252F")
FUR = ("na", "na_l", "na_d", "na_n"); AZ = 90; na = pk.ton(("na", 5), ("na_l", 2), ("na_d", 3)); NA = ("na", "na_l", "na_d"); CR = ("cr", "cr_l", "cr_d"); KR = (("cr_l", "cr"), ("cr_l", "cr"), ("cr", "cr_d"))
BT = pk.dicht(((-98, 100, 146, 18), (-86, 86, 164, 28), (-58, 80, 174, 34), (-28, 83, 166, 35), (2, 92, 156, 32), (32, 97, 157, 33), (56, 92, 151, 34), (74, 98, 138, 28), (86, 106, 126, 16)), 18)
def _body():
    leuchten3(); q, d = part("Body", (0, -5, 125)); pk.ybody(q, BT, na, n=16, ex=.7, front="cr_d", back="na_d")
    for i, y in enumerate((-46, -30, -14, 2, 17)): spange(q, BT, y - 8.4, y + 8.4, -10, -170, 3.4 + i % 2, CR[(i + 1) % 2], 9, .7, 4, 0)
    platten(q, "front", [(0, 104, 13, 9, "cr_l"), (0, 90, 11, 7, "cr"), (15, 98, 6, 9, "cr"), (-15, 98, 6, 9, "cr")], 6)
    platten(q, "top", [(0, -30, 13, 9, "na_l"), (0, -10, 13, 9, "na"), (0, 10, 13, 9, "na_l"), (0, 30, 13, 9, "na"), (0, 50, 13, 9, "na_l"), (0, 68, 12, 8, "na")], 5)
    for s in (1, -1):
        platten(q, "left" if s > 0 else "right", [(-22, 136, 11, 13, "na"), (0, 134, 11, 13, "na_l"), (22, 132, 11, 13, "na"), (-20, 156, 11, 8, "na_l"), (2, 116, 11, 6, "na"), (62, 118, 10, 10, "na_l")], 4.5)
        eckband(q, [(s * 28, 24, 152), (s * 31, 46, 154), (s * 34, 62, 141), (s * 33, 73, 125)], (s * .8, .1, .6), 16, 7); eckband(q, [(s * 30, 28, 153), (s * 33, 46, 154), (s * 36, 61, 141), (s * 35, 70, 128)], (s * .8, .1, .6), 7, 9, ("go_l", "go_l", "go"))
        FU = [(-.75, .5), (.05, 1), (1, .62), (.62, -.55), (-.62, -1)]; pk._pillow0(q, (s * 50, -46, 132), (24, 11, 25), M["go_d"], (s, 0, .12), (0, 0, 1), .3, .96); rune(q, (s * 61, -46, 132), (s, -.12, .2), (0, 0, 1), 26, 26, "vieleck", 6, -s, .24, "go", ("go_l", "go_l", "go_d"), ecken=FU, tief=10)
def _bein(nm, s, A, fy, dv, D):
    A = [(a[0], a[1] + dv * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 10), "Body"); B = blockbein(q, A, s, ("na", "na_l", "na", "na_d"), "na_l", "na"); g = s * 3
    muffe(q, B[2], B[3], .28, .62, 5.6, CR, kipp=g, kq=-3); muffe(q, B[2], B[3], .62, 1.0, 4.8, ("cr_l", "cr", "cr_d"), kipp=-g * 1.3, kq=2); muffe(q, B[3], B[4], 0, .5, 5.8, CR, kipp=g * .8, kq=-2)
    pfote(q, s, 46, fy + dv, 28, 48, 25, 4, NA, KR, 11, 4.6)
def _legs():
    for s in (1, -1):
        _bein("F", s, ((36, -56, 136, 20, 27), (39, -58, 106, 21, 25), (40, -62, 80, 18, 20), (41, -71, 48, 17, 18), (43, -80, 24, 17, 18)), -112, 0 if s > 0 else -18, (0, .3, .7, 1, 1)); _bein("B", s, ((36, 46, 132, 19, 28), (42, 40, 104, 20, 26), (44, 54, 78, 17, 18), (45, 72, 48, 15, 15), (46, 74, 24, 16, 16)), 45, 0 if s > 0 else -60, (.1, .45, .85, 1, 1))
def _head():
    q, d = part("Head", (0, -70, 172), "Body"); pk._limb0(q, [(0, -64, 146, 28, 27), (0, -70, 172, 27, 27), (0, -73, 200, 29, 26), (0, -74, 216, 27, 24)], M["na_d"], .28, (0, 1, 0))
    for z, k in ((172, "na"), (194, "na_l")):
        kissen(q, (0, -98, z), (15, 4, 10), k, (0, -1, 0)); kissen(q, (0, -46, z + 4), (17, 4, 11), k, (0, 1, .1))
        for s in (1, -1): kissen(q, (s * 28, -62, z), (12, 4, 10), "na" if k != "na" else "na_l", (s, .2, 0))
    for s in (1, -1): kissen(q, (s * 24, -88, 174), (7, 4, 17), "cr", (s * .8, -.7, 0)); kissen(q, (s * 27, -79, 196), (7, 4, 11), "cr_l", (s, -.4, 0))
    kissen(q, (0, -49, 218), (15, 9, 13), "na_l", (0, 1, .1)); kissen(q, (0, -56, 233), (13, 8, 8), "na", (0, .7, 1), (0, 1, 0))
    U = lambda a: V((math.cos(a) * 36, -70 + math.sin(a) * 38, 168 + math.sin(a) * 17)); L = lambda a: V((math.cos(a) * 46, -74 + math.sin(a) * 45, 143 + math.sin(a) * 30)); n = 18; R = []          # Kragen: schraeger Kegelring
    for i in range(n + 1): a = 2 * math.pi * (i + .5) / n; u, l = U(a), L(a); o = V((math.cos(a), math.sin(a), .35)).normalized(); R.append([p3(*p) for p in (u - o * 6, u + o * 3, u.lerp(l, .16) + o * 4.4, u.lerp(l, .2) + o * 2.4, u.lerp(l, .82) + o * 2.6, u.lerp(l, .86) + o * 5, l + o * 3, l - o * 8)])
    with grp(q): schal(q, R, lambda i, j: ("go_l", "go_l", "go_d", ("go", "go_l")[i % 2], "go_d", "go_l", "go_d", "go_d")[j])
    for g in (-58, -29, 0, 29, 58):
        a0, a1 = math.radians(270 + g - 9.5), math.radians(270 + g + 9.5); m = math.radians(270 + g); o = V((math.cos(m), math.sin(m), .3)).normalized(); Q = [U(a0).lerp(L(a0), .26), U(a1).lerp(L(a1), .26), U(a1).lerp(L(a1), .8), U(a0).lerp(L(a0), .8)]; c = sum(Q, V()) / 4
        with grp(q): schal(q, [[p3(*(c + (p - c) * f + o * e)) for p in Q] for f, e in ((1, 0), (1, 5), (.7, 8))], lambda i, j: ("tk_d", "tk", "tk_d", "tk")[j] if i == 0 else ("tk_l", "tk", "tk_d", "tk_l")[j])
        a, b = math.radians(270 + g + 14.5), math.radians(270 + g + 14.5); eckband(q, [U(a).lerp(L(a), .15) + o * 3, U(a).lerp(L(a), .88) + o * 3], tuple(V((math.cos(a), math.sin(a), .3))), 5, 2.6, ("go_l", "go_l", "go"))
    HT = pk.dicht(((-161, 187, 205, 8.5), (-154, 183, 208, 12), (-134, 187, 213, 15), (-126, 188, 224, 23), (-108, 191, 238, 30), (-86, 195, 243, 32), (-70, 200, 240, 28), (-58, 206, 230, 20)), 15); pk.ybody(q, HT, na, n=14, ex=.64, front="na_l", back="na_d")
    klotz(q, [(-8, 206), (8, 206), (9, 198), (5, 191), (-5, 191), (-9, 198)], -166, -152, "nase", .84); balken(q, (0, -152, 184), (0, -112, 190), (0, 0, -1), 21, 5, "na_d", 28); platte_y(q, [(-156, 7, 207), (-138, 8, 212), (-126, 9, 221)], "na_l", .8, 4); platte_y(q, [(-128, 12, 224), (-108, 14, 238), (-84, 13, 244)], "na_l", .8, 5)
    for s in (1, -1):
        kissen(q, (s * 14, -138, 199), (15, 3.4, 8), "na", (s, -.1, 0)); kissen(q, (s * 31, -88, 208), (13, 5, 11), "na_l", (s, 0, 0)); kissen(q, (s * 29, -106, 200), (11, 4, 8), "na", (s, -.4, 0))
        mandel(q, s, 21, -120, 213, 12, 6.5, .5, (.85, -1, .1), ("rimm", "gl", "gl_l"), 1.3, .5)
        eckband(q, [(s * 11, -133, 208), (s * 21, -124, 203), (s * 30, -107, 209), (s * 33, -96, 222), (s * 32, -89, 230)], (s * .95, -.6, 0), 6, 4.6, ("go_l", "go_l", "go_d"))
        balken(q, (s * 8, -128, 219), (s * 29, -100, 235), (s * .5, -.6, .7), 11, 8, "gr", 13); balken(q, (s * 10, -129, 221), (s * 27, -103, 235), (s * .5, -.6, .7), 5, 9, "gr_l", 6)
        e, _ = part(f"Ear{LR(s)}", (s * 23, -76, 234), "Head"); spitzohr(e, (s * 24, -76, 226), (s * 17, -80, 299), (s * .55, -1, .1), 34, 14, ("na_l", "na", "na_d"), ("go_l", "go", "go_d"), "tk", .46, ((0, .74), (.2, 1), (.46, .84), (.46, .95), (.85, .5), (1, .26)), .34)
def _tail():
    q, d = part("Tail", (0, 80, 122), "Body"); P_ = glatt([(0, 76, 124, 13, 13), (0, 90, 102, 13.5, 13), (0, 100, 76, 12.5, 12), (0, 110, 50, 12, 11.5), (0, 124, 30, 11, 10.5), (0, 142, 16, 10, 9.5), (0, 164, 12, 7.5, 7)], 2); K = ("na", "cr", "cr_l", "na", "cr", "na_l", "cr_l", "na", "cr", "cr_l", "na_l", "na")
    rohr(q, [(*p[:3], p[3] * (1.08 if K[min(i, 11)][0] == "c" else .92), p[4] * (1.08 if K[min(i, 11)][0] == "c" else .92)) for i, p in enumerate(P_)], K, (1, 0, 0), .62, 10, .9)
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("head", _head)]
haupt("Mumienschakal", "mumienschakal", COL, FUR, STEPS, HERE, AZ, [("Head", .5), ("Ear", .5), ("Leg", .5), ("Tail", .5)], [((0, -120, 210), 0, 5, 170), ((0, -100, 210), 70, 5, 230), ((0, -90, 140), 20, 8, 190), ((40, -70, 50), 40, 10, 170)], TL, runden=4, mix=.7)
