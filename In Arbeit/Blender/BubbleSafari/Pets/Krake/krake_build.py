"""Krake - Bubble-Safari-Pet (Tiefsee, Mythisch, Boss) nach Konzepte/ansichten-krake.webp. KEINE Plattform. 8 Arme: 2 vorne/seitlich + 2 hinten am Boden (wie im Schritt versetzt, SIDE), 4 erhobene hinten."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _tiefsee import *
start(); pk.fein(outline=.009, dichte=26)
COL = dict(FARBEN, **LICHT); COL.update(bl="#2A44D0", bl_l="#4464F0", bl_d="#1C2E9C", na="#262A78", na_l="#363C9A", na_d="#181A50", la="#8F86DC", la_l="#B4ACF2", la_d="#6A62B4", ck="#2CC4E4", ck_l="#8CF2FC", ck_d="#1684B4", iris="#FF9A12", iris_l="#FFD03A")
FUR = ("bl", "bl_l", "bl_d", "na", "na_l", "na_d", "la", "la_l"); AZ = 90; bl = pk.ton(("bl", 5), ("bl_l", 3), ("bl_d", 1)); OGL = dict(TL, iris=.9, iris_l=1.3)
T = ((112, -52, 2, 34), (126, -68, 8, 38), (140, -84, 14, 42), (156, -96, 22, 47), (172, -97, 34, 53), (186, -95, 50, 59), (200, -90, 68, 62), (214, -79, 77, 62), (228, -59, 76, 55), (239, -38, 62, 42), (247, -15, 40, 26), (252, 0, 22, 13))
def _body():
    leuchten3(); gluehen(("iris", "iris_l")); q, _ = part("Body", (0, -28, 122)); pk.zbody(q, ((84, -48, -2, 22), (100, -66, 14, 38), (118, -72, 18, 44)), bl, n=14, ex=.9, bottom="la")
    n = 16                                                                       # Kragen mit Zacken und 8 Kristallen
    for i in range(n):
        A = [2 * math.pi * (i + e) / n for e in (.01, .5, .99)]; P = lambda a, r, z, h: p3(math.sin(a) * 52 * r, -28 - math.cos(a) * 54 * r, 129 - math.cos(a) * 9 + z * (1 + .55 * abs(math.cos(a * n / 4)) ** 3))
        with grp(q): schal(q, [[P(a, .7, 11, 0), P(a, 1.0, 10, 0), P(a, 1.1, 0, 0), P(a, 1.0, -11, 0), P(a, .7, -12, 0)] for a in A], lambda _, j, i=i: ("na_l", "na_l", "na", "na_d", "na_d")[j])
    for i in range(8):
        a = 2 * math.pi * i / 8; o = V((math.sin(a), -math.cos(a), 0)); p = V((math.sin(a) * 56, -28 - math.cos(a) * 58, 130 - math.cos(a) * 9)); kri(q, p - o * 4, o + V((0, 0, .28)), 17, 10, ("ck_l", "ck", "ck_d", "ck")); kristall(q, tuple(p - V((0, 0, 6))), tuple(p + o * 5 + V((0, 0, 18))), 8, 6, ref=tuple(o.cross(V((0, 0, 1)))))
def _head():
    q, _ = part("Head", (0, -28, 140), "Body"); pk.zbody(q, T, bl, n=18, ex=.94, top="na"); S_ = lambda z, a, e=0: pk.zsurf(T, z, a, e, .94)
    def reihe(a, Z_): 
        L = []
        for z in Z_: p, n = S_(z, a); L.append((*p, n[0], n[1], .25 + max(0, (z - 190) / 40)))
        return L
    V1 = reihe(270, (150, 166, 182, 198, 214, 228, 239, 247)); H1 = [(0, 20, 252, 0, .2, 1)] + reihe(90, (247, 239, 228, 214, 200, 186, 172, 156, 142))
    first(q, V1 + [(0, 0, 254, 0, -.2, 1)], lambda t: 9 + 12 * min(1, t * 1.3), 8, ("na_l", "na", "na_d")); first(q, [(0, 0, 254, 0, .1, 1)] + H1, lambda t: 21 - 11 * t, 8, ("na_l", "na", "na_d"))
    for s in (1, -1):                                                             # Laengswuelste am Mantel
        for da, w in ((26, 9), (50, 9), (78, 8)):
            for base, sg_ in ((270, 1), (90, -1)):
                L = [(*S_(z, base + s * sg_ * da)[0], *S_(z, base + s * sg_ * da)[1][:2], .2) for z in ((200, 214, 228, 239) if base == 270 else (164, 182, 200, 214, 228, 239))]; first(q, L, lambda t, w=w: w * (1.45 - .5 * t), 5, ("bl_l", "bl", "bl_d"), .05, (S_(214, base + s * sg_ * da)[1][1], -S_(214, base + s * sg_ * da)[1][0], 0))
        for x, w, z0, z1 in ((14, 8, 128, 166), (29, 8, 130, 160)): p0, n0 = S_(z1, 270 + s * x * 1.35); p1, _n = S_(z0, 270 + s * x * 1.5); balken(q, tuple(p0), tuple(p1), (n0[0], n0[1], 0), w * 2.05, 7, "bl_l" if x < 20 else "bl", w * 1.4)
        n_ = V((s * .62, -1, .02)); zornauge(q, s, (s * 33, -88, 177), tuple(n_), 15, 13, (.32, .52), (-.12, -.05, .13, .7), ("rimm", "iris", "eye"), 1.3, 5, "iris_l")
        f(q, (s * 6, -101, 176), (s * 50, -56, 219), 17, 10, (("na", "na_d"), ("na_l", "na"), ("na_l", "na"), ("na", "na_d")), (s * .4, .1, 1), waist=.55, voll=.9); balken(q, (s * 9, -103, 180), (s * 44, -80, 200), (s * .5, -.9, .3), 13, 11, "bl_l", 15)
    balken(q, (0, -98, 166), (0, -84, 130), (0, -1, 0), 13, 8, "bl_l", 10)
    c, _ = part("Krone", (0, 10, 245), "Head")
    for a, b, w, sy in (((0, -4, 246), (0, 3, 301), 15, 0), ((0, -40, 234), (0, -36, 277), 11, 0), ((30, 20, 240), (34, 28, 285), 12.5, 1), ((47, 40, 228), (53, 52, 269), 11.5, 1), ((55, 58, 214), (60, 76, 243), 9, 1)):
        for s in (1, -1) if sy else (1,): kristall(c, (s * a[0], a[1], a[2] - 8), (s * b[0], b[1], b[2]), w, w * 1.15, waist=.42, voll=.84)
def arm(name, K_, c, band, r=(18, 17, 17, 17.5, 16.5, 14, 11, 8, 5.5), s=1, ab=6):
    P_ = catmull([(s * x, y, z, r[i], r[i]) for i, (x, y, z) in enumerate(K_)], 4); c = (s * c[0], *c[1:]); q, _ = part(name, P_[2][:3], "Body")
    key = lambda i, w, j: ("la", "la_l")[i % 2] if w < 35 else ("bl_d", "bl")[i % 2] if w < 75 else ("bl", "bl_l")[i % 2]
    F = schlauch(q, P_, c, key, n=12, stufe=2, wulst=.05, ende=.45); naepfe(q, P_, F, ab, len(P_) - 3, .4, schritt=3); i = band; stulpe(q, P_, F, i, 10, 6, lambda a, j: ("na_d", "na_l", "na", "na_l", "na_d")[a])
    p, t, d, sd = F[i]; o = (-d + V((0, 0, .55))).normalized(); a = p + o * (P_[i][3] + 3); kristall(q, tuple(a), tuple(a + V((0, 0, 21)) + o * 5), 8, 7, ref=tuple(sd), waist=.4)
def _arme():
    arm("ArmA", ((14, -52, 112), (27, -62, 90), (36, -68, 66), (46, -64, 40), (43, -50, 21), (31, -36, 13), (18, -25, 17), (13, -22, 29), (20, -30, 36)), (27, -44, 36), 8)
    arm("ArmB", ((-42, -62, 112), (-62, -84, 98), (-84, -104, 80), (-108, -112, 61), (-114, -110, 42), (-105, -102, 27), (-89, -92, 23), (-79, -84, 32), (-86, -88, 42)), (-92, -96, 40), 8)
    arm("ArmC", ((40, -8, 112), (62, 8, 96), (84, 22, 78), (108, 32, 58), (114, 36, 38), (104, 28, 23), (88, 14, 19), (78, 6, 29), (85, 12, 39)), (92, 18, 38), 8)
    arm("ArmD", ((-16, 6, 110), (-28, 40, 98), (-36, 70, 82), (-47, 92, 60), (-46, 98, 36), (-36, 90, 17), (-22, 76, 14), (-15, 67, 25), (-22, 74, 35)), (-30, 80, 38), 8)
    for s in (1, -1):
        arm(f"ArmE{LR(s)}", ((34, 8, 120), (52, 32, 112), (66, 50, 122), (72, 56, 142), (76, 62, 161), (90, 76, 172), (104, 88, 165), (106, 92, 152), (98, 87, 149)), (92, 82, 150), 13, (15, 15, 15, 15, 14.5, 13, 10.5, 7.5, 5), s)
        arm(f"ArmF{LR(s)}", ((38, 14, 106), (64, 52, 92), (78, 84, 86), (90, 108, 92), (100, 116, 110), (112, 106, 122), (122, 92, 113), (120, 87, 99), (111, 91, 95)), (108, 95, 103), 6, (16, 16, 16, 15.5, 14.5, 13, 10.5, 7.5, 5), s)
STEPS = [("body", _body), ("head", _head), ("arme", _arme)]
haupt("Krake", "krake", COL, FUR, STEPS, HERE, AZ, [("Head", .7), ("Krone", .8)], [((0, -100, 180), 0, 5, 260), ((0, -60, 190), 70, 5, 300), ((40, -40, 50), 30, 15, 260), ((0, 60, 130), 150, 20, 420)], OGL, runden=6, sym=False)
