"""Sphinxkatze - Bubble-Safari-Pet nach Konzepte/ansichten-sphinxkatze.webp Zeile 1 (Neubau mit _tier). KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
from _tier import *
pk.fein(outline=.006, dichte=9)
COL = dict(glow="#28D8E0", hell="#C8FFFF", mund="#6A3A2A", ta="#E8B97E", ta_l="#F8D29C", ta_d="#CE9A62", ta_dd="#B07E4C", br="#7A4A34", br_l="#94604A", br_d="#5C3626", br_dd="#40261C", gold="#F2A81E", gold2="#FFC63C", gold3="#CC8414", rahm="#3A2214", or_="#FF9A1E", or_l="#FFC844", or_d="#E8741A", tk="#18C2B4", tk_l="#7EF2E2", tk_d="#0E8E8C", te="#146C6C", te_l="#1E8C88", te_d="#0E5054", dunk="#2E2028", dunk_l="#44323A", ohr_="#F0B49C", ohr_d="#D8927C", ohr_h="#FFD0BC", nase="#3A2226", rimm="#2A1812", shine="#FFFFFF")
FUR = ("ta", "ta_l", "ta_d", "br", "br_l", "br_d"); ta = pk.ton(("ta", 3), ("ta_l", 2), ("ta_d", 2)); br = pk.ton(("br", 3), ("br_l", 2), ("br_d", 2)); OR = ("or_l", "or_", "or_d", "or_"); TK = ("tk_l", "tk", "tk_d", "tk"); TA = ("ta", "ta_l", "ta_d"); GO = ("gold", "gold2")
BT = pk.dicht(((-134, 100, 148, 32), (-112, 84, 160, 44), (-74, 84, 158, 49), (-32, 90, 146, 46), (8, 92, 140, 44), (36, 98, 128, 32)))
def _body():
    q, d = part("Body", (0, -50, 120)); pk.ybody(q, BT, lambda i, j: ta(i, j) if BT[min(i, len(BT) - 1)][0] < -90 else br(i, j), n=22, ex=.75, front="ta", back="br"); pk.tube(q, [(0, -112, 144, 34, 32), (0, -122, 168, 28, 27), (0, -126, 186, 26, 26)], ta, 18, seed=5)
    TP = (("ta_l", "ta"), ("ta", "ta_d"), ("ta_l", "ta_d")); BP = (("br", "br_d"), ("br_l", "br"), ("ta_d", "br_l"))
    for v in ("left", "right"): [fell(q, v, [(y, z) for y in (-50, -26, -2, 22)], 30, KS, 32, (1, -.5), 7) for z, KS in ((102, BP), (120, BP), (138, TP))]
    for y in range(34, -80, -18): fell(q, "top", [(x + (y // 18 % 2) * 9, y) for x in (-26, -9, 9, 26)], 26, TP, 30, (0, 1), 6)
    [raute(q, (0, y, 150), (0, 0, 1), 8, 12, k, up=(0, 1, 0)) for y, k in ((-36, TK), (-8, OR), (18, TK))]
    for r, z in enumerate((86, 100, 114)): fell(q, "front", [((k - (1 + r) / 2) * 21, z) for k in range(2 + r)], 29, TP if r else BP, 32, (0, -1), 7)
    f = lambda a: (math.cos(math.radians(a)) * 54, -104 + math.sin(math.radians(a)) * 36, 142 + math.sin(math.radians(a)) * 20 - 8 * max(0, -math.sin(math.radians(a))) ** 3); reif(q, f, (0, .5, -.86), 28, ((0, 8, 4, ("te", "te_l", "tk_d", "te")), (-11, 4, 6, GO), (11, 4.5, 6.5, GO)))
    raute(q, (0, -148, 119), (0, -1, 0), 16, 24, OR, haften=False)
    for s in (1, -1):
        v = "left" if s > 0 else "right"; g = lambda x, y, z, r: lambda a: (s * x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * (r - 1), z)
        l, _ = bein(s, True, pk.dicht(((14, -132, 63, 21, 22), (32, -122, 58, 17, 19), (54, -114, 55, 16, 18), (76, -104, 53, 20, 20), (100, -96, 46, 21, 22), (126, -92, 43, 23, 19), (146, -92, 39, 20, 11))), lambda i, j: br(i, j) if i < 3 else ta(i, j), (4, 11.5, 20, 25, ("ta", "ta_l")), top="ta", kissen="br"); pranke(l, s, 63, -156, 4, 11.5)
        for vv, U in (("front", [s * x for x in (40, 52, 64)]), (v, (-116, -102, -88, -74))): [fell(l, vv, [(u, z) for u in U], 25, TP, 34, (.1, -1), 7) for z in (88, 106, 124)]
        reif(l, g(57, -117, 48, 21), (0, .35, 1), 14, ((0, 9, 3, ("te", "te_l")), (11, 3.5, 5, GO), (-11, 3.5, 5, GO))); raute(l, (s * 58, -141, 58), (s * .1, -1, .1), 13, 20, OR, haften=False)
        l, _ = bein(s, False, pk.dicht(((14, 18, 60, 20, 21), (32, 26, 57, 16, 18), (54, 28, 54, 17, 18), (76, 18, 52, 24, 20), (100, 8, 45, 23, 24), (124, 4, 41, 24, 20))), lambda i, j: br(i, j) if i < 3 else ta(i, j), (4, 11.5, 18, 25, ("ta", "ta_l")), top="ta", kissen="br"); pranke(l, s, 60, -4, 4, 11.5)
        [fell(l, v, [(y, z) for y in Y], 27, KS, 32, (.4, -1), 7) for z, Y, KS in ((76, (12, 28), TP), (94, (-4, 12, 28), TP), (112, (-14, 4, 22), TP))]; [fell(l, "front", [(s * x, z) for x in (36, 52)], 24, TP, 28, (0, -1), 7) for z in (78, 98)]; reif(l, g(56, 27, 47, 20), (0, -.25, 1), 14, ((0, 7, 3, ("te", "te_l")), (9, 3, 5, GO), (-9, 3, 5, GO))); raute(l, (s * 57, 4, 54), (s * .15, -1, .1), 11, 17, OR, haften=False)
        raute(q, (s * 68, -84, 126), (s, -.1, .15), 14, 25, OR, haften=False, th=5); raute(l, (s * 70, 2, 114), (s, 0, .2), 15, 21, OR, haften=False, th=5); strahl(q, [(s * 48, -48, 122), (s * 52, -28, 128), (s * 54, -8, 132)], 5, 5, GO, 12); strahl(q, [(s * 54, -80, 156), (s * 56, -62, 148), (s * 54, -44, 136)], 5, 4, GO, 12)
HT = pk.dicht(((-168, 178, 204, 24), (-158, 170, 218, 34), (-140, 168, 228, 39), (-116, 172, 234, 38), (-98, 182, 230, 30)))
def _head():
    q, d = part("Head", (0, -118, 176), "Body")
    NM = pk.dicht(((152, -108, -62, 70), (168, -114, -62, 65), (186, -124, -66, 56), (206, -128, -70, 49), (226, -124, -76, 40), (240, -116, -84, 26), (250, -108, -92, 13)), 12)
    pk.zbody(q, NM, lambda i, j: M[GO[j % 2] if i % 2 == 0 else ("te", "te_l", "te_d")[j % 3]], n=26, ex=.8, seed=9, top="te", bottom="te_d"); pk.ybody(q, HT, ta, n=22, ex=.66, front="ta", back="ta")
    for z, y, r in ((236, -76, 9), (214, -66, 9), (190, -58, 9)): raute(q, (0, y, z), (0, 1, .2), 8, 13, TK, haften=False)
    strahl(q, [(0, -84, 244), (0, -68, 224), (0, -60, 200), (0, -54, 176), (0, -52, 154)], 6, 6, GO, 12)
    for s in (1, -1):                                                                               # Tuchbahnen vorne, gestreift
        for k in range(6): z = 150 + k * 9.5; x = 53 - k * 1.8; pk.bp.hexa(q, [p3(s * (x - 13), -106, z), p3(s * (x + 14), -100, z - 3), p3(s * (x + 13), -100, z + 5.5), p3(s * (x - 13), -106, z + 8.5)], [p3(s * (x - 13), -132 + k * .6, z), p3(s * (x + 14), -116, z - 3), p3(s * (x + 13), -117, z + 5.5), p3(s * (x - 13), -132 + k * .6, z + 8.5)], M["gold" if k % 2 == 0 else "te"])
        strahl(q, [(0, -166, 226), (s * 16, -162, 226), (s * 31, -150, 219), (s * 39, -136, 206), (s * 41, -124, 192)], 4.5, 4, GO, 11)
        with grp(q): pk._limb0(q, [(s * 37, -142, 196, 4.5), (s * 35, -144, 172, 4.5)], M["gold"], .3); pk._pillow0(q, (s * 35, -144, 168), (6, 6, 4), M["gold2"], (0, 0, 1), (0, 1, 0), ch=.3); pk._limb0(q, [(s * 35, -144, 166, 3), (s * 34, -146, 142, 3)], M["gold3"], .3); pk._limb0(q, [(s * 34, -146, 144, 4), (s * 34, -146, 134, 6), (s * 34, -147, 116, 8)], M["gold"], .3)
        mandel(q, s, 20, -168, 204, 11, 4.8, .34)
        with grp(q):
            for a, b, w, key, e in (((6, 210), (36, 221), 8, "ta_l", 5), ((11, 208), (37, 215), 2.4, "dunk", 2)): pk.bp.hexa(q, [p3(s * a[0], -164, a[1]), p3(s * b[0], -148, b[1]), p3(s * b[0], -148, b[1] + w * .6), p3(s * a[0], -164, a[1] + w)], [p3(s * a[0], -172 - e, a[1]), p3(s * b[0], -157 - e, b[1]), p3(s * b[0], -157 - e, b[1] + w * .6), p3(s * a[0], -172 - e, a[1] + w)], M[key])
        pk.ader(q, "front", [(s * 9, 199), (s * 19, 196), (s * 30, 199), (s * 37, 205)], "dunk", 2.8, 3); pk.ader(q, "front", [(s * 26, 197), (s * 31, 191)], "dunk", 2.4, 3)
        with grp(q): pk._pillow0(q, (s * 9, -178, 183), (10, 12, 8), M["ta_l"], (s * .3, -1, 0), ch=.3); pk._limb0(q, [(0, -188, 179, 1.2), (s * 7, -187, 178, 1.2), (s * 15, -178, 175, 1.2)], M["mund"], .2)
        e, _ = part(f"Ear{LR(s)}", (s * 32, -126, 226), "Head"); katzenohr(e, (s * 31, -144, 206), (s * 44, -138, 274), (s * .35, -1, .05), 42, 16, ("ta", "ta_d", "ta_l", "ta"), ("br", "br_d", "br_l"), rand=.3)
    with grp(q): pk._limb0(q, [(0, -160, 190, 15, 12), (0, -178, 188, 11, 9)], M["ta"], .3, (0, 0, 1)); pk._limb0(q, [(0, -160, 206, 8, 6), (0, -182, 195, 6, 4)], M["ta_l"], .3, (0, 0, 1)); pk.bp.loft(q, [[p3(x, -186, z) for x, z in ((-8, 193), (8, 193), (2.5, 185), (-2.5, 185))], [p3(x * .8, -191, z) for x, z in ((-8, 192), (8, 192), (2.5, 186), (-2.5, 186))]], M["nase"])
    raute(q, (0, -160, 232), (0, -1, .45), 13, 21, OR, haften=False)
    j, dj = part("Jaw", (0, -146, 176), "Head"); pk._limb0(j, [(0, -148, 173, 22, 8), (0, -166, 172, 16, 7), (0, -178, 172, 10, 6)], M["ta_l"], .3, (0, 0, 1))
def _tail():
    q, d = part("Tail", (0, 34, 114), "Body"); P_ = pk.kurve([(0, 32, 114, 13), (0, 52, 98, 12.5), (0, 70, 74, 12), (0, 90, 56, 11.5), (0, 112, 51, 11), (0, 132, 60, 10.5), (0, 146, 80, 10)], 2)
    for k, (a, b) in enumerate(zip(P_, P_[1:])): g = k % 3 == 2; A, B = V(a[:3]), V(b[:3]); pk._limb0(q, [(*A, a[3] + g * 1.5), (*A.lerp(B, .97), b[3] + g * 1.5)], M["gold" if g else ("te" if k in (9, 10) else ("br", "br_l")[k % 2])], .3, (1, 0, 0))
    B = lambda y0, y1, z0, z1, k, th=7, a=1.0: pk.bp.hexa(q, [p3(-th, y0, z0), p3(th, y0, z0), p3(th, y1, z0), p3(-th, y1, z0)], [p3(-th, y0 + (y1 - y0) * (1 - a) / 2, z1), p3(th, y0 + (y1 - y0) * (1 - a) / 2, z1), p3(th, y1 - (y1 - y0) * (1 - a) / 2, z1), p3(-th, y1 - (y1 - y0) * (1 - a) / 2, z1)], M[k])
    with grp(q):
        kt(q, (0, 147, 84), (0, 147, 70), 12, ("gold", "gold2", "gold3", "gold")); B(134, 160, 80, 112, "gold", 8, .6)
        for s in (1, -1): pk.bp.hexa(q, [p3(-7, 147, 111), p3(7, 147, 111), p3(7, 147, 122), p3(-7, 147, 122)], [p3(-8, 147 + s * 30, 106), p3(8, 147 + s * 30, 106), p3(8, 147 + s * 30, 127), p3(-8, 147 + s * 30, 127)], M["gold" if s > 0 else "gold2"])
        reif(q, lambda a: (0, 147 + math.cos(math.radians(a)) * 17, 141 + math.sin(math.radians(a)) * 19), (1, 0, 0), 14, ((0, 8, 6, GO),))
        for s in (1, -1): raute(q, (s * 8, 147, 116), (s, 0, 0), 8, 9, TK, haften=False)
def _wing():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 54, -84, 164), "Body"); P = lambda t: V((s * t[0], t[1], t[2])); P1, P2, P3, P4, P5 = [P(t) for t in ((54, -88, 162), (82, -44, 204), (62, -72, 236), (96, 10, 256), (122, 96, 270))]
        TI = [P(t) for t in ((142, 150, 254), (155, 144, 216), (154, 100, 180), (142, 66, 150), (122, 36, 126), (100, 10, 114), (82, -12, 112), (70, -34, 122))]; RO = [P(t) for t in ((80, -34, 238), (82, -34, 230), (84, -34, 220), (85, -34, 210), (84, -38, 201), (79, -46, 194), (73, -54, 186), (67, -64, 178))]
        n = (TI[2] - RO[2]).cross(TI[6] - RO[6]).normalized(); n = n if n.x * s > 0 else -n
        for k, (r, t) in enumerate(zip(RO, TI)):
            spitz(q, r - n * 2, t, tuple(n), 29, ("ta_l", "ta"), 7, ("tk_l", "tk"), .55, .8); spitz(q, r - n * 4, t - n * 2, tuple(-n), 29, ("ta", "ta_d"), 7, ("tk", "tk_d"), .55, .8)
        for lage, (fr, w, off, ks) in enumerate(((.74, 24, 3, ("ta_l", "ta")), (.52, 22, 6, ("ta", "ta_d")), (.32, 19, 9, ("ta_d", "ta_dd")))):
            for k in range(8 - (lage == 0)): i = k + (.5 if lage != 1 else 0); a, b = int(i), min(7, int(i) + 1); f = i - a; r, t = RO[a].lerp(RO[b], f), TI[a].lerp(TI[b], f); [spitz(q, r + n * o, r.lerp(t, fr) + n * (o - sg), tuple(n * sg), w, ks if k % 2 else ks[::-1], 6) for sg, o in ((1, off), (-1, -off - 2))]
        def balk(a, b, r0, r1, key): pk._limb0(q, [(*a, r0), (*a.lerp(b, .98), r1)], M[key], .3, tuple(n))
        balk(P1, P2, 8, 11, "gold"); balk(P2, P3, 11, 13, "gold2"); balk(P3, P3.lerp(P4, .6), 12, 10, "gold"); balk(P3.lerp(P4, .55), P4, 10, 8, "gold2"); kt(q, P4 - V((0, 26, 6)), P5, 11, ("gold2", "gold", "gold3", "gold"), .3); kt(q, P3 + V((0, 8, 4)), P3 + V((s * 14, 58, 34)), 10, ("gold2", "gold", "gold3", "gold"), .3); pk.feder(q, P4 - V((0, 20, 8)), P5 + V((0, -8, -8)), tuple(n), 22, ("ta", "ta_l"), 8, .1)
        raute(q, tuple(P3 + n * 12), tuple(n), 9, 13, OR, haften=False)
STEPS = [("body", _body), ("head", _head), ("tail", _tail), ("wing", _wing)]
pk.main("Sphinxkatze", "sphinxkatze", 0, COL, FUR, STEPS, HERE, side_az=75, light=1.1, glow={"glow": .9, "hell": .8, "or_": .2, "or_l": .2, "tk": .25, "tk_l": .25}, passform=dict(runden=2, far=20, keep=[("Head", .6), ("Leg", .5), ("Tail", .6), ("Wing", .85)], grob=("Tail",)), shots=[((0, -150, 200), 15, 6, 260), ((70, 0, 180), 60, 15, 420)])
