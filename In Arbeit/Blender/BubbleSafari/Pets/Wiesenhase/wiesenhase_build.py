"""Wiesenhase - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise, nach ansichten-wiese.webp Zeile 1 + details-wiese.webp Zeile 1.
KEINE Plattform. Headless: blender -b --factory-startup --python wiesenhase_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px, 100 px = 1 BU, faces -Y): sitting rabbit. body x +-41 y -40..80 z 0..86, haunches to x +-53, cream bib x +-22;
#   front paws x +-(11..41) y -42..-12 (3 toes), long hind feet y -6..70; head x +-50 (cheek fur +-60 at z 86..104) y -58..38 z 70..154,
#   cream lower face + muzzle (nose tip y -68, dark brown nose, "w" smile); eyes 21 x 30 at x +-27 z 110 (2 highlights, soft brows = CUTE);
#   ears base (+-20, -4, 142) tip (+-36, 22, 222) 50 wide, pink inside; thin garland around the ear base: big white flower top-front,
#   pink flower at each head side; neck garland front z 58 back z 76 (2 white front, 2 pink front-side, white sides + back);
#   round white puff tail centre (0, 86, 63) r 26 x 30; one small pink flower on its LEFT haunch.
COL = dict(brown="#E99A57", brown_l="#F2AE6C", brown_d="#D2843F", edge="#FAC690", cream="#F8DCC7", cream2="#EFCDB4",
           dark="#7A4224", nose="#5A2618", nose_l="#8C4A36", pink="#FF9EB9", pink2="#EE86A6", tail="#FFFFFF", tail2="#FBEDE8")
FUR = ("brown", "brown_l", "brown_d", "cream", "cream2", "tail", "tail2")
fur = pk.mix("brown", "brown_l", "brown_d")
cream = lambda i, j: M["cream" if (i + j) % 3 else "cream2"]
BT = ((0, -42, 70, 40), (12, -50, 76, 46), (30, -52, 76, 50), (48, -48, 68, 46), (62, -40, 56, 38), (76, -28, 40, 30), (88, -22, 30, 24))

def _body():
    q, d = part("Body", (0, 12, 44))
    def mat(i, j):
        a = pk.ang(j, 20); c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if sn < -0.45 and abs(c) < 0.6 and i < 6: return cream(i, j)                      # cream bib
        return fur(i, j, i >= 4 or sn > 0.6)
    pk.zbody(q, BT, mat, n=20, ex=0.7, seed=3, top="brown", bottom="brown_d")
    for s in (1, -1):
        L, ld = part(f"LegB{'L' if s > 0 else 'R'}", (s * 40, 34, 30), "Body")
        pk.zbody(L, ((4, 6, 72, 12, s * 38), (16, -2, 80, 17, s * 40), (34, -2, 78, 18, s * 40), (50, 8, 70, 15, s * 38), (62, 22, 56, 9, s * 35)),
                 lambda i, j: fur(i, j, i >= 3), n=16, ex=0.7, seed=4 + s, top="brown_l")                          # round haunch
        pk.pillow(L, (s * 41, 24, 7), (12, 36, 7), lambda j: M["brown_l" if j in (4, 5) else "brown"], (0, -1, 0), ch=0.3)   # long hind foot
        pk.toes(ld, s * 41, -12.6, 1, 11, (-4, 4))
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 24, -30, 40), "Body")
        pk.limb(L, [(s * 22, -36, 56, 11, 12), (s * 24, -42, 30, 10, 11), (s * 25, -43, 14, 10, 11)], lambda j: fur(2, j, j in (3, 4)))
        pk.pillow(L, (s * 25, -46, 7), (13, 13, 7), lambda j: M["brown_l" if j in (4, 5) else "brown"], ch=0.3)              # paw
        pk.toes(ld, s * 25, -59.6, 1, 11, (-4.5, 0, 4.5))
    pk.flower(q, (49, 32, 40), (1, 0.1, 0.25), 8, "fpink", 0.6)                    # small pink flower on its LEFT haunch
    pk.garland(q, BT, lambda a: 67 + 9 * math.sin(math.radians(a)), step=15, e=2, ex=0.7, w=11, L=15, seed=11,
               flowers=((255, "petal", 9), (285, "petal", 9), (228, "fpink", 9), (312, "fpink", 9), (180, "petal", 8), (0, "petal", 8), (125, "petal", 8), (55, "petal", 8)))

TL = ((32, 72, 90, 10), (40, 64, 100, 20), (52, 60, 104, 24), (68, 60, 104, 24), (80, 64, 100, 19), (88, 72, 94, 10))
def _tail():
    """Round puff tail made of stepped white cubes (details-wiese DETAIL B), centre (0, 82, 60)."""
    q, d = part("Tail", (0, 82, 60), "Body")
    pk.zbody(q, TL, lambda i, j: M["tail" if (i * 3 + j) % 5 else "tail2"], n=14, ex=0.86, seed=6, top="tail", bottom="tail2")
    rnd = random.Random(5); g = 13
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            for iz in range(-2, 3):
                x, y, z = ix * g, iy * g, iz * g * 1.1; r = (x / 28) ** 2 + (y / 26) ** 2 + (z / 32) ** 2
                if 0.55 < r <= 1.08 and y > -20:
                    c = (x + rnd.uniform(-2, 2), 82 + y + rnd.uniform(-2, 2), 60 + z); n = V((x, y, z)).normalized()
                    pk.pillow(q, c, (g * 0.56, g * 0.56, g * 0.56), M["tail" if rnd.random() < 0.7 else "tail2"], tuple(n), (0, 0, 1) if abs(n.z) < 0.9 else (0, 1, 0), 0.25, 0.92)

EYE_X, EYE_Z = 27, 110
HT = ((70, -48, 28, 38), (80, -56, 34, 50), (92, -58, 36, 58), (106, -58, 38, 58), (120, -56, 38, 52), (134, -52, 32, 47), (146, -46, 28, 40), (158, -36, 20, 30), (166, -24, 10, 18))
def _head():
    q, d = part("Head", (0, -10, 112), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = HT[i][0]; c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        if z < 100 and sn < -0.35 and abs(c) < 0.8: return cream(i, j)                    # cream lower face
        return fur(i, j, z > 130)
    pk.zbody(q, HT, mat, n=20, ex=0.64, seed=8, top="brown_l")
    pk.pillow(q, (0, -58, 88), (24, 8, 14), lambda j: cream(1, j), ch=0.36)                    # muzzle
    for s in (1, -1): pk.pillow(q, (s * 9, -64, 85), (9.5, 4, 7.5), lambda j: cream(0, j), ch=0.4)   # lip puffs
    pk.pillow(q, (0, -60, 74), (9, 5, 5), M["cream2"], ch=0.4)                                 # chin
    pk.pillow(q, (0, -68, 96), (6.5, 3.5, 4.5), lambda j: M["nose_l" if j in (4, 5) else "nose"], ch=0.45)   # nose
    pk.line(d, [(0, -69.5, 92), (0, -69, 88)], 1.8, 1.4, key="nose")
    for s in (1, -1):
        pk.line(d, [(0, -69, 88), (s * 4, -68.6, 85.5), (s * 8, -68, 87.5)], 1.8, 1.4, key="nose")      # "w" smile
        y0 = min(pk.zfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.64) for dx in (-10, 10) for dz in (-14, 14))
        E = pk.eye(q, (s * EYE_X, y0 - 0.5, EYE_Z), (s * 0.25, -1, 0.05), 10.5, 15, ("rim", "eye", "iris", "shine"))
        pk.brow(q, E, 15, "dark", 8, 2.5, 4)                                               # soft brow (cute)
        fp = [((s * (50 + k * 3), -30 + k * 4, 100 - k * 7), (s, -0.4, -0.1), (s * 0.4, 0.2, -1)) for k in range(3)]
        pk.fur(q, fp, ("brown", "brown_l"), L=(14, 17), w=(11, 13), seed=3 + s, th=5.0)        # cheek fur shingles
    # garland around the ear base: hugs the head, NOT a hat ring
    zf = lambda a: 130 + 32 * max(0.0, -math.sin(math.radians(a))) + 8 * max(0.0, math.sin(math.radians(a)))   # front high, sides low
    pk.garland(q, HT, zf, step=20, e=1, ex=0.64, w=8.5, L=11.5, seed=13, out=0.7, a0=170, a1=380, flowers=((8, "fpink", 10), (172, "fpink", 10)))
    pk.flower(q, (0, -28, 168), (0, -0.6, 1), 15, "petal", 0.2)                                # big white flower on top-front

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 20, -8, 150), "Head")
        A, B = p3(s * 21, -12, 146), p3(s * 44, 6, 228); n = V((s * 0.7, -0.7, 0.1)); u = B - A
        n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n); W, T = 0.3, 0.1
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        R = [(0.0, 0.7), (0.22, 0.96), (0.5, 1.0), (0.74, 0.88), (0.9, 0.6), (1.0, 0.22)]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in R], lambda j: M["brown_l" if j in (3, 4) else "brown"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.1, 0.4), (0.3, 0.66), (0.6, 0.66), (0.82, 0.46), (0.92, 0.2))],
                   lambda j: M["pink" if j in (3, 4) else "pink2"])

STEPS = [("body", _body), ("tail", _tail), ("head", _head), ("ears", _ears)]
pk.main("Wiesenhase", "wiese", 0, COL, FUR, STEPS, HERE)
