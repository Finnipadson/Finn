"""Pinguin - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python pinguin_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): upright penguin, faces -Y. egg body z 14..212 (+-78 at z 70, +-48 at the head), y -50..58; navy back + head,
#   white belly z 20..140; orange hooked beak to y -99 z 128..144; yellow eyes x +-24 z 160 + stern brows; feathered flippers hanging
#   out to +-92 (z 40..124) with ice-blue tips; tail feathers back to y 100; crest of 9 ice crystals on the head + 4 down the back.
COL = dict(navy="#3A4A8A", navy_l="#5262A8", navy_d="#28346C", edge="#8A9AD8", white="#FFFFFF", white2="#F0F4FA", ice="#5A90E8", ice_l="#9CC8F4",
           ice_d="#3867D9", beak="#FFC21E", beak_d="#F0A010", foot="#FF9A1E", foot_l="#FFB54A", yel="#FFD21E", dark="#141A3A")
FUR = ("navy", "navy_l", "navy_d", "white", "white2")
navy = pk.mix("navy", "navy_l", "navy_d")
BT = ((14, -30, 36, 40), (28, -42, 50, 54), (54, -50, 58, 62), (82, -52, 56, 64), (108, -50, 50, 60), (132, -48, 44, 54), (152, -60, 42, 48),
      (174, -68, 36, 50), (194, -62, 30, 48), (208, -46, 18, 32))
GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]

def _body():
    q, d = part("Body", (0, 0, 100))
    def mat(i, j):
        a = pk.ang(j, 20); z = BT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if (z < 144 and sn < -0.3 and abs(c) < 0.72) or (z < 170 and sn < -0.55 and abs(c) < 0.6): return M["white" if (i + j) % 3 else "white2"]
        return navy(i, j, 3 < j < 8)
    pk.zbody(q, BT, mat, n=20, ex=0.74, seed=3, top="navy", bottom="white")
    for s in (1, -1):
        L, ld = part(f"Foot{'L' if s > 0 else 'R'}", (s * 26, -14, 10), "Body")
        pk.pillow(L, (s * 26, -22, 6), (17, 22, 6), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
        for dx in (-10, 0, 10):
            pk.pillow(ld, (s * 26 + dx, -46, 5), (4.5, 6, 4.5), M["foot"], ch=0.4)
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 60, 4, 120), "Body")              # big feathered flipper hanging down-back
        for k, (a, b, w) in enumerate((((s * 52, -2, 140), (s * 84, 40, 56), 34), ((s * 58, 6, 128), (s * 90, 58, 42), 30), ((s * 60, 16, 116), (s * 88, 80, 30), 26),
                                       ((s * 54, 22, 132), (s * 84, 66, 52), 26), ((s * 54, -10, 120), (s * 78, 20, 64), 22))):
            pk.lf(W, a, b, (s, -0.4, 0.15), w, k, mats=("navy", "navy_l") if k % 2 else ("navy_l", "navy_d"), th=8, fold=3, wide=0.5, neck=0.7)
        for k, (p, dn) in enumerate((((s * 90, 56, 36), (s * 0.2, 0.8, -0.6)), ((s * 88, 78, 24), (s * 0.2, 0.9, -0.5)), ((s * 86, 38, 50), (s * 0.2, 0.7, -0.7)))):
            pk.bp.gem(W, p3(*p), V(dn).normalized(), 0.07, 0.24, GEM(), sides=4, turn=0.5, waist=0.35)             # ice tips
    for k, x in enumerate((-14, 0, 14)):                                          # short tail feathers
        pk.lf(q, (x, 40, 40), (x * 1.4, 88, 14), (0, 0.6, 1), 16, k, mats=("navy_d", "navy") if k % 2 else ("navy", "navy_l"), th=6, fold=2, wide=0.5, neck=0.7)

def _head():
    q, d = part("Head", (0, -30, 160), "Body")
    pk.pillow(q, (0, -72, 144), (17, 12, 12), lambda j: M["beak" if j % 2 else "beak_d"], (0, -1, -0.1), ch=0.34, taper=0.75)      # short thick beak
    pk.pillow(q, (0, -82, 138), (10, 8, 8), lambda j: M["beak" if j % 2 else "beak_d"], (0, -0.8, -0.6), ch=0.34, taper=0.6)     # hooked tip, bent down
    for s in (1, -1):
        y0 = min(pk.zfront(BT, s * 24 + dx, 160 + dz, 0.74) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * 24, y0 - 0.6, 160), (s * 0.35, -1, 0.05), 10, 8, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 11, 6, -0.01), E(s * 11, 15, -0.01), V((s * 0.35, -1, 0.3)), 0.08, 0.08, M["dark"])              # stern brow
    # crest: navy feather spikes with ice-crystal tips, sweeping from the forehead back over the head and down the neck (details-schnee row 1)
    C = [(0, -46, 196, (0, -0.12, 1), 1.0), (0, -26, 206, (0, 0.15, 1), 1.15), (0, -4, 206, (0, 0.38, 1), 1.15), (0, 16, 196, (0, 0.50, 0.8), 1.05),
         (0, 32, 178, (0, 0.50, 0.45), 0.95), (0, 42, 156, (0, 0.50, 0.2), 0.8)]
    for s in (1, -1):
        C += [(s * 18, -36, 194, (s * 0.35, -0.05, 1), 0.9), (s * 18, -14, 202, (s * 0.35, 0.25, 1), 1.0), (s * 18, 8, 194, (s * 0.35, 0.45, 0.8), 0.95),
              (s * 18, 26, 176, (s * 0.3, 0.50, 0.45), 0.85), (s * 34, -22, 184, (s * 0.8, 0.10, 0.8), 0.8), (s * 34, 0, 184, (s * 0.7, 0.35, 0.6), 0.85),
              (s * 32, 20, 166, (s * 0.6, 0.50, 0.35), 0.75)]
    for k, (x, y, z, dn, f) in enumerate(C):
        f *= 0.72; n = V((dn[0] * 1.7, dn[1], dn[2])).normalized(); b = p3(x, y, z - 10)
        pk.bp.gem(q, b, n, 0.21 * f, 0.46 * f, [M["navy_l"], M["navy"], M["navy_d"]], sides=4, turn=0.5, waist=0.4)           # navy feather spike
        pk.bp.gem(q, b + n * (0.36 * f), n, 0.12 * f, 0.36 * f, GEM(), sides=4, turn=0.5, waist=0.35)                        # ice tip

STEPS = [("body", _body), ("head", _head)]
pk.main("Pinguin", "schnee", 0, COL, FUR, STEPS, HERE, passform=True, side_az=70, moves={"Head": (0, -10, 4), "WingL": (0, -8, 6), "WingR": (0, -8, 6)}, light=1.1, glow={"ice": 0.7, "ice_l": 0.6, "ice_d": 0.5},
        shots=[((0, 0, 195), 90, 5, 190), ((76, 40, 90), 90, 5, 160)])     # A: Kamm von der Seite, B: Flosse von der Seite
