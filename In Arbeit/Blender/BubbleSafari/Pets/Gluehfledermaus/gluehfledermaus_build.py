"""Gluehfledermaus - Bubble-Safari-Pet (Kristall), Blockfiguren-Bauweise, nach ansichten-kristall.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python gluehfledermaus_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): dark purple bat hovering, faces -Y. small body z 40..110 (y -50..20), big head z 88..166 (snout y -124, fangs),
#   glowing pink eyes x +-20 z 124 + stern brows; tall ears x +-36 z 136..186 pink inside with cyan tips; wings spread to x +-158:
#   arm to the wrist (x +-96, z 158, cyan crystal), 3 finger bones to tips (150,150) (158,76) (104,44) each with a cyan crystal,
#   violet/cyan/pink membrane panels in between, swept slightly back (y +40); 2 small feet dangling, purple crystal tail tip at z 0..36;
#   small cyan crystals down the spine.
COL = dict(fur="#6450B8", fur_l="#9484EC", fur_d="#3A2878", edge="#B8A8E8", bone="#4A3690", bone_l="#6250B0",
           mem="#7A30F0", mem_l="#B890F4", mem_d="#6A34C0", mcy="#3ED8F0", mvi="#6A6AF0", mpk="#C85AE8", pink="#E05FF4", pink2="#E06AE0", pink_l="#E8B4F8",
           glow="#FF3ED8", dark="#2A2060", tooth="#FFFFFF", nose="#2A2046",
           cy="#5EE6F2", cy_l="#B0F8FF", cy_d="#22A8D0", pu="#B04AE8", pu_l="#E08AF8", pu_d="#7A2AB8")
FUR = ("fur", "fur_l", "fur_d")
fur = pk.mix("fur", "fur_l", "fur_d")
CY = lambda: [M["cy_l"], M["cy"], M["cy_d"]]; PU = lambda: [M["pu_l"], M["pu"], M["pu_d"]]
TILT = 0.7                                                                         # body leans back-down behind the head (flying pose, sheet SIDE)
BT = tuple((z, yf + (108 - z) * TILT, yb + (108 - z) * TILT, r) for z, yf, yb, r in ((30, -24, 6, 14), (44, -36, 14, 24), (62, -44, 20, 32), (84, -48, 20, 32), (108, -50, 14, 28)))

def _body():
    q, d = part("Body", (0, -16, 80))
    pk.zbody(q, BT, lambda i, j: fur(i, j, 4 < j < 13), ex=0.7, seed=4, top="fur", bottom="fur")
    for s in (1, -1):                                                              # dangling feet
        L, ld = part(f"Foot{'L' if s > 0 else 'R'}", (s * 16, 26, 40), "Body")
        pk.limb(L, [(s * 16, 20, 46, 8, 8), (s * 18, 28, 10, 7, 7)], lambda j: fur(2, j))
        for dx in (-5, 0, 5):
            pk.bp.chunk(ld, p3(s * 18 + dx, 26, 10), p3(s * 18 + dx * 1.3, 24, -2), V((0, -1, 0)), 0.04, 0.04, 0.025, 0.025, M["fur_d"], 0.3)
    pk.limb(q, [(0, 54, 34, 7, 7), (0, 66, 8, 5, 5)], lambda j: fur(1, j))                       # tail stub
    pk.bp.gem(q, p3(0, 66, 10), V((0, 0.3, -1)).normalized(), 0.12, 0.38, PU(), sides=4, turn=0.5, waist=0.35)
    for k, z in enumerate((102, 84, 66)):                                          # spine crystals
        y = pk.zsurf(BT, z, 90, -3, 0.7)[0][1]
        pk.bp.gem(q, p3(0, y, z), V((0, 1, 0.3)).normalized(), 0.07 - k * 0.01, 0.16 - k * 0.02, CY(), sides=4, turn=0.5, waist=0.35)

def wing(s):
    W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 26, -4, 108), "Body")
    S, WR = (s * 26, -14, 120), (s * 104, 22, 178)
    TIPS = [(s * 160, 56, 162), (s * 168, 90, 80), (s * 112, 70, 40), (s * 36, 12, 64)]
    nrm = V((0, -1, 0.05)).normalized(); th = 0.035
    def cellcol(t, u, k):
        h = (k * 7 + int(u * 10) * 3 + int(t * 10)) % 5
        if t < 0.42: return ("mem_d", "mem", "mem_d", "mem", "mem_l")[h]
        if t < 0.74: return ("mem", "mem_l", "mvi", "mem_l", "mpk")[h]
        return ("mcy", "mvi", "mcy", "mcy", "mem_l")[h]
    def panel(apex, a, b, k0, sag=0.18, NR=5, NC=4):
        """Membrane panel between two bones: grid of thin tilted cells, purple at the wrist -> cyan at the scalloped edge."""
        A, B, C = V(apex), V(a), V(b)
        edge = lambda u: B.lerp(C, u).lerp(A, math.sin(math.pi * u) * sag)
        P = lambda t, u: (A + (edge(u) - A) * t) / 100
        for i in range(NR):
            for j in range(NC):
                t0, t1, u0, u1 = i / NR, (i + 1) / NR, j / NC, (j + 1) / NC
                c4 = [P(t0, u0), P(t0, u1), P(t1, u1), P(t1, u0)]
                off = nrm * ((i + j) % 2) * 0.008
                pk.bp.hexa(W, [p - nrm * th / 2 + off for p in c4], [p + nrm * th / 2 + off for p in c4], M[cellcol((t0 + t1) / 2, (u0 + u1) / 2, k0 + i * NC + j)])
    for k, (a, b) in enumerate(zip(TIPS, TIPS[1:])):
        panel(WR, a, b, k * 31, sag=0.08 if k < 2 else 0.05)
    panel(WR, TIPS[-1], S, 99, sag=0.08, NR=4, NC=3)                              # inner panel down to the shoulder
    pk.limb(W, [S + (10, 10), WR + (8, 8)], lambda j: M["bone" if j % 2 else "bone_l"], up=(0, -1, 0))          # arm
    for a in TIPS[:3]:                                                            # finger bones + tip crystals
        pk.limb(W, [WR + (6, 6), a + (4, 4)], lambda j: M["bone" if j % 2 else "bone_l"], up=(0, -1, 0))
        dv = (V(a) - V(WR)).normalized()
        pk.bp.gem(W, p3(*a), dv, 0.1, 0.28, CY(), sides=4, turn=0.5, waist=0.35)
    pk.bp.gem(W, p3(*WR), V((s * 0.4, 0.1, 1)).normalized(), 0.12, 0.26, CY(), sides=4, turn=0.5, waist=0.35)

def _wings():
    for s in (1, -1): wing(s)

EYE_X, EYE_Z = 20, 124
HT = ((90, -112, -52, 28), (102, -120, -46, 36), (118, -122, -42, 40), (134, -114, -42, 40), (148, -104, -46, 34), (160, -94, -54, 24))
def _head():
    q, d = part("Head", (0, -80, 120), "Body")
    pk.zbody(q, HT, lambda i, j: fur(i, j, i >= 4), ex=0.64, seed=7, top="fur")
    pk.pillow(q, (0, -124, 102), (15, 6, 10), lambda j: M["fur_l" if j % 2 else "fur"], ch=0.36)          # snout
    pk.pillow(q, (0, -131, 106), (6, 2.5, 3.5), M["nose"], ch=0.45)
    pk.line(d, [(-10, -130.5, 96), (-4, -132, 94), (4, -132, 94), (10, -130.5, 96)], 1.8, 1.4)
    for s in (1, -1):
        pk.bp.chunk(q, p3(s * 6, -131, 96), p3(s * 6, -132, 88), V((0, -1, 0)), 0.045, 0.03, 0.015, 0.012, M["tooth"], 0.3)   # fangs
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.64) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.4, -1, 0.05), 10, 8, ("rim", "glow", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 10, 13, -0.045), V((s * 0.4, -1, 0.3)), 0.07, 0.07, M["dark"])              # stern brow
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 30, -70, 150), "Head")
        n = (s * 0.6, -1, 0.15)
        pk.ohr(e, (s * 34, -66, 134), (s * 42, -64, 198), n, 52, 12, ("fur", "fur_l"), ("pink2", "pink", "pink_l"), rows=10, seed=5 + s)   # stepped pink gradient
        pk.bp.gem(e, p3(s * 43, -64, 198), V((s * 0.3, 0.1, 1)).normalized(), 0.08, 0.2, CY(), sides=4, turn=0.5, waist=0.35)
    for k, (y, z) in enumerate(((-64, 166), (-50, 156))):                          # crystals on the crown
        pk.bp.gem(q, p3(0, y, z), V((0, 0.4, 1)).normalized(), 0.07, 0.18, CY(), sides=4, turn=0.5, waist=0.35)

STEPS = [("body", _body), ("wings", _wings), ("head", _head)]
pk.main("Gluehfledermaus", "kristall", 1, COL, FUR, STEPS, HERE, passform=True, side_az=50, moves={"Head": (0, 0, -14)}, glow={"pink": 0.45, "pink2": 0.35, "pink_l": 0.2, "mvi": 0.4, "cy": 1.2, "cy_l": 1.0, "cy_d": 0.8, "pu": 1.0, "pu_l": 0.9, "pu_d": 0.7, "glow": 2.5, "mcy": 0.8, "mpk": 0.8},
        shots=[((120, -10, 115), 0, 5, 270), ((0, -80, 135), 0, 3, 170)])     # A: linker Fluegel von vorne, B: Gesicht von vorne
