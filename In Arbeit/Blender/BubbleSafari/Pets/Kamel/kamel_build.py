"""Kamel - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python kamel_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): sand camel on 4 long legs (z 0..96, dark hooves), faces -Y. body y -70..128 z 76..150 +-52; one hump to z 204 under a
#   red saddle blanket with cream/gold stripes, a seat cushion on top and 4 gold tassels per side (z ~100); neck rising forward to the
#   head y -138..-56 z 160..224 with small ears to z 232, yellow eyes + stern brows; red harness: snout band + neck collar with gold buckles;
#   thin tail at the back with a dark tuft.
COL = dict(sand="#E2B070", sand_l="#F0C88E", sand_d="#C89454", edge="#FFE6C0", red="#B8322A", red_d="#8E2420", stripe="#F4D9A6", gold="#FFC21A",
           gold_d="#D99A10", hoof="#6B3A1E", hoof_l="#874C28", dark="#6B3A1E", seat="#7A4A2E", seat_l="#94603C", yel="#FFD21E", nose="#5A321C")
FUR = ("sand", "sand_l", "sand_d")
fur = pk.mix("sand", "sand_l", "sand_d")
BT = ((-70, 86, 134, 32), (-56, 78, 146, 46), (-20, 76, 150, 52), (30, 76, 148, 52), (80, 80, 146, 50), (110, 86, 140, 42), (126, 96, 130, 26))
BL = ((102, -22, 110, 60), (112, -24, 112, 61), (124, -24, 112, 60), (146, -20, 108, 58), (168, -12, 100, 54), (184, -4, 92, 46), (194, 6, 82, 34))

def _body():
    q, d = part("Body", (0, 30, 110))
    pk.ybody(q, BT, lambda i, j: fur(i, j, 4 < j < 13), n=18, ex=0.74, front="sand", back="sand")
    pk.zbody(q, ((138, -8, 100, 46), (160, -2, 94, 44), (176, 8, 84, 36), (186, 20, 72, 22)), lambda i, j: fur(i, j, True), n=18, ex=0.7, seed=3, top="sand")   # hump
    for s in (1, -1):
        for y, x in ((-46, 30), (102, 32)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, 96), "Body")
            pk.limb(L, [(s * x, y, 100, 16, 18), (s * x, y, 56, 13, 14), (s * x, y - 2, 46, 15, 15), (s * x, y - 2, 36, 13, 14), (s * x, y - 3, 16, 12, 13)], lambda j: fur(2, j, j in (2, 3, 4)))
            pk.pillow(L, (s * x, y - 6, 7), (15, 17, 7.5), lambda j: M["hoof_l" if j in (4, 5) else "hoof"], ch=0.3)
            pk.line(ld, [(s * x, y - 23.6, 1), (s * x, y - 23.6, 13)], 2.0, 1.2)
    T, _ = part("Tail", (0, 128, 128), "Body")
    pk.limb(T, [(0, 126, 130, 6, 6), (0, 134, 116, 5, 5), (0, 136, 98, 4.5, 4.5)], lambda j: M["sand_d"])
    pk.pillow(T, (0, 136, 88), (8, 8, 12), lambda j: M["hoof" if j % 2 else "hoof_l"], ch=0.36)

def _saddle():
    q, d = part("Saddle", (0, 44, 150), "Body")
    def mat(i, j):
        if i == 0: return M["red_d"]
        if i == 1: return M["stripe" if j % 2 else "gold"]                         # border at the hem
        if i == 3 and j % 4 == 0: return M["stripe"]                             # small pattern squares
        return M["red" if (i + j) % 3 else "red_d"]
    pk.zbody(q, BL, mat, n=20, ex=0.78, seed=6, top="red")
    pk.pillow(q, (0, 44, 200), (28, 9, 32), lambda j: M["seat" if j % 2 else "seat_l"], (0, 0, 1), (0, 1, 0), 0.34)        # seat cushion
    pk.pillow(q, (0, 44, 209.5), (18, 2.5, 20), M["stripe"], (0, 0, 1), (0, 1, 0), 0.34)
    for s in (1, -1):
        for y in (2, 30, 58, 86):                                                 # gold tassels
            x = s * (pk.lerp(BL, 104)[2] - 1)
            pk.limb(q, [(x, y, 106, 2, 2), (x, y, 96, 2, 2)], lambda j: M["gold_d"], up=(1, 0, 0))
            pk.pillow(q, (x, y, 88), (6, 6, 9), lambda j: M["gold" if j % 2 else "gold_d"], (s, 0, 0), (0, 0, 1), 0.36, 0.7)
    for y in (-14,):
        for x in (-30, 0, 30):
            pk.limb(q, [(x, y - 4, 106, 2, 2), (x, y - 6, 96, 2, 2)], lambda j: M["gold_d"], up=(1, 0, 0))
            pk.pillow(q, (x, y - 6, 88), (6, 6, 9), lambda j: M["gold" if j % 2 else "gold_d"], (0, -1, 0), (0, 0, 1), 0.36, 0.7)

EYE_Z = 200
HT = ((-140, 162, 194, 18), (-130, 158, 206, 26), (-110, 160, 214, 30), (-88, 164, 222, 32), (-70, 170, 222, 30), (-56, 178, 214, 22))
def _head():
    q, d = part("Neck", (0, -60, 140), "Body")
    pk.limb(q, [(0, -48, 118, 30, 34), (0, -60, 146, 28, 32), (0, -70, 170, 26, 30), (0, -76, 190, 24, 28)], lambda j: fur(1, j, j in (2, 3, 4)), up=(1, 0, 0))
    pk.limb(q, [(0, -56, 136, 29.5, 33.5), (0, -60, 146, 28.5, 32.5)], lambda j: M["red" if j % 2 else "red_d"], up=(1, 0, 0))     # neck collar
    pk.pillow(q, (0, -91, 138), (8, 3, 8), M["gold"], (0, -1, -0.3), ch=0.4)
    h, hd = part("Head", (0, -96, 192), "Neck")
    pk.ybody(h, HT, lambda i, j: fur(i, j, 4 < j < 13), n=18, ex=0.64, front="sand_l", back="sand")
    pk.ybody(h, ((-122, 156, 210, 29), (-114, 156, 212, 31)), lambda i, j: M["red" if j % 2 else "red_d"], n=18, ex=0.64)     # snout band
    pk.line(hd, [(-12, -140.6, 168), (0, -141.4, 167), (12, -140.6, 168)], 2.0, 1.4, key="nose")
    for s in (1, -1):
        pk.pillow(h, (s * 8, -141, 184), (3, 1.5, 4), M["nose"], ch=0.45)
        pk.pillow(h, (s * 31, -118, 184), (3, 6, 6), M["gold"], (s, 0, 0), (0, 0, 1), 0.4)                                  # band buckle
        E = pk.eye(h, (s * 31.5, -92, EYE_Z), (s * 0.85, -0.5, 0.05), 8.5, 8, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(h, tuple(E(1, -1, 0.025) * 100), (3.5, 0.8, 5.5), M["eye"], (s * 0.85, -0.5, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(h, E(-s * 9, 7, -0.03), E(s * 9, 12, -0.03), V((s * 0.85, -0.5, 0.3)), 0.07, 0.07, M["dark"])             # stern brow
        pk.pillow(h, (s * 24, -64, 228), (8, 5, 9), lambda j: M["sand_d" if j % 2 else "sand"], (s * 0.5, -1, 0.3), ch=0.4)  # ear
        pk.bp.bar(h, p3(s * 30, -118, 200), p3(s * 26, -70, 150), V((s, 0, 0)), 0.05, 0.04, M["red"])                         # strap to collar

STEPS = [("body", _body), ("saddle", _saddle), ("head", _head)]
pk.main("Kamel", "wueste", 1, COL, FUR, STEPS, HERE)
