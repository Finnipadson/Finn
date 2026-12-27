"""Stein-Skarabaeus - Bubble-Safari-Pet (Verwuestete Ruinen, gewoehnlich) nach Konzepte/ansichten-steinskarabaeus.webp. KEINE Plattform. x aus FRONT, y aus SIDE."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _ruinen import *
los()
COL = dict(FARBEN, **GOLD); COL.update(st="#5B544C", st_l="#756C62", st_d="#403A34", st_n="#2C2723", sa="#A8936B", sa_l="#C2AC82", sa_d="#83704E", br="#66502E", br_l="#7C623A", br_d="#4A3820", tk="#1EBFBA", tk_l="#58E8E0", tk_d="#12918E", tk_h="#9CFFF4")
FUR = ("st", "st_l", "st_d", "st_n", "br"); AZ = 90; st = pk.ton(("st", 5), ("st_l", 2), ("st_d", 3)); br = pk.ton(("br", 5), ("br_l", 3), ("br_d", 1)); ST = ("st", "st_l", "st_d"); TK = ("tk_h", "tk_l", "tk", "tk_d")
KU = ((102, -72, 126, 88), (116, -76, 129, 90), (134, -68, 119, 87), (150, -58, 107, 77), (163, -46, 95, 63), (174, -27, 81, 46), (183, -8, 64, 26))
RA = [(0, -78, 101), (30, -75, 101), (54, -62, 102), (74, -40, 105), (88, -8, 109), (93, 26, 113), (89, 64, 113), (76, 96, 109), (46, 121, 103), (0, 131, 100)]
def _body():
    leuchten3(); q, d = part("Body", (0, 25, 90)); pk.zbody(q, ((36, -4, 58, 24), (46, -26, 76, 44), (62, -46, 92, 58)), pk.ton(("sa", 5), ("sa_l", 3), ("sa_d", 2)), n=16, ex=.9, bottom="sa_d")
    pk.zbody(q, ((60, -60, 108, 60), (82, -70, 118, 72), (106, -68, 122, 84)), st, n=16, ex=.92); R = pk.zbody(q, KU, br, n=18, ex=.94, top="br_d"); H = Haut(q, R, 1.0)
    for x, z, w, h in ((0, 90, 20, 11), (-34, 88, 14, 10), (34, 88, 14, 10), (0, 74, 13, 8)): platten(q, "back", [(x, z, w, h, "st_l" if x else "st")], 9)
    kissen(q, (0, 118, 84), (15, 10, 12), "st", (0, 1, -.1))
    P_ = RA + [(-x, y, z) for x, y, z in RA[-2:0:-1]]; n = len(P_)                    # goldener Panzerrand aus Bloecken
    for i in range(n):
        a, b = V(P_[i]), V(P_[(i + 1) % n]); m = (a + b) / 2; o = V((m.x / 92, (m.y - 27) / 103, 0)).normalized(); S = lambda p, r, z: p3(*(p + o * r + V((0, 0, z)))); a, b = a.lerp(b, .02), b.lerp(a, .02); L = ("go", "go_l")[i % 2]
        with grp(q): schal(q, [[S(p, -16, 11), S(p, -2, 9), S(p, 5, 4), S(p, 6, -6), S(p, -1, -11), S(p, -16, -11)] for p in (a, b)], lambda _, j: ("go_l", "go_l", L, "go", "go_d", "go_d")[j])
    for i in (3, 4, 5, 6, 7, 8):
        for s in (1, -1): x, y, z = RA[i]; o = V((x / 92, (y - 27) / 103, .15)).normalized(); kissen(q, (s * (x + o.x * 1.5), y + o.y * 1.5, z + 2), (7, 9, 14), "go_l", (s * o.x, o.y, o.z), (0, 0, 1), .18, .84)
    def dom(X, Y):                                                                  # Punkt auf der Kuppel aus normierten Draufsicht-Koordinaten
        r = min(.995, math.hypot(X, Y)); PR = [(r_[3] / 90, r_[0]) for r_ in reversed(KU) if r_[0] >= 116]; z = PR[0][1]
        for a, b in zip(PR, PR[1:]):
            if a[0] <= r <= b[0]: z = a[1] + (b[1] - a[1]) * (r - a[0]) / (b[0] - a[0])
        if r > PR[-1][0]: z = PR[-1][1]
        if r < PR[0][0]: z = 184
        return V((X * 90, 26 + Y * 101, z)), V((X / 90, Y / 101, max(0, z - 104) / 80 ** 2)).normalized()
    for s in (1, -1):                                                              # 4 Edelsteine je Seite, facettiert, folgen der Kuppel bis nach vorn und hinten
        for k, (o0, o1, w0, w1) in enumerate(((-52, -30, 13, 50), (-23, 9, 57, 88), (17, 48, 93, 124), (56, 80, 131, 167))):
            Q = [(.0, .06), (.5, .0), (1, .06), (1, .5), (.98, .86), (.8, .97), (.2, .97), (.02, .86), (0, .5)]
            def P(v, f):
                a = math.radians(w0 + (w1 - w0) * v); U = V((17 / 90, (o0 + (o1 - o0) * v - 26) / 101, 0)); B = V((math.sin(a), -math.cos(a), 0)) * .985; g = max(0, min(1, math.sin(f * math.pi / 2))) ** .9; c = U.lerp(B, g); return dom(c.x, c.y) if f < .8 else (lambda r: (V((r[0].x, r[0].y, r[0].z - (f - .8) * 34)), r[1]))(dom(c.x, c.y))
            def T(f, e): return [(lambda r: p3(s * (r[0].x + r[1].x * e), r[0].y + r[1].y * e, r[0].z + r[1].z * e))(P(.5 + (v - .5) * f, .5 + (g - .5) * f)) for v, g in Q]
            with grp(q): schal(q, [T(1.03, -8), T(1.0, 4), T(.72, 9.5), T(.34, 10.5)], lambda i, j, k=k: "tk_d" if i == 0 else TK[(j * 3 + i * 2 + k) % 4] if i < 3 else "tk_l")
    M_ = [(0, y, H("top", 0, y)[0].z) for y in (-74, -66, -54, -40, -24, -6)] + [(0, y, H("top", 0, y)[0].z) for y in (56, 72, 88, 102, 113, 124)]
    for A in (M_[:6], M_[6:]):                                                      # Mittelnaht: Goldschienen mit Leuchtstreifen
        platte_y(q, [(y, 13, z - 3) for x, y, z in A], "br_d", .9, 6); platte_y(q, [(y, 7, z - 1) for x, y, z in A], "go", .8, 7); platte_y(q, [(y, 3, z + 3) for x, y, z in A], "gl_l", .9, 4.4)
    kissen(q, (0, 24, 187), (24, 24, 6), "st_d", (0, 0, 1), (0, 1, 0), .24, .9) if False else pk._pillow0(q, (0, 24, 182), (22, 50, 5), M["br_d"], (0, 0, 1), (0, 1, 0), .24, .88); pk._pillow0(q, (0, 24, 186), (25, 31, 9), M["st_d"], (0, 0, 1), (0, 1, 0), .24, .88)
    pk._pillow0(q, (0, 24, 194), (15, 25, 9), M["st"], (0, 1, 0), (0, 0, 1), .2, .9); kissen(q, (0, 20, 202), (12, 1.8, 17), "st_l", (0, 0, 1), (0, 1, 0), .14, .9); kissen(q, (0, 56, 184), (9, 8, 6), "go_l", (0, 1, .5), (0, 0, 1))
def _fuss3(q, x, y, d, h=27, w=9.6, L=27):
    """Steinfuss: Fersenblock + 3 klobige Zehen in Richtung d."""
    f = V((d[0], d[1], 0)).normalized(); sd = V((-f.y, f.x, 0)); C = V((x, y, 0)); pk._limb0(q, [(*(C - f * 3), 0, 0)[:3] + (22, 20), (*(C - f * 3 + V((0, 0, h * .7))), 22, 20), (*(C - f * 4 + V((0, 0, h * 1.05))), 18, 17)], M["st_d"], .24, tuple(f))
    for t in (-1, 0, 1): zehe(q, tuple(C + sd * (t * w * 1.9) + f * 2), tuple(f + sd * (t * .1)), w, L - abs(t) * 3, h * (1 - abs(t) * .04), ("st_l", "st", "st_l")[t + 1], "st_d")
def _legs():
    for s in (1, -1):
        for nm, A, fx, fy, dr in (("F", ((58, -20, 92, 20, 22), (70, -36, 78, 21, 23), (79, -48, 54, 20, 22), (83, -54, 24, 19, 20)), 84, -56, (.5, -.87)), ("M", ((66, 36, 94, 20, 24), (86, 40, 80, 20, 24), (98, 44, 54, 19, 21), (103, 47, 24, 18, 20)), 104, 48, (1, 0)), ("B", ((58, 82, 92, 20, 23), (70, 98, 78, 21, 23), (78, 108, 54, 20, 21), (82, 112, 24, 19, 20)), 84, 113, (.5, .87))):
            q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 8), "Body"); B = blockbein(q, A[:3], s, ("st", "st_l"), "st_l", "st"); beinkette(q, [B[2], (s * A[3][0], *A[3][1:])], ("st_d",))
            muffe(q, B[2], (s * A[3][0], *A[3][1:]), .06, .56, 6.5, GOK, up=(s * dr[0], dr[1], 0)); _fuss3(q, s * fx, fy, (s * dr[0], dr[1]))
HT = pk.dicht(((-129, 62, 90, 17), (-122, 52, 100, 30), (-106, 44, 112, 42), (-86, 41, 120, 50), (-62, 46, 122, 50)), 16)
def _head():
    q, d = part("Head", (0, -66, 84), "Body"); pk.ybody(q, HT, st, n=16, ex=.74, front="st_d", back="st_d")
    N = V((0, -.68, .73)); U = V((0, .73, .68)); C = V((0, -112, 104)); F = lambda a, b, e: C + V((a, 0, 0)) + U * b + N * e
    for s in (1, -1):
        kissen(q, (s * 30, -100, 109), (12, 7, 11), "st_l", (s * .45, -.6, .7), (0, .7, .7)); kissen(q, (s * 43, -84, 100), (12, 7, 11), "st", (s * .8, -.35, .5), (0, .3, 1)); kissen(q, (s * 32, -84, 115), (12, 6, 9), "st", (s * .5, -.35, 1), (0, 1, 0))
        kissen(q, (s * 45, -92, 62), (10, 6, 13), "st_l", (s, -.45, -.1)); kissen(q, (s * 46, -72, 72), (12, 6, 14), "st", (s, -.1, 0)); kissen(q, (s * 30, -113, 50), (11, 6, 9), "st", (s * .55, -.8, -.2))
        with grp(q): zornauge(q, s, (s * 26, -120, 70), (s * .62, -1, .12), 14, 11, (.5, .4), None, ("rimm", "gl", "gl_l"), 1.2, 4, "gl_l")
        balken(q, (s * 7, -133, 68), (s * 42, -103, 97), (s * .42, -.82, .5), 15, 10, "go", 17); balken(q, (s * 9, -135, 71), (s * 40, -107, 97), (s * .42, -.82, .5), 8, 11, "go_l", 9)
        z, _ = part(f"Zange{LR(s)}", (s * 24, -116, 54), "Head"); horn(z, [(s * 22, -112, 60, 6), (s * 26, -120, 53, 9), (s * 27, -127, 42, 8.6), (s * 22, -128, 32, 6), (s * 13, -126, 25, 1.4)], (("go_l", "go"), ("go_l", "go"), ("go", "go_d"), ("go", "go_d")), 7)
    kissen(q, (0, -131, 75), (9, 6, 13), "st_l", (0, -1, .1)); kissen(q, (0, -124, 53), (15, 6, 7), "st_l", (0, -1, -.1)); kissen(q, (0, -116, 40), (16, 7, 7), "st", (0, -1, -.4))
    O = [(-10, -23), (10, -23), (22, -10), (22, 12), (12, 21), (-12, 21), (-22, 12), (-22, -10)]; tafel(q, O, F, -7, 8, "go", .84); tafel(q, [(a * .7, b * .7 + 1) for a, b in O], F, 6, 9.4, "go_l", .95)
    eckband(q, [F(a, b, 9) for a, b in ((8, 11), (-8, 11), (-8, -7), (7, -7), (7, 2), (0, 2))], N, 3.6, 2.6, ("go_d", "go_d", "go_n"))
STEPS = [("body", _body), ("legs", _legs), ("head", _head)]
haupt("Steinskarabaeus", "steinskarabaeus", COL, FUR, STEPS, HERE, AZ, [("Head", .7), ("Zange", .6), ("Leg", .6)], [((0, -130, 78), 0, 5, 150), ((0, -110, 78), 70, 5, 200), ((0, 20, 150), 0, 89, 260), ((84, -50, 40), 30, 10, 130)], TL, runden=4)
