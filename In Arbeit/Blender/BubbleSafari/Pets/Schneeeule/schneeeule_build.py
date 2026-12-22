"""Schneeeule - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python schneeeule_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): upright snowy owl, faces -Y. body z 20..204 (+-80 at z 80, head +-60), white with grey speckles, ice-blue lower chest;
#   yellow eyes x +-26 z 160 with dark stern brows, dark hooked beak y -112 z 128..150; ear tufts to z 216 at x +-(40..66), ice tips;
#   big folded wings on both sides from the shoulders down-back to the tips (y 100, z 24) with ice-blue tips; dark talons.
COL = dict(white="#F6F8FC", white2="#E4E8F2", edge="#FFFFFF", grey="#8A98C8", grey_l="#A8B4DC", grey_d="#40518C", ice="#5AAAF0", ice_l="#9AD4FF",
           ice_d="#3A86D8", beak="#3A3E50", talon="#5A4434", talon_l="#76584A", yel="#FFC81E", dark="#2E3248")
FUR = ("white", "white2")
BT = ((22, -46, 40, 42), (42, -70, 56, 64), (68, -84, 60, 76), (94, -88, 56, 78), (118, -84, 48, 68), (140, -82, 36, 58), (160, -88, 30, 60),
      (176, -86, 26, 60), (184, -74, 18, 50))
EX = 0.74

def feather(q, p, n, fl, keys, L, w, seed):
    pk.fur(q, [(p, n, fl)], keys, L=(L, L * 1.15), w=(w, w * 1.1), seed=seed, th=4.5)

def _body():
    q, d = part("Body", (0, -10, 100))
    pk.zbody(q, BT, lambda i, j: M["white" if (i + j) % 3 else "white2"], n=22, ex=EX, seed=3, top="white", bottom="white2")
    rnd = random.Random(2); k = 0                                                # layered pointed feathers, NOT cube puffs
    for z in range(34, 186, 15):
        for a in range(0, 360, 18):
            aa = a + rnd.uniform(-6, 6) + (10 if (z // 12) % 2 else 0); c, sn = math.cos(math.radians(aa)), math.sin(math.radians(aa))
            if z > 124 and sn < -0.35: continue                                     # face disc stays clear
            if abs(c) > 0.8 and 60 < z < 150: continue                              # under the wings
            p, n = pk.zsurf(BT, z, aa, -1, EX); k += 1
            chest = 46 < z < 92 and sn < -0.55
            keys = ("ice_l", "ice") if chest and rnd.random() < 0.55 else ("grey", "grey_l") if rnd.random() < 0.16 else ("white", "white2")
            feather(q, p, n, (n[0] * 0.2, n[1] * 0.2, -1), keys, 22, 17, k)
    for s in (1, -1):
        L, ld = part(f"Foot{'L' if s > 0 else 'R'}", (s * 26, -30, 14), "Body")
        pk.pillow(L, (s * 26, -32, 10), (15, 14, 9), lambda j: M["white2" if j in (4, 5) else "white"], ch=0.32)
        for dx in (-9, 0, 9):
            pk.bp.chunk(ld, p3(s * 26 + dx, -40, 8), p3(s * 26 + dx, -58, 2), V((0, 0, 1)), 0.065, 0.055, 0.04, 0.025, M["talon" if dx else "talon_l"], 0.3)
        W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 70, 10, 120), "Body")
        pk.pillow(W, (s * 70, 20, 104), (46, 12, 46), lambda j: M["white2" if j % 2 else "white"], (s, 0, 0), (0, 0, 1), 0.34)   # wing base under the feathers
        rows = (((150, 140), (-26, 40), 34, 26, (("white", "white2"), ("grey", "grey_l"), ("white", "white2"))),            # coverts
                ((124, 116), (-20, 50), 42, 24, (("white2", "white"), ("grey_l", "grey"), ("white", "grey_l"))),           # secondaries
                ((100, 92), (-8, 60), 76, 22, (("ice_l", "ice"), ("ice", "ice_d"), ("ice_l", "ice"))))                  # ice primaries
        for r, ((z0, z1), (y0, y1), Lf, w, cols) in enumerate(rows):
            for i in range(5):
                t = i / 4; y = y0 + (y1 - y0) * t; z = z0 + (z1 - z0) * t
                a = (s * (78 + r * 3), y, z); b = (s * (82 + r * 3), y + Lf * 0.75, z - Lf * 0.7)
                pk.lf(W, a, b, (s, 0, 0.12), w, i, mats=cols[i % 3], th=7, fold=3, wide=0.45, neck=0.72)
    for k, x in enumerate((-14, 0, 14)):                                           # tail
        pk.lf(q, (x, 30, 46), (x * 1.4, 72, 16), (0, 0.4, 1), 22, k, mats=("ice", "ice_l") if k % 2 else ("grey_l", "white"), th=6, fold=2, wide=0.5, neck=0.7)

def _head():
    q, d = part("Head", (0, -50, 170), "Body")
    rnd = random.Random(5)
    for s in (1, -1):                                                              # face disc: ring of white feathers round each eye
        for k in range(9):
            a = math.radians(-60 + k * 30); x, z = s * (26 + 22 * math.cos(a)), 158 + 20 * math.sin(a)
            if z > 176: continue
            y = pk.zfront(BT, x, z, EX) - 1
            feather(q, (x, y, z), (x / 120, -1, 0.1), (s * math.cos(a), 0, math.sin(a) - 0.3), ("white", "white2"), 15, 12, 40 + k + (s > 0) * 20)
    pk.pillow(q, (0, -80, 180), (7, 4, 14), M["white"], (0, -1, 0.3), ch=0.3)                                               # forehead stripe
    pk.pillow(q, (0, -74, 194), (7, 4, 4), M["ice_l"], (0, -0.6, 1), ch=0.3)
    pk.pillow(q, (0, -90, 146), (8, 7, 10), M["beak"], (0, -1, 0.1), ch=0.4, taper=0.7)                                    # beak
    pk.bp.chunk(q, p3(0, -94, 140), p3(0, -98, 130), V((0, -0.3, 1)), 0.09, 0.07, 0.04, 0.03, M["beak"], 0.3)              # small hooked tip
    for s in (1, -1):
        y0 = min(pk.zfront(BT, s * 26 + dx, 160 + dz, EX) for dx in (-10, 10) for dz in (-8, 8))
        E = pk.eye(q, (s * 26, y0 - 0.6, 160), (s * 0.35, -1, 0.05), 12, 10, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (5, 0.8, 7), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 12, 8, -0.01), E(s * 14, 17, -0.01), V((s * 0.35, -1, 0.3)), 0.12, 0.1, M["grey_l"])          # stern V brow: light feather V like the concept
        for k, (a, b, w, mats) in enumerate((((s * 34, -50, 184), (s * 70, -44, 236), 20, ("grey_d", "grey")), ((s * 42, -42, 180), (s * 80, -36, 220), 16, ("ice", "ice_l")),
                                              ((s * 26, -48, 188), (s * 52, -46, 232), 14, ("grey", "grey_l")), ((s * 46, -34, 176), (s * 70, -26, 200), 13, ("ice_l", "ice")))):
            pk.lf(q, a, b, (s * 0.3, -1, 0.2), w, k, mats=mats, th=7, fold=2, wide=0.45, neck=0.6)          # big spiky ear tufts

STEPS = [("body", _body), ("head", _head)]
pk.main("Schneeeule", "schnee", 1, COL, FUR, STEPS, HERE, passform=True, side_az=70, moves={"Head": (0, -8, 6), "WingL": (8, 0, 0), "WingR": (-8, 0, 0)}, light=1.2, glow={"ice": 0.8, "ice_l": 0.6, "ice_d": 0.6},
        shots=[((62, 20, 100), 90, 5, 210), ((0, -100, 168), 0, 3, 150)])     # A: Fluegel von der Seite, B: Gesicht mit Brauen
