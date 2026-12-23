"""Obsidian-Nashorn - Bubble-Safari-Pet (Vulkan, Legendaer) nach Konzepte/ansichten-obsidiannashorn.webp. KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=24)
COL = dict(FARBEN, ob="#4A4064", ob_l="#5F537E", ob_h="#7A6CA2", ob_d="#372F4E", ob_dd="#28223A"); FUR = ("ob", "ob_l", "ob_d", "ob_h", "ob_dd"); AZ = 73
ob = pk.ton(("ob", 5), ("ob_l", 2), ("ob_d", 3)); Y = lambda u, x=0: y_side(u, x, AZ)
BT = pk.dicht(((-84, 84, 172, 44), (-62, 62, 190, 52), (-30, 56, 200, 57), (5, 53, 198, 57), (40, 53, 188, 58), (75, 60, 178, 54), (108, 74, 168, 48), (134, 92, 152, 38)), 24)
def grat(q, y0, y1, z0, z1, w, h, keys=("ob", "ob_h", "ob_l"), vor=0.0):
    """Rueckenplatte quer ueber den First: vorne y0/z0 hoch, hinten y1/z1; w halbe Breite, h Dicke, First in der Mitte."""
    with grp(q):
        R = [[p3(x * w * k, y, z + e * h - abs(x) * w * .42) for x, e in ((-1, -1), (1, -1), (1, 0), (.55, .25), (0, 0 if False else .3), (-.55, .25), (-1, 0))] for k, y, z in ((.72, y0 - vor, z0 - 5), (.96, y0 + 3, z0), (1, (y0 + y1) / 2, (z0 + z1) / 2 + 1), (.74, y1, z1 - 3))]
        schal(q, R, lambda i, j: keys[0] if j in (0, 1, 6) else keys[1] if (j in (2, 5)) or i == 0 else keys[2])
def _body():
    gluehen(); q, d = part("Body", (0, 10, 110)); R = pk.ybody(q, BT, ob, n=18, ex=.7, front="ob_d", back="ob_d"); H = Haut(q, R, 1.02)
    # Kamm: grosse Spitze ueber den Schultern, dann Platten bis zum Schwanz
    schal(q, [[p3(x * k, y, z) for x, y, z in P_] for k, P_ in ((1, ((-27, -40, 168), (27, -40, 168), (27, -12, 168), (-27, -12, 168))), (1, ((-27, -66, 196), (27, -66, 196), (27, -14, 200), (-27, -14, 200))), (1, ((-19, -58, 215), (19, -58, 215), (19, -17, 220), (-19, -17, 220))), (1, ((-1.5, -38, 240), (1.5, -38, 240), (1.5, -28, 241), (-1.5, -28, 241))))], lambda i, j: (("ob_d",) * 4, ("ob", "ob_l", "ob_d", "ob_h"), ("ob_l", "ob_h", "ob", "ob_h"))[i][j])
    grat(q, -26, 25, 224, 218, 33, 26); grat(q, 14, 62, 203, 209, 44, 20); grat(q, 48, 102, 197, 187, 38, 18, vor=2); grat(q, 92, 142, 184, 152, 32, 18, vor=2)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        facette(q, [(-64, 118), (-58, 168), (-22, 202), (8, 188), (26, 154), (20, 122), (-8, 108), (-44, 100)], 44, 92, ("ob_d", "ob_l", "ob"), .62, (0, -6), s, .27); facette(q, [(-58, 112), (-46, 122), (-14, 134), (20, 118), (6, 104), (-46, 92)], 60, 90, ("ob_d", "ob_h", "ob"), .66, (0, -4), s, .15)
        facette(q, [(58, 144), (68, 160), (108, 162), (126, 128), (118, 104), (82, 92)], 42, 84, ("ob_d", "ob_l", "ob"), .66, (0, -4), s, .2); facette(q, [(-72, 168), (-62, 184), (-44, 196), (-34, 176), (-54, 160)], 34, 66, ("ob_d", "ob_h", "ob"), .7, (0, 0), s, .5)
        for y, z, w, h, k in ((46, 118, 13, 13, "ob"), (28, 84, 13, 14, "ob_d"), (52, 88, 13, 13, "ob_l"), (28, 112, 9, 12, "ob_d"), (4, 80, 13, 12, "ob"), (24, 62, 13, 8, "ob_l")): r = H(v, y, z); r and pk._pillow0(q, tuple(r[0]), (w, 6, h), M[k], tuple(r[1]), (0, 0, 1), .24, .86)
        riss(q, H, v, [(Y(8, 45), 188), (Y(24, 55), 180), (Y(35, 60), 164), (Y(33, 62), 142), (Y(48, 62), 138), (Y(55, 62), 150), (Y(76, 62), 156), (Y(80, 60), 168), (Y(106, 58), 168), (Y(122, 52), 154), (Y(128, 50), 138), (Y(133, 46), 124)], 4)
        riss(q, H, v, [(Y(-18, 62), 90), (Y(-10, 62), 103), (Y(5, 62), 101), (Y(8, 62), 92)], 3.8); riss(q, H, v, [(Y(5, 62), 103), (Y(12, 62), 114)], 3.6)
        P_ = [(s * 58, -74, 172), (s * 63, -80, 158), (s * 62, -84, 138), (s * 66, -84, 124), (s * 60, -86, 114), (s * 62, -88, 98), (s * 64, -86, 86)]
        with grp(q):
            for a, b in zip(P_, P_[1:]): balken(q, a, b, (s * .75, -1, 0), 6.5, 11, "la_l"); balken(q, V(a) + V((s, -3, 0)), V(b) + V((s, -3, 0)), (s * .75, -1, 0), 3.6, 11, "lv_l")
        riss(q, H, "back", [(s * 50, 148), (s * 43, 158), (s * 30, 154), (s * 25, 134), (s * 15, 130)], 4); riss(q, H, "back", [(s * 25, 131), (s * 32, 118), (s * 34, 102), (s * 41, 96), (s * 41, 82)], 4)
def _legs():
    for s in (1, -1):
        for nm, y, A in (("F", -68, ((48, -56, 116, 30, 30), (51, -58, 92, 27, 28), (50, -60, 70, 25, 25), (50, -62, 40, 27, 28))), ("B", 104, ((46, 96, 124, 28, 36), (48, 100, 92, 27, 32), (48, 108, 66, 25, 27), (47, 110, 40, 26, 28)))):
            q, d = part(f"Leg{nm}{LR(s)}", (s * A[0][0], A[0][1], A[0][2] - 10), "Body"); x = 49 if nm == "F" else 45
            for k, (a, b) in enumerate(zip(A, A[1:])):
                a, b = V(a), V(b); z1, z0 = a.z, b.z; 
            P_ = [(z, yy, xx, ry, rx) for xx, yy, z, rx, ry in A[::-1]]; f = lambda z: next(tuple(p + (r - p) * (z - a[0]) / (b[0] - a[0]) for p, r in zip(a, b)) for a, b in zip(P_, P_[1:]) if z <= b[0] + .01)
            for z0, z1, g, k in ((38, 57, 1.02, "ob"), (56, 76, .97, "ob_l"), (75, 98, 1.04, "ob"), (97, 116, 1.0, "ob_d")):
                a, b = f(z0), f(z1); pk._limb0(q, [(s * a[2], a[1], z0, a[4] * g * .96, a[3] * g * .96), (s * a[2], a[1], z0 + 3, a[4] * g, a[3] * g), (s * b[2], b[1], z1 - 3, b[4] * g, b[3] * g), (s * b[2], b[1], z1, b[4] * g * .93, b[3] * g * .93)], M[k], .24, (0, 1, 0))
                for t in (-.5, .5): pk._pillow0(q, (s * a[2] + t * a[4] * .98, (a[1] + b[1]) / 2 - (a[3] + b[3]) / 2 * g, (z0 + z1) / 2), (a[4] * .44, 3.4, (z1 - z0) * .4), M["ob_h" if (t > 0) == (z0 < 60) else "ob_l"], (0, -1, .12), (0, 0, 1), .2, .88); pk._pillow0(q, (s * (a[2] + a[4] * g), a[1] + (t * a[3] * .98 if z0 in (38, 75) else t * 2), (z0 + z1) / 2), (a[3] * (.44 if z0 in (38, 75) else .8), 3.4, (z1 - z0) * .4), M["ob_l" if t > 0 else "ob"], (s, 0, .1), (0, 0, 1), .2, .88)
                pk._pillow0(q, (s * a[2], a[1] + a[3] * g, (z0 + z1) / 2), (a[4] * .8, 3.4, (z1 - z0) * .4), M["ob_l"], (0, 1, .1), (0, 0, 1), .2, .88)
            pk._limb0(q, [(s * x, y + 3, 0, 33, 32), (s * x, y + 3, 24, 33, 32), (s * x, y + 5, 39, 28, 27)], M["ob"], .22, (0, 1, 0))
            for t in (-1, 0, 1):
                e = V((s * x + t * 21.5, y - 21, 0)); fw = (t * .1, -1, 0); zehe(q, e + V((0, 12, 0)), fw, 10.4, 17 - 2 * abs(t), 37 - 2 * abs(t), "ob_h" if t else "ob_l", "ob"); zehe(q, e, fw, 9.4, 18 - 3 * abs(t), 23 - 1.5 * abs(t), "og_l", "og")
                if t: pk._pillow0(q, (s * (x + 32), y + 5 + t * 14, 16), (13, 3.4, 15), M["ob_l" if t > 0 else "ob_h"], (s, 0, .12), (0, 0, 1), .22, .84)
            for t in (-.5, .5): pk._pillow0(q, (s * x + t * 33, y + 34, 18), (15, 4, 16), M["ob_l"], (0, 1, .1), (0, 0, 1), .2, .88)
HT = pk.dicht(((-168, 84, 112, 24), (-150, 80, 122, 32), (-128, 78, 140, 40), (-104, 78, 162, 44), (-78, 82, 172, 44)), 24)
def _head():
    q, d = part("Head", (0, -78, 130), "Body"); pk.ybody(q, HT, ob, n=16, ex=.6, front="ob", back="ob_d")
    klotz(q, [(-18, 72), (18, 72), (20, 92), (14, 97), (-14, 97), (-20, 92)], -186, -160, "ob"); klotz(q, [(-19, 58), (19, 58), (21, 71), (-21, 71)], -176, -130, "ob_l"); klotz(q, [(-30, 62), (30, 62), (36, 80), (-36, 80)], -160, -100, "ob_d")
    pk.bp.loft(q, [[p3(x * k, y, z + e) for x, e in ((-1, 0), (1, 0), (.8, 7), (-.8, 7))] for k, y, z in ((22, -182, 98), (30, -166, 104), (24, -146, 120), (20, -118, 154), (24, -88, 170))], M["ob_l"])
    horn(q, [(0, -152, 112, 20), (0, -168, 122, 20.5), (0, -186, 140, 18.5), (0, -199, 163, 13.5), (0, -207, 189, 8), (0, -210, 216, 1)], (("og_d", "og"), ("og", "og_l"), ("ge", "ge_d"), ("ge_l", "ge"), ("ge_l", "ge_l")), 8, up=(0, 1, 0))
    horn(q, [(0, -132, 142, 14), (0, -148, 160, 11.5), (0, -155, 177, 7), (0, -151, 193, 1)], (("ob", "ob_l"), ("ob_l", "ob_h"), ("ob_h", "ob_h")), 6, up=(0, 1, 0))
    for s in (1, -1):
        klotz(q, [(s * 20, 74), (s * 33, 82), (s * 36, 102), (s * 24, 106), (s * 18, 92)], -178, -150, "ob_l"); pk._pillow0(q, (s * 35, -160, 91), (6, 2.4, 7), M["rimm"], (s, -.5, 0)); 
        blick(q, s, 31, 114, 10.5, 6.6, 5.5, .8, ("la_r", "lv_l", "eye", "dot"), None, pup=None, glanz=False, rand=2.6)
        balken(q, (s * 20, -158, 120), (s * 46, -106, 153), (s * .45, -.8, .9), 22, 14, "ob_h", 22); pk._pillow0(q, (s * 43, -100, 112), (17, 7, 16), M["ob_l"], (s, -.2, 0), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 40, -124, 90), (17, 7, 11), M["ob"], (s, -.4, -.1), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 42, -90, 138), (14, 7, 11), M["ob_d"], (s, 0, .2), (0, 0, 1), .26, .84); pk._pillow0(q, (s * 38, -94, 76), (16, 8, 12), M["ob_d"], (s, 0, -.3), (0, 0, 1), .26, .84)
        # Ohr
        e, _ = part(f"Ear{LR(s)}", (s * 40, -90, 162), "Head"); n = V((s * .55, -1, .1)).normalized(); a_ = V((s, 0, 0)); a_ = (a_ - n * a_.dot(n)).normalized(); O = V((s * 45, -92, 0)); Q = lambda P_, d_: [p3(*(O + a_ * a + V((0, 0, z)) + n * d_)) for a, z in P_]
        U = [(-6, 156), (-14, 176), (-10, 196), (11, 213), (21, 188), (15, 166)]; I = [(-1, 163), (-6, 178), (-3, 190), (8, 200), (13, 184), (9, 170)]
        with grp(e): schal(e, [Q(U, -9), Q(U, 3), Q([(a * .8 + 1, 184 + (z - 184) * .86) for a, z in U], 7)], lambda i, j: ("ob_l", "ob_h")[(i + j) % 2] if i else "ob_l"); schal(e, [Q(I, 2), Q(I, 8.5)], lambda i, j: "og"); schal(e, [Q([(a * .6 + 1.5, 182 + (z - 182) * .6) for a, z in I], 6), Q([(a * .6 + 1.5, 182 + (z - 182) * .6) for a, z in I], 9.6)], lambda i, j: "og_l")
def _tail():
    q, d = part("Tail", (0, 136, 142), "Body")
    for a, b, k in zip([(0, 128, 146, 15, 15), (0, 146, 128, 12, 12), (0, 158, 112, 10.5, 10.5)], [(0, 148, 126, 12.5, 12.5), (0, 160, 110, 10.5, 10.5), (0, 178, 104, 9.5, 9.5)], ("ob_l", "ob", "ob_l")): pk._limb0(q, [a, b], M[k], .28, (1, 0, 0))
    pk.bp.gem(q, p3(0, 166, 102), V((0, 1, .25)), .19, .46, [M[k] for k in ("ob_h", "ob_l", "ob")], sides=6, waist=.4)
STEPS = [("body", _body), ("legs", _legs), ("head", _head), ("tail", _tail)]
pk.main("Obsidiannashorn", "obsidiannashorn", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Head", .7)], sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 2))), shots=[((0, -140, 120), 0, 5, 150), ((0, -130, 140), 70, 5, 200), ((0, 0, 140), 80, 20, 260), ((0, 150, 120), 150, 10, 200)])
