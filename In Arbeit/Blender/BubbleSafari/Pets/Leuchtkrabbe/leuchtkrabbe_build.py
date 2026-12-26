"""Leucht-Krabbe - Bubble-Safari-Pet (Tiefsee, Gewoehnlich) nach Konzepte/ansichten-leuchtkrabbe.webp. KEINE Plattform. 3 Laufbeine je Seite; rechtes Mittelbein im Schritt weiter vorn (SIDE)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _tiefsee import *
start(); pk.fein(outline=.009, dichte=24)
COL = dict(FARBEN, **LICHT); COL.update(te="#176C74", te_l="#26898C", te_d="#0F525C", na="#26356A", na_l="#344885", na_d="#1A2450", ko="#E94F58", ko_l="#FF7F80", ko_d="#B52F45", sa="#D9BC8C", sa_l="#EDD6AC", sa_d="#A98A60", fu="#22A8A6", fu_l="#46CCC4", fu_d="#168088")
FUR = ("te", "te_l", "te_d", "na", "na_l", "na_d", "sa"); AZ = 90; te = pk.ton(("te", 5), ("te_l", 3), ("te_d", 1)); K3 = ("ko_l", "ko", "ko_d")
CY = 32; RX, RY = 100, 92
zr = lambda a: 105 - 9 * abs(math.sin(a)) ** 3
def _body():
    leuchten3(); q, d = part("Body", (0, 25, 80)); pk.zbody(q, ((40, -34, 90, 30), (54, -46, 102, 44), (72, -46, 106, 56), (88, -36, 104, 66)), pk.ton(("sa", 5), ("sa_l", 3), ("sa_d", 1)), n=16, ex=.85, bottom="sa_d")
    T = ((108, -50, 112, 84), (117, -50, 110, 82), (132, -48, 102, 74), (147, -34, 82, 57), (158, -18, 60, 38), (165, -2, 42, 20)); R = pk.zbody(q, T, te, n=18, ex=.96, top="te_l"); H = Haut(q, R, 1.03)
    n = 16                                                                       # Randwulst aus dicken Bloecken
    for i in range(n):
        A = [2 * math.pi * (i + e) / n for e in (.02, .5, .98)]; P = lambda a, r, z: p3(math.cos(a) * RX * r, CY + math.sin(a) * RY * r, zr(a) + z)
        schal_haut(q, [[P(a, .74, 17), P(a, .93, 15), P(a, 1.02, 2), P(a, .95, -15), P(a, .74, -17)] for a in A], lambda _, j, i=i: ("na_l", "na_l", "na", "na_d", "na_d")[j] if i % 2 else ("na_l", "na", "na", "na_d", "na_d")[j])
    for x, y, r in ((0, -32, 7), (24, -22, 6.6), (-24, -22, 6.6), (47, -3, 7), (-47, -3, 7)): punkt(q, H, "top", x, y, r, "gl_l", 2)
    for s in (1, -1):
        for a, b, r in (((29, 42, 152), (38, 56, 184), 15), ((56, 72, 134), (74, 92, 165), 16), ((80, 52, 118), (98, 62, 137), 13)): kegel(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), r, K3, 6, "ko")
def _legs():
    for s in (1, -1):
        for nm, P_, r in (("F", [(76, 14, 72), (92, 12, 82), (110, 6, 80), (121, -1, 58), (127, -6, 32), (126, -8, 6)], 12.5), ("M", [(58, 58, 60), (74, 61, 72), (90, 68, 70), (99, 77, 48), (103, 82, 27), (102, 84, 3)], 13), ("B", [(36, 88, 54), (46, 94, 64), (56, 104, 62), (63, 114, 44), (66, 121, 25), (65, 124, 1)], 12.5)):
            if nm == "M" and s < 0: P_ = [(x, y - o, z) for (x, y, z), o in zip(P_, (16, 22, 28, 34, 36, 36))]
            q, _ = part(f"Leg{nm}{LR(s)}", (s * P_[0][0], P_[0][1], P_[0][2]), "Body"); P_ = [(s * x, y, z) for x, y, z in P_]; up = (0, 1, 0) if nm != "B" else (1, 0, 0); m = lambda i, k: (*P_[i], r * k, r * k)
            beinkette(q, [m(0, 1.2), m(1, 1.22), m(2, 1.08), m(3, 1.0), m(4, .86)], ("na", "na_l", "na", "na_l"), up)
            with grp(q): schal(q, [[p3(*(V(P_[4]).lerp(V(P_[5]), t) + V((math.cos(a) * r * k, math.sin(a) * r * k, 0)))) for a in [2 * math.pi * (i + .5) / 6 for i in range(6)]] for t, k in ((-.12, .8), (.05, .9), (1, .5))], lambda i, j: ("fu_l", "fu", "fu_d", "fu", "fu_l", "fu_l")[j])
def finger(q, P_, keys): rohr(q, P_, keys, up=(0, 0, 1), ex=.72, n=10, fuge=.93)
def _claws():
    for s in (1, -1):
        q, _ = part(f"Zange{LR(s)}", (s * 62, -34, 62), "Body"); X = lambda P_: [(s * p[0], *p[1:]) for p in P_]
        beinkette(q, X([(52, -26, 66, 17, 19), (72, -40, 64, 19, 23), (86, -50, 58, 18, 22)]), ("na", "na_l")); beinkette(q, X([(84, -48, 58, 20, 27), (91, -58, 54, 20, 27)]), ("na_l",))
        finger(q, X([(94, -58, 40, 24, 13), (93, -72, 60, 22, 16), (82, -86, 76, 18, 16), (66, -98, 80, 15, 15), (54, -106, 74, 13.5, 14)]), (("te", "te_l"), ("te_l", "te"), ("te", "te_l"), ("te_l", "te")))
        finger(q, X([(94, -58, 44, 24, 13), (92, -70, 26, 20, 16), (80, -84, 14, 16, 16), (66, -95, 11, 13, 14), (55, -102, 12, 12, 13)]), ("te", "te_l", "te_d", "te"))
        for P_ in ([(55, -105, 75, 14.5), (46, -116, 67, 12.5), (36, -125, 55, 8.5), (25, -131, 40, 1)], [(56, -101, 12, 13), (45, -111, 12, 11), (34, -119, 16, 7), (22, -125, 23, 1)]): horn(q, X(P_), (("ko", "ko_d"), ("ko_l", "ko"), ("ko_l", "ko")), 6)
        for P_ in ([(82, -74, 52), (76, -86, 62), (66, -96, 67), (57, -104, 64)], [(82, -72, 36), (75, -84, 26), (65, -94, 22), (57, -100, 22)]): rohr(q, X([(*p, 9.5, 9) for p in P_]), ("sa_l", "sa", "sa_l"), up=(0, 0, 1), ex=.9, n=8, fuge=.96)
def _head():
    q, _ = part("Head", (0, -56, 88), "Body"); kissen(q, (0, -68, 78), (22, 13, 13), "na", (0, -1, .1), ch=.4, taper=.7); [kissen(q, (g * 21, -63, 73), (11, 11, 13), "na_d", (g * .5, -1, 0), ch=.36, taper=.74) for g in (1, -1)]; kissen(q, (0, -58, 62), (28, 11, 8), "na_d", (0, -1, -.2), ch=.3); kissen(q, (0, -52, 92), (34, 10, 14), "na_d", (0, -1, .2))
    for s in (1, -1): kissen(q, (s * 29, -58, 66), (7, 11, 12), "na", (s * .4, -1, 0))
    for s in (1, -1):
        a, _ = part(f"Fuehler{LR(s)}", (s * 24, -62, 92), "Head"); pk._limb0(a, [(s * 22, -60, 84, 9, 9), (s * 27, -70, 98, 9.5, 9.5), (s * 30, -74, 110, 12, 12)], M["na"], .3); kissen(a, (s * 30, -74, 114), (17, 12, 18), "na_d", (s * .25, -1, 0), ch=.36)
        rundauge(a, s, (s * 30.5, -87, 114), (s * .32, -1, 0), 13.6, 1.12, (-.25, .15, .46), 4); balken(a, (s * 8, -94, 121), (s * 49, -74, 142), (s * .3, -1, .3), 17, 15, "na_l", 16)
STEPS = [("body", _body), ("legs", _legs), ("claws", _claws), ("head", _head)]
haupt("Leuchtkrabbe", "leuchtkrabbe", COL, FUR, STEPS, HERE, AZ, [("Head", .7), ("Fuehler", .7), ("Zange", .6), ("Leg", .7)], [((0, -100, 90), 0, 5, 200), ((0, -90, 100), 70, 5, 260), ((80, -90, 40), 40, 10, 160), ((0, 60, 110), 150, 30, 300)], TL, runden=4)
