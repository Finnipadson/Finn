"""Seehund - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python seehund_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): grey spotted seal lying on its belly, front raised, faces -Y. body y -112..112 sloping from z 160 (neck) to z 30 (tail),
#   +-66, white chest; head z 96..180 (y -146..-56) with OPEN mouth (pink tongue, small white teeth), black nose, whiskers, yellow eyes +
#   stern brows; 2 wide blue front flippers to x +-108 and a blue tail fin fanning out to +-118 at y 110..150; ice crystals along the back.
COL = dict(grey="#9AA4C4", grey_l="#B4BCD8", grey_d="#5E6888", edge="#E4E8F4", white="#F4F6FA", white2="#E0E6F0", blue="#4E74B8", blue_l="#6A8ED0",
           blue_d="#3A5A98", mouth="#7A2A34", tongue="#E8708A", tooth="#FFFFFF", nose="#1E2230", ice="#6EB8F0", ice_l="#B8E2FF", ice_d="#3A88D0",
           yel="#FFC81E", dark="#2E3248", whisk="#E8ECF4")
FUR = ("grey", "grey_l", "grey_d", "white", "white2")
grey = pk.mix("grey", "grey_l", "grey"); GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]
BT = ((-112, 80, 152, 34), (-92, 44, 160, 50), (-62, 16, 150, 62), (-22, 8, 130, 66), (18, 8, 110, 62), (56, 8, 84, 50), (86, 10, 58, 32), (108, 12, 38, 16))
rnd0 = random.Random(11); SPOT = {(rnd0.randrange(8), rnd0.randrange(20)) for _ in range(64)}

def _body():
    q, d = part("Body", (0, 0, 70))
    def mat(i, j):
        a = pk.ang(j, 20); sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if i < 4 and sn < 0.55 and abs(c) < 0.8: return M["white" if (i + j) % 3 else "white2"]
        if (i, j) in SPOT: return M["grey_d"]
        return grey(i, j, 5 < j < 14)
    pk.ybody(q, BT, mat, n=20, ex=0.74, front="white", back="grey")
    for s in (1, -1):                                                              # front flippers
        F, fd = part(f"Flipper{'L' if s > 0 else 'R'}", (s * 56, -60, 24), "Body")
        pk.lf(F, (s * 50, -56, 26), (s * 110, -74, 6), (0.2 * s, -0.1, 1), 40, 0, mats=("blue", "blue_l"), th=8, fold=3, wide=0.55, neck=0.8)
        for k in range(4):
            pk.line(fd, [(s * (80 + k * 6), -50 - k * 7, 16), (s * (98 + k * 3), -60 - k * 7, 10)], 2.0, 1.2, (0, 0, 1), "blue_d")
    T, td = part("TailFin", (0, 108, 20), "Body")                                 # tail fin, two lobes
    for s in (1, -1):
        pk.lf(T, (s * 4, 100, 22), (s * 62, 150, 8), (0, 0.1, 1), 40, 1, mats=("blue", "blue_l"), th=8, fold=3, wide=0.55, neck=0.6)
    for k, (y, h, r) in enumerate(((-84, 0.38, 0.13), (-58, 0.46, 0.15), (-32, 0.42, 0.14), (-6, 0.36, 0.12), (20, 0.3, 0.11), (44, 0.26, 0.1), (68, 0.2, 0.08), (88, 0.16, 0.07))):
        z = pk.lerp(BT, y)[1]
        pk.bp.gem(q, p3(0, y, z - 6), V((0, 0.35, 1)).normalized(), r, h, GEM(), sides=4, turn=0.5, waist=0.35)
        if k < 6:
            for s in (1, -1):
                p, n = pk.ysurf(BT, y + 8, 90 - s * 28, -4, 0.74)
                pk.bp.gem(q, p3(*p), V((n[0], 0.3, n[2])).normalized(), r * 0.55, h * 0.5, GEM(), sides=4, turn=0.5, waist=0.35)

EYE_X, EYE_Z = 28, 152
HT = ((96, -118, -60, 40), (112, -132, -56, 50), (130, -138, -58, 54), (148, -132, -62, 50), (164, -116, -70, 40), (178, -96, -78, 24))
def _head():
    q, d = part("Head", (0, -96, 140), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if z < 140 and sn < -0.3: return M["white" if (i + j) % 3 else "white2"]
        if (i + 3, j) in SPOT: return M["grey_d"]
        return grey(i, j, z > 160)
    pk.zbody(q, HT, mat, ex=0.62, seed=8, top="grey")
    pk.pillow(q, (0, -140, 118), (24, 4, 14), lambda j: M["mouth"], ch=0.36)                                                    # open mouth
    pk.pillow(q, (0, -142, 110), (14, 3, 5), M["tongue"], ch=0.4)
    for x in (-16, -6, 6, 16):
        pk.bp.chunk(q, p3(x, -143.6, 132), p3(x, -144, 124), V((0, -1, 0)), 0.04, 0.025, 0.02, 0.012, M["tooth"], 0.3)       # upper teeth
    for x in (-12, 12):
        pk.bp.chunk(q, p3(x, -143.6, 104), p3(x, -144, 111), V((0, -1, 0)), 0.035, 0.025, 0.018, 0.012, M["tooth"], 0.3)      # lower teeth
    pk.pillow(q, (0, -138, 140), (20, 9, 8), lambda j: M["white" if j % 2 else "white2"], ch=0.38)                              # upper muzzle
    pk.pillow(q, (0, -147, 146), (7, 3, 5), M["nose"], ch=0.45)
    for s in (1, -1):
        for k, dz in enumerate((-3, 3)):                                           # whiskers
            pk.bp.bar(q, p3(s * 18, -144, 138 + dz), p3(s * (58 - k * 6), -134, 136 + dz * 2.5), V((0, -1, 0)), 0.018, 0.018, M["whisk"])
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.4, -1, 0.05), 10, 8, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 10, 13, -0.045), V((s * 0.4, -1, 0.3)), 0.08, 0.08, M["dark"])              # stern brow

STEPS = [("body", _body), ("head", _head)]
pk.main("Seehund", "schnee", 3, COL, FUR, STEPS, HERE)
