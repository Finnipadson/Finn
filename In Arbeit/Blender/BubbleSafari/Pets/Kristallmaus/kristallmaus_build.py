"""Kristallmaus - Bubble-Safari-Pet (Kristall), Blockfiguren-Bauweise, nach ansichten-kristall.webp Zeile 1. KEINE Plattform.
Headless: blender -b --factory-startup --python kristallmaus_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): purple-grey mouse on 4 short legs, faces -Y. body y -64..72 z 14..110 +-64, white chest/belly; pointed head
#   y -140..-38 z 80..168 (pink nose y -142 z 98), white muzzle + whiskers to x +-60, glowing pink eyes x +-24 z 128 + stern brows;
#   two huge round ears (x +-64, z 160, r 34) pink inside with cyan crystal tips; cyan + purple crystal cluster on the back
#   (up to z ~150); tail on its LEFT side (+x) curling up behind (y 134, z 90) with pink rings and a cyan crystal tip; pink paws.
COL = dict(fur="#8268CC", fur_l="#9CA0E8", fur_d="#463888", edge="#C8C0F0", white="#F4F0FC", white2="#E2DCF0", pink="#E25AEC", pink2="#C83EDC", pink_l="#F7A4FB",
           paw="#E87AD8", paw_l="#F8A8FC", nose="#F25AB8", glow="#FF3ED8", dark="#2E2458", whisk="#E8E6F2",
           cy="#5EE6F2", cy_l="#7EE8FA", cy_d="#22A8D0", pu="#9A5AE8", pu_l="#C49AFA", pu_d="#6A36B8")
FUR = ("fur", "fur_l", "fur_d", "white", "white2")
fur = pk.mix("fur", "fur_l", "fur_d")
CY = lambda: [M["cy_l"], M["cy"], M["cy_d"]]; PU = lambda: [M["pu_l"], M["pu"], M["pu_d"]]
BT = ((-64, 32, 92, 40), (-44, 18, 106, 56), (-10, 14, 112, 64), (30, 14, 106, 62), (56, 20, 92, 50), (72, 34, 72, 28))
EX = 0.72

def _body():
    q, d = part("Body", (0, 0, 60))
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i < 3 and sn < -0.1 and abs(c) < 0.7: return M["white" if (i + j) % 3 else "white2"]
        return fur(i, j, 4 < j < 13)
    pk.ybody(q, BT, mat, n=18, ex=EX, front="white", back="fur")
    for s in (1, -1):
        for y, x, zl in ((-58, 40, 40), (42, 46, 46)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, zl), "Body")
            if y > 0: pk.pillow(L, (s * 52, 36, 46), (14, 26, 26), lambda j: fur(1, j), (0, 1, 0))        # haunch
            pk.limb(L, [(s * x, y, zl, 13, 14), (s * x, y - 2, 14, 12, 13)], lambda j: fur(2, j))
            pk.pillow(L, (s * x, y - 6, 7), (15, 15, 7.5), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * x, y - 21.6, 1, 10, (-5, 0, 5))
    rnd = random.Random(4)                                                         # crystal cluster on the back
    for k, y in enumerate((-40, -16, 8, 32, 54)):
        big = 1.0 - abs(k - 1.6) * 0.14
        for a, f, col in ((90, 1.0, CY), (90 - 30, 0.72, PU), (90 + 30, 0.72, PU), (90 - 56, 0.5, CY), (90 + 56, 0.5, CY)):
            if k == 4 and f < 0.6: continue
            p, n = pk.ysurf(BT, y + rnd.uniform(-3, 3), a + rnd.uniform(-5, 5), -4, EX)
            dr = V((n[0] * 0.55, 0.25, n[2] + 0.7)).normalized()
            pk.bp.gem(q, p3(*p), dr, 0.32 * f * big, 0.72 * f * big, col(), sides=4, turn=0.5 + k * 0.1, waist=0.35)
    for k, y in enumerate((-20, 4, 28)):                                          # side crystals on its LEFT flank (FRONT view: image right)
        p, n = pk.ysurf(BT, y, 14, -4, EX); pk.bp.gem(q, p3(*p), V((1, 0.1, 0.55)).normalized(), 0.15, 0.36, (CY if k % 2 else PU)(), sides=4, turn=0.5, waist=0.35)

def _tail():
    q, d = part("Tail", (8, 66, 36), "Body")
    # tail swings out to its LEFT (+x) and curls in a plane facing front-left: seen in FRONT (image right) and SIDE (behind)
    cc, e1 = V((84, 104, 54)), V((0.6, 0.8, 0)).normalized(); C = [(8, 66, 36), (36, 92, 24)]
    for k in range(9):
        t = math.radians(-110 + 48 * k); r = 30 - 2.6 * k; p = cc + e1 * (r * math.cos(t)) + V((0, 0, r * math.sin(t))); C.append(tuple(p))
    for i in range(len(C) - 1):
        w0, w1 = 11 - i * 0.6, 11 - (i + 1) * 0.6
        key = ("fur", "fur_d")[i % 2] if i < 3 else ("pink2", "pu")[i % 2]
        pk.limb(q, [C[i] + (w0, w0), C[i + 1] + (w1, w1)], lambda j, key=key: M[key], up=(0, 0, 1))
    pk.bp.gem(q, p3(*C[-1]), V((-0.2, -0.8, 0.2)).normalized(), 0.16, 0.3, CY(), sides=4, turn=0.5, waist=0.35)
    for i in (3, 5, 7):                                                          # crystal spikes along the curl
        p = V(C[i]); out = (p - cc); out.x *= 0.3; out = out.normalized() if out.length > 1e-3 else V((0, 0, 1))
        pk.bp.gem(q, tuple(p + out * 8) if False else p3(*(p + out * 8)), (out + V((0.2, 0, 0))).normalized(), 0.1, 0.22, (CY if i % 2 else PU)(), sides=4, turn=0.2, waist=0.35)

EYE_X, EYE_Z = 24, 128
HT = ((-140, 90, 102, 6), (-128, 84, 116, 16), (-110, 80, 132, 30), (-90, 80, 150, 44), (-70, 84, 164, 52), (-52, 92, 168, 50), (-36, 104, 160, 36))
def _head():
    q, d = part("Head", (0, -80, 120), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if sn < -0.35 and i < 4: return M["white" if (i + j) % 3 else "white2"]            # white muzzle + chin
        return fur(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="white", back="fur")
    pk.pillow(q, (0, -142, 98), (7, 4, 5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -141, 90), (s * 5, -138, 87), (s * 11, -132, 89)], 1.6, 1.2)
        for k, dz in enumerate((-3, 3)):                                           # whiskers
            pk.bp.bar(q, p3(s * 10, -132, 96 + dz), p3(s * (80 - k * 6), -120, 94 + dz * 3), V((0, -1, 0)), 0.016, 0.016, M["whisk"])
        y0 = min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.4, -1, 0.05), 10, 8, ("rim", "glow", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 10, 13, -0.045), V((s * 0.4, -1, 0.3)), 0.07, 0.07, M["dark"])              # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 56, -40, 164), "Head")
        n = (s * 0.55, -0.85, 0.1)
        pk.pillow(e, (s * 66, -38, 168), (39, 8, 39), lambda j: fur(1, j, j in (4, 5)), n, ch=0.34)
        for (dx, dy, rr, kk) in ((0, 0, 28, "pink2"), (0.8, -1.3, 21, "pink"), (1.6, -2.6, 13, "pink_l")):   # stepped gradient, light centre
            pk.pillow(e, (s * (68 + dx), -46 + dy, 166 - dx), (rr, 2.5, rr * 1.04), M[kk], n, ch=0.3)
        for k, (dx, dz, ax, r, h) in enumerate(((0, 28, 0.1, 0.2, 0.3), (16, 24, 0.7, 0.16, 0.24), (-16, 26, -0.5, 0.16, 0.24), (28, 10, 1.0, 0.12, 0.18), (-28, 12, -0.9, 0.11, 0.16))):
            pk.bp.gem(e, p3(s * (66 + dx), -36, 170 + dz * 1.12), V((s * ax, 0.1, 1)).normalized(), r, h, CY(), sides=4, turn=0.5, waist=0.35)

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Kristallmaus", "kristall", 0, COL, FUR, STEPS, HERE, passform=True, side_az=70, glow={"cy": 0.8, "cy_l": 0.6, "cy_d": 0.6, "pu": 1.0, "pu_l": 0.9, "pu_d": 0.7, "glow": 2.5, "pink": 0.6, "pink2": 0.5, "pink_l": 0.7},
        shots=[((0, 40, 115), 180, 18, 210), ((64, -46, 166), 0, 3, 100)])     # A: Kristalle von hinten, B: Ohr von vorne
