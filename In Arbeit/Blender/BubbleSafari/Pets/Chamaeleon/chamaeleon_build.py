"""Chamaeleon - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python chamaeleon_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): green chameleon with dark teal ring stripes, faces -Y. body y -64..64 z 30..140 +-56 with a small back ridge;
#   head y -134..-56 z 52..136, light jaw, casque crest to z 160; big turret eyes with yellow iris x +-40 z 104; 4 splayed legs to +-88
#   with cream toes; tail out of the rump curling up into a spiral (centre y 96 z 118, r 46 -> 8).
COL = dict(green="#6CC04A", green_l="#9AD86A", green_d="#4E9A36", edge="#D8F4B8", teal="#1F7A6A", teal_l="#2E9480", jaw="#C8E49A", jaw2="#B4D486",
           toe="#E8DCC0", yel="#FFD21E", dark="#1E4A3A", mouth="#2E5A2E")
FUR = ("green", "green_l", "green_d", "teal", "teal_l", "jaw", "jaw2")
green = pk.mix("green", "green_l", "green_d"); teal = pk.mix("teal", "teal_l", "teal")
BT = ((-68, 46, 124, 32), (-56, 30, 140, 46), (-36, 22, 150, 54), (-12, 20, 152, 56), (14, 20, 150, 56), (38, 24, 142, 50), (56, 34, 126, 38), (66, 48, 104, 20))

def stripe(i, j, lit=False):
    return teal(i, j) if i % 2 else green(i, j, lit)

def _body():
    q, d = part("Body", (0, 0, 80))
    pk.ybody(q, BT, lambda i, j: stripe(i, j, 4 < j < 13), n=18, ex=0.66, front="green", back="teal")
    for k, y in enumerate(range(-50, 60, 14)):                                    # back ridge
        z = pk.lerp(BT, y)[1]
        pk.bp.chunk(q, p3(0, y, z - 4), p3(0, y + 4, z + 14), V((0, 1, 0)), 0.1, 0.11, 0.05, 0.05, M["green_l" if k % 2 else "teal_l"], 0.3)
    for s in (1, -1):
        for y, x0 in ((-40, 40), (46, 42)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x0, y, 64), "Body")
            pk.limb(L, [(s * x0, y, 62, 15, 15), (s * 66, y - 4, 70, 13, 13), (s * 78, y - 6, 64, 12, 12)], lambda j: green(1, j, j in (2, 3, 4)), up=(0, 0, 1))
            pk.limb(L, [(s * 78, y - 6, 70, 12, 12), (s * 82, y - 8, 14, 11, 11)], lambda j: M["teal" if j % 2 else "teal_l"])
            pk.pillow(L, (s * 82, y - 10, 7), (14, 14, 7), lambda j: M["green_l" if j in (4, 5) else "green"], ch=0.3)
            for k, (dx, dy) in enumerate(((-9, -18), (2, -20), (12, -14), (-12, 10))):
                pk.pillow(ld, (s * (82 + dx), y - 10 + dy, 5), (4, 6, 4.5), M["toe"], (s * dx * 0.04, -1 if dy < 0 else 1, 0), ch=0.4)

def _tail():
    q, d = part("Tail", (0, 60, 60), "Body")
    cy, cz = 96, 120; pts = [(0, 54, 66, 18, 18)]
    N = 26
    for k in range(N + 1):
        t = k / N; th = math.radians(-120 + 520 * t); r = 52 - 44 * t ** 0.85; w = 16 - 11 * t
        pts.append((0, cy + math.cos(th) * r, cz + math.sin(th) * r, w, w))
    for k in range(len(pts) - 1):
        pk.limb(q, [pts[k], pts[k + 1]], lambda j, k=k: M[("teal", "teal_l")[j % 2] if (k // 2) % 2 else ("green", "green_l")[j % 2]], up=(1, 0, 0))

HT = ((-144, 84, 100, 7), (-134, 72, 112, 18), (-120, 62, 126, 30), (-104, 56, 138, 42), (-86, 56, 146, 48), (-66, 60, 146, 46))
def _head():
    q, d = part("Head", (0, -96, 96), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.3: return M["jaw" if (i + j) % 3 else "jaw2"]
        return stripe(i, j, sn > 0.6)
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="green_l", back="green")
    pk.limb(q, [(0, -118, 126, 8, 8), (0, -98, 146, 9, 16), (0, -76, 162, 8, 14), (0, -58, 168, 6, 7)], lambda j: M["green_l" if j % 2 else "teal_l"], up=(0, 0, 1))   # casque crest
    for s in (1, -1):
        pk.line(d, [(s * 14, -134, 88), (s * 28, -124, 86), (s * 42, -106, 88), (s * 47, -90, 92)], 2.2, 1.4, (s, -0.3, 0), "mouth")
        pk.pillow(q, (s * 6, -137, 100), (2, 1.5, 2), M["mouth"], ch=0.45)
        n = (s * 0.5, -0.86, 0.05)
        pk.pillow(q, (s * 38, -94, 114), (19, 14, 19), lambda j: stripe(j % 2, j, j in (4, 5)), n, ch=0.32)                   # eye turret
        E = pk.eye(q, tuple(V((s * 38, -94, 114)) + V(n).normalized() * 14.5), n, 12, 12, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(s * -2, -1, 0.025) * 100), (4.5, 0.8, 7), M["eye"], n, ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 12, 10, -0.03), E(s * 12, 15, -0.03), V((s * 0.6, -0.8, 0.3)), 0.07, 0.08, M["teal"])        # stern lid

STEPS = [("body", _body), ("tail", _tail), ("head", _head)]
pk.main("Chamaeleon", "wueste", 2, COL, FUR, STEPS, HERE)
