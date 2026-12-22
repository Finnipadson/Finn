"""Kristallechse - Bubble-Safari-Pet (Kristall), Blockfiguren-Bauweise, nach ansichten-kristall.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python kristallechse_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): dark blue-purple lizard on 4 sprawled legs, faces -Y. body y -76..72 z 24..100, white throat + belly; big raised
#   head y -156..-46 z 72..168 with a white jaw + wide grin, glowing purple eyes x +-30 z 138 + stern brows; crown of cyan/purple
#   crystals to z 205; crystal ridge down the back; tail rises behind and curls forward (y 152, top z 195) with crystals on its
#   outer edge; sprawled legs to x +-100 with pink claws and cyan shoulder crystals.
COL = dict(fur="#574CB1", fur_l="#A08AD8", fur_d="#40348A", edge="#C8C0F0", white="#F2F0FA", white2="#DCD8EE", teeth="#FFFFFF", claw="#E070D8", claw_l="#F49AEA",
           glow="#D84AF8", dark="#1E1640", nose="#2A2050", bl="#219AEB", bl_l="#6EC4F4", bl_d="#1670B8",
           cy="#5EE6F2", cy_l="#B0F8FF", cy_d="#22A8D0", pu="#9A40E0", pu_l="#C88AF4", pu_d="#7230B8")
FUR = ("fur", "fur_l", "fur_d", "white", "white2")
fur = pk.mix("fur", "fur_l", "fur_d")
CY = lambda: [M["cy_l"], M["cy"], M["cy_d"]]; PU = lambda: [M["pu_l"], M["pu"], M["pu_d"]]; BL = lambda: [M["bl_l"], M["bl"], M["bl_d"]]
BT = ((-76, 34, 100, 36), (-56, 20, 102, 52), (-20, 14, 96, 58), (20, 14, 90, 56), (50, 22, 82, 46), (72, 36, 74, 30))
EX = 0.72
def gem(q, p, d, r, h, col, sides=5): pk.bp.gem(q, p3(*p), V(d).normalized(), r, h, col(), sides=sides, turn=0.5, waist=0.42)

def _body():
    q, d = part("Body", (0, 0, 60))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if sn < -0.3 and abs(c) < 0.7 and i < 3: return M["white" if (i + j) % 3 else "white2"]
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=EX, front="white", back="fur")
    for s in (1, -1):
        for y in (-50, 50):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * 50, y, 60), "Body")
            e = 1 if y > 0 else -1; ye, yf = y + e * 18, y + e * 30
            pk.limb(L, [(s * 46, y, 62, 22, 24), (s * 72, ye, 50, 19, 21)], lambda j: fur(1, j, j in (2, 3, 4)))
            pk.limb(L, [(s * 74, ye, 52, 18, 20), (s * 96, yf - 4, 12, 18, 20)], lambda j: fur(2, j))
            pk.pillow(L, (s * 94, yf - 10, 7), (19, 19, 7.5), lambda j: M["fur_l" if j in (4, 5) else "fur_d"], ch=0.3)
            for k in (-12, -4, 4, 12):                                             # pink claws
                pk.bp.chunk(ld, p3(s * 94 + k * 1.1, yf - 24, 7), p3(s * 94 + k * 1.6, yf - 38, 4), V((0, 0, 1)), 0.07, 0.07, 0.045, 0.04, M["claw" if k % 8 else "claw_l"], 0.3)
            gem(L, (s * 58, y, 82), (s * 0.3, 0, 1), 0.16, 0.38, CY if y < 0 else BL)       # shoulder crystal
            gem(L, (s * 78, ye, 62), (s * 0.4, -0.2, 1), 0.1, 0.22, PU)
    for k, y in enumerate((-60, -36, -12, 12, 36, 58)):                            # crystal ridge
        z = pk.lerp(BT, y)[1]; f = 1.0 - k * 0.09
        gem(q, (0, y, z - 6), (0, 0.25, 1), 0.26 * f, 0.78 * f, CY)
        for s in (1, -1):
            p, n = pk.ysurf(BT, y + 6, 90 - s * 34, -4, EX)
            gem(q, p, (n[0] * 1.3, 0.2, n[2]), 0.14 * f, 0.4 * f, PU if k % 2 else BL)

def _tail():
    q, d = part("Tail", (0, 62, 64), "Body")
    C = [(0, 60, 64), (0, 96, 66), (0, 128, 76), (0, 154, 98), (0, 166, 126), (0, 162, 156), (0, 146, 178), (-4, 124, 184), (-6, 108, 182)]
    for i in range(len(C) - 1):
        w0, w1 = 24 - i * 1.6, 24 - (i + 1) * 1.6
        pk.limb(q, [C[i] + (w0, w0), C[i + 1] + (w1, w1)], lambda j, i=i: fur(i, j, j in (2, 3, 4)), up=(1, 0, 0))
    cen = V((0, 124, 126))
    for i in range(1, len(C) - 1):                                                # crystals on the outer edge of the curl
        p = V(C[i]); out = (p - cen); out.x = 0; out = out.normalized(); w = 24 - i * 1.6
        gem(q, tuple(p + out * (w * 0.6)), tuple(out + V((0, 0, 0.2))), 0.15 * (1 - i * 0.05), 0.38 * (1 - i * 0.05), (CY, PU, BL)[i % 3])
    gem(q, C[-1], (-0.1, -1, 0.2), 0.17, 0.46, CY)
    for s in (1, -1): gem(q, C[-1], (s * 0.6, -1, 0.3), 0.12, 0.34, PU)

EYE_X, EYE_Z = 30, 137
HT = ((-162, 92, 124, 30), (-150, 86, 132, 40), (-128, 80, 146, 46), (-104, 78, 162, 52), (-80, 80, 168, 52), (-58, 84, 164, 46), (-44, 90, 152, 36))
def _head():
    q, d = part("Head", (0, -96, 120), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.12 and i < 4 or sn < -0.45: return M["white" if (i + j) % 3 else "white2"]   # white lower jaw
        return fur(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.44, front="fur", back="fur")
    yf = lambda x, z: pk.yfront(HT, x, z, 0.44)
    pk.line(d, [(x, yf(x, 106) - 0.8, 106 + abs(x) * 0.08) for x in (-46, -34, -20, -8, 8, 20, 34, 46)], 2.4, 1.6, key="dark")   # wide grin
    for x in (-27, -18, -9, 0, 9, 18, 27):                                        # white teeth row under the grin
        pk.pillow(q, (x, yf(x, 101) - 1.2, 101.5), (4.3, 2.2, 4), M["teeth"], ch=0.2)
    for s in (1, -1):
        pk.pillow(q, (s * 9, -163, 120), (3, 1.5, 2.5), M["nose"], ch=0.45)
        y0 = min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.44) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.4, -1, 0.05), 11, 8, ("rim", "glow", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 9, 7, -0.045), E(s * 11, 13, -0.045), V((s * 0.4, -1, 0.3)), 0.08, 0.08, M["dark"])              # stern brow
        for x, z, col, r, h, tilt in ((20, 164, PU, 0.19, 0.56, 0.35), (38, 156, CY, 0.17, 0.48, 0.7), (50, 140, BL, 0.14, 0.38, 1.1), (54, 118, PU, 0.1, 0.26, 1.6)):    # crown sides
            gem(q, (s * x, -72, z), (s * tilt, 0.7, 1), r, h, col)
        gem(q, (s * 50, -70, 110), (s, 0.1, 0.2), 0.08, 0.2, CY)                     # cheek crystals
    gem(q, (0, -76, 164), (0, 0.2, 1), 0.24, 0.78, CY)                             # crown centre
    for y, z, f in ((-66, 162, 0.9), (-50, 150, 0.78)):                             # crown sweeping back over the neck
        gem(q, (0, y, z), (0, 0.7, 1), 0.2 * f, 0.58 * f, CY)
        for s in (1, -1): gem(q, (s * 24, y + 4, z - 6), (s * 0.5, 0.7, 1), 0.11 * f, 0.34 * f, PU)
    gem(q, (0, -128, 144), (0, -0.6, 1), 0.07, 0.16, CY)                            # forehead crystal

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Kristallechse", "kristall", 3, COL, FUR, STEPS, HERE, passform=True, light=1.25, side_az=70, moves={"Head": (0, -6, 6), "Tail": (0, -12, 0), "LegFL": (0, 16, 0), "LegFR": (0, 16, 0), "LegBL": (-6, 0, 0), "LegBR": (6, 0, 0)},
        glow={"cy": 1.2, "cy_l": 1.0, "cy_d": 0.7, "pu": 0.5, "pu_l": 0.5, "pu_d": 0.4, "bl": 0.7, "bl_l": 0.6, "bl_d": 0.5, "glow": 4.0, "claw": 0.6},
        shots=[((0, -110, 135), 90, 5, 180), ((0, 120, 130), 90, 5, 170)])     # A: Krone von der Seite, B: Rollschwanz von der Seite
