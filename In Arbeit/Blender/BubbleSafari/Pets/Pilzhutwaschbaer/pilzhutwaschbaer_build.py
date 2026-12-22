"""Pilzhutwaschbaer - Bubble-Safari-Pet (Pilzwald), Blockfiguren-Bauweise, nach ansichten-pilzwald.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python pilzhutwaschbaer_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): grey raccoon on 4 legs, faces -Y. body y -80..56 z 16..90; head z 86..190 face y -110, black mask, white brows + muzzle,
#   yellow eyes x +-30 z 122; huge red toadstool hat (brim r 94 at z ~150, top z 222) tilted a little forward, cream gills underneath;
#   moss collar with orange gem amulet + 4 small toadstools; upright ringed tail y 48..125 z 30..150 (+-40); small toadstools on the back.
COL = dict(grey="#A07C6A", grey_l="#B8927E", grey_d="#7A5A4A", edge="#F0DDD0", white="#F7E6DA", white2="#E8CFC0", mask="#3A2A1E", mask_l="#4E3A2A",
           ring="#E2BAA8", ring_d="#5A3E30", chest="#E2BAA8", chest2="#D4A894", moss="#7EA032", moss_l="#A4BE3E", moss_d="#5A7A22", red="#E8432C", red_d="#C2301E", red_l="#F2654A", dot="#FFF6EE", gill="#F4E2CC", gill_d="#E2CAAE",
           stem="#F4E6D2", stem_l="#E2CDB0", yel="#FFB51E", gem="#FF8A1E", gem_d="#D9641A", gem_l="#FFD07A", gold="#FFC21A", nose="#2A2220", paw="#4A3628")
FUR = ("grey", "grey_l", "grey_d", "white", "white2", "chest", "chest2", "ring", "ring_d")
grey = pk.mix("grey", "grey_l", "grey_d"); red = pk.mix("red", "red_l", "red_d")
BT = ((-80, 30, 86, 38), (-62, 22, 98, 50), (-28, 18, 100, 56), (12, 18, 96, 56), (42, 22, 88, 50), (58, 34, 74, 32))

def _body():
    q, d = part("Body", (0, -10, 60))
    def mat(i, j):
        a = pk.ang(j, 18); sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if i < 3 and sn < 0 and abs(c) < 0.6: return M["chest" if (i + j) % 3 else "chest2"]
        return grey(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, front="chest", back="grey")
    for s in (1, -1):
        for y, x, zl in ((-56, 36, 40), (36, 42, 46)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, zl), "Body")
            if y > 0: pk.pillow(L, (s * 46, 30, 48), (14, 24, 24), lambda j: grey(1, j), (0, 1, 0))
            pk.limb(L, [(s * x, y, zl, 13, 14), (s * x, y - 2, 16, 12, 13)], lambda j: M["grey_d" if j % 2 else "paw"])
            pk.pillow(L, (s * x, y - 6, 7), (15, 15, 7.5), lambda j: M["mask_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * x, y - 21.6, 1, 10, (-5, 0, 5))
    for i, (y, a, h, r) in enumerate(((20, 60, 10, 13), (34, 125, 9, 12))):
        p, n = pk.ysurf(BT, y, a, 3); pk.toadstool(q, p, (n[0] * 0.5, 0, 1), h, r, i)

def _tail():
    q, d = part("Tail", (0, 56, 40), "Body")
    C = [(0, 50, 38, 14, 14), (0, 68, 50, 26, 26), (0, 86, 68, 34, 32), (0, 97, 92, 37, 34), (0, 101, 117, 35, 32), (0, 99, 140, 27, 25), (0, 95, 155, 13, 12)]
    band = lambda i: (i // 2) % 2 == 1 or i >= 11                                # thick alternating rings, dark tip
    pk.tube(q, C, lambda i, j: M[("ring_d", "mask_l")[(i + j) % 5 == 0] if band(i) else ("ring", "grey_l")[(i + j) % 5 == 0]], n=16, ex=0.72, seed=4,
            cap0="grey", cap1="ring_d", sub=2)

EYE_X, EYE_Z = 30, 122
HT = ((86, -92, -24, 34), (100, -104, -18, 50), (116, -108, -14, 58), (132, -106, -12, 60), (148, -100, -14, 56), (164, -88, -20, 46), (178, -74, -28, 32))
def _head():
    q, d = part("Head", (0, -56, 110), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if sn < -0.3 and 112 <= z <= 138 and abs(c) > 0.2: return M["mask" if (i + j) % 2 else "mask_l"]                # black mask band to the ears
        if sn < -0.1 and z < 112: return M["white" if (i + j) % 3 else "white2"]                                              # light cheeks + chin
        if sn < -0.6 and z > 140: return M["white"]
        return grey(i, j, z > 150)
    pk.zbody(q, HT, mat, ex=0.62, seed=7, top="grey")
    pk.pillow(q, (0, -110, 100), (17, 10, 11), lambda j: M["white" if j % 2 else "white2"], ch=0.38)                        # muzzle
    pk.pillow(q, (0, -121, 106), (7, 3.5, 5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -121.6, 100), (0, -121, 95), (s * 5, -120, 92), (s * 10, -118, 94), (s * 13, -116, 97)], 1.8, 1.4)
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-12, 12) for dz in (-12, 12))
        pk.pillow(q, (s * EYE_X, y0 + 1, EYE_Z), (17, 3, 13), lambda j: M["mask" if j % 2 else "mask_l"], (s * 0.3, -1, 0.05), ch=0.34)   # raised mask patch
        E = pk.auge_gelb(q, (s * EYE_X, y0 - 2.5, EYE_Z), (s * 0.3, -1, 0.05), 10, 10, ("mask", "yel", "eye", "shine"))
        pk.braue(q, E, 10, 10, "white", s, th=5, lift=5, drop=8)                           # white wedge brow, low at the nose
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -40, 168), "Head")
        pk.pillow(e, (s * 46, -40, 172), (14, 6, 14), lambda j: M["grey_d"], (s * 0.3, -1, 0.2), ch=0.4)
        pk.pillow(e, (s * 46, -46, 171), (8, 2, 8), M["white2"], (s * 0.3, -1, 0.2), ch=0.4)

HAT0 = ((142, -116, 28, 84), (150, -126, 38, 94), (159, -124, 36, 92), (172, -114, 26, 82), (187, -98, 10, 64), (202, -80, -8, 44), (216, -62, -26, 20))
HS = 0.86                                                                       # hat ~1.3x head width (details-pilzwald FACE), was 1.6x
HAT = tuple((z + 10, -44 + (yf + 44) * HS, -44 + (yb + 44) * HS, rx * HS) for z, yf, yb, rx in HAT0)
def _hat():
    q, d = part("Hat", (0, -46, 150), "Head")
    def mat(i, j):
        if i == 0: return M["gill" if j % 2 else "gill_d"]                       # rolled-in brim edge
        return red(i, j, 6 < j < 14)
    pk.zbody(q, HAT, mat, n=22, ex=0.8, seed=9, top="red", bottom="gill")
    rnd = random.Random(8)
    for i, (z, a, r) in enumerate([(160, t, 5.5) for t in range(0, 360, 30)] + [(176, t + 15, 6) for t in range(0, 360, 40)] + [(192, t + 20, 5.5) for t in range(0, 360, 60)] + [(206, t, 5) for t in (0, 120, 240)]):
        p, n = pk.zsurf(HAT, z + 10, a + rnd.uniform(-8, 8), 0.5, 0.8); up = 0.3 if z < 165 else 0.9 if z < 190 else 1.6
        pk.pillow(q, p, (r, 3.5, r), M["dot"], (n[0], n[1], up + 0.5), (0, 0, 1) if up < 1 else (0, 1, 0), 0.36, 0.95)
    tp = []
    for a in (20, 45, 70):
        p, n = pk.zsurf(HAT, 178, a, -1, 0.8); tp.append((p, (-n[1], n[0], 0), (n[0], n[1], 0.8)))
    pk.tuft(q, tp, 5, 13, 17)
    for i, a in enumerate((30, 62)):
        p, n = pk.zsurf(HAT, 188, a, -2, 0.8); pk.toadstool(q, p, (n[0] * 0.5, n[1] * 0.5, 1), 9, 11, 20 + i)

def _collar():
    q = pk.P["Body"]
    pk.wreath(q, (0, -52), 50, 42, 92, tilt=10, step=11, w=16, L=22, seed=12)
    pk.wreath(q, (0, -46), 60, 50, 80, tilt=10, step=13, w=16, L=22, seed=13)
    for i, (x, y, z, r) in enumerate(((66, -46, 82, 14), (-66, -46, 82, 14), (40, -86, 68, 11), (-44, -84, 66, 12))):
        pk.toadstool(q, (x, y, z), (x / 80, -0.2, 0.6), 9, r, 30 + i)
    pk.pillow(q, (0, -98, 88), (20, 5, 20), M["gold"], (0, -1, -0.15), (1, 0, 1), ch=0.3, taper=0.9)           # gold setting (diamond)
    pk.bp.gem(q, p3(0, -102, 88), V((0, -1, -0.15)).normalized(), 0.16, 0.13, [M["gem_l"], M["gem"], M["gem_d"]], sides=4, turn=0.5, waist=0.6)

STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("hat", _hat), ("collar", _collar)]
pk.main("Pilzhutwaschbaer", "pilzwald", 2, COL, FUR, STEPS, HERE, passform=True, side_az=70, glow={"gem": 0.6, "gem_l": 0.6},
        shots=[((0, -46, 180), 0, 8, 230), ((0, 70, 95), 90, 5, 190)])     # A: Hut von vorne, B: Ringelschwanz von der Seite
