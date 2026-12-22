"""Kristalldrache - Bubble-Safari-Pet nach Konzepte/ansichten-kristall-selten.webp Zeile 3 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=13)
COL = dict(li="#5E40B8", li_l="#7A5AD6", li_d="#4C349E", li_dd="#38257E", ma="#8E40D8", ha="#8C9CF0", ha_l="#B8C8FF", ha_d="#6C78DC", we="#E4E0FF", tooth="#FFFFFF", lav="#CDBEFF", mund="#5A1450", zunge="#F060B8", zunge2="#D83C98", glow="#FF4CE8", hell="#FFE0FF", rimm="#1A0C38", brow="#4A3098", nas="#1C1040", kl="#E88CF4", kl_l="#FFC4FF",
           m1="#4A34D0", m2="#6A40E8", m3="#9448EC", m4="#C054F0", m5="#EC6CF4", m6="#FF98F8", cy="#3CC8F0", cy_l="#9CF2FF", cy_d="#1E8CD8", pu="#9A54EE", pu_l="#C896FF", pu_d="#6E34C8", pi="#E46AF2", pi_l="#F8B4FF", pi_d="#B040D8", bl="#4C7CF0", bl_l="#8CB4FF", bl_d="#3450C8")
FUR = ("li", "li_l", "li_d", "li_dd", "ma", "ha", "ha_l", "ha_d"); fur = pk.ton(("li", 4), ("li_l", 2), ("li_d", 3), ("ma", 1)); ha = pk.ton(("ha", 2), ("ha_l", 2), ("ha_d", 1)); BL = ("bl_l", "bl", "bl_d", "bl")
BT = pk.dicht(((-104, 78, 118, 22), (-92, 58, 126, 30), (-64, 52, 126, 35), (-28, 56, 114, 32), (6, 58, 108, 31), (32, 60, 98, 29), (52, 64, 88, 22)), 13)
FB = ((12, -84, 51, 18, 17), (30, -80, 50, 15, 15), (50, -77, 49, 15, 16), (72, -72, 47, 19, 18), (94, -68, 42, 22, 17), (112, -66, 36, 16, 12))      # nahes Vorderbein; das ferne steht einen Schritt davor
HB = ((12, 40, 63, 17, 16), (30, 38, 59, 14, 14), (48, 30, 55, 19, 16), (68, 18, 51, 27, 19), (86, 14, 43, 26, 17), (102, 10, 36, 15, 10))
def schuppe(q, view, us, zs, keys, L=19, w=15, d=(0, .25, -1), th=5):
    """Schuppen nur dort, wo die Flaeche wirklich nach aussen zeigt (sonst stehen Stifte ab); Treffer zuerst sammeln."""
    H = [(i, u, pk.auf(q, view, u + (i % 2) * 6, z)) for i, z in enumerate(zs) for u in us]; ax = V({"left": (1, 0, 0), "right": (-1, 0, 0), "front": (0, -1, 0), "back": (0, 1, 0)}[view])
    for m, (i, u, h) in enumerate(H):
        if h and V(h[1]).dot(ax) > .62 and h[1][2] > -.3: n = V(h[1]); dd = V(d); dd = (dd - n * dd.dot(n)).normalized(); e0 = V(h[0]) + n * 1.4 - dd * 5; pk.feder(q, e0, e0 + dd * L, n, w, (keys[(i * 2 + m) % len(keys)],), th, .12)
def _body():
    q, d = part("Body", (0, -20, 85)); pk.ybody(q, BT, fur, n=18, ex=.8, front="ha", back="li")
    pk.tube(q, [(0, -78, 108, 31, 32), (0, -78, 128, 28, 29), (0, -74, 146, 23, 25), (0, -73, 164, 20, 22), (0, -80, 184, 19, 21), (0, -86, 198, 19, 21)], lambda i, j: ha(i, j) if 235 < pk.ang(j, 16) < 305 else fur(i, j), 16, seed=5, cap1="li")
    R_ = (178, 168, 158, 148, 138, 128, 118, 108, 98, 88, 78, 68, 58)                                                                     # Brustpanzer: V-Schuppen dicht an dicht, hellblau -> lavendel -> lila
    W_ = (15, 17, 18, 19, 21, 23, 25, 26, 26, 25, 22, 17, 11); H_ = {(r, k): pk.auf(q, "front", k * W_[r] * .46, z + 6 + abs(k) * 5) for r, z in enumerate(R_) for k in range(-2, 3)}      # erst alle Treffer, sonst sitzt jede Reihe auf der vorigen
    for r, z in reversed(tuple(enumerate(R_))):
        w = W_[r]; F = (("ha_l", "ha"), ("ha_l", "ha"), ("ha_l", "ha"), ("ha_l", "ha"), ("we", "ha_l"), ("ha_l", "ha"), ("lav", "ha_l"), ("we", "lav"), ("we", "lav"), ("lav", "ha"), ("lav", "ha_d"), ("ha", "li_l"), ("ha_d", "li_l"))[r]
        for k in (-2, 2, -1, 1, 0):
            x = k * w * .46; h = H_[r, k]
            if h:
                n = V(h[1]); n = V((n.x * .7, min(n.y, -.5), n.z * .4)).normalized(); dn = V((-x * .006, 0, -1)); dn = (dn - n * dn.dot(n)).normalized(); e0 = V(h[0]) + n * (2.2 + (k == 0) * 1.6)
                pk.feder(q, e0, e0 + dn * (23 if k else 27) + n * 1.5, n, w * (.62 if k else .8), (F[0] if k in (0, 1, -1) and (k == 0 or r % 2) else F[1],), 5, .04)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; saum(q, v, [(y, z) for z in (118, 104, 90, 76) for y in (-40, -26, -12, 2, 16, 30)], 16, ("li", "li_l", "ma", "li_d"), 18, (0, .9, -.5), 5, .15)
        HS = [(i, y, z, pk.auf(q, v, y + (i % 2) * 5, z)) for i, z in enumerate((190, 177, 164, 151, 138, 125)) for y in (-84, -73, -62)]            # Halsschuppen
        for i, y, z, h in HS:
            if 1:
                if h: e0 = V(h[0]) + V((s * 1.4, 0, 5)); pk.feder(q, e0, e0 + V((s * .06, .35, -1)).normalized() * 18, h[1], 15, (("li_l", "li", "li_d", "ma", "li")[(i * 2 + int(y)) % 5],), 5, .12)
        o = 0 if s > 0 else -14; l, _ = bein(s, True, pk.dicht(tuple((z, y + o * (1 - k / 5), x, ry, rx) for k, (z, y, x, ry, rx) in enumerate(FB)), 14), fur, (3, 12, 17, 18, ("li", "li_l"), "kl", 10), top="li_l", kissen="li_d")
        schuppe(l, "front", [s * 40, s * 53], (96, 82, 68, 54, 40), ("li", "ma", "li_l", "li"), 19, 14, (0, .1, -1)); schuppe(l, v, (-82 + o * .6, -68 + o * .6), (98, 84, 70, 56, 42), ("li_l", "li", "li_d", "ma"))
        kt(l, (s * 60, -95 + o * .5, 58), (s * 63, -80 + o * .5, 110), 12.5, CY, .5); kt(l, (s * 62, -76 + o * .8, 34), (s * 68, -70 + o * .8, 47), 6, BL); kt(l, (s * 44, -66, 100), (s * 40, -40, 127), 11, PI); kt(l, (s * 52, -54, 96), (s * 62, -40, 108), 7, PU)
        for y, z in ((-62, 48), (-60, 38)): kt(l, (s * 52, y + o * .8, z), (s * 54, y + o * .8 + 14, z + 5), 5, ("li_l", "li", "li_d", "li"))
        o = 0 if s > 0 else -26; l, _ = bein(s, False, pk.dicht(tuple((z, y + o * (1 - k / 5), x, ry, rx) for k, (z, y, x, ry, rx) in enumerate(HB)), 14), fur, (3, 12, 16, 18, ("li", "li_l"), "kl", 10), top="li_l", kissen="li_d")
        schuppe(l, v, [y + o * .5 for y in (-4, 10, 24)], (100, 86, 72, 58, 44), ("li", "li_l", "li_d", "ma", "li"), 20, 16); schuppe(l, "back", (s * 42, s * 57), (88, 74, 60, 46), ("li", "li_l", "li_d"), 19, 15, (0, 0, -1)); kt(l, (s * 75, 26 + o * .5, 46), (s * 72, 12 + o * .5, 90), 13.5, CY, .52); kt(l, (s * 66, 42 + o * .8, 36), (s * 72, 47 + o * .8, 48), 6, BL)
    schuppe(q, "back", (-13, 0, 13), (206, 194, 182, 170, 158, 146, 134), ("li", "li_l", "li_d", "ma", "li"), 18, 15, (0, .1, -1)); schuppe(q, "back", (-20, -7, 7, 20), (112, 100, 88), ("li", "li_l", "li_d", "ma"), 18, 15, (0, .2, -1))
    for y, z0, z1, dy, r, k in ((-58, 184, 176, 26, 9, PU), (-54, 166, 158, 22, 9, CY), (-50, 148, 146, 20, 8.5, PU), (-46, 128, 142, 22, 10.5, CY), (-28, 110, 126, 18, 9, PU), (-10, 106, 122, 18, 8, CY), (8, 104, 126, 22, 10.5, PU), (28, 98, 116, 20, 9, CY), (44, 92, 112, 22, 10, PU)): kt(q, (0, y - 4, z0 - 3), (0, y + dy, z1), r, k); [kt(q, (s * 12, y - 2, z0 - 8), (s * 22, y + dy * .7, z1 - 12), r * .7, (CY, PI, BL)[int(y) % 3]) for s in (1, -1)]
HT = pk.dicht(((-164, 192, 206, 14), (-154, 189, 208, 17), (-138, 188, 210, 19), (-124, 188, 219, 23), (-100, 186, 223, 25), (-84, 190, 216, 20)), 13)
def _head():
    q, d = part("Head", (0, -92, 192), "Body"); pk.ybody(q, HT, fur, n=16, ex=.6, front="li_l", back="li_d")
    with grp(q):
        pk._limb0(q, [(0, -128, 210, 11, 5), (0, -146, 207, 10, 4), (0, -163, 204, 9, 4)], M["li_l"], .3, (0, 0, 1)); pk._limb0(q, [(0, -90, 222, 13, 6), (0, -112, 220, 12, 6), (0, -128, 214, 9, 5)], M["li_l"], .3, (0, 0, 1))
        for s in (1, -1):
            pk._pillow0(q, (s * 9, -161, 203), (6.5, 7, 5.5), M["li_l"], (s * .2, -1, .2), ch=.35); pk._pillow0(q, (s * 8, -167.5, 202), (3, 1.6, 2.2), M["nas"], (s * .2, -1, .1), ch=.35)
            pk._limb0(q, [(s * 6, -137, 211, 5, 4), (s * 16, -129, 213, 6, 4.5), (s * 24, -112, 218, 5, 4)], M["brow"], .3, (0, -.5, 1)); pk._limb0(q, [(s * 18, -116, 220, 5, 3.5), (s * 23, -98, 223, 4, 3)], M["li_l"], .3, (0, 0, 1))                                  # Wulst ueber dem Auge
            pk._limb0(q, [(s * 15, -138, 197, 5, 4), (s * 21, -120, 195, 5, 5), (s * 23, -102, 192, 4, 5)], M["li"], .3, (s, 0, 0))                                       # Jochbein
        pk._limb0(q, [(0, -108, 186, 19, 4), (0, -138, 188, 14, 3), (0, -160, 190, 11, 3)], M["mund"], .2, (0, 0, 1))
        for s in (1, -1):
            for x, y, L, r in ((8.5, -160, 8, 2.5), (3.5, -163, 5, 2), (13, -148, 7, 2.2), (15, -136, 6, 2.1), (17, -124, 8, 2.4)): pk.zahn(q, (s * x, y, 191), (s * x, y - 1, 191 - L), r)
        for s in (1, -1):                                                                                                                 # Glutauge: schmale Mandel auf der Kante, aussen hoch
            C = V((s * 19, -131, 204)); n = V((s * .8, -1, 0)).normalized(); sd = V((s, .8, 0)).normalized(); E_ = lambda u, z, e: p3(*(C + sd * u + V((0, 0, 1)) * z + n * e))
            for O, e0, e1, key in (([(-9, -5.5), (3, -6.5), (12, 0), (13, 6.5), (4, 5.5), (-6, 1)], -8, 1.6, "rimm"), ([(-6.5, -3.8), (2.5, -4.6), (10, 0.5), (10.5, 4.8), (3.5, 3.8), (-4.5, .2)], 0, 3, "glow"), ([(-1.5, -2.2), (2.5, -2.4), (6, .6), (5, 2.6), (1, 1.6)], 0, 3.8, "hell")): pk.bp.loft(q, [[E_(u, z, e) for u, z in O] for e in (e0, e1)], M[key])
    for s in (1, -1):
        for a, b, r, k in (((12, -118, 220), (25, -92, 246), 8, PI), ((8, -104, 222), (22, -66, 256), 9, PU), ((22, -98, 217), (39, -60, 234), 9, CY), ((26, -90, 209), (47, -48, 216), 9, PI), ((27, -96, 203), (41, -68, 206), 7, CY), ((24, -82, 196), (45, -44, 194), 8, PI), ((26, -98, 194), (40, -74, 185), 7.5, CY), ((23, -104, 187), (32, -84, 175), 6.5, CY), ((16, -128, 220), (21, -121, 236), 5, CY)): kt(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), r, k)
    kt(q, (0, -98, 218), (0, -52, 264), 13, CY); kt(q, (0, -122, 217), (0, -108, 246), 9.5, ("we", "pu_l", "ha_l", "pu"))
    j, dj = part("Jaw", (0, -98, 188), "Head")
    with grp(j):
        pk._limb0(j, [(0, -96, 180, 21, 8), (0, -114, 168, 18, 6), (0, -130, 159, 13, 4.5), (0, -138, 157, 11, 4.5)], M["ha"], .3, (0, 0, 1)); pk._limb0(j, [(0, -100, 184, 16, 3), (0, -134, 163, 9.5, 2.6)], M["mund"], .2, (0, 0, 1)); pk._limb0(j, [(0, -102, 187, 9, 4), (0, -118, 176, 9, 4), (0, -131, 167, 6.5, 2.6)], M["zunge"], .3, (0, 0, 1))
        for s in (1, -1):
            pk._limb0(j, [(s * 19, -98, 186, 4, 4), (s * 16, -116, 174, 3.6, 4), (s * 11.5, -134, 164, 3, 3.4)], M["ha_l"], .3, (s, 0, 0))
            for x, y, z, L in ((7.5, -138, 161, 8), (2.8, -139, 161, 5), (11.5, -130, 165, 7), (14, -120, 171, 6), (16, -110, 177, 6)): pk.zahn(j, (s * x, y, z), (s * x, y - 1, z + L), 2.2)
def _tail():
    q, d = part("Tail", (0, 48, 76), "Body"); C = [(0, 44, 78, 24, 23), (0, 66, 62, 20, 20), (0, 100, 53, 17, 17), (0, 136, 57, 15, 15), (0, 162, 78, 12, 12), (0, 170, 100, 10, 10), (0, 160, 114, 8, 8)]; pk.tube(q, C, fur, 11, seed=3, cap1="li", ex=.75)
    for y, z, b, r, k in ((50, 96, (62, 118), 9, PU), (64, 80, (78, 100), 7, CY), (76, 72, (94, 96), 9, PU), (92, 68, (104, 82), 7, CY), (106, 68, (120, 90), 9, PU), (120, 72, (128, 84), 6, CY), (132, 74, (140, 90), 7, PU), (146, 82, (146, 98), 6, CY), (172, 88, (184, 96), 6, PU), (168, 108, (164, 130), 8, PI), (160, 114, (140, 100), 6, PI)): kt(q, (0, y, z - 4), (0, *b), r, k)
    kt(q, (0, 162, 112), (0, 122, 128), 11, CY)
def _wing():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 28, -46, 124), "Body"); P = lambda x, y, z: V((s * x, y, z)); SH, EL, WR = P(26, -34, 118), P(58, 12, 158), P(74, -6, 238); K = ("li_d", "li", "li_d")
        F1 = [WR, P(108, 48, 230), P(136, 96, 200), P(151, 142, 138)]; F2 = [WR, P(92, 40, 186), P(101, 90, 116)]; F3 = [WR, P(68, 24, 178), P(62, 48, 118)]; F4 = P(26, 0, 102)
        strahl(q, [SH, EL], 12, 11, K); strahl(q, [EL, WR], 11.5, 10, K); strahl(q, F1, 9, 6, K, 15, "cy_d"); strahl(q, F2, 6.5, 5, K, 14, "cy_d"); strahl(q, F3, 5.5, 4.5, K, 14, "cy_d")
        A1 = ("m1", "m1", "m2", "m3", "m3", "m4", "m5", "m5", "m6"); feld(q, WR, F1[2], F1[3], .02, 8, 3, A1); feld(q, WR, F1[1], F1[2], 0, 6, 2, ("m1", "m1", "m2", "m2", "m3")); feld(q, WR, F1[3], F2[2], .2, 9, 5, A1); feld(q, WR, F2[2], F3[2], .18, 9, 4, A1); feld(q, EL, F3[2], F4, .1, 6, 3, ("m2", "m3", "m4", "m5", "m6")); feld(q, EL, WR.lerp(F3[2], .5), F3[2], 0, 4, 2, ("m1", "m2", "m3", "m4")); feld(q, EL, F4, SH, 0, 4, 2, ("m2", "m2", "m3"))
        pk._pillow0(q, tuple(WR + V((0, 0, 2))), (12, 13, 10), M["ma"], (0, -1, .1), ch=.3); kt(q, WR + V((0, 0, 4)), WR + V((-s * 16, -38, 6)), 10, PU); kt(q, WR + V((0, 6, 4)), WR + V((s * 4, 20, 14)), 7, PU); kt(q, WR + V((s * 8, -2, -2)), WR + V((s * 18, 4, -4)), 7, CY)
        for p, e, r, k in ((F1[1], (6, 6, 12), 7, CY), (F1[2], (12, 8, 10), 7, CY), (EL, (-6, 14, -12), 8, PU)): kt(q, p, p + V((s * e[0], e[1], e[2])), r, k)
        for F in (F1, F2, F3): e = V(F[-1]); u = (e - V(F[-2])).normalized(); kt(q, e - u * 14, e + u * 9, 6.5, BL)
STEPS = [("body", _body), ("head", _head), ("tail", _tail), ("wing", _wing)]
pk.main("Kristalldrache", "kristall-selten", 2, COL, FUR, STEPS, HERE, side_az=84, light=1.15, glow={"glow": .9, "hell": .8, "cy": .4, "cy_l": .35, "cy_d": .3, "pi": .25, "m5": .15, "m6": .15}, passform=dict(runden=2, far=16, keep=[("Head", .4), ("Jaw", .4), ("Leg", .4)], grob=("Wing",)), shots=[((0, -140, 195), 15, 6, 250), ((40, -40, 90), 75, 10, 380)])
