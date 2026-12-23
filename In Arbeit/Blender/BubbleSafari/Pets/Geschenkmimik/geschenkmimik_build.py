"""Geschenk-Mimik - Bubble-Safari-Pet (Winterkugel, 27 %) nach Konzepte/ansichten-geschenkmimik.webp. KEINE Plattform. x aus FRONT, y aus SIDE.
Teile: Body (Kasten, Innenraum, Augen), Head (Deckel mit Schleife, Gelenk am Scharnier hinten), Zunge, Leg*. Zunge haengt im Bild FRONT nach links (x < 0)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from _winter import *
start()
COL = dict(FARBEN, **GOLDF); COL.update(ro="#B4182F", ro_l="#CE2A42", ro_d="#8C1228", ro_n="#5C0C1E", vi="#5A1A34", vi_l="#74284A", vi_d="#3E0E22", go="#F0B020", go_l="#FFCB3E", go_d="#C48414", go_h="#FFE07A", go_n="#7E4E0C", zu="#9A52BC", zu_l="#B56CD4", zu_d="#743A92", zu_n="#4E2468", gu="#FBF3E6", gu_d="#DCCDB8", tooth="#FBF3E6", zahn_d="#DCCDB8", kn="#FBF3E6", kn_d="#DCCDB8", gl="#FFE000", gl_l="#FFF04A", rimm="#120608", eye="#120608", mund="#1A070C", mund_d="#0E0406", riss="#5C0C1E", risg="#9A640E")
FUR = ("ro", "ro_l", "ro_d", "vi", "vi_l"); AZ = 90
def quer(q, R, keys, n=4):
    """Kasten aus Querschnitten R = [(y0, z0, y1, z1, halbe Breite unten, oben)] (untere und obere Kante je Laengsschritt), Kanten gefast; Seitenflaechen in Feldern."""
    P = []
    for y0, z0, y1, z1, w0, w1 in R:
        F = lambda x, t: p3(x * (w0 + (w1 - w0) * t), y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
        P.append([F(x, .06) if 0 else F(x, 0) for x in (-.97, -.5, 0, .5, .97)] + [F(1, t) for t in (.04, .5, .96)] + [F(x, 1) for x in (.97, .5, 0, -.5, -.97)] + [F(-1, t) for t in (.96, .5, .04)])
    schal_haut(q, P, lambda i, j: keys[0] if j in (4, 5, 6, 7, 12, 13, 14, 15) else keys[1] if 8 <= j <= 11 else keys[2])
def kegel(q, a, r, h, d=(0, 0, 1), flach=.82):
    """Dicker Kegelzahn ab Punkt a in Richtung d."""
    A, D = V(a), V(d).normalized(); u = V((1, 0, 0)); u = (u - D * u.dot(D)).normalized(); w = D.cross(u)
    with grp(q): schal(q, [[p3(*(A + D * (h * t) + u * (math.cos(x) * r * k) + w * (math.sin(x) * r * k * flach))) for x in [2 * math.pi * (i + .5) / 8 for i in range(8)]] for t, k in ((-.12, .9), (.08, 1), (.5, .68), (1, .05))], lambda i, j: "tooth" if j in (0, 5, 6, 7, 4) else "zahn_d")
def gurt(q, P_, x0, x1, keys=("go", "go_l", "go_d"), d=5):
    """Goldband quer ueber eine Kante: P_ = [(y, z)] Linienzug aussen, von x0 bis x1, nach aussen d dick."""
    C = [V((0, y, z)) for y, z in P_]; R = []
    for i, c in enumerate(C):
        a = (C[i] - C[i - 1]).normalized() if i else None; b = (C[i + 1] - C[i]).normalized() if i < len(C) - 1 else None; t = ((a or b) + (b or a)).normalized(); n = V((0, t.z, -t.y)); k = 1 / max(.5, t.dot(a or b))
        R.append([p3(x, *((c + n * (e * k)).yz)) for x, e in ((x0, -2), (x1, -2), (x1, d * .6), (x1 - 2, d), (x0 + 2, d), (x0, d * .6))])
    schal_haut(q, R, lambda i, j: keys[1] if j == 3 else keys[0] if j in (2, 4) else keys[2])
KS = ((-80, 50, -88, 103, 92, 102), (-40, 48, -40, 111, 91, 99), (10, 50, 10, 120, 90, 96), (60, 53, 60, 131, 88, 93), (96, 62, 100, 134, 87, 91), (110, 68, 113, 134, 85, 89))
U = lambda y: 50 + max(0, y - 20) * .16; O = lambda y: 111 + (y + 40) * .185 if y < 60 else 131 + (y - 60) * .05
def _body():
    leuchten(); q, d = part("Body", (0, 10, 95)); quer(q, KS, ("ro", "ro_l", "ro_d")); H = Haut(q)
    # dunkler Innenraum, vorne als stumpfer Keil: die Augen sind dadurch auch von der Seite zu sehen
    N = V((.56, -.83, 0)).normalized(); I = ((-26, -46, 196), (26, -46, 196), (82, -8, 182), (82, 100, 142), (-82, 100, 142), (-82, -8, 182))
    with grp(q):
        schal(q, [[p3(x, y, z) for x, y, _ in I] for z in (98, 130)] + [[p3(*p) for p in I]], lambda i, j: "mund")
        for s in (1, -1):
            n = V((s * N.x, N.y, 0)); a = V((s * .83, .56, 0)).normalized(); C = V((s * 27, -46, 151)) + n * 1; E = lambda u, z, e: p3(*(C + a * u + V((0, 0, z)) + n * e)); P_ = [(-11, -2), (-3, -7.5), (10, -8), (21, -1), (28, 13), (26, 15)]
            pk.bp.loft(q, [[E(u, z, -2) for u, z in P_], [E(u, z, 3) for u, z in P_], [E(8 + (u - 8) * .86, 1 + (z - 1) * .86, 4) for u, z in P_]], M["gl"])
    for s in (1, -1):
        for y0, y1 in ((22, 54),):                                                # goldener Seitengurt + Innenpfosten
            v = "left" if s > 0 else "right"; A = [H(v, y, z) for y, z in ((y0, 52), (y0, 121), (y1, 128), (y1, 54))]; x0 = lambda z: 88 + (z - 50) * .1
            with grp(q): schal(q, [[p3(s * (x0(z) - 3), y, z) for y, z in ((y0, 50), (y1, 52), (y1, 129), (y0, 122))], [p3(s * (x0(z) + 5), y, z) for y, z in ((y0, 50), (y1, 52), (y1, 129), (y0, 122))], [p3(s * (x0(z) + 8), y, z) for y, z in ((y0 + 3, 54), (y1 - 3, 56), (y1 - 3, 125), (y0 + 3, 119))]], lambda i, j: "go_l" if i == 1 else "go")
            with grp(q): schal(q, [[p3(s * x, y, z) for y, z in ((y0 + 3, 116), (y1 - 3, 122), (y1 - 3, 162), (y0 + 3, 168))] for x in (78, 90)], lambda i, j: "go_d")
        for P_ in ([(-60, 108), (-52, 92), (-58, 80), (-40, 72)], [(-20, 62), (-8, 74), (2, 70)], [(70, 118), (82, 104), (78, 92), (96, 84)], [(66, 74), (80, 70), (88, 78)]): riss_dunkel(q, H, v, P_)
        for P_ in ([(s * 46, 100), (s * 40, 90), (s * 47, 82)], [(s * 84, 98), (s * 78, 86)]): riss_dunkel(q, H, "front", P_)
        for P_ in ([(s * 40, 116), (s * 52, 104), (s * 46, 92), (s * 62, 82)], [(s * 30, 72), (s * 40, 66)]): riss_dunkel(q, H, "back", P_)
        flicken = [(s * 50, 76), (s * 78, 85), (s * 84, 62), (s * 53, 54)]; panzer(q, H, "front", flicken, 6, "ro_l"); panzer(q, H, v, [(-80, 74), (-56, 84), (-46, 64), (-76, 56)], 6, "ro_l")
        for x in (29, 47.5, 66, 85): kegel(q, (s * x, -77 if x < 80 else -74, 106), 9.8, 26)
        for y in (-46, -24, -1): kegel(q, (s * 86, y, O(y) - 1), 10, 26)
    gurt(q, [(-89, 106), (-80, 48)], -19, 19); gurt(q, [(-72, 47), (60, 52), (111, 67), (114, 134)], -18, 18)
    with grp(q): schal(q, [[p3(x, y, z) for x, z in ((-44, 138), (44, 138), (44, 146), (-44, 146))] for y in (104, 120)], lambda i, j: "ro_d")
DK = ((-88, 205, -63, 240, 97, 92), (-40, 187, -17, 224, 97, 93), (10, 168, 32, 206, 97, 94), (60, 149, 82, 187, 97, 94), (112, 130, 122, 171, 96, 93))
def dk(t, e):                                                                      # Punkt auf dem Deckel: t = 0 vorne .. 1 hinten, e = 0 unten .. 1 oben
    a, b = DK[0], DK[-1]; y0, z0, y1, z1 = [p + (r - p) * t for p, r in zip(a[:4], b[:4])]; return (y0 + (y1 - y0) * e, z0 + (z1 - z0) * e)
def _head():
    q, d = part("Head", (0, 108, 136), "Body"); quer(q, DK, ("ro", "ro_l", "ro_d")); H = Haut(q)
    schal(q, [[p3(x, *P) for x, P in ((-86, dk(.04, -.04)), (86, dk(.04, -.04)), (86, dk(.9, -.04)), (-86, dk(.9, -.04)))], [p3(x, *P) for x, P in ((-86, dk(.04, .1)), (86, dk(.04, .1)), (86, dk(.9, .1)), (-86, dk(.9, .1)))]], lambda i, j: "mund")
    gurt(q, [dk(1, -.03), dk(1, 1), dk(.5, 1), dk(0, 1), dk(0, -.05)], -19, 19, d=6)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; Q = [dk(.53, -.12), dk(.73, -.12), dk(.73, 1.04), dk(.53, 1.04)]; K = [dk(.55, -.05), dk(.71, -.05), dk(.71, .97), dk(.55, .97)]
        with grp(q): schal(q, [[p3(s * 92, *p) for p in Q], [p3(s * 102, *p) for p in Q], [p3(s * 105, *p) for p in K]], lambda i, j: "go_l" if i == 1 else "go")
        with grp(q): schal(q, [[p3(s * x, *dk(t, e)) for t, e in ((.53, 1.0), (.73, 1.0), (.73, 1.14), (.53, 1.14))] for x in (102, 10)], lambda i, j: "go_l" if j == 2 else "go")
        for x in (36, 57, 79): kegel(q, (s * x, -76, 201), 10, 28, (0, .12, -1))
        kegel(q, (s * 88, -51, 191), 10, 29, (0, .1, -1))
        for P_ in ([(-34, 220), (-37, 210), (-32, 204), (-38, 194)], [(-12, 210), (-6, 199), (-12, 192), (-9, 184)], [(86, 176), (91, 166), (86, 158), (92, 146)]): riss_dunkel(q, H, v, P_)
        for P_ in ([(s * 62, 238), (s * 65, 230), (s * 61, 224), (s * 64, 216)], [(s * 34, 206), (s * 38, 214), (s * 35, 220), (s * 40, 236)]): riss_dunkel(q, H, "front", P_)
        for P_ in ([(s * 60, 166), (s * 54, 156), (s * 62, 146)],): riss_dunkel(q, H, "back", P_)
    _schleife(q)
def _schleife(q):
    KG = (("go", "go_l", "go_l", "go", "go_l", "go"), "go_n", "go_d")
    pk._limb0(q, [(-17, 44, 222, 17, 13), (17, 44, 222, 17, 13)], M["go_l"], .3, (0, 1, 0)); kissen(q, (0, 28, 224), (13, 4, 11), "go_h", (0, -1, .2))
    for s in (1, -1):
        L = [(12, 43, 222, 13, 6), (22, 45, 238, 20, 14), (32, 48, 255, 30, 21), (42, 51, 272, 37, 25), (54, 52, 277, 39, 22), (68, 53, 268, 41, 18), (79, 53, 256, 42, 12), (82, 53, 246, 41, 8), (74, 51, 236, 36, 7), (54, 48, 229, 27, 7), (32, 45, 223, 18, 6), (12, 43, 218, 12, 5)]; C = [V(p[:3]) for p in L]; m = V((52, 50, 252)); P_ = []
        for i, p in enumerate(L):
            t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); n = V((t.z, 0, -t.x)); n = n if n.dot(C[i] - m) > 0 else -n; P_.append(((s * p[0], p[1], p[2]), (0, p[3] * (1 if s > 0 else -1), 0), (s * n.x, 0, n.z), p[4]))
        tuch(q, P_, 6, KG)
        with grp(q): schal(q, [[p3(s * x, 47 + a * k, 254 + b * k) for a, b in ((0, 21), (8, 12), (11, -2), (7, -16), (0, -22), (-7, -16), (-11, -2), (-8, 12))] for x, k in ((78, 1), (88.5, 1), (89.5, .8))], lambda i, j: "go_n")
        with grp(q): schal(q, [[p3(s * x, y, z) for x, z in ((24, 232), (32, 248), (46, 262), (66, 263), (78, 252), (79, 243), (70, 235), (50, 228))] for y in (50, 58)], lambda i, j: "go_n")
        # Schaerpenende: faellt nach aussen-hinten, ausgefranst; kurzes Stueck nach vorne
        def zipfel(P_, w, d=4):
            R = []
            for i, (x, y, z) in enumerate(P_): a, b = V(P_[max(i - 1, 0)]), V(P_[min(i + 1, len(P_) - 1)]); t = (b - a).normalized(); u = V((-t.y, t.x, 0)).normalized(); n = u.cross(t); n = n if n.z > 0 else -n; R.append(((s * x, y, z), tuple(V((s * u.x, u.y, u.z)) * w[i]), (s * n.x, n.y, n.z)))
            tuch(q, R, d, KG)
        zipfel([(12, 46, 216), (40, 56, 234), (72, 66, 248), (100, 82, 248), (114, 94, 238)], (10, 14, 20, 26, 26), 5)
        zipfel([(98, 68, 247), (122, 64, 243), (138, 58, 222), (143, 56, 182)], (10, 12, 9, .8)); zipfel([(104, 90, 240), (128, 98, 236), (138, 110, 226), (133, 124, 212)], (11, 12, 8, .8)); zipfel([(96, 98, 231), (108, 116, 222), (113, 130, 196), (114, 137, 162)], (12, 14, 10, .8)); zipfel([(96, 88, 230), (112, 92, 214), (114, 95, 196), (113, 97, 178)], (9, 10, 7, .8))
        zipfel([(10, 40, 216), (26, 22, 228), (38, 4, 236), (50, -10, 232), (58, -20, 224)], (8, 11, 13, 9, .8), 4)
def _zunge():
    q, d = part("Zunge", (6, -40, 122), "Body"); T = [(16, -30, 118, 13, 8), (6, -48, 129, 15, 9), (-10, -64, 135, 16, 10), (-28, -80, 135, 17, 10), (-44, -95, 127, 17.5, 10), (-53, -106, 111, 17.5, 10), (-57, -112, 93, 17.5, 9.5), (-62, -117, 77, 16, 9), (-70, -124, 65, 12, 8), (-80, -131, 62, 8, 7), (-88, -137, 69, 4.5, 5), (-90, -139, 76, 2, 2.5)]; C = [V(t[:3]) for t in T]; R = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); u = V((1, -.35, 0)); u = (u - t * u.dot(t)).normalized(); n = u.cross(t); n = n if n.dot(V((0, -1, 1)) ) > 0 or i > 8 else -n; w, h = T[i][3], T[i][4]
        R.append((c, [u * (a * w) + n * (b * h) for a, b in ((-1, 0), (-.8, .75), (-.14, .95), (0, .55), (.14, .95), (.8, .75), (1, 0), (.6, -.8), (-.6, -.8))]))
    for i, ((c0, r0), (c1, r1)) in enumerate(zip(R, R[1:])):
        for k in range(2):
            G = lambda t, m: [p3(*(c0.lerp(c1, t) + a.lerp(b, t) * m)) for a, b in zip(r0, r1)]; a = k / 2; schal_haut(q, [G(a, .94), G(a + .1, 1), G(a + .4, 1), G(a + .5, .94)], lambda _, j, z=i * 2 + k: ("zu_l" if z % 2 else "zu") if j in (0, 1, 4, 5) else "zu_n" if j in (2, 3) else "zu_d")
def _legs():
    KW = (("kn", "kn_d"),) * 3
    for s in (1, -1):
        dv = 0 if s > 0 else 14
        q, d = part(f"LegF{LR(s)}", (s * 70, -48 + dv, 62), "Body"); beinkette(q, [(s * 70, -50 + dv, 70, 22, 24), (s * 74, -54 + dv, 50, 23, 25), (s * 77, -57 + dv, 34, 25, 27)], ("ro", "ro_d"), (0, 1, 0))
        pk._limb0(q, [(s * 74, -55 + dv, 0, 33, 32), (s * 74, -55 + dv, 20, 33, 32), (s * 74, -53 + dv, 36, 25, 26)], M["vi"], .26, (0, 1, 0))
        for x, w in ((56, 11), (77, 12), (96, 10)): kissen(q, (s * x, -87 + dv, 19), (w, 4, 14), "vi_l" if x == 77 else "vi", (s * .1 if x < 90 else s * .5, -1, .15))
        for y in (-70, -46): kissen(q, (s * 107, y + dv, 18), (11, 3, 13), "vi_l" if y < -50 else "vi", (s, 0, .15))
        kissen(q, (s * 66, -76 + dv, 36), (15, 10, 4), "vi_l", (0, -.4, 1), (0, 1, 0)); kissen(q, (s * 88, -72 + dv, 35), (11, 12, 4), "vi", (s * .3, -.3, 1), (0, 1, 0))
        for x, y, dx, dy, r, h in ((52, -88, -.12, -1, 7.5, 24), (75, -90, .1, -1, 12, 31), (98, -82, .55, -.8, 8, 25)):
            D = V((s * dx, dy, 0)).normalized(); o = V((s * x, y + dv, 0)); horn(q, [(*(o + D * a + V((0, 0, z))), rr) for a, z, rr in ((-4, h * .62, r * .7), (3, h * .78, r), (7, h * .45, r * .85), (8, 1, 1))], KW, 6)
        q, d = part(f"LegB{LR(s)}", (s * 62, 86, 70), "Body"); beinkette(q, [(s * 62, 84, 88, 24, 26), (s * 70, 92, 66, 26, 29), (s * 74, 102, 34, 27, 30)], ("vi_l", "vi"), (0, 1, 0))
        with grp(q): schal(q, [[p3(s * x, y, z) for x, y in ((44 + e, 64 + e), (104 - e, 64 + e), (107 - e, 136 - e), (44 + e, 136 - e))] for z, e in ((0, 0), (22, 2), (33, 7))], lambda i, j: "vi" if j != 2 else "vi_l"); kissen(q, (s * 105, 100, 15), (26, 3, 12), "vi_l", (s, 0, .1)); kissen(q, (s * 74, 136, 15), (26, 3, 12), "vi_l", (0, 1, .1))
STEPS = [("body", _body), ("head", _head), ("zunge", _zunge), ("legs", _legs)]
haupt("Geschenkmimik", "geschenkmimik", COL, FUR, STEPS, HERE, AZ, [("Head", float(os.environ.get("KH", .5))), ("Zunge", .6), ("Leg", .5)], [((0, -100, 150), 0, 5, 260), ((0, -60, 160), 60, 8, 330), ((0, 50, 240), 0, 25, 300), ((0, 90, 150), 150, 18, 360)], dict(LEU, gl=1.4, gl_l=1.8), runden=4)
