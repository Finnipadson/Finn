"""Kristalldrache - Bubble-Safari-Pet nach Konzepte/ansichten-kristall-selten.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(li="#5638AC", li_l="#7050CC", li_d="#3E2888", li_dd="#2C1C66", ma="#8E40D8", ha="#8C9CF0", ha_l="#B8C8FF", ha_d="#6C78DC", we="#E4E0FF", tooth="#FFFFFF", mund="#5A1450", zunge="#F060B8", zunge2="#D83C98", glow="#FF4CE8", hell="#FFE0FF", rimm="#1A0C38", brow="#4A3098", nas="#1C1040", kl="#E88CF4", kl_l="#FFC4FF",
           m1="#4A34D0", m2="#6A40E8", m3="#9448EC", m4="#C054F0", m5="#EC6CF4", m6="#FF98F8", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd", "ma", "ha", "ha_l", "ha_d"); fur = pk.ton(("li", 4), ("li_l", 2), ("li_d", 3), ("ma", 1)); ha = pk.ton(("ha", 2), ("ha_l", 2), ("ha_d", 1)); BL = ("bl_l", "bl", "bl_d", "bl")
BT = pk.dicht(((-100, 74, 124, 24), (-88, 56, 128, 32), (-60, 54, 126, 37), (-24, 58, 112, 36), (10, 56, 104, 37), (38, 60, 96, 32), (54, 66, 88, 22)))
def _body():
    q, d = part("Body", (0, -20, 85)); pk.ybody(q, BT, fur, n=22, ex=.8, front="ha", back="li")
    pk.tube(q, [(0, -76, 106, 32, 34), (0, -80, 130, 28, 32), (0, -74, 154, 23, 26), (0, -74, 176, 21, 24), (0, -84, 196, 20, 22)], lambda i, j: ha(i, j) if 215 < pk.ang(j, 20) < 325 else fur(i, j), 20, seed=5, cap1="li")
    for r, (z, w) in enumerate(((174, 12), (162, 14), (150, 17), (138, 20), (126, 23), (113, 25), (100, 24), (87, 21), (75, 17), (64, 12))):       # Brustschuppen als V
        for k in range(-2, 3):
            x = k * w / 2; h = pk.auf(q, "front", x, z + abs(k) * 5)
            if h: a = V(h[0]) + V((0, -2, 6)); pk.feder(q, a, a + V((x * -.004, .02, -1)) * 20, h[1], w * .62, (("we", "ha_l", "ha")[min(2, abs(k))] if r % 2 else ("ha_l", "ha", "ha_d")[min(2, abs(k))],), 7, .12)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; saum(q, v, [(y, z) for z in (120, 106, 92, 78) for y in (-44, -28, -12, 4, 20)], 17, ("li", "li_l", "ma", "li_d"), 20, (0, .9, -.5), 5, .15)
        for z in (184, 168, 152, 136):
            for y in (-72, -60):
                h = pk.auf(q, v, y, z)
                if h: a = V(h[0]) + V((s, 0, 4)); pk.feder(q, a, a + V((s * .1, .4, -1)).normalized() * 19, h[1], 15, (("li_l", "li", "li_d", "ma")[int(z + y) % 4],), 6, .15)
        l, _ = bein(s, True, pk.dicht(((12, -106, 51, 17, 17), (30, -102, 50, 15, 16), (50, -96, 49, 15, 17), (72, -88, 47, 19, 18), (94, -80, 42, 22, 17), (112, -76, 36, 16, 12))), fur, (3, 12, 20, 19, ("li", "li_l"), "kl", 11), top="li_l", kissen="li_d"); saum(l, "front", [(s * x, z) for z in (90, 74, 58, 42) for x in (40, 54)], 15, ("li", "ma", "li_l"), 19, (0, .1, -1), 5, .2); kt(l, (s * 62, -100, 62), (s * 62, -84, 112), 14, CY, .5); kt(l, (s * 56, -92, 34), (s * 64, -86, 46), 6, BL); kt(l, (s * 50, -66, 100), (s * 58, -48, 124), 9, PI)
        l, _ = bein(s, False, pk.dicht(((12, 16, 56, 17, 17), (30, 18, 54, 15, 16), (48, 20, 52, 19, 18), (68, 12, 48, 28, 20), (88, 6, 42, 26, 16), (102, 4, 36, 15, 10))), fur, (3, 12, 18, 19, ("li", "li_l"), "kl", 11), top="li_l", kissen="li_d"); saum(l, v, [(y, z) for z in (86, 70, 54) for y in (-8, 8, 24)], 17, ("li", "li_l", "li_d", "ma"), 21, (0, .2, -1), 5, .2); kt(l, (s * 70, 14, 46), (s * 68, -8, 88), 12, CY, .5); kt(l, (s * 66, 24, 36), (s * 74, 32, 48), 6, BL)
    for y, z0, z1, dy, r, k in ((-44, 176, 186, 30, 8, PI), (-46, 158, 164, 28, 8, PU), (-48, 140, 150, 26, 8, BL), (-46, 122, 136, 26, 9, CY), (-24, 108, 122, 28, 10, PU), (0, 102, 124, 26, 11, PU), (20, 98, 112, 20, 8, CY), (36, 92, 112, 24, 10, PU)): kt(q, (0, y - 6, z0 - 2), (0, y + dy, z1), r, k); [kt(q, (s * 13, y - 4, z0 - 6), (s * 24, y + dy * .7, z1 - 10), r * .65, (CY, PI, BL)[int(y) % 3]) for s in (1, -1)]
HT = pk.dicht(((-172, 191, 205, 13), (-162, 187, 208, 17), (-140, 187, 212, 20), (-120, 186, 221, 27), (-98, 184, 225, 29), (-82, 190, 218, 22)))
def _head():
    q, d = part("Head", (0, -92, 192), "Body"); pk.ybody(q, HT, fur, n=20, ex=.6, front="li_l", back="li_d"); pk.quader(q, -8, 8, -168, -146, 204, 212, "li_l"); pk.quader(q, -10, 10, -138, -104, 216, 228, "li_l")
    with grp(q):
        for s in (1, -1): pk._pillow0(q, (s * 8, -168, 203), (7, 9, 6), M["li_l"], (s * .2, -1, .2), ch=.3); pk.quader(q, s * 5, s * 10, -178, -174, 200, 205, "nas")
        pk._limb0(q, [(0, -108, 184, 20, 5), (0, -140, 186, 15, 3), (0, -166, 188, 11, 3)], M["mund"], .2, (0, 0, 1))
        for s in (1, -1):
            for x, y, L, r in ((9, -168, 12, 3.2), (4, -172, 8, 2.6), (13, -154, 10, 3), (15, -142, 9, 2.8), (17, -130, 8, 2.6)): pk.zahn(q, (s * x, y, 189), (s * x, y - 1, 189 - L), r)
    for s in (1, -1):
        blick(q, s, 21, 206, 8.5, 6.5, 4, .75, ("rimm", "glow", "hell", "hell"), "brow", 4, 6, (-.4, 0), glanz=False, hoch=2, rand=2.6)
        for a, b, r, k in (((12, -116, 220), (22, -100, 252), 8, PI), ((22, -104, 218), (34, -66, 240), 9, CY), ((26, -98, 210), (46, -44, 218), 9, PI), ((27, -96, 202), (46, -56, 204), 8, CY), ((26, -96, 194), (44, -54, 192), 8, BL), ((24, -98, 188), (38, -74, 178), 7, CY), ((14, -96, 220), (18, -60, 256), 9, PU), ((26, -112, 200), (42, -92, 212), 6, PI)): kt(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), r, k)
    kt(q, (0, -104, 220), (0, -52, 265), 14, CY); kt(q, (0, -124, 222), (0, -112, 246), 9, ("ha_l", "pu_l", "ha", "pu")); kt(q, (0, -140, 214), (0, -130, 226), 5, CY)
    j, dj = part("Jaw", (0, -98, 188), "Head")
    with grp(j):
        pk._limb0(j, [(0, -96, 180, 21, 9), (0, -116, 164, 19, 6), (0, -136, 155, 14, 5), (0, -144, 153, 11, 5)], M["ha"], .3, (0, 0, 1)); pk._limb0(j, [(0, -100, 182, 16, 3), (0, -138, 160, 10, 3)], M["mund"], .2, (0, 0, 1)); pk._limb0(j, [(0, -102, 185, 10, 4), (0, -120, 172, 10, 4), (0, -134, 165, 7, 3)], M["zunge"], .3, (0, 0, 1))
        for s in (1, -1):
            for x, y, z, L in ((8, -144, 157, 11), (3, -147, 157, 7), (12, -134, 161, 9), (15, -124, 166, 8), (17, -114, 171, 7)): pk.zahn(j, (s * x, y, z), (s * x, y - 2, z + L), 2.8)
def _tail():
    q, d = part("Tail", (0, 48, 76), "Body"); C = [(0, 44, 78, 24, 23), (0, 66, 60, 19, 19), (0, 100, 54, 16, 16), (0, 136, 60, 14, 14), (0, 162, 78, 12, 12), (0, 170, 100, 10, 10), (0, 158, 116, 8, 8)]; pk.tube(q, C, fur, 14, seed=3, cap1="li", ex=.75)
    for y, z, b, r, k in ((50, 96, (62, 118), 9, PU), (64, 80, (78, 100), 7, CY), (76, 72, (94, 96), 9, PU), (92, 68, (104, 82), 7, CY), (106, 68, (120, 90), 9, PU), (120, 72, (128, 84), 6, CY), (132, 74, (140, 90), 7, PU), (146, 82, (146, 98), 6, CY), (172, 88, (184, 96), 6, PU), (168, 108, (164, 130), 8, PI), (160, 114, (140, 100), 6, PI)): kt(q, (0, y, z - 4), (0, *b), r, k)
    kt(q, (0, 162, 112), (0, 122, 128), 11, CY)
def _wing():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 28, -46, 124), "Body"); P = lambda x, y, z: V((s * x, y, z)); SH, EL, WR = P(26, -46, 122), P(58, -4, 160), P(75, -26, 234); K = ("li_d", "li", "li_dd")
        F1 = [WR, P(108, 28, 226), P(134, 74, 196), P(150, 116, 136)]; F2 = [WR, P(92, 28, 186), P(101, 76, 116)]; F3 = [WR, P(66, 14, 178), P(58, 36, 122)]; F4 = P(24, -14, 104)
        strahl(q, [SH, EL], 11, 9, K); strahl(q, [EL, WR], 10, 9, K); strahl(q, F1, 8, 5, K, 15, "cy_d"); strahl(q, F2, 6, 4.5, K, 14, "cy_d"); strahl(q, F3, 5.5, 4.5, K, 14, "cy_d")
        A1 = ("m1", "m1", "m2", "m3", "m3", "m4", "m5", "m5", "m6"); feld(q, WR, F1[2], F1[3], .02, 8, 3, A1); feld(q, WR, F1[1], F1[2], 0, 6, 2, ("m1", "m1", "m2", "m2", "m3")); feld(q, WR, F1[3], F2[2], .2, 9, 5, A1); feld(q, WR, F2[2], F3[2], .18, 9, 4, A1); feld(q, EL, F3[2], F4, .1, 6, 3, ("m2", "m3", "m4", "m5", "m6")); feld(q, EL, WR.lerp(F3[2], .5), F3[2], 0, 4, 2, ("m1", "m2", "m3", "m4")); feld(q, EL, F4, SH, 0, 4, 2, ("m2", "m2", "m3"))
        pk._pillow0(q, tuple(WR + V((0, 0, 2))), (12, 13, 10), M["ma"], (0, -1, .1), ch=.3); kt(q, WR + V((0, 0, 4)), WR + V((-s * 20, -34, 4)), 10, PU); kt(q, WR + V((0, 6, 4)), WR + V((s * 4, 20, 14)), 7, PU); kt(q, WR + V((s * 8, -2, -2)), WR + V((s * 18, 4, -4)), 7, CY)
        for p, e, r, k in ((F1[1], (6, 6, 12), 7, CY), (F1[2], (12, 8, 10), 7, CY), (EL, (-6, 14, -12), 8, PU)): kt(q, p, p + V((s * e[0], e[1], e[2])), r, k)
        for F in (F1, F2, F3): e = V(F[-1]); u = (e - V(F[-2])).normalized(); kt(q, e - u * 14, e + u * 9, 6.5, BL)
STEPS = [("body", _body), ("head", _head), ("tail", _tail), ("wing", _wing)]
pk.main("Kristalldrache", "kristall-selten", 2, COL, FUR, STEPS, HERE, side_az=70, light=1.15, glow={"glow": .9, "hell": .8, "cy": .4, "cy_l": .35, "cy_d": .3, "pi": .25, "m5": .15, "m6": .15}, passform=dict(runden=2, far=22, keep=[("Head", .6), ("Jaw", .6), ("Leg", .4)], grob=("Wing",)), shots=[((0, -140, 195), 15, 6, 250), ((40, -40, 90), 75, 10, 380)])
