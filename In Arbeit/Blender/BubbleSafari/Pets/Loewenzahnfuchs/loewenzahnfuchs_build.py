"""Loewenzahnfuchs - Bubble-Safari-Pet nach Konzepte/ansichten-wiese.webp Zeile 4 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(or_="#F58A1E", or_l="#FFA436", or_d="#DC6E12", or_h="#FFBA4C", cream="#FFEEDC", cream2="#F3D8C2", weiss_="#FFF9F2", dk="#6A3426", dk_l="#844838", dk_d="#4E2418", nose="#3C1C14", ohr_="#F59AA8", ohr_d="#E27C90", ohr_h="#FFF0EA", gem="#38C6E6", gem_l="#7CE6F8", wim="#2A120A", eyew="#FFF6EC", eye="#24100A", iris="#7E421C",
           pink="#F58BB5", pink2="#FFB6D0", weiss="#FFFFFF", weiss2="#FBDCE4")
FUR = ("or_", "or_l", "or_d", "or_h", "cream", "cream2", "weiss_", "dk", "dk_l", "dk_d"); fur = pk.ton(("or_", 5), ("or_l", 4), ("or_d", 2), ("or_h", 1)); cr = pk.ton(("cream", 2), ("cream2", 1), ("weiss_", 1)); dk = pk.ton(("dk", 3), ("dk_l", 2), ("dk_d", 1)); K = ("or_", "or_l", "or_d", "or_l")
BT = pk.dicht(((-64, 72, 92, 10), (-58, 60, 102, 24), (-46, 46, 106, 34), (-20, 42, 100, 35), (10, 44, 96, 33), (34, 46, 96, 33), (48, 58, 86, 24)))
def _body():
    q, d = part("Body", (0, 0, 70)); pk.ybody(q, BT, fur, n=20, ex=.78, front="cream", back="or_")
    saum(q, "top", [(x, y) for y in range(-36, 44, 13) for x in (-18, -6, 6, 18)], 13, K, 17, (0, 1, 0))
    for r, (z, w, y) in enumerate(((92, 24, -66), (80, 26, -68), (68, 24, -66), (56, 17, -60), (46, 9, -52))):
        for k in range(5 - (r > 2) - (r > 3)): m = 4 - (r > 2) - (r > 3); x = (k / m - .5) * 2 * w; pk.feder(q, (x, y + abs(x) * .4, z + 8), (x * .9, y + 2 + abs(x) * .4, z - 14), (x * .02, -1, .1), 14, (("cream", "weiss_", "cream2")[(k + r) % 3],), 7, .25)
    for s in (1, -1):
        for vv, P_ in ((True, ((8, -46, 24, 13, 15), (26, -44, 24, 12, 14), (48, -40, 24, 14, 15), (72, -34, 23, 16, 15), (88, -30, 20, 13, 13))), (False, ((8, 40, 25, 13, 14), (26, 44, 25, 11, 13), (44, 36, 25, 15, 14), (66, 26, 24, 22, 15), (86, 24, 20, 17, 12)))):
            P2 = pk.dicht(P_); l, _ = bein(s, vv, P2, lambda i, j, P2=P2: dk(i, j) if P2[min(i, len(P2) - 1)][0] < 26 else fur(i, j), (3, 9.5, 14, 17, ("dk", "dk_l")), top="or_l", kissen="dk_d"); a = P_[1][1]
    ranke(q, ring(0, -32, 96, 34, 26, 0, 360, 18, lambda a: 9 * math.sin(math.radians(a)), .3), ((.60, "pink", 13), (.92, "pink", 13), (.03, "pink", 13), (.47, "pink", 13), (.66, "weiss", 7), (.84, "weiss", 7)), 5, (11, 15), (8, 11), 6, 8)
    with grp(q):
      for a in range(4): t = math.radians(90 * a); pk._pillow0(q, (math.cos(t) * 7, -68, 86 + math.sin(t) * 10), (6, 4, 7) if a % 2 else (7, 4, 6), M["gem"], ch=.35)
      pk._pillow0(q, (0, -69, 86), (6, 4, 6), M["gem_l"], ch=.35)
    blume(q, (35, 24, 72), (1, .1, .1), 10, "weiss", 2, 2); ranke(q, [((22, -8, 97), (.5, 0, 1)), ((34, 0, 84), (1, 0, .2)), ((35, 8, 76), (1, 0, 0))], ((.5, "pink", 7),), 3, (9, 12), (7, 9), 7, 5); ranke(q, [((-22, -4, 97), (-.5, 0, 1)), ((-34, 10, 84), (-1, 0, .2))], ((.6, "pink", 9),), 3, (9, 12), (7, 9), 7, 5)
HT = pk.dicht(((108, -58, -4, 26), (116, -68, 2, 44), (128, -74, 6, 56), (144, -76, 8, 56), (160, -74, 8, 50), (172, -66, 4, 42), (180, -52, -4, 28)))
def _head():
    q, d = part("Head", (0, -34, 104), "Body")
    def mat(i, j): a = math.radians(pk.ang(j, 24)); z = HT[min(i, len(HT) - 1)][0]; return cr(i, j) if z < 132 and math.sin(a) < .3 else fur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=.64, seed=8, top="or_l", bottom="cream2")
    for x, z, w, h, k in ((0, 168, 16, 10, "or_h"), (0, 157, 14, 12, "or_l"), (0, 146, 12, 12, "or_h"), (0, 136, 13, 10, "or_l")): pk.fleck(q, "front", x, z, w, h, k, 4)
    with grp(q):
        for s in (1, -1): pk._limb0(q, [(0, -105, 126, 1.2), (s * 5, -103, 121.5, 1.2), (s * 13, -97, 121, 1.2), (s * 18, -88, 126, 1)], M["nose"], .2)
        pk._limb0(q, [(0, -70, 127, 22, 15), (0, -88, 126, 16, 12), (0, -99, 125, 12, 9)], lambda j: M["cream" if j % 2 else "weiss_"], .3, (0, 0, 1)); pk._limb0(q, [(0, -72, 139, 12, 5), (0, -98, 133, 8, 4)], M["or_l"], .3, (0, 0, 1)); pk._pillow0(q, (0, -103, 133), (8.5, 6, 5.5), M["nose"], ch=.4)
    for s in (1, -1):
        kulleraugen(q, s, 28, 143, 10, 12.5, .35); pk.quader(q, s * 13, s * 25, -82, -66, 164, 171, "cream", n=(s * .2, -1, .2))
        backen(q, s, [(46, -50, 134), (52, -36, 128), (52, -20, 134), (38, -56, 122), (46, -40, 117), (48, -22, 120), (30, -52, 112), (38, -34, 109)], ("cream", "weiss_", "cream2"), 24, 14, d=(.75, .55, -.25)); backen(q, s, [(53, -44, 146), (53, -26, 152), (52, -8, 146), (50, -6, 132), (48, -20, 164)], ("or_l", "or_", "or_h"), 22, 14, d=(.7, .6, -.1))
        e, _ = part(f"Ear{LR(s)}", (s * 34, -30, 176), "Head"); ohr(e, (s * 37, -34, 166), (s * 51, -22, 234), (s * .3, -1, .1), 46, 12, ("or_", "or_l"), ("ohr_d", "ohr_", "ohr_h"), rows=9, shape=((0, .8), (.25, 1), (.5, .85), (.8, .5), (1, .3)), tip_key="dk", tip_from=.62, seed=3 + s); saum(e, "front", [(s * 26, 186), (s * 30, 194), (s * 28, 178)], 9, ("ohr_h", "cream"), 16, (s * .3, 0, 1))
    ranke(q, ring(0, -32, 176, 54, 42, 180, 360, 20, lambda a: -14 + 20 * abs(math.sin(math.radians(a))), .5), (), 9, (10, 13), (8, 10), 7, 7); ranke(q, ring(0, -32, 172, 52, 40, 0, 180, 14, lambda a: -8, .5), ((.5, "weiss", 10),), 4, (10, 13), (8, 10), 8, 7); saum(q, "back", [(x, z) for z in (166, 154, 142, 130, 118) for x in range(-40, 41, 13)], 14, K, 17)
def _tail():
    q, d = part("Tail", (0, 44, 78), "Body"); C = [(0, 40, 76, 13, 13), (0, 56, 66, 22, 22), (0, 80, 74, 32, 32), (0, 88, 104, 38, 38), (0, 74, 138, 36, 36), (0, 66, 166, 30, 28), (0, 78, 186, 22, 20), (0, 98, 188, 15, 14), (0, 108, 174, 7, 7)]
    n = 2 * (len(C) - 1); pk.tube(q, C, lambda i, j: cr(i, j) if i >= 9 else fur(i, j), 16, seed=3, cap1="cream", ex=.95)
    for v, U in (("left", range(48, 124, 12)), ("right", range(48, 124, 12)), ("back", range(-30, 31, 12)), ("front", range(-30, 31, 12))):
        for r, z in enumerate(range(48, 206, 13)): saum(q, v, [(u + (r % 2) * 6, z) for u in U if v != "front" or z > 110], 15, ("cream", "weiss_", "cream2") if z > 158 else K, 19, (0, -.25, 1) if z < 160 else (0, .8, .6), 5, .25)
    ranke(q, [((34, 58, 176), (1, -.3, .2)), ((37, 60, 156), (1, -.2, 0)), ((40, 74, 134), (1, 0, 0)), ((40, 100, 118), (1, .3, 0)), ((38, 92, 90), (1, .2, -.1)), ((30, 104, 62), (.8, .5, -.4))], (), 6, (10, 14), (8, 10), 8, 8); ranke(q, [((-34, 58, 176), (-1, -.3, .2)), ((-40, 74, 144), (-1, 0, 0)), ((-39, 98, 110), (-1, .3, 0)), ((-34, 84, 70), (-1, .2, -.1))], ((.3, "pink", 12), (.7, "weiss", 11)), 7, (10, 14), (8, 10), 8, 8); ranke(q, [((-28, 110, 150), (-.4, 1, 0)), ((0, 122, 130), (0, 1, 0)), ((24, 118, 100), (.5, 1, 0))], ((.5, "pink", 13),), 7, (10, 14), (8, 10), 8, 8)
    for p, r, k in (((40, 66, 152), 11, "weiss"), ((40, 90, 150), 10, "weiss"), ((42, 98, 124), 14, "pink"), ((38, 88, 84), 9, "pink")): blume(q, p, (1, .1, .05), r, k, r, 2)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Loewenzahnfuchs", "wiese", 3, COL, FUR, STEPS, HERE, side_az=70, gaps=.3, passform=dict(runden=2, far=26, keep=[("Head", .6)]), shots=[((0, -50, 150), 10, 6, 200), ((40, 80, 120), 80, 6, 240)])
