"""Seehund - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python seehund_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): grey spotted seal lying on its belly, front raised, faces -Y. body y -112..112 sloping from z 160 (neck) to z 30 (tail),
#   +-66, white chest; head z 96..180 (y -146..-56) with OPEN mouth (pink tongue, small white teeth), black nose, whiskers, yellow eyes +
#   stern brows; 2 wide blue front flippers to x +-108 and a blue tail fin fanning out to +-118 at y 110..150; ice crystals along the back.
COL = dict(grey="#B8BCD8", grey_l="#CFD0E2", grey_d="#5A66A0", edge="#E4E8F4", white="#F4F1EE", white2="#E8E4E0", blue="#4E74B8", blue_l="#6A8ED0",
           blue_d="#3A5A98", mouth="#3A1820", tongue="#F07A96", tooth="#FFFFFF", nose="#1E2230", ice="#5A9AF0", ice_l="#A0CCF8", ice_d="#3A70D8",
           yel="#FFC81E", dark="#2E3248", whisk="#E8ECF4")
FUR = ("grey", "grey_l", "grey_d", "white", "white2")
grey = pk.mix("grey", "grey_l", "grey"); GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]
BT = ((-112, 80, 152, 34), (-92, 44, 160, 50), (-62, 16, 150, 62), (-22, 8, 130, 66), (18, 8, 110, 62), (56, 8, 84, 50), (86, 10, 58, 32), (108, 12, 38, 16))
rnd0 = random.Random(11); SPOT = set()
for _ in range(46):                                                               # dark blotches of 2-3 cells
    i, j = rnd0.randrange(9), rnd0.randrange(20); SPOT |= {(i, j), (i, (j + 1) % 20)} | ({(i + 1, j)} if rnd0.random() < 0.7 else set()) | ({(i + 1, (j + 1) % 20)} if rnd0.random() < 0.4 else set())

def _body():
    q, d = part("Body", (0, 0, 70))
    def mat(i, j):
        a = pk.ang(j, 20); sn, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        if i < 4 and sn < 0.55 and abs(c) < 0.8: return M["white" if (i + j) % 3 else "white2"]
        if (i, j) in SPOT: return M["grey_d"]
        return grey(i, j, 5 < j < 14)
    pk.ybody(q, BT, mat, n=20, ex=0.74, front="white", back="grey")
    for s in (1, -1): pk.pillow(q, (s * 74, 0, 24), (28, 64, 32), lambda j: M["grey_d"] if j % 5 == 1 else grey(2, j, j % 3 == 0), ch=0.62, taper=0.62)   # wide lower flanks (flared base)
    for s in (1, -1):                                                              # front flippers
        F, fd = part(f"Flipper{'L' if s > 0 else 'R'}", (s * 56, -60, 24), "Body")
        pk.lf(F, (s * 50, -56, 26), (s * 110, -78, 6), (0.2 * s, -0.1, 1), 44, 0, mats=("blue", "blue_l"), th=13, fold=3, wide=0.55, neck=0.8)
        for k, (x, y) in enumerate(((106, -92), (116, -78), (112, -62))):          # ice tips on the flipper edge
            pk.bp.gem(F, p3(s * x, y, 8), V((s * 0.8, (y + 78) * 0.03 - 0.3, 0.3)).normalized(), 0.06, 0.2, GEM(), sides=4, turn=0.5, waist=0.35)
        for k in range(4):
            pk.line(fd, [(s * (80 + k * 6), -50 - k * 7, 16), (s * (98 + k * 3), -60 - k * 7, 10)], 2.0, 1.2, (0, 0, 1), "blue_d")
    T, td = part("TailFin", (0, 108, 20), "Body")                                 # tail fin, two lobes
    for s in (1, -1):
        pk.lf(T, (s * 4, 100, 22), (s * 62, 150, 8), (0, 0.1, 1), 42, 1, mats=("blue", "blue_l"), th=12, fold=3, wide=0.55, neck=0.6)
        pk.bp.gem(T, p3(s * 64, 154, 10), V((s * 0.6, 0.8, 0.2)).normalized(), 0.06, 0.2, GEM(), sides=4, turn=0.5, waist=0.35)
    for k, (y, h, r) in enumerate(((-84, 0.38, 0.13), (-58, 0.46, 0.15), (-32, 0.42, 0.14), (-6, 0.36, 0.12), (20, 0.3, 0.11), (44, 0.26, 0.1), (68, 0.2, 0.08), (88, 0.16, 0.07))):
        z = pk.lerp(BT, y)[1]
        pk.bp.gem(q, p3(0, y, z - 6), V((0, 0.35, 1)).normalized(), r * 1.35, h * 1.4, GEM(), sides=4, turn=0.5, waist=0.35)
        if False:                                                             # no ice squares on the back: ice only as the crest
            for s in (1, -1):
                p, n = pk.ysurf(BT, y + 8, 90 - s * 28, -4, 0.74)
                pk.bp.gem(q, p3(*p), V((n[0], 0.3, n[2])).normalized(), r * 0.8, h * 0.75, GEM(), sides=4, turn=0.5, waist=0.35)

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
    pk.pillow(q, (0, -134, 118), (24, 6, 15), lambda j: M["mouth"], ch=0.34)                                                    # wide open mouth
    pk.pillow(q, (0, -137, 108), (16, 3, 5), lambda j: M["tongue"], ch=0.4)                                                    # pink tongue
    pk.pillow(q, (0, -130, 100), (24, 7, 6), lambda j: M["white" if j % 2 else "white2"], ch=0.36)                              # white lower jaw
    for x, L in ((-15, 14), (-6, 6), (6, 6), (15, 14)):                             # 2 long upper fangs + small teeth
        pk.bp.chunk(q, p3(x, -139.5, 132), p3(x, -140, 132 - L), V((0, -1, 0)), 0.055 if L > 8 else 0.04, 0.03, 0.02, 0.012, M["tooth"], 0.3)
    for x in (-13, 13):
        pk.bp.chunk(q, p3(x, -137.5, 104), p3(x, -138, 111), V((0, -1, 0)), 0.04, 0.03, 0.018, 0.012, M["tooth"], 0.3)      # lower fangs
    pk.pillow(q, (0, -138, 140), (26, 10, 9), lambda j: M["white" if j % 2 else "white2"], ch=0.36)                             # upper muzzle / cheek pads
    pk.pillow(q, (0, -148, 148), (11, 4, 7), M["nose"], ch=0.35)
    for s in (1, -1):
        for k, dz in enumerate((-4, 0, 4)):                                           # whiskers
            pk.bp.bar(q, p3(s * 22, -146, 140 + dz), p3(s * (74 - k * 6), -138, 138 + dz * 3), V((0, -1, 0)), 0.022, 0.022, M["whisk"])
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.62) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.4, -1, 0.05), 11, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 11, 6, -0.01), E(s * 11, 15, -0.01), V((s * 0.4, -1, 0.3)), 0.08, 0.08, M["dark"])              # stern brow

STEPS = [("body", _body), ("head", _head)]
pk.main("Seehund", "schnee", 3, COL, FUR, STEPS, HERE, passform=True, side_az=70, moves={"Head": (-10, 0, 0)},  light=1.2, glow={"ice": 0.7, "ice_l": 0.6, "ice_d": 0.5},
        shots=[((0, -130, 132), 0, 3, 130), ((0, 10, 80), 0, 89.9, 320)])     # A: offenes Maul von vorne, B: ganz von oben
