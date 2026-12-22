"""Fennek - Bubble-Safari-Pet nach Konzepte/ansichten-wueste.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(sa="#EDA95A", sa_l="#F8C078", sa_d="#D68E42", sa_h="#FFD090", cream="#FFECD4", cream2="#F2D4B6", dk="#6A3E34", dk_l="#80504A", dk_d="#4E2C26", nose="#2A1814", ohr_="#E08A80", ohr_d="#C06E68", ohr_h="#F0A498", braun="#C8803E", rot="#C8442E", rimm="#1E120E", yel="#FFD21E", yel_h="#FFAE00", eye="#140C08", shine="#FFFFFF", brow="#5E362C")
FUR = ("sa", "sa_l", "sa_d", "sa_h", "cream", "cream2", "dk", "dk_l", "dk_d", "braun"); fur = pk.ton(("sa", 5), ("sa_l", 3), ("sa_d", 2)); cr = pk.ton(("cream", 3), ("cream2", 1)); dk = pk.ton(("dk", 3), ("dk_l", 2)); K = ("sa", "sa_l", "sa_d")
def narbe(q, v, u, z, r=6.5, t=1.7):
    with grp(q):
        for s in (1, -1): h = pk.auf(q, v, u, z); p, n = V(h[0]), V(h[1]).normalized(); _, up, sd = pk.frame(n); a = (V(sd) * s + V(up)).normalized() * r; pk._limb0(q, [(*(p - a + n), t, 1.6), (*(p + a + n), t, 1.6)], M["rot"], .1, tuple(n))
BT = pk.dicht(((-72, 58, 92, 22), (-62, 48, 98, 32), (-40, 46, 98, 36), (-6, 50, 96, 34), (24, 48, 98, 36), (44, 54, 92, 28)))
def _body():
    q, d = part("Body", (0, 0, 70)); pk.ybody(q, BT, lambda i, j: cr(i, j) if (i < 3 and abs(math.cos(math.radians(pk.ang(j, 22)))) < .7) or math.sin(math.radians(pk.ang(j, 22))) < -.75 else fur(i, j), n=22, ex=.7, front="cream", back="sa")
    for r, (z, w, y) in enumerate(((94, 26, -66), (84, 27, -72), (73, 24, -72), (62, 18, -68), (52, 10, -62))):
        m = 5 - (r > 1) - (r > 3)
        for k in range(m): x = (k / (m - 1) - .5) * 2 * w; pk.feder(q, (x, y + abs(x) * .35, z + 9), (x * .92, y + 1 + abs(x) * .35, z - 11), (x * .02, -1, .1), 15, (("cream", "cream2", "cream")[(k + r) % 3],), 7, .5)
    for y, z, w, h in ((-10, 90, 24, 14), (10, 84, 20, 18), (-4, 72, 22, 16), (12, 66, 16, 14)): [pk.fleck(q, v, y, z, w, h, K[(y + z) % 3], 5) for v in ("left", "right")]
    pk.fleck(q, "top", 0, -6, 24, 16, "sa_l", 6); pk.fleck(q, "top", 0, 22, 22, 16, "sa_d", 6)
    for s in (1, -1):
        P2 = pk.dicht(((10, -52, 23, 12, 14), (28, -46, 23, 13, 14), (48, -38, 26, 15, 15), (70, -34, 29, 18, 16), (86, -32, 28, 15, 11))); l, _ = bein(s, True, P2, lambda i, j: dk(i, j) if P2[min(i, len(P2) - 1)][0] < 21 else fur(i, j), (3, 10, 12, 18, ("dk", "dk_l")), top="sa_l", kissen="dk")
        P3 = pk.dicht(((10, 44, 27, 12, 14), (30, 42, 28, 13, 14), (46, 34, 30, 19, 16), (66, 24, 31, 23, 17), (86, 22, 28, 18, 11))); b, _ = bein(s, False, P3, lambda i, j: dk(i, j) if P3[min(i, len(P3) - 1)][0] < 21 else fur(i, j), (3, 10, 12, 18, ("dk", "dk_l")), top="sa_l", kissen="dk"); v = "left" if s > 0 else "right"; narbe(l, v, -34, 68, 7); narbe(b, v, 28, 60, 7)
HT = pk.dicht(((-104, 88, 112, 20), (-96, 86, 126, 36), (-82, 86, 142, 48), (-62, 88, 150, 52), (-42, 90, 148, 48), (-30, 96, 140, 40)))
def _head():
    q, d = part("Head", (0, -42, 96), "Body"); pk.ybody(q, HT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.25 else fur(i, j), n=24, ex=.62, front="cream", back="sa_d")
    for x, z, w, h, k in ((0, 142, 18, 14, "sa_l"), (0, 130, 16, 14, "sa_h"), (0, 118, 12, 14, "sa_l"), (-16, 144, 14, 12, "sa"), (16, 144, 14, 12, "sa")): pk.fleck(q, "front", x, z, w, h, k, 4)
    pk.quader(q, -11, 11, -80, -46, 146, 162, "sa_l"); pk.quader(q, -8, 8, -72, -50, 160, 167, "sa")
    with grp(q):
        pk._limb0(q, [(0, -92, 98, 22, 13), (0, -108, 97, 15, 10), (0, -117, 96, 11, 8)], M["cream"], .3, (0, 0, 1)); pk._limb0(q, [(0, -90, 109, 12, 6), (0, -116, 103, 8, 5)], M["sa_l"], .3, (0, 0, 1)); pk._pillow0(q, (0, -121, 102), (9, 6, 5.5), M["nose"], ch=.4)
        for s in (1, -1): pk._limb0(q, [(0, -121, 94, 1.3), (s * 8, -118, 91, 1.3), (s * 16, -106, 93, 1.3), (s * 20, -98, 98, 1)], M["nose"], .2)
    for s in (1, -1):
        blick(q, s, 23, 117, 10, 10, 4, .42, ("rimm", "yel", "eye", "shine"), "brow", 8, 7, (-.78, .06), hoch=1, rand=1.8, yel2="yel_h")
        backen(q, s, [(42, -78, 106), (46, -64, 100), (46, -50, 106), (36, -80, 96), (42, -64, 90), (44, -50, 94)], ("cream", "cream2", "cream"), 22, 15, d=(.7, .6, -.15)); backen(q, s, [(46, -56, 118), (46, -44, 126), (44, -36, 112), (42, -36, 100), (36, -36, 90)], K, 20, 14, d=(.5, .75, -.25))
        e, _ = part(f"Ear{LR(s)}", (s * 34, -46, 144), "Head"); ohr(e, (s * 36, -50, 134), (s * 80, -24, 236), (s * .42, -1, .1), 72, 14, ("sa", "sa_l", "sa_d"), ("ohr_d", "ohr_", "ohr_h"), rows=13, shape=((0, .55), (.2, .95), (.45, 1), (.7, .78), (.88, .45), (1, .22)), tip_key="dk", tip_from=.84, seed=3 + s, rimw=.2)
        for k, (x, z, dx) in enumerate(((58, 146, -.2), (64, 158, -.1), (68, 170, -.1), (30, 150, .5), (36, 160, .5), (42, 172, .5), (50, 146, .2))):
            h = pk.auf(e, "front", s * x, z)
            if h: a = V(h[0]) + V((0, -3, 0)); pk.feder(e, tuple(a), tuple(a + V((s * dx * .5, -.1, 1)).normalized() * 24), (s * .4, -1, .1), 11, (("cream", "cream2")[k % 2],), 5, .15)
    narbe(q, "left", -76, 102, 8, 1.9); saum(q, "back", [(x, z) for z in (136, 122, 108, 96) for x in range(-32, 33, 13)], 14, K, 18)
def _tail():
    q, d = part("Tail", (0, 44, 82), "Body"); C = [(0, 38, 84, 12, 12), (0, 56, 76, 18, 18), (0, 78, 68, 25, 24), (0, 98, 78, 26, 26), (0, 104, 104, 22, 23), (0, 98, 126, 14, 15), (0, 92, 144, 6, 6)]
    pk.tube(q, C, lambda i, j: cr(i, j) if i >= 7 else (fur(i, j) if i < 4 or (i + j) % 3 else M["braun"]), 16, seed=3, cap1="cream", ex=.85)
    for v in ("left", "right"): saum(q, v, [(y, z) for y, z in ((56, 74), (66, 66), (78, 58), (92, 60), (64, 80), (80, 74), (96, 76), (106, 84), (88, 90), (104, 98))], 17, ("sa", "braun", "sa_d", "sa_l"), 14, (0, .7, .5), 5, .5); saum(q, v, [(94, 108), (106, 112), (98, 122), (90, 116)], 15, ("cream", "cream2"), 13, (0, -.1, 1), 5, .4)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Fennek", "wueste", 0, COL, FUR, STEPS, HERE, side_az=70, gaps=.18, passform=dict(runden=3, far=26, keep=[("Head", .6)]), shots=[((0, -70, 130), 10, 6, 240), ((0, 40, 80), 80, 10, 260)])
