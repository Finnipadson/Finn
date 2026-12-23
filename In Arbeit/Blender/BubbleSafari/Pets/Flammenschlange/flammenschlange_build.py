"""Flammenschlange - Bubble-Safari-Pet (Vulkan, Ungewoehnlich) nach Konzepte/ansichten-flammenschlange.webp. KEINE Plattform."""
import sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
import _tier; importlib.reload(_tier)
import _vulkan; importlib.reload(_vulkan)
from _vulkan import *
pk.fein(outline=.009, dichte=24)
COL = dict(FARBEN, sp="#E23A20", sp_l="#FF5A34", sp_d="#B42416", zu="#D02A40", go="#FFB62E", go_l="#FFCB4A", go_d="#F2911E", go_dd="#D9741A"); FUR = ("du", "du_l", "du_d"); AZ = 72
du = pk.ton(("du", 5), ("du_l", 3), ("du_d", 2)); Y = lambda u, x=0: y_side(u, x, AZ); CY = 17
def _body():
    gluehen(); q, d = part("Body", (0, CY, 30)); R = []; n = 12
    for a in range(0, 361, 12):
        t = math.radians(a); e = V((math.cos(t), math.sin(t), 0)); f = 1 if a < 300 or a > 420 else 1; k = max(0, 1 - abs((a - 48)) / 34); hh = 29 - 5 * k; c = e * 74 + V((0, CY, hh - .5))
        R.append([p3(*(c + e * (pk.sg(math.cos(b), .62) * (29 - 4 * k)) + V((0, 0, pk.sg(math.sin(b), .62) * hh)))) for b in [2 * math.pi * (i + .5) / n for i in range(n)]])
    pk.skin(q, R, du, seed=3, wide=(1, 2, 2), relief=1.5); H = Haut(q, R, 1.035)
    for v, u, z, w, h in (("front", -23, 25, 15, 17), ("front", 63, 29, 13, 16), ("left", -14, 25, 15, 17), ("left", 70, 28, 14, 17), ("back", 55, 30, 14, 17), ("back", -20, 24, 16, 18), ("right", -10, 27, 14, 17), ("right", 66, 27, 14, 17)): auf_splitter(q, H, v, u, z, w, h)
    for x, y, tr in ((-34, 84, 60), (26, 88, -70), (-66, 40, 20), (62, 60, -30), (-56, -38, -20)): auf_splitter(q, H, "top", x, y, 9, 14, tr, up=(0, 1, 0))
    for v, P_ in (("front", [(-76, 6), (-72, 18), (-76, 28), (-66, 36), (-60, 46)]), ("front", [(20, 4), (22, 16), (38, 24), (40, 36), (36, 44)]), ("left", [(24, 4), (26, 18), (38, 24), (38, 36), (32, 46)]), ("left", [(98, 22), (102, 32)]), ("back", [(30, 6), (28, 20), (16, 30), (14, 46)]), ("back", [(-70, 8), (-72, 22), (-66, 26)]), ("back", [(-54, 50), (-64, 44), (-76, 32)]), ("right", [(24, 6), (30, 22), (20, 34), (24, 48)]),
                  ("top", [(-20, 68), (-34, 88), (-38, 104)]), ("top", [(-46, 48), (-58, 36), (-62, 14), (-84, 6)]), ("top", [(50, 28), (60, 18), (62, 4)]), ("top", [(42, 96), (52, 104)])): riss(q, H, v, P_, 4.6)
    f, _ = part("Flamme", (72, 84, 50), "Body"); flamme(f, (66, 76, 42), (101, 114, 88), 18, 17, ref=(1, -.8, 0), waist=.42, keys=(("sp_d", "rt_d"), ("sp", "rt"), ("og_l", "og"), ("ge_l", "ge")))
C = [(2, -58, 8, 30, 27), (3, -60, 34, 32, 29), (2, -55, 60, 34, 31), (-2, -38, 86, 35, 33), (-7, -12, 108, 36, 34), (-10, 12, 130, 37, 35), (-9, 21, 154, 37, 35), (-5, 13, 178, 37, 33), (-2, -8, 196, 38, 30), (0, -26, 204, 38, 24)]
def _neck():
    q, d = part("Neck", (0, -20, 60), "Body"); R = pk.tube(q, C, du, 14, .7, 6, sub=1); H = Haut(q, R, 1.04)
    L = 15
    for k in range(L):                                                           # goldene Bauchschilde auf der Innenseite
        t = k * 7.55 / (L - 1) + .02; c, sd, up, tg, (rs, ru) = pk._tframe(C, t); inn = V((0, tg.z, -tg.y)) * -1; inn = inn if inn.dot(V((0, -1, -.35 if t > 4 else 0))) > 0 else -inn; inn = (inn - tg * inn.dot(tg)).normalized(); sd = V((1, 0, 0))
        hh = 8.4 if t > 5.4 else 11 if t < 4 else 9.6
        with grp(q):
            pk._pillow0(q, tuple(c + inn * (ru + .5)), (20.5, 6, hh), M[("go", "go_l")[k % 2] if t < 5.2 else ("go", "go_d")[k % 2]], tuple(inn), tuple(tg), .14, .9)
            for s in (1, -1): pk._pillow0(q, tuple(c + inn * (ru * .84) + sd * (s * 26)), (7, 6, hh * .98), M["go_d" if k % 2 else "go_dd"], tuple((inn + sd * s * 1.1).normalized()), tuple(tg), .14, .9)
    for z, x, w, h in ((187, -4, 11, 17), (133, -9, 11, 20), (90, -9, 11, 19)): auf_splitter(q, H, "back", x, z, w, h)
    for s in (1, -1):
        v = "left" if s > 0 else "right"
        for u, z, w, h, tr in ((Y(-6, 38), 203, 9, 17, 78 * s), (Y(38, 30), 172, 9, 17, 18 * s), (Y(38, 30), 128, 9, 16, -12 * s), (Y(-2, 34), 92, 8, 14, -24 * s)): auf_splitter(q, H, v, u, z, w, h, tr)
        riss(q, H, v, [(Y(10, 34), 204), (Y(24, 32), 196), (Y(34, 30), 184)], 4); riss(q, H, v, [(-36, 62), (-24, 66), (-16, 50)], 4.5)
UT = pk.dicht(((-122, 189, 210, 20), (-112, 187, 214, 25), (-92, 187, 217, 34), (-70, 187, 224, 42), (-48, 180, 228, 46), (-22, 180, 226, 46), (0, 186, 218, 38)), 17)
def _head():
    q, d = part("Head", (0, -18, 200), "Neck"); pk.ybody(q, UT, du, n=20, ex=.52, front="du_l", back="du_d")
    klotz(q, [(-14, 190), (14, 190), (17, 200), (12, 209), (-12, 209), (-17, 200)], -131, -112, "du_l"); pk.bp.loft(q, [[p3(x * k, y, z + e) for x, e in ((-1, 0), (1, 0), (.84, 7), (-.84, 7))] for k, y, z in ((15, -124, 205), (17, -104, 212), (14, -80, 219), (13, -46, 228), (15, -14, 226), (13, 10, 216))], M["du_l"])
    for s in (1, -1):
        pk._pillow0(q, (s * 10, -132, 201), (2.6, 1.5, 2), M["rimm"]); pk._pillow0(q, (s * 25, -112, 195), (12, 7, 7.5), M["du"], (s * .7, -1, 0), (0, 0, 1), .2, .9); pk._pillow0(q, (s * 38, -92, 195), (13, 6, 7), M["du_l"], (s, -.45, 0), (0, 0, 1), .2, .9); pk._pillow0(q, (s * 44, -68, 196), (13, 6, 7), M["du"], (s, -.2, 0), (0, 0, 1), .2, .9)
        blick(q, s, 28, 206, 10, 6, 5.5, .8, ("rimm", "lv_l", "ro_d", "dot"), None, pup=None, glanz=False, rand=2.2, yel2="lv")
        balken(q, (s * 11, -112, 209), (s * 37, -34, 232), (s * .55, -.6, 1), 20, 12, "du_l", 19)
        # Wangen
        pk._pillow0(q, (s * 47, -42, 206), (17, 7, 13), M["du_l"], (s, -.15, .1), (0, 0, 1), .26, .88); pk._pillow0(q, (s * 45, -40, 183), (16, 8, 14), M["du"], (s, -.25, -.1), (0, 0, 1), .26, .88); pk._pillow0(q, (s * 43, -14, 192), (13, 7, 16), M["du_d"], (s, .1, 0), (0, 0, 1), .26, .88); pk._pillow0(q, (s * 33, -14, 222), (12, 14, 8), M["du"], (s * .5, 0, 1), (0, 1, 0), .24, .9)
        reisszahn(q, (s * 18, -116, 190), (s * 17, -112, 163), 6.8, vor=2)
        flamme(q, (s * 13, -52, 224), (s * 15, -42, 258), 8, 9, keys=(("sp_d", "rt_d"), ("sp", "rt"), ("rt", "sp"), ("og", "rt")))
        flamme(q, (s * 15, -8, 222), (s * 38, 48, 263), 14, 19, ref=(1, 0, -.5), waist=.44); flamme(q, (s * 36, 0, 208), (s * 57, 52, 234), 12, 16, ref=(1, 0, -.6), waist=.42)
    flamme(q, (0, -30, 222), (0, 27, 289), 18, 22, waist=.44, bow=2)
    # Maul innen
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y, w, z0, z1 in ((-108, 14, 184, 188), (-70, 28, 176, 188), (-44, 34, 160, 188))], M["mund"])
    j, _ = part("Jaw", (0, -46, 178), "Head"); K = [(-103, 140, 19), (-84, 143, 22), (-66, 156, 27), (-48, 172, 33), (-38, 182, 36)]
    pk.bp.loft(j, [[p3(x * w, y + e, z + f) for x, e, f in ((-1, 0, 0), (1, 0, 0), (.9, 8, -11), (-.9, 8, -11))] for y, z, w in K], M["du"])
    for s in (1, -1):
        for a, b in zip(K, K[1:]): balken(j, (s * (a[2] - 1), a[0], a[1] + 1), (s * (b[2] - 1), b[0], b[1] + 1), (s, -.3, .3), 13, 6, "go_d")
        reisszahn(j, (s * 13, -98, 142), (s * 13, -98, 166), 6.4, vor=2)
    klotz(j, [(-17, 135), (17, 135), (20, 146), (-20, 146)], -108, -96, "go_d"); klotz(j, [(-15, 129), (15, 129), (18, 136), (-18, 136)], -105, -90, "du_l")
    pk.bp.loft(j, [[p3(x * w, y, z + f) for x, f in ((-1, 0), (1, 0), (.8, 5), (-.8, 5))] for y, z, w in ((-92, 143, 12), (-76, 152, 17), (-58, 168, 22), (-44, 180, 24))], M["zu"]); pk.bp.loft(j, [[p3(x * w, y, z + f) for x, f in ((-1, 0), (1, 0), (1, 3), (-1, 3))] for y, z, w in ((-97, 141, 17), (-82, 146, 21), (-62, 162, 26), (-42, 178, 32))], M["mund_d"])
STEPS = [("body", _body), ("neck", _neck), ("head", _head)]
pk.main("Flammenschlange", "flammenschlange", 0, COL, FUR, STEPS, HERE, light=1.5, glow=GLUT, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(sym=False, keep=[("Head", .6), ("Jaw", .6)], sigmas=(46, 34, 26, 20), runden=int(os.environ.get('RU', 2))), shots=[((0, -90, 195), 0, 5, 150), ((0, -60, 195), 70, 5, 220), ((0, 20, 60), 30, 25, 260), ((60, 90, 60), 40, 20, 110)])
