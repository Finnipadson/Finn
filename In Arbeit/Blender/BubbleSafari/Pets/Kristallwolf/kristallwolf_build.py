"""Kristallwolf - Bubble-Safari-Pet (Kristall, Episch), Blockfiguren-Bauweise, nach ansichten-kristall-selten.webp Zeile 1
+ details-kristall-selten.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python kristallwolf_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px, faces -Y): snarling blue-purple wolf on 4 legs. body y -112..112 z 72..158 x +-62; front legs x +-48 -> paws
#   x +-78 (4 purple toes + light claws, paws to x +-106); back legs bent (thigh y 100 -> hock y 118 -> paw y 108).
#   head y -172..-58 z 104..222 x +-62: white muzzle + cheek ruff, black nose tip (y -174, z 158), OPEN mouth (upper jaw z 142+,
#   lower jaw z 102..130 down to y -148), dark pink mouth, pink tongue, 2+2 white fangs + small teeth; glowing cyan eyes x +-30 z 186
#   with heavy angry brows; ears x +-(44..66) to z 244, magenta inside.
#   MANE: ring of cyan / blue / purple crystals around the neck (x +-92 at z 150), crest of tall crystals on top (z 266),
#   sweeping back to y +30. White-grey chest ruff z 96..132. Cyan crystals on shoulders (x +-70 z 100), hips and flanks.
#   TAIL: crystal plume rising behind (y 85 -> 170, z 100 -> 216), cyan tips, purple base.
COL = dict(fur="#4747AC", fur_l="#6B59D2", fur_d="#323287", fur2="#7D8BDE", edge="#9C9CE0", dark="#1D1D57", nose="#141030",
           white="#D2DCF4", white2="#AEB8E6", mouth="#6A1850", tongue="#E060A8", teeth="#FFFFFF", ear="#C060D8", ear2="#9A3EC0", ear_l="#E08AF0",
           toe="#8C5BE0", toe_l="#B48AF0", claw="#E4DCFA", glow="#40E8FF", rim="#141040",
           cy="#7BDBFA", cy_l="#C8F4FF", cy_d="#3AACF4", bl="#2B5FE1", bl_l="#6E96F4", bl_d="#1E44B0", pu="#AF7CF4", pu_l="#D6B0FA", pu_d="#7A4ED8")
FUR = ("fur", "fur_l", "fur_d", "white", "white2")
fur = pk.mix("fur", "fur_l", "fur_d", "fur2")
CY, BL, PU = ("cy_l", "cy", "cy_d"), ("bl_l", "bl", "bl_d"), ("pu_l", "pu", "pu_d")
EX = 0.72
BT = ((-112, 80, 148, 50), (-86, 64, 158, 62), (-50, 60, 156, 64), (-10, 62, 152, 60), (30, 64, 150, 58), (70, 68, 148, 60), (100, 76, 140, 54), (116, 90, 128, 42))
def kr(q, p, d, r, h, keys): pk.kristall(q, p, d, r, h, keys, sides=6)

def _body():
    q, d = part("Body", (0, 0, 110))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        return fur(i, j, sn > 0.5)
    pk.ybody(q, BT, mat, n=18, ex=EX, front="fur", back="fur_d")
    # chest ruff (white-grey blocks under the mouth)
    rnd = random.Random(4)
    for k in range(9):
        x = (k % 3 - 1) * 16 + rnd.uniform(-3, 3); z = 100 + (k // 3) * 14
        pk.pillow(q, (x, -122 + (k // 3) * 2, z), (12, 6, 9), M["white" if (k + 1) % 3 else "white2"], (x * 0.01, -1, -0.2), ch=0.3)
    for k in range(6):                                                            # shaggy chest fur hanging down between the front legs
        x = (k % 3 - 1) * 15; z = 52 + (k // 3) * 20
        pk.pillow(q, (x, -104 + k // 3 * 4, z), (13, 12, 13), fur(k, 5, k % 2), (0, -1, -0.1), ch=0.3)
    for s in (1, -1):
        for front in (True, False):
            nm = f"Leg{'F' if front else 'B'}{'L' if s > 0 else 'R'}"
            if front:
                L, ld = part(nm, (s * 48, -84, 110), "Body")
                pk.limb(L, [(s * 48, -80, 118, 26, 26), (s * 54, -86, 60, 21, 22), (s * 66, -90, 22, 18, 19)], lambda j: fur(2, j, j in (2, 3, 4)))
                pc = (s * 76, -94, 9)
            else:
                L, ld = part(nm, (s * 46, 80, 110), "Body")
                pk.limb(L, [(s * 46, 70, 126, 32, 36), (s * 52, 98, 64, 24, 26)], lambda j: fur(1, j, j in (2, 3, 4)))        # big thigh
                pk.limb(L, [(s * 52, 102, 70, 17, 18), (s * 60, 96, 22, 16, 17)], lambda j: fur(3, j))                        # shin
                pc = (s * 70, 92, 9)
            pk.pfote(L, pc, 26, 18, 9, ("toe", "toe_l"), toes=4, claw="claw", claw_len=7)
            kr(L, (s * 66, -94 if front else 92, 96 if front else 108), (s * 1, -0.35 if front else 0.2, 0.25), 9, 30, CY)   # shoulder / hip crystal
            kr(L, (s * 70, -100 if front else 110, 40), (s * 1, -0.3, 0.1), 6, 18, BL if front else PU)
    for y, z, keys in ((-20, 104, CY), (34, 110, BL), (64, 132, PU)):            # flank crystals
        for s in (1, -1):
            p, n = pk.ysurf(BT, y, 90 - s * 70, -3, EX); kr(q, p, (n[0], n[1], n[2] + 0.2), 8, 22, keys)
    for k, y in enumerate((-10, 22, 54, 84)):                                     # spine crystals
        z = pk.lerp(BT, y)[1]; f = 1 - k * 0.12; kr(q, (0, y, z - 6), (0, 0.5, 1), 11 * f, 34 * f, (CY, BL, PU, CY)[k])

def _mane():
    """Crystal mane: ring of long crystals around the neck, pointing out and back; crest of tall crystals on top."""
    q, d = part("Mane", (0, -60, 160), "Body")
    pk.ybody(q, ((-96, 112, 214, 56), (-66, 104, 214, 64), (-36, 104, 196, 62)), lambda i, j: fur(i + 5, j, True), n=16, ex=0.8, seed=9)
    rnd = random.Random(7); C = V((0, -60, 162)); cols = (CY, PU, BL, CY, BL)
    for ri, (y, R, f) in enumerate(((-86, 70, 1.0), (-58, 74, 1.05), (-28, 68, 0.92), (2, 56, 0.75))):
        cnt = (13, 13, 11, 8)[ri]
        for k in range(cnt):
            a = -50 + 280 * (k + 0.5 * (ri % 2)) / cnt + rnd.uniform(-5, 5)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p = (C.x + c * R * 0.86, y, C.z + s * R * 0.82 - 4)
            dv = (c * 1.0, 0.35 + ri * 0.25, s * 0.95 + 0.15)
            kr(q, p, dv, rnd.uniform(9, 12) * f, rnd.uniform(36, 48) * f * (1.15 if 50 < a < 130 else 1.0), cols[(k + ri) % 5])
    for y, z, h, keys in ((-62, 222, 58, CY), (-44, 214, 48, PU), (-80, 218, 40, BL), (-24, 200, 40, CY)):   # crest on top
        kr(q, (0, y, z), (0, 0.18, 1), 14 if h > 50 else 11, h, keys)
    for s in (1, -1):
        kr(q, (s * 20, -64, 218), (s * 0.45, 0.2, 1), 11, 44, PU)
        kr(q, (s * 38, -60, 208), (s * 0.8, 0.25, 1), 11, 42, CY)

def _tail():
    q, d = part("Tail", (0, 110, 122), "Body")
    pk.limb(q, [(0, 104, 120, 18, 18), (0, 126, 140, 16, 16), (0, 140, 164, 13, 13)], lambda j: fur(2, j, j in (2, 3)), up=(1, 0, 0))
    rnd = random.Random(3)
    for k in range(22):                                                           # crystal plume rising behind, purple base -> cyan tips
        t = k / 21; y = 108 + t * 44; z = 118 + t * 56; side = (k % 3 - 1)
        dv = (side * 0.55 + rnd.uniform(-0.12, 0.12), 0.75 + t * 0.2 - 0.3 * (k % 2), 1.0 - t * 0.2)
        kr(q, (side * 10, y, z), dv, rnd.uniform(11, 14) * (1 - t * 0.15), rnd.uniform(48, 64) * (1 - t * 0.1), (PU, BL, PU, CY)[k % 4] if t < 0.5 else (CY, BL, CY)[k % 3])
    kr(q, (0, 150, 182), (0, 0.6, 1), 15, 62, CY)
    kr(q, (0, 160, 170), (0, 1, 0.5), 13, 52, CY)
    for k, (y, z, h) in enumerate(((128, 122, 56), (138, 136, 60), (146, 150, 54))):   # lower plume pointing back
        for sd in (-1, 1): kr(q, (sd * 8, y, z), (sd * 0.35, 1, 0.35 + k * 0.15), 12, h, (PU, BL, CY)[k])

EYE_X, EYE_Z = 30, 186
HT = ((-178, 150, 164, 10), (-164, 146, 172, 15), (-148, 144, 180, 21), (-130, 140, 194, 31), (-112, 136, 210, 45), (-94, 134, 220, 57), (-76, 136, 222, 62), (-60, 142, 214, 56))
JT = ((-154, 98, 110, 10), (-138, 98, 118, 15), (-118, 102, 128, 23), (-98, 110, 136, 30))
EAR = ((0.0, 1.0), (0.25, 0.92), (0.5, 0.7), (0.75, 0.42), (0.92, 0.18), (1.0, 0.06))      # pointed triangle ear
def _head():
    q, d = part("Head", (0, -110, 170), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i <= 3 and sn < 0.4: return M["white" if (i + j) % 3 else "white2"]      # white muzzle
        if i >= 4 and sn < -0.05 and abs(c) > 0.25: return M["white" if (i + j) % 3 else "white2"]   # white cheeks
        if i in (3, 4) and sn > 0.4 and abs(c) < 0.5: return M["fur2"]              # light blaze between the eyes
        return fur(i, j, sn > 0.55)
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="nose", back="fur")
    pk.pillow(q, (0, -176, 162), (9, 5, 6), M["nose"], ch=0.45)                     # black nose on the tip
    pk.pillow(q, (0, -168, 168), (7, 8, 3), M["nose"], (0, -0.2, 1), (0, -1, 0), ch=0.4)
    # open mouth: dark inside + tongue, jagged teeth along both jaws
    pk.pillow(q, (0, -128, 130), (20, 32, 14), M["mouth"], ch=0.3)
    pk.pillow(q, (0, -136, 118), (12, 18, 4), M["tongue"], ch=0.35)
    for s in (1, -1):
        pk.bp.chunk(q, p3(s * 9, -164, 148), p3(s * 9, -165, 122), V((0, -1, 0)), 0.05, 0.035, 0.012, 0.01, M["teeth"], 0.3)    # big upper fangs
        for x, y, L in ((14, -152, 10), (18, -140, 8), (22, -128, 9), (26, -116, 7)):                                            # upper tooth row
            pk.bp.chunk(q, p3(s * x, y, 145), p3(s * x, y, 145 - L), V((s, 0, 0)), 0.035, 0.03, 0.008, 0.008, M["teeth"], 0.3)
        y0 = min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-9, 9) for dz in (-6, 6))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.1), 12, 6.5, ("rim", "glow", "rim", "shine"), iris=False, e0=-0.05)
        pk.braue(q, E, 12, 6.5, "dark", s, w=18, th=6, lift=2.0, drop=11, depth=0.09)  # heavy angry brow, low at the nose
        # white cheek ruff: spiky fur blades pointing out and back (concept FACE box)
        pts = []
        for k in range(7):
            z = 140 + k * 8; y = -104 + (k % 2) * 8
            pts.append(((s * (54 + (k % 3) * 3), y, z), (s, -0.25, 0.05 * (k - 3)), (s * 0.5, 0.7, -0.2)))
        pk.fur(q, pts, ("white", "white2"), L=(18, 26), w=(10, 13), seed=5 + s, th=5.0)
    J, jd = part("Jaw", (0, -100, 122), "Head")
    pk.ybody(J, JT, lambda i, j: M["white" if (i + j) % 3 else "white2"], n=14, ex=0.66, front="white", back="white2")
    for s in (1, -1):
        pk.bp.chunk(J, p3(s * 8, -148, 108), p3(s * 8, -149, 130), V((0, -1, 0)), 0.045, 0.032, 0.01, 0.009, M["teeth"], 0.3)    # lower fangs
        for x, y, L in ((12, -138, 8), (16, -126, 7), (20, -114, 6)):
            pk.bp.chunk(J, p3(s * x, y, 114), p3(s * x, y, 114 + L), V((s, 0, 0)), 0.03, 0.026, 0.008, 0.008, M["teeth"], 0.3)
    for s in (1, -1):
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -84, 214), "Head")
        pk.ohr(e, (s * 40, -84, 204), (s * 64, -90, 250), (s * 0.35, -1, 0.1), 44, 12, ("fur", "fur_d"), ("ear2", "ear", "ear_l"), rows=9, shape=EAR, seed=4 + s)

STEPS = [("body", _body), ("mane", _mane), ("tail", _tail), ("head", _head)]
pk.main("Kristallwolf", "kristall-selten", 0, COL, FUR, STEPS, HERE, light=1.2, side_az=70, gaps=0.45, moves={"LegFL": (0, 16, 0), "LegFR": (0, 16, 0)},
        glow={"cy": 1.2, "cy_l": 1.0, "cy_d": 0.7, "bl": 0.6, "bl_l": 0.5, "bl_d": 0.4, "pu": 0.5, "pu_l": 0.5, "pu_d": 0.4, "glow": 4.0},
        shots=[((0, -50, 170), 0, 89.9, 230), ((0, -130, 160), 90, 4, 150)])     # A: Maehne von oben, B: Fauchendes Maul von der Seite
