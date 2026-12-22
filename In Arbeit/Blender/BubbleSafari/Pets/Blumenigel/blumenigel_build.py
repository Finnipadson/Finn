"""Blumenigel - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise, nach ansichten-wiese.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python blumenigel_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): round hedgehog on 4 short feet, faces -Y. Width +-92, height 176, length nose y -111 .. back +115.
#   cream belly + face (x +-55, z 16..110), pointed snout with dark nose (tip y -111, z 56), round ears with pink inside,
#   big dome of thick brown quills pointing out + back, ~16 pink / lila flowers with leaves on the quills, brown feet with toes.
COL = dict(cream="#FFE6C8", cream_l="#FFF2DE", cream_d="#F8DCB8", leaf="#8EAA22", leaf2="#6E9A1E", leafl="#B0C030", spine="#A9552F", spine_l="#BE6A3C", spine_d="#7E3E22", tip="#E4A472", tip2="#D48C5A", edge="#FFF6E6",
           nose="#4A2A1A", pink="#F6A3B5", pink2="#E98AA0", blush="#F6B1B5", foot="#8B5A2B", foot_l="#A8703A", dark="#6A4220")
FUR = ("cream", "cream_l", "cream_d")
cream = pk.mix("cream", "cream_l", "cream_d"); spine = pk.mix("spine", "spine_l", "spine_d")
ST = ((-50, 26, 140, 60), (-36, 16, 162, 76), (-10, 12, 174, 82), (30, 12, 174, 84), (66, 16, 160, 78), (94, 28, 134, 62), (112, 48, 106, 36))

def _body():
    q, d = part("Body", (0, 20, 60))
    pk.ybody(q, ((-72, 18, 70, 32), (-56, 10, 92, 48), (-24, 8, 104, 58), (20, 8, 104, 60), (60, 12, 96, 54), (84, 20, 80, 40), (96, 34, 66, 22)),
             lambda i, j: cream(i, j, 4 < j < 13), n=18, front="cream", back="cream")
    for s in (1, -1):
        for y, x in ((-50, 34), (66, 40)):
            pk.limb(q, [(s * x, y + 2, 34, 13, 14), (s * x, y, 16, 12, 13)], lambda j: cream(2, j, j in (3, 4)))      # short cream leg
            pk.pillow(q, (s * x, y - 3, 7), (14, 16, 7.5), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
            pk.toes(d, s * x, y - 19.6, 1, 10, (-5, 0, 5))

def _quills():
    q, d = part("Quills", (0, 20, 100), "Body")
    pk.ybody(q, ST, lambda i, j: spine(i, j, 4 < j < 13), n=18, back="spine_d")
    rnd = random.Random(4); sp = []
    for y in range(-52, 116, 10):
        for a in range(-25, 210, 12):
            y1, a1 = y + rnd.uniform(-4, 4), a + rnd.uniform(-6, 6) + (7 if (y // 12) % 2 else 0)
            row = pk.lerp(ST, y1)
            if row[2] < 50: continue
            p, n = pk.ysurf(ST, y1, a1, -10); n = V((n[0], 0.45 + 0.3 * rnd.random(), n[2])).normalized(); b = V(p) + n * rnd.uniform(24, 32)
            k = ("spine", "spine_l", "spine_d", "spine")[rnd.randrange(4)]; w = rnd.uniform(15, 19)
            up = V((0, 0, 1)) if abs(n.z) < 0.8 else V((0, 1, 0)); L = rnd.uniform(0.75, 1.15); b = V(p) + (b - V(p)) * L      # different lengths
            m = V(p) + (b - V(p)) * 0.72
            pk.bp.chunk(q, p3(*p), p3(*m), up, w / 100, w * 0.8 / 100, w * 0.66 / 100, w * 0.55 / 100, M[k], 0.28)
            pk.bp.chunk(q, p3(*m), p3(*b), up, w * 0.66 / 100, w * 0.55 / 100, w * 0.45 / 100, w * 0.36 / 100, M["tip" if rnd.random() < 0.6 else "tip2"], 0.28)   # lighter tip
            sp.append((p, n))
    for r in (0.25, 0.6, 0.9):                                                  # quills on the back end (no smooth cap)
        for a in range(0, 360, int(60 / (r + 0.2))):
            row = pk.lerp(ST, 112); zc = (row[0] + row[1]) / 2; p = (math.cos(math.radians(a)) * row[2] * r, 108, zc + math.sin(math.radians(a)) * (row[1] - row[0]) / 2 * r)
            n = V((p[0] / 60, 1.0, (p[2] - zc) / 60)).normalized(); b = V(p) + n * rnd.uniform(22, 30); w = rnd.uniform(14, 18)
            pk.bp.chunk(q, p3(*p), p3(*b), V((0, 0, 1)), w / 100, w * 0.8 / 100, w * 0.55 / 100, w * 0.45 / 100, M[("spine", "spine_l", "spine_d")[a % 3]], 0.28)
    for a in range(-20, 205, 16):                                               # front rim of quills round the face
        p, n = pk.ysurf(ST, -48, a, -6); n = V((n[0], 0.25, n[2])).normalized(); b = V(p) + n * 22
        pk.bp.chunk(q, p3(*p), p3(*b), V((0, 1, 0)), 0.16, 0.13, 0.08, 0.07, M["spine_l" if a % 32 else "spine"], 0.28)
    # flowers + leaves on the quills
    F = ((-30, 70, 12, "fpink"), (0, 90, 13, "lila"), (20, 120, 13, "fpink"), (40, 60, 14, "fpink"), (-20, 140, 12, "lila"), (60, 110, 13, "fpink"), (80, 80, 12, "lila"),
         (-22, 28, 12, "fpink"), (-22, 152, 12, "lila"), (10, 25, 13, "lila"), (10, 160, 13, "fpink"), (50, 15, 12, "fpink"), (50, 170, 12, "fpink"), (90, 30, 11, "fpink"), (90, 150, 11, "lila"), (-10, 50, 11, "lila"))
    F = F[:14]; _unused = ((-30, 100, 12, "fpink"), (30, 95, 12, "lila"), (70, 40, 12, "lila"), (70, 140, 12, "fpink"), (-25, 105, 11, "petal"), (100, 95, 11, "fpink"), (30, 40, 11, "fpink"), (30, 145, 11, "lila"))
    for i, (y, a, r, kind) in enumerate(F):
        p, n = pk.ysurf(ST, y, a, 16); n = V((n[0] * 0.6, -0.35 if y < 40 else 0.15, n[2] + 0.6)).normalized(); pk.flower(q, p, n, r + 12, kind, i * 0.7, th=6)
        for k in (-1, 1):                                                       # 2 leaves under each flower
            p2, _ = pk.ysurf(ST, y + 4, a + k * 11, 12); pk.lf(q, p2, tuple(V(p2) + V(n) * 5 + V((k * 12, 14, 0))), n, 16, i + k)

EYE_X, EYE_Z = 28, 80
HT = ((-106, 46, 70, 10), (-96, 34, 86, 26), (-84, 20, 102, 44), (-68, 14, 110, 54), (-50, 14, 114, 56))
def _head():
    q, d = part("Head", (0, -70, 60), "Body")
    pk.ybody(q, HT, lambda i, j: cream(i, j, 4 < j < 13), n=18, ex=0.65, front="cream_l")
    pk.pillow(q, (0, -104, 60), (15, 10, 12), lambda j: M["cream_l"], ch=0.38)                               # snout, tapering forward
    pk.pillow(q, (0, -116, 60), (10, 8, 8.5), lambda j: M["cream" if j % 2 else "cream_l"], ch=0.38)
    pk.pillow(q, (0, -126, 61), (6.5, 6, 6), M["cream_l"], ch=0.4)
    pk.pillow(q, (0, -133, 63), (6, 3.5, 5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -132.4, 58), (0, -130, 53), (s * 4, -126, 51.5), (s * 8, -120, 53)], 1.8, 1.4, key="nose")
        E = pk.eye(q, (s * EYE_X, min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.65) for dx in (-9, 9) for dz in (-12, 12)) - 0.5, EYE_Z), (s * 0.35, -1, 0.05), 8, 9.5, ("rim", "eye", "rim", "shine"))
        pk.pillow(q, (s * 40, pk.yfront(HT, s * 40, 60, 0.65) - 1, 60), (7, 2.5, 4), M["blush"], (s * 0.5, -1, 0))
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -64, 104), "Head")
        pk.pillow(e, (s * 44, -62, 110), (14, 7, 14), lambda j: M["spine_l" if j % 2 else "spine"], (s * 0.3, -1, 0.2), ch=0.45)
        pk.pillow(e, (s * 45, -69, 110), (8.5, 2.5, 8.5), M["pink"], (s * 0.3, -1, 0.2), ch=0.45)

def _fringe():
    q = pk.P["Quills"]; rnd = random.Random(9)
    for x in range(-40, 44, 10):                                                # quill fringe down onto the forehead
        p = (x, -62 + abs(x) * 0.15, 112 - abs(x) * 0.25); n = V((x / 90, -0.5, 1)).normalized(); b = V(p) + n * rnd.uniform(16, 22); w = rnd.uniform(13, 16)
        pk.bp.chunk(q, p3(*p), p3(*b), V((0, 1, 0)), w / 100, w * 0.8 / 100, w * 0.5 / 100, w * 0.4 / 100, M[("spine", "spine_l", "spine_d")[(x // 10) % 3]], 0.28)

STEPS = [("body", _body), ("quills", _quills), ("head", _head), ("fringe", _fringe)]
pk.main("Blumenigel", "wiese", 2, COL, FUR, STEPS, HERE, passform=True,
        shots=[((0, 30, 130), 0, 89.9, 270), ((0, -80, 60), 90, 5, 170)])     # A: Ruecken mit Blueten von oben, B: Kopf mit Schnauze von der Seite
