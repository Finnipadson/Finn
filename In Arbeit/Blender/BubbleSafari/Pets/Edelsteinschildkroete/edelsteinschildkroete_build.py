"""Edelsteinschildkroete - Bubble-Safari-Pet (Kristall), Blockfiguren-Bauweise, nach ansichten-kristall.webp Zeile 3. KEINE Plattform.
Headless: blender -b --factory-startup --python edelsteinschildkroete_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px): grey-purple turtle, faces -Y. domed dark purple shell y -84..130 z 48..160 +-106 with a flared violet rim band;
#   big cyan crystal on top (z 190), purple + cyan crystals around it, small ones low on the sides; head y -146..-66 z 40..108
#   with a pale muzzle + mouth line, glowing cyan eyes x +-28 z 92 + stern brows; 4 thick legs, a cyan crystal on each outer
#   leg and 4 cyan crystal claws per foot.
COL = dict(skin="#9580D4", skin_l="#AE9CE4", skin_d="#7464B4", edge="#D4D0F0", muzzle="#C4B8E6", muzzle2="#B2A6DA", teeth="#F4F2FA",
           shell="#4A3D9E", shell_l="#5C4EB4", shell_d="#2A2660", rim="#8A38DC", rim_l="#9E52EC", glow="#4EF0FF", dark="#2E2458",
           cy="#5EE6F2", cy_l="#B0F8FF", cy_d="#1FABE4", pu="#B05AE8", pu_l="#DA96FA", pu_d="#7A34B8")
FUR = ("skin", "skin_l", "skin_d", "muzzle", "muzzle2", "shell", "shell_l", "shell_d", "rim", "rim_l")
skin = pk.mix("skin", "skin_l", "skin_d"); shell = pk.mix("shell", "shell_l", "shell_d")
CY = lambda: [M["cy_l"], M["cy"], M["cy_d"]]; PU = lambda: [M["pu_l"], M["pu"], M["pu_d"]]
ST = ((66, -80, 124, 88), (76, -88, 130, 94), (92, -84, 126, 92), (110, -76, 118, 84), (126, -62, 104, 72), (140, -44, 86, 56), (152, -22, 64, 36), (162, 2, 40, 16))

def _body():
    q, d = part("Body", (0, 22, 50))
    pk.ybody(q, ((-84, 16, 58, 50), (-60, 6, 60, 74), (60, 6, 60, 78), (116, 14, 54, 60), (128, 28, 50, 24)), lambda i, j: skin(i, j), n=18, front="skin", back="skin")
    for s in (1, -1):
        for y, x in ((-56, 76), (92, 78)):
            L, ld = part(f"Leg{'F' if y < 0 else 'B'}{'L' if s > 0 else 'R'}", (s * x, y, 40), "Body")
            pk.limb(L, [(s * (x - 12), y, 60, 25, 27), (s * x, y - 4, 34, 27, 29), (s * x, y - 8, 14, 25, 27)], lambda j: skin(1, j, j in (2, 3, 4)))
            pk.pillow(L, (s * x, y - 10, 7), (26, 27, 7.5), lambda j: M["skin_l" if j in (4, 5) else "skin_d"], ch=0.3)
            pk.limb(L, [(s * x, y - 6, 30, 27.5, 29.5), (s * x, y - 6, 24, 27.5, 29.5)], lambda j: M["skin_d"])        # scale band
            pk.bp.gem(L, p3(s * (x + 24), y - 4, 34), V((s, -0.2, 0.5)).normalized(), 0.12, 0.26, CY(), sides=4, turn=0.5, waist=0.35)
            for k in (-15, 0, 15):                                                 # 3 big crystal claws
                pk.bp.gem(ld, p3(s * x + k, y - 32, 6), V((k * 0.012, -0.8, 0.6)).normalized(), 0.12, 0.22, CY(), sides=6, turn=0.5, waist=0.35)

def _shell():
    q, d = part("Shell", (0, 22, 100), "Body")
    pk.zbody(q, ST, lambda i, j: shell(i, j, (i + j) % 4 == 0), n=24, ex=0.82, seed=5, top="shell", bottom="shell_d")
    rnd = random.Random(7)
    for a in range(0, 360, 15):                                                  # flared violet rim
        p, n = pk.zsurf(ST, 72, a + rnd.uniform(-3, 3), 1, 0.82)
        pk.pillow(q, (p[0] + n[0] * 9, p[1] + n[1] * 9, p[2] - 3), (18, 14, 12), lambda j: M["rim" if j % 2 else "rim_l"], (n[0], n[1], -0.35), (0, 0, 1), 0.3)
    G = ((128, 50, PU, 0.2, 0.42), (128, 130, PU, 0.2, 0.42), (128, 270, CY, 0.16, 0.32), (104, 0, CY, 0.16, 0.32), (104, 180, CY, 0.16, 0.32),
         (104, 225, PU, 0.13, 0.26), (104, 315, PU, 0.13, 0.26), (110, 90, CY, 0.18, 0.36), (82, 25, PU, 0.12, 0.22), (82, 155, PU, 0.12, 0.22),
         (82, 335, CY, 0.11, 0.2), (82, 205, CY, 0.11, 0.2), (82, 90, PU, 0.13, 0.24))
    for z0, a, col, r, h in G:
        z = z0 + 14; r *= 1.4; h *= 1.2
        p, n = pk.zsurf(ST, z, a, -3, 0.82)
        pk.bp.gem(q, p3(*p), V((n[0], n[1], 1.0)).normalized(), r, h, col(), sides=6, turn=0.5, waist=0.5)
    pk.bp.gem(q, p3(0, 20, 156), V((0, 0.1, 1)).normalized(), 0.34, 0.56, CY(), sides=6, turn=0.5, waist=0.5)    # big top crystal

HT = ((-150, 50, 84, 22), (-140, 42, 98, 34), (-120, 38, 108, 42), (-96, 40, 108, 42), (-70, 46, 100, 34))
def _head():
    q, d = part("Head", (0, -100, 76), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a))
        if sn < -0.25 and i < 3: return M["muzzle" if (i + j) % 3 else "muzzle2"]
        return skin(i, j, sn > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.62, front="muzzle", back="skin")
    pk.line(d, [(-34, -140, 66), (-16, -148, 64), (0, -151, 64), (16, -148, 64), (34, -140, 66)], 2.4, 1.6, key="dark")       # mouth
    pk.pillow(q, (0, -152, 59), (20, 3.5, 5.5), M["teeth"], ch=0.25)              # white teeth band (one grin block)
    for s in (1, -1):
        pk.pillow(q, (s * 8, -153, 86), (2.5, 1.5, 2), M["dark"], ch=0.45)
        y0 = min(pk.yfront(HT, s * 28 + dx, 92 + dz, 0.62) for dx in (-8, 8) for dz in (-6, 6))
        E = pk.eye(q, (s * 28, y0 - 0.6, 92), (s * 0.4, -1, 0.1), 11, 9, ("rim", "glow", "eye", "shine"), iris=False, e0=-0.05)
        pk.pillow(q, tuple(E(1, -1, 0.025) * 100), (3.5, 0.8, 5), M["dark"], (s * 0.4, -1, 0.1), ch=0.4, taper=0.9)
        pk.bp.bar(q, E(-s * 8, 7, -0.045), E(s * 9, 12, -0.045), V((s * 0.4, -1, 0.3)), 0.07, 0.07, M["skin_d"])           # stern brow

STEPS = [("body", _body), ("shell", _shell), ("head", _head)]
pk.main("Edelsteinschildkroete", "kristall", 2, COL, FUR, STEPS, HERE, passform=True, light=1.3, side_az=70,
        glow={"cy": 1.2, "cy_l": 1.0, "cy_d": 0.3, "pu": 0.9, "pu_l": 0.8, "pu_d": 0.6, "glow": 2.5},
        shots=[((0, 22, 120), 0, 89.9, 280), ((-80, -64, 32), -40, 10, 130)])     # A: Panzer von oben, B: Fuss mit Kristallkrallen
