"""Blumenigel - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise, nach ansichten-wiese.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python blumenigel_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): round hedgehog on 4 short feet, faces -Y. Width +-92, height 176, length nose y -111 .. back +115.
#   cream belly + face (x +-55, z 16..110), pointed snout with dark nose (tip y -111, z 56), round ears with pink inside,
#   big dome of thick brown quills pointing out + back, ~16 pink / lila flowers with leaves on the quills, brown feet with toes.
COL = dict(cream="#F6E3C2", cream_l="#FFF0D8", cream_d="#E6CBA2", spine="#8B5A2B", spine_l="#A8703A", spine_d="#6A4220", edge="#FFF6E6",
           nose="#4A2A1A", pink="#F6A3B5", pink2="#E98AA0", blush="#F6B1B5", foot="#8B5A2B", foot_l="#A8703A", dark="#6A4220")
FUR = ("cream", "cream_l", "cream_d")
cream = pk.mix("cream", "cream_l", "cream_d"); spine = pk.mix("spine", "spine_l", "spine_d")
ST = ((-58, 22, 128, 66), (-40, 14, 158, 84), (-10, 12, 170, 90), (30, 12, 170, 92), (66, 16, 156, 86), (94, 28, 130, 68), (112, 48, 104, 38))

def _body():
    q, d = part("Body", (0, 20, 60))
    pk.ybody(q, ((-72, 18, 70, 32), (-56, 10, 92, 48), (-24, 8, 104, 58), (20, 8, 104, 60), (60, 12, 96, 54), (84, 20, 80, 40), (96, 34, 66, 22)),
             lambda i, j: cream(i, j, 4 < j < 13), n=18, front="cream", back="cream")
    for s in (1, -1):
        for y, x in ((-50, 34), (66, 40)):
            pk.pillow(q, (s * x, y, 7), (12, 14, 7.5), lambda j: M["foot_l" if j in (4, 5) else "foot"], ch=0.3)
            pk.toes(d, s * x, y - 14.6, 1, 9, (-4, 4))

def _quills():
    q, d = part("Quills", (0, 20, 100), "Body")
    pk.ybody(q, ST, lambda i, j: spine(i, j, 4 < j < 13), n=18, back="spine_d")
    rnd = random.Random(4); sp = []
    for y in range(-52, 116, 10):
        for a in range(-25, 210, 12):
            y1, a1 = y + rnd.uniform(-4, 4), a + rnd.uniform(-6, 6) + (7 if (y // 12) % 2 else 0)
            row = pk.lerp(ST, y1)
            if row[2] < 50: continue
            p, n = pk.ysurf(ST, y1, a1, -10); n = V((n[0], 1.1 + 0.3 * rnd.random(), n[2])).normalized(); b = V(p) + n * rnd.uniform(24, 32)
            k = ("spine", "spine_l", "spine_d", "spine")[rnd.randrange(4)]; w = rnd.uniform(15, 19)
            pk.bp.chunk(q, p3(*p), p3(*b), V((0, 0, 1)) if abs(n.z) < 0.8 else V((0, 1, 0)), w / 100, w * 0.8 / 100, w * 0.55 / 100, w * 0.45 / 100, M[k], 0.28)
            sp.append((p, n))
    for a in range(-20, 205, 16):                                               # front rim of quills round the face
        p, n = pk.ysurf(ST, -56, a, -6); n = V((n[0], -0.15, n[2])).normalized(); b = V(p) + n * 22
        pk.bp.chunk(q, p3(*p), p3(*b), V((0, 1, 0)), 0.16, 0.13, 0.08, 0.07, M["spine_l" if a % 32 else "spine"], 0.28)
    # flowers + leaves on the quills
    F = ((-30, 70, 12, "fpink"), (0, 90, 13, "lila"), (20, 120, 13, "fpink"), (40, 60, 14, "fpink"), (-20, 140, 12, "lila"), (60, 110, 13, "fpink"), (80, 80, 12, "lila"),
         (-40, 20, 12, "fpink"), (-40, 165, 12, "lila"), (10, 25, 13, "lila"), (10, 160, 13, "fpink"), (50, 15, 12, "fpink"), (50, 170, 12, "fpink"), (90, 30, 11, "fpink"), (90, 150, 11, "lila"), (-10, 50, 11, "lila"))
    F = F + ((-50, 100, 12, "fpink"), (30, 95, 12, "lila"), (70, 40, 12, "lila"), (70, 140, 12, "fpink"), (-25, 105, 11, "petal"), (100, 95, 11, "fpink"), (30, 40, 11, "fpink"), (30, 145, 11, "lila"))
    for i, (y, a, r, kind) in enumerate(F):
        p, n = pk.ysurf(ST, y, a, 24); n = V((n[0], -0.25, n[2] + 0.5)).normalized(); pk.flower(q, p, n, r + 3.5, kind, i * 0.7)
        p2, _ = pk.ysurf(ST, y + 8, a + 9, 18); pk.lf(q, p2, tuple(V(p2) + V(n) * 6 + V((0, 14, 0))), n, 11, i)

EYE_X, EYE_Z = 28, 80
HT = ((-96, 44, 70, 12), (-88, 30, 90, 34), (-78, 18, 104, 50), (-62, 14, 110, 56), (-48, 14, 112, 56))
def _head():
    q, d = part("Head", (0, -70, 60), "Body")
    pk.ybody(q, HT, lambda i, j: cream(i, j, 4 < j < 13), n=18, ex=0.65, front="cream_l")
    pk.pillow(q, (0, -98, 58), (16, 10, 13), lambda j: M["cream_l"], ch=0.38)                               # snout
    pk.pillow(q, (0, -110, 62), (7, 4, 6), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -107.6, 54), (0, -107, 48), (s * 5, -106, 46), (s * 10, -104, 48)], 1.8, 1.4)
        E = pk.eye(q, (s * EYE_X, min(pk.yfront(HT, s * EYE_X + dx, EYE_Z + dz, 0.65) for dx in (-9, 9) for dz in (-12, 12)) - 0.5, EYE_Z), (s * 0.35, -1, 0.05), 11, 13.5)
        pk.pillow(q, (s * 40, pk.yfront(HT, s * 40, 60, 0.65) - 1, 60), (7, 2.5, 4), M["blush"], (s * 0.5, -1, 0))
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 44, -64, 104), "Head")
        pk.pillow(e, (s * 44, -64, 108), (12, 6, 12), lambda j: M["spine_l"], (s * 0.3, -1, 0.2), ch=0.4)
        pk.pillow(e, (s * 44, -70, 108), (7, 2, 7.5), M["pink"], (s * 0.3, -1, 0.2), ch=0.4)

STEPS = [("body", _body), ("quills", _quills), ("head", _head)]
pk.main("Blumenigel", "wiese", 2, COL, FUR, STEPS, HERE)
