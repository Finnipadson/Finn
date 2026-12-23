"""Magma-Kaefer - Bubble-Safari-Pet (Vulkan, Gewoehnlich) nach Konzepte/ansichten-magmakaefer.webp. KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=15)
COL = dict(FARBEN); FUR = ("du", "du_l", "du_d", "ro", "ro_l", "ro_d")
du = pk.ton(("du", 5), ("du_l", 2), ("du_d", 2)); tief = pk.ton(("du_d", 4), ("du", 1)); glut = pk.ton(("og", 4), ("og_l", 3), ("rt", 1)); D3 = ("du", "du_l", "du")
CY, RX, RY = 33, 90, 98
rim = lambda y: 98 - (y + 65) * .205
def dom():
    """Kuppel-Ringe: Rand schraeg (vorne hoeher), oben flacher werdend."""
    R = []
    for k in range(9):
        t = k / 8; w = math.radians(t * 86); r, h = math.cos(w) ** .84, math.sin(w) ** .95; ring_ = []
        for j in range(32):
            a = math.radians(pk.ang(j, 32)); x, y = pk.sg(math.cos(a), .94) * RX * r, CY + pk.sg(math.sin(a), .94) * RY * r; z = rim(CY + pk.sg(math.sin(a), .94) * RY) * (1 - h) + 179 * h; ring_.append(p3(x, y, z))
        R.append(ring_)
    return R
def _body():
    gluehen(); q, d = part("Body", (0, 20, 70));  pk.ybody(q, pk.dicht(((-62, 62, 100, 44), (-45, 48, 108, 60), (0, 42, 110, 68), (60, 38, 104, 68), (105, 44, 96, 58), (124, 56, 88, 40)), 20), tief, n=18, ex=.72, front="du_d", back="du_d")
    schal_haut(q, dom(), lambda i, j: ("la", "la_l", "la", "la_r", "la", "la_l", "la")[((j // 2) * 5 + (i // 2) * 3) % 7]); H = Haut(q)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        # gelbe Adern im orangen Feld
        for P_ in ([(-46, 128), (-30, 135, 10), (-14, 122, 13), (-10, 106, 8)], [(-14, 122, 11), (6, 130, 9), (26, 142, 6), (30, 128, 5)], [(-30, 135, 8), (-24, 152, 6), (-6, 169, 6), (16, 171, 6), (40, 166, 8)], [(26, 142, 5), (44, 152, 7), (62, 146, 9), (78, 126, 9), (92, 122, 10), (90, 100, 9)], [(92, 122, 8), (104, 134, 6), (108, 146, 5)], [(40, 166, 7), (50, 154, 7)]): bahn(q, H, v, P_, 7, .9, "lv_l")
        for P_ in ([(14, 134), (34, 128, 7), (52, 114, 10), (70, 98, 8), (78, 84, 6)], [(52, 114, 8), (58, 132, 6)]): bahn(q, H, "back", P_, 6, .9, "lv_l", s); 
        for P_ in ([(36, 146), (54, 126, 8), (68, 112, 9), (78, 100, 7), (82, 88, 6)],): bahn(q, H, "front", P_, 6, .9, "lv_l", s)
        # dunkle Platten: Seite
        S = [([(-64, 128), (-60, 146), (-42, 157), (-34, 144), (-40, 134)], 7), ([(-20, 148), (-14, 164), (2, 167), (22, 162), (24, 146), (4, 141)], 7), ([(60, 164), (66, 169), (84, 163), (96, 148), (92, 137), (76, 144)], 7), ([(31, 128), (34, 142), (66, 137), (72, 122), (52, 116)], 6), ([(102, 122), (108, 124), (120, 112), (119, 104), (104, 104)], 6),
             ([(-52, 110), (-46, 124), (-22, 122), (-19, 101), (-38, 98)], 9), ([(1, 90), (1, 124), (24, 123), (37, 117), (37, 88)], 9), ([(39, 86), (40, 117), (70, 113), (75, 105), (75, 84)], 9), ([(104, 82), (102, 105), (116, 105), (128, 100), (128, 80)], 8)]
        for k, (P_, h) in enumerate(S): panzer(q, H, v, P_, h, D3[k % 3])
        for k, P_ in enumerate(([(-60, 124), (-58, 134), (-47, 136), (-45, 122)], [(-18, 98), (-18, 104), (0, 103), (0, 95)])): panzer(q, H, v, P_, 4, ("ro", "rt_d")[k])
        # hinten + vorne
        for k, P_ in enumerate(([(9, 66), (9, 90), (24, 92), (38, 86), (37, 68)], [(11, 94), (11, 125), (17, 128), (36, 126), (37, 100), (26, 93)], [(41, 74), (42, 90), (50, 99), (71, 92), (72, 78)])): panzer(q, H, "back", P_, 9, D3[k], spiegel=s)
        panzer(q, H, "back", [(12, 146), (14, 163), (34, 164), (38, 148), (24, 143)], 7, "du", spiegel=s)
        for k, P_ in enumerate(([(10, 144), (11, 160), (22, 163), (36, 158), (32, 144)], [(50, 88), (52, 100), (72, 94), (74, 82)])): panzer(q, H, "front", P_, 8, D3[k], spiegel=s)
        # Platten am Rueckenfirst (Silhouette)
        for k, (y0, y1, x1) in enumerate(((-44, -18, 32), (-15, 17, 30), (20, 54, 31), (60, 92, 34), (98, 120, 34))): panzer(q, H, "top", [(8, y0), (8, y1), (x1 - 6, y1 - 2), (x1, (y0 + y1) / 2), (x1 - 5, y0 + 3)], 8, D3[(k + 1) % 3], spiegel=s)
        for k, a in enumerate((8, 27, 46, 66)):                                     # Randbloecke hinten bis Seite
            t = math.radians(a); x, y = math.sin(t + .12) * RX, CY + math.cos(t + .12) * RY; n = V((math.sin(t), math.cos(t), .25)); z = rim(y); pk._pillow0(q, (s * x * .99, CY + (y - CY) * .99, z + 6), (17, 6, 13), M[D3[k % 3]], (s * n.x, n.y, .2), (0, 0, 1), .2, .9)
        for y, w in ((-36, 14), (-6, 15), (28, 18), (62, 18)): x = RX * (1 - ((y - CY) / RY) ** 2) ** .5; pk._pillow0(q, (s * x * .99, y, rim(y) + 4), (w, 6, 9), M["du_d"], (s, (y - CY) / RY * .8, .15), (0, 0, 1), .2, .9)
    # Mittelnaht: rote Raender, leuchtender Streifen
    Z = [(-60, 152), (-44, 166), (-24, 177)] ; P_ = [(0, y) for y in range(-56, 130, 12)]
    bahn(q, H, "top", P_, 15, 2.2, "la_r"); bahn(q, H, "top", P_, 8, 4, "lv_l"); bahn(q, H, "back", [(0, z) for z in range(150, 64, -10)], 15, 2.2, "la_r"); bahn(q, H, "back", [(0, z) for z in range(150, 64, -10)], 8, 4, "lv_l"); bahn(q, H, "front", [(0, z) for z in range(104, 166, 10)], 15, 2.2, "la_r"); bahn(q, H, "front", [(0, z) for z in range(104, 166, 10)], 8, 4, "lv_l")
def _legs():
    for s in (1, -1):
        L = LR(s)
        for nm, A in (("F", dict(P=[(50, -34, 84), (64, -44, 62), (73, -53, 42), (77, -62, 24), (78, -67, 4)], f=(.12, -1, 0), r=(15, 14))), ("M", dict(P=[(66, 24, 84), (80, 26, 62), (87, 31, 42), (90, 34, 24), (90, 35, 4)], f=(1, -.28, 0), r=(13.5, 13))), ("B", dict(P=[(42, 84, 78), (50, 98, 62), (55, 112, 42), (57, 122, 24), (58, 127, 4)], f=(.5, 1, 0), r=(15, 14)))):
            q, d = part(f"Leg{nm}{L}", (s * A["P"][0][0], A["P"][0][1], A["P"][0][2] - 4), "Body"); P_ = [V((s * x, y, z)) for x, y, z in A["P"]]; r, r1 = A["r"]; f = V((s * A["f"][0], A["f"][1], 0)).normalized(); up = tuple(f)
            sl = lambda i, t: P_[i].lerp(P_[i + 1], t)
            pk._limb0(q, [(*sl(0, -.2), r * .8), (*sl(0, .3), r * 1.02), (*sl(1, .1), r * 1.06), (*sl(1, .22), r * .94)], M["du"], .28, up)
            pk._pillow0(q, tuple(sl(0, .55) + f * r * .72), (r * .72, 6, r * .62), M["du_l"], tuple(f + V((0, 0, .25))), (0, 0, 1), .24, .86)
            pk._limb0(q, [(*sl(1, .2), r * .9), (*sl(1, .56), r * .92)], M["og"], .24, up)
            pk._limb0(q, [(*sl(1, .5), r * .93), (*sl(1, .62), r), (*sl(2, .7), r * 1.0), (*sl(2, .85), r * .9)], M["ro"], .24, up); pk._pillow0(q, tuple(sl(2, .2) + f * r * .75), (r * .66, 5, r * .45), M["ro_l"], tuple(f + V((0, 0, .2))), (0, 0, 1), .2, .86)
            c = P_[4]; pk._limb0(q, [(*sl(2, .8), r * .9), (c.x, c.y, 10, r * .96), (c.x, c.y, 0, r * .9)], M["du_d"], .24, up)
            sd = f.cross(V((0, 0, 1)))
            for t in (-1, 0, 1) if nm == "F" else (-.55, .55): zehe(q, c + sd * (t * r * (.8 if nm == "F" else 1.02)) + f * (r * .25), f + sd * t * .14, r * (.42 if nm == "F" else .56), r * 1.2 * (1 - .1 * abs(t)), 21 - 2 * abs(t), "ge" if t > -.4 else "ge_l", "ge_d")
HT = pk.dicht(((-142, 52, 88, 20), (-130, 42, 100, 34), (-112, 38, 112, 45), (-90, 42, 124, 49), (-68, 50, 134, 47), (-56, 58, 130, 40)), 18)
def _head():
    q, d = part("Head", (0, -62, 88), "Body"); pk.ybody(q, HT, du, n=18, ex=.62, front="du", back="du_d")
    klotz(q, [(-13, 58), (13, 58), (12, 69), (-12, 69)], -153, -130, "du"); klotz(q, [(-9, 70), (9, 70), (10, 88), (-10, 88)], -152, -125, "du_l"); klotz(q, [(-17, 34), (17, 34), (26, 46), (20, 56), (-20, 56), (-26, 46)], -138, -100, "du_d")
    pk.bp.loft(q, [[p3(x * k, y, z + e) for x, e in ((-1, 0), (1, 0), (.8, 9), (-.8, 9))] for k, y, z in ((9, -150, 84), (17, -132, 96), (21, -104, 114), (18, -80, 124), (17, -62, 126))], M["du_l"])
    for s in (1, -1):
        balken(q, (s * 8, -150, 79), (s * 46, -108, 104), (s * .25, -1, .55), 21, 13, "du_l", 19); balken(q, (s * 36, -118, 106), (s * 44, -64, 128), (s * .5, -.2, 1), 22, 13, "du", 24); balken(q, (s * 24, -110, 112), (s * 30, -58, 136), (s * .3, -.2, 1), 20, 13, "du_d", 22)
        blick(q, s, 27, 70, 10.5, 7.5, 6, .75, ("la_r", "lv_l", "eye", "dot"), None, pup=None, glanz=False, rand=3.4, yel2="la_l")
        pk._pillow0(q, (s * 47, -92, 84), (15, 6, 18), M["du_l"], (s, -.25, .1), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 44, -112, 62), (15, 6, 11), M["du"], (s, -.5, -.1), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 41, -84, 58), (16, 6, 10), M["du_d"], (s, -.1, -.3), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 27, -134, 56), (9, 6, 8), M["du"], (s * .7, -1, 0), (0, 0, 1), .26, .84)
        for x, y, z, x1, y1, z1, w, k in ((24, -84, 126, 38, -62, 141, 21, "du"), (18, -100, 120, 27, -84, 132, 14, "du_l")): balken(q, (s * x, y, z), (s * x1, y1, z1), (s * .1, -1, .9), w, 12, k)
        m, _ = part(f"Zange{LR(s)}", (s * 24, -126, 56), "Head"); horn(m, [(s * 22, -122, 50, 7), (s * 27, -136, 49, 8.5), (s * 29, -147, 43, 8.4), (s * 26, -153, 35, 7), (s * 20, -153, 28, 4.8), (s * 13, -149, 25, 1.5)], (("ge", "ge_d"), ("ge_l", "ge"), ("ge_l", "ge"), ("ge_l", "ge"), ("ge_l", "ge_l")), 6)
        a, _ = part(f"Fuehler{LR(s)}", (s * 22, -92, 130), "Head"); K = [(20, -88, 132, 8), (21, -98, 146, 6.8), (24, -106, 159, 6.4), (30, -110, 171, 5.8), (37, -110, 182, 5.4), (41, -107, 190, 5.4)]
        for i, (p, r_) in enumerate(zip(K, K[1:])): e = V(r_[:3]) - V(p[:3]); pk._limb0(a, [(s * p[0], p[1], p[2], p[3]), (s * (p[0] + e.x * .92), p[1] + e.y * .92, p[2] + e.z * .92, r_[3] * 1.04)], M[D3[i % 3]], .26)
        horn(a, [(s * 42, -108, 187, 7), (s * 46, -104, 194, 8), (s * 46, -98, 204, 8.4), (s * 42, -90, 213, 8.4), (s * 36, -80, 219, 7.6), (s * 29, -66, 226, 2)], (("ge_l", "ge"), ("ge_l", "ge"), ("ge_l", "ge_d"), ("og_l", "og"), ("rt", "rt_d")), 6)
        horn(a, [(s * 45, -97, 200, 7), (s * 38, -84, 209, 6.5), (s * 28, -72, 213, 1.5)], (("ge_l", "ge_d"), ("og_l", "og")), 5); horn(a, [(s * 46, -100, 198, 6), (s * 50, -98, 209, 4.5), (s * 48, -92, 216, 1)], (("ge_l", "ge"), ("ge_l", "ge_d")), 5)
STEPS = [("body", _body), ("legs", _legs), ("head", _head)]
pk.main("Magmakaefer", "magmakaefer", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", 82)), passform=dict(keep=[("Head", .6)], sigmas=(46, 34, 28, 22), runden=int(os.environ.get('RU', 2))), shots=[((0, -130, 80), 0, 5, 130), ((0, -130, 80), 60, 5, 170), ((0, 36, 120), 90, 20, 240), ((90, 30, 40), 70, 10, 110)])
