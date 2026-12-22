"""Schilfente - Bubble-Safari-Pet (Sumpf), Blockfiguren-Bauweise, nach ansichten-sumpf.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python schilfente_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px, rebuilt from details-sumpf row 2): upright duck, faces -Y. egg body y -68..92 z 26..122 +-76, brown chest bib
#   (neck to z 70), cream belly + sides; folded wings as SHINGLED feather blocks: brown coverts, olive band, teal speculum,
#   cream primaries pointing back; cream tail feathers up at the back; white neck ring z 132; BOXY green head z 136..206 with a
#   darker top cap, wide flat orange bill to y -104 at z 150, yellow eyes with black pupils + stern dark lids at the head corners;
#   orange legs + webbed feet; 4 cattails + reed blades out of the back on its LEFT (+x) up to z 238.
COL = dict(body="#EDE2D2", body_l="#F7EEE2", body_d="#D8CAB6", edge="#FFFFFF", brown="#7A4A2E", brown_l="#94603C", green="#3E8E3A", green_l="#5FB04A",
           green_d="#2A6A2A", cap="#2E6E30", olive="#7A9A4A", olive_d="#5E7E3A", teal="#2FB0A6", collar="#FAF6F0", bill="#FFB21E", bill_d="#E8901A",
           foot="#FF9A1E", foot_l="#FFB54A", cat="#9A6A2A", cat_d="#7A5220", stalk="#5FA83A", stalk_d="#468A2A", yel="#FFD21E")
FUR = ("body", "body_l", "body_d", "brown", "brown_l", "green", "green_l", "green_d", "cap", "olive", "olive_d")
body = pk.mix("body", "body_l", "body_d"); green = pk.mix("green", "green_l", "green_d")
BT = ((-59, 50, 102, 28), (-52, 36, 114, 48), (-36, 28, 122, 60), (-5, 26, 124, 64), (27, 28, 120, 62), (49, 36, 114, 52), (65, 50, 110, 36), (76, 66, 112, 16))
EX = 0.72

def _body():
    q, d = part("Body", (0, 10, 70))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if (i <= 2 and sn > 0.0) or (i == 3 and sn > 0.55): return M["brown" if (i + j) % 3 else "brown_l"]                     # brown chest bib
        return body(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=EX, front="brown", back="body")
    tp = [((x, 76, 108 + abs(x) * 0.2), (x / 30, 1, 0.4), (x / 40, 1, 0.9)) for x in (-14, -5, 5, 14)]   # cream tail feathers, up at the back
    pk.fur(q, tp, ("body_l", "body", "body_d"), L=(20, 26), w=(12, 15), seed=2, th=6.0)
    for s in (1, -1):
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 70, 20, 84), "Body")
        rows = ((44, ("body_l", "body")), (26, ("olive", "olive_d")), (8, ("olive_d", "teal")), (-10, ("brown", "brown_l")))
        for r, (a, keys) in enumerate(rows):                                      # folded wing: rows of pointed feather blades flowing back
            for c, y in enumerate(range(-24 + r * 6, 70, 16)):
                aa = 90 - s * (90 - a) if s > 0 else 90 + (90 - a)
                p, n = pk.ysurf(BT, y, aa, 2 + r * 1.5, EX); k = "teal" if (keys[1] == "teal" and 2 <= c <= 3) else keys[0] if keys[1] == "teal" else keys[(c + r) % 2]
                pk.fur(W, [(p, n, (0, 1, -0.3))], (k, k), L=(24, 29), w=(17, 20), seed=r * 20 + c, th=6.0)
        prim = [(pk.ysurf(BT, y, 90 - s * 90 if s > 0 else 180, 6, EX)[0], (s, 0.2, 0.1), (0, 1, 0.35)) for y in (66, 74, 82)]
        pk.fur(W, prim, ("body_l", "body_d"), L=(24, 30), w=(12, 14), seed=3 + s, th=6.0)                     # cream primaries pointing back
        L, ld = part(f"Leg{'L' if s > 0 else 'R'}", (s * 30, 0, 30), "Body")
        pk.limb(L, [(s * 30, -6, 38, 8, 8), (s * 31, -16, 10, 7, 7)], lambda j: M["foot"])
        pk.pillow(L, (s * 33, -36, 6.5), (22, 32, 6.5), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
        for dx in (-9, 0, 9):
            pk.line(ld, [(s * 33 + dx * 1.15, -56, 11), (s * 33 + dx * 0.4, -28, 11)], 2.0, 1.0, (0, 0, 1), "bill_d")

def _neck():
    q, d = part("Neck", (0, -36, 124), "Body")
    pk.limb(q, [(0, -44, 104, 28, 26), (0, -42, 124, 26, 24)], lambda j: M["brown" if j % 3 else "brown_l"])
    pk.limb(q, [(0, -42, 123, 27, 25), (0, -41, 134, 27, 25)], lambda j: M["collar"])                                # narrow white ring
    pk.limb(q, [(0, -41, 133, 25, 23), (0, -40, 146, 25, 23)], lambda j: M["green"])
    pk.pillow(q, (0, 0, 128), (30, 26, 20), lambda j: M["brown" if j % 3 else "brown_l"], (0, 1, 0.4), ch=0.4)   # nape: head flows into the back

EYE_X, EYE_Z = 28, 172
HT = ((136, -66, -2, 32), (150, -74, 2, 40), (168, -76, 4, 42), (186, -74, 2, 41), (198, -70, -2, 38), (207, -62, -8, 32))
def _head():
    q, d = part("Head", (0, -26, 160), "Neck")
    def hm(i, j):
        c = math.cos(math.radians(pk.ang(j, 20)))
        if i >= 3 and abs(c) < 0.42: return M["cap" if (i + j) % 3 else "green_d"]          # darker crest stripe over the top
        return green(i, j, 3 < j < 8)
    pk.zbody(q, HT, hm, ex=0.3, seed=4, top="cap")                                               # BOXY head (flat sides, flat top)
    pk.pillow(q, (0, -96, 148), (19, 22, 5.5), lambda j: M["bill"], (0, -1, -0.1), ch=0.32, taper=0.98)                      # wide flat bill
    pk.pillow(q, (0, -92, 139), (16, 18, 4), M["bill_d"], (0, -1, -0.15), ch=0.35, taper=0.95)
    for s in (1, -1):
        pk.pillow(q, (s * 7, -108, 154), (2.5, 3, 1), M["bill_d"], (0, 0, 1), (0, 1, 0), 0.4)                     # nostrils
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.42) for dx in (-8, 8) for dz in (-8, 8))
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.3) for dx in (-8, 8) for dz in (-8, 8))
        E = pk.auge_gelb(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 9.5, 9, ("cap", "yel", "eye", "shine"))
        pk.braue(q, E, 9.5, 9, "cap", s, th=5, lift=3, drop=8)                             # stern dark-green wedge brow

def _reeds():
    """4 cattails + reed blades out of the back on its LEFT side (details-sumpf DETAIL A)."""
    q, d = part("Reeds", (36, 44, 110), "Body")
    for i, (base, top, h) in enumerate((((26, 30, 112), (30, 40, 238), 34), ((40, 46, 108), (52, 60, 216), 30), ((30, 58, 108), (36, 80, 202), 28), ((46, 34, 106), (56, 28, 194), 26))):
        A, B = V(base), V(top); u = (B - A).normalized(); c0 = B - u * (h + 6)
        pk.limb(q, [tuple(A) + (3.8, 3.8), tuple(c0) + (3.4, 3.4)], lambda j: M["stalk" if j % 2 else "stalk_d"], up=(1, 0, 0))
        pk.limb(q, [tuple(c0) + (7.5, 7.5), tuple(c0 + u * 4) + (9, 9), tuple(B - u * 8) + (9, 9), tuple(B - u * 6) + (6.5, 6.5)], lambda j: M["cat" if j % 2 else "cat_d"], up=(1, 0, 0))
        pk.limb(q, [tuple(B - u * 6) + (2, 2), tuple(B + u * 6) + (1.6, 1.6)], lambda j: M["cat_d"], up=(1, 0, 0))
    for i, (a, b, n) in enumerate((((34, 40, 108), (60, 44, 160), (0, -1, 0.3)), ((30, 56, 108), (50, 66, 166), (0.3, -1, 0.3)), ((22, 40, 108), (6, 24, 168), (-1, -0.4, 0.3)),
                                   ((40, 60, 106), (44, 72, 184), (1, 0, 0.2)), ((26, 46, 108), (38, 32, 190), (1, -0.2, 0)))):
        pk.lf(q, a, b, n, 10, i, th=3.5, fold=2.0, wide=0.25, neck=0.6)

STEPS = [("body", _body), ("neck", _neck), ("head", _head), ("reeds", _reeds)]
pk.main("Schilfente", "sumpf", 1, COL, FUR, STEPS, HERE, passform=True, side_az=70, moves={"Neck": (-8, 8, 0), "WingL": (-5, 0, 0), "WingR": (5, 0, 0)},
        shots=[((40, 50, 168), 90, 5, 170), ((60, 30, 82), 90, 5, 180)])     # A: Rohrkolben von der Seite, B: Fluegel + Schwanz von der Seite
