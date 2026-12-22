"""Kamel - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python kamel_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): sand camel on 4 long legs (z 0..96, dark hooves), faces -Y. body y -70..128 z 76..150 +-52; one hump to z 204 under a
#   red saddle blanket with cream/gold stripes, a seat cushion on top and 4 gold tassels per side (z ~100); neck rising forward to the
#   head y -138..-56 z 160..224 with small ears to z 232, yellow eyes + stern brows; red harness: snout band + neck collar with gold buckles;
#   thin tail at the back with a dark tuft.
COL = dict(sand="#F0A85C", sand_l="#FAC27A", sand_d="#DA9048", edge="#FFE6C0", red="#B8322A", red_d="#8E2420", stripe="#F4D9A6", gold="#FFC21A",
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
            pk.limb(L, [(s * x, y, 100, 20, 22), (s * x, y, 56, 16, 17), (s * x, y - 2, 46, 18, 18), (s * x, y - 2, 36, 15, 16), (s * x, y - 3, 16, 14, 15)], lambda j: fur(2, j, j in (2, 3, 4)))
            pk.limb(L, [(s * x, y, 52, 18.5, 19), (s * x, y - 2, 40, 18.5, 19)], lambda j: M["hoof" if j % 2 else "hoof_l"])   # dark knee pad
            pk.pillow(L, (s * x, y - 6, 7), (17, 19, 7.5), lambda j: M["hoof_l" if j in (4, 5) else "hoof"], ch=0.3)
            pk.line(ld, [(s * x, y - 25.6, 1), (s * x, y - 25.6, 13)], 2.0, 1.2)
    T, _ = part("Tail", (0, 128, 128), "Body")
    pk.limb(T, [(0, 126, 130, 6, 6), (0, 134, 116, 5, 5), (0, 136, 98, 4.5, 4.5)], lambda j: M["sand_d"])
    pk.pillow(T, (0, 136, 88), (8, 8, 12), lambda j: M["hoof" if j % 2 else "hoof_l"], ch=0.36)

def _saddle():
    """Stepped saddle blanket (details-wueste DETAIL A): dark brown hem, red blanket with a cream step-pattern band, 3 red tiers
    stepping up over the hump, brown seat on top, red corner flaps, 5 gold tassels per side."""
    q, d = part("Saddle", (0, 44, 150), "Body")
    blk = lambda c, r, key, ch=0.14: pk.pillow(q, c, (r[0], r[2], r[1]), M[key] if isinstance(key, str) else key, (0, 0, 1), (0, 1, 0), ch, 0.97)
    blk((0, 44, 104), (57, 72, 5), "hoof")                                       # dark brown hem
    blk((0, 44, 128), (56, 70, 22), lambda j: M["red" if j % 3 else "red_d"])   # red blanket over the back
    rnd = random.Random(4)
    for s in (1, -1):                                                            # cream step pattern on both sides
        for k, y in enumerate(range(-20, 112, 12)):
            h = 4 if k % 2 else 7
            pk.pillow(q, (s * 57, y, 117 + h * 0.4), (5.5, 2, h), M["stripe"], (s, 0, 0), (0, 0, 1), 0.15, 0.95)
        for y in (-22, 110):                                                     # red corner flaps
            pk.pillow(q, (s * 54, y, 104), (12, 4, 14), lambda j: M["red_d" if j % 2 else "red"], (s, 0, 0), (0, 0, 1), 0.2, 0.92)
        for y in (-12, 18, 46, 74, 102):                                         # gold tassels on the hem
            pk.limb(q, [(s * 57, y, 100, 2, 2), (s * 57, y, 92, 2, 2)], lambda j: M["gold_d"], up=(1, 0, 0))
            pk.pillow(q, (s * 57, y, 85), (6.5, 6.5, 8.5), lambda j: M["gold" if j % 2 else "gold_d"], (s, 0, 0), (0, 0, 1), 0.3, 0.75)
    for y in (-24, 112):                                                         # pattern band front + back
        for k, x in enumerate(range(-48, 50, 12)):
            h = 4 if k % 2 else 7
            pk.pillow(q, (x, y + (-2 if y < 0 else 2), 117 + h * 0.4), (5.5, 2, h), M["stripe"], (0, -1 if y < 0 else 1, 0), (0, 0, 1), 0.15, 0.95)
    blk((0, 44, 156), (47, 58, 7), "red_d")                                      # tiers stepping up
    blk((0, 44, 168), (39, 48, 6), "red")
    for s in (1, -1): pk.pillow(q, (s * 39.5, 44, 168), (40, 2, 3.5), M["stripe"], (s, 0, 0), (0, 0, 1), 0.2, 0.95)
    blk((0, 44, 180), (31, 38, 6), "red_d")
    blk((0, 44, 192), (24, 30, 6), "seat")                                       # brown seat
    blk((0, 44, 201), (16, 21, 4), "seat_l")

EYE_Z = 200
HT = ((-116, 166, 222, 24), (-104, 164, 228, 27), (-84, 166, 230, 28), (-68, 170, 226, 26), (-56, 178, 216, 20))
MZ = ((-160, 158, 194, 18), (-154, 154, 200, 21), (-132, 154, 202, 22), (-112, 158, 200, 22))
def _head():
    q, d = part("Neck", (0, -60, 140), "Body")
    pk.limb(q, [(0, -48, 118, 30, 34), (0, -60, 146, 28, 32), (0, -70, 170, 26, 30), (0, -76, 190, 24, 28)], lambda j: fur(1, j, j in (2, 3, 4)), up=(1, 0, 0))
    pk.limb(q, [(0, -56, 136, 29.5, 33.5), (0, -60, 146, 28.5, 32.5)], lambda j: M["red" if j % 2 else "red_d"], up=(1, 0, 0))     # neck collar
    pk.pillow(q, (0, -91, 138), (8, 3, 8), M["gold"], (0, -1, -0.3), ch=0.4)
    h, hd = part("Head", (0, -96, 192), "Neck")
    pk.ybody(h, HT, lambda i, j: fur(i, j, 4 < j < 13), n=18, ex=0.5, front="sand", back="sand")                      # boxy skull
    pk.ybody(h, MZ, lambda i, j: M["sand_l" if (i + j) % 3 else "sand"], n=18, ex=0.48, front="sand_l", back="sand")      # long box snout
    pk.ybody(h, ((-140, 151, 203, 24), (-132, 151, 203, 24)), lambda i, j: M["red" if j % 2 else "red_d"], n=18, ex=0.48)   # snout band
    pk.pillow(h, (0, -156, 162), (18, 6, 6), lambda j: M["sand" if j % 2 else "sand_d"], ch=0.35)                        # chin
    pk.line(hd, [(-13, -161.6, 170), (0, -162.2, 169), (13, -161.6, 170)], 2.0, 1.4, key="nose")
    for s in (1, -1):
        pk.pillow(h, (s * 8, -162, 188), (4.5, 1.6, 3), M["nose"], ch=0.4)                                                  # nostril slits
        pk.pillow(h, (s * 25, -136, 178), (3, 7, 7), M["gold"], (s, 0, 0), (0, 0, 1), 0.3)                                  # gold buckle on the cheek
        E = pk.auge_gelb(h, (s * 25, -110, EYE_Z), (s * 0.5, -0.86, 0.05), 9.5, 9.5, ("dark", "yel", "eye", "shine"))
        pk.braue(h, E, 9.5, 9.5, "dark", s, th=5.5, lift=2, drop=6)                       # heavy stern lid-brow
        pk.pillow(h, (s * 30, -68, 234), (7, 4.5, 9), lambda j: M["sand_d" if j % 2 else "sand"], (s * 0.5, -1, 0.1), (s * 0.6, 0, 1), ch=0.3)   # upright ear
        pk.pillow(h, (s * 31.5, -72, 234), (4.5, 1.5, 6), M["dark"], (s * 0.5, -1, 0.1), (s * 0.6, 0, 1), ch=0.3)
        pk.bp.bar(h, p3(s * 25, -134, 186), p3(s * 27, -76, 218), V((s, 0, 0)), 0.05, 0.035, M["red"])                        # cheek strap up behind the ear
        pk.bp.bar(h, p3(s * 25, -138, 172), p3(s * 28, -70, 150), V((s, 0, 0)), 0.05, 0.035, M["red"])                        # rein to the collar

STEPS = [("body", _body), ("saddle", _saddle), ("head", _head)]
pk.main("Kamel", "wueste", 1, COL, FUR, STEPS, HERE, passform=True, light=1.1, gaps=True, side_az=70, moves={"LegFL": (0, 16, 0), "LegFR": (0, 16, 0), "Neck": (0, 8, 4)},
        shots=[((0, 44, 150), 90, 5, 230), ((0, -105, 192), 90, 5, 140)])     # A: Sattel von der Seite, B: Kopf mit Zaumzeug von der Seite
