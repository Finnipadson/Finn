"""Rosenpfau - Bubble-Safari-Pet nach Konzepte/ansichten-rosenpfau.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(bl="#2C50C8", bl_l="#3F6CE4", bl_d="#1F3AA0", bl_h="#5488F4", hb="#6CB0F4", hb_l="#98D0FF", hb_d="#4C8CE4", pe="#7C8CE8", pe_l="#9CACF6", pe_d="#5C68CC", li="#5A44C0", li_d="#4432A0", te="#12A49C", te_l="#22C8BC", te_d="#0A7078", te_dd="#07505C", mi="#66DCC4", mi_l="#A4F2DC", gold="#FFB414", gold2="#FFCE3C", gold3="#DC8A0C", rahm="#3A0E3C", gem="#F050D0", gem_l="#FFA8F0", gem_d="#C82CA8",
           pink="#EC4C84", pink2="#D83470", pink_l="#FF7CA8", pink_d="#A81C50", na="#34345C", na_l="#4A4A78", na_d="#22223E", sn="#FFB81C", sn_l="#FFD04C", sn_d="#E0900E", eyew="#FFFFFF", iris="#3CB4F4", iris_d="#1C6CD0", eye="#101028", wim="#0E1030", nas="#8A4A10")
FUR = ("bl", "bl_l", "bl_d", "bl_h", "hb", "hb_l", "hb_d", "pe", "pe_l", "pe_d", "li", "li_d"); fur = pk.ton(("bl", 4), ("bl_l", 3), ("bl_d", 2)); li = pk.ton(("li", 2), ("li_d", 2))
BT = pk.dicht(((-104, 64, 100, 22), (-92, 50, 116, 34), (-64, 42, 122, 42), (-28, 42, 120, 45), (2, 50, 118, 40), (24, 62, 108, 28)))
def _body():
    q, d = part("Body", (0, -30, 80)); pk.ybody(q, BT, lambda i, j: li(i, j) if BT[min(i, len(BT) - 1)][0] > -8 else fur(i, j), n=22, ex=.82, front="bl_l", back="li"); pk.tube(q, [(0, -82, 100, 27, 24), (0, -76, 124, 20, 19), (0, -70, 146, 17, 17), (0, -68, 158, 18, 18)], fur, 16, seed=4)
    for r, z in enumerate((84, 72, 60, 50)):
        for k in range(5 - r % 2): x = (k - (4 - r % 2) / 2) * 15; h = pk.auf(q, "front", x, z); a = V(h[0]) + V((0, -1, 6)) if h else None; a and pk.feder(q, a, a + V((x * .004, .12, -1)) * 21, h[1], 18, (("bl_l", "bl", "bl_h", "bl_d")[(k + r) % 4],), 7, .2)
    for s in (1, -1):
        l, _ = part(f"Leg{LR(s)}", (s * 19, -42, 50), "Body"); pk.limb(l, [(s * 20, -46, 60, 17, 18), (s * 19, -44, 42, 14, 15), (s * 18, -42, 30, 11, 11)], lambda j: M[("bl", "bl_d")[j % 2]])
        with grp(l): pk.disc(l, (s * 18, -42, 25), (0, 0, 1), 13.5, 11, M["gold"], (0, 1, 0), 8); pk.disc(l, (s * 18, -42, 25), (0, 0, 1), 14.2, 4, M["gold2"], (0, 1, 0), 8); pk._limb0(l, [(s * 19, -42, 20, 11, 11), (s * 20, -44, 10, 12, 13)], M["na"]); pk.zehen(l, s * 24, -46, 9, 3, 13, 30, 18, ("na", "na_l"), None, 6, .14); pk._pillow0(l, (s * 23, -38, 8), (17, 15, 8), M["na_d"], ch=.3)
        # Fluegel: grosse Schulterplatten, darunter lange Federn schraeg nach hinten
        w_, _ = part(f"Wing{LR(s)}", (s * 42, -62, 104), "Body"); pk.ybody(w_, pk.dicht(((-84, 66, 98, 9, s * 39), (-62, 52, 108, 14, s * 44), (-34, 50, 108, 14, s * 45), (-10, 58, 100, 10, s * 42))), lambda i, j: M["bl_l" if (i + j) % 2 else "bl"], n=14, ex=.75, seed=4, front="bl_l", back="pe"); n = (s, -.35, .3)
        for k, (y, z, L, dy, dz, c) in enumerate(((-66, 72, 40, .5, -1, ("bl_l", "bl")), (-52, 66, 52, .62, -.9, ("bl_h", "bl_l")), (-40, 64, 60, .8, -.75, ("pe", "pe_l")), (-32, 70, 66, 1, -.62, ("pe_l", "pe")), (-28, 80, 64, 1, -.42, ("pe", "pe_l")), (-26, 90, 58, 1, -.22, ("hb", "pe_l")), (-28, 100, 50, 1, -.05, ("hb_d", "hb")))): a = V((s * (55 - k * .5), y, z)); pk.feder(w_, a, a + V((s * .16, dy, dz)).normalized() * L, n, 19, c, 8, .12)
        for y, z, L, w, dy, dz, c in ((-72, 92, 26, 20, .5, -1, "hb_d"), (-60, 104, 26, 20, .7, -.6, "hb_l"), (-44, 108, 26, 20, 1, -.4, "hb"), (-58, 88, 28, 20, .7, -.8, "hb"), (-44, 92, 28, 20, .9, -.6, "hb_l"), (-30, 100, 26, 18, 1, -.3, "hb_d"), (-74, 76, 24, 18, .5, -1, "bl_h")): a = V((s * (59 - (z - 76) * .22), y, z)); pk.feder(w_, a, a + V((s * .24, dy, dz)).normalized() * L, n, w, (c,), 8, .25)
    P_ = [((0, -104, 100), (0, -1, .15), 18, ((-1, -.6), (1, -.6), (0, -1))), ] + [((s * x, y, z), (s * nx, ny, .3), r, b) for s in (1, -1) for x, y, z, nx, ny, r, b in ((25, -96, 112, .5, -1, 14.5, ((-1, -.8), (1, -.8))), (33, -76, 120, 1, -.5, 13, ((1, -.6), (-1, -.7))), (27, -54, 125, .9, .3, 11.5, ((1, -.5), (-1, -.8))))]
    for k, (p, n, r, b) in enumerate(P_): rose(q, haft(q, p, n, 14) + V(n).normalized() * 2, n, r, k * .7, b)
HT = pk.dicht(((-98, 152, 180, 17), (-90, 145, 190, 26), (-70, 142, 197, 30), (-50, 144, 197, 30), (-38, 152, 188, 22)))
def _head():
    q, d = part("Head", (0, -68, 146), "Body"); pk.ybody(q, HT, fur, n=20, ex=.72, front="bl_l", back="bl_d"); pk.quader(q, -8, 8, -98, -80, 176, 190, "bl_h", n=(0, -1, .4))
    with grp(q): pk.bp.hexa(q, [p3(-10, -92, 156), p3(10, -92, 156), p3(8, -92, 174), p3(-8, -92, 174)], [p3(-7, -106, 154), p3(7, -106, 154), p3(5, -104, 169), p3(-5, -104, 169)], M["sn"]); pk.bp.hexa(q, [p3(-7, -105.5, 154), p3(7, -105.5, 154), p3(5, -103.5, 169), p3(-5, -103.5, 169)], [p3(-2, -118, 148), p3(2, -118, 148), p3(2, -117, 155), p3(-2, -117, 155)], M["sn_l"]); pk._limb0(q, [(0, -90, 153, 8, 4), (0, -106, 150, 5, 3)], M["sn_d"], .3, (0, 0, 1)); [pk.quader(q, s * 3, s * 5.5, -106.5, -103, 163, 166, "nas") for s in (1, -1)]
    for s in (1, -1): klarauge(q, s, 19, 167, 9.5, 11, .42, lid=None)
    for k, (x, y, z, r, n, b) in enumerate(((0, -84, 203, 17, (0, -.9, .6), ((-1, -.5), (1, -.5))), (26, -76, 198, 13.5, (.7, -1, .4), ((1, -.6), (-1, -.9))), (-26, -76, 198, 13.5, (-.7, -1, .4), ((-1, -.6), (1, -.9))), (32, -54, 199, 13, (1, -.2, .5), ((1, -.6), (-1, -.6))), (-32, -54, 199, 13, (-1, -.2, .5), ((-1, -.6), (1, -.6))), (24, -34, 196, 12, (.8, 1, .4), ((1, -.6), (-1, -.7))), (-24, -34, 196, 12, (-.8, 1, .4), ((1, -.6), (-1, -.7))), (0, -32, 200, 12, (0, 1, .5), ((1, -.6), (-1, -.6))))): rose(q, (x, y, z), n, r, k * .9, b)
    for x, y, x1, y1, z1, w, c in ((0, -58, 0, -56, 246, 17, ("bl_l", "hb_d", "hb")), (7, -56, 24, -42, 238, 16, ("bl", "hb_d", "hb_l")), (-7, -56, -24, -42, 238, 16, ("bl", "hb_d", "hb_l")), (0, -50, 0, -28, 238, 16, ("bl_d", "bl_h", "hb"))): pk.feder(q, (x, y, 198), (x1, y1, z1), (0, -1, .2), w, c, 9, .6)
def _tail():
    q, d = part("Tail", (0, 20, 86), "Body"); W = lambda t: 8 + 16 * min(1, max(0, (t - .15) / .55))
    F = [(0, 285, 52, 253), (56, 262, 53, 234), (103, 226, 55, 203), (132, 175, 48, 160), (137, 114, 40, 112), (112, 60, 26, 71)]
    def fed(x, z, y, k, kurz=1.0, hint=0):
        A = V((x * .06, 20 + hint, 86 + (z - 86) * .05)); B = V((x, y + hint, z)); u = (B - A).normalized(); L = (B - A).length * kurz; n = V((-x * .0016, -1, .1)); n = (n - u * n.dot(u)).normalized(); s_ = u.cross(n); P = lambda t, a, e: p3(*(A + u * L * t + s_ * a + n * e))
        if hint:
            pk.bp.loft(q, [[P(t, -w, 0), P(t, 0, 3), P(t, w, 0), P(t, 0, -3)] for t, w in ((0, 6), (.6, 15), (.9, 13), (1, 2))], M["te_dd" if k % 2 else "te_d"]); return
        T_ = (0, .3, .55, .78, .92, 1); H = (7, 13, 19, 25, 21, 2)
        for i in range(5):
            t0, t1, w0, w1 = T_[i] + .002, T_[i + 1] - .002, H[i], H[i + 1]; c = (("te_d", "te_dd"), ("te", "te_d"), ("te", "te_l"), ("mi", "te_l"), ("mi_l", "mi"))[i]
            for sg, key in ((-1, c[0]), (1, c[1])): pk.bp.hexa(q, [P(t0, 0, -3.5), P(t0, sg * w0, -1.5), P(t0, sg * w0, 1), P(t0, 0, 4.5)], [P(t1, 0, -3.5), P(t1, sg * w1, -1.5), P(t1, sg * w1, 1), P(t1, 0, 4.5)], M[key if k % 2 == 0 or i > 2 else c[(c.index(key) + 1) % 2]])
        m = .80; HX = lambda f, g, e: [P(m + b * g / L, a * f, e) for a, b in ((0, -21), (15, -10), (15, 9), (0, 21), (-15, 9), (-15, -10))]
        with grp(q):
            for sg in (1, -1):
                if sg > 0: pk.bp.loft(q, [HX(1, 1, 2), HX(1, 1, 6.5), HX(.9, .9, 8.5)], M["gold"]); pk.bp.loft(q, [HX(.72, .72, 6), HX(.72, .72, 9)], M["rahm"])
                else: pk.bp.loft(q, [HX(.62, .62, -2), HX(.55, .55, -5)], M["mi"])
            G, C = HX(.6, .62, 8.5), HX(.26, .28, 13.5)
            for i in range(6): j = (i + 1) % 6; c_ = P(m, 0, 8.5); pk.bp.hexa(q, [G[i], G[j], c_, c_ + (G[i] - c_) * .01], [C[i], C[j], P(m, 0, 13.6), P(m, .1, 13.6)], M[("gem", "gem_l", "gem_d", "gem", "gem_l", "gem")[i]])
    for k, (x, z, y, ez) in enumerate(F):
        for s in ((1, -1) if x else (1,)): fed(s * x, z, y, k)
    for k, (x, z, y) in enumerate(((28, 262, 52), (80, 236, 54), (118, 196, 50), (134, 142, 44), (124, 84, 32), (86, 44, 20))):
        for s in (1, -1): fed(s * x, z, y, k, .8, 7)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Rosenpfau", "rosenpfau", 0, COL, FUR, STEPS, HERE, side_az=70, light=1.15, glow={"gem": .3, "gem_l": .3}, passform=dict(runden=2, far=24, keep=[("Head", .6)], grob=("Tail",)), shots=[((0, -100, 170), 10, 6, 230), ((40, 0, 100), 75, 10, 330)])
