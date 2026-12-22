"""Pilzhutwaschbaer - Bubble-Safari-Pet nach Konzepte/ansichten-pilzwald.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#8E8080", gr_l="#A89A98", gr_d="#766868", dk="#4C4042", dk_l="#5E5052", dk_d="#3A3033", cream="#F2DECE", cream2="#DFC8B8", nose="#1E1618", red="#EE4028", red_l="#FA5A3A", red_d="#CC2C20", dot="#FFF8F0", weiss="#FFFFFF", weiss2="#F1ECE8", stem="#F0E0D2", stem_l="#FFF4E8", unter="#E8D2C0", unter2="#CDB4A2",
           fuss="#5C4640", fuss_l="#745A52", rimm="#1C1416", yel="#FFC21E", yel_h="#F0900E", eye="#140C0A", shine="#FFFFFF", gold="#F6A81E", gold_l="#FFC84A", gem="#F0502A", gem_l="#FF8A5C", leaf="#6C9A2A", leaf2="#4C741C", leafl="#87B03A")
FUR = ("gr", "gr_l", "gr_d", "dk", "dk_l", "dk_d", "cream", "cream2", "red", "red_l", "red_d", "unter", "unter2"); fur = pk.ton(("gr", 4), ("gr_l", 2), ("gr_d", 3)); dk = pk.ton(("dk", 3), ("dk_l", 2), ("dk_d", 1)); cr = pk.ton(("cream", 3), ("cream2", 1)); rt = pk.ton(("red", 4), ("red_l", 2), ("red_d", 2))
BT = pk.dicht(((-60, 34, 84, 26), (-50, 28, 90, 42), (-22, 24, 92, 52), (20, 22, 88, 56), (44, 26, 80, 52), (60, 38, 66, 30)))
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, BT, lambda i, j: cr(i, j) if i < 4 and abs(math.cos(math.radians(pk.ang(j, 24)))) < .6 else fur(i, j), n=24, ex=.78, front="cream", back="gr")
    dkf = lambda P2: lambda i, j: dk(i, j) if P2[min(i, len(P2) - 1)][0] < 36 else fur(i, j)
    for s in (1, -1):
        P2 = pk.dicht(((10, -40, 35, 14, 16), (28, -38, 36, 15, 17), (48, -30, 37, 18, 19), (64, -24, 36, 16, 14))); bein(s, True, P2, dkf(P2), (3, 10.5, 16, 17, ("fuss", "fuss_l")), top="gr", kissen="fuss"); P2 = pk.dicht(((10, 34, 36, 14, 16), (28, 32, 38, 22, 20), (50, 28, 38, 26, 21), (68, 26, 34, 17, 14))); bein(s, False, P2, lambda i, j: dk(i, j) if i < 2 else fur(i, j), (3, 10.5, 16, 16, ("fuss", "fuss_l")), top="gr", kissen="fuss")
    efeufeld(q, "top", range(-46, 47, 11), range(-44, 50, 11), 3, 11, (0, .3, 0))
    for v in ("left", "right"): efeufeld(q, v, range(-50, 54, 11), (88, 78, 68, 58), 4, 11, skip=lambda u, z: z < 62 + 7 * math.sin(u * .15))
    efeufeld(q, "front", [x for x in range(-56, 57, 10) if abs(x) > 14], (88, 78, 68, 58), 5, 11, skip=lambda u, z: z < 80 - abs(u) * .5); efeufeld(q, "back", range(-46, 47, 11), (82, 72, 62), 5, 11)
    for p, n, h, r in (((-54, -30, 70), (-.5, -.1, 1), 16, 14), ((-38, -48, 56), (-.4, -.6, 1), 9, 9), ((44, -40, 52), (.35, -.4, 1), 20, 16), ((52, 4, 72), (.6, 0, 1), 15, 12), ((28, 18, 84), (.3, 0, 1), 19, 16), ((36, 42, 74), (.4, .2, 1), 13, 11), ((-34, 24, 82), (-.3, 0, 1), 16, 14)): pilz(q, p, n, h, r, int(r))
    with grp(q):
        for s in (1, -1): pk._limb0(q, [(0, -66, 82, 3), (s * 14, -66, 68, 3), (0, -66, 54, 3)], M["gold"], .2)
        pk.bp.hexa(q, [p3(x, -62, z) for x, z in ((0, 56), (12, 68), (0, 80), (-12, 68))], [p3(x, -68, z) for x, z in ((0, 58), (10, 68), (0, 78), (-10, 68))], M["gold_l"]); pk.bp.hexa(q, [p3(x, -68, z) for x, z in ((0, 60), (8, 68), (0, 76), (-8, 68))], [p3(x, -73, z) for x, z in ((0, 65), (3, 68), (0, 71), (-3, 68))], M["gem"]); pk._pillow0(q, (0, -73, 68), (3, 1.5, 3), M["gem_l"], ch=.4)
        for s in (1, -1): pk._limb0(q, [(s * 10, -66, 76, 2), (s * 24, -56, 86, 2)], M["gold"], .2)
HT = pk.dicht(((86, -64, -14, 30), (94, -78, -8, 48), (108, -84, 0, 57), (124, -82, 2, 57), (138, -76, 2, 52), (150, -64, -4, 42)))
def _head():
    q, d = part("Head", (0, -36, 88), "Body")
    def mat(i, j): a = math.radians(pk.ang(j, 24)); return (cr(i, j) if math.sin(a) < -.05 else dk(i, j))
    pk.zbody(q, HT, mat, n=24, ex=.64, seed=8, top="dk", bottom="cream2")
    for x, z, w, h, k in ((0, 134, 17, 14, "gr"), (0, 122, 14, 12, "gr_l"), (0, 112, 12, 10, "gr_l"), (-15, 138, 12, 8, "gr"), (15, 138, 12, 8, "gr")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        pk._limb0(q, [(0, -78, 97, 24, 12), (0, -94, 97, 17, 10), (0, -102, 96, 12, 8)], M["cream"], .3, (0, 0, 1)); pk._pillow0(q, (0, -107, 103), (9, 6, 6), M["nose"], ch=.4)
        for s in (1, -1): pk._limb0(q, [(0, -107, 95, 1.2), (s * 5, -105, 91, 1.2), (s * 12, -99, 90, 1.2), (s * 18, -90, 94, 1)], M["nose"], .2)
    for s in (1, -1):
        with grp(q):
            n = V((s * .4, -1, .05)); C = V(pk.auf(q, "front", s * 27, 113)[0]); _, u, sd = pk.frame(n); sd = sd * (1 if sd.x * s > 0 else -1)
            for a, b, w, h in ((0, 0, 17, 14), (12, -4, 12, 11), (20, -9, 8, 7), (-11, -6, 8, 8), (4, 9, 14, 7)): pk._pillow0(q, tuple(C + V(sd) * a + V(u) * b), (w, 2.6 + a * .02, h), M["dk_d" if w > 13 else "dk"], tuple(n), (0, 0, 1), .3, .95)
        blick(q, s, 27, 113, 9.5, 8.5, 3, .4, ("rimm", "yel", "eye", "shine"), "dk_d", 5, 5, (-.7, .12), rand=1.6, yel2="yel_h")
        backen(q, s, [(48, -56, 100), (52, -40, 96), (52, -22, 102), (42, -60, 90), (48, -42, 86), (54, -50, 114), (55, -32, 118), (54, -46, 126)], ("cream", "cream2", "cream"), 22, 14)
        e, _ = part(f"Ear{LR(s)}", (s * 40, -40, 140), "Head"); ohr(e, (s * 38, -44, 134), (s * 46, -42, 156), (s * .2, -1, .1), 26, 11, ("dk", "dk_l"), ("dk_d", "dk_d", "nose"), rows=4, seed=3)
def _hut():
    q, d = part("Hat", (0, -34, 144), "Head"); T0 = V((0, -38, 148)); ax = V((0, -.23, 1)).normalized(); yy = V((0, 1, .23)).normalized(); rnd = random.Random(3)
    Q = lambda r, h, a: tuple(T0 + V((math.cos(a) * r * 1.06, 0, 0)) + yy * (math.sin(a) * r * .94) + ax * h)
    PR = ((91, 2), (90, 12), (76, 26), (58, 40), (40, 52), (24, 62), (9, 70)); nn = (34, 34, 30, 24, 18, 12)
    for i, ((r0, h0), (r1, h1), n) in enumerate(zip(PR, PR[1:], nn)):
        for k in range(n):
            a0, a1 = [2 * math.pi * (k + e + (i % 2) * .5) / n for e in (.02, .98)]; o = rnd.uniform(0, 2.4); key = rt(i, k)
            pk.bp.hexa(q, [p3(*Q(r0 - 14, h0 - 3, a0)), p3(*Q(r0 - 14, h0 - 3, a1)), p3(*Q(r1 - 10, h1 - 6, a1)), p3(*Q(r1 - 10, h1 - 6, a0))], [p3(*Q(r0 + o, h0 + o, a0)), p3(*Q(r0 + o, h0 + o, a1)), p3(*Q(r1 + o, h1 + o, a1)), p3(*Q(r1 + o, h1 + o, a0))], key)
    pk._pillow0(q, Q(0, 69, 0), (12, 12, 6), M["red_l"], tuple(-yy), tuple(ax), .3)
    for i, (r0, r1, h0, h1) in enumerate(((90, 66, 1, 0), (67, 44, 0, 1))):                                                                  # Lamellen
        n = 34 if i == 0 else 24
        for k in range(n): a0, a1 = [2 * math.pi * (k + e) / n for e in (.05, .95)]; pk.bp.hexa(q, [p3(*Q(r0, h0 - 5, a0)), p3(*Q(r0, h0 - 5, a1)), p3(*Q(r1, h1 - 4, a1)), p3(*Q(r1, h1 - 4, a0))], [p3(*Q(r0, h0 + 2, a0)), p3(*Q(r0, h0 + 2, a1)), p3(*Q(r1, h1 + 2, a1)), p3(*Q(r1, h1 + 2, a0))], M[("unter", "unter2")[k % 2]])
    for a, r, h, w in ((-1.75, 62, 40, 13), (-2.3, 74, 28, 11), (-1.0, 40, 55, 12), (-1.35, 24, 65, 9), (-.45, 66, 36, 11), (0, 44, 53, 14), (.3, 78, 27, 9), (2.9, 60, 42, 13), (3.5, 74, 30, 10), (1.6, 55, 44, 14), (1.1, 72, 31, 10), (2.2, 72, 31, 11), (-.7, 82, 22, 8)):
        c = V(Q(r, h, a)); n = (c - T0 - ax * 8).normalized(); n = (n + ax * .6).normalized()
        with grp(q):
            for dx, dz, x, z in ((0, 0, 1, .55), (0, .5, .55, .5), (0, -.5, .55, .5)): nx, u, sd = pk.frame(n); pk._pillow0(q, tuple(c + V(sd) * (dx * w) + V(u) * (dz * w)), (w * x, 3.4, w * z), M["dot"], tuple(n), (0, 0, 1), .15)
    H = lambda r, h, a: (Q(r, h, a), tuple((V(Q(r, h, a)) - T0).normalized() + ax * .5), (math.cos(a), math.sin(a), -.5)); efeu(q, [H(r, h, a) for r, h, a in ((62, 41, -.15), (74, 32, -.25), (80, 26, 0), (70, 34, .15), (54, 46, .05), (84, 22, -.4), (66, 38, .35), (80, 26, .3), (60, 42, .5), (52, 48, -.35), (86, 20, .15))], 12, 5)
    pilz(q, Q(66, 34, .12), (.45, .05, 1), 16, 17, 4, 8); blume(q, Q(66, 41, -.42), (.7, -.6, .7), 9, "weiss", 2, 1)
def _tail():
    q, d = part("Tail", (0, 54, 46), "Body"); C = [(0, 50, 44, 12, 12), (0, 72, 42, 24, 22), (0, 92, 58, 34, 32), (0, 97, 88, 36, 34), (0, 92, 118, 32, 30), (0, 86, 142, 22, 20), (0, 84, 154, 10, 10)]
    pk.tube(q, C, lambda i, j: dk(i, j) if (i // 2) % 2 == 0 else M[("gr_l", "cream2", "gr_l")[(i + j) % 3]], 18, seed=3, cap1="dk", ex=.9, sub=2)
STEPS = [("body", _body), ("head", _head), ("hut", _hut), ("tail", _tail)]
pk.main("Pilzhutwaschbaer", "pilzwald", 2, COL, FUR, STEPS, HERE, side_az=70, gaps=.1, passform=dict(keep=[("Head", .6)]), shots=[((0, -60, 130), 10, 4, 250), ((0, 60, 80), 80, 6, 260)])
