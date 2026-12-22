"""Wuestenschildkroete - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python wuestenschildkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): tan desert tortoise, faces -Y. domed shell y -100..132 z 40..170 +-106, scutes in purple-brown + orange,
#   flared rim; 8 cream cone spikes (top, front, back, 2 per side, 1 low at the back); head y -150..-62 z 50..150 with cream face,
#   yellow eyes x +-30 z 112 + stern brows, red X scar on its LEFT cheek; 4 thick tan legs with cream claws.
COL = dict(tan="#F0B06A", tan_l="#FFC888", tan_d="#D08C48", edge="#FFE2B8", purple="#7E4A4C", purple_l="#94606A", orange="#F09A50", orange_l="#FFB060",
           cream="#FCE2B8", cream2="#F2D2A0", claw="#F2EEF0", spike="#FFD478", spike_d="#F0B456", scar="#C0392B", yel="#FFD21E", dark="#5A2E2A")
FUR = ("tan", "tan_l", "tan_d", "cream", "cream2", "purple", "purple_l", "orange", "orange_l")
tan = pk.mix("tan", "tan_l", "tan_d")
ST = ((42, -96, 126, 100), (54, -104, 136, 108), (72, -100, 132, 106), (94, -92, 124, 98), (116, -80, 116, 92), (136, -66, 104, 78), (154, -44, 84, 56), (168, -14, 60, 32), (176, 10, 40, 14))

def cone(q, base, n, h, r, k=0):
    n = V(n).normalized(); _, u, s = pk.frame(n); C = p3(*base)
    pk.bp.loft(q, [pk.oct_pts(C + n * (h / 100 * t), s, u, r / 100 * f, r / 100 * f, 0.3) for t, f in ((-0.1, 1.0), (0.25, 0.92), (0.6, 0.5), (1.0, 0.06))],
               lambda j: M["spike" if (j + k) % 2 else "spike_d"])

def _body():
    q, d = part("Body", (0, 20, 50))
    pk.ybody(q, ((-90, 26, 60, 50), (-60, 20, 64, 80), (40, 20, 64, 84), (110, 26, 60, 60), (126, 34, 56, 24)), lambda i, j: M["cream" if (i + j) % 3 else "cream2"], n=18, front="cream", back="cream")
    for s in (1, -1):
        for y, x in ((-62, 82), (94, 86)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, 40), "Body")
            pk.limb(L, [(s * (x - 14), y, 58, 25, 27), (s * x, y - 4, 34, 27, 29), (s * x, y - 8, 14, 25, 27)], lambda j: tan(1, j, j in (2, 3, 4)))
            pk.pillow(L, (s * x, y - 10, 7), (26, 27, 7.5), lambda j: M["tan_l" if j in (4, 5) else "tan_d"], ch=0.3)
            pk.limb(L, [(s * x, y - 6, 30, 27.5, 29.5), (s * x, y - 6, 24, 27.5, 29.5)], lambda j: M["tan_d"])                # scale band
            for k in (-14, 0, 14):                                               # 3 big cream claws
                pk.bp.chunk(L, p3(s * x + k, y - 32, 9), p3(s * x + k * 1.1, y - 47, 5), V((0, 0, 1)), 0.1, 0.11, 0.065, 0.06, M["claw" if k else "cream"], 0.3)

def _shell():
    """Separate orange scutes on a purple-brown shell (the purple shows as seams); centre scute + 2 rings; 8 big cone spikes + top pyramid."""
    q, d = part("Shell", (0, 22, 100), "Body")
    pk.zbody(q, ST, lambda i, j: M["purple" if (i + j) % 3 else "purple_l"], n=24, ex=0.82, seed=5, top="purple", bottom="purple")
    rnd = random.Random(7)
    for a in range(0, 360, 15):                                                  # flared rim blocks
        p, n = pk.zsurf(ST, 52, a + rnd.uniform(-3, 3), 1, 0.82)
        pk.pillow(q, p, (12, 6, 7), lambda j: M["purple" if j % 2 else "purple_l"], (n[0], n[1], -0.15), (0, 0, 1), 0.3)
    pk.plates(q, ST, ((76, 16, 0, 16, 11), (110, 12, 15, 19, 13), (144, 8, 0, 17, 12)),
              lambda r, k: M[("orange", "orange_l")[(r + k) % 2]], e=0, ex=0.82, th=8, seed=3, top=22)
    for k, (rr, z) in enumerate(((26, 168), (19, 174), (12, 179))):              # centre scute as a stepped pyramid
        pk.pillow(q, (0, 24, z), (rr, 6, rr), M[("orange", "orange_l", "orange")[k]], (0, 0, 1), (0, 1, 0), 0.25)
    for k in range(8):                                                           # 8 big cone spikes around the shell, pointing outwards
        a = 45 * k + 22.5; p, n = pk.zsurf(ST, 120, a, 6, 0.82)
        cone(q, p, (n[0], n[1], 0.6), 42, 17, k)
    cone(q, (0, 24, 182), (0, 0, 1), 26, 17)                                     # top pyramid spike

HT = ((-144, 64, 130, 36), (-132, 58, 142, 46), (-112, 54, 148, 50), (-92, 56, 146, 48), (-72, 62, 136, 40))
def _head():
    q, d = part("Head", (0, -100, 90), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.2 or (i < 2 and sn < 0.3): return M["cream" if (i + j) % 3 else "cream2"]
        return tan(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.48, front="tan", back="tan")
    pk.pillow(q, (0, -150, 94), (22, 10, 14), lambda j: M["cream" if j % 3 else "cream2"], ch=0.3)                  # box snout
    pk.line(d, [(-22, -156, 84), (-10, -160.5, 82), (0, -160.6, 82), (10, -160.5, 82), (22, -156, 84)], 2.4, 1.6, key="dark")       # mouth
    for s in (1, -1):
        pk.pillow(q, (s * 7, -158.4, 105), (2.2, 1.2, 1.8), M["dark"], ch=0.45)
        y0 = min(pk.yfront(HT, s * 26 + dx, 126 + dz, 0.48) for dx in (-9, 9) for dz in (-8, 8))
        E = pk.eye(q, (s * 26, y0 - 0.6, 126), (s * 0.3, -1, 0.1), 12, 11, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.3, -1, 0.1), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 12, 8, -0.01), E(s * 12, 16, -0.01), V((s * 0.3, -1, 0.3)), 0.075, 0.07, M["dark"])             # stern brow
    p = V((44, 0, 104)); p.y = pk.yfront(HT, 44, 104, 0.48) - 0.8; n = V((0.8, -0.6, 0)).normalized(); _, u, sd = pk.frame(n)  # scar on its LEFT cheek
    for k in (1, -1): pk.line(d, [tuple(p + sd * -8 + u * (-8 * k)), tuple(p + sd * 8 + u * (8 * k))], 3.4, 1.6, tuple(n), "scar")

STEPS = [("body", _body), ("shell", _shell), ("head", _head)]
pk.main("Wuestenschildkroete", "wueste", 3, COL, FUR, STEPS, HERE, passform=True,
        shots=[((0, 22, 130), 0, 89.9, 290), ((0, -128, 104), 90, 5, 140)])     # A: Panzer von oben, B: Kopf von der Seite
