"""Polarfuchs - Bubble-Safari-Pet nach Konzepte/ansichten-schnee.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(we="#F2F4FF", we_l="#FFFFFF", we_d="#D6DCF4", la="#B4C4EC", la_d="#8CA4DE", bl="#6A8CD8", bl_d="#4A68B4", nav="#33456F", fu="#4E6CA8", fu_l="#6484C0", ice="#74C8F8", ice_l="#BEECFF", ice_d="#4498EE", nose="#262838", rimm="#141828", yel="#48D4F4", yel_h="#1C9CD8", eye="#0E1420", shine="#FFFFFF", brow="#6484C8", mund="#3C4460")
FUR = ("we", "we_l", "we_d", "la", "la_d", "bl", "bl_d", "nav"); we = pk.ton(("we", 3), ("we_l", 3), ("we_d", 2)); la = pk.ton(("la", 2), ("la_d", 1), ("we_d", 2)); W = ("we_l", "we", "we_d", "we"); B = ("la", "la_d", "we_d")
BT = pk.dicht(((-76, 62, 108, 34), (-62, 50, 124, 46), (-34, 46, 144, 50), (4, 60, 150, 50), (36, 62, 144, 48), (62, 66, 128, 36)))
def _body():
    q, d = part("Body", (0, 0, 95)); pk.ybody(q, BT, lambda i, j: la(i, j) if math.sin(math.radians(pk.ang(j, 24))) < -.7 or math.sin(math.radians(pk.ang(j, 24))) > .9 else we(i, j), n=24, ex=.78, front="we", back="we_d")
    for r, (z, w, y) in enumerate(((104, 34, -84), (92, 36, -88), (79, 32, -84), (67, 24, -76), (56, 13, -66))):
        m = (6, 6, 5, 4, 2)[r]
        for k in range(m): x = (k / (m - 1) - .5) * 2 * w; pk.feder(q, (x, y + abs(x) * .3, z + 10), (x * .9, y - 2 + abs(x) * .3, z - 14), (x * .02, -1, .1), 16, (W[(k + r) % 4],), 7, .3)
    for v in ("left", "right"): saum(q, v, [(y, z) for z in (138, 122, 106) for y in (-50, -34, -16, 2, 20, 38)], 17, W + ("la",), 20, (0, 1, -.35), 5, .4); saum(q, v, [(y, z) for z in (84, 70) for y in (-14, 0, 14)], 16, B + ("bl",), 20, (0, .7, -.7), 5, .3)
    saum(q, "top", [(x, y) for y in (-44, -26, -8, 10, 28, 46) for x in (-30, -15, 0, 15, 30)], 16, ("la", "we", "la_d", "we_d"), 21, (0, 1, 0), 5, .35)
    for x, y, h, r, dy, dx in ((0, -34, 30, 12, .5, 0), (-10, -18, 26, 10, .5, -.2), (10, -20, 24, 10, .4, .25), (0, 4, 52, 17, .55, 0), (-12, 14, 30, 11, .6, -.3), (13, 12, 32, 11, .6, .3), (0, 34, 36, 14, .7, .05), (-11, 44, 22, 9, .8, -.3), (11, 46, 22, 9, .8, .3), (0, 58, 24, 10, 1, 0)): z = pk.auf(q, "top", x, y)[0][2]; kri(q, (x, y, z - 6), (dx, dy, 1), h, r, EIS)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        l, _ = bein(s, True, pk.dicht(((12, -52, 36, 15, 16), (30, -48, 36, 14, 16), (52, -42, 38, 17, 18), (78, -38, 42, 22, 19), (104, -36, 40, 22, 15))), we, (4, 9.5, 14, 19, ("fu", "fu_l")), top="we", kissen="fu"); saum(l, v, [(y - 38, z) for z in (100, 84, 68) for y in (-14, 0, 13)], 15, W + ("la",), 20, (0, .2, -1), 5, .35); saum(l, "front", [(s * x, z) for z in (92, 76, 60) for x in (30, 44)], 14, W, 19, (0, 0, -1), 5, .35); pk.fleck(l, "front", s * 38, 26, 14, 8, "la_d", 3); pk.fleck(l, v, -48, 28, 14, 9, "bl", 3)
        l, _ = bein(s, False, pk.dicht(((12, 48, 38, 15, 16), (30, 50, 38, 14, 16), (50, 44, 39, 19, 18), (76, 34, 40, 27, 19), (106, 32, 36, 24, 14))), we, (4, 9.5, 14, 19, ("fu", "fu_l")), top="we", kissen="fu"); saum(l, v, [(y + 34, z) for z in (108, 92, 76) for y in (-18, -4, 10, 22)], 16, W + ("we_l",), 21, (0, .35, -1), 5, .35); pk.fleck(l, v, 52, 28, 14, 9, "la_d", 3)
HT = pk.dicht(((-104, 96, 124, 22), (-94, 92, 142, 38), (-78, 90, 160, 50), (-58, 92, 172, 54), (-38, 98, 170, 48)))
def _head():
    q, d = part("Head", (0, -50, 115), "Body"); pk.ybody(q, HT, we, n=24, ex=.7, front="we_l", back="la")
    with grp(q):
        pk._limb0(q, [(0, -94, 116, 21, 17), (0, -112, 111, 15, 12), (0, -128, 108, 11, 9)], M["we_l"], .3, (0, 0, 1)); pk._limb0(q, [(0, -94, 131, 11, 5), (0, -114, 122, 8, 4), (0, -126, 116, 7, 3)], M["we_d"], .3, (0, 0, 1)); pk._pillow0(q, (0, -134, 109), (10, 8, 6.5), M["nose"], ch=.35); pk._pillow0(q, (0, -134, 102), (4, 5, 4), M["nose"], ch=.35)
        for s in (1, -1): pk._limb0(q, [(0, -132, 98, 1.4), (s * 8, -130, 97, 1.4), (s * 13, -114, 98, 1.4), (s * 19, -100, 103, 1.2)], M["mund"], .2)
    for s in (1, -1):
        blick(q, s, 24, 128, 10, 9.5, 4, .5, ("rimm", "yel", "eye", "shine"), "brow", 8, 8, (-.7, .2), hoch=1, rand=2.2, yel2="yel_h"); pk.fleck(q, "front", s * 14, 116, 7, 10, "ice", 3)
        backen(q, s, [(44, -82, 112), (50, -66, 106), (52, -50, 112), (38, -84, 102), (44, -66, 96), (46, -48, 100), (50, -64, 122), (54, -48, 126), (36, -70, 90)], ("we_l", "we", "we_d", "we_l"), 30, 16, d=(.72, .62, -.15), tip=.08); backen(q, s, [(52, -58, 138), (52, -44, 146), (50, -56, 152), (46, -44, 162), (52, -36, 118), (50, -34, 134)], ("la", "la_d", "we_d", "la"), 27, 15, d=(.75, .65, .12), tip=.08)
        e, _ = part(f"Ear{LR(s)}", (s * 36, -54, 164), "Head"); ohr(e, (s * 35, -60, 154), (s * 57, -46, 216), (s * .35, -1, .1), 54, 13, ("la_d", "bl", "la"), ("nav", "nav", "nav"), rows=9, shape=((0, 1), (.25, .95), (.5, .7), (.75, .38), (1, .1)), seed=3 + s, rimw=.2)
        for x, z, dx, L in ((30, 162, .15, 17), (39, 160, .2, 19), (47, 163, .1, 15), (36, 170, .2, 15)):
            h = pk.auf(e, "front", s * x, z)
            if h: a = V(h[0]) + V((0, -3, 0)); pk.feder(e, a, a + V((s * dx, -.05, 1)).normalized() * L, (s * .3, -1, .1), 9, ("we_l", "we"), 5, .1)
    saum(q, "front", [(x, z) for z, xs in ((144, (-8, 8)), (154, (-16, 0, 16)), (164, (-24, -8, 8, 24))) for x in xs], 14, ("we_l", "we", "we_d"), 19, (0, .5, 1), 5, .3); kri(q, (0, -76, 168), (0, .25, 1), 22, 8, EIS); saum(q, "back", [(x, z) for z in (162, 148, 134, 120, 108) for x in (-36, -18, 0, 18, 36)], 17, B + W, 22, (0, .4, -1), 6, .3); saum(q, "top", [(x, y) for y in (-74, -60, -46) for x in (-24, -8, 8, 24)], 15, ("we", "la", "we_d"), 21, (0, 1, 0), 5, .3)
def _tail():
    q, d = part("Tail", (0, 58, 104), "Body"); C = [(0, 50, 106, 15, 15), (0, 68, 92, 23, 23), (0, 92, 82, 32, 32), (0, 114, 96, 34, 34), (0, 122, 122, 25, 26), (0, 118, 142, 13, 14)]
    pk.tube(q, C, lambda i, j: we(i, j) if i > 3 or (i + j) % 3 else la(i, j), 18, seed=3, cap1="we_d", ex=.9)
    for v in ("left", "right"):
        for z0, ys, ks in ((54, (78, 94, 110), ("bl", "bl_d", "la_d")), (66, (66, 82, 98, 114, 128), ("bl", "la_d", "la")), (80, (60, 76, 92, 108, 124), ("we", "la", "we_d")), (96, (66, 80, 96, 112, 128), ("we_l", "we", "we_d")), (112, (92, 106, 120, 132), ("we_l", "we_d", "la")), (126, (102, 114, 126), ("we", "la", "we_l"))): saum(q, v, [(y, z0) for y in ys], 17, ks, 24, (0, .75, .55), 6, .15)
    saum(q, "back", [(x, z) for z in (72, 88, 104, 120) for x in (-24, -8, 8, 24)], 17, ("we_l", "la", "we", "we_d"), 24, (0, .3, 1), 6, .15)
    for x, y, z, L in ((14, 74, 122, 30), (-12, 80, 124, 32), (0, 70, 118, 28), (18, 92, 112, 24), (-20, 96, 110, 24)): a = V((x, y, z)); kri(q, a, (x * .01, -.1, 1), L, 8, EIS)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Polarfuchs", "schnee", 2, COL, FUR, STEPS, HERE, side_az=72, light=1.0, passform=dict(runden=2, far=24, keep=[("Head", .6), ("Ear", .35)]), shots=[((0, -80, 135), 10, 6, 240), ((0, 40, 110), 80, 10, 280)])
