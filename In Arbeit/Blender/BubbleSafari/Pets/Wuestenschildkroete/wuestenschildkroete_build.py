"""Wuestenschildkroete - Bubble-Safari-Pet (Wueste), Blockfiguren-Bauweise, nach ansichten-wueste.webp Zeile 4. KEINE Plattform.
Headless: blender -b --factory-startup --python wuestenschildkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
# PLAN (sheet px): tan desert tortoise, faces -Y. domed shell y -100..132 z 40..170 +-106, scutes in purple-brown + orange,
#   flared rim; 8 cream cone spikes (top, front, back, 2 per side, 1 low at the back); head y -150..-62 z 50..150 with cream face,
#   yellow eyes x +-30 z 112 + stern brows, red X scar on its LEFT cheek; 4 thick tan legs with cream claws.
COL = dict(tan="#E0A45C", tan_l="#F0BC78", tan_d="#C08040", edge="#FFE2B8", purple="#6E3E46", purple_l="#84505A", orange="#D98A3A", orange_l="#ECA458",
           cream="#F2DDB0", cream2="#E2C894", claw="#F4E6C8", spike="#F2DDB0", spike_d="#D8BE8C", scar="#C0392B", yel="#FFD21E", dark="#5A2E2A")
FUR = ("tan", "tan_l", "tan_d", "cream", "cream2", "purple", "purple_l", "orange", "orange_l")
tan = pk.mix("tan", "tan_l", "tan_d")
ST = ((42, -96, 126, 100), (54, -104, 136, 108), (72, -100, 132, 106), (94, -92, 124, 98), (116, -76, 110, 84), (136, -54, 90, 64), (154, -26, 66, 40), (166, 4, 46, 18))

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
            for k in (-15, -5, 5, 15):
                pk.pillow(ld, (s * x + k, y - 38, 6), (4.2, 6, 5), M["claw"], (0, -1, -0.2), ch=0.4, taper=0.6)

def _shell():
    q, d = part("Shell", (0, 22, 100), "Body")
    def mat(i, j):
        if i < 2: return M["purple" if j % 2 else "purple_l"]
        pair = ("orange", "orange_l") if ((i // 2) + (j // 3)) % 2 else ("purple", "purple_l")
        return M[pair[(i + j) % 2]]
    pk.zbody(q, ST, mat, n=24, ex=0.82, seed=5, top="purple", bottom="purple")
    rnd = random.Random(7)
    for a in range(0, 360, 15):                                                  # flared rim blocks
        p, n = pk.zsurf(ST, 52, a + rnd.uniform(-3, 3), 1, 0.82)
        pk.pillow(q, p, (12, 6, 7), lambda j: M["orange" if j % 2 else "orange_l"], (n[0], n[1], -0.15), (0, 0, 1), 0.3)
    for z, a, h, r in ((140, 90, 18, 13), (126, 22, 16, 12), (126, 158, 16, 12), (108, 330, 16, 12), (108, 210, 16, 12), (130, 270, 17, 12), (92, 90, 15, 11)):
        p, n = pk.zsurf(ST, z, a, -2, 0.82); cone(q, p, (n[0], n[1], 1.1), h * 1.35, r * 1.3, int(a))
    cone(q, (0, 26, 164), (0, 0, 1), 30, 18)                                     # big top spike

HT = ((-152, 72, 116, 24), (-140, 60, 134, 40), (-120, 54, 146, 50), (-96, 56, 146, 48), (-72, 62, 136, 40))
def _head():
    q, d = part("Head", (0, -100, 90), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.2 or (i < 2 and sn < 0.3): return M["cream" if (i + j) % 3 else "cream2"]
        return tan(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.62, front="cream", back="tan")
    pk.line(d, [(-36, -142, 92), (-16, -150, 90), (0, -153, 90), (16, -150, 90), (36, -142, 92)], 2.4, 1.6, key="dark")       # mouth
    for s in (1, -1):
        pk.pillow(q, (s * 8, -156, 112), (2.5, 1.5, 2), M["dark"], ch=0.45)
        y0 = min(pk.yfront(HT, s * 28 + dx, 128 + dz, 0.62) for dx in (-8, 8) for dz in (-6, 6))
        E = pk.eye(q, (s * 28, y0 - 0.6, 128), (s * 0.4, -1, 0.1), 11, 9, ("rim", "yel", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (4, 0.8, 6), M["eye"], (s * 0.4, -1, 0.1), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 9, 12, -0.045), V((s * 0.4, -1, 0.3)), 0.07, 0.07, M["tan_d"])             # stern brow
    p = V((42, 0, 108)); p.y = pk.yfront(HT, 42, 108, 0.62) - 0.8; n = V((0.7, -0.7, 0)).normalized(); _, u, sd = pk.frame(n)  # scar on its LEFT cheek
    for k in (1, -1): pk.line(d, [tuple(p + sd * -5 + u * (-5 * k)), tuple(p + sd * 5 + u * (5 * k))], 2.4, 1.2, tuple(n), "scar")

STEPS = [("body", _body), ("shell", _shell), ("head", _head)]
pk.main("Wuestenschildkroete", "wueste", 3, COL, FUR, STEPS, HERE)
