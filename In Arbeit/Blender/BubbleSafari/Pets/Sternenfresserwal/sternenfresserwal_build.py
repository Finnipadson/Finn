"""Sternenfresser-Wal - Bubble-Safari-Pet (Void, legendaer) nach Konzepte/ansichten-sternenfresserwal.webp. KEINE Plattform, schwebt. x aus FRONT, y aus SIDE; Unterkiefer eigenes Teil (Maul geht auf)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _void import *
los()
COL = dict(FARBEN, **VOID); COL.update(vi="#30328A", vi_l="#4247AC", vi_d="#252665", vi_n="#1A1744", eb="#3C2873", eb_l="#4F3790", eb_d="#2B1C55", ex="#C2B4EE", ex_l="#D9CEFA", ex_d="#8C78C4", ak="#A83CF0", ak_l="#DC70FF", ak_d="#6C24C0", ey="#4FE0FF", ey_l="#C2F8FF", ey_d="#1A9AD4", tooth="#F3EDF6"); FUR = ("vi", "vi_l", "vi_d", "ex"); AZ = 90; vi = vt(5, 1, 4)
BT = pk.dicht(((-106, 60, 145, 73), (-72, 58, 148, 75), (-38, 59, 148, 74), (0, 62, 140, 66), (35, 67, 132, 54), (64, 73, 124, 41), (90, 82, 118, 28)), 16)
HT = pk.dicht(((-185, 83, 104, 33), (-176, 79, 119, 48), (-160, 76, 131, 61), (-134, 74, 140, 70), (-108, 73, 145, 74), (-92, 74, 146, 73)), 14)
def _body():
    gluehen(("gl", "gl_l", "gl_d", "ey", "ey_l", "ey_d")); q, _ = part("Body", (0, -20, 95)); pk.ybody(q, BT, vi, n=20, ex=.74, front="vi_n", back="vi_d")
    rillenbauch(q, [tuple(t) for t in pk.dicht(((-104, 19, 73, 69), (-60, 20, 72, 68), (-20, 28, 70, 62), (20, 40, 71, 51), (55, 54, 75, 39), (84, 71, 84, 26), (100, 83, 90, 15)), 14)], 11)
    panzerung(q, BT, (-104, -70, -36, -2, 32, 62, 88), (-12, 20, 52), 5.5, ("vi", "vi_l", "vi", "vi_d", "vi"), ex=.74, seed=4, versatz=.45); panzerung(q, BT, (-104, -78, -52, -26, 0, 26, 50, 72, 88), (54, 90), 7, ("eb", "eb_l", "eb", "eb_d"), ex=.74, seed=2, versatz=0)
    H = Haut(q)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; wuerfel(q, H, v, ((-72, 109), (-26, 107), (11, 105), (43, 103), (-82, 85), (-38, 85), (3, 84), (38, 83)))
        glut(q, "top", [(s * x, y) for x, y in ((27, -104), (24, -86), (32, -74), (32, -48), (24, -38), (25, -22), (32, -2), (31, 20), (24, 30), (28, 48), (25, 66), (21, 82))], 4.8, 2.6, .3, H)
    for s in (1, -1): kissen(q, (s * 64.5, -101, 66), (10, 5.5, 13), "vi", (s, -.12, -.1))                # Maulwinkel: deckt den dunklen Kern ab
    dorn(q, glatt([(0, 0, 138, 25), (0, 6, 150, 20), (0, 15, 160, 13), (0, 31, 171, .9)], 2), (0, 1, 0), .4, (("ak_d", "ak_d"), ("ak_d", "ak_d"), ("ak", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak")))
def _head():
    q, _ = part("Head", (0, -100, 100), "Body"); pk.ybody(q, HT, vi, n=20, ex=.72, front="vi_d", back="vi_n"); panzerung(q, HT, (-160, -134, -112, -94), (0, 24, 50, 90), 5.5, ex=.72, seed=6)
    platte_y(q, ((-191, 14, 86), (-187, 15, 104), (-176, 17, 116)), "vi_l", .84, 7); platte_y(q, ((-174, 19, 119), (-160, 22, 131), (-138, 24, 140)), "vi_l", .84, 6)
    K_ = [(66, -122), (60, -146), (50, -164), (36, -177), (18, -184), (0, -186)]; K_ = K_ + [(-x, y) for x, y in K_[-2::-1]]; rohr(q, [(x, y, 86, 6.6, 7.5) for x, y in K_], ("vi", "vi_l"), (0, 0, 1), .6, 10, .95)
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, 71), (1, 71), (1, 80), (-1, 80))] for y, w in ((-174, 30), (-160, 48), (-135, 59), (-100, 64))], M["mund_d"])
    for i in range(15):                                                             # Zahnreihe
        t = i / 14; p = weg([(x * .95, y + 5, 0) for x, y in K_], t); p2 = weg([(x * .95, y + 5, 0) for x, y in K_], min(1, t + .03)); d = (p2 - p) if t < .97 else (p - weg([(x * .95, y + 5, 0) for x, y in K_], t - .03)); n = V((d.y, -d.x, 0)); n = n if n.y < 0 or n.x * p.x > 0 else -n; k = 1 - .35 * abs(2 * t - 1); kissen(q, (p.x, p.y, 77 - 1.5 * k), (5.9 * (.72 + .28 * k), 4.6, 6.4 * k), "tooth", tuple(n), (0, 0, 1), .24, .8)
    for s in (1, -1):
        zorn(q, s, (34, -162, 100), (.75, -1, .06), 17, 12, (.05, .55)); balken(q, (s * 13, -184, 106), (s * 58, -132, 130), (s * .5, -.6, .7), 19, 15, "vi_l", 23); kissen(q, (s * 68, -122, 100), (15, 5, 13), "vi_l", (s, -.2, 0))
        glut(q, "top", [(s * 24, -122), (s * 29, -108), (s * 26, -96)], 4.8, 2.6, .3)
    j, _ = part("Jaw", (0, -98, 74), "Head"); rillenbauch(j, [tuple(t) for t in pk.dicht(((-181, 57, 69, 34), (-174, 47, 69, 46), (-158, 35, 69, 56), (-132, 25, 70, 63), (-104, 19, 71, 67), (-92, 20, 71, 67)), 13)], 11); pk.bp.loft(j, [[p3(x * w, y, z) for x, z in ((-1, 68), (1, 68), (1, 75), (-1, 75))] for y, w in ((-172, 28), (-158, 44), (-132, 54), (-100, 58))], M["mund"])
def _fins():
    for s in (1, -1):
        q, _ = part(f"Flosse{LR(s)}", (s * 60, -62, 64), "Body"); O = V((61, -66, 62)); u = V((47, 130, -58)); L = u.length; u.normalize(); c = V((.35, .3, .9)); c = (c - u * c.dot(u)).normalized(); n = u.cross(c); n = n if n.x > 0 else -n
        F = lambda a, b, e: tuple(V((s, 1, 1)) * (O + u * a + c * (b - 7 * math.sin(math.pi * max(0, min(1, a / L)))) + n * (e + 8 * math.sin(math.pi * max(0, min(1, a / L))))))
        U = [(-14, -14), (6, -25), (45, -27), (88, -24), (124, -15), (L, -2), (L - 5, 7), (112, 19), (72, 27), (32, 30), (-8, 24)]
        with grp(q):
            for e in (-1, 1): pass
            R = lambda f, e: [p3(*F(66 + (a - 66) * f, 1 + (b - 1) * f, e)) for a, b in U]; schal.__wrapped__(q, [R(.6, -7), R(.99, -3), R(.99, 3), R(.6, 7)], lambda i, j: "vi_d") if hasattr(schal, "__wrapped__") else schal(q, [R(.6, -7), R(.99, -3), R(.99, 3), R(.6, 7)], lambda i, j: "vi_d")
            for P_, k in (([(-12, -13), (6, -26), (26, -27), (26, -14), (8, -10), (-6, -2)], "ak"), ([(28, -28), (62, -27), (60, -13), (28, -14)], "ak_l"), ([(64, -27), (98, -23), (95, -10), (62, -13)], "ak"), ([(100, -23), (126, -15), (L + 1, -2), (124, -3), (97, -10)], "ak_l")): tafel.__wrapped__(q, P_, F, -7.5, 7.5, k, .84); tafel.__wrapped__(q, P_, F, 0, -9, k, .84)
            for P_, k in (([(-10, 0), (8, -8), (28, -12), (30, 6), (8, 12), (-8, 12)], "vi_l"), ([(-8, 14), (8, 14), (32, 8), (34, 30), (4, 28)], "vi"), ([(30, -12), (64, -11), (68, 6), (33, 7)], "vi"), ([(35, 9), (68, 8), (72, 26), (37, 30)], "vi_l"), ([(66, -11), (96, -8), (112, 0), (100, 8), (70, 6)], "vi_l"), ([(70, 8), (100, 10), (116, 2), (L - 10, 3), (112, 18), (74, 26)], "vi")): tafel.__wrapped__(q, P_, F, 0, 9.5, k, .86); tafel.__wrapped__(q, P_, F, 0, -9, "vi_d", .86)
def _tail():
    q, _ = part("Tail", (0, 84, 100), "Body"); rk = lambda w, i: "eb" if 60 < w < 120 else "ex_d" if 240 < w < 300 else ("vi", "vi_l", "vi_d")[int(w / 60) % 3]
    ringstueck(q, (0, 78, 100), (0, 104, 104), (31, 21), (25, 19), rk); ringstueck(q, (0, 98, 103), (0, 121, 113), (25, 19), (19, 17), rk)
    for s in (1, -1): glut(q, "top", [(s * 19, 88), (s * 14, 98), (s * 15, 108)], 4.2, 2.4, .3)
    q, _ = part("Tail2", (0, 114, 110), "Tail"); ringstueck(q, (0, 114, 109), (0, 128, 128), (19.5, 17), (16, 15), rk); ringstueck(q, (0, 126, 125), (0, 134, 146), (16, 15), (13, 13), rk)
    for s in (1, -1):
        U = [(-3, -13), (12, -19), (32, -24), (56, -29), (75, -18), (84, 21), (74, 24), (54, 28), (28, 27), (8, 20), (-3, 12)]; F = lambda a, b, e, s=s: (s * a, 136 + 1.1 * b + .15 * a - .5 * e, 138 + .42 * a + .66 * b + .85 * e)
        flosse(q, U, F, 8, ("ak", "ak_d", "ak", "ak_l", "ak", "ak_l", "ak_d", "ak", "ak_l", "ak", "ak_d"), .5, .3, (36, 0))
STEPS = [("body", _body), ("head", _head), ("fins", _fins), ("tail", _tail)]
haupt("Sternenfresserwal", "sternenfresserwal", COL, FUR, STEPS, HERE, AZ, [("Head", .75), ("Flosse", .6), ("Tail", .5)], [((0, -180, 90), 0, 5, 260), ((0, -140, 95), 70, 5, 330), ((60, 0, 90), 60, 25, 420), ((0, 110, 130), 150, 25, 330)], dict(TV, ey=1.1, ey_l=1.5, ey_d=.8), runden=4, mix=0)
