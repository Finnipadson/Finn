"""Schilfente - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python schilfente_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): standing duck, faces -Y. egg body y -66..96 z 26..116 +-74 (light grey, brown chest at the front, wings with
#   brown + green + teal patches), white neck ring z 124, green head z 126..204 (y -70..22), orange bill to y -104 z 136..152,
#   yellow eyes with stern brows x +-34 z 166, orange webbed feet; 3 cattails + reed blades out of its back, on its LEFT (+x), up to z 236.
COL = dict(body="#E8E0D6", body_l="#F4EEE6", body_d="#D2C8BE", edge="#FFFFFF", brown="#7A4A2E", brown_l="#94603C", green="#3E8E3A", green_l="#5FB04A",
           green_d="#2A6A2A", teal="#2FA8A0", collar="#F6F2EC", bill="#FFB21E", bill_d="#E8901A", foot="#FF9A1E", foot_l="#FFB54A",
           cat="#9A6A2A", cat_d="#7A5220", stalk="#5FA83A", stalk_d="#468A2A", yel="#FFD21E", wing="#B8AA9A")
FUR = ("body", "body_l", "body_d", "brown", "brown_l", "green", "green_l", "green_d")
body = pk.mix("body", "body_l", "body_d"); green = pk.mix("green", "green_l", "green_d")
BT = ((-74, 52, 96, 18), (-66, 36, 106, 48), (-48, 26, 114, 66), (-18, 24, 118, 74), (20, 26, 114, 74), (56, 34, 108, 64), (80, 48, 104, 46), (94, 66, 106, 24))

def _body():
    q, d = part("Body", (0, 10, 70))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if i <= 3 and sn > -0.35 and (i < 3 or sn > 0.3): return M["brown" if (i + j) % 3 else "brown_l"]            # brown chest
        return body(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=0.8, front="brown", back="body")
    pk.pillow(q, (0, 100, 104), (14, 12, 10), lambda j: M["body_d"], (0, 1, 0.9), ch=0.36)                  # tail
    for s in (1, -1):
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 70, 20, 84), "Body")
        pk.pillow(W, (s * 66, 22, 84), (44, 7, 24), lambda j: M["wing" if j % 2 else "body_d"], (s, 0, 0), (0, 0, 1), 0.34)
        pk.pillow(W, (s * 71, 0, 92), (22, 4, 14), lambda j: M["brown_l" if j % 2 else "brown"], (s, 0, 0), (0, 0, 1), 0.34)
        pk.pillow(W, (s * 72, 34, 80), (16, 4, 9), lambda j: M["green" if j % 2 else "green_l"], (s, 0, 0), (0, 0, 1), 0.34)
        pk.pillow(W, (s * 72, 50, 70), (8, 3.5, 5), M["teal"], (s, 0, 0), (0, 0, 1), 0.34)
        for k in range(3):                                                        # feather tips
            pk.pillow(W, (s * 70, 58 + k * 8, 70 + k * 6), (6, 8, 5), M["body_d" if k % 2 else "wing"], (s * 0.5, 1, 0.3), (0, 0, 1), 0.34)
        L, ld = part(f"Leg{'L' if s > 0 else 'R'}", (s * 32, 0, 30), "Body")
        pk.limb(L, [(s * 32, 0, 36, 7, 7), (s * 33, -4, 10, 6, 6)], lambda j: M["foot"])
        pk.pillow(L, (s * 35, -20, 5), (17, 20, 5), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
        for dx in (-9, 0, 9):
            pk.line(ld, [(s * 35 + dx, -37, 10.2), (s * 35 + dx * 0.4, -14, 10.2)], 2.0, 1.0, (0, 0, 1), "bill_d")

def _neck():
    q, d = part("Neck", (0, -36, 120), "Body")
    pk.limb(q, [(0, -40, 104, 24, 24), (0, -34, 120, 22, 22), (0, -30, 132, 22, 22)], lambda j: M["collar" if j % 2 else "body_l"])

EYE_X, EYE_Z = 34, 166
HT = ((124, -52, 4, 32), (138, -64, 16, 44), (154, -70, 22, 52), (170, -68, 20, 52), (184, -60, 12, 46), (196, -46, 0, 32), (204, -30, -12, 16))
def _head():
    q, d = part("Head", (0, -26, 150), "Neck")
    pk.zbody(q, HT, lambda i, j: green(i, j, i > 3 or 3 < j < 8), ex=0.56, seed=4, top="green")
    pk.pillow(q, (0, -84, 147), (21, 22, 5.5), M["bill"], (0, -1, -0.04), ch=0.4, taper=0.92)   # upper bill
    pk.pillow(q, (0, -80, 138), (17, 17, 4), M["bill_d"], (0, -1, -0.1), ch=0.4, taper=0.92)                                           # lower bill
    for s in (1, -1):
        pk.pillow(q, (s * 7, -98, 152.6), (2.5, 3, 1), M["bill_d"], (0, 0, 1), (0, 1, 0), 0.4)                     # nostrils
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.56) for dx in (-9, 9) for dz in (-9, 9))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.45, -1, 0.05), 10, 10, ("rim", "yel", "eye", "shine"), iris=False)
        pk.pillow(q, tuple(E(1.5, -1, 0.025) * 100), (4.5, 0.8, 7), M["eye"], (s * 0.45, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 10, 11, -0.035), E(s * 10, 17, -0.035), V((s * 0.45, -1, 0.15)), 0.08, 0.08, M["green_d"])    # stern brow

def _reeds():
    q, d = part("Reeds", (36, 50, 110), "Body")
    for i, (base, top, h) in enumerate((((26, 40, 108), (30, 46, 236), 38), ((42, 58, 104), (60, 80, 204), 32), ((18, 54, 106), (14, 70, 168), 26))):
        A, B = V(base), V(top); u = (B - A).normalized(); c0 = B - u * (h + 6)
        pk.limb(q, [tuple(A) + (3.6, 3.6), tuple(c0) + (3.2, 3.2)], lambda j: M["stalk" if j % 2 else "stalk_d"], up=(1, 0, 0))
        pk.limb(q, [tuple(c0) + (7, 7), tuple(c0 + u * 4) + (8.5, 8.5), tuple(B - u * 8) + (8.5, 8.5), tuple(B - u * 6) + (6, 6)], lambda j: M["cat" if j % 2 else "cat_d"], up=(1, 0, 0))
        pk.limb(q, [tuple(B - u * 6) + (2, 2), tuple(B + u * 6) + (1.6, 1.6)], lambda j: M["cat_d"], up=(1, 0, 0))
    for i, (a, b, n) in enumerate((((34, 50, 106), (96, 46, 150), (0, -1, 0.3)), ((30, 60, 106), (84, 100, 140), (0.3, -1, 0.3)), ((20, 46, 106), (-4, 20, 156), (-1, -0.4, 0.3)),
                                   ((40, 70, 104), (44, 104, 170), (1, 0, 0.2)), ((24, 56, 106), (36, 34, 186), (1, -0.2, 0)))):
        pk.lf(q, a, b, n, 9, i, th=3.0, fold=2.0, wide=0.25, neck=0.6)

STEPS = [("body", _body), ("neck", _neck), ("head", _head), ("reeds", _reeds)]
pk.main("Schilfente", "sumpf", 1, COL, FUR, STEPS, HERE)
