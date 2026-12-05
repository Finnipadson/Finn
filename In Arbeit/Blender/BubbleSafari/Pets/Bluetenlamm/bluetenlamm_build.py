"""Bluetenlamm - Bubble-Safari-Pet (Wiese), Blockfiguren-Bauweise wie der Wiesenhase, nach ansichten-wiese.webp Zeile 2. KEINE Plattform.
Headless: blender -b --factory-startup --python bluetenlamm_build.py -- <ABS Renders> [sheet|still|all]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part, lf
# PLAN (sheet px): stands on 4 legs, faces -Y. body y -66..96, z 46..108, x +-56; head z 104..208, face front y -92, x +-58;
#   floppy ears sideways to x +-104 at z 128..176, pink inner facing front; flower crown on the wool cap (big pink flower front-left
#   of the image = its right? no: big pink at image right = its LEFT), neck wreath with gold bell in front, garland along both sides,
#   pink flowers on the rump, small wool tail, legs wool + brown hooves.
COL = dict(wool="#F6E4DC", wool_l="#FFF3EE", wool_d="#E8CDC2", edge="#FFFFFF", face="#FBE6DC", face2="#F4D6CA", pink="#F6A3B5", pink2="#E98AA0",
           blush="#F7B3BE", hoof="#7A4A2A", hoof_l="#9A6038", nose="#E58FA0", gold="#F3C433", gold2="#D99A1C", dark="#8A5A40")
FUR = ("wool", "wool_l", "wool_d")
wool = pk.mix("wool", "wool_l", "wool_d")

BT = ((-68, 58, 96, 28), (-58, 48, 104, 40), (-38, 44, 110, 47), (-6, 42, 112, 50), (30, 42, 112, 50), (62, 44, 110, 46), (84, 50, 106, 36), (96, 58, 100, 22))
def _body():
    q, d = part("Body", (0, 10, 76))
    pk.ybody(q, BT,
             lambda i, j: wool(i, j, 4 < j < 13), n=18, front="wool", back="wool")
    rj = random.Random(5); pts = [pk.ysurf(BT, y + rj.uniform(-5, 5), a + rj.uniform(-9, 9), rj.uniform(-1, 3)) for y in range(-56, 96, 13) for a in range(-30, 215, 24)]
    pk.puffs(q, pts, (7.5, 13), ("wool", "wool_l", "wool_l", "wool_d"), 2, 0.8)
    pk.limb(q, [(0, -52, 84, 22, 18), (0, -60, 104, 20, 18), (0, -62, 118, 18, 16)], lambda j: M["wool"])          # neck into the head
    # legs: wool upper + brown hoof
    for s in (1, -1):
        for k, y in (("F", -38), ("B", 60)):
            L, _ = part(f"Leg{k}{'L' if s > 0 else 'R'}", (s * 30, y, 52), "Body")
            pk.limb(L, [(s * 30, y, 62, 17, 17), (s * 30, y, 40, 16, 16), (s * 30, y, 18, 14.5, 14.5)], lambda j: M["wool" if j % 3 else "wool_d"])
            pk.pillow(L, (s * 30, y - 1, 8), (15, 16, 8), lambda j: M["hoof_l" if j in (4, 5) else "hoof"], ch=0.25)
            pk.line(D_(L), [(s * 30, y - 17.4, 1), (s * 30, y - 17, 11)], 1.8, 1.2)
            pk.puffs(L, [((s * 30 + s * 12 * math.cos(t), y + 14 * math.sin(t), 22), (math.cos(t) * s, math.sin(t), 0)) for t in [k2 * 1.26 for k2 in range(5)]], (6, 8), ("wool_l", "wool"), 3)
    # garland along both sides + flowers on the rump
    for s in (1, -1):
        pts = []
        for i in range(8):
            y = -48 + i * 17; z = 104 - i * 2.2; x = s * (pk.lerp(((-48, 46), (0, 58), (60, 56), (90, 44)), y)[0] + 4)
            pts.append(((x, y, z + 4), (0, 1, -0.12), (s, 0, 0.5)))
        pk.tuft(q, pts, 4 + s, 11, 16)
        pk.flower(q, (s * 54, 70, 88), (s, 0.4, 0.1), 13, "pink", 0.3); pk.flower(q, (s * 56, 0, 98), (s, -0.1, 0.4), 11, "pink", 0.9)
        pk.flower(q, (s * 52, 36, 101), (s, 0, 0.5), 7, "petal", 0.2)
    pk.pillow(q, (0, 100, 88), (12, 9, 11), M["wool_l"], (0, 1, 0.3)); pk.pillow(q, (0, 104, 80), (8, 6, 8), M["wool"], (0, 1, 0))     # tail

def D_(q): return pk.D[[k for k, v in pk.P.items() if v is q][0]]

def _neck():
    q = pk.P["Body"]
    pk.wreath(q, (0, -48), 44, 34, 90, tilt=10, step=18, w=12, L=17, flowers=((210, "pink", 12), (330, "pink", 12), (250, "petal", 7), (290, "petal", 7), (140, "pink", 10), (40, "pink", 10)), seed=6)
    # gold bell in front
    c = V((0, -86, 80)); R = lambda z, r: [p3(r * math.cos(t), -86 + r * math.sin(t), z - 12) for t in [2 * math.pi * (i + 0.5) / 10 for i in range(10)]]
    pk.bp.loft(q, [R(102, 3), R(99, 7), R(92, 9), R(84, 13), R(81, 13)], lambda j: M["gold" if j % 2 else "gold2"])
    pk.pillow(q, (0, -86, 67), (4, 4, 3), M["gold2"]); pk.pillow(q, (0, -86, 92), (4, 2.5, 3), M["gold2"])

EYE_X, EYE_Z = 27, 150
HT = ((100, -66, -6, 32), (116, -84, 12, 46), (130, -92, 24, 54), (148, -94, 30, 57), (164, -92, 32, 57), (178, -86, 30, 54), (192, -72, 22, 46), (202, -56, 10, 34))
def _head():
    q, d = part("Head", (0, -40, 110), "Body")
    def mat(i, j):
        a = pk.ang(j, 20); z = 104 + i * 14; front = math.sin(math.radians(a)) < -0.5
        if z > 176: return wool(i, j, True)
        return M["face" if (i + j) % 4 else "face2"] if front or z < 160 else wool(i, j)
    R = pk.zbody(q, HT, mat, ex=0.62, seed=8, top="wool_l")
    pk.puffs(q, [pk.zsurf(HT, z, a, -1) for z in (182, 194) for a in range(0, 360, 30)] + [((x, y, 205), (0, 0, 1)) for x, y in ((0, -40), (-20, -30), (20, -30), (0, -14), (-14, -56), (14, -56))], (9, 12), ("wool", "wool_l"), 7)
    for x, y, z, r in ((0, -44, 206, 16), (-24, -54, 200, 12), (24, -54, 200, 12), (-30, -20, 204, 12), (30, -20, 204, 12), (0, -10, 208, 13), (-40, -72, 190, 10), (40, -72, 190, 10)):      # wool cap
        pk.pillow(q, (x, y, z), (r, r, r * 0.7), M["wool_l" if (x + z) % 3 else "wool"], (x / 60, (y + 40) / 60, 1), (0, 1, 0))
    pk.pillow(q, (0, -90, 128), (22, 9, 13), lambda j: M["face"])                                                 # muzzle
    pk.pillow(q, (0, -98, 136), (6, 3, 4), M["nose"], ch=0.45)
    for s in (1, -1):
        pk.line(d, [(0, -99.6, 131), (0, -99.4, 127), (s * 5, -99, 124), (s * 10, -98.2, 125), (s * 14, -97, 128)], 1.8, 1.4)
        pk.pillow(q, (s * 40, -88, 132), (7, 2.5, 4), M["blush"], (s * 0.3, -1, 0))
        E = pk.eye(q, (s * EYE_X, -94.5, EYE_Z), (s * 0.3, -1, 0), 11, 14)
    # flower crown on the wool cap (big pink flower on its LEFT = image right in FRONT)
    pk.wreath(q, (0, -42), 50, 54, 186, tilt=-8, step=18, w=12, L=17, a0=150, a1=400, seed=9,
              flowers=((300, "pink", 17), (235, "pink", 12), (262, "petal", 8), (185, "pink", 12), (20, "pink", 11), (330, "petal", 7)))
    pk.flower(q, (-28, 10, 200), (-0.3, 0.6, 0.8), 13, "pink", 0.4); pk.flower(q, (30, 14, 198), (0.3, 0.6, 0.8), 11, "pink", 1.1)

def _ears():
    for s in (1, -1):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 54, -42, 154), "Head")
        A, B = p3(s * 50, -44, 156), p3(s * 106, -52, 142); n = V((0, -1, 0.25)); u = B - A; n = (n - u * (n.dot(u) / u.dot(u))).normalized(); sd = u.normalized().cross(n)
        W, T = 0.19, 0.08
        prof = ((0.0, 0.55), (0.15, 0.8), (0.4, 1.0), (0.65, 1.0), (0.85, 0.85), (0.96, 0.55), (1.0, 0.3))
        sec = lambda k, w, t0, t1: [A + u * k + sd * (x * w) + n * z for x, z in ((-1, t0), (1, t0), (1.04, (t0 + t1) / 2), (0.8, t1), (-0.8, t1), (-1.04, (t0 + t1) / 2))]
        pk.bp.loft(q, [sec(k, W * f, -T / 2, T / 2) for k, f in prof], lambda j: M["wool_l" if j in (3, 4) else "wool"])
        pk.bp.loft(q, [sec(k, W * f, T / 2 - 0.02, T / 2 + 0.016) for k, f in ((0.2, 0.5), (0.4, 0.66), (0.65, 0.66), (0.85, 0.5), (0.94, 0.3))], lambda j: M["pink" if j in (3, 4) else "pink2"])

STEPS = [("body", _body), ("head", _head), ("neck", _neck), ("ears", _ears)]
pk.main("Bluetenlamm", "wiese", 1, COL, FUR, STEPS, HERE)
