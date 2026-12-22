"""Pinguin - Bubble-Safari-Pet nach Konzepte/ansichten-schnee.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(bl="#3C4A78", bl_l="#4E5E8E", bl_d="#2C3860", bl_h="#6272A0", cream="#FBFBFF", cream2="#E4E6F2", ice="#6CC0F8", ice_l="#B4E6FF", ice_d="#3E92E8", sn="#FFA41E", sn_l="#FFBC46", sn_d="#E8820E", fu="#FF961E", fu_l="#FFAE3C", nas="#8A4A10", rimm="#141828", yel="#FFCC1E", yel_h="#FFA000", eye="#120C10", shine="#FFFFFF", brow="#2A3458")
FUR = ("bl", "bl_l", "bl_d", "bl_h", "cream", "cream2"); fur = pk.ton(("bl", 4), ("bl_l", 2), ("bl_d", 3)); cr = pk.ton(("cream", 3), ("cream2", 1)); K = ("bl", "bl_d", "bl_l", "bl")
BT = pk.dicht(((18, -34, 34, 38), (36, -46, 46, 46), (64, -48, 46, 48), (94, -44, 42, 46), (120, -40, 38, 42)))
def _body():
    q, d = part("Body", (0, 0, 70)); pk.zbody(q, BT, lambda i, j: cr(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.35 and abs(math.cos(math.radians(pk.ang(j, 24)))) < .8 else fur(i, j), n=24, ex=.65, seed=3, top="bl", bottom="cream2")
    for x, z, w, h in ((0, 96, 34, 30), (0, 66, 36, 30), (0, 38, 34, 26), (-24, 82, 14, 34), (24, 82, 14, 34), (-26, 48, 13, 32), (26, 48, 13, 32), (-22, 108, 12, 18), (22, 108, 12, 18)): pk.fleck(q, "front", x, z, w, h, "cream" if (x + z) % 3 else "cream2", 4)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; saum(q, v, [(y, z) for z in (112, 98, 84, 70, 56, 42) for y in (-14, 2, 18, 32)], 16, K, 20, (0, .45, -1), 6, .4)
        for y, z, h in ((-22, 62, 14), (-26, 40, 13)): r = pk.auf(q, v, y, z); a = V(r[0]) + V((s * 2, 0, 0)); pk._pillow0(q, tuple(a), (6, 4, h * .6), M["ice"], (s, -.4, 0), ch=.3)
        l, _ = part(f"Leg{LR(s)}", (s * 27, 2, 22), "Body"); pk.limb(l, [(s * 27, 4, 26, 15, 16), (s * 27, 4, 10, 16, 18)], lambda j: M["fu"], .2)
        with grp(l): pk.zehen(l, s * 29, -4, 9, 3, 14, 34, 17, ("fu", "fu_l"), None, 8, .1); pk._pillow0(l, (s * 28, 14, 8), (19, 20, 8), M["fu"], ch=.2)
        w_, _ = part(f"Wing{LR(s)}", (s * 44, 0, 112), "Body"); A, B = V((s * 48, -4, 116)), V((s * 84, 34, 42)); n = V((s * .85, -.35, .35)).normalized()
        pk.tube(w_, [(s * 46, 0, 112, 12, 22), (s * 58, 6, 92, 11, 26), (s * 70, 16, 68, 9, 22), (s * 80, 28, 50, 6, 13)], fur, 14, seed=4, cap1="bl_d", ex=.7)
        for r in range(6):
            for k in range(4): t = r / 6; c = A.lerp(B, t) + V((s * 9, (k - 1.2) * 13 * (1 - .3 * t), -(k - 1.5) * 3)); f = V((s * .32, .32, -1)).normalized(); pk.feder(w_, tuple(c), tuple(c + f * 25), tuple(n), 14.5, (K[(r + k) % 4],), 6, .35)
        for y, z, L in ((10, 52, 26), (26, 46, 28), (40, 54, 26), (34, 72, 22)): a = V((s * (80 - (z - 46) * .3), y, z)); pk.feder(w_, tuple(a), tuple(a + V((s * .28, .4, -1)).normalized() * L), tuple(n), 12, ("ice_d", "ice"), 6, .2)
    t, _ = part("Tail", (0, 40, 50), "Body")
    for r, (z, y, L, m) in enumerate(((70, 40, 34, 5), (58, 46, 40, 5), (46, 48, 48, 5), (36, 46, 54, 3))):
        for k in range(m): x = (k - (m - 1) / 2) * 15; pk.feder(t, (x, y - 4, z), (x * 1.1, y + L * .82, z - L * .5), (0, .5, 1), 15, (("ice_d", "ice") if (k + r) % 3 == 0 else K[(k + r) % 4:(k + r) % 4 + 1]), 7, .3)
HT = pk.dicht(((116, -44, 28, 38), (128, -54, 32, 45), (146, -58, 34, 46), (162, -58, 34, 45), (174, -52, 32, 40), (184, -36, 26, 28)))
def _head():
    q, d = part("Head", (0, -6, 118), "Body")
    def mat(i, j): a = math.radians(pk.ang(j, 24)); z = HT[min(i, len(HT) - 1)][0]; return cr(i, j) if z < 164 and math.sin(a) < -.1 and .16 < abs(math.cos(a)) < .97 or (z < 140 and math.sin(a) < -.5) else fur(i, j)
    pk.zbody(q, HT, mat, n=24, ex=.6, seed=8, top="bl", bottom="cream2")
    with grp(q):
        pk.bp.hexa(q, [p3(-13, -58, 130), p3(13, -58, 130), p3(13, -58, 153), p3(-13, -58, 153)], [p3(-10, -84, 134), p3(10, -84, 134), p3(8, -84, 152), p3(-8, -84, 152)], M["sn"]); pk.bp.hexa(q, [p3(-10, -83, 134), p3(10, -83, 134), p3(8, -83, 151.5), p3(-8, -83, 151.5)], [p3(-6, -98, 124), p3(6, -98, 124), p3(5, -97, 140), p3(-5, -97, 140)], M["sn_l"]); pk.quader(q, -9, 9, -80, -54, 126, 133, "sn_d"); [pk.quader(q, s * 6, s * 10, -76, -68, 145, 149, "nas") for s in (1, -1)]
    for s in (1, -1):
        blick(q, s, 21, 150, 10, 8.5, 4, .4, ("rimm", "yel", "eye", "shine"), "brow", 9, 9, (-.55, .35), hoch=1, rand=2, yel2="yel_h", y=-59)
        for k, (x, y, z) in enumerate(((44, -34, 168), (46, -14, 160), (46, 6, 154), (46, -20, 142), (45, 4, 136), (44, 22, 146), (43, -8, 126), (40, 18, 126))): a = V((s * x, y, z)); pk.feder(q, a, a + V((s * .25, .85, -.25)).normalized() * 22, (s, -.2, .1), 15, (K[k % 4],), 6, .35)
    # Federkamm: dunkle Reihen vorn, Eisfedern dahinter
    for r, (y, z, L, m, w) in enumerate(((-50, 172, 34, 5, 13), (-38, 180, 40, 5, 13), (-22, 184, 44, 5, 13))):
        for k in range(m): x = (k - (m - 1) / 2) * 14; f = V((x * .012, .8, .8 - abs(x) * .008)).normalized(); a = V((x, y + abs(x) * .3, z - abs(x) * .22)); pk.feder(q, a, a + f * L, (x * .02, -.8, .8), w, (K[(k + r) % 4],), 7, .25)
    for x, y, z, L, dy, dz in ((0, -34, 184, 58, .7, 1), (-14, -30, 182, 50, .75, .9), (14, -30, 182, 50, .75, .9), (-28, -28, 176, 46, .8, .75), (28, -28, 176, 46, .8, .75), (-38, -30, 164, 38, .8, .55), (38, -30, 164, 38, .8, .55), (0, -10, 186, 62, .9, .8), (-18, -6, 182, 52, .95, .6), (18, -6, 182, 52, .95, .6), (-34, 0, 168, 42, 1, .35), (34, 0, 168, 42, 1, .35)): a = V((x, y, z)); pk.feder(q, a, a + V((x * .016, dy, dz)).normalized() * L, (x * .03, -dz, dy), 14, ("ice_d", "ice", "ice_l"), 8, .12)
    for z, x, L in ((168, 0, 40), (160, 22, 32), (160, -22, 32), (148, 10, 36), (148, -12, 34), (134, 0, 36), (132, 24, 28), (132, -24, 28), (118, 10, 30), (118, -12, 30)): a = V((x, 28, z)); pk.feder(q, a, a + V((x * .01, 1, .12)).normalized() * L, (0, -.1, 1), 14, ("ice_d", "ice", "ice_l"), 8, .12)
STEPS = [("body", _body), ("head", _head)]
pk.main("Pinguin", "schnee", 0, COL, FUR, STEPS, HERE, side_az=80, light=1.05, passform=dict(runden=3, far=26, keep=[("Head", .6)]), shots=[((0, -40, 160), 10, 4, 220), ((50, 20, 80), 80, 10, 260)])
