"""Bluetenhirsch - Bubble-Safari-Pet nach Konzepte/ansichten-bluetenhirsch.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(fe="#EE9A2A", fe_l="#FFB844", fe_d="#D8801C", fe_dd="#B8641A", cr="#FFE6C4", cr_l="#FFF4E0", cr_d="#F0CCA2", hu="#4E2E26", hu_l="#6A4236", hu_d="#36201C", wood="#8A4C26", wood_l="#A8622E", wood_d="#6C3A1E", spi="#F4AC2C", spi_d="#DC8A1C", ohr_="#FFB8AE", ohr_d="#F29A94", ohr_h="#FFD0C6", nase="#5A3226", mund="#8A4A30", eyew="#FFFFFF", iris="#28A8EC", iris_d="#1068B8", eye="#141020", wim="#3A1E16", fleck="#FFF4E0",
           pink="#FF9CCB", pink2="#F06CA8", weiss="#FFFFFF", weiss2="#FFE0E8", yolk="#FFC81E", yolk2="#F2A018", leaf="#6CA82A", leaf2="#4C8620", leafl="#8CC83C")
FUR = ("fe", "fe_l", "fe_d", "cr", "cr_l", "cr_d"); fur = pk.ton(("fe", 5), ("fe_l", 3), ("fe_d", 2)); cr = pk.ton(("cr", 3), ("cr_l", 2), ("cr_d", 1))
BT = pk.dicht(((-64, 90, 122, 24), (-52, 78, 134, 33), (-24, 74, 138, 37), (6, 78, 136, 35), (34, 82, 136, 36), (54, 88, 132, 32), (68, 98, 122, 22)))
def _body():
    q, d = part("Body", (0, 0, 105)); pk.ybody(q, BT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 22))) < -.55 else fur(i, j), n=22, ex=.68, front="cr", back="fe")
    pk.tube(q, [(0, -50, 118, 27, 27), (0, -58, 138, 20, 22), (0, -60, 158, 17, 19), (0, -60, 172, 17, 19)], lambda i, j: cr(i, j) if 225 < pk.ang(j, 16) < 315 else fur(i, j), 16, seed=4)
    for r, (z, w, m) in enumerate(((152, 10, 3), (138, 14, 3), (124, 18, 4), (110, 18, 4), (96, 14, 3), (84, 8, 2))):                # Brustfell: gestufte Creme-Platten
        for k in range(m):
            x = (k / (m - 1) - .5) * 2 * w; h = pk.auf(q, "front", x, z)
            if h: pk.box(q, p3(*(V(h[0]) + V((0, -1.2, -(k % 2) * 4)))), V((1, 0, 0)), V((0, 0, 1)), V((0, -1, 0)), .066, .1, .035, M[("cr_l", "cr", "cr_d")[(k + r) % 3]], .95)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; hu = lambda l, x, y: [pk._limb0(l, [(s * x + e, y + 12, 9, 7.2, 9), (s * x + e * 1.05, y - 6, 8, 7.4, 8), (s * x + e, y - 20, 5.5, 6, 5.5)], M[("hu", "hu_l")[e > 0]], .25, (0, 0, 1)) for e in (-7, 7)]
        ringe = lambda i, j: cr(i, j) if i in (0, 1, 4) else fur(i, j)
        for vv, P_ in ((True, ((14, -46, 19, 14, 14), (26, -45, 19, 13, 13), (34, -45, 19, 11, 11), (44, -45, 19, 11, 11), (56, -45, 20, 12, 12), (72, -44, 21, 14, 14), (92, -42, 22, 19, 15), (112, -40, 22, 17, 12))), (False, ((14, 46, 20, 14, 14), (26, 48, 20, 13, 13), (34, 51, 20, 11, 11), (46, 53, 20, 11, 11), (60, 50, 21, 15, 13), (76, 42, 23, 24, 16), (96, 38, 24, 28, 16), (114, 40, 23, 22, 12)))):
            l, _ = part(f"Leg{'F' if vv else 'B'}{LR(s)}", (s * 22, P_[-1][1], 106), "Body"); pk.zbody(l, tuple((z, y - ry, y + ry, rx, s * x) for z, y, x, ry, rx in P_), ringe if vv else lambda i, j: cr(i, j) if i in (0, 1) else fur(i, j), n=12, ex=.62, seed=5 + s, top="fe"); hu(l, P_[0][2], P_[0][1])
            y0 = P_[2][1]; ranke(l, [((s * 34, y0 - 10, 31), (s, -.6, 0)), ((s * 34, y0 + 8, 34), (s, .5, 0))], (((.8, "weiss", 8),) if not vv else ()), 3, (8, 10), (6, 7), 8, 3); ranke(l, [((s * 34, y0 + 8, 52), (s, .5, 0)), ((s * 32, y0 + 12, 60), (s, .8, 0))], (), 5, (8, 10), (6, 7), 8, 3)
        for y, z, w in ((22, 122, 10), (34, 126, 9), (44, 121, 9), (30, 112, 8), (54, 112, 7)): pk.fleck(q, v, y, z, w, w * .7, "fleck", 3)
        ranke(q, [((s * 8, -22, 158), (s * .5, .6, .4)), ((s * 24, -36, 148), (s, 0, .5)), ((s * 34, -26, 132), (s, 0, .3)), ((s * 36, -8, 116), (s, 0, .1)), ((s * 37, -14, 94), (s, 0, 0))], (), 2, (13, 17), (10, 12), 7, 8); ranke(q, [((s * 20, -10, 138), (s * .4, 0, 1)), ((s * 14, 14, 138), (s * .3, 0, 1)), ((s * 14, 40, 138), (s * .3, 0, 1)), ((s * 22, 60, 128), (s * .6, .6, .6)), ((s * 25, 68, 108), (s * .7, .8, 0))], ((.42, "pink", 7),), 4, (11, 14), (8, 10), 8, 6)
        for p, n, r, k in (((s * 30, -34, 140), (s * 1, -.45, .2), 18, "pink"), ((s * 38, -10, 124), (s, -.1, .1), 13, "pink"), ((s * 26, -12, 146), (s, .1, .6), 9, "pink"), ((s * 38, 46, 108), (s, .1, .1), 11, "weiss"), ((s * 26, 64, 122), (s * .9, .7, .2), 10, "pink")): blume(q, p, n, r, k, r, 2)
    t, _ = part("Tail", (0, 60, 122), "Body")
    for x, z, y1, z1, w, c in ((0, 128, 72, 160, 22, ("fe", "fe_l")), (-9, 124, 76, 152, 18, ("fe_d", "fe")), (9, 124, 76, 152, 18, ("fe_d", "fe")), (0, 120, 86, 150, 20, ("cr", "cr_l")), (-8, 116, 90, 138, 17, ("cr_d", "cr_l")), (8, 116, 90, 138, 17, ("cr_d", "cr_l")), (0, 110, 90, 126, 17, ("cr", "cr_l")), (-7, 108, 84, 112, 14, ("cr_d", "cr")), (7, 108, 84, 112, 14, ("cr_d", "cr"))): pk.feder(t, (x, 60, z), (x * 1.5, y1, z1), (0, 1, .5), w, c, 9, .35)
HT = pk.dicht(((-88, 160, 192, 24), (-80, 157, 200, 27), (-62, 156, 204, 28), (-46, 158, 204, 27), (-36, 164, 198, 21)))
def _head():
    q, d = part("Head", (0, -58, 164), "Body"); pk.ybody(q, HT, fur, n=20, ex=.5, front="fe", back="fe_d"); pk.quader(q, -7, 7, -92, -50, 194, 208, "fe_l"); pk.quader(q, -6, 6, -96, -84, 178, 196, "fe_l", n=(0, -1, .3))
    with grp(q):
        pk._limb0(q, [(0, -84, 166, 22, 11), (0, -100, 165, 17, 10), (0, -112, 165, 13, 8)], M["cr"], .3, (0, 0, 1)); pk._limb0(q, [(0, -86, 176, 13, 5), (0, -108, 173, 9, 4)], M["fe_l"], .3, (0, 0, 1)); pk._pillow0(q, (0, -118, 172), (9, 6, 5.5), M["nase"], ch=.35); pk._pillow0(q, (0, -119, 165.5), (3, 3, 4), M["nase"], ch=.3)
        for s in (1, -1): pk._limb0(q, [(0, -121.5, 161, 1.2), (s * 6, -119, 158.5, 1.2), (s * 12, -114, 160, 1.2), (s * 17.5, -103, 164.5, 1.1), (s * 21, -94, 167, 1)], M["mund"], .2)
    for s in (1, -1):
        klarauge(q, s, 19, 181, 8.5, 11, .45); pk.fleck(q, "front", s * 22, 165, 9, 6, "cr", 3)
        e, _ = part(f"Ear{LR(s)}", (s * 24, -48, 190), "Head"); ohr(e, (s * 22, -50, 188), (s * 64, -40, 207), (s * .25, -1, -.1), 34, 9, ("fe", "fe_l", "fe_d"), ("ohr_d", "ohr_", "ohr_h"), rows=6, shape=((0, .55), (.3, 1), (.65, .95), (1, .4)), seed=3 + s, rimw=.17)
        g, _ = part(f"Antler{LR(s)}", (s * 10, -50, 202), "Head"); K = ("wood", "wood_l", "wood_d"); P = lambda *t: [(s * x, y, z, r) for x, y, z, r in t]
        pk.ast(g, P((10, -50, 200, 8.5), (24, -46, 214, 8), (46, -30, 226, 7.5), (62, -14, 238, 7), (68, 0, 258, 6.5), (68, 8, 276, 6)), K, 3); pk.ast(g, P((26, -46, 214, 7), (18, -58, 224, 6), (22, -68, 238, 6), (19, -72, 248, 6)), K, 4); pk.ast(g, P((48, -30, 226, 7), (50, -36, 242, 6.5), (40, -44, 252, 6), (42, -47, 262, 5.5), (34, -50, 270, 5.5)), K, 5)
        for x, y, z in ((19, -73, 253), (34, -51, 276), (68, 9, 281)): pk._pillow0(g, (s * x, y, z), (6.5, 6.5, 6), M["spi"], (0, 0, 1), (0, 1, 0), ch=.25)
        for x, y, z, r, k, nx in ((62, 8, 280, 15, "pink", .5), (82, 2, 249, 15, "pink", .8), (76, -12, 218, 12, "weiss", .7), (30, -56, 262, 9, "pink", .5)):
            n = V((s * nx, -1, .1)); _tier._blu(g, (s * x, y - 7, z), tuple(n), r * 1.15, k, x); [pk.laub(g, [((s * x + math.cos(a) * r * .8, y - 3, z + math.sin(a) * r * .8), tuple(n), (math.cos(a), 0, math.sin(a)))], (r * 1.05, r * 1.25), (r * .8, r * .9), int(a * 3)) for a in [.4 + x + k_ * 2.09 for k_ in range(3)]]
            blu = V((s * nx, 1, .1)); _tier._blu(g, (s * x, y + 7, z), tuple(blu), r * .9, k, x + 1)
STEPS = [("body", _body), ("head", _head)]
pk.main("Bluetenhirsch", "bluetenhirsch", 0, COL, FUR, STEPS, HERE, side_az=78, light=1.15, passform=dict(runden=2, far=22, keep=[("Head", .6), ("Leg", .3), ("Ear", .4)], grob=("Antler",)), shots=[((0, -80, 185), 10, 6, 230), ((30, 0, 120), 75, 10, 320)])
