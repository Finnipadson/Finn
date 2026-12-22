"""Polarfuchs - Bubble-Safari-Pet (Schnee), Blockfiguren-Bauweise, nach ansichten-schnee.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python polarfuchs_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): fluffy white arctic fox with pale blue shading on 4 legs, faces -Y. legs z 0..56 with dark blue paws, body y -96..62 z 40..132
#   +-58 with fluff blocks and a ruff; head y -143..-34 z 92..196 (pointed snout, black nose z 104), blue eyes x +-26 z 146 + stern brows,
#   ears to z 212 with blue tips; ice crystals along the back (5) and on the bushy tail (y 60..146, z 50..150); tail has a pale blue tip.
COL = dict(white="#FFFFFF", white2="#F2F6FC", frost="#C5CCEA", frost_d="#8C9DD4", edge="#FFFFFF", paw="#3E67C5", paw_l="#5A80D8", ice="#61B6F0",
           ice_l="#8FE5FA", ice_d="#3E67C5", eye="#0E1A2E", iris="#2EC4E8", nose="#141A2A", dark="#2E4A8A", inner="#3E67C5")
FUR = ("white", "white2", "frost")
fur = lambda i, j, lit=False: M[("white", "white2", "white", "frost")[(i * 3 + j) % 4]] if not lit else M["white"]
GEM = lambda: [M["ice_l"], M["ice"], M["ice_d"]]
BT = ((-96, 46, 124, 32), (-80, 34, 134, 50), (-50, 30, 138, 60), (-12, 32, 134, 60), (24, 34, 130, 58), (50, 40, 124, 50), (64, 52, 112, 32))
EX = 0.74

def blades(q, T, kind, rows, angs, flow, keyf, L=20, w=15, e=-1, ex=EX, seed=1, skip=None):
    """Pointed fur blades (Hirsch style, NOT cube puffs); keyf(p, n) -> colour keys."""
    rnd = random.Random(seed); k = 0
    for i, r in enumerate(rows):
        for a in angs:
            aa = a + rnd.uniform(-6, 6) + (8 if i % 2 else 0)
            p, n = (pk.ysurf if kind == "y" else pk.zsurf)(T, r, aa, e, ex)
            if skip and skip(p, n): continue
            k += 1; pk.fur(q, [(p, n, flow(p, n))], keyf(p, n), L=(L, L * 1.2), w=(w, w * 1.1), seed=seed * 100 + k, th=4.5)

def _body():
    q, d = part("Body", (0, -14, 84))
    pk.ybody(q, BT, lambda i, j: fur(i, j, 4 < j < 13), n=18, ex=EX, front="white", back="white")
    low = lambda p, n: ("frost", "frost_d") if n[2] < -0.45 else ("white", "frost") if n[2] < 0.0 else ("white", "white2")
    blades(q, BT, "y", range(-88, 64, 12), range(-30, 215, 20), lambda p, n: (0, 0.85, -0.5), low, 22, 16, seed=3)
    for k in range(11):                                                           # big chest ruff, pointing down
        x = -30 + k * 6
        pk.fur(q, [((x, -104 + abs(x) * 0.3, 112 - (k % 3) * 12), (x * 0.012, -1, -0.2), (x * 0.01, -0.2, -1))], ("white", "white2"), L=(24, 28), w=(14, 16), seed=50 + k, th=5)
    for s in (1, -1):
        for y, x, back in ((-74, 30, False), (52, 34, True)):
            L, ld = part(f"Leg{'B' if back else 'F'}{'L' if s > 0 else 'R'}", (s * x, y, 64), "Body")
            if back: pk.pillow(L, (s * 38, 46, 76), (18, 28, 28), lambda j: M["white2" if j % 2 else "frost"], (0, 1, 0))
            pk.limb(L, [(s * x, y, 66, 14, 15), (s * x, y - 2, 30, 13, 14)], lambda j: M["white" if j % 3 else "frost"])
            pk.limb(L, [(s * x, y - 2, 32, 13.5, 14.5), (s * x, y - 3, 12, 13, 14)], lambda j: M["frost_d" if j % 2 else "frost"])
            pk.pillow(L, (s * x, y - 8, 7), (15, 17, 7), lambda j: M["paw_l" if j in (4, 5) else "paw"], ch=0.3); pk.toes(ld, s * x, y - 25.6, 1, 10, (-5, 0, 5))
            for k in range(3):                                                    # fur on the upper leg
                pk.fur(L, [((s * (x + 12), y - 6 + k * 6, 60 - k * 6), (s, -0.2, 0), (0, 0.3, -1))], ("white", "frost"), L=(16, 18), w=(11, 12), seed=70 + k + (s > 0) * 5, th=4)
    for k, (y, h, r) in enumerate(((-64, 0.6, 0.16), (-40, 0.7, 0.18), (-16, 0.58, 0.15), (8, 0.4, 0.12), (30, 0.28, 0.1))):   # back crystal clusters
        z = pk.lerp(BT, y)[1]
        for dx, f in ((0, 1.0), (-15, 0.62), (15, 0.62)):
            pk.bp.gem(q, p3(dx, y, z - 4), V((dx * 0.03, 0.25, 1)).normalized(), r * f * 1.15, h * f * 1.35, GEM(), sides=4, turn=0.5, waist=0.35)

def _tail():
    """Bushy plume rising backwards: white on top, blue underneath + pale blue tip, crystals on top (details-schnee row 3 DETAIL B)."""
    q, d = part("Tail", (0, 64, 90), "Body")
    C = [(0, 56, 96, 16, 16), (0, 80, 100, 30, 30), (0, 104, 104, 40, 40), (0, 124, 108, 38, 38), (0, 138, 114, 28, 28), (0, 146, 118, 12, 12)]
    pk.tube(q, C, lambda i, j: M["frost" if i >= 7 or j in range(9, 15) else ("white", "white2")[(i + j) % 2]], n=16, ex=0.7, seed=5, cap1="frost")
    rnd = random.Random(6); k = 0
    for t in [x * 0.33 for x in range(1, 15)]:
        for a in range(0, 360, 40):
            aa = a + rnd.uniform(-8, 8) + (20 if int(t * 3) % 2 else 0)
            p, n = pk.tube_surf(C, t, aa, -1, 0.7); k += 1
            keys = ("paw_l", "frost_d") if t > 3.9 else ("frost", "frost_d") if t > 3.2 else ("frost_d", "frost") if math.sin(math.radians(aa)) < -0.3 else ("white", "white2")
            c0, c1 = V(C[min(int(t), 4)][:3]), V(C[min(int(t), 4) + 1][:3])
            pk.fur(q, [(p, n, tuple((c1 - c0).normalized()))], keys, L=(20, 24), w=(14, 16), seed=200 + k, th=4.5)
    for t, a, h, r in ((1.2, 90, 0.4, 0.12), (2.0, 80, 0.36, 0.11), (2.8, 95, 0.32, 0.1)):
        p, n = pk.tube_surf(C, t, a, 2, 0.7); pk.bp.gem(q, p3(*p), V(n).normalized(), r, h, GEM(), sides=4, turn=0.5, waist=0.35)

EYE_X, EYE_Z = 24, 160
HT = ((-148, 106, 122, 8), (-138, 100, 136, 16), (-120, 100, 156, 30), (-100, 104, 178, 44), (-80, 108, 194, 52), (-58, 114, 196, 50), (-40, 122, 188, 38))
def _head():
    q, d = part("Head", (0, -70, 140), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i >= 3 and sn > 0.5 and abs(c) < 0.4: return M["frost"]                 # pale blue stripe over the forehead
        return M["white" if (i + j) % 3 else "white2"]
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="white", back="white")
    blades(q, HT, "y", range(-110, -40, 12), range(40, 145, 20), lambda p, n: (0, 1, -0.2), lambda p, n: ("white", "white2"), 18, 13, ex=0.66, seed=8)   # head fur
    pk.pillow(q, (0, -149, 118), (6, 3.5, 4.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -148, 111), (s * 6, -143, 108), (s * 14, -134, 107), (s * 24, -120, 111)], 1.6, 1.2)
        for k in range(7):                                                        # big cheek ruff: fur blades pointing out + down
            pk.fur(q, [((s * (40 + (k % 3) * 6), -100 + k * 7, 150 - k * 7), (s, -0.5, -0.1), (s, 0.1, -0.6))], ("white", "white2"), L=(24, 28), w=(15, 17), seed=90 + k + (s > 0) * 10, th=5)
        y0 = min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.66) for dx in (-9, 9) for dz in (-7, 7))
        E = pk.eye(q, (s * EYE_X, y0 - 0.6, EYE_Z), (s * 0.35, -1, 0.05), 11, 8.5, ("rim", "iris", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.35, -1, 0.05), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 11, 6, -0.01), E(s * 11, 14, -0.01), V((s * 0.35, -1, 0.3)), 0.08, 0.075, M["frost_d"])            # stern brow, light ice-blue like the concept
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 34, -74, 194), "Head")
        A, B = p3(s * 30, -86, 186), p3(s * 50, -84, 230); n = V((s * 0.35, -1, 0.1)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.25, 0.1
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(e, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.0, 1.0), (0.3, 0.9), (0.6, 0.62))], lambda j: M["white" if j in (3, 4) else "white2"])
        pk.bp.loft(e, [sec(k, W * f, -T / 2, T / 2) for k, f in ((0.6, 0.62), (0.82, 0.36), (1.0, 0.06))], lambda j: M["frost_d" if j % 2 else "paw_l"])
        pk.bp.loft(e, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.02) for k, f in ((0.1, 0.62), (0.35, 0.56), (0.62, 0.34), (0.78, 0.14))], lambda j: M["inner" if j in (3, 4) else "paw"])
    pk.bp.gem(q, p3(0, -76, 200), V((0, 0.2, 1)).normalized(), 0.09, 0.3, GEM(), sides=4, turn=0.5, waist=0.35)                  # small crystal on the head

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Polarfuchs", "schnee", 2, COL, FUR, STEPS, HERE, passform=True, side_az=70, light=1.15, glow={"ice": 0.8, "ice_l": 0.6, "ice_d": 0.5, "iris": 0.8},
        shots=[((0, 10, 150), 180, 25, 210), ((0, 110, 95), 90, 5, 210)])     # A: Rueckenkristalle von hinten, B: Schwanz von der Seite
