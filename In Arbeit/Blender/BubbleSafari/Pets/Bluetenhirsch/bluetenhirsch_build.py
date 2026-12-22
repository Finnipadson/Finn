"""Bluetenhirsch - Bubble-Safari-Pet nach Konzepte/ansichten-bluetenhirsch.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=15)
COL = dict(fe="#EE9A2A", fe_l="#FFB844", fe_d="#D8801C", fe_dd="#B8641A", cr="#FFE6C4", cr_l="#FFF4E0", cr_d="#F0CCA2", hu="#4E2E26", hu_l="#6A4236", hu_d="#36201C", wood="#8A4C26", wood_l="#A8622E", wood_d="#6C3A1E", spi="#F4AC2C", spi_d="#DC8A1C", ohr_="#FFB8AE", ohr_d="#F29A94", ohr_h="#FFD0C6", nase="#5A3226", mund="#8A4A30", eyew="#FFFFFF", iris="#28A8EC", iris_d="#1068B8", eye="#141020", wim="#3A1E16", fleck="#FFF4E0",
           pink="#FF9CCB", pink2="#F06CA8", weiss="#FFFFFF", weiss2="#FFE0E8", yolk="#FFC81E", yolk2="#F2A018", leaf="#6CA82A", leaf2="#4C8620", leafl="#8CC83C")
FUR = ("fe", "fe_l", "fe_d", "cr", "cr_l", "cr_d"); fur = pk.ton(("fe", 5), ("fe_l", 3), ("fe_d", 2)); cr = pk.ton(("cr", 3), ("cr_l", 2), ("cr_d", 1))
def _blatt(q, pts, L=(15, 21), w=(9, 12), seed=1, mats=None, **k):
    """Rundliche, dicke Blaetter wie im Blatt statt spitzer Zacken."""
    r = random.Random(seed)
    for p, n, d in pts:
        n, d = V(n).normalized(), V(d).normalized(); d = d - n * d.dot(n); d = (d.normalized() if d.length > .01 else V((0, 0, -1))) + n * .18; d.normalize(); l, b = r.uniform(*L) * .95, r.uniform(*w) * 1.18
        pk._pillow0(q, tuple(V(p) + d * l * .42), (b / 2, 2.6, l / 2), M[("leaf", "leaf2", "leafl", "leaf")[r.randrange(4)]], tuple(n), tuple(d), .42, .74); pk._pillow0(q, tuple(V(p) + d * l * .86), (b * .27, 2, l * .2), M["leafl"], tuple(n), tuple(d), .5, .7)
pk.laub = _blatt
BT = pk.dicht(((-84, 102, 142, 18), (-72, 86, 142, 27), (-54, 78, 142, 32), (-24, 77, 140, 34), (6, 81, 139, 33), (34, 85, 139, 34), (54, 88, 135, 32), (68, 98, 126, 23)), 15)
FLB = {  # (z, y, ry, rx) je Bein: links nah, rechts in Schrittstellung davor (wie im Blatt)
 ("F", 1): ((17, -45, 14, 15), (30, -43, 13, 14), (37, -42, 11, 11.5), (47, -41, 10, 11), (61, -41, 10, 11), (78, -40, 13, 13), (98, -38, 20, 15), (120, -38, 17, 13)),
 ("F", -1): ((17, -66, 14, 15), (30, -63, 13, 14), (37, -61, 11, 11.5), (47, -59, 10, 11), (61, -57, 10, 11), (78, -52, 13, 13), (98, -43, 20, 15), (120, -40, 17, 13)),
 ("B", 1): ((17, 62, 14, 15), (30, 65, 12, 14), (37, 67, 10.5, 11.5), (48, 66, 10, 11), (62, 60, 12, 12), (76, 52, 18, 14), (94, 46, 23, 16), (116, 44, 20, 13)),
 ("B", -1): ((17, 24, 14, 15), (30, 28, 12, 14), (37, 31, 10.5, 11.5), (48, 34, 10, 11), (62, 36, 12, 12), (76, 38, 18, 14), (94, 42, 23, 16), (116, 44, 20, 13))}
def _body():
    q, d = part("Body", (0, 0, 105)); pk.ybody(q, BT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 20))) < -.62 else fur(i, j), n=20, ex=.66, front="fe", back="fe")
    pk.tube(q, [(0, -54, 116, 27, 27), (0, -60, 138, 21, 24), (0, -61, 158, 18, 22), (0, -60, 174, 18, 22)], lambda i, j: cr(i, j) if 235 < pk.ang(j, 14) < 305 else fur(i, j), 14, seed=4)
    for k, (x, z0, z1) in enumerate(((0, 170, 78), (-9.6, 170, 84), (9.6, 170, 84), (-19, 128, 100), (19, 128, 100))):                # Brustlatz: gerade Spalten aus langen Creme-Brettern
        z = z0 - (k % 3) * 5; r = 0
        while z > z1:
            L = min((26, 21, 24)[(k + r) % 3], z - z1 + 5); h, h2 = pk.auf(q, "front", x, z - 2), pk.auf(q, "front", x, z - L + 1)
            if h and h2: A, B = V(h[0]), V(h2[0]); up = (A - B).normalized(); m_ = (A + B) / 2; hm = pk.auf(q, "front", x, m_.z); m_.y = min(m_.y, hm[0][1] if hm else m_.y); pk.box(q, p3(*(m_ + V((0, -.8 - ((k + r) % 2) * 1.3, 0)))), V((1, 0, 0)), up, V((0, -up.z, up.y)), .047, L / 200, .034, M[("cr_l", "cr", "cr_l", "cr_d", "cr")[(k * 2 + r) % 5]], .97)
            z -= L; r += 1
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        for vv in ("F", "B"):
            P_ = FLB[vv, s]; l, _ = part(f"Leg{vv}{LR(s)}", (s * 22, P_[-1][1], 108), "Body")
            pk.zbody(l, tuple((z, y - ry, y + ry, rx, s * 22) for z, y, ry, rx in P_), (lambda i, j: cr(i, j) if i in (0, 1, 3) else fur(i, j)) if vv == "F" else (lambda i, j: cr(i, j) if i in (0, 1) else fur(i, j)), n=10, ex=.58, seed=5 + s, top="fe")
            y = P_[0][1]
            for e in (-7.8, 7.8): pk._limb0(l, [(s * 22 + e, y + 14, 9, 7.6, 9), (s * 22 + e * 1.05, y - 5, 9, 8, 9), (s * 22 + e, y - 20, 6, 6.8, 6)], M["hu" if e < 0 else "hu_l"], .22, (0, 0, 1))
            if vv == "B" and s > 0: _tier._blu(l, (s * 35, P_[3][1] + 8, 42), (s, .15, .1), 11, "weiss", 1)
            for z_, k_ in ((34, -1), (36, 1)): pk.laub(l, [((s * 33, P_[2][1] + k_ * 6, z_), (s, 0, .1), (0, k_, .4))], (11, 13), (8, 10), z_)
        for vv, yy, z in (("F", 4, 60), ("F", 2, 35), ("B", 2, 35), ("B", 0, 60)):
            y1 = next(p for p in FLB[vv, s] if p[0] > z - 4)[1] + yy; l = pk.P[f"Leg{vv}{LR(s)}"]; _blatt(l, [((s * 33, y1 - 3, z), (.25 * s, -1, 0), (s, 0, .55)), ((s * 33, y1 + 4, z - 4), (.3 * s, -1, 0), (s, .2, -.5))], (13, 15), (9, 11), z)
        for y, z, w in ((26, 127, 13), (39, 132, 12), (52, 122, 9), (12, 131, 9)): pk.fleck(q, v, y, z, w, w * .75, "fleck", 3)
        ranke(q, [((s * 10, -26, 160), (s * .5, .6, .4)), ((s * 25, -38, 148), (s, 0, .5)), ((s * 34, -28, 132), (s, 0, .3)), ((s * 36, -8, 114), (s, 0, .1)), ((s * 37, -12, 92), (s, 0, 0))], (), 2, (13, 17), (10, 13), 9, 7)
        ranke(q, [((s * 20, -8, 138), (s * .4, 0, 1)), ((s * 14, 14, 139), (s * .3, 0, 1)), ((s * 14, 40, 139), (s * .3, 0, 1)), ((s * 22, 60, 130), (s * .6, .6, .6)), ((s * 25, 68, 108), (s * .7, .8, 0))], ((.42, "pink", 7),), 4, (11, 14), (9, 11), 10, 5)
        for p, n, r, k in (((s * 33, -40, 147), (s, -.75, .1), 18, "pink"), ((s * 39, -12, 131), (s, -.25, .1), 15, "pink"), ((s * 26, -14, 149), (s, .1, .5), 11, "pink"), ((s * 38, 44, 112), (s, .1, .1), 13, "weiss"), ((s * 26, 66, 126), (s * .9, .6, .2), 11, "pink")): blume(q, p, n, r, k, r, 2)
    t, _ = part("Tail", (0, 60, 122), "Body")
    for x, z, y1, z1, w, c in ((0, 128, 74, 165, 22, ("fe", "fe_l")), (-12, 124, 76, 154, 18, ("fe_d", "fe")), (12, 124, 76, 154, 18, ("fe_d", "fe")), (0, 120, 88, 152, 18, ("cr", "cr_l")), (-6, 116, 91, 140, 14, ("cr_d", "cr_l")), (6, 116, 91, 140, 14, ("cr_d", "cr_l")), (0, 110, 90, 126, 18, ("cr", "cr_l")), (-5, 108, 86, 106, 12, ("cr_d", "cr")), (5, 108, 86, 106, 12, ("cr_d", "cr"))): pk.feder(t, (x, 60, z), (x * 1.5, y1, z1), (0, 1, .5), w, c, 9, .35)
HT = pk.dicht(((-94, 172, 208, 22), (-86, 164, 212, 27), (-68, 163, 213, 28.5), (-50, 164, 212, 28), (-38, 170, 204, 22)), 13)
OHR = ((24, 205), (34, 218), (61, 220), (58, 206), (50, 196), (36, 191), (25, 193)); OHRI = ((32, 205), (38, 213), (54, 215), (52, 206), (46, 199), (36, 196), (31, 198))
def _head():
    q, d = part("Head", (0, -58, 164), "Body"); pk.ybody(q, HT, fur, n=16, ex=.42, front="fe", back="fe_d")
    pk.quader(q, -11, -.3, -93, -60, 206, 217, "fe_l"); pk.quader(q, .3, 11, -93, -60, 206, 217, "fe_l"); pk.quader(q, -9, 9, -98, -88, 186, 211, "fe_l", n=(0, -1, .1))                  # helles Stirnband
    for s in (1, -1): pk.quader(q, s * 12, s * 27, -90, -62, 206, 213, "fe", n=(0, -1, 0))
    with grp(q):
        pk._limb0(q, [(0, -82, 171, 23, 9), (0, -98, 171, 19, 9.5), (0, -115, 170, 13.5, 8)], M["cr"], .28, (0, 0, 1)); pk._limb0(q, [(0, -84, 180, 15, 7), (0, -100, 180, 12, 6), (0, -114, 178, 9, 4)], M["cr_l"], .28, (0, 0, 1))
        pk._pillow0(q, (0, -117, 181.5), (9, 6, 5), M["nase"], ch=.35); pk._pillow0(q, (0, -119.5, 175.5), (3.6, 3, 3), M["nase"], ch=.3)
        for s in (1, -1): pk._limb0(q, [(0, -123.5, 171, 1.1), (s * 5, -122.5, 168.5, 1.1), (s * 11, -117, 169, 1.1), (s * 16.5, -106, 171, 1.1), (s * 20.8, -95, 174, 1.1)], M["mund"], .2)
    for s in (1, -1):
        klarauge(q, s, 20.5, 191, 8.2, 10.2, .6, y=-97)
        e, _ = part(f"Ear{LR(s)}", (s * 25, -52, 204), "Head"); yo = lambda x, z: -52 + (abs(x) - 25) * .75
        with grp(e): platte(e, [(s * a, b) for a, b in OHR], yo, 4.5, "fe"); platte(e, [(s * a, b) for a, b in OHRI], yo, 1.6, "ohr_", .9, -4.6); platte(e, [(s * (44 + (a - 44) * .6), 206 + (b - 206) * .6) for a, b in OHRI], yo, 1.4, "ohr_h", .85, -6)
        g, _ = part(f"Antler{LR(s)}", (s * 10, -60, 214), "Head"); K = ("wood", "wood_l", "wood_d"); P = lambda *t: [(s * x, y, z, r) for x, y, z, r in t]
        G = GEW[s]
        for k, p in enumerate(G["ast"]): pk.ast(g, P(*p), K, 3 + k)
        for x, y, z in G["gold"]: pk._pillow0(g, (s * x, y, z), (5.4, 5.4, 6.5), M["spi"], (0, 0, 1), (0, 1, 0), ch=.2)
        for x, y, z, r, k in G["blume"]:
            for nn, dy, f in (((s * .35, -1, .1), -7, 1.1), ((s, .05, .1), 0, 1.0), ((s * .3, 1, .1), 7, .95)):
                if r < 9 and nn[1] == 1 or y < -78 and nn[1] != .05: continue
                n = V(nn).normalized(); _tier._blu(g, tuple(V((s * x, y + (4 if nn[0] == s else 0), z)) + n * (7 if nn[0] == s else 6)), tuple(n), r * f, k, x + dy)
            if r > 12:
                for a in (75, 285): w = math.radians(a - 60); pk.laub(g, [((s * (x + 3), y + 5 + math.cos(w) * r * .8, z + math.sin(w) * r * .8), (s, 0, .1), (0, math.cos(w), math.sin(w)))], (r * .9, r), (r * .75, r * .85), a)
        for x, y, z, a in G["blatt"]: w = math.radians(a); pk.laub(g, [((s * (x - math.cos(w) * 6), y, z - math.sin(w) * 6), (s * .45, -1, .1), (s * math.cos(w), .1, math.sin(w)))], (13, 15), (10, 12), x + z)
# Geweih links/rechts nach Blatt (nicht spiegelgleich): (x, y, z, r); blatt = Mitte + Richtung (Grad, 0 = aussen, 90 = oben)
GEW = {1: dict(ast=(((10, -62, 210, 7.6), (18, -57, 227, 7.4), (33, -51, 237, 7), (50, -40, 243, 6.6), (64, -20, 253, 6.2), (71, -6, 268, 5.8), (72, -1, 288, 5.4)), ((22, -56, 233, 5.6), (28, -68, 247, 5.4), (27, -74, 257, 5), (20, -75, 263, 5), (19, -73, 271, 4.8)),
                    ((47, -44, 242, 5.8), (53, -34, 260, 5.8), (50, -37, 271, 5.2), (43, -34, 277, 5), (43, -34, 283, 4.6)), ((44, -34, 276, 4.8), (37, -41, 283, 4.6), (35, -43, 290, 4.6)), ((62, -22, 250, 4.6), (74, -16, 240, 4))),
             gold=((19, -73, 274), (43, -29, 286), (34, -38, 293)), blume=((67, -6, 299, 11, "weiss"), (77, 1, 297, 12.5, "pink"), (85, -4, 266, 15, "pink"), (83, -12, 237, 13, "pink"), (30, -87, 252, 11, "pink")),
             blatt=((55, -2, 304, 140), (54, -4, 293, 190), (61, -4, 284, 240), (81, -2, 284, 300), (97, -2, 276, 30), (71, -6, 262, 180), (75, -8, 276, 120), (93, -8, 252, 300), (57, -16, 234, 200), (66, -16, 239, 170), (75, -12, 222, 270))),
       -1: dict(ast=(((10, -62, 210, 7.6), (20, -57, 230, 7.4), (35, -51, 241, 7), (52, -38, 248, 6.6), (60, -18, 258, 6.2), (62, -4, 275, 5.8), (61, 0, 290, 5.4)), ((17, -58, 233, 5.6), (20, -70, 246, 5.4), (13, -75, 255, 5), (12, -72, 261, 4.8)),
                     ((44, -39, 245, 5.8), (44, -27, 261, 5.6), (36, -32, 268, 5.2), (31, -39, 277, 5), (21, -38, 284, 4.8), (20, -39, 291, 4.6)), ((32, -39, 277, 4.6), (34, -29, 284, 4.4)), ((55, -26, 248, 4.6), (62, -18, 238, 4))),
             gold=((12, -72, 264), (20, -39, 293), (34, -23, 287), (45, 14, 301)), blume=((57, -2, 294, 15, "pink"), (75, -6, 259, 15, "pink"), (64, -14, 233, 11.5, "weiss"), (27, -42, 277, 8.5, "pink"), (26, -82, 252, 11, "pink")),
             blatt=((71, -2, 281, 330), (50, -2, 281, 200), (44, 5, 294, 160), (89, -4, 272, 60), (96, -6, 260, 0), (62, -6, 268, 110), (66, -8, 246, 250), (85, -12, 233, 0), (72, -12, 220, 280), (50, -16, 234, 190), (58, -12, 222, 250), (27, -44, 265, 270)))}
STEPS = [("body", _body), ("head", _head)]
pk.main("Bluetenhirsch", "bluetenhirsch", 0, COL, FUR, STEPS, HERE, side_az=78, light=1.15, passform=dict(runden=2, far=16, keep=[("Head", .5), ("Leg", .4), ("Ear", .3), ("Antler", 0)], grob=("Antler",)), shots=[((0, -80, 185), 10, 6, 230), ((30, 0, 120), 75, 10, 320)])
