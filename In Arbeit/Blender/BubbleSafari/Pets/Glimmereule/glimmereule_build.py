"""Glimmer-Eule - Bubble-Safari-Pet (Pilzwald, Episch) nach Konzepte/ansichten-pilzwald-selten.webp Zeile 1. KEINE Plattform.
Masse: _Skripte/pet_raster.py glimmereule. Headless: bash _Skripte/go_pet.sh Glimmereule still|all"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
COL = dict(pur="#6E3C8E", pur_l="#8A50A4", pur_d="#4A2668", pur_h="#A672B4", mau="#B5807E", apr="#F0B468", apr_l="#F8C988", cream="#EFD3B8", cream2="#DDBA9C", cream3="#F8E6D2",
           br="#5C4036", br_l="#70503F", br_d="#432C28", wood="#8C5024", wood_l="#A8682F", wood_d="#6C3A1A", leaf="#6CA526", leaf2="#54891E", leafl="#8CC236",
           red="#E2281E", red_d="#C41C16", dot="#FFF6EE", stem="#EFE0CC", stem_l="#DCC6AE", yel="#FFC818", yel_d="#E8930C", eye="#2E170C", lid="#4A2A14", claw="#4A3A34", claw_l="#5E4C42", foot="#F2A81A", foot_l="#FFC63A", beak="#8A5A2A", beak_d="#5E3A1A")
FUR = ("pur", "pur_l", "pur_d")
pur = pk.ton(("pur", 6), ("pur_l", 3), ("pur_d", 2)); cre = pk.ton(("cream", 6), ("cream2", 2), ("cream3", 2)); bro = pk.ton(("br", 5), ("br_l", 2), ("br_d", 3))
BT = pk.dicht(((28, -34, 26, 32), (45, -54, 36, 42), (66, -70, 44, 47), (90, -78, 48, 50), (112, -80, 50, 52), (130, -72, 46, 48)), 13)
HT = pk.dicht(((126, -66, 26, 48), (138, -78, 40, 64), (156, -84, 47, 71), (178, -82, 44, 70), (192, -72, 34, 62), (204, -54, 18, 46), (211, -40, 2, 26)), 12)
def _body():
    q, d = part("Body", (0, 0, 80)); bm = lambda i, j: cre(i, j) if abs(pk.ang(j, 22) - 270) < (18 if i < 4 else 34) and i > 1 else bro(i, j)
    pk.zbody(q, BT, bm, n=22, ex=0.8, bottom="br_d", top="br")
    pk.schuppen(q, "front", [(58, -12, 12, 2), (68, -22, 22, 3), (79, -32, 32, 5), (91, -34, 34, 5), (103, -30, 30, 5), (114, -26, 26, 4), (124, -24, 24, 3)], ("cream", "cream2", "cream", "cream3"), 19, 17, 3, th=6)
    pk.schuppen(q, "front", [(44, -38, -22, 1), (44, 22, 38, 1), (60, -44, -32, 1), (60, 32, 44, 1)], ("br_l", "br", "mau"), 17, 14, 5)
    for k, x in enumerate((-28, -14, 0, 14, 28)):                                                    # Schwanz
        pk.feder(q, (x * 0.7, 34, 62), (x, 76 - abs(x) * 0.3, 14 + abs(x) * 0.2), (0, 0.7, 0.7), 17, ("br", "mau", "mau" if k % 2 else "apr"), 6)
    pk.schuppen(q, "back", [(50, -36, 36, 5), (68, -40, 40, 5), (86, -42, 42, 6)], ("br", "br_l", "pur_d"), 22, 18, 8, flow=(0, 0.3, -1))
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{'L' if s > 0 else 'R'}", (s * 26, -18, 34), "Body"); x = s * 27
        pk.pillow(q, (x, -14, 30), (15, 16, 11), M["br_l"], ch=0.25); pk.pillow(q, (x, -16, 22), (12, 13, 8), M["cream2"], ch=0.25)
        for k, dx in enumerate((-15.5, 0, 15.5)):
            X = x + dx; b = 6 if dx == 0 else 0
            pk.limb(q, [(X, -6, 12, 5.8, 8), (X, -34 - b, 13, 6.2, 9.5), (X, -50 - b, 9, 5.8, 8)], M["foot" if k % 2 else "foot_l"], 0.25)
            pk.limb(q, [(X, -47 - b, 9, 5.2, 8), (X, -60 - b, 8, 5, 7.5), (X, -67 - b, 4, 4, 4)], M["claw_l"], 0.25)
        pk.limb(q, [(x, -8, 10, 7, 8), (x, 6, 9, 6.5, 7.5)], M["foot"], 0.25); pk.limb(q, [(x, 4, 8, 5.5, 7), (x, 14, 5, 4, 5)], M["claw"], 0.25)
def _head():
    q, d = part("Head", (0, -18, 130), "Body")
    def mat(i, j):
        a = pk.ang(j, 24); z = HT[i][0]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return cre(i, j) if s < -0.62 and z < 192 or s < -0.4 and 138 < z < 180 and i % 2 == 0 else pur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=0.72, top="pur")
    pk.schuppen(q, "left", [(140, -10, 36, 4), (154, -14, 44, 4), (168, -16, 46, 4), (182, -12, 42, 4), (196, -12, 32, 3)], ("pur", "pur_l", "pur", "pur_d"), 19, 17, 4, flow=(0, 0.35, -1))
    pk.schuppen(q, "right", [(140, -10, 36, 4), (154, -14, 44, 4), (168, -16, 46, 4), (182, -12, 42, 4), (196, -12, 32, 3)], ("pur", "pur_l", "pur", "pur_d"), 19, 17, 6, flow=(0, 0.35, -1))
    pk.schuppen(q, "back", [(140, -44, 44, 6), (156, -52, 52, 7), (172, -52, 52, 7), (188, -46, 46, 6), (202, -30, 30, 4)], ("pur", "pur_l", "pur", "pur_d"), 21, 18, 7)
    pk.pillow(q, (0, -86, 168), (12, 6, 15), M["cream3"], ch=0.2)                                     # Stirnbein zwischen den Augen
    for s in (1, -1):
        n = (s * 0.3, -1, 0.02); X = s * 29; y = -84.5
        pk.pillow(q, (X, y + 3, 164), (21, 4, 18), M["lid"], n, (s * 0.28, 0, 1), 0.3, 0.95)           # dunkle Augenhoehle
        pk.auge_rund(q, (X, y - 2.5, 161), n, 17.5, s, lid=0.42)
        # Braue: heller Keil innen, langes violettes Horn nach aussen oben
        pk.limb(q, [(s * 5, -92, 173, 5, 5), (s * 20, -92, 181, 6.5, 5), (s * 32, -88, 189, 6, 5)], M["cream3"], 0.2, (0, -1, 0))
        pk.limb(q, [(s * 24, -88, 186, 5, 6), (s * 40, -80, 193, 8.5, 9), (s * 56, -62, 200, 9, 10), (s * 78, 8, 216, 2, 3)], lambda j: M[("pur_l", "pur_h", "pur_l", "pur")[j % 4]], 0.2, (0, -1, 0))
        pk.schuppen(q, "front", [(136, s * 14, s * 52, 3), (147, s * 46, s * 60, 1)], ("cream", "cream2", "cream3"), 11, 14, 9 + s)
    B = [[p3(x * k, y, z) for x, y, z in ((-7, -86, 0), (0, -90, 0), (7, -86, 0), (0, -80, 0))] for k in (1,)]
    pk.bp.loft(q, [pk.oct_pts(p3(0, y, z), V((1, 0, 0)), V((0, 1, 0)), rx / 100, ry / 100, 0.35) for y, z, rx, ry in ((-86, 159, 4, 3), (-90, 152, 8, 8), (-93, 143, 7.5, 7), (-91, 135, 3, 5), (-93, 130, 0.8, 1.5))], lambda j: M["beak" if j % 3 else "beak_d"])
    # Laubhaube
    pk.laubfeld(q, "top", range(-40, 41, 11), range(-78, -4, 11), lambda p, n: V((p[0] * 0.02, -1, -0.5)), 5, skip=lambda p, n: abs(p[0]) > 46 or p[2] < 184, L=(16, 23), w=(11, 15))
    pk.laub(q, [((x, -84 + abs(x) * 0.15, 196 - abs(abs(x) - 22) * 0.1), (0, -1, 0.3), (x * 0.012, -0.1, -1)) for x in (-34, -22, -8, 0, 8, 22, 34)], (17, 23), (12, 15), 8, up=0.1)
    pk.toadstool(q, (0, -58, 209), (0, -0.05, 1), 20, 18.5, 2, dots=6); pk.toadstool(q, (42, -30, 222), (0.05, 0, 1), 21, 11.5, 5, dots=5)
    pk.laub(q, [((44 + dx, -30 + dy, 222), (dx, dy - 6, 6), (dx, dy, -3)) for dx, dy in ((-8, -8), (8, -8), (0, -12), (10, 4), (-9, 5))], (13, 18), (9, 12), 4)
    for s in (1, -1):
        g, _ = part(f"Antler{'L' if s > 0 else 'R'}", (s * 34, -28, 212), "Head"); X = lambda *p: (s * p[0],) + p[1:]
        pk.ast(g, [X(30, -34, 208, 8), X(46, -16, 220, 8), X(66, 4, 227, 7.5), X(84, 26, 234, 7), X(92, 36, 244, 6.2), X(91, 40, 262, 5.6)], seed=2)
        pk.ast(g, [X(64, 2, 228, 6.5), X(77, 2, 246, 6), X(76, 2, 256, 5.6), X(68, 0, 275, 5)], seed=3); pk.ast(g, [X(84, 26, 238, 5.5), X(80, 40, 254, 5.4), X(76, 42, 277, 5)], seed=4)
        pk.ast(g, [X(47, -14, 222, 6), X(50, -12, 247, 5)], seed=5)
        for a, b, w in (((68, 0, 274), (60, -3, 291), 15), ((68, 0, 272), (52, -3, 282), 13), ((91, 40, 260), (102, 42, 275), 14), ((76, 42, 276), (84, 58, 280), 14)) + ((((50, -12, 245), (42, -15, 260), 12),) if s < 0 else ()): pk.lf(g, X(*a), X(*b), (s * 0.2, -1, 0.3), w, int(w + a[0]), th=6)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{'L' if s > 0 else 'R'}", (s * 46, -14, 112), "Body"); rnd = random.Random(5)
        pk.pillow(q, (s * 50, 2, 86), (12, 44, 26), M["pur_d"], ch=0.35)
        rows = ((0, 74, 7, (-34, 44), 60, ("pur_d", "mau", "apr", "apr_l")), (6, 82, 7, (-38, 46), 46, ("pur", "pur_l", "mau", "apr")), (11, 94, 7, (-42, 52), 36, ("pur_d", "pur", "pur_l")), (15, 106, 7, (-42, 54), 26, ("pur_d", "pur")))
        for ri, (off, z, cnt, (y0, y1), L, cols) in enumerate(rows):
            for k in range(cnt):
                t = k / (cnt - 1); y = y0 + (y1 - y0) * t; f = V((s * (0.62 - 0.42 * t), 0.16 + 0.62 * t, -0.92 + 0.3 * t)).normalized(); LL = L * rnd.uniform(0.92, 1.1) * (0.9 + 0.25 * t)
                a = V((s * (52 + off * 0.55 - 6 * t * t), y, z - 6 * t)); n = V((s * (0.25 + 0.75 * min(1, t * 1.6)), -1.0 + 1.1 * min(1, t * 1.6), 0.3)); pk.feder(q, a, a + f * LL + V((s * off * 0.35, 0, 0)), n, 15, cols if k % 3 else cols[:-1] + (cols[-2],) if len(cols) > 3 else cols, 6)
def _collar():
    q, d = part("Laub", (0, 0, 120), "Body"); P_ = []; rnd = random.Random(3)
    for ri, (z, rx, ry0, ry1, c) in enumerate(((106, 66, -80, 76, 22), (116, 60, -80, 70, 22), (127, 52, -76, 60, 18), (133, 44, -60, 46, 16))):
        for k in range(c):
            a = 2 * math.pi * (k + 0.5 * (ri % 2)) / c; cx, sy = math.cos(a), math.sin(a); y = (ry0 + ry1) / 2 + sy * (ry1 - ry0) / 2; zz = z - max(0, y) * 0.12
            if ri < 2 and sy < -0.86: continue                                                       # Brust bleibt frei
            P_.append(((cx * rx, y, zz), (cx, sy, 0.45), (cx * 0.5, sy * 0.5, -1)))
    pk.pillow(q, (0, -2, 116), (50, 12, 60), M["leaf2"], (0, 0, 1), (0, 1, 0), 0.45, 0.6)
    pk.laub(q, P_, (20, 27), (13, 17), 7, up=0.3)
    pk.laub(q, [((0, -82, 122), (0, -1, 0.2), (0, 0, -1)), ((-10, -81, 124), (0, -1, 0.2), (-0.4, 0, -1)), ((10, -81, 124), (0, -1, 0.2), (0.4, 0, -1))], (17, 21), (12, 15), 2, up=0.1)
    for s in (1, -1):
        pk.toadstool(q, (s * 70, 28, 108), (s * 0.12, 0, 1), 20, 25, 3 + s, dots=7); pk.toadstool(q, (s * 62, -14, 112), (s * 0.15, -0.1, 1), 10, 10.5, 7 + s, dots=4)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("wings", _wings), ("laub", _collar)]
pk.main("Glimmereule", "glimmereule", 0, COL, FUR, STEPS, HERE, light=1.0, passform=dict(weich=True), shots=[((0, -80, 175), 20, 8, 170), ((60, 0, 80), 70, 8, 150)])
