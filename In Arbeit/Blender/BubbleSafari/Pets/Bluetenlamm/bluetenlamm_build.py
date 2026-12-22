"""Bluetenlamm - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise wie der Wiesenhase, nach ansichten-wiese.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python bluetenlamm_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part, lf
pk.fein(dichte=12)
# PLAN (sheet px): stands on 4 legs, faces -Y. body y -66..96, z 46..108, x +-56; head z 104..208, face front y -92, x +-58;
#   floppy ears sideways to x +-104 at z 128..176, pink inner facing front; flower crown on the wool cap (big pink flower front-left
#   of the image = its right? no: big pink at image right = its LEFT), neck wreath with gold bell in front, garland along both sides,
#   pink flowers on the rump, small wool tail, legs wool + brown hooves.
COL = dict(wool="#FFF8F2", wool_l="#FFFFFF", wool_d="#F4E6E0", edge="#FFFFFF", face="#F4C8B8", face2="#EAB8A8", ear="#F9CDBE", ear2="#F0B8A8", pink="#F6A3B5", pink2="#E98AA0",
           blush="#F7B3BE", hoof="#7A4A2A", hoof_l="#9A6038", nose="#E58FA0", gold="#F3C433", gold2="#D99A1C", dark="#8A5A40")
FUR = ("wool", "wool_l", "wool_d", "face", "face2", "ear", "ear2")
wool = pk.mix("wool", "wool_l", "wool_d")

BT = ((-68, 58, 92, 26), (-58, 48, 100, 37), (-38, 44, 104, 44), (-6, 42, 106, 46), (30, 42, 106, 46), (62, 44, 104, 43), (84, 50, 100, 34), (96, 58, 94, 21))
def _body():
    q, d = part("Body", (0, 10, 76))
    pk.ybody(q, BT,
             lambda i, j: wool(i, j, 4 < j < 13), n=18, front="wool", back="wool")
    rj = random.Random(5); pts = [pk.ysurf(BT, y + rj.uniform(-5, 5), a + rj.uniform(-9, 9), rj.uniform(-1, 3)) for y in range(-58, 98, 9) for a in range(-34, 216, 16)]
    pk.puffs(q, pts, (5, 8.5), ("wool", "wool_l", "wool_l", "wool_d"), 2, 0.8)
    pk.limb(q, [(0, -52, 84, 22, 18), (0, -60, 104, 20, 18), (0, -62, 118, 18, 16)], lambda j: M["wool"])          # neck into the head
    # legs: wool upper + brown hoof
    for s in (1, -1):
        for k, y in (("F", -34), ("B", 56)):
            L, _ = part(f"Leg{k}{'L' if s > 0 else 'R'}", (s * 30, y, 52), "Body")
            pk.limb(L, [(s * 28, y, 62, 20, 20), (s * 28, y, 40, 19, 19), (s * 28, y, 18, 17.5, 17.5)], lambda j: M["wool" if j % 3 else "wool_d"])
            pk.pillow(L, (s * 28, y - 1, 8), (18, 19, 8), lambda j: M["hoof_l" if j in (4, 5) else "hoof"], ch=0.25)
            pk.line(D_(L), [(s * 28, y - 20.4, 1), (s * 28, y - 20, 11)], 1.8, 1.2)
            pk.puffs(L, [((s * 28 + s * 15 * math.cos(t), y + 17 * math.sin(t), 24), (math.cos(t) * s, math.sin(t), 0)) for t in [k2 * 1.26 for k2 in range(5)]], (6, 8), ("wool_l", "wool"), 3)
    # garland along both sides + flowers on the rump
    for s in (1, -1):
        pts = []
        for i in range(5):
            y = -46 + i * 30; z = 104 - i * 2.2; x = s * (pk.lerp(((-48, 46), (0, 58), (60, 56), (90, 44)), y)[0] + 4)
            pts.append(((x, y, z + 6), (0, 1, -0.12), (s, 0, 1.4)))
        pk.tuft(q, pts, 4 + s, 13, 18)
        pk.flower(q, (s * 50, -30, 106), (s, -0.2, 0.6), 10, "pink", 1.7)
        pk.flower(q, (s * 54, 70, 86), (s, 0.4, 0.1), 16, "pink", 0.3); pk.flower(q, (s * 56, 0, 98), (s, -0.1, 0.4), 11, "pink", 0.9)
        pk.flower(q, (s * 52, 36, 101), (s, 0, 0.5), 7, "petal", 0.2)
    pk.pillow(q, (0, 100, 88), (12, 9, 11), M["wool_l"], (0, 1, 0.3)); pk.pillow(q, (0, 104, 80), (8, 6, 8), M["wool"], (0, 1, 0))     # tail

def D_(q): return pk.D[[k for k, v in pk.P.items() if v is q][0]]

def _neck():
    q = pk.P["Body"]
    pk.wreath(q, (0, -48), 44, 34, 90, tilt=10, step=15, w=15, L=21, flowers=((222, "pink", 17), (318, "pink", 17), (140, "pink", 11), (40, "pink", 11), (180, "petal", 8), (0, "petal", 8)), seed=6)
    # gold bell in front
    R = lambda z, r: [p3(r * math.cos(t), -84 + r * math.sin(t), z - 6) for t in [2 * math.pi * (i + 0.5) / 12 for i in range(12)]]
    pk.bp.loft(q, [R(100, 4), R(97, 9), R(90, 12), R(80, 14), R(72, 18), R(68, 19), R(66, 16)], lambda j: M["gold" if j % 3 else "gold2"])   # gold bell
    pk.pillow(q, (0, -84, 56), (6, 6, 4), M["gold2"]); pk.pillow(q, (0, -84, 97), (6, 3, 4), M["gold2"], ch=0.4)

EYE_X, EYE_Z = 27, 150
HT = ((100, -66, -6, 32), (116, -84, 12, 46), (130, -92, 20, 54), (148, -94, 22, 57), (164, -92, 22, 57), (178, -86, 18, 54), (192, -72, 10, 46), (202, -56, 0, 34))
def _head():
    q, d = part("Head", (0, -40, 110), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = 104 + i * 14; front = math.sin(math.radians(a)) < -0.5
        if z > 176: return wool(i, j, True)
        return M["face" if (i + j) % 4 else "face2"] if front or z < 160 else wool(i, j)
    R = pk.zbody(q, HT, mat, ex=0.62, seed=8, top="wool_l")
    pk.puffs(q, [pk.zsurf(HT, z, a, -1) for z in (178, 187, 196) for a in range(0, 360, 20)] + [pk.zsurf(HT, z, a, 2) for z in range(126, 176, 9) for a in range(15, 170, 15)] + [((x, y, 205), (0, 0, 1)) for x, y in ((0, -40), (-20, -30), (20, -30), (0, -20), (-14, -56), (14, -56))], (6, 9), ("wool", "wool_l", "wool_d"), 7)
    for x, y, z, r in ((0, -44, 206, 16), (-24, -54, 200, 12), (24, -54, 200, 12), (-30, -24, 204, 12), (30, -24, 204, 12), (0, -16, 208, 13), (-40, -72, 190, 10), (40, -72, 190, 10)):      # wool cap
        pk.pillow(q, (x, y, z), (r, r, r * 0.7), M["wool_l" if (x + z) % 3 else "wool"], (x / 60, (y + 40) / 60, 1), (0, 1, 0))
    pk.pillow(q, (0, -94, 128), (22, 10, 14), lambda j: M["face" if j % 3 else "face2"])                                                 # muzzle
    pk.pillow(q, (0, -104, 136), (7, 3, 4.5), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -104.6, 131), (0, -104.4, 127), (s * 5, -104, 123.5), (s * 10, -103, 125), (s * 14, -101, 128)], 1.8, 1.4, key="dark")
        pk.pillow(q, (s * 40, -88, 132), (7, 2.5, 4), M["blush"], (s * 0.3, -1, 0))
        E = pk.eye(q, (s * EYE_X, -94.5, EYE_Z), (s * 0.3, -1, 0), 12, 15, ("rim", "eye", "rim", "shine"))
    # flower crown on the wool cap (big pink flower on its LEFT = image right in FRONT)
    pk.wreath(q, (0, -42), 54, 56, 190, tilt=-8, step=12, w=18, L=26, a0=0, a1=360, seed=9,
              flowers=((302, "pink", 26), (238, "pink", 26), (270, "petal", 13), (192, "pink", 18), (348, "pink", 18), (20, "petal", 11), (160, "petal", 11), (90, "pink", 22), (55, "petal", 11), (125, "petal", 11)))
    pk.flower(q, (-28, 10, 202), (-0.3, 0.6, 0.8), 14, "pink", 0.4); pk.flower(q, (30, 14, 200), (0.3, 0.6, 0.8), 13, "pink", 1.1)

def _ears():
    """Thick floppy block ears, drooping slightly, peach rim + deep pink inner facing the front (details-wiese DETAIL A)."""
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 54, -44, 156), "Head")
        A, B = p3(s * 48, -46, 160), p3(s * 84, -52, 124); n = V((0, -1, 0.2)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.2, 0.3
        prof = ((0.0, 0.6), (0.18, 0.86), (0.45, 1.0), (0.7, 1.0), (0.88, 0.86), (1.0, 0.55))
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in prof], lambda j: M["ear" if j in (3, 4) else "ear2" if j == 0 else "face"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.03, T / 2 + 0.012) for k, f in ((0.25, 0.5), (0.45, 0.68), (0.7, 0.68), (0.86, 0.5), (0.95, 0.3))], lambda j: M["pink" if j in (3, 4) else "pink2"])

STEPS = [("body", _body), ("head", _head), ("neck", _neck), ("ears", _ears)]
pk.main("Bluetenlamm", "wiese", 1, COL, FUR, STEPS, HERE, passform=True, light=1.1,
        shots=[((0, -30, 180), 180, 18, 210), ((0, -82, 84), 0, 5, 140)])     # A: Kopf mit Kranz + Ohren von hinten, B: Glocke + Halskranz von vorne
