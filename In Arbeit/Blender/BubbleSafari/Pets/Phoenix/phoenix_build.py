"""Phoenix - Bubble-Safari-Pet (Vulkan, Mythisch/Boss) nach Konzepte/ansichten-phoenix.webp. KEINE Plattform. Masse in px der SIDE-Ansicht (FRONT 0.955 x so gross). Fluegel nach hinten gestellt wie in der 3/4-Ansicht."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
from _tier import _gr
pk.fein(outline=.009, dichte=20)
COL = dict(FARBEN, wr="#9A1B36", wr_l="#BC2C4A", wr_d="#741228", fe="#E22A1E", fe_l="#F6452E", fe_d="#B01A1E", og="#F8741A", og_l="#FF9424", og_d="#DC5214", ge="#FFC21A", ge_l="#FFE036", ge_d="#F2A012", sch="#FFF0A0", weiss="#FFF8D8", rimm="#3A0C18")
FUR = ("fe", "fe_l", "fe_d", "wr"); AZ = 88; rot = pk.ton(("fe_d", 5), ("wr", 3), ("fe", 2))
R1 = (("wr", "wr_d"), ("fe_d", "wr"), ("fe", "fe_d"), ("fe_l", "fe")); O1 = (("fe", "fe_d"), ("og", "og_d"), ("og_l", "og"), ("og_l", "og")); G1 = (("og", "og_d"), ("ge", "og_l"), ("ge_l", "ge"), ("sch", "ge")); K1 = (("fe", "fe_d"), ("og", "fe"), ("ge", "og_l"), ("ge_l", "ge"))
W1 = (("wr_l", "wr"), ("wr", "wr_d"), ("wr_l", "wr"), ("fe_d", "wr"))
def ring(q, z0, z1, n, a0, a1, r0, r1, w, d, keys, cy0, cy1, dz=0, seed=0):
    """Federkranz um den Koerper: Winkel 0 = vorne, r = (rx, ry) oben/unten, von z0 nach z1."""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(n - 1, 1)); s, c = math.sin(a), math.cos(a); k = keys[(i + seed) % len(keys)] if isinstance(keys[0][0], tuple) else keys; b = 1 + .035 * ((i * 5 + seed) % 3 - 1)
        flamme(q, (s * r0[0], cy0 - c * r0[1], z0), (s * r1[0] * b, cy1 - c * r1[1] * b, z1 + dz * abs(a) / math.pi), w, d, ref=(c, s, 0), waist=.5, voll=.78, keys=k)
BT = ((54, -72, -22, 24), (66, -80, -10, 28), (80, -92, 0, 33), (96, -104, 0, 33), (112, -106, -14, 31), (128, -104, -34, 27), (144, -96, -44, 21), (158, -94, -48, 19), (170, -94, -52, 19))
def _body():
    q, d = part("Body", (0, -50, 95)); pk.zbody(q, BT, rot, n=16, ex=.8, top="fe_d", bottom="wr_d")
    # Federkraenze von unten nach oben, jede Lage ueber der naechsten
    ring(q, 84, 52, 12, 40, 320, (27, 26), (30, 31), 8, 5, (R1, W1), -46, -45, 0)
    ring(q, 98, 66, 12, 32, 328, (31, 33), (40, 41), 11, 7, (R1, R1, W1), -48, -46, 4, 1)
    for x, z0, z1, y0, y1, k in ((0, 98, 66, -98, -80, O1), (13, 100, 72, -96, -82, O1), (-13, 100, 72, -96, -82, O1), (24, 98, 74, -88, -80, R1), (-24, 98, 74, -88, -80, R1)): flamme(q, (x * .9, y0, z0), (x, y1 - 7, z1), 10, 7, waist=.5, voll=.8, keys=k)
    ring(q, 118, 86, 12, 38, 322, (30, 38), (42, 48), 12, 7, (R1, R1, W1), -54, -46, 8, 2)
    for x, z0, z1, y0, y1, k in ((0, 118, 84, -104, -106, O1), (14, 120, 90, -101, -104, O1), (-14, 120, 90, -101, -104, O1)): flamme(q, (x * .9, y0, z0), (x * 1.1, y1, z1), 11, 7, waist=.5, voll=.8, keys=k)
    ring(q, 138, 104, 11, 45, 315, (26, 34), (38, 46), 12, 7, (R1, W1, R1), -64, -54, 6, 1)
    ring(q, 158, 130, 7, 105, 255, (19, 23), (26, 32), 10, 6, (R1,), -70, -62)
    G = (("og_l", "og"), ("ge", "ge_d"), ("ge_l", "ge"), ("sch", "ge")); ring(q, 150, 114, 7, -108, 108, (18, 22), (32, 36), 12, 7, (G,), -74, -74, 24)
    ring(q, 170, 136, 8, -140, 140, (17, 20), (21, 26), 8.5, 5, (R1, (("fe", "fe_d"), ("fe_l", "fe"), ("og", "fe"), ("og", "fe_l"))), -74, -74, 6)
def _legs():
    for s in (1, -1):
        q, d = part(f"Leg{LR(s)}", (s * 24, -36, 66), "Body")
        beinkette(q, [(s * 21, -32, 64, 7.6, 11), (s * 23, -35, 46, 7.2, 10.5), (s * 26, -39, 30, 7, 10), (s * 31, -43, 14, 9.5, 11)], ("ge_d", "ge", "ge_d"))
        for z, x in ((47, 26), (31, 28)): pk._pillow0(q, (s * x, -36 - (47 - z) * .2 - 10, z), (8, 3, 5.5), M["ge_l"], (0, -1, 0), (0, 0, 1), .24, .86)
        for i in (-1, 0, 1): flamme(q, (s * (24 + i * 8), -40 + abs(i) * 4, 84), (s * (25 + i * 10), -46 + abs(i) * 6, 50 + abs(i) * 4), 9, 9, waist=.5, voll=.8, keys=R1)
        flamme(q, (s * 29, -30, 84), (s * 32, -22, 55), 9, 5, ref=(0, 1, 0), waist=.5, voll=.8, keys=R1)
        for t, L, k in ((-.36, 24, "ge"), (.12, 30, "ge_l"), (1.0, 30, "ge")):
            f = V((s * t, -1, 0)).normalized(); P = V((s * 34, -44, 0)); zehe(q, P, f, 8.2, L, 17, k, "ge_d"); e = P + f * (L - 6)
            horn(q, [(*(e + V((0, 0, 11))), 7), (*(e + f * 9 + V((0, 0, 13))), 6.6), (*(e + f * 18 + V((0, 0, 8))), 4.4), (*(e + f * 24 + V((0, 0, 1))), .8)], (("ge_l", "ge"), ("sch", "ge"), ("sch", "ge_l")), 6)
        horn(q, [(s * 32, -38, 11, 8), (s * 32, -26, 14, 7), (s * 32, -18, 9, 4.6), (s * 32, -15, 1, .8)], (("ge", "ge_d"), ("ge_l", "ge"), ("ge_l", "ge")), 6)
def _head():
    q, d = part("Head", (0, -76, 166), "Body"); HT = pk.dicht(((-117, 174, 194, 15), (-106, 165, 203, 22), (-90, 160, 210, 27), (-72, 160, 211, 27), (-58, 166, 204, 21)), 18); pk.ybody(q, HT, pk.ton(("fe", 5), ("fe_l", 3), ("fe_d", 2)), n=16, ex=.7, front="fe", back="fe_d")
    # Schnabel mit Haken
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-.55, z0), (.55, z0), (1, z0 + (z1 - z0) * .42), (.34, z1), (-.34, z1), (-1, z0 + (z1 - z0) * .42))] for y, w, z0, z1 in ((-94, 18, 164, 180), (-108, 17, 163, 188), (-120, 13, 162, 187), (-128, 8, 159, 179), (-131, 5.5, 159, 171))], M["ge"]); horn(q, [(0, -122, 172, 8), (0, -127, 166, 6.6), (0, -128.5, 158, 4), (0, -127, 151, .8)], (("ge", "ge_d"),), 6, up=(1, 0, 0))
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-94, 13, 158, 165), (-110, 10, 157, 164), (-120, 5, 158, 163))], M["ge_d"])
    pk.bp.loft(q, [[p3(x * w, y, z + e) for x, e in ((-1, -2), (1, -2), (.4, 2), (-.4, 2))] for y, w, z in ((-108, 6, 188), (-120, 5, 187), (-129, 3, 179))], M["ge_l"])
    for s in (1, -1):
        blick(q, s, 16, 184, 8.4, 4.4, 4.5, .8, ("rimm", "weiss", "eye", "dot"), None, pup=None, glanz=False, rand=1.4)
        balken(q, (s * 5, -121, 187), (s * 36, -78, 210), (s * .5, -.7, .9), 11, 9, "wr", 11)
        # Wangenfedern
        for a, b, w, k in (((21, -84, 171), (24, -44, 163), 7, R1), ((24, -84, 180), (31, -34, 178), 8, R1), ((24, -82, 190), (33, -42, 190), 8, R1), ((24, -98, 170), (34, -70, 163), 8, R1), ((26, -96, 176), (37, -72, 183), 7, O1)): flamme(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), w, 7, ref=(0, -.3, 1), waist=.48, voll=.78, keys=k)
        flamme(q, (s * 12, -98, 202), (s * 31, -36, 245), 7.2, 8, ref=(1, 0, -.5), waist=.52, voll=.76, keys=K1); flamme(q, (s * 19, -92, 201), (s * 44, -20, 228), 7.2, 8, ref=(1, 0, -.8), waist=.52, voll=.76, keys=K1); flamme(q, (s * 23, -86, 196), (s * 36, -21, 201), 9, 8, ref=(.4, 0, -1), waist=.52, voll=.76, keys=K1)
        flamme(q, (s * 8, -107, 195), (s * 14, -70, 222), 8, 6, ref=(1, 0, -.4), waist=.5, voll=.78, keys=R1)
    flamme(q, (0, -106, 197), (0, -60, 242), 9, 7, waist=.52, voll=.78, keys=K1); flamme(q, (0, -96, 204), (0, -44, 267), 11, 9, waist=.55, voll=.8, keys=K1)
    flamme(q, (0, -115, 187), (0, -90, 209), 10, 5, waist=.5, voll=.8, keys=(("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe"), ("fe_l", "fe")))
    for a, b in (((0, -60, 188), (0, -40, 206)), ((8, -60, 188), (24, -42, 203)), ((-8, -60, 188), (-24, -42, 203)), ((10, -60, 186), (31, -42, 190)), ((-10, -60, 186), (-31, -42, 190)), ((0, -62, 196), (0, -48, 176)), ((16, -64, 198), (26, -48, 182)), ((-16, -64, 198), (-26, -48, 182)), ((9, -64, 184), (14, -50, 166)), ((-9, -64, 184), (-14, -50, 166))): flamme(q, a, b, 9, 6, waist=.5, voll=.8, keys=R1)
ARM = ((16, -46, 131), (32, -31, 145), (50, -13, 162), (59, -3, 184), (59, 2, 205), (65, 11, 225))
TIP = ((103, 93, 287), (119, 125, 256), (124, 122, 215), (116, 102, 174), (103, 74, 143), (84, 44, 118), (62, 16, 105), (43, 0, 104))
WUR = ((66, 12, 226), (62, 6, 214), (60, 2, 200), (59, -3, 184), (54, -9, 169), (46, -17, 157), (37, -26, 148), (28, -35, 140))
BR = (15, 18, 18, 16.5, 15, 13, 11, 9)
def _wings():
    for s in (1, -1):
        q, d = part(f"Wing{LR(s)}", (s * 16, -44, 132), "Body"); S = lambda p: V((s * p[0], p[1], p[2])); T = [S(p) for p in TIP]; W = [S(p) for p in WUR]
        for i in range(8):
            r = T[max(i - 1, 0)] - T[min(i + 1, 7)]; A, B = W[i], T[i]; w = BR[i]
            flamme(q, tuple(A.lerp(B, .22)), tuple(B), w, 5.5, ref=tuple(r), waist=.55, voll=.84, keys=G1)
            flamme(q, tuple(A.lerp(B, .1)), tuple(A.lerp(B, .74)), w * .9, 8, ref=tuple(r), waist=.55, voll=.8, keys=O1)
            flamme(q, tuple(A), tuple(A.lerp(B, .5)), w * .82, 10.5, ref=tuple(r), waist=.55, voll=.8, keys=R1)
            if i < 7: flamme(q, tuple((W[i] + W[i + 1]) / 2), tuple(((W[i] + W[i + 1]) / 2).lerp((T[i] + T[i + 1]) / 2, .3)), w * .66, 12, ref=tuple(r), waist=.55, voll=.8, keys=W1)
        beinkette(q, [(s * x, y, z, r, r) for (x, y, z), r in zip(ARM, (7.5, 8.6, 9, 9, 8.6, 7.8))], ("wr", "wr_l", "wr", "wr_l", "wr"), (0, 0, 1))
        flamme(q, (s * 63, 8, 218), (s * 81, 39, 259), 10, 10, waist=.45, voll=.8, keys=(("fe_d", "wr"), ("fe", "fe_d"), ("fe_l", "fe"), ("fe_l", "fe")))
def _tail():
    q, d = part("Tail", (0, -8, 92), "Body"); KT = (("wr_l", "wr"), ("fe", "fe_d"), ("og", "og_d"), ("ge", "og_l"), ("ge_l", "ge"), ("sch", "ge_l")); KD = (("wr", "wr_d"), ("fe_d", "wr"), ("og_d", "fe"), ("og_l", "og"), ("ge", "ge_d"), ("ge_l", "ge"))
    def f(P_, w, k):
        B = (.55, .75, .88, .98, 1.02)[:len(P_) - 2] + (.92, .3); platt(q, [(*p, w * b) for p, b in zip(P_, B)], k)
    for s in (1, -1):
        f([(s * 5, -14, 84), (s * 9, 6, 68), (s * 13, 16, 46), (s * 17, 24, 26), (s * 21, 36, 10), (s * 25, 54, 1)], 13, KD)
        f([(s * 7, -12, 92), (s * 14, 16, 78), (s * 18, 38, 56), (s * 24, 55, 32), (s * 33, 74, 11), (s * 40, 96, 1)], 11, KT)
        f([(s * 5, -12, 98), (s * 10, 26, 84), (s * 14, 54, 65), (s * 18, 74, 43), (s * 22, 96, 23), (s * 25, 124, 12)], 13, KT)
    f([(0, -14, 80), (0, 4, 62), (0, 12, 42), (0, 20, 22), (0, 28, 10), (0, 38, 3)], 14, KD); f([(0, -12, 90), (0, 18, 74), (0, 40, 50), (0, 56, 26), (0, 72, 10), (0, 92, 1)], 15, KT); f([(0, -14, 102), (0, 28, 88), (0, 56, 69), (0, 78, 46), (0, 100, 26), (0, 131, 14)], 14, KT)
    for x, z in ((0, 106), (11, 102), (-11, 102)): flamme(q, (x, -26, z), (x * 1.4, 22, z - 14), 11, 8, waist=.5, voll=.82, keys=W1)
@_gr
def platt(q, P_, keys, dick=.8):
    """Lange gebogene Feder: P_ = [(x, y, z, halbe Breite)], Mittelgrat, jede Haelfte eigener Ton."""
    C = [V((p[0], p[1], max(p[2], p[3] * dick * 1.35))) for p in P_]; R = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s = V((1, 0, 0)); s = (s - t * s.dot(t)).normalized(); u = t.cross(s); w = P_[i][3]; R.append([p3(*(c + s * (a * w) + u * (b * w * dick))) for a, b in ((1, 0), (.62, .8), (0, 1), (-.62, .8), (-1, 0), (-.62, -.8), (0, -1), (.62, -.8))])
    schal(q, R, lambda i, j: keys[min(i, len(keys) - 1)][0 if j in (0, 1, 6, 7) else 1])
STEPS = [("body", _body), ("legs", _legs), ("tail", _tail), ("wings", _wings), ("head", _head)]
pk.main("Phoenix", "phoenix", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Head", .7)], mix=float(os.environ.get('MIX', .65)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 4))), shots=[((0, -120, 185), 0, 5, 150), ((0, -90, 190), 70, 5, 200), ((60, 20, 200), 20, 10, 260), ((0, 60, 60), 130, 15, 240)])
