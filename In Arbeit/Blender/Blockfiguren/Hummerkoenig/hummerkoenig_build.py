"""Hummerkoenig - crowned lava lobster king (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/hummerkoenig_konzept.webp (4 views, top view, 5 boxes) and Konzept/hummerkoenig_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python hummerkoenig_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
bk.WELD = True
from mathutils import Vector

NAME = "Hummerkoenig"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, stands on a round lava shrine. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view, centre 203), y = column of the side
# view - 625 (minus = front), z = row (380 = ground). Plate centre y = 48.
# PARTS LIST: crown (ring, 6 arrow spikes, 2 gem peaks, 8 red gems, 5 fire crystals), 2 antennae of 18 segments, head (2 brows of 3 blocks, 2 wedge eyes,
#   beak with 2 nostrils, 4 feelers with glow rings, 4 cheek crystals), 2 shoulders (dome, zigzag band, diamond, 3 crystals, 2 gold spikes, crack),
#   2 arms of 3 rings, 2 claws (shell, zigzag band both sides, 3 rivets, hinge disc, 3 crystals, 2 cracks, 2 fingers, 4 + 3 teeth),
#   body: carapace + 4 back shells, red skirt with glow cracks, flank plates, 5 crystal sockets, chest shield with 4 glow slots + 2 gold collars,
#   8 legs (cap, upper, gold cuff with diamond, lower, red ring, foot), tail with 2 gold rings, fan of 7 blades with gold caps
PLAN = {"category": "boss", "preset": "lava"}
COL = dict(red="#C4262E", red2="#A81E28", redl="#DC3B40", deep="#7E1A22", deep2="#65141D", rock="#5E454E", rock2="#4F3841", edge="#7B5C65", dark="#2C1D25", gold="#F0A012", gold2="#FFBC2E")
LIGHT, G, Y0 = 2.0, 380 + 80, 48                              # 80 px = floor height of the plate
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (G - z) / 100))
def part(key, pivot, parent=None, **k):
    """Part + its decal part (eyes, cracks, glow panels: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", pivot if isinstance(pivot, Vector) else p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", q.pivot, q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.32 if "gold" in k else 0.5) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#12080B"), studs=False, rough=0.9))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("eye", (1.0, 0.60, 0.0), 1.3, (0.1, 0.03, 0.0)); glow("hot", (1.0, 0.45, 0.0), 1.0, (0.1, 0.03, 0.0)); glow("glow", (1.0, 0.13, 0.0), 1.0, (0.05, 0.005, 0.0)); glow("pane", (1.0, 0.19, 0.0), 0.85, (0.2, 0.03, 0.0))
    glow("cy", (1.0, 0.42, 0.0), 0.7, (0.5, 0.16, 0.0)); glow("co", (1.0, 0.17, 0.0), 0.6, (0.5, 0.08, 0.0)); glow("cm", (1.0, 0.095, 0.0), 0.55, (0.5, 0.05, 0.0)); glow("cr", (1.0, 0.045, 0.005), 0.5, (0.5, 0.03, 0.005)); glow("gem", (0.9, 0.02, 0.01), 0.4, (0.5, 0.01, 0.008))

# ---------------------------------------------------------------- shared shapes
def mir(fn):
    for s in (1, -1): fn(s, lambda x, y, z: p3(s * x, y, z))
def skin(q, R, mat, ki=0.8, g=0.006, core=0.9, closed=True, seed=1, jit=0.012, centre=None, wide=(1,)):
    """Masonry of separate chunky plates over rings of points (world) + dark core. mat(i, j); wide = plate widths in columns, picked at random."""
    rnd = random.Random(seed); c = centre or [sum(r, V()) / len(r) for r in R]; n = len(R[0])
    for i in range(len(R) - 1):
        j, end = 0, n if closed else n - 1
        if closed and len(wide) > 1: j = rnd.randint(0, 1); end += j
        while j < end:
            w = min(rnd.choice(wide), end - j); J = [(j + t) % n for t in range(w + 1)]; o = [R[i][t] for t in J] + [R[i + 1][t] for t in J[::-1]]; m = sum(o, V()) / len(o); f = 1 + rnd.uniform(-jit, jit); cc = [c[i]] * (w + 1) + [c[i + 1]] * (w + 1)
            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]
            if w == 1: bp.hexa(q, lo, hi, mat(i, j))
            else: bp.loft(q, [lo, hi], mat(i, j))
            j += w
    if core and closed: bp.loft(q, [[x + (a - x) * core for a in r] for r, x in zip(R, c)], M["dark"])
def crystal(q, a, b, r, waist=0.45, sides=6, turn=0.5, mats=("cy", "co", "co", "cr")):
    """Fire crystal: yellow foot, orange shoulder, red-orange facets at the tip."""
    d = b - a; h = d.length; d = d.normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))).normalized(); u = d.cross(s)
    ring = lambda t, k: [a + d * h * t + (s * math.cos(x) + u * math.sin(x)) * r * k for x in [2 * math.pi * (i + turn) / sides for i in range(sides)]]
    bp.loft(q, [ring(-0.08, 0.72), ring(waist * 0.5, 0.88)], lambda j: M[mats[0]] if j % 3 else M[mats[1]]); bp.loft(q, [ring(waist * 0.5, 0.88), ring(waist, 1.0)], lambda j: M[mats[0]] if j % 2 else M[mats[1]])
    bp.loft(q, [ring(waist, 1.0), ring(1.0, 0.03)], lambda j: M[mats[2]] if j % 3 == 1 else M[mats[3]] if j % 3 == 0 else M["cm"])
def spike(q, a, b, r, waist=0.4):                              # gold spike / arrow tip
    bp.gem(q, a, b - a, r, (b - a).length, [M["gold2"], M["gold"]], sides=4, turn=0.5, waist=waist)
def stud4(q, c, n, up, r, h, mats=("gold2", "gold")):
    """Flat diamond / pyramid on a surface."""
    n = n.normalized(); up = (up - n * up.dot(n)).normalized(); s = up.cross(n); o = [c + up * r, c + s * r, c - up * r, c - s * r]
    bp.loft(q, [[x - n * 0.03 for x in o], [x + n * h * 0.25 for x in o], [c + (x - c) * 0.08 + n * h for x in o]], lambda j: M[mats[j % 2]])
def beam(q, pts, w, h, mats):
    """Faceted gold trim through [(world point, normal)]; w = width on the surface, h = height, pixels; mats alternate per section."""
    R = []
    for i, (c, n) in enumerate(pts):
        u = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); n = (n - u * n.dot(u)).normalized(); s = u.cross(n)
        a = (pts[i][0] - pts[i - 1][0]).normalized() if 0 < i else u; m = 1 / max(0.62, abs(a.dot(u))); R.append([c + s * (x * w * m / 200) + n * (y * h / 100) for x, y in ((-1, -0.6), (1, -0.6), (1, 0.4), (0.62, 0.62), (-0.62, 0.62), (-1, 0.4))])
    for i, (a, b) in enumerate(zip(R, R[1:])): bp.loft(q, [a, b], M[mats[i % len(mats)]])
def crack(q, pts, w, inner=True):
    """Lava crack through [(world point, normal)]: orange bed with a thin yellow core, tapering to the end."""
    n = len(pts) - 1
    for i in range(n):
        (a, na), (b, nb) = pts[i], pts[i + 1]; k = 1 - 0.45 * i / n; m = (na + nb).normalized(); bp.bar(q, a, b, m, w * k / 100, 0.03, M["glow"])
        if inner: bp.bar(q, a + m * 0.004, b + m * 0.004, m, w * k * 0.42 / 100, 0.03, M["hot"])
def transport(F, up):
    out = []; s = None
    for i in range(len(F)):
        u = (F[min(i + 1, len(F) - 1)] - F[max(i - 1, 0)]).normalized(); s = u.cross(up) if s is None else s - u * s.dot(u); s = s.normalized(); out.append(s)
    return out
def tube(q, c, w, n, mat, fr, k=1.0, turn=0.5):
    R = []
    for i, p in enumerate(c):
        u = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); s = fr[i]; s = (s - u * s.dot(u)).normalized(); v = s.cross(u)
        R.append([p + (s * math.cos(a) + v * math.sin(a)) * (w[i] * k / 200) for a in [2 * math.pi * (j + turn) / n for j in range(n)]])
    bp.loft(q, R, mat)
def lerp(t, x):
    """Piecewise linear table [(x, a, b, ...)]."""
    if x <= t[0][0]: return t[0][1:]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: k = (x - a[0]) / (b[0] - a[0]); return tuple(p + (r - p) * k for p, r in zip(a[1:], b[1:]))
    return t[-1][1:]

# ---------------------------------------------------------------- body
BODY = ((-114, 163, 34, 240, 198), (-100, 146, 50, 262, 200), (-60, 143, 60, 286, 204), (-20, 150, 63, 293, 208), (0, 156, 63, 294, 212), (46, 166, 59, 292, 220), (86, 187, 50, 287, 231), (114, 207, 38, 283, 241), (134, 231, 26, 280, 250))      # y: top row, half width, bottom row, skirt row
def ring(y, a, k=1.0, e=0.0):
    """Body surface: a = angle (0 = its left side on the skirt row, 90 = top, 270 = belly), e = extra pixels outward."""
    T, W, B, S = lerp(BODY, y); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); up = s >= 0
    return p3(math.copysign(abs(c) ** (0.85 if up else 0.5), c) * (W * k + e), y, S - math.copysign(abs(s) ** (0.9 if up else 0.8), s) * (((S - T) if up else (B - S)) * k + e))
def surf(y, a, e=0.0):
    c = ring(y, a); n = (ring(y, a + 2) - ring(y, a - 2)).cross(ring(y + 2, a) - ring(y - 2, a)).normalized(); m = c - p3(0, y, lerp(BODY, y)[3]); n = n if n.dot(m) > 0 else -n
    return c + n * (e / 100), n
SEG = ((-108, 2, 9), (0, 49, 6), (46, 88, 5), (85, 116, 4), (113, 136, 3))      # back shells: y0, y1, extra height at the rear edge

def _body():
    q, d = part("Body", (0, 20, 235)); rk, rk2 = M["rock"], M["rock2"]
    ys = [-114, -104, -88, -72, -56, -40, -24, -8, 8, 24, 40, 56, 72, 88, 104, 120, 134]; N = 8
    L = [[ring(y, 180 + 180 * j / N, 0.94) for j in range(N + 1)] for y in ys]; C = [p3(0, y, lerp(BODY, y)[3]) for y in ys]        # flank and belly: upright dark planks
    skin(q, L, lambda i, j: rk if (i * 3 + j) % 5 else rk2, 0.8, 0.007, 0, False, 3, 0.014, C, (1, 2)); bp.loft(q, [[ring(y, 22.5 * j, 0.84) for j in range(16)] for y in ys], M["dark"])
    bp.loft(q, [[ring(-113, 22.5 * j, 0.95) for j in range(16)], [ring(-119, 22.5 * j, 0.8) for j in range(16)]], rk2)
    for k, (y0, y1, e) in enumerate(SEG):                                              # 5 overlapping back shells
        m = 3 if k == 0 else 2; n = 12 if k < 3 else 9; Y = [y0 + (y1 - y0) * i / m for i in range(m + 1)]; A = [6 + 168 * j / n for j in range(n + 1)]; h = lambda y, e=e, y0=y0, y1=y1: 1.5 + e * ((y - y0) / (y1 - y0)) ** 0.8
        skin(q, [[ring(y, a, 1, h(y)) for a in A] for y in Y], lambda i, j, k=k: rk if (i * 5 + j * 3 + k) % 4 else rk2, 0.84, 0.0045, 0, False, 10 + k, 0.012, [p3(0, y, lerp(BODY, y)[3]) for y in Y], (2, 2, 1, 3))
        rim = [ring(y1 - 0.6, a, 1, h(y1) - 1.2) for a in [4 + 172 * j / 14 for j in range(15)]]; inn = [ring(y1 - 0.6, a, 0.86) for a in [4 + 172 * j / 14 for j in range(15)]]; dy = V((0, -0.05, 0))
        for j in range(14): z = [rim[j], rim[j + 1], inn[j + 1], inn[j]]; bp.hexa(q, z, [x + dy for x in z], M["dark"])
    def side(s, f):                                                                    # red skirt with jagged lower edge and glow cracks
        for k, (y0, y1, n) in enumerate(((-104, -54, 4), (-53, -3, 4), (-2, 45, 4), (47, 84, 3), (86, 112, 2), (114, 135, 2))):
            for i in range(n):
                a, b = y0 + (y1 - y0) * i / n + 0.3, y0 + (y1 - y0) * (i + 1) / n - 0.3; S = lambda y: lerp(BODY, y)[3]; W = lambda y: lerp(BODY, y)[1]; j0, j1 = (9, 14) if (i + k) % 2 else (14, 8); u = 10 - k
                o = lambda y, r, e: f(W(y) + e, y, S(y) + r); bp.hexa(q, [o(a, -u, -12), o(b, -u, -12), o(b, j1, -12), o(a, j0, -12)], [o(a + 0.5, -u + 2, 3), o(b - 0.5, -u + 2, 3), o(b - 0.5, j1 - 2, 6), o(a + 0.5, j0 - 2, 6)], M["red"] if (i + k) % 3 else M["red2"])
            ym = (y0 + y1) / 2; w = (y1 - y0) * 0.5; g = lambda y, t: (f(lerp(BODY, y)[1] + 3 + 3 * (t + 8) / 20 + 0.6, y, lerp(BODY, y)[3] + t), V((s, 0, 0.12)))
            crack(d, [g(ym - w * 0.55, -6), g(ym - w * 0.3, 1), g(ym - w * 0.05, 9)], 4.2); crack(d, [g(ym + w * 0.62, -5), g(ym + w * 0.25, 3), g(ym - w * 0.05, 9)], 3.4)
        ex = lambda y, k: 1.5 + SEG[k][2] * max(0, (y - SEG[k][0]) / (SEG[k][1] - SEG[k][0])) ** 0.8; c = lambda k, pts, w: crack(d, [surf(y, a if s > 0 else 180 - a, ex(y, k) + 0.5) for y, a in pts], w)
        for k, yc, w in ((1, 24, 4.6), (2, 68, 4.2), (3, 101, 3.4), (4, 125, 2.6)):      # lightning crack per back shell + two branches
            j = (SEG[k][1] - SEG[k][0]) / 47; c(k, [(yc - 8 * j, 8), (yc - 3 * j, 24), (yc + 4 * j, 34), (yc - 1 * j, 48), (yc + 6 * j, 62)], w); c(k, [(yc + 4 * j, 34), (yc + 13 * j, 32), (yc + 19 * j, 37)], w * 0.6); c(k, [(yc - 3 * j, 24), (yc - 12 * j, 29), (yc - 19 * j, 26)], w * 0.6)
        c(0, [(-12, 10), (-16, 26), (-8, 36), (-14, 52), (-9, 64)], 4.4); c(0, [(-100, 40), (-96, 58), (-101, 72)], 4)
        y, a = 66, 14; p, n = surf(y, a if s > 0 else 180 - a, 5); stud4(q, p, n, V((0, 0, 1)), 0.055, 0.06)
    mir(side)
    for (y, z, ty, tz, r, b) in ((-30, 152, -24, 92, 15, 1), (28, 163, 39, 127, 12.5, 1), (67, 179, 82, 155, 10.5, 1), (99, 199, 109, 184, 8, 0), (118, 214, 126, 208, 6, 0)):      # crystals in gold sockets on the spine
        c = p3(0, y, z + 1); up = (p3(0, ty, tz) - c).normalized(); tl = V((1, 0, 0)); fw = up.cross(tl); rr = (r + 5.5) / 100; o = lambda k, h: [c + (tl * math.cos(t) + fw * math.sin(t)) * rr * k + up * h for t in [math.pi * (j + 0.5) / 4 for j in range(8)]]
        bp.loft(q, [o(0.95, -0.12), o(1.08, 0.035), o(0.82, 0.05)], lambda j: M["gold2"] if j % 2 else M["gold"]); crystal(q, c, p3(0, ty, tz), r / 100, 0.52)
        if b:
            for dx, dy, h, k in ((0.0, -0.9, 0.5, 0.55), (0.0, 0.85, 0.45, 0.5), (0.85, 0.1, 0.42, 0.45), (-0.85, 0.1, 0.42, 0.45)): v = tl * dx * r / 100 + fw * -dy * r / 100; L = (p3(0, ty, tz) - c).length; crystal(q, c + v, c + v * 1.75 + up * L * h, r * k / 100, 0.5)

def _chest():
    q, d = P["Body"], D["Body"]; K = ((222, 56, -101), (243, 58, -106), (262, 55, -108), (281, 49, -107), (300, 39, -104), (319, 26, -99), (340, 5, -92))      # row, half width, front y
    for i, ((z0, w0, y0), (z1, w1, y1)) in enumerate(zip(K, K[1:])):
        c0, c1 = min(26, w0 * 0.55), min(26, w1 * 0.55); e = 0.35
        for s in (1, -1):
            f = lambda x, y, z: p3(s * x, y, z); dk = M["rock"] if i % 2 else M["rock2"]
            bp.hexa(q, [f(c0 + e, -55, z0 + e), f(w0, -45, z0 + e), f(w1, -45, z1 - e), f(c1 + e, -55, z1 - e)], [f(c0 + e, y0, z0 + e), f(w0, y0 + 24, z0 + e), f(w1, y1 + 20, z1 - e), f(c1 + e, y1, z1 - e)], dk)
            bp.hexa(q, [f(w0 - 3, -50, z0 + e), f(w0, 5, z0 + e), f(w1, -8 * (i > 2), z1 - e), f(w1 - 3, -50, z1 - e)], [f(w0 + 1, y0 + 24, z0 + e), f(w0 + 1, -5, z0 + e), f(w1 + 1, -15, z1 - e), f(w1 + 1, y1 + 20, z1 - e)], M["rock2"])
            bp.hexa(q, [f(0.2, -70, z0 + e), f(c0 - e, -70, z0 + e), f(c1 - e, -70, z1 - e), f(0.2, -70, z1 - e)], [f(0.2, y0 - 9, z0 + e), f(c0 - e, y0 - 3, z0 + e), f(c1 - e, y1 - 3, z1 - e), f(0.2, y1 - 9, z1 - e)], M["deep"] if i % 2 else M["red2"])
    Y = lambda x, z, e=0.0: (lambda w, y: p3(x, y - 9 + abs(x) * 6 / 26 - e, z))(*lerp(K, z))
    for z, w, h in ((245, 17, 12), (264, 16, 11), (283, 14, 9.5), (301, 11, 8)):                       # 4 glowing chevron slots
        for s in (1, -1):
            for a, b, m, o in ((1.0, 0.0, "glow", 0.6), (0.82, 0.16, "hot", 1.3)): k = [(0, z + h * b * 0.5 + 2), (s * w * a, z - 3 + h * b * 0.4), (s * w * a, z + h * (1 - b * 0.6) - 4), (0, z + h * (1 - b * 0.5) + 3)]; bp.hexa(d, [Y(*x, -2) for x in k], [Y(*x, o) for x in k], M[m])
    for z0, z1 in ((232, 247), (257, 266), (275, 285), (292, 302), (310, 322)): bp.bar(d, Y(0, z0, 0.3), Y(0, z1, 0.3), V((0, -1, 0)), 0.016, 0.03, M["glow"])
    def side(s, f):
        beam(q, [(f(33, -104, 236), V((s * 0.3, -1, 0.1))), (f(54, -86, 231), V((s * 0.7, -0.7, 0.1))), (f(60, -62, 238), V((s, -0.2, 0.1)))], 11, 7, ("gold2", "gold"))      # gold collar
        n = V((s * 0.75, -0.65, 0)); g = lambda a, z: (f(*[(26 + (w - 26) * a, y + 24 * a - 1.5, z) for w, y in [lerp(K, z)]][0]), n); crack(d, [g(0.35, 245), g(0.6, 252), g(0.55, 262), g(0.85, 270)], 4); crack(d, [g(0.5, 288), g(0.75, 296)], 3)
    mir(side)

# ---------------------------------------------------------------- legs
LEGS = (((52, -12, 266), (95, -20, 302), (112, -32, 346), (118, -36, 380)), ((53, 32, 266), (105, 35, 302), (128, 36, 346), (134, 36, 380)), ((49, 73, 267), (98, 89, 302), (116, 105, 346), (121, 106, 380)), ((37, 108, 268), (78, 128, 302), (89, 149, 346), (92, 155, 380)))
def _legs():
    def side(s, f):
        for i, (h, k, r, e) in enumerate(LEGS):
            q, d = part(f"Leg{i + 1}{'L' if s > 0 else 'R'}", (s * h[0], h[1], h[2]), "Body"); H, K, R, E = [f(*x) for x in (h, k, r, e)]; out = V((s, 0.1 * (i - 1.2), 0.25)); w = 0.9 if i == 3 else 1.0; ch = lambda a, b, w0, t0, w1, t1, m, c=0.26: bp.chunk(q, a, b, out, w0 * w / 100, t0 * w / 100, w1 * w / 100, t1 * w / 100, M[m], c)
            u, v = (K - H).normalized(), (R - K).normalized(); ch(H - u * 0.16, H + u * 0.05, 34, 34, 38, 38, "deep"); ch(H + u * 0.05, H + u * 0.15, 38, 38, 33, 33, "red"); ch(H + u * 0.14, K, 29, 29, 30, 30, "rock")
            ax = (u * 0.35 + v * 0.65).normalized(); ch(K - ax * 0.135, K + ax * 0.135, 40, 38, 42, 40, "gold", 0.2); ch(K - ax * 0.15, K - ax * 0.1, 35, 33, 35, 33, "gold2", 0.2); fr = (out - ax * out.dot(ax)).normalized(); stud4(q, K + fr * 0.19 * w, fr, ax, 0.078, 0.07, ("gold", "gold2"))
            ch(K + v * 0.08, R - v * 0.03, 30, 29, 32, 31, "rock"); ch(R - v * 0.06, R + v * 0.03, 35, 34, 36, 35, "red"); z = (E - R).normalized(); ch(R + z * 0.02, R + z * 0.12, 28, 27, 28, 27, "red2"); b = V((E.x, E.y, 0.8)); ch(R + z * 0.115, b, 28, 27, 20, 19, "red" if i % 2 else "red2")
            sd = ax.cross(fr); t = v.cross(fr); cp = lambda a, o: (K + v * a + (fr - v * fr.dot(v)).normalized() * 0.156 * w + t * o, fr); crack(d, [cp(0.2, 0.03), cp(0.27, -0.02), cp(0.33, 0.03), cp(0.39, 0.0)], 2.6)
    mir(side)

# ---------------------------------------------------------------- head
HC = -134; HP = ((16, -169), (46, -143), (51, -120), (42, -98))
HR = ((136, 0.88, 0.9), (147, 1.0, 1.0), (168, 1.0, 1.0), (188, 0.94, 0.94), (207, 0.78, 0.84), (224, 0.54, 0.66), (234, 0.3, 0.42))      # row, scale x, scale y
def hring(i, k=1.0):
    z, kx, ky = HR[i]; h = [(x * kx * k, HC + (y - HC) * ky * k) for x, y in HP]; a = [(-x, y) for x, y in h[::-1]]; full = h + a; out = []
    for j, (p, n) in enumerate(zip(full, full[1:] + full[:1])): m = 2 if j in (0, 3, 6, 7) else 1; out += [(p[0] + (n[0] - p[0]) * t / m, p[1] + (n[1] - p[1]) * t / m) for t in range(m)]
    return [p3(x, y, z) for x, y in out]
def hf(x, z, e, s=1):
    """Face surface: x from the centre, row z, e = height over it (BU)."""
    (x0, y0), (x1, y1), (x2, y2), _ = HP
    if x <= x0: y, n = y0, V((0, -1, 0))
    elif x <= x1: y, n = y0 + (y1 - y0) * (x - x0) / (x1 - x0), V((0.655, -0.755, 0))
    else: y, n = y1 + (y2 - y1) * (x - x1) / (x2 - x1), V((0.95, -0.3, 0))
    return p3(s * x, y, z) + V((s * n.x, n.y, 0)) * e

def _head():
    q, d = part("Head", (0, -104, 190), "Body"); rk, rk2 = M["rock"], M["rock2"]
    skin(q, [hring(i) for i in range(len(HR))], lambda i, j: rk if (i * 3 + j) % 4 else rk2, 0.78, 0.006, 0.82, seed=5, jit=0.01, wide=(1, 2))
    T = hring(0); bp.loft(q, [[x + V((0, 0, -0.06)) for x in T], [x + V((0, 0, 0.015)) for x in T]], rk2)
    for y0, y1, z0, z1, w in ((-104, -92, 160, 226, 44), (-96, -84, 150, 232, 50)): bp.loft(P["Body"], [[p3(w * k * c, y, 190 + (z1 - z0) / 2 * k * sn) for c, sn in [(math.cos(t), math.sin(t)) for t in [math.pi * (j + 0.5) / 6 for j in range(12)]]] for y, k in ((y0, 0.92), (y1, 1.0))], M["deep"] if y0 < -100 else M["red2"])      # neck rings
    # beak
    B = ((157, 13, -172, 0), (165, 41, -180, 0), (178, 51, -186, 0), (192, 41, -187, 0), (206, 23, -184, 4), (220, 2, -178, 10)); S = []
    for z, w, y, o in B: S.append([p3(x * w / 2, yy, z) for x, yy in ((-0.28, y), (0.28, y), (0.8, y + 8), (1.0, y + 24), (0.7, -146 - o * 1.5), (-0.7, -146 - o * 1.5), (-1.0, y + 24), (-0.8, y + 8))])
    bp.loft(q, S, lambda j: M["redl"] if j == 0 else M["red"] if j in (1, 7) else M["red2"])
    def side(s, f):
        H = lambda a, e: hf(*a, e, s)
        for j in range(3): a, b = [(5.5, 168.5), (9, 169.5), (12, 173)][j], [(9, 169.5), (12, 173), (13, 176)][j]; yy = lambda z: -184.5 + max(0, 178 - z) * 0.42; bp.bar(d, f(a[0], yy(a[1]) + a[0] * 0.35, a[1]), f(b[0], yy(b[1]) + b[0] * 0.35, b[1]), V((s * 0.4, -1, 0.3)), 0.024, 0.03, M["dark"])
        # brow: red bar, its inner end dark, steep toward the beak
        U, L = [(8, 150), (19, 144), (33, 135), (46, 131)], [(9, 161), (21, 154), (36, 144.5), (48, 140)]
        for i, m in enumerate(("rock", "red", "redl")): e0, e1 = (0.15, 0.16, 0.15, 0.08)[i:i + 2]; bp.hexa(q, [H(U[i], -0.06), H(U[i + 1], -0.06), H(L[i + 1], -0.06), H(L[i], -0.06)], [H((U[i][0] + 0.4, U[i][1] + 2), e0), H((U[i + 1][0] - 0.4, U[i + 1][1] + 2), e1), H((L[i + 1][0] - 0.4, L[i + 1][1] - 1), e1), H((L[i][0] + 0.4, L[i][1] - 1), e0)], M[m])
        so = [(8, 161), (16, 172), (30, 175), (44, 168), (49, 150)]; si = [(12, 163), (19, 170), (30, 171.5), (41, 165), (43.5, 147)]      # dark lower lid
        for i in range(4): k = [so[i], so[i + 1], si[i + 1], si[i]]; bp.hexa(q, [H(a, -0.06) for a in k], [H(a, 0.065) for a in k], rk)
        k = ((12, 156), (42, 143), (42, 166), (18, 170)); bp.hexa(q, [H(a, -0.05) for a in k], [H(a, 0.012) for a in k], M["ink"])
        e = [(12, 160), (42, 143), (42, 156), (36, 167), (28, 170.5), (18, 169)]; bp.loft(d, [[H(a, 0.0) for a in e], [H(a, 0.045) for a in e]], M["glow"]); e = [(16, 160.5), (39.5, 147), (39, 156), (34, 164.5), (28, 167.5), (20, 166.5)]; bp.loft(d, [[H(a, 0.04) for a in e], [H(a, 0.056) for a in e]], M["eye"])
        # cheek crystals in red sockets
        for a, b, r in (((45, -122, 178), (68, -110, 157), 7.5), ((43, -118, 200), (69, -108, 194), 7)):
            A, B2 = f(*a), f(*b); u = (B2 - A).normalized(); tube(q, [A - u * 0.08, A + u * 0.07], [r * 2.7, r * 2.2], 6, M["red"], [V((0, 0, 1))] * 2); crystal(q, A + u * 0.03, B2, r / 100, 0.35)
        # antenna socket
        A = f(45, -131, 158); n = V((s, 0, 0)); tube(q, [A - n * 0.02, A + n * 0.1], [27, 24], 8, M["red"], [V((0, 0, 1))] * 2); stud4(q, A + n * 0.1, n, V((0, 0, 1)), 0.06, 0.05, ("co", "cy"))
    mir(side)

FEEL = {"A": ((16, -170, 180, 13), (20, -184, 190, 14), (27, -194, 204, 13.5), (29, -199, 220, 12.5), (26, -199, 238, 10), (18, -194, 254, 2)), "B": ((31, -152, 181, 13), (38, -165, 188, 14), (45, -175, 200, 13), (49, -180, 215, 12), (48, -180, 230, 9.5), (42, -176, 245, 2))}
def _feelers():
    def side(s, f):
        for key, T in FEEL.items():
            part(f"Feeler{key}{'L' if s > 0 else 'R'}", (s * T[0][0], T[0][1], T[0][2]), "Head"); q = P[f"Feeler{key}{'L' if s > 0 else 'R'}"]; F = bp.resample([f(*a[:3]) for a in T], 30); fr = transport(F, V((s, 0, 0))); W = lambda i: lerp([(j * 6, t[3]) for j, t in enumerate(T)], i)[0]
            for k in range(6):
                a, b = k * 5, k * 5 + 5; u = (F[b] - F[a]).normalized() * 0.004; m = "rock" if k == 0 else "redl" if k % 2 else "red"
                tube(q, [F[a] + u, F[a + 2], F[b] - u], [W(a) * 0.95, W(a + 2) * 1.04, W(b)], 8, M[m], [fr[a], fr[a + 2], fr[b]])
                if 0 < k < 5: t = (F[a + 1] - F[a - 1]).normalized(); tube(D[f"Feeler{key}{'L' if s > 0 else 'R'}"], [F[a] - t * 0.011, F[a] + t * 0.011], [W(a)] * 2, 8, M["hot" if k % 2 else "glow"], [fr[a]] * 2, 1.07)
    mir(side)

# ---------------------------------------------------------------- crown
CR = (48, 35, -137)                                            # half width, half depth, centre y
def cp(a, z, k=1.0, e=0.0):
    """Point on the crown ring: a = degrees from the front (positive = its left), z = row; the ring flares upward."""
    r = math.radians(a); g = 1 + (140 - z) * 0.0042; return p3((CR[0] * g * k + e) * math.sin(r), CR[2] - (CR[1] * g * k + e) * math.cos(r), z)
def _crown():
    q = P["Head"]; g, g2 = M["gold"], M["gold2"]; N = 24
    top = lambda a: 121 - 3 * (abs(((a + 15) % 60) - 30) < 8) + 1.5 * math.cos(math.radians(6 * a))
    for i in range(N):
        a, b = 15 * i, 15 * i + 15; bp.hexa(q, [cp(a, 140, 0.84), cp(b, 140, 0.84), cp(b, top(b), 0.86), cp(a, top(a), 0.86)], [cp(a, 140), cp(b, 140), cp(b, top(b)), cp(a, top(a))], g2 if i % 3 == 1 else g)
        bp.hexa(q, [cp(a, 141.5, 0.9), cp(b, 141.5, 0.9), cp(b, 136, 0.9), cp(a, 136, 0.9)], [cp(a, 141.5, 1, 1.6), cp(b, 141.5, 1, 1.6), cp(b, 136, 1, 1.6), cp(a, 136, 1, 1.6)], g)
    bp.loft(q, [[cp(30 * i, z, 0.84) for i in range(12)] for z in (138, 124)], M["deep2"])
    for a, hi, ln, k in ((36, 0, 0, 1), (-36, 0, 0, 1), (106, -2, 13, 1.1), (-106, -2, 13, 1.1), (148, 0, 0, 1), (-148, 0, 0, 1)):            # 6 points with arrow tips, red gem below each
        o = cp(a, 120) - cp(a, 120, 0); o = V((o.x, o.y, 0)).normalized(); w = 9 / 100 * k; t = V((-o.y, o.x, 0)); c = cp(a, 121, 0.95); n0 = c + V((0, 0, 0.17)) + o * ln * 0.006; sq = lambda p, h, x: [p + t * h + o * x, p - t * h + o * x, p - t * h - o * x, p + t * h - o * x]
        bp.hexa(q, sq(c - V((0, 0, 0.03)), w, 0.04), sq(n0, 0.032, 0.03), g); tip = n0 + V((0, 0, 0.27 * k)) + o * ln * 0.007; bp.gem(q, n0 - V((0, 0, 0.0)), tip - n0, 0.084 * k, (tip - n0).length, [g2, g], sides=4, turn=0.0, waist=0.3)
        stud4(q, cp(a, 130, 1), o, V((0, 0, 1)), 0.048, 0.04, ("gem", "cr"))
    for a in (0, 180):                                         # gem peaks front and back
        o = V((0, -1 if a == 0 else 1, 0)); c = cp(a, 121, 1.0); up = V((0, 0, 1)); s = V((1, 0, 0)); dm = lambda k, e: [c + up * 0.2 * k + o * e, c + s * 0.125 * k + o * e, c - up * 0.2 * k + o * e, c - s * 0.125 * k + o * e]
        bp.loft(q, [dm(1, -0.09), dm(1, 0.045), dm(0.8, 0.075)], lambda j: g2 if j % 2 else g); bp.loft(q, [dm(0.64, 0.07), dm(0.6, 0.09), dm(0.06, 0.15)], lambda j: M["gem" if j % 2 else "cr"])
    C = lambda a, b, r, w=0.52, **k: crystal(q, p3(*a), p3(*b), r / 100, w, **k)
    C((0, -136, 126), (0, -136, 48), 17); C((20, -141, 126), (25, -143, 86), 9.5); C((-20, -141, 126), (-25, -143, 86), 9.5); C((12, -120, 126), (17, -116, 80), 9.5); C((-12, -120, 126), (-17, -116, 80), 9.5)
    C((9, -158, 126), (12, -163, 103), 6); C((-9, -158, 126), (-12, -163, 103), 6)

# ---------------------------------------------------------------- antennae
ANT = ((49, -133, 160), (47, -142, 132), (50, -143, 104), (60, -131, 82), (77, -111, 66), (102, -82, 58), (129, -51, 63), (150, -22, 80), (163, -4, 103), (171, 8, 132), (176, 15, 158), (177, 18, 182), (172, 18, 207))
def _antennae():
    n = 20
    def side(s, f):
        L = "L" if s > 0 else "R"; F = bp.resample([f(*a) for a in ANT], n * 4); fr = transport(F, V((0, 1, 0))); W = lambda i: 17.5 - 9.0 * (i / (n * 4)) ** 0.9 if i < n * 4 - 5 else 8.6 * (n * 4 - i) / 5 + 1.2
        for k, a in enumerate((0, 5, 10, 15)): c = F[a * 4]; part(f"Antenna{k + 1}{L}", c, f"Antenna{k}{L}" if k else "Head")
        for k in range(n):
            q = P[f"Antenna{min(3, k // 5) + 1}{L}"]; a, b = k * 4, k * 4 + 4; u = (F[b] - F[a]).normalized() * 0.004
            tube(q, [F[a] + u, F[a + 2], F[b] - u], [W(a) * 1.06, W(a + 2) * 1.03, W(b) * 0.94], 8, M["redl"] if k % 3 == 2 else M["red"], [fr[a], fr[a + 2], fr[b]])
            if k < n - 1: tube(q, [F[b] - u * 4, F[b] + u * 4], [W(b) * 0.8] * 2, 8, M["deep2"], [fr[b]] * 2)
    mir(side)

# ---------------------------------------------------------------- shoulders + arms
SH = (93, -48, 37, 47)                                         # centre x, y, half sizes
def _shoulders():
    def side(s, f):
        L = "L" if s > 0 else "R"; q, d = part(f"Shoulder{L}", (s * 62, -48, 190), "Body"); N = 12; g = ("gold2", "gold")
        LV = ((212, 0.86), (200, 1.0), (184, 1.0), (168, 0.84), (156, 0.52)); pt = lambda a, z, k, e=0.0: f(SH[0] + (SH[2] * k + e) * math.copysign(abs(math.cos(math.radians(a))) ** 0.8, math.cos(math.radians(a))), SH[1] + (SH[3] * k + e) * math.copysign(abs(math.sin(math.radians(a))) ** 0.8, math.sin(math.radians(a))), z)
        R = [[pt(30 * j + 15, z, k) for j in range(N)] for z, k in LV]; skin(q, R, lambda i, j: M["rock"] if (i * 5 + j * 3) % 4 else M["rock2"], 0.72, 0.005, 0.8, seed=7, jit=0.012, wide=(2, 1, 2))
        bp.loft(q, [[x + V((0, 0, -0.05)) for x in R[-1]], R[-1], [sum(R[-1], V()) / N + (x - sum(R[-1], V()) / N) * 0.6 + V((0, 0, 0.035)) for x in R[-1]]], M["rock"])
        def B(a, z):                                           # zigzag band on the lower edge
            k = lerp([(156, 0.52), (168, 0.84), (184, 1.0), (200, 1.0), (212, 0.9)], z)[0]; o = pt(a, z, k, 2.5) - f(SH[0], SH[1], z); return pt(a, z, k, 1.0), V((o.x, o.y, 0.08))
        beam(q, [B(*x) for x in ((-172, 186), (-138, 187), (-118, 195), (-92, 211), (-66, 195), (-45, 185), (-25, 194), (0, 209), (25, 194), (45, 185), (66, 195), (92, 210), (118, 195), (138, 187), (172, 186))], 13, 8.5, g)
        for a, z in ((-92, 187), (0, 183), (92, 186)): c, n = B(a, z); stud4(q, c, n + V((0, 0, 0.35)), V((0, 0, 1)), 0.075, 0.075)
        spike(q, f(75, -75, 164), f(77, -77, 115), 0.095, 0.38); spike(q, f(113, -22, 168), f(121, -18, 136), 0.075, 0.38); spike(q, f(120, -60, 183), f(134, -62, 168), 0.065, 0.35)
        crystal(q, f(99, -56, 170), f(111, -61, 125), 0.13, 0.48); crystal(q, f(86, -46, 160), f(88, -45, 137), 0.07); crystal(q, f(106, -38, 166), f(116, -35, 148), 0.07)
        def S(a, z): k = lerp([(156, 0.52), (168, 0.84), (184, 1.0), (200, 1.0)], z)[0]; o = pt(a, z, k, 2) - f(SH[0], SH[1], z); return pt(a, z, k, 0.6), V((o.x, o.y, 0.3 + 0.7 * (z < 170))).normalized()
        crack(d, [S(-128, 166), S(-122, 174), S(-130, 181), S(-124, 189)], 3.6); crack(d, [S(34, 164), S(42, 172), S(34, 179), S(40, 187)], 3.6); crack(d, [S(-62, 168), S(-56, 176), S(-60, 184)], 2.6)
        # arm: 3 rings from the shoulder to the wrist
        a = part(f"Arm{L}", (s * 92, -50, 205), f"Shoulder{L}")[0]; W0, W1 = f(94, -50, 196), C3(s, -0.80 * KC * 200, -73 * KC, -8); F = bp.resample([W0, f(110, -56, 230), f(125, -70, 256), W1], 24); fr = transport(F, V((0, 1, 0)))
        for i0, i1, w0, w1, m in ((1, 7, 50, 54, "red2"), (7, 13, 56, 52, "red"), (13, 18, 52, 50, "redl"), (18, 24, 50, 55, "red")): m1 = (i0 + i1) // 2; u = (F[i1] - F[i0]).normalized() * 0.004; tube(a, [F[i0] + u, F[m1], F[i1] - u], [w0, (w0 + w1) / 2 * 1.06, w1], 10, M[m], [fr[i0], fr[m1], fr[i1]])
        for i in (7, 13, 18): t = (F[i + 1] - F[i - 1]).normalized(); tube(a, [F[i] - t * 0.03, F[i] + t * 0.03], [45, 45], 10, M["deep2"], [fr[i]] * 2)
    mir(side)

# ---------------------------------------------------------------- claws (2-D drawing = box CLAW of the detail sheet, pixels relative to (1040, 250))
KC, TC, CC = 0.50, 36.0, (112, -171, 318)                      # scale, half thickness, centre
CN = V((0.48, -0.62, 0.62)).normalized(); CD = V((-0.60, -0.78, -0.14)); CD = (CD - CN * CD.dot(CN)).normalized(); CW = CN.cross(CD)      # normal, finger direction, width direction: seen from front, side AND top as a C
def C3(s, u, w, n):
    v = CD * u + CW * w + CN * n; return p3(s * (CC[0] + v.x), CC[1] + v.y, CC[2] - v.z)
def _claws():
    OUT = [(1196, 300), (1204, 240), (1196, 190), (1170, 145), (1120, 110), (1050, 97), (980, 106), (928, 137), (905, 175), (940, 232), (1000, 240), (1062, 258), (1095, 300), (1135, 338), (1172, 332)]; c0 = (1078, 205)
    def rho(x, y):
        dx, dy = x - c0[0], y - c0[1]; best = 1e9
        for a, b in zip(OUT, OUT[1:] + OUT[:1]):
            ex, ey = b[0] - a[0], b[1] - a[1]; det = dx * -ey + ex * dy
            if abs(det) < 1e-9: continue
            ax, ay = a[0] - c0[0], a[1] - c0[1]; t = (ax * -ey + ex * ay) / det; w = (dx * ay - dy * ax) / det
            if t > 0 and -1e-6 <= w <= 1 + 1e-6: best = min(best, t)
        return 1 / best
    LEV = ((0.0, 1.0), (0.52, 0.93), (0.85, 0.72), (1.0, 0.42)); hgt = lambda r: lerp([(0.0, 1.0)] + [(k, h) for h, k in LEV[::-1]], r)[0] * TC
    def side(s, f):
        L = "L" if s > 0 else "R"; q, d = part(f"Claw{L}", C3(s, -0.80 * KC * 200, -73 * KC, -8), f"Arm{L}"); g = ("gold2", "gold")
        E = lambda x, y, h: C3(s, -(x - 1040) * KC, (y - 250) * KC, h); nn = V((s * CN.x, CN.y, CN.z))
        def O(x, y, e=0.0, sg=1):                              # point on the shell surface + normal (sg = -1: rear side)
            r = min(0.999, rho(x, y)); h = hgt(r); dx, dy = x - c0[0], y - c0[1]; l = math.hypot(dx, dy) or 1; slope = (hgt(max(0, r - 0.04)) - hgt(min(1, r + 0.04))) / (0.08 * l / r * KC); o = E(x + dx / l, y + dy / l, 0) - E(x, y, 0); n = (nn * sg + o.normalized() * slope).normalized(); return E(x, y, sg * h) + n * (e / 100), n
        # shell of plates
        pts = [(c0[0] + (x - c0[0]), c0[1] + (y - c0[1])) for x, y in OUT]; rg = lambda k, h: [E(c0[0] + (x - c0[0]) * k, c0[1] + (y - c0[1]) * k, h) for x, y in pts]
        R = [rg(k, h * TC) for h, k in LEV[::-1]] + [rg(k, -h * TC) for h, k in LEV[1:]]; R = [R[0], R[1], R[2], R[3], R[4], R[5], R[6]]; cc = [E(*c0, 0)] * 7
        skin(q, R, lambda i, j: M["rock"] if (i * 3 + j * 5) % 4 else M["rock2"], 0.76, 0.005, 0.82, seed=9, jit=0.01, centre=cc, wide=(2, 3, 2, 1))
        for sg in (1, -1): bp.loft(q, [rg(0.45, sg * TC * 0.9), rg(0.43, sg * TC * 1.005), rg(0.2, sg * TC * 1.06)], M["rock"])
        # band, rivets, cracks on both sides; hinge disc through the claw
        Z = ((936, 132), (957, 160), (980, 192), (1014, 186), (1050, 179), (1064, 204), (1080, 229), (1106, 226), (1132, 223), (1146, 254), (1160, 290))
        for sg in (1, -1):
            for x, y in ((969, 177), (1050, 181), (1122, 226)): c, n = O(x, y, 5, sg); stud4(q, c, n, V((0, 0, 1)), 0.058, 0.08)
            crack(d, [O(x, y, 0.6, sg) for x, y in ((1130, 130), (1142, 150), (1160, 172), (1158, 196), (1170, 207), (1186, 216))], 4.6); crack(d, [O(x, y, 0.6, sg) for x, y in ((1010, 118), (1022, 136), (1016, 152), (1034, 162))], 3.2); crack(d, [O(x, y, 0.6, sg) for x, y in ((1022, 136), (1050, 133), (1066, 144))], 2.4)
            c = E(1160, 297, sg * (TC * 0.55 + 2)); n = nn * sg; e1 = (E(1170, 297, 0) - E(1160, 297, 0)).normalized(); e2 = n.cross(e1); ds = lambda r, h: [c + (e1 * math.cos(t) + e2 * math.sin(t)) * r / 100 + n * h / 100 for t in [math.pi * (j + 0.5) / 5 for j in range(10)]]
            bp.loft(q, [ds(17, -16), ds(17, 5), ds(14, 8)], lambda j: M[g[j % 2]]); bp.loft(q, [ds(9, 6), ds(9, 10.5), ds(5.5, 13)], lambda j: M[g[(j + 1) % 2]])
        ou = (E(920, 110, 0) - E(950, 150, 0)).normalized(); beam(q, [O(*z, 1.2, 1) for z in Z[:0:-1]] + [(E(929, 124, 17 * sg), (ou + nn * sg * 0.7).normalized()) for sg in (1, -1)] + [O(*z, 1.2, -1) for z in Z[1:]], 14.5, 7.5, ("gold2", "gold2", "gold", "gold"))
        for (x, y), (tx, ty), r in (((1014, 116), (1000, 46), 12.5), ((1074, 108), (1082, 10), 15.5), ((1132, 126), (1156, 64), 11.5)): crystal(q, E(x, y, 0), E(tx, ty, 0), r / 100, 0.5)
        # wrist cuff
        w = E(1200, 177, -8); u = (E(1180, 190, -6) - w).normalized(); tube(q, [w - u * 0.12, w + u * 0.02, w + u * 0.12], [57, 62, 60], 10, M["red"], [V((0, 1, 0))] * 3)
        # fingers: hexagonal sections between an outer and an inner outline point
        def finger(q, S, T, mats, teeth, tm):
            sec = lambda a, b, h: [E(*a, 0), E(a[0] * 0.72 + b[0] * 0.28, a[1] * 0.72 + b[1] * 0.28, h), E(a[0] * 0.2 + b[0] * 0.8, a[1] * 0.2 + b[1] * 0.8, h * 0.85), E(*b, h * 0.3), E(*b, -h * 0.3), E(a[0] * 0.2 + b[0] * 0.8, a[1] * 0.2 + b[1] * 0.8, -h * 0.85), E(a[0] * 0.72 + b[0] * 0.28, a[1] * 0.72 + b[1] * 0.28, -h)]
            R = [sec(a, b, h) for (a, b), h in zip(S, T)]
            for i in range(len(R) - 1):
                c, e = sum(R[i], V()) / 7, sum(R[i + 1], V()) / 7; v = (e - c).normalized() * 0.004; bp.loft(q, [[x + v for x in R[i]], [x - v for x in R[i + 1]]], (lambda j, i=i: M[mats[i][j % 2]]))
            for a, b, t, h in teeth:
                base = [E(*a, h), E(*b, h), E(*b, -h), E(*a, -h)]; o = E(*t, 0); bp.loft(q, [base, [o + (x - o) * 0.05 for x in base]], M[tm])
        finger(q, [((918, 138), (966, 238)), ((892, 172), (930, 246)), ((868, 215), (905, 256)), ((858, 256), (886, 283)), ((874, 320), (876, 318))], (27, 24, 20, 14, 1), (("red2", "deep"), ("red", "red2"), ("redl", "red"), ("redl", "red")),
               (((892, 262), (916, 246), (920, 284), 7), ((928, 240), (968, 236), (954, 266), 8), ((974, 236), (1012, 238), (998, 259), 8), ((1018, 240), (1056, 252), (1034, 262), 7)), "red2")
        c, n = O(936, 178, 1, 1); crystal(q, E(912, 178, 8), E(884, 152, 14), 0.06); crack(d, [(E(925, 192, 22.5), nn), (E(938, 203, 22.8), nn), (E(956, 196, 23.2), nn)], 4)
        q2 = part(f"Finger{L}", E(1160, 297, 0), f"Claw{L}")[0]
        finger(q2, [((1168, 326), (1092, 262)), ((1118, 358), (1058, 276)), ((1066, 381), (1030, 296)), ((1005, 390), (985, 323)), ((948, 374), (944, 340)), ((900, 342), (901, 340))], (26, 27, 25, 20, 13, 1), (("rock", "rock2"), ("red2", "deep"), ("red", "red2"), ("redl", "red"), ("redl", "red")),
               (((1048, 285), (1006, 312), (1020, 264), 10), ((1006, 310), (966, 332), (988, 290), 9), ((966, 330), (930, 342), (950, 311), 7)), "redl")
    mir(side)

# ---------------------------------------------------------------- tail + fan
FAN = ((0, 103, 40), (41, 97, 52), (-41, 97, 52), (81, 99, 78), (-81, 99, 78), (124, 94, 62), (-124, 94, 62)); FY, FZ = 150, 263      # angle from the top, radius, depth of the tip
def _tail():
    q, d = part("Tail", (0, 130, 256), "Body"); oc = lambda y, z, r, k=1.0: [p3(r * k * math.cos(t), y, z + r * k * math.sin(t)) for t in [math.pi * (j + 0.5) / 6 for j in range(12)]]
    for a, b, m in (((126, 255, 27), (136, 257, 26), "rock"), ((136, 257, 25), (145, 260, 23.5), "rock2"), ((145, 260, 23), (156, 263, 21), "rock")): bp.loft(q, [oc(*a), oc(*b)], M[m])
    for y, z, r in ((136, 257, 28), (147, 260.5, 25.5)): bp.loft(q, [oc(y - 2.6, z, r), oc(y + 2.6, z, r)], lambda j: M["gold2"] if j % 3 == 0 else M["gold"])
    f, fd = part("Fan", (0, FY, FZ), "Tail"); bp.loft(f, [oc(152, FZ, 19), oc(163, FZ, 19), oc(168, FZ, 13)], M["rock"])
    def B(i):
        a, r, dp = FAN[i]; t = math.radians(a); e = V((math.sin(t), 0, math.cos(t))); A = p3(0, FY + 2, FZ) + e * 0.16; T = p3(0, FY + dp, FZ) + e * (r / 100); u = (T - A); s = V((math.cos(t), 0, -math.sin(t))); n = s.cross(u).normalized(); return A, u, s, n if n.dot(e) > 0 else -n
    ang = sorted(range(7), key=lambda i: FAN[i][0])
    for i in range(7):
        A, u, s, n = B(i); w = 23.5 / 100; Lp = lambda x, y, h: A + u * y + s * (x * w) + n * (h / 100)
        OU = [(-0.3, 0.0), (0.3, 0.0), (1.0, 0.82), (0.62, 0.97), (-0.62, 0.97), (-1.0, 0.82)]; IN = [(-0.13, 0.1), (0.13, 0.1), (0.68, 0.78), (0.42, 0.87), (-0.42, 0.87), (-0.68, 0.78)]
        for j in range(6): k = (j + 1) % 6; z = [OU[j], OU[k], IN[k], IN[j]]; bp.hexa(f, [Lp(*a, -4.5) for a in z], [Lp(*a, 4.5) for a in z], M["red"] if j % 2 else M["redl"])
        bp.loft(f, [[Lp(*a, -1.5) for a in IN], [Lp(*a, 1.5) for a in IN]], M["deep"])
        for sg in (1, -1):                                     # glowing panel on both faces, yellow toward the root
            bp.loft(fd, [[Lp(x * 0.98, y, 0) for x, y in IN], [Lp(x * 0.98, y, sg * 2.4) for x, y in IN]], M["pane"]); H = [(-0.1, 0.13), (0.1, 0.13), (0.3, 0.52), (0.0, 0.66), (-0.3, 0.46)]; bp.loft(fd, [[Lp(*a, 0) for a in H], [Lp(*a, sg * 3.0) for a in H]], M["hot"])
        z = [(-0.62, 0.95), (0.0, 0.83), (0.62, 0.95), (0.0, 1.09)]; c = Lp(0, 0.95, 0)
        for sg in (1, -1): bp.loft(f, [[Lp(*a, 0) for a in z], [Lp(*a, sg * 5.5) for a in z], [c + (Lp(*a, 0) - c) * 0.08 + n * sg * 0.11 for a in z]], lambda j: M["gold2" if j % 2 else "gold"])
    for i, j in zip(ang, ang[1:]):                             # dark web between the blades
        (A, u, s, n), (A2, u2, s2, n2) = B(i), B(j); z = [A + s * 0.05, A + u * 0.72 + s * 0.19, A2 + u2 * 0.72 - s2 * 0.19, A2 - s2 * 0.05]; bp.hexa(f, [x - V((0, 0.03, 0)) for x in z], [x + V((0, 0.01, 0)) for x in z], M["rock2"])

STEPS = [("materials", _materials), ("body", _body), ("chest", _chest), ("legs", _legs), ("head", _head), ("feelers", _feelers), ("crown", _crown), ("antennae", _antennae), ("shoulders + arms", _shoulders), ("claws", _claws), ("tail + fan", _tail)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["rock"], M["rock2"]), M["edge"], 0.006)
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.lava_shrine(NAME, 1.72))
    return P

FRAMES, HIT, REAR, OPEN = 180, 104, 5.0, 1                     # OPEN = sign that opens the finger
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes, antennae and fan sway; the left claw snaps, then the right one, both rise wide open and slam shut at HIT - the shrine erupts."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; b = P["Body"].obj; none = [(1, 0), (2, 0)]
    rot = lambda k, ax, keys, idle=None: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L) if idle else None)
    # body: rises before the blow; the legs get the opposite move, so the feet stay planted
    th = [(H - 50, 0), (H - 22, -REAR), (H - 9, -REAR), (H, 1.6), (H + 26, 0)]; lift = [(H - 50, 0), (H - 22, 0.05), (H - 9, 0.05), (H, -0.05), (H + 26, 0)]
    rot("Body", 0, th); bk.drive_keys(b, "location", 2, b.location[2], lift, c, idle=(0.016, 2, 0, L)); bk.drive_keys(b, "location", 0, 0.0, none, c, idle=(0.018, 1, 0.5, L))
    for k in [f"Leg{i}{s}" for i in (1, 2, 3, 4) for s in "LR"]:
        o = P[k].obj; y, z = o.location[1], o.location[2]; rot(k, 0, [(f, -v) for f, v in th]); bk.drive_keys(o, "location", 0, o.location[0], none, c, idle=(-0.018, 1, 0.5, L))
        bk.drive_keys(o, "location", 1, y, [(f, z * r(v)) for f, v in th], c); bk.drive_keys(o, "location", 2, z, [(f, -y * r(v) - u) for (f, v), (_, u) in zip(th, lift)], c, idle=(-0.016, 2, 0, L))
    rot("Head", 0, [(H - 46, 0), (H - 20, -5), (H - 9, -5), (H + 1, 6), (H + 12, -2), (H + 32, 0)], (1.2, 2, 1.0)); rot("Head", 2, [(6, 0), (18, 8), (30, 8), (44, -8), (56, -8), (68, 0)], (1.2, 1, 1.2)); rot("Head", 1, none, (1.0, 1, 2.4))
    for s, t0, v in (("L", 14, 1), ("R", 40, -1)):
        rot(f"Shoulder{s}", 0, [(t0 - 6, 0), (t0 + 8, -9), (t0 + 13, -9), (t0 + 30, 0)], (0.9, 2, 0.5 + 0.6 * v)); rot(f"Shoulder{s}", 2, [(t0 - 6, 0), (t0 + 5, 11 * v), (t0 + 15, 11 * v), (t0 + 30, 0)]); rot(f"Arm{s}", 0, [(H - 52, 0), (H - 20, -50), (H - 9, -54), (H, 1), (H + 8, -3), (H + 28, 0)], (1.0, 1, 0.8 * v))
        rot(f"Arm{s}", 2, [(H - 52, 0), (H - 20, 16 * v), (H - 9, 16 * v), (H, 0)], (1.1 * v, 2, 1.4)); rot(f"Claw{s}", 0, [(H - 46, 0), (H - 18, -20), (H - 8, -24), (H + 1, 1), (H + 10, -2), (H + 30, 0)], (1.6, 2, 2.0))
        o = P[f"Finger{s}"].obj; o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (0, v * CN.x, CN.y, CN.z)      # the finger turns round its hinge
        bk.drive_keys(o, "rotation_axis_angle", 0, 0.0, [(f, r(x) * v * OPEN) for f, x in ((t0 - 2, 0), (t0 + 9, 24), (t0 + 14, 0), (H - 44, 0), (H - 18, 27), (H - 4, 27), (H, 0))], c)
        for k, (kx, ky) in enumerate(((2.0, 2.2), (2.6, 3.0), (3.2, 3.6), (3.8, 4.2))):      # antennae: wave from the root to the tip, whip at the blow
            e = 3 * k; rot(f"Antenna{k + 1}{s}", 0, [(H - 44 + e, 0), (H - 12 + e, 3.5), (H + 2 + e, -5), (H + 12 + e, 4), (H + 22 + e, -1.5), (H + 40 + e, 0)], (kx, 2, 0.6 - 0.8 * k + 0.5 * v)); rot(f"Antenna{k + 1}{s}", 1, none, (ky * v, 1, 1.2 - 0.8 * k))
        for j, f in enumerate("AB"): rot(f"Feeler{f}{s}", 0, [(H - 30, 0), (H - 12, -7), (H + 3, 8), (H + 14, -3), (H + 32, 0)], (3.2, 3, 1.1 * j + 0.8 * v)); rot(f"Feeler{f}{s}", 1, none, (2.4 * v, 2, 0.9 * j))
    rot("Tail", 0, [(H - 48, 0), (H - 20, -7), (H - 8, -7), (H + 3, 6), (H + 14, -2), (H + 34, 0)], (1.8, 2, 0.4)); rot("Tail", 2, none, (2.6, 1, 0.3)); rot("Fan", 0, [(H - 44, 0), (H - 16, -9), (H - 6, -9), (H + 5, 8), (H + 16, -3), (H + 38, 0)], (2.6, 2, -0.5)); rot("Fan", 2, none, (3.0, 1, -0.5))
    for k, v, g, d in (("eye", 0.8, 0.12, -10), ("hot", 0.7, 0.2, 2), ("glow", 1.2, 0.2, 2), ("pane", 0.8, 0.16, 8), ("cy", 0.2, 0.15, 5), ("co", 0.14, 0.3, 5), ("cm", 0.14, 0.3, 5), ("cr", 0.14, 0.3, 5)): plates.glow_keys(M[k], [(H + d - 6, 0), (H + d + 3, v), (H + d + 18, v * 0.6), (H + d + 46, 0)], c, g, idle=(0.1, 2, 0.5 * d, L))
    return plates.animate_lava_shrine(PL, c, L, H, [(C3(s, 35, 60, 0), V((s * 0.2, -0.7, 0.9))) for s in (1, -1)])

def stage_clip(res=1080):
    """Square clip with room for the raised claws."""
    import bpy
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=26.0, elevation=9.0, lens=85, res=res, margin=0.85); cam = bpy.context.scene.camera.data; cam.shift_x, cam.shift_y = -0.055, 0.01

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=26.0, elevation=9.0, lens=85, res=1080, margin=0.8)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hummerkoenig.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
