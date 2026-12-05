"""Pinguin - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python pinguin_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): upright penguin, faces -Y. egg body z 14..212 (+-78 at z 70, +-48 at the head), y -50..58; navy back + head,
#   white belly z 20..140; orange hooked beak to y -99 z 128..144; yellow eyes x +-24 z 160 + stern brows; feathered flippers hanging
#   out to +-92 (z 40..124) with ice-blue tips; tail feathers back to y 100; crest of 9 ice crystals on the head + 4 down the back.
COL = dict(navy="#2A3266", navy_l="#3A4480", navy_d="#1E2450", edge="#8A9AD8", white="#F4F6FA", white2="#E8ECF4", ice="#6EB8F0", ice_l="#B8E2FF",
           ice_d="#3A88D0", beak="#FFB01E", beak_d="#E08A10", foot="#FF9A1E", foot_l="#FFB54A", yel="#FFD21E", dark="#141A3A")
FUR = ("navy", "navy_l", "navy_d", "white", "white2")
navy = pk.mix("navy", "navy_l", "navy_d")
BT = ((14, -36, 36, 38), (28, -46, 50, 60), (54, -50, 58, 78), (82, -48, 56, 78), (108, -46, 50, 66), (132, -46, 44, 54), (152, -50, 42, 48),
      (174, -54, 40, 50), (194, -48, 34, 46), (208, -34, 20, 30))
GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]

def _body():
    q, d = part("Body", (0, 0, 100))
    def mat(i, j):
        a = pk.ang(j, 20); z = BT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 144 and sn < -0.3 and abs(c) < 0.72: return M["white" if (i + j) % 3 else "white2"]
        return navy(i, j, 3 < j < 8)
    pk.zbody(q, BT, mat, n=20, ex=0.74, seed=3, top="navy", bottom="white")
    for s in (1, -1):
        L, ld = part(f"Foot{'L' if s > 0 else 'R'}", (s * 26, -14, 10), "Body")
        pk.pillow(L, (s * 26, -22, 6), (17, 22, 6), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
        for dx in (-10, 0, 10):
            pk.pillow(ld, (s * 26 + dx, -46, 5), (4.5, 6, 4.5), M["foot"], ch=0.4)
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 60, 4, 120), "Body")              # flipper: overlapping feather blades
        for k, (a, b, w) in enumerate((((s * 60, 0, 126), (s * 84, 4, 74), 32), ((s * 66, 6, 114), (s * 92, 10, 54), 28), ((s * 70, 12, 100), (s * 98, 20, 40), 24),
                                       ((s * 64, 16, 118), (s * 90, 32, 52), 24))):
            pk.lf(W, a, b, (s, -0.5, 0.2), w, k, mats=("navy", "navy_l") if k % 2 else ("navy_l", "navy_d"), th=7, fold=3, wide=0.5, neck=0.7)
        for k, (a, b) in enumerate((((s * 88, 8, 62), (s * 94, 12, 44)), ((s * 96, 16, 50), (s * 102, 24, 34)))):
            pk.lf(W, a, b, (s, -0.35, 0), 12, k, mats=("ice", "ice_l"), th=5, fold=2, wide=0.5, neck=0.7)
    for k, x in enumerate((-16, 0, 16)):                                          # tail feathers
        pk.lf(q, (x, 40, 46), (x * 1.6, 98, 30 + abs(x) * 0.3), (0, 0.3, 1), 18, k, mats=("navy_d", "navy") if k % 2 else ("navy", "navy_l"), th=6, fold=2, wide=0.5, neck=0.7)

def _head():
    q, d = part("Head", (0, -30, 160), "Body")
    pk.pillow(q, (0, -66, 136), (14, 16, 10), lambda j: M["beak" if j % 2 else "beak_d"], (0, -1, -0.1), ch=0.36, taper=0.7)      # beak
    pk.bp.chunk(q, p3(0, -82, 137), p3(0, -100, 128), V((0, 0, 1)), 0.12, 0.08, 0.05, 0.03, M["beak"], 0.3)                 # hooked tip
    for s in (1, -1):
        y0 = min(pk.zfront(BT, s * 24 + dx, 160 + dz, 0.74) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * 24, y0 - 0.6, 160), (s * 0.35, -1, 0.05), 10, 8, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 9, 7, -0.04), E(s * 11, 13, -0.04), V((s * 0.35, -1, 0.3)), 0.08, 0.08, M["dark"])              # stern brow
    rnd = random.Random(4)                                                         # ice crest
    for k, (x, y, dx, dy, r, h) in enumerate(((0, -20, 0, -0.1, 0.085, 0.42), (-16, -14, -0.35, 0.05, 0.075, 0.36), (16, -14, 0.35, 0.05, 0.075, 0.36),
                                               (-30, -2, -0.65, 0.2, 0.065, 0.3), (30, -2, 0.65, 0.2, 0.065, 0.3), (-8, 4, -0.15, 0.45, 0.075, 0.38),
                                               (8, 4, 0.15, 0.45, 0.075, 0.38), (0, 16, 0, 0.7, 0.07, 0.34), (0, -34, 0, -0.35, 0.06, 0.26))):
        z = 200 - abs(x) * 0.6
        pk.bp.gem(q, p3(x, y, z), V((dx, dy, 1)).normalized(), r * 1.9, h * 1.05, GEM(), sides=4, turn=0.5, waist=0.35)
    for k, z in enumerate((172, 146, 120, 94)):                                    # crystals down the back
        y = pk.zsurf(BT, z, 90, -4, 0.74)[0][1]
        pk.bp.gem(q, p3(0, y, z), V((0, 1, 0.35)).normalized(), 0.14 - k * 0.015, 0.3 - k * 0.03, GEM(), sides=4, turn=0.5, waist=0.35)

STEPS = [("body", _body), ("head", _head)]
pk.main("Pinguin", "schnee", 0, COL, FUR, STEPS, HERE)
