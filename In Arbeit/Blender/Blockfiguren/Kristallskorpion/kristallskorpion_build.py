"""Kristallskorpion - crystal scorpion, built with the blocky-figure skills (/blockfigur) from Konzept/kristallskorpion_konzept.webp, plate from
Konzept/kristallskorpion_platte_konzept.webp. Third version (2026-12): everything measured in sheet pixels, cut crystals, armoured blocks, jointed legs.

Headless: blender -b --factory-startup --python kristallskorpion_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
import leg_rig; importlib.reload(leg_rig)
bk.WELD = True
from mathutils import Vector

NAME = "Kristallskorpion"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# creature, stands on a round plate. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view), y = column of the side view minus 650 (tilt of the sheet
# camera taken out: row + 0.167 * y, column -+ 0.2 * x), z = row (413 = floor)
# PARTS LIST: head: forehead V plate, 2 brow plates, 2 eyes (halo, white core), magenta nose, 2 small magenta fangs, 2 dark fangs, 2 big two-tone fangs, chin,
#   crown of 1 + 2 small crystals, 2 cheek blocks with light cracks; body: 5 armour courses, raised middle plates, 12 back crystals, back column of plates;
#   2 claw arms (upper arm, forearm, palm, 3 outer armour plates, glowing crystal plate), 2 fingers each (armour box + curved crystal blade);
#   6 legs (top view + 3/4: 3 per side) x hip block, thigh, knee block + crystal, shank, crystal foot + shard; tail: 7 segments (box, side plates,
#   outer plate, 4 studs each) with crystals on the outer edge, bulb with a crystal collar, big glowing stinger
PLAN = {"category": "creature", "preset": "void"}
COL = dict(main="#3A2A57", up="#5A437F", dark="#20162F", edge="#745A9E", shade="#432C62", stud="#6C5494")
LIGHT = 2.3
TOP = plates.TOP_Z
M, P, D, C, PL = {}, {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, (413 - z) / 100 + TOP))

def part(key, pivot, parent=None, **k):
    """Blocks + decals (glow marks: no outline, no bevel) + crystals (violet outline, light edges), all turn around the same joint."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); C[key] = bp.FPart(f"{NAME}_{key}_Crystal", p3(*pivot), q); return q, D[key], C[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.5) for k in COL}, ink=bk.stud_mat(f"{NAME}_Core", h("#07040F"), studs=False, rough=0.9))
    for k in ("ink", "main", "up", "dark", "shade"): bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.0 if k == "ink" else 0.05
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); bk._principled(m).inputs['Roughness'].default_value = 0.35; bk._principled(m).inputs["Specular IOR Level"].default_value = 0.2
    for k, hx, e in (("pale", "#E27CFF", 0.6), ("rim", "#BC48FF", 0.6), ("mid2", "#A01CFF", 0.6), ("mid", "#8610EE", 0.6), ("deep2", "#6008C8", 0.5), ("deep", "#40048E", 0.45), ("mag", "#C808F4", 0.65), ("hot", "#F814E8", 0.7),
                     ("fine", "#F4B8FF", 0.6), ("white", "#FFD8FF", 1.5), ("eye", "#FF10E0", 1.6), ("core", "#FFE8FF", 2.2), ("crack", "#FF28F0", 1.4), ("halo", "#7A08C0", 0.6)): glow(k, hx, e)
    for k, hx, e in (("s_pale", "#FF58F8", 0.7), ("s_rim", "#F41CE8", 0.65), ("s_hot", "#E400DC", 0.62), ("s_mag", "#B400E4", 0.6), ("s_mid", "#7C08DC", 0.55), ("s_white", "#FFC8FF", 1.0)): glow(k, hx, e)      # stinger: own materials, it charges

# ---------------------------------------------------------------- shared shapes
GEM = bp.GEM
GEMD = (("shade", "shade", "dark", "dark", "shade", "shade"), ("deep", "shade", "dark", "shade", "up", "up"))     # dark fangs
GEMV = (("mag", "mid", "deep2", "deep", "mid", "mag"), ("mid2", "mid", "deep2", "mid", "rim", "pale"))            # magenta foot
def cut(q, base, tip, w, n=(0, -1, 0.2), cols=GEM, **k): bp.cut(q, p3(*base), p3(*tip), w / 100, n, M, cols, **k)
def blade(q, pts, w, th, n, cols=bp.BLADE, **k): bp.claw(q, [p3(*p) for p in pts], w / 100, th / 100, n, M, cols, **k)
def studs(q, o, u, s, f, lu, ls, mat="stud", r=2.6, h=1.6):
    """Four flat studs in the corners of a face: centre o, directions u / s, half distances in pixels."""
    for a in (-1, 1):
        for b in (-1, 1):
            c = o + u * a * lu / 100 + s * b * ls / 100; k = [c + (u * x + s * y) * r / 100 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(q, [x - f * 0.02 for x in k], [x + f * h / 100 for x in k], M[mat])
def blk(q, a, b, front, w, t, mat="main", w1=None, t1=None, ch=0.16, st=None, sides=False):
    """Armour block a -> b (pixels), w x t, studs on the front (and on both sides)."""
    a, b = p3(*a), p3(*b); w1, t1 = w1 or w, t1 or t; bp.chunk(q, a, b, front, w / 100, t / 100, w1 / 100, t1 / 100, M[mat], ch=ch)
    if st is None: return
    u = (b - a).normalized(); f = V(front); f = (f - u * f.dot(u)).normalized(); s = u.cross(f); L = (b - a).length * 50; o = (a + b) / 2; m = min(w, t) * ch
    studs(q, o + f * (t + t1) / 400, u, s, f, L - 5, (w + w1) / 4 - m - 4)
    if sides: [studs(q, o + s * k * (w + w1) / 400, u, f, s * k, L - 5, (t + t1) / 4 - m - 4) for k in (1, -1)]
def hx(q, A, B, mat): bp.hexa(q, [p3(*x) for x in A], [p3(*x) for x in B], M[mat] if isinstance(mat, str) else mat)

# ---------------------------------------------------------------- body
BODY = ((-54, 282, 344, 44), (-22, 266, 362, 60), (18, 259, 370, 65), (58, 255, 372, 61), (92, 257, 368, 51), (122, 270, 358, 38))        # y, top row, bottom row, half width
SEC = ((1.0, 0.05), (0.97, 0.45), (0.74, 0.8), (0.34, 1.0), (-0.34, 1.0), (-0.74, 0.8), (-0.97, 0.45), (-1.0, 0.05), (-0.86, -0.6), (-0.4, -1.0), (0.4, -1.0), (0.86, -0.6))
def prof(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: t = max(0.0, (y - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return BODY[-1][1:]
def ring(y, j, k=1.0, e=0.0, cut_=0.0):
    t, b, w = prof(y); (x0, z0), (x1, z1) = SEC[j % 12], SEC[(j + 1) % 12]; x, z = x0 + (x1 - x0) * cut_, z0 + (z1 - z0) * cut_
    return p3(x * (w * k + e), y, (t + b) / 2 - z * ((b - t) / 2 * k + e))
def _body():
    b, d, c = part("Body", (0, 40, 320)); rnd = random.Random(4)
    for i, (y0, y1) in enumerate(((-46, -20), (-18, 14), (18, 50), (54, 84), (88, 114))):
        for j in range(12):
            m = "dark" if j > 7 or j in (0, 6) else "up" if j in (2, 4, 3) and (i + j) % 2 else "main"; e = rnd.uniform(-1.5, 1.5) + (2.5 if j == 3 else 0); g = 0.02; s = 4 if j % 2 else 0
            bp.hexa(b, [ring(y0, j, 0.8, 0, g), ring(y1, j, 0.8, 0, g), ring(y1, j, 0.8, 0, 1 - g), ring(y0, j, 0.8, 0, 1 - g)],
                    [ring(y0 + 2, j, 1, e - 3, 0.05), ring(y1 + s * 0.5, j, 1, e + 3, 0.05), ring(y1 + s * 0.5, j, 1, e + 3, 0.95), ring(y0 + 2, j, 1, e - 3, 0.95)], M[m])
            if j in (1, 2, 4, 5) and i:
                F = [ring(y, j, 1, e + 0.4, x) for y, x in ((y0 + 8, 0.25), (y1 - 5, 0.25), (y1 - 5, 0.75), (y0 + 8, 0.75))]; n = (F[1] - F[0]).cross(F[3] - F[0]).normalized(); n = n if n.z > 0 else -n
                for p in (F[0], F[2]): u = (F[1] - F[0]).normalized(); v = n.cross(u); k = [p + (u * x + v * y) * 0.026 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(b, [x - n * 0.03 for x in k], [x + n * 0.016 for x in k], M["stud"])
    bp.loft(b, [[ring(y, j, 0.86) for j in range(12)] for y in (-54, -22, 18, 58, 92, 110)], M["ink"])
    blk(b, (0, -34, 263), (0, -8, 258), (0, 0, 1), 34, 16, "up"); blk(b, (0, 24, 257), (0, 48, 254), (0, 0, 1), 32, 14, "up", st="up"); blk(b, (0, 58, 253), (0, 82, 252), (0, 0, 1), 32, 14, "up", st="up")
    # back: column of plates that runs down from the tail
    for z0, z1, y0, y1, w, m in ((305, 336, 119, 121, 42, "up"), (341, 370, 119, 110, 45, "up"), (374, 388, 106, 94, 43, "shade")):
        blk(b, (0, y0 - 8, z0), (0, y1 - 8, z1), (0, 1, 0), w, 36, m, st="up" if z0 < 370 else None)
        for s in (1, -1): blk(b, (s * 29, y0 - 16, z0 - 2), (s * 29, y1 - 16, z1 + 1), (0, 1, 0), 18, 32, "main")
    for s in (1, -1): blk(b, (s * 30, 104, 282), (s * 34, 106, 312), (0, 1, 0), 26, 26, "main"); blk(b, (s * 34, 102, 315), (s * 32, 96, 344), (0, 1, 0), 26, 26, "shade")
    blk(b, (0, 108, 284), (0, 108, 302), (0, 1, 0), 44, 24, "shade"); blk(b, (0, 80, 300), (0, 70, 386), (0, 1, 0), 50, 50, "ink")
    for s in (1, -1):
        m3 = lambda x, y, z: (s * x, y, z)
        # shoulders: rough slabs on the flank, over the hips of the legs
        for a, e, w, t, m in (((58, -32, 288), (68, 2, 283), 24, 18, "main"), ((66, 6, 284), (68, 42, 281), 24, 18, "up"), ((64, 46, 282), (56, 80, 282), 24, 17, "main"), ((54, 84, 284), (42, 108, 290), 22, 16, "shade"),
                              ((70, -26, 300), (77, -2, 298), 16, 14, "shade"), ((76, 14, 298), (77, 40, 296), 15, 13, "main"), ((70, 52, 298), (62, 78, 298), 15, 13, "shade")):
            blk(b, m3(*a), m3(*e), (s * 0.5, 0, 1), w, t, m, st="up" if w == 24 else None)
        for x, y, z, sx, sy in ((54, 26, 316, 24, 24), (54, 64, 318, 24, 22), (44, 96, 324, 24, 22), (54, -22, 312, 26, 26)): blk(b, m3(x - 10, y, z), m3(x + 10, y, z - 1), (0, 0, 1), sy + 4, 32, "dark")
        # cheek block beside the head with light cracks
        blk(b, m3(46, -50, 306), m3(70, -42, 303), (0, -1, 0), 26, 22, "main"); blk(b, m3(50, -46, 288), m3(72, -38, 290), (0, -1, 0.3), 13, 22, "up"); blk(b, m3(44, -48, 326), m3(66, -40, 324), (0, -1, 0), 16, 22, "dark")
        f = lambda x, z: p3(s * x, -61 + (x - 46) * 0.33 - 0.6, z); pts = [(48, 300), (54, 305), (58, 301), (64, 304), (70, 297)]
        for (x0, z0), (x1, z1) in list(zip(pts, pts[1:])) + [((54, 305), (56, 311)), ((64, 304), (69, 307))]: bp.bar(d, f(x0, z0), f(x1, z1), (s * 0.3, -1, 0), 0.026, 0.014, M["crack"])
        # back crystals
        for a, t, w, cols in (((33, -14, 284), (49, -6, 241), 24, GEM), ((50, 24, 272), (70, 32, 222), 30, GEM), ((28, 50, 260), (38, 64, 215), 21, GEM), ((72, 26, 284), (90, 38, 249), 21, GEM), ((46, 80, 280), (64, 100, 247), 24, GEMV), ((24, 84, 258), (33, 104, 226), 15, GEM)):
            cut(c, m3(*a), m3(*t), w, (0, -1, 0.3) if a[1] < 60 else (s * 0.4, 0.5, 0.6), cols)
        cut(c, m3(30, 112, 310), m3(60, 122, 270), 24, (0, 1, 0.2)); cut(c, m3(40, 98, 300), m3(70, 108, 262), 17, (0, 1, 0.2))
    cut(c, (0, -36, 290), (0, -44, 232), 31, waist=0.45, foot=0.8); cut(c, (0, 4, 266), (0, 20, 221), 27, (0, -1, 0.3), GEMV, foot=0.8)

# ---------------------------------------------------------------- head
def _head():
    h, d, c = part("Head", (0, -44, 312), "Body"); yf = lambda x: -93 + 0.46 * abs(x)                     # front of the face at |x|
    bp.loft(h, [[p3(x * a, y, z) for x, z in ((1, 318), (0.95, 296), (0.6, 278), (-0.6, 278), (-0.95, 296), (-1, 318), (-0.7, 338), (0.7, 338))] for y, a in ((-38, 46), (-62, 44), (-74, 30))], M["dark"])
    for s in (1, -1):
        F = lambda x, z, o=0.0: (s * x, yf(x) - o, z)
        def plate(pts, t, mat, o=0.0):                                        # 4 points (x, z, lift) on the face, t thick
            hx(h, [(s * x * 0.94, yf(x) + t, z) for x, z, *e in pts], [F(x, z, o + (e[0] if e else 0)) for x, z, *e in pts], mat)
        plate(((0.3, 300, 4), (14.5, 289, 2), (13.5, 309, 4), (0.3, 320, 6)), 14, "main")                                   # forehead V
        plate(((15, 288.5, 2), (40, 277, 0), (42, 292, 3), (14, 308, 4)), 16, "up")                                         # brow over the eye
        plate(((43, 280, 0), (54, 288, -2), (54, 306, 0), (43, 303, 2)), 18, "main")                                        # temple
        hx(h, [(s * 2, -60, 290), (s * 2, -88, 298), (s * 40, -74, 276), (s * 44, -50, 274)], [(s * 2, -58, 278), (s * 4, -78, 288), (s * 37, -68, 270), (s * 40, -50, 268)], "main")   # top of the skull
        plate(((11, 315, 2), (31, 315, 2), (27, 329, -1), (13, 328, -1)), 14, "shade"); plate(((32, 315, 2), (46, 309, 1), (43, 325, -2), (28, 329, -1)), 14, "main")       # cheek under the eye
        blk(h, (s * 38, -66, 319), (s * 60, -60, 313), (0, -1, 0), 15, 15, "up", w1=4, t1=5)                               # cheek spike
        # eye: socket, halo, white core; low at the nose, high outside
        E = ((39.5, 292.5), (12, 312), (30, 314), (41, 306)); O = (31, 307)
        for mat, kk, o, q in (("ink", 1.16, 0.6, h), ("halo", 1.1, 2.0, d), ("eye", 0.94, 3.0, d), ("core", 0.62, 3.8, d)):
            f = [p3(*F(O[0] + (x - O[0]) * kk, O[1] + (z - O[1]) * kk, o)) for x, z in E]; bp.hexa(q, [p + V((0, 0.06, 0)) for p in f], f, M[mat])
        # nose: magenta V
        hx(c, [(s * 0.1, -80, 323), (s * 13, -78, 313), (s * 10, -78, 322), (s * 0.1, -80, 333)], [(s * 0.1, -101, 322), (s * 14, -91, 311.5), (s * 10, -92, 322.5), (s * 0.1, -100, 334)], "hot" if s > 0 else "mag")
        hx(d, [(0, -99, 321.5), (s * 14, -90, 311), (s * 13, -90, 314), (0, -99, 325)], [(0, -101.8, 321.5), (s * 14.3, -92, 311), (s * 13, -92, 314), (0, -101.8, 325)], "fine")
        cut(c, (s * 15, -82, 320), (s * 12, -90, 343), 12, cols=GEMV, waist=0.3, foot=0.8)
        blk(h, (s * 17, -74, 336), (s * 34, -66, 336), (0, -1, 0), 16, 18, "dark")
        # big fangs, two-tone, own joint
        q, _, g = part(f"Fang{'L' if s > 0 else 'R'}", (s * 38, -70, 324), "Head"); blk(q, (s * 33, -70, 322), (s * 42, -72, 327), (0, -1, 0), 16, 16, "dark")
        o6 = lambda *k: tuple(k); cols = (("rim", "mid2", "up"), ("mid2", "mid", "shade"), ("mid", "deep", "dark", "dark"), ("deep", "dark", "dark", "dark"), ("deep", "dark", "dark", "dark"), ("mid", "deep", "shade", "shade"))
        blade(g, ((s * 37, -74, 321), (s * 46, -81, 338), (s * 41, -87, 358), (s * 31, -91, 382)), 25, 18, (0, -1, 0.1), cols, prof=(0.62, 1.0, 0.6, 0.015))
        f = [p3(s * x, y, z) for x, y, z in ((39, -87.5, 333), (44, -90, 338), (41, -92, 343))]; [bp.bar(g, a, b, (0, -1, 0), 0.02, 0.016, M["crack"]) for a, b in zip(f, f[1:])]
    cut(c, (0, -84, 308), (0, -72, 265), 27, (0, -1, 0.2), GEMV, waist=0.46, foot=0.12, th=0.7)
    for s in (1, -1): cut(c, (s * 22, -72, 296), (s * 34, -62, 267), 18, (0, -1, 0.2), foot=0.5)
    j, _, g = part("Jaw", (0, -60, 338), "Head"); blk(j, (0, -60, 344), (0, -84, 348), (0, 0, -1), 42, 18, "dark", w1=32, t1=16); blk(j, (0, -84, 345), (0, -86, 358), (0, -1, 0), 32, 10, "main", w1=22); bp.hexa(j, [p3(-20, -50, 330), p3(20, -50, 330), p3(20, -50, 346), p3(-20, -50, 346)], [p3(-14, -82, 334), p3(14, -82, 334), p3(14, -82, 344), p3(-14, -82, 344)], M["ink"])
    for s in (1, -1): cut(g, (s * 24, -78, 340), (s * 17, -87, 371), 14, cols=GEMD, waist=0.35); cut(g, (s * 7, -86, 347), (s * 6, -90, 338), 6, cols=GEMD)

# ---------------------------------------------------------------- claws
def _claws():
    for s, side in ((1, "L"), (-1, "R")):
        m = lambda x, y, z: (s * x, y, z)
        a, d, c = part(f"Arm{side}", m(60, -24, 310), "Body")
        blk(a, m(56, -24, 312), m(88, -14, 298), (0, 0, 1), 26, 28, "main"); blk(a, m(84, -15, 300), m(112, -18, 292), (0.2 * s, 0, 1), 32, 32, "up", st="up"); blk(a, m(60, -24, 310), m(126, -26, 298), (0, 0, 1), 18, 20, "ink")
        h, d, c = part(f"Hand{side}", m(118, -26, 298), f"Arm{side}")
        blk(h, m(112, -20, 298), m(140, -44, 302), (0.1 * s, 0.1, 1), 38, 38, "main", w1=42, st="up"); blk(h, m(134, -34, 306), m(118, -78, 318), (0.15 * s, 0, 1), 54, 54, "main", w1=48, t1=46, ch=0.2)              # forearm, palm
        blk(h, m(129, -44, 284), m(112, -76, 291), (0.2 * s, 0, 1), 36, 14, "up", st="up"); blk(h, m(112, -56, 316), m(110, -86, 324), (0, 0, 1), 34, 34, "ink")
        for p, q_, w, t, mt in ((m(146, -22, 292), m(156, -48, 304), 24, 14, "up"), (m(158, -46, 304), m(162, -72, 324), 26, 14, "main"), (m(160, -70, 326), m(150, -96, 350), 27, 13, "up"), (m(152, -50, 330), m(152, -76, 350), 26, 12, "shade")):     # outer armour
            blk(h, p, q_, (s, 0, 0.3), w, t, mt, w1=w * 0.86, st="up" if mt != "shade" else None)
        # glowing crystal plates between the armour
        for q4, n, mt in (((m(146, -42, 283), m(146, -66, 290), m(132, -70, 283), m(134, -46, 277)), (s * 0.4, 0, 1), "pale"), ((m(156, -44, 296), m(158, -66, 306), m(146, -68, 291), m(147, -42, 284)), (s, 0, 0.8), "mid2")):
            n = V(n).normalized(); f = [p3(*x) for x in q4]; o = sum(f, V()) / 4; bp.hexa(c, [x - n * 0.1 for x in f], [o + (x - o) * 0.72 + n * 0.05 for x in f], M[mt])
        for x0, x1 in ((m(160, -54, 310), m(166, -62, 314)), (m(166, -62, 314), m(163, -68, 325)), (m(163, -68, 325), m(163, -78, 330)), (m(163, -78, 330), m(160, -82, 341))): bp.bar(d, p3(*x0) + V((s * 0.04, 0, 0)), p3(*x1) + V((s * 0.04, 0, 0)), (s, 0, 0.2), 0.03, 0.02, M["crack"])
        # upper (inner) finger
        u, d, c = part(f"FingU{side}", m(112, -76, 312), f"Hand{side}")
        blk(u, m(112, -78, 310), m(88, -108, 316), (0.1 * s, 0, 1), 40, 36, "main", w1=36, t1=33, st="up", sides=True); blk(u, m(107, -80, 292), m(92, -104, 298), (0, 0, 1), 24, 9, "up")
        blade(c, (m(94, -100, 314), m(80, -124, 317), m(63, -144, 333), m(50, -158, 370)), 36, 34, (-0.25 * s, -0.5, 0.8)); blade(c, (m(88, -96, 326), m(74, -114, 332), m(66, -124, 342)), 22, 20, (0, 0, 1), prof=(0.8, 1, 0.6, 0.1))
        # lower (outer) finger
        l, d, c = part(f"FingD{side}", m(138, -66, 336), f"Hand{side}")
        blk(l, m(144, -60, 332), m(128, -102, 362), (0.5 * s, 0, 1), 42, 38, "main", w1=44, t1=38, st="up", sides=True); blk(l, m(116, -72, 336), m(106, -104, 358), (-0.2 * s, 0, 1), 26, 20, "up")
        blade(c, (m(134, -90, 356), m(120, -122, 378), m(96, -150, 393), m(61, -172, 402)), 48, 36, (-0.1 * s, -0.75, 0.65)); blade(c, (m(122, -80, 342), m(110, -104, 360), m(92, -124, 374)), 26, 22, (0, 0, 1), prof=(0.8, 1, 0.6, 0.1))
        f = [p3(*x) for x in (m(120, -84, 329), m(114, -94, 337), m(118, -104, 345), m(110, -112, 352))]; [bp.bar(d, x + V((0, 0, 0.06)), y + V((0, 0, 0.06)), (0, -0.4, 1), 0.026, 0.02, M["crack"]) for x, y in zip(f, f[1:])]

# ---------------------------------------------------------------- legs: hip, mid (on the thigh), knee, ankle, tip
LEGS = (((58, 24, 314), (96, 25, 296), (130, 23, 296), (166, 26, 360), (171, 20, 413)), ((56, 64, 316), (90, 78, 300), (121, 90, 300), (149, 112, 360), (154, 116, 413)), ((46, 96, 322), (66, 124, 306), (85, 150, 306), (101, 170, 362), (104, 170, 413)))
def _legs():
    for s, side in ((1, "L"), (-1, "R")):
        for i, pts in enumerate(LEGS):
            hip, mid, knee, ank, tip = [(s * x, y, z) for x, y, z in pts]; A = [V(x) for x in (hip, mid, knee, ank, tip)]; out = V((A[3] - A[0]).to_tuple()[:2] + (0,)).normalized(); up = V((out.x * 0.15, out.y * 0.15, 1)); L = lambda a, b, t: tuple(a + (b - a) * t)
            q, d, c = part(f"Thigh{side}{i + 1}", hip, "Body"); blk(q, L(A[0], A[1], -0.1), L(A[0], A[1], 0.62), up, 25, 28, "main"); blk(q, L(A[0], A[1], 0.68), L(A[1], A[2], 0.62), up, 29, 32, "up", st="up"); blk(q, L(A[0], A[1], 0.1), knee, up, 17, 19, "ink")
            q, d, c = part(f"Shank{side}{i + 1}", knee, f"Thigh{side}{i + 1}"); f = V((out.x, out.y, 0.5))
            blk(q, L(A[2], A[3], -0.24), L(A[2], A[3], 0.24), f, 29, 31, "main", w1=30, t1=33, st="up", sides=True); blk(q, L(A[2], A[3], 0.1), L(A[2], A[3], 0.98), f, 19, 19, "ink")
            o = out * 2; blk(q, tuple(A[2] + (A[3] - A[2]) * 0.3 + o), tuple(A[2] + (A[3] - A[2]) * 0.93 + o), f, 31, 33, "main", w1=25, t1=26, st="up", sides=True)
            a = A[2] + out * 15 + (A[3] - A[2]) * 0.4; b = a + (A[3] - A[2]) * 0.62 + out * 1; blk(q, tuple(a), tuple(b), f, 19, 9, "up", w1=15, t1=7)
            g = [p3(*(a + (b - a) * t)) + V((out.x, out.y, 0)) * 0.047 + V((-out.y, out.x, 0)) * e for t, e in ((0.45, 0.02), (0.62, -0.02), (0.85, 0.01))]; [bp.bar(d, x, y, (out.x, out.y, 0.2), 0.02, 0.016, M["crack"]) for x, y in zip(g, g[1:])]
            k = A[2] + V((out.x * 4, out.y * 4, -8)); cut(c, tuple(k + V((0, 0, 4))), tuple(k + V((out.x * 15 + s * 2, out.y * 15 + 3, -29))), 22, (out.x, out.y, 0.4))
            q, d, c = part(f"Foot{side}{i + 1}", ank, f"Shank{side}{i + 1}"); n = (out.x, out.y, 0.1); e = A[4] - A[3]
            cols = (("mid2", "rim", "pale"), ("mid2", "mid", "mag"), ("deep2", "deep2", "mid"), ("deep", "deep", "deep2"), ("deep", "deep2", "mid"), ("mid", "mid2", "rim")); bulge = out * 5
            blade(c, (tuple(A[3] - e * 0.1 - out * 1), tuple(A[3] + e * 0.28 + bulge), tuple(A[3] + e * 0.62 + bulge * 0.9), tip), 25, 25, (-out.y * s, out.x * s, 0), cols, prof=(0.82, 1.0, 0.62, 0.015))
            cut(c, tuple(A[3] + out * 11 - e * 0.22), tuple(A[3] + out * 12 + e * 0.5), 12, n, waist=0.3)

# ---------------------------------------------------------------- tail: centre (y, z), axis (y, up), half length, inner / outer radius, half width
TAIL = ((104, 266, 0.75, 0.6, 17, 27, 24, 28), (131, 232, 0.5, 0.87, 17, 29, 30, 28), (143, 188, 0.07, 1.0, 18, 31, 32, 28), (134, 139, -0.42, 0.91, 17, 33, 31, 28), (108, 96, -0.8, 0.6, 18, 31, 30, 29), (66, 78, -1.0, 0.06, 19, 31, 31, 31), (29, 89, -0.94, -0.34, 14, 30, 28, 32), (-2, 113, -0.74, -0.67, 18, 27, 27, 31))
def _tail():
    prev = "Body"; J = V((0, 80, 292))
    for i, (y, z, ay, az, hl, ri, ro, w) in enumerate(TAIL):
        key = f"Tail{i + 1}" if i < 7 else "Sting"; c0 = V((0, y, z)); u = V((0, ay, -az)).normalized(); o = V((0, az, ay)).normalized()                  # pixel space: z runs down; o = outside of the arch
        a, b = c0 - u * hl, c0 + u * hl; nxt = TAIL[i + 1] if i < 7 else None; q, d, c = part(key, tuple((J + a) / 2 if i else a), prev); prev = key; ow = V((0, o.y, -o.z)); uw = V((0, u.y, -u.z)); X = V((1, 0, 0)); T = tuple
        blk(q, T(J if i else a), T(a + u * 6), (1, 0, 0), 46, 40, "dark", ch=0.2); J = b
        if i == 7: break
        mi = (ro - ri) / 2; inn = c0 - o * (ri - 18); blk(q, T(inn - u * hl), T(inn + u * hl), (1, 0, 0), 36, 2 * w, "main", w1=36, ch=0.14)                                 # inner box
        for s in (1, -1): studs(q, p3(*inn) + X * s * w / 100, uw, ow, X * s, hl - 5, 9)
        out = c0 + o * (ro - 14); k = 1.1; blk(q, T(out - u * hl * k), T(out + u * hl * k), (1, 0, 0), 25, 2 * w - 7, "shade", ch=0.2)                                         # outer course
        for s in (1, -1): blk(q, T(out - u * hl * 0.6 + X * s * (w - 3)), T(out + u * hl * 0.6 + X * s * (w - 3)), (1, 0, 0), 14, 7, "up")
        pl = c0 + o * (ro - 3); blk(q, T(pl - u * hl * 1.12), T(pl + u * hl * 1.12), T(ow), 34, 9, "up", ch=0.14, st="up")                                                        # back plate
        bl = c0 - o * (ri + 1); blk(q, T(bl - u * hl * 0.8), T(bl + u * hl * 0.8), T(-ow), 34, 5, "up", ch=0.14, st="up")
    # crystals: pairs beside the back plate (the BACK view shows the plates clean), single on the top
    for key, y, z, ty, tz, w in (("Tail1", 124, 276, 140, 250, 13), ("Tail2", 154, 246, 184, 218, 20), ("Tail3", 168, 192, 185, 150, 20), ("Tail4", 155, 133, 163, 93, 20), ("Tail5", 132, 82, 154, 70, 18), ("Tail5", 118, 74, 111, 48, 16)):
        for s in (1, -1): cut(C[key], (s * 17, y, z), (s * 21, ty, tz), w, (s, 0, 0.1), waist=0.45)
    cut(C["Tail7"], (0, 10, 76), (0, 27, 36), 30, (0, -1, 0.3), foot=0.7); [cut(C["Tail7"], (s * 20, 14, 78), (s * 26, 24, 54), 14, (s, -0.5, 0.3)) for s in (1, -1)]
    q, d, c = P["Sting"], D["Sting"], C["Sting"]
    for s in (1, -1):                                                         # bulb: plates over the crystal, violet collar
        HOOD = (("shade", "shade", "dark", "dark", "shade", "up"), ("up", "shade", "dark", "dark", "shade", "up"))
        cut(q, (s * 15, 10, 84), (s * 17, -38, 96), 30, (s * 0.35, -0.3, 1), HOOD, waist=0.5, foot=0.9, th=0.5); cut(q, (s * 27, 10, 106), (s * 29, -36, 122), 34, (s, 0, 0.2), HOOD, waist=0.45, foot=0.95, th=0.4)
        cut(c, (s * 24, -10, 118), (s * 24, -32, 148), 22, (s, 0, 0.1), (GEM[0], ("deep2", "deep2", "deep", "deep", "mid", "mid")), waist=0.4)
    blk(q, (0, 15, 98), (0, -18, 119), (0, -0.6, 0.8), 64, 52, "main", w1=58, t1=48, ch=0.22, st="up", sides=True); blk(q, (0, 12, 72), (0, -8, 86), (0, -0.6, 0.8), 30, 8, "up", st="up")
    cut(c, (0, -18, 112), (0, -20, 58), 25, (0, -1, 0.2), (("deep", "deep", "deep", "deep", "deep2", "deep2"), ("deep2", "deep", "deep", "deep2", "mid", "mid")), waist=0.4); cut(c, (0, -8, 130), (0, -16, 152), 34, (0, -1, 0), (GEM[0], GEM[0]), waist=0.35)
    cols = (("s_pale", "s_pale", "s_white"), ("s_hot", "s_rim", "s_white"), ("s_hot", "s_hot", "s_rim"), ("s_mag", "s_mag", "s_hot"), ("s_mid", "s_mid", "s_mag"), ("s_mid", "s_mag", "s_mag"), ("s_mag", "s_mid", "s_mag"), ("s_hot", "s_mag", "s_hot"))
    blade(c, ((0, -10, 101), (0, -34, 122), (0, -46, 148), (0, -51, 186)), 50, 56, (1, 0, 0), cols, prof=(0.7, 1.0, 0.62, 0.012), sec=((1, 0.22), (0.45, 0.86), (-0.4, 0.95), (-1, 0.3), (-1, -0.3), (-0.4, -0.95), (0.45, -0.86), (1, -0.22)))

STEPS = [("materials", _materials), ("body", _body), ("head", _head), ("claws", _claws), ("legs", _legs), ("tail", _tail)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    line = bk.glow_mat(f"{NAME}_CrystalOutline", (0.035, 0.0, 0.16), 1.0); line.use_backface_culling = True
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["up"], M["shade"], M["dark"]), M["edge"], width=0.009)
        if len(D[k].bm.faces): D[k].finish()
        if len(C[k].bm.faces):                                 # crystals: light cut edges + violet outline
            C[k].mats.append(M["fine"]); e = len(C[k].mats) - 1; ob = C[k].finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.01; b.angle_limit = math.radians(13); b.material = e; ob.data.materials[-1] = line
    PL.update(plates.crystal_cave(NAME, 2.28, cluster_angles=(-90, -40, 20, 90, 160, 220), mats=M)); return P

FRAMES, HIT = 180, 104
# joint angles of the tail (deg, root -> stinger), strike solved numerically: the tip lands in front of the face, the tail clears crown and back crystals
STRIKE = (25.9, 21.0, 11.7, 1.5, -7.1, -12.0, -13.6, -13.5)
WINDUP = (-7.0, -6.0, -4.0, -2.0, 2.0, 5.0, 7.0, 9.0)
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes, taps with the legs, snaps the claws twice; then it ducks, raises claws and tail and stabs at HIT - the stinger flashes and an energy
    wave runs through the plate."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians
    rot = lambda k, ax, keys, idle: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L))
    none = [(1, 0), (2, 0)]; b = P["Body"].obj                                                        # + around X = front down
    bk.drive_keys(b, "location", 2, b.location[2], [(H - 46, 0), (H - 14, 0.1), (H - 6, 0.12), (H + 1, -0.03), (H + 10, 0.0), (H + 18, 0.04), (H + 58, 0)], c, idle=(0.022, 3, 0, L))
    bk.drive_keys(b, "location", 1, b.location[1], [(H - 46, 0), (H - 14, 0.16), (H - 6, 0.18), (H + 1, -0.12), (H + 16, -0.08), (H + 60, 0)], c, idle=(0.02, 1, 1.0, L)); bk._drv(b, "location", 0, f"0.025*sin(2*pi*2*frame/{L})", c)
    rot("Body", 0, [(H - 46, 0), (H - 14, -6), (H - 6, -7), (H + 1, 3), (H + 14, 1), (H + 58, 0)], (0.7, 3, 1.2)); rot("Body", 1, none, (1.2, 2, 0.4)); rot("Body", 2, none, (1.6, 1, 0))
    rot("Head", 0, [(H - 44, 0), (H - 12, 5), (H - 5, 5), (H + 1, -6), (H + 16, -3), (H + 54, 0)], (1.2, 3, 2.2)); rot("Head", 2, none, (4.0, 1, 0.9)); rot("Jaw", 0, [(H - 20, 0), (H - 5, 3), (H, 16), (H + 14, 12), (H + 40, 0)], (2.0, 3, 0.5))
    for i, (w, k) in enumerate(zip(WINDUP, STRIKE)):
        n = f"Tail{i + 1}" if i < 7 else "Sting"; d = i * 0.4                                             # wind-up: the tip follows the root; strike: the tip opens first, so the stinger flies over the crown
        rot(n, 0, [(H - 48 + d, 0), (H - 16 + d, w), (H - 8 + (d if i < 3 else 0), w * 1.08), (H + (1 if i < 3 else -1 if i == 3 else -3), k), (H + 12, k * 0.97), (H + 22 + d, k * 0.6), (H + 58, 0)], (0.9, 2, -0.4 * i)); rot(n, 1 if i < 4 else 2, none, (1.6 if i < 4 else -1.6, 1, -0.35 * i))
    for s, e in ((1, "L"), (-1, "R")):
        rot(f"Fang{e}", 1, [(10, 0), (15, s * -9), (20, 0), (H - 6, s * -10), (H + 2, s * 8), (H + 30, 0)], (2.0 * s, 4, 0.5 * s)); p = 8 if s > 0 else 0
        rot(f"Arm{e}", 0, [(H - 46, 0), (H - 14, -13), (H - 6, -15), (H + 2, -4), (H + 16, -2), (H + 56, 0)], (1.2, 2, 0.7 * s)); rot(f"Arm{e}", 2, [(H - 46, 0), (H - 12, s * 4), (H - 5, s * 4), (H + 2, s * 2), (H + 50, 0)], (s * 1.5, 1, 0.5))
        rot(f"Hand{e}", 0, [(H - 44, 0), (H - 12, -8), (H - 5, -8), (H + 2, -3), (H + 50, 0)], (1.5, 2, 1.0 + s)); rot(f"Hand{e}", 2, none, (s * 1.5, 2, 0))
        sn = lambda v: [(14 + p, 0), (19 + p, v), (24 + p, -0.45 * v), (29 + p, v * 0.8), (35 + p, 0), (H - 32, 0), (H - 8, v * 1.2), (H, -0.5 * v), (H + 34, 0)]; rot(f"FingU{e}", 0, sn(-13), (0.8, 2, 0.4)); rot(f"FingD{e}", 2, sn(s * 10), (0.8 * s, 2, 1.4))
    for k, v, u in (("s_pale", 1.0, 0.1), ("s_rim", 0.9, 0.1), ("s_hot", 0.8, 0.08), ("s_mag", 0.7, 0.05), ("s_mid", 0.6, 0.04), ("s_white", 0.9, 0.0)): plates.glow_keys(M[k], [(H - 40, 0), (H - 8, 0.45 * v), (H + 2, v), (H + 16, 0.55 * v), (H + 50, 0)], c, u, idle=(0.06, 3, 0, L))
    for k, v, u in (("eye", 0.9, 0.05), ("crack", 1.0, 0.08), ("halo", 0.5, 0.0), ("hot", 0.5, 0.05), ("mag", 0.45, 0.05), ("mid", 0.25, 0.04), ("mid2", 0.25, 0.05)): plates.glow_keys(M[k], [(H - 34, 0), (H - 6, 0.5 * v), (H + 3, v), (H + 16, 0.6 * v), (H + 50, 0)], c, u, idle=(0.08, 3, 0.5, L))
    # legs: hips, knees; the tips stay on the floor, one leg after the other takes a small step and comes back
    legs = []; order = {"L1": 8, "R2": 18, "L3": 28, "R1": 36, "L2": 46, "R3": 54}
    for s, e in ((1, "L"), (-1, "R")):
        for i, pts in enumerate(LEGS):
            a = order[f"{e}{i + 1}"]; x, y, z = pts[4]; legs.append(dict(hip=P[f"Thigh{e}{i + 1}"], knee=P[f"Shank{e}{i + 1}"], tip=p3(s * x, y, z), path=[(1, 0, 0, 0), (a, 0, 0, 0), (a + 4, s * 0.02, -0.03, 0.12), (a + 8, s * 0.04, -0.05, 0.0), (a + 60 - 4 * i, s * 0.04, -0.05, 0.0), (a + 64 - 4 * i, s * 0.02, -0.02, 0.1), (a + 68 - 4 * i, 0, 0, 0), (L, 0, 0, 0)]))
    print("OUT leg overreach", round(leg_rig.solve_side(P["Body"], legs, L), 4))
    tl = plates.animate_crystal_cave(PL, c, L, H, feet=[g["tip"] for g in legs] + [p3(s * x, y, 402) for s in (1, -1) for x, y in ((62, -172), (100, -148))], grow=0.5, flash=0.5)
    top = [(g.pivot + V((0, 0, 0.3)), V((g.pivot.x, g.pivot.y, 0)).normalized() * 0.5 + V((0, 0, 1))) for g, _ in PL["clusters"]]; plates.snow_puff(NAME, "Splinter", top, H + 19, c, M["mid2"], n=24, spread=0.35, reach=0.7, seed=5, drop=0.5, stagger=6, size=(0.04, 0.1))
    hit = p3(0, -156, 348); plates.snow_puff(NAME, "Spark", [(hit, V((x, y, 0.7))) for x, y in ((1, -0.3), (-1, -0.3), (0.5, -1), (-0.5, -1), (0.6, 0.6), (-0.6, 0.6))], H, c, M["hot"], n=26, spread=0.5, reach=0.85, seed=9, drop=0.5, stagger=3, size=(0.03, 0.08)); return tl

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=34.0, elevation=11.0, lens=85, res=1080, margin=0.72)
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.92))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"): stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallskorpion.blend")); print("BLEND saved")

def stage_clip(res=1080):
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=34.0, elevation=13.0, lens=85, res=res, margin=0.72)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
