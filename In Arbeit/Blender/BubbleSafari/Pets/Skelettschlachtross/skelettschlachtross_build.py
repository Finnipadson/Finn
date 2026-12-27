"""Skelett-Schlachtross - Bubble-Safari-Pet (Verwuestete Ruinen, episch) nach Konzepte/ansichten-skelettschlachtross.webp. KEINE Plattform. x aus FRONT, y aus SIDE."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _ruinen import *
los()
COL = dict(FARBEN, **GOLD); COL.update(kn="#DCCDA4", kn_l="#EEE3C2", kn_d="#B5A376", kn_n="#7F6E48", br="#6B5638", br_l="#846C49", br_d="#4E3D26", br_n="#33271A", ke="#4A4A50", ke_l="#6A6A72", ke_d="#323236", gl="#4EEA88", gl_l="#A8FFC8", gl_d="#25B25E", rimm="#241C12", nase="#2B2118")
FUR = ("br", "br_l", "br_d", "kn"); AZ = 90; br = pk.ton(("br", 5), ("br_l", 3), ("br_d", 2)); kn = pk.ton(("kn", 5), ("kn_l", 3), ("kn_d", 1)); KE = ("ke_l", "ke", "ke_d"); BR = ("br", "br_l", "br_d"); G = ("go_l", "go", "go_d")
CT = pk.dicht(((108, -86, -46, 14), (118, -102, -36, 26), (134, -116, -28, 36), (152, -118, -24, 41), (170, -112, -22, 41), (186, -102, -24, 37), (200, -88, -34, 28)), 14); RT = pk.dicht(((18, 122, 168, 28), (34, 106, 188, 46), (56, 100, 196, 54), (80, 104, 190, 52), (98, 118, 176, 38), (108, 130, 164, 22)), 14)
def _body():
    leuchten3(); q, d = part("Body", (0, -5, 140)); pk.zbody(q, CT, br, n=16, ex=.8, top="br_d", bottom="br_d"); pk.ybody(q, RT, br, n=16, ex=.74, front="br_d", back="br_d")
    pk.ybody(q, ((-34, 116, 160, 18), (0, 112, 162, 21), (30, 118, 162, 18)), pk.ton(("br_n", 1)), n=10, ex=.8)
    for i in range(6):                                                              # 6 Rippen je Seite, dazwischen Leuchten
        y = -33 + i * 12.6; k = 1 - .02 * abs(i - 2) ** 2
        for s in (1, -1):
            R_ = [(s * 4, y + 7, 168, 3.6, 5), (s * 22, y + 5, 166, 3.8, 5), (s * 37 * k, y + 1, 152, 3.9, 5), (s * 40 * k, y - 2, 134, 3.9, 5), (s * 33 * k, y - 4, 116, 3.7, 5), (s * 17, y - 4, 104, 3.5, 4.6), (s * 2, y - 3, 102, 3.5, 4.4)]
            rohr(q, glatt(R_, 2), lambda i_, j: "kn_l" if j in (0, 1, 7) else "kn" if j in (2, 6) else "kn_d", (0, 1, 0), .8, 8, 1.0)
            if i < 5: kissen(q, (s * 28, y + 5, 137), (6, 3, 15), "gl", (s, 0, 0)); kissen(q, (s * 30.5, y + 5, 139), (3.4, 2, 9), "gl_l", (s, 0, 0))
    for i in range(6): y = -28 + i * 11.6; kissen(q, (0, y, 171), (13, 7, 8), ("kn_l", "kn")[i % 2], (0, 0, 1), (0, 1, 0)); [kissen(q, (s * 14, y + 2, 168), (7, 5, 7), ("kn", "kn_d")[i % 2], (s * .7, 0, 1), (0, 1, 0)) for s in (1, -1)]
    H = Haut(q); hit = lambda v, L: [(lambda r: tuple(r[0] + r[1] * 1.5))(H(v, *p)) for p in L if H(v, *p)]
    a = hit("front", [(-34, 176), (-18, 166), (0, 155), (18, 166), (34, 176)]); b = hit("front", [(-37, 146), (-20, 132), (0, 118), (20, 132), (37, 146)]); NN = lambda L: [(p[0] / 40, -1, .15) for p in L]
    eckband(q, a, NN(a), 9, 5, G); eckband(q, b, NN(b), 9, 5, G); kissen(q, (0, a[2][1] - 1, 157), (11, 6, 6), "go", (0, -1, .1)); z0 = H("front", 0, 140)[0]
    N = V((0, -1, .02)); F = lambda x, z, e: V((x, z0.y, 141 + z)) + N * e; PE = [(-14, 9), (14, 9), (16, 1), (0, -14), (-16, 1)]
    tafel(q, PE, F, -4, 4, "go_d", .96); tafel(q, [(x * .84, z * .84) for x, z in PE], F, 3, 8, "gl", .6); tafel(q, [(x * .46, z * .46) for x, z in PE], F, 7, 9.4, "gl_l", .8)
    for s in (1, -1):
        eckband(q, [(s * 35, -104, 176), (s * 42, -82, 188), (s * 40, -58, 198), (s * 30, -34, 208), (s * 12, -22, 210)], (s * .8, 0, .7), 9, 6, G); balken(q, (s * 37, -92, 182), (s * 34, -50, 200), (s, 0, .3), 16, 4, "br_l")
        # Schulterplatte und Hueftplatte: Leder mit Goldspirale
        n = V((s, -.12, .32)).normalized(); c = V((s * 50, -56, 148)); O = [(-22, -30), (-26, 14), (-12, 38), (16, 38), (26, 12), (18, -34), (0, -42)]; w_ = V((0, 1, 0)); u_ = n.cross(w_) * (-s); u_ = u_ if u_.z > 0 else -u_; FF = lambda a, b, e: c + w_ * a + u_ * b + n * e
        tafel(q, O, FF, -8, 7, "br", .9); tafel(q, [(a * .82, b * .82) for a, b in O], FF, 6, 9, "br_l", .96)
        eckband(q, [FF(a * .96, b * .96, 6) for a, b in O[3:] + O[:1]], tuple(n), 6.5, 5, G); rune(q, FF(-2, 2, 7), tuple(n), tuple(u_), 18, 19, "spirale", 5, 1, .25, "br", G, tief=3)
        n2 = V((s, .06, .22)).normalized(); c2 = V((s * 56, 64, 152)); u2 = V((0, 0, 1)); u2 = (u2 - n2 * u2.z * n2.z / 1).normalized(); w2 = V((0, 1, 0)); w2 = (w2 - n2 * w2.dot(n2)).normalized(); FG = lambda a, b, e: c2 + w2 * a + u2 * b + n2 * e; O2 = [(-36, -4), (-20, 30), (18, 36), (36, 18), (34, -36), (6, -42), (-18, -26)]
        tafel(q, O2, FG, -10, 6, "br", .92); tafel(q, [(a * .84, b * .84) for a, b in O2], FG, 5, 8, "br_l", .96); eckband(q, [FG(a * .95, b * .95, 5) for a, b in (O2[1], O2[0], O2[6], O2[5], O2[4])], tuple(n2), 7, 5, G); rune(q, FG(6, 0, 6), tuple(n2), tuple(u2), 18, 19, "spirale", 5, -1, .25, "br", G, tief=3)
        eckband(q, [(s * 48, 34, 178), (s * 36, 28, 194), (s * 14, 26, 201), (0, 26, 202)], (s * .4, -.2, 1), 9, 5, G); eckband(q, [(s * 12, 100, 180), (s * 26, 106, 164), (s * 40, 100, 150), (s * 50, 96, 132)], (s * .4, 1, .3), 8, 5, G)
def _ketten():
    for s in (1, -1):
        q, d = part(f"Kette{LR(s)}", (s * 21, -92 if s > 0 else -108, 126), "Body"); y = -88 if s > 0 else -109; goldkette(q, [(s * 21, y, 132), (s * 21, y, 64)], (.3, -1, 0), 24, 14.5, 5, KE)
def _bein(nm, s, A, hy, hx, dv, D):
    A = [(a[0], a[1] + dv * w, *a[2:]) for a, w in zip(A, D)]; q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 8), "Body"); B = [(s * a[0], *a[1:]) for a in A]; beinkette(q, B, ("kn", "kn_l", "kn", "kn_l", "kn"), spalt=.2)
    k = B[2]; kissen(q, (k[0], k[1] - k[4], k[2] + 5), (12, 5, 10), "kn_l", (0, -1, .1)); kissen(q, (k[0] + s * k[3], k[1], k[2] + 5), (12, 5, 10), "kn_l", (s, 0, 0)); kissen(q, (k[0], k[1] + k[4], k[2] + 5), (11, 4, 10), "kn", (0, 1, 0))
    muffe(q, B[2], B[3], .06, .32, 4.5, KE); muffe(q, B[4], B[5], .02, .42, 5, KE); huf(q, s, hx, hy + dv, 20, 21, 24, BR)
def _legs():
    for s in (1, -1):
        _bein("F", s, ((38, -48, 142, 17, 20), (42, -55, 110, 13.5, 14), (43, -57, 84, 13.5, 14), (43, -60, 56, 11, 11.5), (44, -62, 42, 14, 14.5), (45, -66, 20, 15, 16)), -68, 46, 0 if s > 0 else -34, (0, .5, .85, 1, 1, 1)); _bein("B", s, ((36, 62, 140, 20, 26), (41, 78, 110, 15, 17), (43, 94, 86, 14, 14.5), (43, 90, 56, 11, 12), (44, 86, 42, 14, 14.5), (45, 86, 20, 15, 16)), 86, 46, 0 if s > 0 else -68, (.05, .45, .75, 1, 1, 1))
HT = pk.dicht(((-158, 199, 220, 14), (-150, 195, 228, 17.5), (-134, 196, 234, 19), (-118, 206, 246, 26), (-100, 216, 262, 32), (-80, 222, 274, 33), (-62, 232, 272, 26)), 14); MT = pk.dicht(((-126, 236, 254, 18), (-114, 240, 270, 29), (-98, 244, 282, 36), (-78, 240, 288, 38), (-60, 236, 284, 34), (-46, 244, 272, 24)), 13)
def _head():
    q, d = part("Head", (0, -58, 186), "Body"); pk._limb0(q, [(0, -64, 176, 29, 30), (0, -72, 206, 26, 24), (0, -80, 236, 26, 22), (0, -84, 254, 25, 20)], M["br_d"], .28, (0, 1, 0))
    for i, z in enumerate((184, 200, 216, 230)):
        y = -98 + i * 1.5; kissen(q, (0, y + 2, z), (13, 5, 8.6), ("kn_l", "kn")[i % 2], (0, -1, .15))
        for s in (1, -1): kissen(q, (s * 21, y + 10, z + 2), (11, 5, 8.6), ("kn", "kn_l")[i % 2], (s * .8, -.7, .1)); kissen(q, (s * 28, y + 26, z + 5), (10, 4, 8.6), ("kn_l", "kn")[i % 2], (s, 0, .1)); kissen(q, (s * 28, y + 45, z + 6), (10, 4, 9), "br", (s, .2, .1))
    pk.ybody(q, HT, kn, n=14, ex=.72, front="kn_l", back="kn_d"); pk.ybody(q, MT, br, n=14, ex=.76, front="br_l", back="br_d"); platte_y(q, [(-116, 7, 268), (-98, 9, 282), (-74, 9, 288), (-52, 8, 280)], "br_l", .8, 5); platte_y(q, [(-112, 6.5, 274), (-98, 7.5, 286), (-80, 7.5, 291)], "go", .8, 6)
    for s in (1, -1):
        kissen(q, (s * 6, -160, 214), (2.6, 1.8, 6), "nase", (s * .2, -1, .25), (s * .25, 0, 1)); kissen(q, (s * 23, -122, 218), (13, 4, 9), "kn_l", (s, -.4, 0)); kissen(q, (s * 27, -104, 228), (11, 4, 9), "kn", (s, -.3, 0))
        mandel(q, s, 22, -122, 238, 12, 7.5, .5, (.8, -1, .1), ("rimm", "gl", "gl_l"), 1.35, .5)
        eckband(q, [(0, -131, 236), (s * 20, -124, 247), (s * 39, -104, 263)], (s * .35, -1, .5), 10, 7, G); eckband(q, [(s * 39, -104, 262), (s * 40, -94, 266)], (s, -.2, .4), 10, 6, G)
        FW = lambda a, b, e, s=s: V((s * 36, 0, 0)) + V((s * e, a, b)); W_ = [(-92, 262), (-60, 262), (-56, 232), (-68, 208), (-82, 214), (-86, 240)]; tafel(q, W_, FW, -6, 6, "br", .92); eckband(q, [FW(a, b, 5) for a, b in ((-87, 240), (-81, 216), (-68, 211))], (s, 0, 0), 7, 4, G)
        e, _ = part(f"Ear{LR(s)}", (s * 22, -90, 276), "Head"); spitzohr(e, (s * 21, -88, 272), (s * 24, -96, 303), (s * .3, -1, .05), 19, 8, ("kn_l", "kn", "kn_d"), ("kn_l", "kn", "kn_d"), "kn_n", 2, ((0, .76), (.35, 1), (.7, .72), (1, .1)), .28)
    ZA = (("br_d", "br_d"), ("br", "br_d"), ("br_l", "br"), ("go_l", "go"))                                       # 8 Maehnenplatten mit Goldspitzen
    for a, b in (((-74, 284), (-48, 299)), ((-62, 272), (-24, 284)), ((-54, 258), (-12, 267)), ((-48, 244), (-7, 250)), ((-46, 231), (-2, 234)), ((-44, 218), (2, 218)), ((-42, 205), (4, 203)), ((-40, 194), (6, 188))):
        M_ = lambda f, dz: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + dz)
        pk.bp.loft(q, [[p3(x * w, y + e * .25, z + e) for x, e in ((-1, -h), (1, -h), (1, h * .2), (.6, h), (-.6, h), (-1, h * .2))] for (y, z), w, h in ((M_(-.15, 0), 12, 8.5), (M_(.35, 3.5), 14, 8.5), (M_(.66, 4), 12.4, 6.6))], M["br" if a[1] % 4 else "br_l"]); pk.bp.loft(q, [[p3(x * w, y + e * .25, z + e) for x, e in ((-1, -h), (1, -h), (1, h * .2), (.6, h), (-.6, h), (-1, h * .2))] for (y, z), w, h in ((M_(.64, 4), 13.2, 7.4), (M_(.84, 2.5), 8.6, 4.6), (M_(1.04, -2), 1.6, 1))], M["go"]); pk.bp.loft(q, [[p3(x * w, y, z + e) for x, e in ((-1, 0), (1, 0), (.7, 3), (-.7, 3))] for (y, z), w in ((M_(.05, 9), 5), (M_(.36, 12), 5.6), (M_(.68, 10), 4.6))], M["go_l"])
    j, _ = part("Jaw", (0, -96, 212), "Head"); keil(j, [(-152, 13, 186, 196), (-140, 16, 184, 199), (-120, 19, 190, 206), (-98, 22, 200, 218)], "kn")
    for x in (-9, -3, 3, 9): kissen(j, (x, -152, 194), (2.7, 2, 4.6), "tooth", (0, -1, 0))
def _tail():
    q, d = part("Tail", (0, 100, 168), "Body"); P_ = glatt([(0, 94, 172, 13, 12), (0, 110, 162, 12, 11), (0, 124, 145, 11, 10), (0, 131, 124, 10, 9), (0, 131, 100, 8, 8)], 2); rohr(q, P_, ("kn", "kn_l"), (1, 0, 0), .66, 10, .84)
    klinge(q, [(0, 131, 106, 7), (0, 136, 92, 15.5), (0, 142, 80, 10), (0, 148, 64, 1)], .9, (1, 0, 0), (("go_d", "go_d"), ("go_l", "go"), ("go", "go_d")))
STEPS = [("body", _body), ("ketten", _ketten), ("legs", _legs), ("tail", _tail), ("head", _head)]
haupt("Skelettschlachtross", "skelettschlachtross", COL, FUR, STEPS, HERE, AZ, [("Head", .4), ("Jaw", .4), ("Ear", .4), ("Leg", .5), ("Tail", .4), ("Kette", .1)], [((0, -120, 235), 0, 5, 190), ((0, -90, 240), 70, 5, 260), ((0, 0, 140), 88, 5, 230), ((30, -80, 130), 25, 8, 230)], TL, runden=4)
