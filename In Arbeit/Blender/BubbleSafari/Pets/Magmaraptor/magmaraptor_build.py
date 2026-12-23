"""Magma-Raptor - Bubble-Safari-Pet (Vulkan, Episch) nach Konzepte/ansichten-magmaraptor.webp. KEINE Plattform. Schrittstellung: rechtes Bein weiter vorne."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=20)
COL = dict(FARBEN, br="#7C323C", br_l="#98484F", br_d="#5A222B", br_h="#AE5F64", rimm="#2A1018"); FUR = ("br", "br_l", "br_d", "br_h"); AZ = 75
br = pk.ton(("br", 5), ("br_l", 3), ("br_d", 2)); ora = pk.ton(("og", 5), ("og_l", 2), ("og_d", 2)); Y = lambda u, x=0: y_side(u, x, AZ)
FLR = (("rt", "rt_d"), ("og", "rt"), ("ge_l", "ge"), ("ge_l", "ge_d"))
BT = ((-92, 112, 150, 17), (-80, 98, 163, 25), (-66, 88, 167, 29), (-54, 84, 167, 31), (-39, 82, 165, 31), (-20, 84, 162, 31), (-5, 88, 157, 29), (12, 93, 154, 27), (26, 98, 150, 24), (41, 103, 148, 22), (62, 109, 146, 19), (77, 114, 147, 17), (94, 119, 148, 14), (106, 123, 149, 12.5), (117, 127, 150, 11), (126, 130, 150, 10), (142, 135, 151, 8))
STR = {2: .35, 4: -.1, 6: -.15, 8: 0, 10: .1, 12: .2, 14: .2}
def _body():
    gluehen(); q, d = part("Body", (0, -20, 120)); n = 16
    def mat(i, j):
        s_ = math.sin(math.radians(pk.ang(j, n)))
        return M[("ge_l", "ge")[j % 2]] if i in STR and s_ > STR[i] + (.12 if j % 2 else 0) else ora(i, j) if s_ < -.55 else br(i, j)
    R = pk.ybody(q, BT[:9], mat, n=n, ex=.72, front="og", back="br_d"); H = Haut(q, R, 1.01)
    for k, (z, w, h) in enumerate(((146, 17, 9), (128, 19, 10), (110, 18, 9), (94, 14, 8))): r = H("front", 0, z); r and pk._pillow0(q, tuple(r[0]), (w, 5, h), M[("og", "og_l")[k % 2]], tuple(r[1]), (0, 0, 1), .2, .88)
    pk._pillow0(q, (0, -74, 85), (12, 14, 8), M["og_d"], (0, -.6, -1), (0, 1, 0), .24, .8)
    t, _ = part("Tail", (0, 24, 126), "Body"); T = tuple(BT[8:]); pk.ybody(t, T, lambda i, j: mat(i + 8, j), n=n, ex=.72, front="br_d", back="br_d")
    f, _ = part("Tail2", (0, 124, 140), "Tail")
    for x, u, z, x1, u1, z1, w, dd in ((0, 120, 146, 0, 158, 191, 10, 12), (0, 130, 144, 0, 194, 188, 11, 14), (0, 134, 140, 0, 190, 152, 9, 10)): flamme(f, (x, Y(u), z), (x1, Y(u1), z1), w, dd, waist=.46, keys=FLR)
    for s in (1, -1): flamme(f, (s * 4, Y(126), 141), (s * 24, Y(176), 160), 9, 10, waist=.46, keys=FLR)
def _arms():
    for s in (1, -1):
        q, d = part(f"Arm{LR(s)}", (s * 28, -78, 140), "Body")
        beinkette(q, [(s * 21, -76, 150, 9.5, 14), (s * 30, -80, 134, 11, 14), (s * 43, -86, 114, 11, 12)], ("br_l", "br"), (1, 0, 0)); beinkette(q, [(s * 44, -82, 114, 10.5, 11), (s * 41, -104, 117, 10, 10), (s * 31, -126, 118, 11, 9)], ("br", "br_l"), (0, 0, 1)); pk._pillow0(q, (s * 29, -90, 136), (9.5, 5, 9), M["br_h"], (s * .5, -1, .3), (0, 0, 1), .24, .86)
        for x, y, z in ((16, -126, 116), (31, -131, 112), (41, -122, 116)): beinkette(q, [(s * (x * .7 + 11), y + 12, 119, 6.5, 6.5), (s * x, y, z + 2, 6, 6.5)], ("br_l",), (0, 0, 1)); horn(q, [(s * x, y - 1, z + 4, 5.6), (s * (x + .5), y - 7, z - 5, 5.4), (s * (x + .5), y - 6, z - 15, 3.4), (s * x, y - 1, z - 23, .8)], (("kn", "kn_d"),), 6, up=(1, 0, 0))
def _legs():
    for s in (1, -1):
        o = 0 if s > 0 else -34; q, d = part(f"Leg{LR(s)}", (s * 28, -36 + o * .5, 112), "Body"); A = [(24, -36 + o * .55, 126, 15, 22), (28, -36 + o * .6, 100, 12.5, 24), (36, -26 + o * .75, 78, 12.5, 22), (36, -12 + o * .95, 58, 12, 15), (36, -18 + o, 40, 11.5, 13), (37, -26 + o, 20, 12, 13)]
        beinkette(q, [(s * a[0], *a[1:]) for a in A], ("br_l", "br", "br_l", "br_d", "br")); v = "left" if s > 0 else "right"; H = Haut(q)
        for u, z, w, h, k in ((-36, 116, 17, 11, "br_l"), (-44, 92, 13, 11, "br"), (-24, 88, 12, 12, "br_l")): r = H(v, u + o * .55, z); r and pk._pillow0(q, tuple(r[0]), (w, 4, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
        for vv in ("front", "back"):
            for z, x, w, h, k in ((104, 33, 15, 10, "br_l"), (82, 37, 14, 9, "br"), (42, 35, 11, 9, "br_l")): r = H(vv, s * x, z); r and pk._pillow0(q, tuple(r[0]), (w, 3.4, h), M[k], tuple(r[1]), (0, 0, 1), .2, .88)
        H = Haut(q); riss(q, H, v, [(-32 + o * .7, 90), (-30 + o * .75, 78), (-18 + o * .85, 72), (-12 + o * .95, 60), (-18 + o, 44)], 3.2)
        for vv in ("front", "back"): riss(q, H, vv, [(s * 28, 60), (s * 36, 57), (s * 42, 60)], 3); riss(q, H, vv, [(s * 37, 57), (s * 39, 42)], 3)
        y = -40 + o; pk._limb0(q, [(s * 43, y + 6, 0, 24, 26), (s * 43, y + 6, 13, 24, 26), (s * 39, y + 10, 24, 16, 18)], M["br"], .22, (0, 1, 0)); pk._pillow0(q, (s * 43, y + 33, 10), (20, 3, 9), M["br_l"], (0, 1, 0), (0, 0, 1), .2, .88)
        for x in (28, 46): zehe(q, (s * x, y - 10, 0), (s * .08, -1, 0), 8.4, 18, 20, "br_l", "br"); horn(q, [(s * x, y - 21, 12, 6.6), (s * (x + 1), y - 30, 11, 6.4), (s * (x + 1.5), y - 38, 6, 4), (s * (x + 2), y - 43, 1.5, .8)], (("kn", "kn_d"),), 6)
        pk._pillow0(q, (s * 48, y - 4, 24), (9, 10, 10), M["br_l"], (s * .7, -.8, .3), (0, 0, 1), .26, .86)
        horn(q, [(s * 47, y - 8, 26, 9), (s * 54, y - 20, 34, 9.6), (s * 62, y - 32, 32, 8.6), (s * 68, y - 42, 21, 6.4), (s * 72, y - 47, 8, 3.4), (s * 73, y - 47, 0, .7)], (("kn", "kn_d"),), 7)
def _head():
    k, _ = part("Neck", (0, -84, 150), "Body"); C = [(0, -72, 138, 25, 24), (0, -84, 158, 21, 22), (0, -96, 178, 19, 19), (0, -101, 198, 19, 17)]; n = 14; pk.tube(k, C, lambda i, j: br(i, j), n, seed=3, ex=.7, sub=2)
    for z, y, w in ((150, -103, 17), (164, -109, 16), (177, -114, 15)): pk._pillow0(k, (0, y, z), (w, 6, 7.6), M["og" if z != 164 else "og_l"], (0, -1, -.35), (0, 0, 1), .2, .9)
    for s in (1, -1):
        for z, y, kk in ((150, -92, "og_d"), (164, -98, "og"), (177, -104, "og_d")): pk._pillow0(k, (s * 17, y, z), (9, 4, 7), M[kk], (s, -.6, -.2), (0, 0, 1), .2, .9)
    q, d = part("Head", (0, -100, 196), "Neck"); HT = pk.dicht(((-196, 194, 209, 14), (-184, 191, 213, 18), (-162, 191, 214, 21), (-146, 191, 222, 27), (-126, 192, 230, 32), (-108, 192, 228, 32), (-94, 194, 216, 27)), 18); pk.ybody(q, HT, br, n=16, ex=.6, front="br_l", back="br_d")
    klotz(q, [(-13, 197), (13, 197), (15, 205), (10, 212), (-10, 212), (-15, 205)], -201, -186, "br_l"); pk.bp.loft(q, [[p3(x * w, y, z + e) for x, e in ((-1, 0), (1, 0), (.8, 6), (-.8, 6))] for y, w, z in ((-196, 9, 208), (-170, 12, 213), (-148, 11, 221), (-124, 12, 229), (-104, 11, 226))], M["br_l"])
    for s in (1, -1):
        pk._pillow0(q, (s * 9, -201, 206), (2.6, 1.6, 2.4), M["rimm"], (s * .3, -1, 0)); pk._pillow0(q, (s * 20, -168, 198), (17, 4.5, 6), M["br"], (s, -.25, 0), (0, 0, 1), .2, .88); pk._pillow0(q, (s * 32, -128, 200), (14, 7, 7.5), M["br_l"], (s, -.25, 0), (0, 0, 1), .22, .88); pk._pillow0(q, (s * 34, -106, 205), (13, 8, 11), M["br"], (s, 0, .1), (0, 0, 1), .24, .86)
        blick(q, s, 20, 212, 8, 6.2, 4, .95, ("rimm", "lv_l", "eye", "dot"), None, pup=None, glanz=False, rand=2.2); balken(q, (s * 9, -164, 215), (s * 32, -112, 231), (s * .5, -.6, 1), 15, 11, "br_h", 15)
        pk._pillow0(q, (s * 28, -122, 185), (13, 7, 9), M["og"], (s, -.3, 0), (0, 0, 1), .22, .88)
        for x, y, L in ((13, -186, 17), (5, -196, 11), (18, -170, 10), (20, -156, 12)): reisszahn(q, (s * x, y, 194), (s * x, y + 1, 194 - L), 4 if L > 11 else 3.4)
        flamme(q, (s * 11, -116, 224), (s * 36, Y(-38, 0), 270), 9.4, 15, ref=(1, 0, -.4), waist=.58, keys=FLR); flamme(q, (s * 24, -106, 216), (s * 51, Y(-30, 0), 244), 9, 14, ref=(1, 0, -.6), waist=.58, keys=FLR); flamme(q, (s * 24, -98, 206), (s * 34, Y(-42, 0), 210), 8, 11, ref=(1, 0, -1), waist=.5, keys=FLR); flamme(q, (s * 8, -146, 224), (s * 11, -140, 250), 6, 8, keys=ORA)
    flamme(q, (0, -136, 224), (0, Y(-80), 290), 15.5, 17, waist=.55, bow=3, keys=FLR)
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-184, 12, 189, 193), (-150, 18, 184, 193), (-122, 21, 176, 193))], M["mund_d"])
    j, _ = part("Jaw", (0, -120, 182), "Head"); K = [(-172, 148, 158, 13), (-160, 148, 162, 17), (-142, 157, 171, 20), (-126, 169, 182, 23), (-114, 176, 190, 24)]
    pk.bp.loft(j, [[p3(x * w, y, z) for x, z in ((-.8, z0), (.8, z0), (1, (z0 + z1) / 2), (1, z1), (-1, z1), (-1, (z0 + z1) / 2))] for y, z0, z1, w in K], M["og"]); pk.bp.loft(j, [[p3(x * w * .84, y, z1 + e) for x, e in ((-1, -3), (1, -3), (1, 1.4), (-1, 1.4))] for y, z0, z1, w in K], M["mund_d"]); pk.bp.loft(j, [[p3(x * w, y, z + f) for x, f in ((-1, 0), (1, 0), (.8, 5), (-.8, 5))] for y, z, w in ((-164, 159, 8), (-148, 167, 11), (-128, 181, 12))], M["mund"])
    for s in (1, -1):
        for x, y, z, L in ((10, -168, 157, 18), (4, -171, 157, 9), (16, -154, 164, 16), (18, -140, 172, 9)): reisszahn(j, (s * x, y, z), (s * x, y, z + L), 4 if L > 10 else 3)
STEPS = [("body", _body), ("arms", _arms), ("legs", _legs), ("head", _head)]
pk.main("Magmaraptor", "magmaraptor", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(keep=[("Head", .7), ("Jaw", .7)], mix=float(os.environ.get('MIX', .4)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 3))), shots=[((0, -150, 200), 0, 5, 130), ((0, -140, 205), 70, 5, 200), ((36, -60, 30), 40, 15, 140), ((0, 150, 150), 90, 10, 150)])
