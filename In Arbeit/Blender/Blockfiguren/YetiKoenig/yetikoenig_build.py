"""Yeti-Koenig - roaring ice ape king, built with the blocky-figure skills (/blockfigur) from Konzept/yetikoenig_konzept.webp (views) and
Konzept/yetikoenig_details.webp (8 close-ups). Everything is measured in sheet pixels.

Headless: blender -b --factory-startup --python yetikoenig_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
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

NAME = "YetiKoenig"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# boss, knuckle stance on a round frozen plate. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = column of the FRONT view - 221, y = column of the SIDE view - 610, z = row (453 = floor)
# PARTS LIST: face: skull, flat nose with 2 nostrils, 2 slanted eyes, 2 brows of 3 blades, lip frame, upper 2 fangs + 4 teeth, lower 2 fangs + 4 teeth, tongue
#   crown: closed band, front diamond + gem, 4 prongs per side, 5 violet crystals; mane 4 rows, beard (long middle point), pale blue blades under it
#   hump: rows of fur blades, 2 x 5 ice crystals; belly of dark blocks
#   shoulder: dark cap, zigzag gold band, diamond + gem outside, 5 ice crystals; upper arm 4 rows of blades
#   forearm (turned 38 deg outwards): plum cuff, upper band with 2 horns, lower band with V, diamond + gem, 3 ice crystals, row of blades, fist 4 fingers + thumb
#   belt: plum, gold edges, front diamond + gem, 2 small diamonds, 1 clasp per hip, back diamond + gem; cloth: 1 front, 2 back, gold border and V tip
#   legs: 1 row pale blue, 3 rows white, gold ankle ring, foot with 3 toes.   7 violet gems in total (crown, 2 shoulders, 2 forearms, belt front + back).
PLAN = {"category": "boss", "preset": "abyss"}
COL = dict(fur="#DAD9EA", fur2="#C3BFDC", fur3="#EBEAF6", root="#ABA5CB", line="#2A2340", blue3="#6F9ACB", under="#7A739F", furedge="#FBFBFF", blue="#9FC4EA", blue2="#86AFDD", blueedge="#DDEEFF",
           dark="#5B5068", dark2="#4F455C", dark3="#675C76", lip="#6C617B", edge="#85799A", gold="#E5A12F", gold2="#CF8A22", goldup="#F4B440", goldedge="#FFE08E",
           plum="#7B2469", plum2="#651B56", plumedge="#B45AA0", ivory="#F4EBD8", ivory2="#E2D3B6", tongue="#C4525C", tongue2="#A43E4A", mouth="#231A28")
LIGHT = 2.45
FRAMES, HIT, BEATS = 210, 127, (61, 68, 75, 82, 89, 96)          # fists hit the floor; chest beats left, right, left ...
TOP = 0.6
M, P, D, C, G, U, F, PL = {}, {}, {}, {}, {}, {}, {}, {}
V = Vector; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

def p3(x, y, z): return V((x / 100, y / 100, (453 - z) / 100 + TOP))

def part(key, pivot, parent=None):
    """One joint = skin P + gold G + cloth U + fur F (each family has its own edge colour) + crystals C + decals D (no outline)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent)); mk = lambda n, **k: bp.FPart(f"{NAME}_{key}_{n}", p3(*pivot), q, **k)
    D[key] = mk("Print", outline=False, bevel=False); C[key] = mk("Crystal"); G[key] = mk("Gold"); U[key] = mk("Cloth"); F[key] = mk("Fur"); return q, G[key], U[key], F[key], C[key], D[key]

ICE = {"i" + k: v for k, v in dict(pale=("#C9F4FF", 0.5), rim=("#86E0FF", 0.45), mid2=("#5FCDF8", 0.42), mid=("#45BDF2", 0.4), deep2=("#2A9BE0", 0.38), deep=("#1C78C0", 0.36)).items()}
def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.46 if "gold" in k else 0.6) for k in COL}, ink=bk.stud_mat(f"{NAME}_Core", h("#0C0A14"), studs=False, rough=0.9))
    for k in COL:
        if "gold" not in k: bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.1
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); s = bk._principled(m).inputs; s['Base Color'].default_value = (*[x * base for x in c], 1); s['Roughness'].default_value = 0.35; s["Specular IOR Level"].default_value = 0.2
    for k, hx, e in (("white", "#F8DCFF", 0.8), ("pale", "#E99CFF", 0.65), ("rim", "#CF62FF", 0.6), ("mag", "#BE46FF", 0.6), ("mid2", "#AC34FA", 0.6), ("mid", "#9A24EE", 0.55), ("deep2", "#7A14D4", 0.5), ("deep", "#5C0CB0", 0.5), ("eye", "#A01CFF", 1.0), ("core", "#FBEAFF", 1.6)): glow(k, hx, e)
    for k, (hx, e) in ICE.items(): glow(k, hx, e, 0.55)

# ---------------------------------------------------------------- shared shapes
mir = lambda s, p: (s * p[0], p[1], p[2])
def hx(q, A, B, mat): bp.hexa(q, [p3(*x) for x in A], [p3(*x) for x in B], M[mat])
def blk(q, a, b, front, w, t, mat="main", w1=None, t1=None, ch=0.16): bp.chunk(q, p3(*a), p3(*b), front, w / 100, t / 100, (w1 or w) / 100, (t1 or t) / 100, M[mat], ch=ch)
def plate(q, pts, n, t, mat, bevel=0.0):
    """Flat plate: polygon (pixels) as the outer face, t pixels thick against n; a bigger polygon becomes one closed solid."""
    f = [p3(*p) for p in pts]; n = V(n).normalized(); b = [p - n * t / 100 for p in f]; c = sum(f, V()) / len(f)
    if bevel: f = [c + (p - c) * (1 - bevel) for p in f]
    bp.loft(q, [b, f], M[mat])
def ribbon(q, pts, n, w, t, mats, closed=False, gap=0.6):
    """Mitred band along a polyline: pts = pixels on the surface, n = normal (or one per point), w wide, t high; one block per section."""
    p = [p3(*x) for x in pts]; k = len(p); N = [V(x).normalized() for x in (n if isinstance(n[0], (tuple, V)) else [n] * k)]; S = []
    for i in range(k):
        a = (p[i] - p[i - 1]).normalized() if i or closed else None; b = (p[(i + 1) % k] - p[i]).normalized() if i < k - 1 or closed else None
        sa, sb = [N[i].cross(x).normalized() if x else None for x in (a, b)]; s = (sa + sb) if a and b else (sa or sb); s.normalize(); S.append(s * (w / 200 / max(0.35, s.dot(sa or sb))))
    for i in range(k if closed else k - 1):
        j = (i + 1) % k; u = (p[j] - p[i]).normalized() * gap / 200; A, B = p[i] + u, p[j] - u; m = M[mats[i % len(mats)] if isinstance(mats, (list, tuple)) else mats]
        bp.hexa(q, [A - S[i] - N[i] * t / 100, A + S[i] - N[i] * t / 100, B + S[j] - N[j] * t / 100, B - S[j] - N[j] * t / 100], [A - S[i], A + S[i], B + S[j], B - S[j]], m)
DIA = (("white", "pale", "rim"), ("pale", "rim", "mag"), ("mid2", "mag", "mid2"), ("deep", "deep2", "mid"))            # top left, top right, bottom left, bottom right
def dia(q, c, n, up, hw, hu, hd, th, free=False, cols=DIA):
    """Cut diamond of the concept: cross ridge, light top left, dark bottom right; every quarter has 3 facets. free = solid on both sides."""
    c = p3(*c); n = V(n).normalized(); up = V(up); up = (up - n * up.dot(n)).normalized(); r = up.cross(n) * hw / 100; T, B = c + up * hu / 100, c - up * hd / 100; o = c - n * 0.02
    for g in ((1, -1) if free else (1,)):
        O = c + n * (g * th / 100); R = r * g
        for cl, e, t in zip(cols, (-1, 1, -1, 1), (T, T, B, B)):
            S = c + R * e; m = (t + O + S) / 3 + n * (g * th * 0.12 / 100); f = lambda co, k: bp._face(q, bp._tf(q, co), M[k], bp._tf(q, [c if free else o])[0])
            f([t, O, m], cl[0]); f([O, S, m], cl[1]); f([S, t, m], cl[2])
    if not free: bp._face(q, bp._tf(q, [T, c + r, B, c - r]), M["deep"], bp._tf(q, [c + n])[0])
def frame(g, c, n, up, hw, hu, hd, w, t, mat="gold"):
    """Diamond frame, outer half width hw, heights hu / hd, band width w."""
    c3, n = p3(*c), V(n).normalized(); up = V(up); up = (up - n * up.dot(n)).normalized(); r = up.cross(n); q4 = lambda k: [c3 + up * (hu / 100 * k), c3 + r * (hw / 100 * k), c3 - up * (hd / 100 * k), c3 - r * (hw / 100 * k)]; o, i = q4(1.0), q4(1 - w / hw); T = n * t / 100
    for a in range(4): b = (a + 1) % 4; bp.hexa(g, [o[a] - T, o[b] - T, i[b] - T, i[a] - T], [o[a] - T * 0.35, o[b] - T * 0.35, i[b], i[a]], M[mat if a in (0, 3) else "gold2" if mat == "gold" else mat])

def blade(q, a, b, n, w, th, mats, bow=0.0, shape=((0.0, 0.5), (0.28, 0.94), (0.5, 1.0), (0.76, 0.64))):
    """Thick leaf-shaped fur blade a -> b (world): ridge in the middle, two tones, pointed end. w / th / bow in pixels, n = side the ridge faces."""
    u = (b - a).normalized(); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + 0.3 * v.y >= 0 else -v; R = []
    for x, k in (*shape, (1.0, 0.02)):
        c = a + (b - a) * x + n * (bow * 0.04 * x * (1 - x)); h = th / 100 * (0.35 + 0.65 * k) if k > 0.1 else 0.004
        R.append([c + v * (w / 200 * k), c + n * h, c - v * (w / 200 * k), c - n * h * 0.45])
    dk = {'blue': 'blue3'}.get(mats[0], 'root'); bp.shell(q, R, {k: M[k] for k in (*mats, dk)}, lambda i, j: (dk if j in (0, 3) else mats[1]) if i == 0 else mats[1] if j in (0, 3) else mats[0], (dk, mats[0]))
    R = []                                                   # dark twin behind it = ink line between overlapping blades
    for x, k in (*shape, (1.0, 0.02)): c = a + (b - a) * x + n * (bow * 0.04 * x * (1 - x) - 0.016) + u * (0.02 * x); e = w / 200 * k + 0.004; R.append([c + v * e, c + n * 0.006, c - v * e, c - n * 0.006])
    bp.shell(q, R, {'line': M['line']}, lambda i, j: 'line', ('line', 'line'))
WHITE, BLUE = (("fur3", "fur"), ("fur", "fur2"), ("fur3", "fur2"), ("fur", "fur")), (("blue", "blue2"),)
def coat(q, S, row, tones=WHITE, s=1, seed=1):
    """One row of blades on a surface S(t, angle) -> (point, outward normal): row = dict(t0, t1, n, a0, a1, lo, hi, th, off, bow, k)."""
    r = dict(a0=0.0, a1=360.0, lo=-2, hi=9, th=7, off=0.0, bow=5, k=1.0, j=0.06); r.update(row); rnd = random.Random(seed + int(r["t0"] * 997)); full = abs(r["a1"] - r["a0"]) > 359; n = r["n"]
    f = lambda v: V((v.x * s, v.y, v.z))
    for i in range(n):
        a = r["a0"] + (r["a1"] - r["a0"]) * ((i + r["off"]) / n if full else i / max(1, n - 1)); d = (r["a1"] - r["a0"]) / n / 2; e = rnd.uniform(-r["j"], r["j"]) * (r["t1"] - r["t0"])
        A, n0 = S(r["t0"], a); B, n1 = S(r["t1"] + e, a); tm = (r["t0"] + r["t1"]) / 2; w = (S(tm, a + d)[0] - S(tm, a - d)[0]).length * 122 * r["k"]; g = 2.2 * (i % 2)
        blade(q, f(A + n0 * ((r["lo"] + g) / 100)), f(B + n1 * ((r["hi"] + g) / 100)), f(n0 + n1), w, r["th"], tones[rnd.randrange(len(tones))], r["bow"])
def tube(rings):
    """Surface of a limb: rings = (x, y, z, rx, ry); t runs over the ring index, angle 0 = front (-y), 90 = outside (+x)."""
    def S(t, a):
        i = max(0, min(len(rings) - 2, int(t))); k = t - i; r = [p + (o - p) * k for p, o in zip(rings[i], rings[i + 1])]; c, d = math.sin(math.radians(a)), -math.cos(math.radians(a))
        return p3(r[0] + r[3] * c, r[1] + r[4] * d, r[2]), V((c / r[3], d / r[4], 0.0)).normalized()
    return S
def core(q, rings, mat, n=12, k=0.95, s=1):
    S = tube([(x, y, z, a * k, b * k) for x, y, z, a, b in rings]); bp.loft(q, [[V((p.x * s, p.y, p.z)) for p in [S(i, 360 * j / n)[0] for j in range(n)]] for i in range(len(rings))], M[mat])
def crystal(q, a, b, w, n, kind="", s=1, waist=0.74, foot=0.9, th=0.95):
    """Six-sided column with a pointed end, a flat facet looks to n, light side on image left."""
    a, b = p3(*mir(s, a)), p3(*mir(s, b)); u = (b - a).normalized(); n = V(mir(s, n)); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + v.y * 0.5 > 0 else -v
    cols = (("mid2", "deep2", "deep", "deep2", "deep", "rim"), ("rim", "mid", "deep2", "mid", "mid2", "pale")); cols = tuple(tuple(kind + c for c in r) for r in cols)
    k = cols if v.x + v.y * 0.5 > 0 else cols; m = n * 0.866 - v * 0.5; bp.cut(q, a, b, w / 100, m, M, k, waist=waist, foot=foot, th=th)
def band(g, P_, pts, t, mats, base=-4, grp=3):
    """Gold band on a closed surface: P_(angle, height px, outwards px) -> world; pts = (angle, upper, lower[, extra thickness])."""
    n = len(pts)
    for c, i in enumerate(range(0, n, grp)):
        L = [pts[j % n] if j < n else (pts[j - n][0] + 360, *pts[j - n][1:]) for j in range(i, min(i + grp, n) + 1)]; R = []
        for j, x in enumerate(L): a = x[0] + (0.15 if j == 0 else -0.15 if j == len(L) - 1 else 0); e = t + (x[3] if len(x) > 3 else 0); R.append([P_(a, x[2], base), P_(a, x[2], e), P_(a, x[1], e), P_(a, x[1], base)])
        bp.loft(g, R, M[mats[c % len(mats)]])
GO = ("gold", "goldup", "gold", "gold2")
def extr(q, f, poly, u0, u1, mat, ch=2.0):
    """Extruded profile: f(u, a, b) -> world, poly = (a, b) convex; the two ends are chamfered."""
    c = [sum(p[i] for p in poly) / len(poly) for i in (0, 1)]; k = lambda o, e: [f(o, c[0] + (a - c[0]) * e, c[1] + (b - c[1]) * e) for a, b in poly]; d = ch if u1 > u0 else -ch
    bp.loft(q, [k(u0, 0.93), k(u0 + d, 1), k(u1 - d, 1), k(u1, 0.93)], M[mat])

# ---------------------------------------------------------------- torso: (back point y, z), (belly point y, z), half width
SEC = (((-88, 98), (-84, 176), 50), ((-58, 80), (-76, 200), 66), ((-26, 64), (-70, 222), 82), ((12, 59), (-60, 238), 93), ((50, 68), (-46, 250), 99), ((80, 94), (-28, 262), 101), ((101, 133), (-10, 272), 99), ((112, 180), (2, 280), 93), ((115, 224), (10, 284), 84), ((109, 272), (18, 304), 75))
def S_back(t, a):
    """Surface of the hump: t = section, angle 0 = spine, +90 = left side."""
    i = max(0, min(len(SEC) - 2, int(t))); k = t - i; L = lambda p, o: p + (o - p) * k; (A, B, w), (A1, B1, w1) = SEC[i], SEC[i + 1]
    d, e, h = (L(A[0], A1[0]), L(A[1], A1[1])), (L(B[0], B1[0]), L(B[1], B1[1])), L(w, w1); r = math.radians(a); c, s = math.cos(r), math.sin(r); sx = math.copysign(abs(s) ** 0.84, s); cx = math.copysign(abs(c) ** 0.84, c)
    m = ((d[0] + e[0]) / 2, (d[1] + e[1]) / 2); v = ((d[0] - e[0]) / 2, (d[1] - e[1]) / 2); lv = math.hypot(*v); nv = V((0, v[0] / lv, -v[1] / lv))
    return p3(h * sx, m[0] + v[0] * cx, m[1] + v[1] * cx), (X * (s / h) + nv * (c / lv)).normalized()
BELLY = ((0, 8, 190, 82, 70), (0, 18, 216, 86, 72), (0, 34, 244, 82, 64), (0, 52, 270, 75, 56), (0, 62, 290, 71, 52), (0, 66, 318, 72, 50))
tilt = lambda y: 298 - 0.17 * (y - 66)
def PB(a, h, o):
    r = math.radians(a); y = 66 - (50 + o) * math.cos(r); return p3((75 + o) * math.sin(r), y, tilt(y) - h)
def _body():
    b, g, u, f, c, d = part("Body", (0, 66, 300)); R = [(p3(x, y, z), X, Y, rx / 100, ry / 100) for x, y, z, rx, ry in BELLY]; rnd = random.Random(4)
    bp.barrel(b, R, 12, lambda i, a: M[rnd.choice(("dark", "dark", "dark2", "dark3"))], M["ink"], phase=15, flare=0.02, gap=0.018, thick=0.2, seed=3, jitter=0.02)
    n = 16; bp.loft(f, [[S_back(i, 360 * j / n)[0] - S_back(i, 360 * j / n)[1] * 0.05 for j in range(n)] for i in range(len(SEC))], lambda j: M["dark2" if 4 < j < 11 else "under"])
    # fur of the hump: rows from the head to the belt, every second row has a blade on the spine
    for k in range(10, -2, -1):
        t = max(-0.45, 0.74 * k); m = 10 if k % 2 else 11; w = 84 if t < 1.4 else 98 if t < 2.9 else 116 if t < 4.5 else 112 - 7 * (t - 4.5); coat(f, S_back, dict(t0=t, t1=min(9.05, t + 1.95), n=m, a0=-w, a1=w, lo=-7, hi=18 - 0.7 * k, th=5.5, bow=5), seed=k)
    # ice crystals: 2 rows of 5
    for s in (1, -1):
        for a, b_, w in (((40, 8, 74), (45, 28, 36), 19), ((46, 50, 82), (68, 80, 38), 28), ((48, 86, 126), (78, 118, 72), 34), ((46, 110, 168), (73, 140, 122), 30), ((44, 121, 206), (66, 147, 170), 25)): crystal(c, a, b_, w, (0.35, 0.85, 0.5), "i", s, waist=0.66, foot=0.8)
    # belt: plum band with gold edges, diamonds, clasps
    st = [22.5 * i for i in range(16)]; band(u, PB, [(a, 11, -11) for a in st], 3, ("plum", "plum2"), grp=2); band(g, PB, [(a, 15, 9) for a in st], 6, GO); band(g, PB, [(a, -9, -15) for a in st], 6, GO)
    frame(g, (0, 6, 309), (0, -1, 0), (0, 0, 1), 25, 27, 28, 8, 12); dia(c, (0, 5, 309), (0, -1, 0), (0, 0, 1), 16.5, 18.5, 18.5, 10); plate(d, [(0, 8, 290), (17, 8, 309), (0, 8, 328), (-17, 8, 309)], (0, -1, 0), 6, "ink")
    frame(g, (0, 127, 287), (0, 1, 0), (0, 0, 1), 24, 27, 27, 8, 13); dia(c, (0, 128, 287), (0, 1, 0), (0, 0, 1), 15.5, 18, 18, 10); plate(d, [(0, 125, 268), (17, 125, 287), (0, 125, 306), (-17, 125, 287)], (0, 1, 0), 6, "ink")
    for s in (1, -1):
        nn = (s * 0.42, -1, 0); q = PB(27 * s, 0, 0); cc = (q.x * 100 + s * 3.5, q.y * 100 - 8, 453 - (q.z - TOP) * 100); frame(g, cc, nn, (0, 0, 1), 12, 14, 14, 4.6, 9); plate(d, [(cc[0] + s * x * 0.92, cc[1] + 2 + x * 0.42, cc[2] + z) for x, z in ((0, -10), (8, 0), (0, 10), (-8, 0))], nn, 5, "dark2")
        z0 = tilt(70); B_ = lambda y0, y1, zt, zb, x0, x1, m="gold": hx(g, [(s * x0, y0, zt), (s * x0, y1, zt), (s * x0, y1, zb), (s * x0, y0, zb)], [(s * x1, y0 + 1, zt + 1), (s * x1, y1 - 1, zt + 1), (s * x1, y1 - 1, zb - 1), (s * x1, y0 + 1, zb - 1)], m)
        for a_, b_ in ((56, 64), (80, 88)): B_(a_, b_, z0 - 20, z0 + 20, 70, 88, "goldup")                                # clasp: 2 posts, 2 cross pieces
        for a_, b_ in ((-21, -11), (11, 21)): B_(52, 92, z0 + a_, z0 + b_, 70, 85)
        plate(u, [(s * 82, 62, z0 - 10), (s * 82, 82, z0 - 10), (s * 82, 82, z0 + 10), (s * 82, 62, z0 + 10)], (s, 0, 0), 8, "plum2")

def _hips():
    """Own joint inside the belt: stays upright when he stands up and fills the space between belt and legs (hidden in the rest pose)."""
    q, g, u, f, c, d = part("Hips", (0, 66, 300), "Body"); HP = ((0, 68, 278, 60, 40), (0, 68, 300, 67, 45), (0, 68, 322, 68, 46), (0, 68, 342, 60, 42)); core(f, HP, "under"); S = tube(HP)
    coat(f, S, dict(t0=0.9, t1=2.75, n=18, off=0.5, lo=-5, hi=2, th=5, bow=2), tones=BLUE, seed=61); coat(f, S, dict(t0=0.1, t1=1.9, n=18, off=0.0, lo=-5, hi=4, th=5, bow=2), tones=BLUE, seed=62)

def _cloth():
    def panel(key, x0, hw, yt, yb, zt, ze, zp, n):
        q, g, u, f, c, d = part(key, (x0, yt, zt), "Body"); y = lambda z: yt + (yb - yt) * (z - zt) / (zp - zt); Q = lambda x, z, o=0.0: (x0 + x, y(z) + s * o, z); s = 1 if n[1] > 0 else -1
        for a, m in ((-1, "plum"), (1, "plum2")): pl = ((a * 0.3, zt, 3), (a * (hw - 2), zt, 0.5), (a * (hw - 2), ze, 0.5), (a * 0.3, zp - 6, 3)); bp.loft(u, [[p3(*Q(x, z, -5)) for x, z, o in pl], [p3(*Q(x, z, o)) for x, z, o in pl]], M[m])
        for a, m in ((-1, "gold"), (1, "gold2")):
            ribbon(g, [Q(a * (hw - 2), zt, 3.5), Q(a * (hw - 2), ze + 1, 3.5)], n, 6, 9, m)
            hx(g, [Q(0, zp - 17, -6), Q(a * (hw + 1), ze - 9, -6), Q(a * (hw + 1), ze + 6, -6), Q(0, zp, -6)], [Q(0, zp - 17, 5), Q(a * hw, ze - 9, 5), Q(a * hw, ze + 5, 5), Q(0, zp - 1, 5)], "goldup" if a < 0 else "gold")
    panel("ClothF", 0, 26, 9, -2, 318, 388, 420, (0, -1, 0))
    for s, e in ((1, "L"), (-1, "R")): panel(f"ClothB{e}", s * 27, 22.5, 128, 140, 300, 378, 401, (0, 1, 0))

# ---------------------------------------------------------------- head
def _head():
    h, g, u, f, c, d = part("Head", (0, -50, 160), "Body")
    ell = lambda a, y, zc, up, dn, n=14: [p3(a * math.sin(t), y, zc - (up if math.cos(t) > 0 else dn) * math.cos(t)) for t in [2 * math.pi * i / n for i in range(n)]]
    bp.loft(f, [ell(36, -116, 160, 50, 58), ell(52, -98, 162, 58, 62), ell(64, -72, 164, 62, 62), ell(70, -40, 168, 60, 60)], M["under"])
    sq = lambda y, a, z0, z1: [p3(x, y, z) for x, z in ((a, z0 + 8), (a * 0.8, z0), (-a * 0.8, z0), (-a, z0 + 8), (-a, z1 - 8), (-a * 0.8, z1), (a * 0.8, z1), (a, z1 - 8))]
    bp.loft(h, [sq(-70, 40, 92, 172), sq(-108, 38, 98, 172), sq(-125, 34, 108, 168)], M["dark"])
    hx(h, [(-12, -118, 116), (12, -118, 116), (15, -118, 150), (-15, -118, 150)], [(-7, -134, 118), (7, -134, 118), (10, -143, 142), (-10, -143, 142)], "dark3")                                  # bridge of the nose
    NO = ((-15, 141), (-8, 136), (8, 136), (15, 141), (15, 151), (9, 154), (-9, 154), (-15, 151)); bp.loft(h, [[p3(x, -124, z) for x, z in NO], [p3(x * 0.88, -149 + 0.3 * abs(x), 145.5 + (z - 145.5) * 0.8) for x, z in NO]], M["dark3"])
    for s in (1, -1):
        m = lambda *p: [mir(s, x) for x in p]
        NS = ((2.6, 146), (5, 143), (9, 144), (10, 147.5), (6, 149.5)); bp.loft(d, [[p3(s * x, -140, z) for x, z in NS], [p3(s * x, -149.6 + 0.3 * x, z) for x, z in NS]], M["ink"])
        hx(h, m((8, -118, 140), (38, -112, 138), (36, -112, 162), (9, -118, 162)), m((11, -134, 146), (30, -122, 146), (29, -124, 160), (12, -138, 160)), "dark")                                  # cheek
        hx(h, m((4, -116, 112), (42, -108, 106), (44, -108, 128), (6, -116, 133)), m((4, -138, 115), (37, -124, 109), (39, -123, 122), (6, -138, 128)), "dark2")                                  # brow bone
        E = ((9, 142), (12, 135.5), (23, 130), (36, 127), (32, 136), (21, 142.5)); o = (21.5, 136); yf = lambda x: -138 + 0.5 * x
        for mat, k, e, t in (("ink", 1.26, 0.4, 8), ("eye", 1.0, 1.5, 6), ("pale", 0.6, 2.0, 5), ("core", 0.26, 2.4, 5)): Q = [(o[0] + (x - o[0]) * k, o[1] + (z - o[1]) * k) for x, z in E]; bp.loft(d, [[p3(s * a, yf(a) + t, b) for a, b in Q], [p3(s * a, yf(a) - e, b) for a, b in Q]], M[mat])
        # brow: three thick blades from the nose outwards
        for a, b, w in (((6, -143, 122), (40, -127, 99), 16), ((4, -146, 126), (50, -121, 107), 14), ((4, -147, 129), (45, -125, 117), 10)): blade(f, p3(*mir(s, a)), p3(*mir(s, b)), V((s * 0.35, -1, 0.25)), w, 7, ("fur3", "fur"), shape=((0, 0.6), (0.3, 1.0), (0.66, 0.8)))
        for a, b, w in (((30, -129, 120), (55, -110, 100), 17), ((34, -126, 129), (60, -108, 115), 17), ((35, -124, 139), (61, -108, 133), 17)): blade(f, p3(*mir(s, a)), p3(*mir(s, b)), V((s * 0.75, -0.8, 0.1)), w, 5, ("fur", "fur2"), 3)                 # temples
        # lip frame: the corner posts stand further back than the jaws
        hx(h, m((20, -112, 158), (31, -110, 158), (31, -108, 226), (20, -112, 226)), m((24.5, -131, 160), (30, -130, 160), (30, -129, 222), (24.5, -131, 222)), "lip")
        hx(h, m((0.2, -116, 152), (28, -114, 154), (31, -114, 165), (0.2, -116, 163)), m((0.2, -151, 153.5), (23, -147, 156), (29.5, -144, 165), (0.2, -151, 161.5)), "lip")
        for x, l in ((3.6, 8.5), (10.6, 8.5)): hx(h, m((x - 3.3, -148, 160), (x + 3.3, -148, 160), (x + 3.3, -139, 160), (x - 3.3, -139, 160)), m((x - 3.0, -147, 161 + l), (x + 3.0, -147, 161 + l), (x + 3.0, -140, 161 + l), (x - 3.0, -140, 161 + l)), "ivory")
        bp.claw(h, [p3(s * 19.6, -142, 160), p3(s * 20.4, -146, 171), p3(s * 18.6, -145, 184)], 0.1, 0.095, (0, -1, 0), M, (("ivory",) * 3,) * 3 + (("ivory2",) * 3,) * 3, prof=(1, 0.8, 0.03))
    hx(d, [(-27, -112, 158), (27, -112, 158), (27, -112, 222), (-27, -112, 222)], [(-25, -124, 160), (25, -124, 160), (25, -124, 220), (-25, -124, 220)], "mouth")
    # lower jaw
    j, g2, u2, f2, c2, d2 = part("Jaw", (0, -96, 196), "Head")
    for s in (1, -1):
        m = lambda *p: [mir(s, x) for x in p]
        hx(j, m((0.2, -110, 213), (30, -110, 212), (30, -110, 227), (0.2, -110, 228)), m((0.2, -147, 213.5), (27, -143, 212.5), (25, -142, 222), (0.2, -146, 224)), "lip")
        for x, l in ((3.6, 8), (10.6, 8)): hx(j, m((x - 3.3, -144, 214), (x + 3.3, -144, 214), (x + 3.3, -136, 214), (x - 3.3, -136, 214)), m((x - 3.0, -143, 213 - l), (x + 3.0, -143, 213 - l), (x + 3.0, -137, 213 - l), (x - 3.0, -137, 213 - l)), "ivory")
        bp.claw(j, [p3(s * 20.4, -139, 215), p3(s * 21.2, -143, 205), p3(s * 19.6, -142, 193)], 0.1, 0.095, (0, -1, 0), M, (("ivory",) * 3,) * 3 + (("ivory2",) * 3,) * 3, prof=(1, 0.8, 0.03))
        bp.loft(d2, [[p3(*mir(s, x)) for x in q] for q in (((0.5, -116, 184), (17, -116, 185), (17, -116, 212), (0.5, -116, 212)), ((0.5, -128, 183), (17.5, -127, 185), (17.5, -128, 212), (0.5, -128, 212)), ((0.5, -137, 194), (14, -136, 194), (15, -136, 212), (0.5, -138, 212)))], M["tongue"])
    # mane: rows of blades on a cone that opens backwards; every blade sweeps down a little, inner rows lie on top
    RW = ((30, 45, 54, -121), (44, 53, 62, -108), (59, 59, 67, -88), (72, 63, 68, -64), (82, 65, 64, -38), (88, 64, 58, -10), (90, 62, 52, 20))
    def S_m(t, a):
        i = max(0, min(5, int(t))); k = t - i; r = [p + (o - p) * k for p, o in zip(RW[i], RW[i + 1])]; e = math.radians(a); sn, cs = math.sin(e), math.cos(e); return p3(r[0] * sn, r[3], 163 - (r[1] if cs > 0 else r[2]) * cs), V((0.8 * sn, -0.62, 0.8 * cs)).normalized()
    for k in range(4, -1, -1):
        t0 = 0.72 * k; n = (7, 7, 8, 8, 8, 7)[k]
        for s in (1, -1):
            for i in range(n):
                a0 = 32 + 130 * (i + (0.5 if k % 2 else 0.0)) / (n - 0.5); A, n0 = S_m(t0, s * a0); B, n1 = S_m(t0 + 1.85, s * min(178, a0 + 15 * math.sin(math.radians(a0)))); g_ = 2.2 * (i % 2); lf = (13, 15, 16, 16, 15, 12)[k]
                blade(f, A + n0 * ((g_ - 5) / 100), B + n1 * ((g_ + lf) / 100), n0 + n1, (21, 25, 28, 30, 31, 31)[k], 5.5, WHITE[(i * 3 + k) % 4], 4)
    for a, b, w, t in (((0, -128, 221), (0, -133, 284), 42, 0), ((17, -120, 220), (22, -124, 268), 31, 1), ((31, -113, 214), (42, -116, 255), 30, 2), ((43, -104, 205), (59, -105, 242), 30, 1), ((10, -108, 228), (13, -108, 278), 28, 1), ((30, -100, 222), (34, -101, 268), 30, 0), ((48, -92, 212), (56, -93, 256), 30, 2)):
        for s in ((1, -1) if a[0] else (1,)): blade(f, p3(*mir(s, a)), p3(*mir(s, b)), V((s * a[0] / 60, -1, 0)), w, 6, WHITE[t], 3)
    for a, b in (((36, -84, 226), (44, -84, 274)), ((58, -78, 212), (68, -77, 260))):
        for s in (1, -1): blade(f, p3(*mir(s, a)), p3(*mir(s, b)), V((s * 0.6, -1, 0)), 27, 8, BLUE[0], 5)
    # crown
    def PC(a, hh, o): r = math.radians(a); y = -92 - (45 + o) * math.cos(r); return p3((63 + o) * math.sin(r), y, 100 + 0.05 * (y + 92) - hh)
    band(g, PC, [(15 * i, 9.5, -10) for i in range(24)], 10, ("gold", "goldup", "gold", "gold2"), base=-2)
    for s in (1, -1):
        for a, hh, w in ((62, 24, 7.5), (86, 15, 5.5), (106, 15, 5.5), (128, 19, 6.5)):
            A = [PC(s * (a - w), -3, 12), PC(s * (a + w), -3, 12), PC(s * (a + w), -3, 0), PC(s * (a - w), -3, 0)]; B = [PC(s * (a - w * 0.9), 11, 12.5), PC(s * (a + w * 0.9), 11, 12.5), PC(s * (a + w * 0.9), 11, 0), PC(s * (a - w * 0.9), 11, 0)]; e = PC(s * a, hh, 9); o = sum(B, V()) / 4; bp.loft(g, [A, B, [e + (x - o) * 0.06 for x in B]], M["goldup" if a in (62, 106) else "gold"])
    frame(g, (0, -151, 93), (0, -1, 0.1), (0, 0, 1), 23.5, 29, 28, 8.5, 11); dia(c, (0, -151, 93), (0, -1, 0.1), (0, 0, 1), 14.5, 19, 18.5, 9); plate(d, [(0, -147, 72), (16, -147, 93), (0, -147, 113), (-16, -147, 93)], (0, -1, 0), 6, "ink")
    crystal(c, (0, -122, 108), (0, -120, 20), 34, (0, -1, 0))
    for s in (1, -1): crystal(c, (37, -108, 106), (42, -100, 47), 23, (0.25, -1, 0), "", s); crystal(c, (54, -84, 104), (65, -78, 60), 17, (0.5, -1, 0), "", s)

# ---------------------------------------------------------------- arms
PSI = math.radians(38); FR, OU = V((math.sin(PSI), -math.cos(PSI), 0)), V((math.cos(PSI), math.sin(PSI), 0))                  # forearm: local front (outwards), local outside
def _arms():
    for s, e in ((1, "L"), (-1, "R")):
        ms = lambda v: V((v.x * s, v.y, v.z)); q, g, u, f, c, d = part(f"Arm{e}", (s * 122, 0, 160), "Body")
        UA = ((128, -3, 150, 38, 50), (131, -3, 180, 42, 53), (136, -3, 212, 47, 56), (143, 6, 244, 46, 46), (147, 8, 272, 41, 37), (148, -6, 300, 32, 32)); core(f, UA[:5], "under", s=s); core(q, [(145, 8, 262, 34, 32), (148, -12, 312, 36, 36)], "dark2", s=s, k=1.0); S = tube(UA)
        for k, (t0, t1, n) in enumerate(((0.3, 2.1, 13), (1.1, 3.05, 13), (2.0, 4.0, 12), (2.85, 4.95, 11))): coat(f, S, dict(t0=t0, t1=t1, n=n, off=0.5 * (k % 2), lo=-5, hi=(15, 15, 13, 6)[k], th=6, bow=4), s=s, seed=k + 20)
        # shoulder armour: own joint
        q, g, u, f, c, d = part(f"Pad{e}", (s * 125, 0, 165), f"Arm{e}")
        def PP(a, h, o):                                                       # h = row, the cap gets narrower upwards
            r = math.radians(a); k = max(0.0, (172 - h)) / 55; rx, ry = 50 - 11 * k, 65 - 13 * k; return ms(p3(129 - 7 * k + (rx + o) * math.sin(r), -3 - (ry + o) * math.cos(r), h))
        for i in range(8):                                                     # cap of 8 side blocks + lid of 8
            a, b = 45 * i + 0.6, 45 * i + 44.4; bp.hexa(q, [PP(a, 178, -14), PP(b, 178, -14), PP(b, 126, -14), PP(a, 126, -14)], [PP(a, 178, 0), PP(b, 178, 0), PP(b, 126, 0), PP(a, 126, 0)], M[("dark", "dark3", "dark", "dark2")[i % 4]])
            ct, cb = ms(p3(122, -3, 115)), ms(p3(122, -3, 130)); A, B = PP(a, 125.5, 0), PP(b, 125.5, 0); A1, B1 = [ct + (PP(x, 117, -2) - ct) * 0.82 for x in (a, b)]; bp.hexa(q, [cb, A, B, cb + Z * 0.001], [ct, A1, B1, ct + Z * 0.001], M[("dark3", "dark", "dark", "dark2")[i % 4]])
        bp.loft(q, [[PP(45 * i, 176, -10) for i in range(8)], [PP(45 * i, 124, -8) for i in range(8)]], M["ink"])
        band(g, PP, [(45 * i, 162 if i % 2 == 0 else 134, 186 if i % 2 == 0 else 157, 1.5 if i % 2 == 0 else 0) for i in range(8)], 9, ("goldup", "gold", "gold2", "gold"), grp=1)
        nn = (s, 0, 0.2); frame(g, (s * 189, -3, 150), nn, (0, 0, 1), 24, 28, 28, 8, 11); dia(c, (s * 189, -3, 150), nn, (0, 0, 1), 15.5, 19.5, 19.5, 9); plate(d, [(s * 183, -3, 129), (s * 185, 14, 150), (s * 188, -3, 171), (s * 185, -20, 150)], nn, 5, "ink")
        for a, b, w in (((112, -1, 122), (111, 0, 69), 29), ((138, -34, 122), (142, -36, 90), 20), ((138, 33, 122), (142, 36, 91), 20), ((110, -42, 122), (109, -46, 99), 14), ((110, 38, 122), (109, 43, 102), 13)): crystal(c, a, b, w, (0.7, -0.7, 0), "i", s, waist=0.68)
        # forearm: cuff
        q, g, u, f, c, d = part(f"Fore{e}", (s * 145, 2, 286), f"Arm{e}"); A, B = p3(148, -34, 294), p3(148, -62, 376); ax = (A - B).normalized(); L = (A - B).length * 100
        fr = (FR - ax * FR.dot(ax)).normalized(); ou = (OU - ax * OU.dot(ax) - fr * OU.dot(fr)).normalized()
        def PF(a, h, o): r = math.radians(a); w = 45 + 3 * (1 - h / L); return ms(B + ax * (h / 100) + (fr * math.cos(r) + ou * math.sin(r)) * ((w + o) / 100))
        sb = [30 * i for i in range(12)]; rg = lambda h, o: [PF(x, h, o) for x in sb]
        for i in range(12): a, b = sb[i] + 0.4, sb[i] + 29.6; bp.hexa(u, [PF(a, 4, -8), PF(b, 4, -8), PF(b, L - 8, -8), PF(a, L - 8, -8)], [PF(a, 4, 0), PF(b, 4, 0), PF(b, L - 8, 0), PF(a, L - 8, 0)], M["plum" if i % 3 else "plum2"])
        bp.loft(q, [rg(-4, -6), rg(L - 5, -6), rg(L + 1, -14)], M["dark2"])
        TOPB = ((0, 2, -19), (30, 4, -18), (55, 6, -17), (66, 21, -17, 5), (80, 5, -20, 2), (110, 3, -20), (140, 2, -20), (170, 1, -20), (200, 1, -20), (230, 2, -20), (260, 3, -20), (280, 5, -20, 2), (294, 21, -17, 5), (305, 6, -17), (330, 4, -18))
        band(g, PF, [(x[0], L + x[1], L + x[2], *x[3:]) for x in TOPB], 6, ("goldup", "gold", "gold"))
        band(g, PF, [(0, 14, -4, 2), (28, 23, 6), (70, 17, -1, 1), (100, 17, -1), (130, 17, -1), (160, 17, -1), (190, 17, -1), (220, 17, -1), (250, 17, -1), (290, 17, -1, 1), (332, 23, 6)], 6, ("gold", "goldup", "gold"))
        fw, up, sd = ms(fr), ms(ax), ms(ou); cc = ms(B + ax * (L * 0.49 / 100) + fr * 0.505); px = lambda v: (v.x * 100, v.y * 100, 453 - (v.z - TOP) * 100)
        frame(g, px(cc), fw, up, 22, 24, 24, 7, 10); dia(c, px(cc), fw, up, 14.5, 17, 17, 9); tt = [cc - fw * 0.03 + v for v in (up * 0.18, sd * 0.16, up * -0.18, sd * -0.16)]; bp.loft(d, [[x - fw * 0.06 for x in tt], tt], M["ink"])
        for a, r0, h, w in ((0, 38, 58, 28), (-50, 38, 37, 19), (50, 38, 37, 19)):
            b0, b1 = [px(ms(PF(a, L + x, r0 - 48 + k))) for x, k in ((-8, 0), (h, 9))]; n = FR * math.cos(math.radians(a)) + OU * math.sin(math.radians(a)); crystal(c, b0, b1, w, tuple(n), "i", s, waist=0.66)
        # fist: own joint
        q, g, u, f, c, d = part(f"Fist{e}", (s * 148, -62, 382), f"Fore{e}"); O = (146, -78)
        K = lambda uu, a, b: ms(p3(O[0] + OU.x * uu + FR.x * a, O[1] + OU.y * uu + FR.y * a, b))
        fin = ((-2, 384), (22, 386), (39, 398), (44, 414), (44, 438), (36, 453), (-2, 453))
        for i in range(4):
            w = 20; x0 = -39 + w * i; dz = (2, 0, 0, 3)[i]; fp = (3, 0, 0, 4)[i]; extr(q, K, [(a - (fp if a > 0 else 0), b if b > 450 else b + dz) for a, b in fin], x0 + 0.5, x0 + w - 0.5, ("dark", "dark3", "dark", "dark2")[i], 2.5)
        extr(q, K, [(-40, 392), (-30, 384), (-3, 384), (-3, 453), (-34, 453), (-40, 445)], -36, 38, "dark", 5)
        TH = ((-40, -22, 402), (-50, 4, 408), (-51, 27, 420), (-43, 43, 432)); fi = K(-1, 0, 400) - K(0, 0, 400)
        for (p, o), w0, w1, mt in zip(zip(TH, TH[1:]), (25, 25, 23), (25, 23, 17), ("dark", "dark3", "dark")): bp.chunk(q, K(*p), K(*o), fi, w0 / 100, 0.17, w1 / 100, 0.16, M[mt], ch=0.22)
        WR = ((148, -62, 372, 43, 43), (148, -66, 384, 47, 47), (147, -72, 410, 50, 50)); Sw = tube(WR); core(f, [(x, y, z, a * 0.86, b * 0.86) for x, y, z, a, b in WR[:2]], "under", s=s)
        coat(f, Sw, dict(t0=0.2, t1=2.1, n=11, off=0.5, lo=-6, hi=3, th=5, bow=2), s=s, seed=51); coat(f, Sw, dict(t0=0.0, t1=1.75, n=11, off=0.0, lo=-5, hi=12, th=5, bow=2), s=s, seed=52)

# ---------------------------------------------------------------- legs
def _legs():
    for s, e in ((1, "L"), (-1, "R")):
        q, g, u, f, c, d = part(f"Leg{e}", (s * 50, 68, 318), "Body"); LG = ((48, 68, 316, 34, 45), (51, 68, 338, 35, 45), (54, 68, 365, 35, 45), (54, 69, 392, 32, 41), (53, 70, 416, 28, 38)); core(f, LG[:4], "under", s=s); S = tube(LG)
        core(q, [(54, 70, 385, 28, 38), (54, 70, 422, 29, 39)], "dark2", s=s, n=10)
        for k, (t0, t1, n, hi) in enumerate(((2.0, 3.55, 12, 9), (1.2, 3.15, 12, 14), (0.45, 2.35, 12, 15))): coat(f, S, dict(t0=t0, t1=t1, n=n, off=0.5 * (k % 2), lo=-7, hi=hi, th=5, bow=4), s=s, seed=k + 30)
        coat(f, S, dict(t0=0.0, t1=1.6, n=12, off=0.5, lo=-4, hi=16, th=5, bow=3), tones=BLUE, s=s, seed=40)
        q, g, u, f, c, d = part(f"Foot{e}", (s * 54, 72, 418), f"Leg{e}"); K = lambda uu, a, b: p3(s * uu, a, b)
        for i in range(3): x0 = 17 + 25.6 * i; fp = (2, 0, 5)[i]; extr(q, K, [(3 + fp, 453), (2 + fp, 435), (8 + fp, 429), (44, 420), (44, 453)], x0 + 0.5, x0 + 25.1, ("dark", "dark3", "dark")[i], 2.5)
        extr(q, K, [(44.6, 453), (44.6, 420), (104, 420), (114, 430), (116, 453)], 18, 92, "dark", 5)
        def PA(a, h, o): r = math.radians(a); y = 70 - (41 + o) * math.cos(r); return p3(s * (54 + (30 + o) * math.sin(r)), y, 422 + 0.03 * (y - 70) - h)
        band(g, PA, [(30 * i, 8, -8) for i in range(12)], 5, GO)

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, G, U, F, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    lv, li = [bk.glow_mat(f"{NAME}_{n}Outline", c, 1.0) for n, c in (("Crystal", (0.06, 0.0, 0.16)), ("Ice", (0.0, 0.03, 0.12)))]; lv.use_backface_culling = li.use_backface_culling = True
    fams = ((G, ("gold", "gold2", "goldup"), "goldedge", 0.011), (U, ("plum", "plum2"), "plumedge", 0.008), (F, ("fur", "fur2", "fur3"), "furedge", 0.006))
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], [M[x] for x in ("dark", "dark2", "dark3", "lip")], M["edge"], width=0.008)
        for fam, ms, e, w in fams:
            if len(fam[k].bm.faces): bp.finish_edges(fam[k], [M[x] for x in ms], M[e], width=w)
        if len(D[k].bm.faces): D[k].finish()
        if len(C[k].bm.faces):                                 # crystals: light cut edges + coloured outline
            ice = k != "Head" and any(m.name.startswith(f"{NAME}_i") for m in C[k].mats); C[k].mats.append(M["ipale" if ice else "pale"]); e = len(C[k].mats) - 1; ob = C[k].finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.006; b.angle_limit = math.radians(13); b.material = e; ob.data.materials[-1] = li if ice else lv
    if hasattr(plates, "frozen_shrine"): PL.update(plates.frozen_shrine(NAME, 2.6, source=(0.0, -0.8)))
    return P

STEPS = [("materials", _materials), ("body", _body), ("hips", _hips), ("cloth", _cloth), ("head", _head), ("arms", _arms), ("legs", _legs)]

def animate(wild=0.5, frames=FRAMES):
    """7 s loop: breathes on his fists, ducks, stands up, beats his chest six times while he roars, lifts both fists over the head and smashes them on the floor at HIT -
    the light runs through the ice, then he roars again and sinks back on his fists."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; b = P["Body"]; BT = BEATS
    rot = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "rotation_euler", ax, keys, L, idle, math.pi / 180); loc = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "location", ax, keys, L, idle)
    beat = lambda v, d=0: [(BT[0] - 6 + d, 0)] + [(f + d, v * (1 if i % 2 == 0 else -1)) for i, f in enumerate(BT)] + [(BT[-1] + 8 + d, 0)]
    # body: + around X = front down
    pk = [(24, 0), (34, 4.5), (54, -33), (62, -31), (98, -32), (115, -40), (119, -40), (H, 8), (H + 7, 4), (H + 14, 5), (H + 34, 4), (H + 66, 0)]; rot("Body", 0, pk, (0.5, 3, 0.4)); rot("Body", 2, beat(-4.5), (0.5, 1, 1.0)); rot("Body", 1, beat(1.8), (0.5, 1, 2.0))
    loc("Body", 2, [(24, 0), (34, -0.1), (52, 0.07), (98, 0.05), (115, 0.1), (119, 0.1), (H, -0.15), (H + 8, -0.09), (H + 34, -0.08), (H + 66, 0)], (0.014, 3, 0)); loc("Body", 1, [(24, 0), (34, 0.05), (54, -0.04), (98, -0.04), (116, 0.04), (H, -0.1), (H + 34, -0.07), (H + 66, 0)])
    # head keeps looking at the viewer, roars upwards; jaw is half closed while he is calm
    rot("Head", 0, [(24, 0), (34, 2), (56, 24), (98, 23), (116, 27), (120, 27), (H, 3), (H + 9, -13), (H + 34, -12), (H + 64, 0)], (0.9, 3, 1.4)); rot("Head", 2, [(3, 0), (11, 9), (20, 9), (30, 0)] + beat(3.5, 2), (0.6, 1, 2)); rot("Head", 1, [(H + 6, 0), (H + 11, 2.4), (H + 17, -2.4), (H + 23, 2.0), (H + 29, -1.4), (H + 37, 0)], (0.8, 1, 0.4))
    rot("Jaw", 0, [(1, 0), (12, -13), (34, -13), (52, 6), (100, 6), (114, -6), (119, -8), (H, 0), (H + 9, 9), (H + 34, 8), (H + 58, 0)], (1.0, 6, 0))
    # cloth hangs and swings late
    hang = lambda k, d, v: [(f + d, -v * k * x) for f, x in pk]; rot("Hips", 0, hang(1.0, 0, 1)); rot("ClothF", 0, hang(1.0, 2, 1) , (1.2, 3, 2.4)); rot("ClothF", 1, beat(4, 3))
    for s, e in ((1, "L"), (-1, "R")): rot(f"ClothB{e}", 0, hang(1.22, 3, 1), (1.5, 3, 1.0 + 0.5 * s)); rot(f"ClothB{e}", 1, beat(5, 3))
    # fists
    arms = []
    for s, e in ((1, "L"), (-1, "R")):
        q = lambda x, y, z: p3(s * x, y, z); v = lambda x, y, z: (s * x, y, z); o = 0 if s > 0 else 1; hits = BT[o::2]
        OUT, HIT_ = (q(146, -134, 262), v(1, 0.1, -0.35), v(0.3, -1, 0.1), 0, 18), (q(106, -96, 256), v(1, 0.1, -0.35), v(0.1, -1, 0.0), 0, 30)
        ks = [(33 + 2 * o, None), (45 + o, q(186, -70, 322), v(1, 0.5, 0), v(0.75, -0.65, 0), 0, 0)] + [k for f in hits for k in ((f - 5, *OUT), (f, *HIT_))]
        ks += [(hits[-1] + 5, *OUT), (107, q(190, -105, 130), v(1, -0.2, -0.4), v(0.4, -0.7, 0.6), 0, 10), (116, q(168, -38, -26), v(1, 0.1, 0), v(0.6, -0.8, 0.1), 0, 8), (119, q(166, -30, -28), v(1, 0.1, 0), v(0.6, -0.8, 0.1), 0, 8), (123, q(160, -178, 60), v(1, 0.2, 0.1), v(0.45, -0.4, 0.8), 0.12, 0), (H, None), (L, None)]
        arms.append(dict(up=P[f"Arm{e}"], fore=P[f"Fore{e}"], hand=P[f"Fist{e}"], pad=P[f"Pad{e}"], front=(FR.x * s, FR.y, FR.z), path=ks))
    print("ARMS", leg_rig.solve_arms(b, arms, L)); leg_rig.plant_short(b, [(P[f"Leg{e}"], P[f"Foot{e}"]) for e in "LR"], L)
    # glow: ice charges with every beat, flashes at the hit
    for k, v_, u in [("i" + k, 0.5, 0.04) for k in ("pale", "rim", "mid2", "mid", "deep2", "deep")] + [("eye", 1.2, 0.05), ("core", 0.8, 0.0)] + [(k, 0.45, 0.03) for k in ("white", "pale", "rim", "mag", "mid2", "mid", "deep2", "deep")]: plates.glow_keys(M[k], [(54, 0), (98, 0.6 * v_), (H - 2, 0.75 * v_), (H + 4, 1.3 * v_), (H + 30, 0.6 * v_), (H + 64, 0)], c, u, idle=(0.06, 3, 0.4, L))
    feet = [(s * x / 100, y / 100) for s in (1, -1) for x, y in ((20, 5), (92, 5), (20, 115), (92, 115), (90, -45), (90, -110), (146, -40), (146, -145), (205, -50), (205, -110), (146, -80))]; tl = plates.animate_frozen_shrine(PL, c, L, H, feet, [(1.46, -0.8), (-1.46, -0.8)])
    mo = V((0, -1.72, 3.08)); plates.snow_puff(NAME, "Breath", [(mo + X * x, V((x * 1.5, -1, 0.12))) for x in (0.1, -0.1, 0.0)], H + 8, c, PL["snow"], n=22, spread=0.22, reach=1.6, seed=5, drop=0.1, stagger=22, size=(0.05, 0.12)); return tl

def stage_clip(res=1080):
    import bpy
    sc = bpy.context.scene; sc.frame_set(117); bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=33.0, elevation=8.0, lens=85, res=res, margin=0.8); sc.camera.data.shift_y -= 0.015; sc.frame_set(1)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    stage()
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (34, 14), (0, 89)), size=480, margin=0.92))
    if mode in ("still", "all"): stage(); print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"): stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "yetikoenig.blend")); print("BLEND saved")

def stage(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=33.0, elevation=8.0, lens=85, res=res, margin=0.8)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
