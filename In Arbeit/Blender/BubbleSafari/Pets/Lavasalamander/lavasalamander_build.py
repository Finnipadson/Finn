"""Lava-Salamander - Bubble-Safari-Pet (Vulkan, Gewoehnlich) nach Konzepte/ansichten-lavasalamander.webp. KEINE Plattform.
Masse in px der SIDE-Ansicht (FRONT ist 1.087 x groesser gezeichnet)."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=15)
COL = dict(FARBEN); FUR = ("du", "du_l", "du_d", "ro", "ro_l", "ro_d")
du = pk.ton(("du", 5), ("du_l", 3), ("du_d", 2), ("ro", 1)); bauch = pk.ton(("og", 4), ("og_d", 3), ("og_l", 1)); AZ = 70
Y = lambda u, x=0: y_side(u, x, AZ)
BT = pk.dicht(((-88, 44, 142, 44), (-66, 38, 144, 62), (-42, 32, 142, 74), (-15, 29, 137, 74), (15, 29, 130, 68), (45, 33, 121, 62), (75, 40, 111, 54), (102, 46, 101, 40)), 18)
def _body():
    gluehen(); q, d = part("Body", (0, 0, 85)); n = 22
    R = pk.ybody(q, BT, lambda i, j: bauch(i, j) if math.sin(math.radians(pk.ang(j, n))) < -.62 else du(i, j), n=n, ex=.74, front="du_d", back="du_d"); H = Haut(q, R)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        for P_, k in (([(-28, 88), (-28, 114), (-8, 114), (12, 106), (10, 86), (-10, 84)], "ro"), ([(12, 84), (14, 104), (30, 100), (34, 80)], "ro_l"), ([(-22, 60), (-22, 82), (4, 80), (6, 60)], "du"), ([(8, 58), (8, 78), (32, 74), (34, 56)], "du_l"), ([(36, 56), (36, 76), (58, 74), (58, 56)], "du"), ([(-46, 118), (-44, 134), (-20, 133), (-18, 117)], "du_l"), ([(26, 104), (24, 122), (46, 117), (50, 100)], "du_l"), ([(-14, 118), (-14, 132), (12, 129), (14, 116)], "du")): panzer(q, H, v, P_, 6, k)
        riss(q, H, v, [(-8, 116), (12, 113, 5), (22, 104, 4), (30, 92, 4), (44, 87, 5), (56, 88)], 4); riss(q, H, v, [(-72, 118), (-54, 122, 5), (-36, 124, 4), (-35, 116)], 4); riss(q, H, v, [(58, 96), (62, 86), (70, 84)], 4); riss(q, H, "back", [(30, 104), (46, 112), (56, 108)], 4, s); riss(q, H, "back", [(24, 84), (36, 92), (44, 80), (46, 68)], 4, s)
        for y in (-46, -24, -2, 20, 42): r = H(v, y, 47); r and pk._pillow0(q, tuple(r[0]), (10, 3, 9), M["og_l" if y % 4 else "og"], tuple(r[1]), (0, 0, 1), .16, .9)
        # Schulterplatten und kleine Flammen
        for x0, x1, y0, y1, z0, z1, k in ((22, 46, -92, -50, 128, 144, "ro"), (40, 60, -82, -42, 114, 129, "du_l"), (54, 70, -74, -36, 98, 112, "ro"), (58, 73, -66, -30, 82, 95, "du")): balken(q, (s * x0, y0, z1 - 12), (s * (x0 + 12), y1, z1), (s * (x1 / 60), 0, 1.2), x1 - x0, 15, k)
        flamme(q, (s * 28, -52, 134), (s * 31, -36, 170), 12, 11); flamme(q, (s * 51, -52, 118), (s * 56, -36, 149), 9.5, 9)
        for x, y, z, k in ((30, 60, 112, "ro"), (44, 40, 112, "du"), (30, -14, 134, "ro"), (28, 24, 126, "du_l"), (48, 4, 122, "du_l")): pk._pillow0(q, (s * x, y, z), (13, 13, 5), M[k], (s * .1, -1, 0), (s * x / 60, 0, 1), .22, .9)
    for u, z, u1, z1, w in ((-34, 130, -4, 180, 15.5), (10, 122, 37, 170, 14.5), (48, 114, 70, 157, 12.5), (84, 102, 100, 142, 10.5)): flamme(q, (0, Y(u), z), (0, Y(u1), z1), w * 1.1, w, waist=.4, bow=2)
def _legs():
    for s in (1, -1):
        for nm, A in (("F", ((58, -64, 100, 18, 23), (69, -68, 78, 19, 24), (75, -76, 52, 18, 22), (72, -92, 28, 23, 24))), ("B", ((50, 58, 92, 17, 22), (62, 58, 74, 18, 23), (69, 62, 50, 18, 22), (68, 60, 26, 24, 23)))):
            q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 8), "Body")
            pk.zbody(q, pk.dicht([(z, y - ry, y + ry, rx, s * x) for x, y, z, rx, ry in A[::-1]], 17), du, n=14, ex=.66, seed=3 + s, top="du"); H = Haut(q); v = "left" if s > 0 else "right"
            x, y = A[3][0], A[3][1]; f = V((s * .12, -1, 0)).normalized(); sd = V((1, 0, 0))
            pk._limb0(q, [(s * x, y, 0, 26, 27), (s * x, y, 16, 26, 27), (s * x, y, 26, 23, 24)], M["og"], .2, (0, 1, 0)); pk._pillow0(q, (s * (x + 6), y + 22, 12), (17, 7, 11), M["og_d"], (0, 1, 0), (0, 0, 1), .2, .9)
            for t in (-1, 0, 1): c = V((s * x + t * 16.5, y - 21, 0)); zehe(q, c + V((0, 8, 0)), (s * .06 + t * .06, -1, 0), 9, 12, 26 - 2 * abs(t), "og_l", "og"); zehe(q, c, (s * .06 + t * .06, -1, 0), 8, 17 - 3 * abs(t), 20 - 2 * abs(t), "ge_l" if t <= 0 else "ge", "ge_d")
            yy = lambda z: next(a[1] + (b[1] - a[1]) * (a[2] - z) / (a[2] - b[2]) for a, b in zip(A, A[1:]) if z >= b[2])
            for z, w, h, dy, k in ((66, 12, 12, 6, "ro_l"), (88, 13, 11, -4, "du_l"), (46, 13, 9, 0, "du_l"), (66, 9, 12, -16, "du")): r = H(v, yy(z) + dy, z); r and pk._pillow0(q, tuple(r[0]), (w, 5, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
            for z, dx, k in ((74, 4, "ro"), (50, -3, "du_l")): r = H("front", s * (A[1][0] + dx), z); r and pk._pillow0(q, tuple(r[0]), (13, 4, 9), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
            riss(q, H, v, [(yy(60) - 14, 42), (yy(60) - 8, 52), (yy(60) + 2, 55)] if nm == "F" else [(yy(60) - 12, 74), (yy(60) - 8, 58), (yy(60) + 2, 44)], 3); riss(q, H, "front", [(s * 74, 40), (s * 70, 48), (s * 62, 52)], 3)
HT = pk.dicht(((-178, 68, 92, 27), (-164, 66, 97, 36), (-148, 65, 106, 46), (-128, 64, 124, 54), (-104, 60, 140, 58), (-78, 56, 146, 60)), 16)
def _head():
    q, d = part("Head", (0, -84, 100), "Body"); pk.ybody(q, HT, pk.ton(("du", 5), ("du_l", 2), ("du_d", 2)), n=20, ex=.56, front="du", back="du_d"); H = Haut(q)
    pk.bp.loft(q, [[p3(x * k, y, z + e) for x, e in ((-1, 0), (1, 0), (.86, 8), (-.86, 8))] for k, y, z in ((18, -180, 88), (21, -160, 93), (23, -142, 105), (25, -118, 124), (22, -96, 138))], M["du_l"])
    klotz(q, [(-19, 78), (19, 78), (22, 88), (15, 97), (-15, 97), (-22, 88)], -187, -164, "du_l"); klotz(q, [(-15, 68), (15, 68), (16, 78), (-16, 78)], -185, -164, "du")
    for s in (1, -1):
        pk._pillow0(q, (s * 13, -187, 85), (4.2, 2, 2.4), M["rimm"], (s * .1, -1, 0)); pk._pillow0(q, (s * 26, -176, 73), (13, 6, 5.5), M["du"], (s * .5, -1, 0), (0, 0, 1), .22, .9); pk._pillow0(q, (s * 43, -150, 79), (11, 6, 6), M["du_d"], (s, -.7, 0), (0, 0, 1), .22, .9)
        blick(q, s, 33, 88, 10.5, 6.8, 5, .62, ("la_l", "lv_l", "ro_d", "dot"), None, pup=(-.8, .0), glanz=False, rand=2.6)
        balken(q, (s * 12, -168, 91), (s * 52, -126, 116), (s * .3, -1, .7), 19, 13, "du_l", 18)
        # Nackenplatten: lange, uebereinander liegende Platten nach hinten
        for x, y, z, x1, y1, z1, w, k in ((30, -140, 118, 38, -58, 140, 20, "du"), (40, -138, 114, 58, -56, 138, 20, "du_l"), (15, -142, 120, 20, -52, 150, 18, "ro"), (51, -122, 98, 65, -58, 110, 19, "ro"), (55, -120, 80, 72, -64, 92, 20, "du"), (54, -118, 62, 66, -70, 70, 17, "du_l")): balken(q, (s * x, y, z), (s * x1, y1, z1), (s * (.25 + max(0, 130 - z) * .02), -.2, 1), w, 13, k)
        # Leuchtlippe
        L = [(s * 2, -183, 66), (s * 24, -182, 66), (s * 38, -168, 67), (s * 48, -146, 71), (s * 55, -122, 78), (s * 57, -108, 85)]
        for a, b in zip(L, L[1:]): balken(q, a, b, (s * .5 if abs(a[0]) > 24 else 0, -1, 0) if abs(b[0]) < 30 else (s, -.6, 0), 8, 5, "lv_l")
        zahn(q, (s * 33, -176, 70), 7, 18)
    flamme(q, (0, Y(-128), 116), (0, Y(-107), 166), 11, 10, waist=.45); flamme(q, (0, Y(-98), 130), (0, Y(-48), 193), 20, 19, waist=.45, bow=3)
    j, _ = part("Jaw", (0, -96, 62), "Head")
    pk.bp.loft(j, [[p3(x * w, y, z) for x, z in ((-.8, z0), (.8, z0), (1, (z0 + z1) / 2), (.98, z1), (-.98, z1), (-1, (z0 + z1) / 2))] for y, w, z0, z1 in ((-179, 28, 49, 63), (-172, 36, 46, 64), (-146, 47, 46, 67), (-118, 54, 49, 73), (-90, 52, 52, 74))], M["og"])
    for s in (1, -1):
        for x, y, w, k, n in ((10, -180, 9, "og_l", (0, -1, 0)), (28, -177, 9, "og", (s * .5, -1, 0)), (42, -158, 11, "og_l", (s, -.55, 0)), (51, -132, 13, "du", (s, -.3, 0)), (54, -106, 13, "du_l", (s, -.1, 0))): pk._pillow0(j, (s * x, y, 56), (w, 3, 7.5), M[k], n, (0, 0, 1), .2, .9)
def zahn(q, p, r, h):
    with grp(q): schal(q, [[p3(p[0] + x * r * k, p[1] + y * r * .8 * k, p[2] - h * t) for x, y in ((-1, .3), (0, -1), (1, .3), (0, 1))] for t, k in ((0, .9), (.25, 1), (1, .06))], lambda i, j: ("ge_l", "ge")[j % 2])
def _tail():
    q, d = part("Tail", (0, 92, 74), "Body"); C = [(0, 88, 72, 40, 28), (0, 112, 72, 33, 26), (0, 136, 74, 27, 23), (0, 157, 84, 22, 20), (0, 172, 102, 18, 16), (-1, 177, 122, 14, 13), (-3, 171, 138, 9, 8)]; n = 14
    R = pk.tube(q, C, lambda i, j: bauch(i, j) if math.sin(math.radians(pk.ang(j, n))) < -.7 and i < 4 else du(i, j), n, seed=3, ex=.72, cap1="du"); H = Haut(q, R)
    for s in (1, -1): v = "left" if s > 0 else "right"; riss(q, H, v, [(104, 86), (122, 84, 5), (142, 84, 4), (156, 94, 4), (166, 108)], 4); riss(q, H, v, [(150, 82), (156, 74)], 3); panzer(q, H, v, [(100, 64), (102, 80), (118, 78), (116, 62)], 5, "ro"); panzer(q, H, v, [(124, 58), (124, 76), (144, 78), (146, 64)], 5, "du_l")
    flamme(q, (0, Y(115), 94), (0, Y(125), 124), 8, 8.5, waist=.42); flamme(q, (-2, 170, 130), (-9, 134, 157), 10, 11, waist=.36)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("tail", _tail)]
pk.main("Lavasalamander", "lavasalamander", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Head", .6)], sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 2))), shots=[((0, -150, 85), 0, 5, 150), ((0, -140, 85), 70, 5, 170), ((0, 0, 110), 90, 25, 260), ((0, 150, 105), 90, 5, 110)])
