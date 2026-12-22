"""Moosschildkroete - Bubble-Safari-Pet nach Konzepte/ansichten-sumpf.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(gr="#66726A", gr_l="#7E8A80", gr_d="#4C5850", gr_dd="#3A453F", st="#8C8880", st_l="#A6A298", st_d="#6C6A64", mo="#8CB82E", mo_l="#A6D03C", mo_d="#6A9624", cream="#E6CD9E", cream2="#CDB182", kr="#F6E2BC", rimm="#141A14", yel="#FFD21E", yel_h="#FFB400", eye="#120C08", shine="#FFFFFF", nas="#1E2620", brow="#39443E")
FUR = ("gr", "gr_l", "gr_d", "gr_dd", "st", "st_l", "st_d", "cream", "cream2"); fur = pk.ton(("gr", 4), ("gr_l", 2), ("gr_d", 3)); st = pk.ton(("st", 3), ("st_l", 2), ("st_d", 2)); mo = pk.ton(("mo", 3), ("mo_l", 2), ("mo_d", 2)); cr = pk.ton(("cream", 2), ("cream2", 1))
def _body():
    q, d = part("Body", (0, 0, 60)); pk.ybody(q, pk.dicht(((-60, 24, 74, 44), (-40, 18, 80, 62), (10, 18, 80, 68), (60, 20, 78, 64), (88, 30, 70, 46))), lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.3 else fur(i, j), n=24, ex=.7, front="gr_d", back="gr_d")
    SH = pk.dicht(((58, -62, 126, 92, 0), (68, -66, 128, 96, 0), (80, -62, 124, 92, 0), (96, -50, 108, 80, 0), (114, -38, 90, 66, 0), (132, -22, 70, 48, 0), (146, -6, 50, 30, 0), (154, 6, 38, 16, 0)))
    def mat(i, j): z = SH[min(i, len(SH) - 1)][0]; return mo(i, j) if (z < 84 and (j * 5 + i) % 9 < 4) or (i * 3 + j * 5) % 11 < 3 else st(i, j)
    n0 = len(q.bm.verts); pk.zbody(q, SH, mat, n=30, ex=.78, seed=4, top="st_l", bottom="st_d", wide=(1, 2, 2))
    for v_ in itertools.islice(q.bm.verts, n0, None): v_.co.z += max(0, 40 - v_.co.y * 100) * .0036
    R = lambda a, e, z: (math.cos(a) * (92 + e), 31 + math.sin(a) * (96 + e), z)                               # dicker Randwulst
    for k in range(26):
        a = 2 * math.pi * k / 26; dz = 19 * (1 - math.sin(a)) - 4; n = V((math.cos(a), math.sin(a), .1)); key = ("mo", "mo_l", "st", "mo_d", "st_l", "st_d", "mo")[(k * 5) % 7] if math.sin(a) > -.35 else ("mo", "mo_l", "mo_d")[k % 3]
        pk._pillow0(q, R(a, 2, 69 + dz), (11.5, 8, 9.5), M[key], tuple(n), (0, 0, 1), .16, .85)
        if key.startswith("mo"): pk._pillow0(q, R(a, 5, 59 + dz - (k % 3) * 2), (4.5, 4, 6), M["mo_d" if k % 2 else "mo"], tuple(n), (0, 0, 1), .16)
    moos(q, [(v, u, z, w * .8, h * .8, 4) for v in ("left", "right") for u, z, w, h in ((-34, 100, 30, 16), (-20, 86, 34, 14), (6, 92, 24, 24), (12, 76, 16, 22), (70, 108, 28, 22), (84, 94, 18, 26), (50, 122, 20, 20), (-6, 118, 18, 12))] + [("top", x, y, w * .8, h * .8, 4) for x, y, w, h in ((-34, 60, 30, 26), (30, 66, 26, 30), (8, 92, 34, 22), (-52, 24, 24, 26), (44, -10, 22, 22), (-20, -38, 26, 18), (14, -44, 30, 16), (-10, 40, 20, 18))] + [("back", x, z, w * .8, h * .8, 4) for x, z, w, h in ((-40, 96, 28, 20), (10, 104, 30, 22), (44, 90, 24, 22), (-14, 84, 22, 18), (0, 126, 20, 16))], 2)
    for x, y, z, h, r in ((-12, 24, 152, 18, 10), (36, 60, 132, 20, 13), (-46, 16, 126, 20, 11), (-82, 20, 92, 20, 11), (80, 40, 90, 18, 11), (22, -10, 142, 14, 8), (-30, 80, 116, 18, 11), (48, 104, 92, 24, 13), (8, 62, 146, 24, 12), (-60, 78, 100, 16, 10)): spross(q, x, y, z, h, r)
    for s in (1, -1):
        for vv, y, x in ((True, -34, 70), (False, 90, 72)):
            l, _ = bein(s, vv, pk.dicht(((12, y - 4, x + 4, 26, 24), (30, y, x, 25, 23), (50, y + 4, x - 4, 24, 21), (66, y + 8, x - 8, 20, 17))), fur, (3, 15, 12, 19, ("gr", "gr_l"), "kr", 9), top="gr_l", kissen="gr_d"); moos(l, [("left" if s > 0 else "right", y - 6, 52, 24, 18, 6), ("left" if s > 0 else "right", y + 8, 42, 16, 16, 6), ("front", s * (x - 6), 54, 20, 15, 4), ("front", s * (x + 6), 42, 16, 14, 6)], 3)
HT = pk.dicht(((-128, 58, 84, 26), (-120, 52, 94, 36), (-100, 48, 102, 41), (-76, 46, 104, 41), (-50, 48, 96, 36)))
def _head():
    q, d = part("Head", (0, -52, 70), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.32 else fur(i, j), n=24, ex=.58, front="gr", back="gr_d")
    pk.limb(q, [(0, -60, 72, 34, 28), (0, -34, 70, 34, 30)], lambda j: M["gr_d"], .3, (0, 0, 1))
    with grp(q): pk.quader(q, -26, 26, -134, -108, 72, 86, "gr"); [pk.quader(q, s * 5, s * 10, -136, -130, 78, 83, "nas") for s in (1, -1)]; pk.quader(q, -32, 32, -136, -96, 59, 71, "cream"); pk.quader(q, -30, 30, -133, -96, 48, 57, "cream2"); pk.quader(q, -31, 31, -132, -98, 56, 60, "nas"); [pk.quader(q, s * 14, s * 20, -136.5, -128, 55, 62, "cream") for s in (1, -1)]
    for s in (1, -1): blick(q, s, 31, 79, 11, 11, 5, .55, ("rimm", "yel", "eye", "shine"), "brow", 8, 8, (-.86, -.2), rand=2, yel2="yel_h")
    moos(q, [("top", x, y, w, h, 7) for x, y, w, h in ((0, -96, 26, 40), (-22, -84, 22, 34), (22, -84, 22, 34), (0, -66, 40, 22), (-12, -112, 16, 14), (12, -108, 16, 20))] + [("front", 0, 102, 22, 18, 7), ("front", 0, 92, 14, 12, 7), ("front", -18, 104, 16, 12, 6), ("front", 18, 104, 16, 12, 6)], 4)
STEPS = [("body", _body), ("head", _head)]
pk.main("Moosschildkroete", "sumpf", 2, COL, FUR, STEPS, HERE, side_az=70, passform=dict(runden=2, far=24, keep=[("Head", .6)]), shots=[((0, -100, 80), 15, 8, 220), ((0, 30, 110), 60, 25, 340)])
