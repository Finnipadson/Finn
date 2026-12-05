"""Moosdachs - Bubble-Safari-Pet (Pilzwald), Blockfiguren-Bauweise, nach ansichten-pilzwald.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python moosdachs_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): bulky badger on 4 short strong legs, faces -Y. body y -70..140 z 16..190 +-96 (dark grey, lighter patches);
#   wedge head y -138..-40 z 62..190, white stripe from the nose over the head, black mask bands with yellow eyes, white side bands;
#   back fully covered with moss, 5 red toadstools (2 big on top, 2 on the shoulders, 1 behind); light grey toes.
COL = dict(grey="#4E4644", grey_l="#6E6462", grey_d="#3A3332", patch="#8A807C", edge="#BDB4B0", white="#F2ECE6", white2="#DCD3CC",
           mask="#2A2422", mask_l="#3A3230", nose="#1E1816", toe="#8A807C", toe_l="#A39894", yel="#FFB51E",
           red="#E0342A", red_d="#B8241E", dot="#FFF6EE", stem="#F4E6D2", stem_l="#E2CDB0")
FUR = ("grey", "grey_l", "grey_d", "patch", "white", "white2")
grey = pk.mix("grey", "grey_l", "grey_d")
BT = ((-70, 30, 150, 66), (-40, 20, 176, 84), (0, 18, 186, 88), (50, 18, 180, 88), (100, 20, 160, 80), (124, 30, 134, 62), (138, 48, 108, 38), (146, 64, 92, 16))

def _body():
    q, d = part("Body", (0, 30, 90))
    rnd = random.Random(4); P = {(rnd.randrange(7), rnd.randrange(18)) for _ in range(20)}
    def mat(i, j):
        if (i % 7, j) in P or (i % 7, j - 1) in P: return M["patch"]
        return grey(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=0.78, front="grey", back="grey_d")
    for s in (1, -1):
        for y, x, zl in ((-44, 58, 50), (96, 62, 50)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, zl), "Body")
            pk.limb(L, [(s * x, y, zl, 20, 22), (s * x, y - 2, 18, 18, 20)], lambda j: grey(2, j))
            pk.pillow(L, (s * x, y - 8, 8), (20, 20, 8), lambda j: M["grey_l" if j in (4, 5) else "grey_d"], ch=0.3)
            for k in (-12, -4, 4, 12):
                pk.pillow(ld, (s * x + k, y - 28, 5), (3.6, 3, 4), M["toe_l" if k % 8 else "toe"], ch=0.4)
    pts = []                                                                     # moss blanket over the back
    for y in range(-56, 140, 10):
        for a in range(14, 172, 15):
            aa = a + rnd.uniform(-7, 7) + (7 if (y // 10) % 2 else 0); yy = y + rnd.uniform(-4, 4)
            if pk.lerp(BT, yy)[2] < 60: continue
            p, n = pk.ysurf(BT, yy, aa, -2, 0.78); pts.append((p, (rnd.uniform(-1, 1), 1, 0.3), (n[0], -0.1, n[2] + 0.2)))
    for y, a in ((-20, -8), (30, -12), (80, -6), (-20, 188), (40, 192), (90, 186), (10, 200), (60, -20)):     # moss patches lower on the flanks
        p, n = pk.ysurf(BT, y, a, -2, 0.78); pts.append((p, (0, 1, 0.2), (n[0], 0, -0.3)))
    pk.tuft(q, pts, 3, 16, 22)
    for i, (y, a, h, r) in enumerate(((-10, 106, 24, 28), (42, 64, 18, 24), (96, 122, 13, 20))):
        p, n = pk.ysurf(BT, y, a, -2, 0.78); pk.toadstool(q, p, (n[0] * 0.5, 0, 1), h, r, i)
    for i, s in enumerate((1, -1)):
        p, n = pk.ysurf(BT, -30 if s > 0 else -36, 28 if s > 0 else 152, -2, 0.78); pk.toadstool(q, p, (s, -0.3, 0.7), 15, 20, 5 + i)

HT = ((-136, 80, 100, 10), (-126, 70, 116, 22), (-106, 62, 140, 38), (-84, 56, 164, 54), (-62, 54, 182, 62), (-44, 56, 188, 62))
def _head():
    q, d = part("Head", (0, -80, 110), "Body")
    def mat(i, j):
        a = pk.ang(j, 24); t = abs(((a - 90 + 180) % 360) - 180); sn = math.sin(math.radians(a))
        if t < 28: return M["white" if (i + j) % 3 else "white2"]                  # centre stripe
        if t < 60: return M["mask" if (i + j) % 2 else "mask_l"]
        if sn > -0.55: return M["white" if (i + j) % 3 else "white2"]              # side bands + cheeks
        return M["grey_d"]
    pk.ybody(q, HT, mat, n=24, ex=0.7, front="white", back="grey")
    pk.pillow(q, (0, -140, 92), (9, 4, 7), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -138, 84), (s * 6, -134, 81), (s * 11, -130, 82)], 1.8, 1.4)
        y0 = pk.yfront(HT, s * 26, 122, 0.7)
        E = pk.eye(q, (s * 26, y0 - 0.6, 122), (s * 0.6, -1, 0.25), 8.5, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(0.5, -0.5, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.6, -1, 0.25), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 11, 9, -0.02), E(s * 11, 15, -0.02), V((s * 0.6, -1, 0.3)), 0.06, 0.06, M["mask"])    # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 52, -54, 176), "Head")
        pk.pillow(e, (s * 54, -54, 178), (13, 6, 11), lambda j: M["mask_l"], (s * 0.4, -1, 0.2), ch=0.4)
        pk.pillow(e, (s * 54, -60, 178), (8, 2, 6.5), M["white2"], (s * 0.4, -1, 0.2), ch=0.4)
    pk.tuft(q, [((0, y, pk.lerp(HT, y)[1] + 1), (1, 0, 0.3), (0, 0.2, 1)) for y in (-64, -52)], 8, 14, 18)

STEPS = [("body", _body), ("head", _head)]
pk.main("Moosdachs", "pilzwald", 3, COL, FUR, STEPS, HERE)
