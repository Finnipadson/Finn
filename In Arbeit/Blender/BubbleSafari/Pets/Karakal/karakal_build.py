"""Karakal - Bubble-Safari-Pet nach Konzepte/ansichten-karakal.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(weiss_="#FFF6EA", tooth="#FFFFFF", mund="#5A2020", zunge="#E8787C", glow="#FFB01E", hell="#FFF0A0", brow="#C89058", ta="#E8B97E", ta_l="#F8D29C", ta_d="#CE9A62", ta_dd="#B07E4C", br="#7A4A34", br_l="#94604A", br_d="#5C3626", br_dd="#40261C", gold="#F2A81E", gold2="#FFC63C", gold3="#CC8414", rahm="#3A2214", or_="#FF9A1E", or_l="#FFC844", or_d="#E8741A", tk="#18C2B4", tk_l="#7EF2E2", tk_d="#0E8E8C", te="#146C6C", te_l="#1E8C88", te_d="#0E5054", dunk="#2E2028", dunk_l="#44323A", ohr_="#F0B49C", ohr_d="#D8927C", ohr_h="#FFD0BC", nase="#3A2226", rimm="#2A1812", shine="#FFFFFF")
FUR = ("ta", "ta_l", "ta_d", "br", "br_l", "br_d"); ta = pk.ton(("ta", 3), ("ta_l", 2), ("ta_d", 2)); br = pk.ton(("br", 3), ("br_l", 2), ("br_d", 2)); OR = ("or_l", "or_", "or_d", "or_"); TK = ("tk_l", "tk", "tk_d", "tk"); TA = ("ta", "ta_l", "ta_d")
BT = pk.dicht(((-116, 104, 176, 32), (-94, 88, 188, 44), (-52, 94, 186, 50), (0, 104, 190, 48), (46, 106, 184, 46), (86, 108, 170, 38), (112, 116, 156, 24)))
def _body():
    q, d = part("Body", (0, 0, 135)); pk.ybody(q, BT, lambda i, j: ta(i, j) if BT[min(i, len(BT) - 1)][0] < -60 and math.sin(math.radians(pk.ang(j, 22))) < .2 else br(i, j), n=22, ex=.75, front="ta", back="br"); pk.tube(q, [(0, -92, 138, 40, 40), (0, -112, 152, 38, 38), (0, -132, 166, 36, 34)], lambda i, j: br(i, j), 18, seed=5)
    TP = (("ta_l", "ta"), ("ta", "ta_d"), ("br_l", "br"), ("ta_l", "ta_d")); BP = (("br", "br_d"), ("ta", "ta_d"), ("br_l", "br"))
    for v in ("left", "right"):                                                                      # Fellplatten: gross, spitz, nach hinten unten
        for r, (z, Y, L, KS) in enumerate(((112, range(-24, 60, 24), 30, BP), (132, range(-34, 84, 26), 36, TP), (152, range(-46, 96, 26), 38, BP), (170, range(-60, 100, 26), 38, TP))): fell(q, v, [(y + r % 2 * 10, z) for y in Y], 32, KS, L, (1, -.6), 7)
    for y in range(84, -90, -18): fell(q, "top", [(x + (y // 18 % 2) * 9, y) for x in (-26, -9, 9, 26)], 26, TP, 30, (0, 1), 6)
    for r, z in enumerate((92, 106, 120)): fell(q, "front", [((k - (1 + r) / 2) * 20, z) for k in range(2 + r)], 28, TP[:2] + TP[3:], 32, (0, -1), 7)
    f = lambda a: (math.cos(math.radians(a)) * 48, -112 + math.sin(math.radians(a)) * 29, 150 + math.sin(math.radians(a)) * 38); reif(q, f, (0, .82, -.57), 26, ((0, 7, 4, ("te", "te_l", "te", "te_d")), (-10, 4, 6, ("gold", "gold2")), (10, 4, 6, ("gold2", "gold"))))
    raute(q, (0, -146, 106), (0, -1, -.05), 17, 21, haften=False)
    for s in (1, -1):
        for a in (-52, -28): p = V(f(a)); p = V((s * p.x, p.y - 6, p.z - 8)); pk.bp.loft(q, [[tuple(p3(*(p + V((e * i, e * j, zz))))) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for e, zz in ((2.5, 2), (3.5, -6), (5.5, -18))], M["gold"])
        # Schulterplatte mit Goldkante
        for (y, z, L, w, c) in ((-66, 176, 58, 34, "ta_l"), (-76, 152, 46, 32, "ta"), (-52, 148, 44, 30, "br_l")): a = haft(q, (s * 52, y, z), (s, 0, .3), 60) + V((s * 5, 0, 0)); b = a + V((s * 6, .72 * L, -.72 * L)); spitz(q, a - V((s * 2, 0, 3)), b + V((0, 4, -5)), (s, 0, .4), w + 8, ("gold2", "gold"), 8); spitz(q, a + V((s * 2, 0, 0)), b, (s, 0, .4), w, (c, "br" if c == "br_l" else "ta_d"), 12)
        l, _ = bein(s, True, pk.dicht(((14, -90, 66, 21, 23), (32, -84, 63, 16, 19), (52, -78, 61, 16, 19), (72, -70, 59, 20, 22), (98, -64, 53, 23, 24), (126, -62, 50, 25, 19), (150, -62, 44, 22, 11))), br, (4, 11.5, 20, 25, ("ta", "ta_l")), top="br", kissen="ta_d"); pranke(l, s, 66, -114, 4, 11.5); v = "left" if s > 0 else "right"
        for vv, U in (("front", [s * x for x in (48, 60, 72)]), (v, (-86, -72, -58, -44))): [fell(l, vv, [(u, z) for u in U], 25, TP, 34, (.05, -1), 7) for z in (92, 114)]
        g = lambda y, z, r, x=62: lambda a: (s * x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * (r - 1), z - 4 * max(0, -math.sin(math.radians(a))) ** 2)
        reif(l, g(-80, 47, 21), (0, .3, 1), 14, ((0, 7, 3, ("te", "te_l")), (8, 2.8, 5, ("gold", "gold2")), (-8, 2.8, 5, ("gold2", "gold"))))
        l, _ = bein(s, False, pk.dicht(((14, 88, 62, 21, 22), (32, 96, 60, 16, 18), (54, 98, 58, 17, 18), (76, 88, 57, 22, 20), (100, 74, 51, 25, 24), (128, 66, 48, 27, 22), (152, 66, 42, 23, 12))), br, (4, 11.5, 18, 25, ("ta", "ta_l")), top="br", kissen="ta_d"); pranke(l, s, 62, 66, 4, 11.5)
        [fell(l, v, [(y, z) for y in Y], 27, KS, 32, (.4, -1), 7) for z, Y, KS in ((78, (80, 98), TP), (94, (64, 82, 100), TP[:2]), (112, (50, 68, 86), BP))]; [fell(l, "front", [(s * x, z) for x in (42, 58)], 24, TP, 30, (0, -1), 7) for z in (82, 104)]; reif(l, g(97, 48, 20, 59), (0, -.25, 1), 14, ((0, 6, 3, ("te", "te_l")), (7, 2.8, 5, ("gold", "gold2")), (-7, 2.8, 5, ("gold2", "gold"))))
        raute(l, (s * 76, 74, 136), (s, .05, .25), 25, 33, ("tk", "tk_d", "te_l", "tk"), rand=.26, th=4)
    for y, h, r, dy in ((-74, 28, 9, .5), (-52, 12, 6, .5), (-38, 42, 14, .55), (-14, 12, 6, .5), (8, 46, 16, .5), (32, 14, 7, .5), (46, 26, 9, .6), (72, 38, 13, .65), (98, 28, 10, .8)): z = pk.auf(q, "top", 0, y)[0][2]; kri(q, (0, y - 5, z + 1), (0, dy, 1), h * 1.08, r * 1.1, OR)
HT = pk.dicht(((-184, 158, 184, 26), (-172, 150, 202, 42), (-152, 146, 210, 50), (-126, 146, 206, 48), (-112, 154, 196, 36)))
def _head():
    q, d = part("Head", (0, -124, 168), "Body"); pk.ybody(q, HT, ta, n=22, ex=.68, front="ta", back="br"); pk.quader(q, -10, 10, -196, -170, 172, 192, "ta_l", n=(0, -1, .5))
    with grp(q):
        pk._limb0(q, [(0, -176, 164, 22, 11), (0, -194, 163, 16, 9)], M["ta"], .3, (0, 0, 1)); pk.bp.loft(q, [[p3(x, -205, z) for x, z in ((-9, 172), (9, 172), (3, 163), (-3, 163))], [p3(x * .8, -211, z) for x, z in ((-9, 171), (9, 171), (3, 164), (-3, 164))]], M["nase"]); pk._limb0(q, [(0, -160, 152, 24, 4), (0, -194, 153, 14, 3)], M["mund"], .2, (0, 0, 1))
        for s in (1, -1):
            pk._pillow0(q, (s * 10, -198, 160), (10, 12, 6.5), M["weiss_"], (s * .3, -1, 0), ch=.3)
            for x, y, L, r in ((12, -202, 13, 3.2), (4, -207, 5, 2), (18, -188, 7, 2.4), (20, -176, 6, 2.2)): pk.zahn(q, (s * x, y, 154), (s * x, y, 154 - L), r)
    for s in (1, -1):
        mandel(q, s, 23, -188, 180, 12, 4.6, .38)
        with grp(q):
            for a, b, w, key, e in (((7, 187), (44, 199), 9, "ta_l", 6), ((12, 184), (44, 193), 2.6, "dunk", 3)): pk.bp.hexa(q, [p3(s * a[0], -186, a[1]), p3(s * b[0], -168, b[1]), p3(s * b[0], -168, b[1] + w * .6), p3(s * a[0], -186, a[1] + w)], [p3(s * a[0], -192 - e, a[1]), p3(s * b[0], -178 - e, b[1]), p3(s * b[0], -178 - e, b[1] + w * .6), p3(s * a[0], -192 - e, a[1] + w)], M[key])
        pk.ader(q, "front", [(s * 12, 175), (s * 22, 171), (s * 34, 172), (s * 46, 180)], "dunk", 3, 3); pk.ader(q, "front", [(s * 24, 170), (s * 27, 161)], "dunk", 2.6, 3); pk.ader(q, "left" if s > 0 else "right", [(-168, 176), (-154, 176), (-140, 184)], "dunk", 4.5, 3)
        backen(q, s, [(40, -168, 178), (46, -156, 170), (42, -166, 160), (47, -148, 158), (40, -160, 148), (48, -136, 176), (49, -132, 164), (46, -134, 150), (44, -146, 190), (36, -152, 142)], ("ta_l", "ta", "ta_d", "ta"), 36, 22, d=(.42, .85, -.4), tip=.04, th=8)
        e, _ = part(f"Ear{LR(s)}", (s * 32, -138, 200), "Head"); katzenohr(e, (s * 30, -146, 190), (s * 41, -132, 262), (s * .4, -1, .05), 44, 16, ("br_d", "br_dd", "br_d", "br"), ("ohr_", "ohr_d", "ohr_h"), ((0, .8), (.28, 1), (1, .2)), .26); pk._limb0(e, [(s * 21, -147, 206, 4), (s * 27, -141, 232, 4), (s * 36, -135, 252, 4)], M["ta"], .2)
        pk.disc(e, (s * 41, -130, 258), (s * .15, .1, 1), 9, 10, M["gold"], (0, 1, 0), 8)
        for k in range(7):                                                                          # Pinsel: gebogene Straehnen nach aussen hinten
            t = k / 6; X, Y, Z = 60 + 20 * t, -124 + 24 * t, 246 + 14 * math.sin(t * 3.1); P_ = [(s * 41, -130, 262), (s * (45 + 5 * t), -128 + 3 * t, 272 + (k % 3) * 3), (s * (54 + 11 * t), -122 + 12 * t, 277 + (k % 3) * 2 - 2 * t), (s * X, Y, Z + 12 - 8 * t)]
            for a, b, r in zip(P_, P_[1:], (4, 3.4, 2.8)): pk._limb0(e, [(*a, r), (*b, r * .75)], M[("dunk", "dunk_l")[k % 2]], .2)
        pk._limb0(e, [(s * 80, -99, 258, 2.6), (s * 80, -98, 250, 2.6)], M["gold"], .2); kt(e, (s * 80, -98, 254), (s * 80, -98, 222), 7.5, TK, .38)
    raute(q, (0, -186, 205), (0, -1, .75), 14, 21, OR, haften=False); 
    j, dj = part("Jaw", (0, -152, 150), "Head")
    with grp(j):
        pk._limb0(j, [(0, -152, 140, 27, 10), (0, -172, 130, 20, 8), (0, -188, 123, 13, 6)], M["ta_l"], .3, (0, 0, 1)); pk._limb0(j, [(0, -156, 147, 20, 3), (0, -188, 129, 11, 3)], M["mund"], .2, (0, 0, 1)); pk._limb0(j, [(0, -158, 151, 12, 4), (0, -172, 142, 11, 4), (0, -184, 135, 7, 3)], M["zunge"], .3, (0, 0, 1))
        for s in (1, -1):
            for x, y, z, L, r in ((9, -190, 127, 11, 3), (3, -193, 127, 5, 2), (14, -180, 132, 6, 2.2)): pk.zahn(j, (s * x, y, z), (s * x, y - 1, z + L), r)
        for x in (-11, 11, 0): pk.feder(j, (x, -164, 130), (x * .7, -178, 115 - (x == 0) * 3), (0, -1, -.3), 16, ("ta",), 7, .05)
def _tail():
    q, d = part("Tail", (0, 110, 144), "Body"); P_ = [(0, 104, 146, 19), (0, 124, 128, 17), (0, 146, 114, 15), (0, 166, 109, 13.5), (0, 184, 112, 12)]
    for k, (a, b) in enumerate(zip(P_, P_[1:])):
        for i in range(2): p, e = V(a[:3]).lerp(V(b[:3]), i / 2), V(a[:3]).lerp(V(b[:3]), (i + .98) / 2); r = a[3] - i * .8; pk._limb0(q, [(*p, r * .9), (*p.lerp(e, .75), r), (*e, r * .86)], M[("br", "ta_d", "br_l")[(k * 2 + i) % 3]], .3, (1, 0, 0))
    for y, z, h, r in ((118, 146, 24, 9), (132, 132, 20, 8), (146, 124, 16, 7), (158, 120, 12, 5)): kri(q, (0, y, z - 4), (0, .7, 1), h, r, OR)
    pk._limb0(q, [(0, 182, 112, 15), (0, 190, 114, 17), (0, 196, 116, 15)], M["gold"], .3, (1, 0, 0)); kt(q, (0, 188, 114), (0, 222, 122), 15, ("gold2", "gold", "gold3", "gold"), .3)
    for s in (1, -1): raute(q, (s * 11, 201, 117), (s, .2, 0), 9, 12, TK, up=(0, 1, .2), haften=False, rand=.2)
STEPS = [("body", _body), ("head", _head), ("tail", _tail)]
pk.main("Karakal", "karakal", 0, COL, FUR, STEPS, HERE, side_az=75, light=1.1, glow={"glow": .9, "hell": .8, "or_": .2, "or_l": .2, "tk": .25, "tk_l": .25}, passform=dict(runden=2, far=22, keep=[("Head", .6), ("Jaw", .6), ("Leg", .5), ("Ear", .5)]), shots=[((0, -170, 175), 15, 6, 260), ((40, 0, 135), 80, 10, 400)])
