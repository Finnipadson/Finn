"""Schneeeule - Bubble-Safari-Pet nach Konzepte/ansichten-schnee.webp Zeile 2 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(we="#F4F4FF", we_l="#FFFFFF", we_d="#D8DAF0", la="#B8BCE0", la_l="#CCD0EE", la_d="#969CCA", dk="#5E6694", dk_l="#767EAC", ice="#8CCCF8", ice_l="#C0E8FF", ice_d="#5CA8F0", schn="#343850", schn_l="#4A5070", tal="#5C5258", tal_l="#786C70", tal_d="#403A42", rimm="#14141E", yel="#FFCC1E", yel_h="#FF9E0E", eye="#120C08", shine="#FFFFFF", brow="#4A5284")
FUR = ("we", "we_l", "we_d", "la", "la_l", "la_d", "dk", "dk_l"); we = pk.ton(("we", 3), ("we_l", 2), ("we_d", 2)); la = pk.ton(("la", 2), ("la_l", 2), ("la_d", 1), ("we_d", 1))
BT = pk.dicht(((26, -30, 26, 32), (40, -44, 36, 46), (66, -54, 42, 54), (92, -56, 42, 56), (116, -54, 40, 52), (128, -46, 36, 46)))
def _body():
    q, d = part("Body", (0, 0, 80)); pk.zbody(q, BT, lambda i, j: la(i, j), n=24, ex=.8, seed=3, top="we", bottom="la")
    for r, (z, w, ks, L) in enumerate(((42, 34, ("la_d", "la", "la_l"), 20), (54, 42, ("la", "la_l", "la_d"), 22), (66, 46, ("ice", "la_l", "ice_l", "la"), 22), (78, 46, ("ice", "ice_l", "ice_d"), 24), (90, 44, ("ice_l", "we", "ice", "we_d"), 24), (102, 42, ("we_l", "we"), 26), (114, 40, ("we_l", "we", "we_d"), 26), (124, 38, ("we_l", "we"), 24))):
        m = 7
        for k in range(m):
            x = (k / (m - 1) - .5) * 2 * w + (3 if r % 2 else -3); h = pk.auf(q, "front", max(-w, min(w, x)), z)
            if h: a = V(h[0]) + V((0, -2, 3)); key = ks[(k + r) % len(ks)]; v_ = z - 66 - abs(x) * .8; key = ("we_l", "we")[k % 2] if v_ > 0 else ("ice_l", "ice")[(k + r) % 2] if v_ > -25 else ("la", "la_l", "la_d", "we_d")[(k + r) % 4]; pk.feder(q, a, a + V((x * .003, -.12, -1)) * L, h[1], 15, (key,), 6, .22)
    for v in ("back",): saum(q, v, [(x, z) for z in (122, 108, 94, 80, 66, 52) for x in range(-36, 37, 14)], 16, ("we", "la", "la_l", "dk_l", "we_d"), 22, (0, .5, -1), 6, .3)
    for s in (1, -1):
        l, _ = part(f"Leg{LR(s)}", (s * 30, 0, 32), "Body"); pk.limb(l, [(s * 28, 2, 36, 17, 18), (s * 29, 0, 16, 13, 14)], lambda j: M["we_d"]); saum(l, "front", [(s * 18, 32), (s * 28, 30), (s * 38, 32), (s * 23, 24), (s * 33, 24)], 11, ("we", "la_l", "we_d"), 16, (0, -.2, -1), 5, .15)
        with grp(l): pk.zehen(l, s * 32, -8, 9, 4, 9.5, 26, 16, ("tal", "tal_l"), "tal_d", 10, .16); pk._pillow0(l, (s * 30, 8, 9), (17, 20, 9), M["tal"], ch=.25); pk._limb0(l, [(s * 30, 22, 9, 7, 7), (s * 30, 40, 6, 4, 5)], M["tal_d"], .2, (0, 0, 1))
        # Fluegel: Schuppenfedern oben, lange Schwungfedern nach hinten unten
        w_, _ = part(f"Wing{LR(s)}", (s * 48, -10, 122), "Body"); pk.ybody(w_, pk.dicht(((-44, 92, 132, 9, s * 56), (-24, 74, 140, 14, s * 60), (8, 62, 138, 14, s * 63), (40, 50, 116, 11, s * 64), (64, 46, 88, 7, s * 64))), la, n=16, ex=.75, seed=4, front="la_l", back="la"); n = (s, -.1, .15)
        for r, (n_, L, w) in enumerate(((5, 26, 17), (6, 28, 17), (6, 30, 17))):
            for k in range(n_): y, z = -36 + k * 15 + r * 9, 134 - r * 19 - k * 3 - abs(k - 2) * 2; a = V((s * (72 + r * .6 - abs(y) * .04), y, z)); pk.feder(w_, a, a + V((s * .06, .72, -.72)) * L, n, w, (("la_d", "dk_l", "we_d", "la_l", "dk", "la")[(k * 2 + r) % 6],), 6.5, .3)
        for k, (y, z, L, ks) in enumerate(((-34, 82, 58, ("we_d", "ice_l", "ice")), (-22, 76, 70, ("we", "la_l", "ice")), (-8, 74, 80, ("la_l", "ice", "ice_d")), (6, 76, 86, ("we_d", "la", "ice")), (18, 80, 90, ("la", "ice_l", "ice_d")), (28, 88, 90, ("we", "ice", "ice_d")), (36, 97, 84, ("la_l", "we_d", "ice")), (40, 107, 74, ("la", "ice_l", "ice_d")), (40, 118, 62, ("we_d", "la_l", "ice")))): e = .45 + k * .075; a = V((s * (69 - k * .4), y, z)); pk.feder(w_, a, a + V((s * .1, e + .25, -1.05 + k * .055)).normalized() * L, n, 17, ks, 7, .18)
    t, _ = part("Tail", (0, 34, 66), "Body")
    for r, (z, L, m) in enumerate(((92, 70, 5), (76, 84, 5), (62, 90, 4))):
        for k in range(m): x = (k - (m - 1) / 2) * 17; pk.feder(t, (x, 30, z), (x * 1.2, 30 + L * .8, z - L * .55), (0, .5, 1), 18, (("la", "la_l", "ice"), ("we_d", "ice_l", "ice_d"), ("la_d", "la_l", "ice"))[(k + r) % 3], 7, .2)
HT = pk.dicht(((112, -56, 24, 42), (124, -68, 28, 54), (142, -74, 30, 58), (160, -74, 30, 56), (174, -66, 28, 50), (184, -48, 20, 36)))
def _head():
    q, d = part("Head", (0, -16, 118), "Body"); pk.zbody(q, HT, lambda i, j: we(i, j) if math.sin(math.radians(pk.ang(j, 24))) < .2 else la(i, j), n=24, ex=.72, seed=8, top="we", bottom="we_d")
    for r, (z, L) in enumerate(((120, 20), (132, 22), (144, 22), (156, 22), (168, 20))):
        for s in (1, -1):
            for k, y in enumerate((-58, -42, -26, -10, 6)):
                h = pk.auf(q, "left" if s > 0 else "right", y, z)
                if h: a = V(h[0]) + V((s * 1.5, 0, 2)); pk.feder(q, a, a + V((s * .35, .55, -.75)).normalized() * L, h[1], 15, (("we_l", "we", "la_l", "we_d", "la")[(k + r) % 5],), 6, .25)
    saum(q, "back", [(x, z) for z in (176, 164, 152, 140, 128) for x in range(-40, 41, 14)], 16, ("we", "la", "la_l", "we_d"), 21, (0, .4, -1), 6, .3); saum(q, "front", [(x, z) for z, xs in ((128, (-44, -30, -18, 18, 30, 44)), (118, (-36, -22, -8, 8, 22, 36))) for x in xs], 14, ("we_l", "we", "we_d"), 19, (0, -.15, -1), 6, .25)
    saum(q, "front", [(x, z) for z in (166, 176) for x in (-22, -8, 8, 22)], 14, ("we_l", "we", "we_d"), 17, (0, 1, .4), 4, .5)
    with grp(q): pk.bp.loft(q, [[p3(x, y, z) for x, z in ((-9, za), (9, za), (7, zb), (-7, zb))] for y, za, zb in ((-70, 134, 156), (-86, 130, 155), (-95, 122, 146))], M["schn"]); pk.bp.loft(q, [[p3(x, y, z) for x, z in ((-7, 138), (7, 138), (5, 150), (-5, 150))] for y in (-92,)] + [[p3(x, -98, z) for x, z in ((-5, 128), (5, 128), (4, 142), (-4, 142))]] + [[p3(x, -92, z) for x, z in ((-2, 114), (2, 114), (2, 122), (-2, 122))]], M["schn_l"])
    for s in (1, -1):
        blick(q, s, 27, 151, 12.5, 9, 5, .42, ("rimm", "yel", "eye", "shine"), None, 8, 8, (-.5, .4), rand=2.6, yel2="yel_h", y=-79)
        n = V((s * .42, -1, 0)); 
        for k, (x0, z0, x1, z1, h, key) in enumerate(((10, 156, 34, 165, 8, "we_l"), (32, 164, 52, 176, 13, "brow"), (44, 160, 56, 170, 14, "dk_l"))): pk.bp.hexa(q, [p3(s * x0, -66 + x0 * .3, z0), p3(s * x1, -66 + x1 * .3, z1), p3(s * x1, -66 + x1 * .3, z1 + h), p3(s * x0, -66 + x0 * .3, z0 + h)], [p3(s * x0, -84 + x0 * .35, z0), p3(s * x1, -84 + x1 * .35, z1), p3(s * x1, -84 + x1 * .35, z1 + h), p3(s * x0, -84 + x0 * .35, z0 + h)], M[key])
        e, _ = part(f"Ear{LR(s)}", (s * 38, -40, 172), "Head")
        for x, y, z, dx, dy, L, w, ks in ((40, -48, 168, .5, .35, 50, 16, ("dk_l", "la_d", "dk")), (44, -40, 166, .62, .55, 46, 15, ("la", "la_l", "dk_l")), (34, -40, 172, .3, .6, 44, 15, ("la_l", "la")), (48, -34, 160, .7, .8, 40, 14, ("ice_d", "ice")), (40, -28, 166, .45, .95, 44, 14, ("ice", "ice_l")), (50, -46, 160, .9, .3, 30, 13, ("dk", "dk_l"))): a = V((s * x, y, z)); pk.feder(e, a, a + V((s * dx, dy, 1)).normalized() * L, (s * .3, -1, .3), w, ks, 7, .12)
STEPS = [("body", _body), ("head", _head)]
pk.main("Schneeeule", "schnee", 1, COL, FUR, STEPS, HERE, side_az=80, light=1.0, passform=dict(runden=3, far=26, keep=[("Head", .6)]), shots=[((0, -50, 150), 10, 4, 220), ((60, 20, 90), 80, 10, 280)])
