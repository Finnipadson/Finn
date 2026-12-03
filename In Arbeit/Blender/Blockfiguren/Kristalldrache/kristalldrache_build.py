"""Kristalldrache - roaring crystal dragon, built with the blocky-figure skills (/blockfigur) from Konzept/kristalldrache_konzept.webp (views) and
Konzept/kristalldrache_details.webp (8 close-ups). Everything is measured in sheet pixels.

Headless: blender -b --factory-startup --python kristalldrache_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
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

NAME = "Kristalldrache"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# boss, four planted legs, wings raised and half open, round hexagon plate. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = column of the FRONT view - 275, y = column of the SIDE view (735 = plate centre), z = row (430 = floor)
# PARTS LIST  head: snout with 2 nostrils, skull, 2 slanted eyes, gold brow band (2 blocks per side) with diamond + gem, 5 crown crystals, 2 horn sockets, 2 cyan horns,
#   per cheek 4 crystals + 3 gold spikes, upper teeth 2 fangs + 4 front + 4 per side, lower teeth the same, tongue, lilac jaw with cheek plates and chin wedge
#   neck 4 blocks + chest, lilac chevrons; ridge of cyan-tipped crystals with small plain ones between; tail 9 blocks
#   chest: 2 collar bars per side, diamond frame + gem; shoulder: gold zigzag ring, 6 crystals (1 cyan); wing root 4 crystals (1 cyan); flank: gold line
#   front leg: 3 blocks, diamond frame + gem on a gold plate, strap, 5 crystals (1 cyan), gold band, 3 claws;  hind leg: hexagon thigh, gold angle, shin, 3 crystals, gold band, 3 claws
#   wing: arm, forearm, wrist with gold V and 2 cyan crystals, leading finger with gold clasp and cyan blade, outer finger, middle finger, membrane with hexagon seams
#   tail tip: gold V clamp, cyan diamond, magenta crystal above, 4 below.   Set cyan gems: forehead, chest, 2 shins = 4
PLAN = {"category": "boss", "preset": "void"}
COL = dict(main="#4C3B74", main2="#3F3064", main3="#5A4786", edge="#7D6DB0", ink="#15101F", lil="#A988C4", lil2="#9878B6", lil3="#B898D0", liledge="#CDB4E0",
           mem="#B01A80", mem2="#A01674", mem3="#BC2289", memline="#35103F", gold="#E5A12F", gold2="#CF8A22", goldup="#F4B440", goldedge="#FFE08E",
           claw="#EFE2F2", claw2="#D6C0DF", ivory="#F6EEDD", ivory2="#E2D3B8", mouth="#4A1026", mouth2="#6C1830", tongue="#D0384F", tongue2="#B62A42")
LIGHT = 2.5
TOP = 0.6; Y0 = 735
M, P, D, C, G, U, F, K, PL = {}, {}, {}, {}, {}, {}, {}, {}, {}
V = Vector; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (430 - z) / 100 + TOP))

def part(key, pivot, parent=None):
    """One joint = dark blocks P + gold G + lilac U + membrane F (each family has its own edge colour) + crystals C + decals D (no outline)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent)); mk = lambda n, **k: bp.FPart(f"{NAME}_{key}_{n}", p3(*pivot), q, **k)
    D[key] = mk("Print", outline=False, bevel=False); C[key] = mk("Crystal"); K[key] = mk("Gem"); G[key] = mk("Gold"); U[key] = mk("Lilac"); F[key] = mk("Skin"); return q, G[key], U[key], F[key], C[key], D[key]

def K_(c): return K[[k for k, v in C.items() if v is c][0]]
CRY = {"m": dict(pale=("#FF58C2", 0.36), rim=("#F52EAA", 0.36), mid2=("#EC1A9E", 0.35), mid=("#DE0E90", 0.33), deep2=("#B01079", 0.25), deep=("#860B5E", 0.24)),
       "c": dict(pale=("#93F4FB", 0.5), rim=("#5AEBF7", 0.47), mid2=("#38E2F3", 0.45), mid=("#20D3EA", 0.43), deep2=("#0FB2D6", 0.4), deep=("#0A86B4", 0.38))}
def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.46 if "gold" in k else 0.6) for k in COL})
    for k in COL:
        if "gold" not in k: bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.1
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); s = bk._principled(m).inputs; s['Base Color'].default_value = (*[x * base for x in c], 1); s['Roughness'].default_value = 0.35; s["Specular IOR Level"].default_value = 0.2
    for f, t in CRY.items():
        for k, (hx, e) in t.items(): glow(f + k, hx, e, 0.38)
    for k, c in (("white", "pale"), ("pale", "pale"), ("rim", "rim"), ("mag", "mid2"), ("mid2", "mid"), ("mid", "mid"), ("deep2", "deep2"), ("deep", "deep")): M[k] = M["c" + c]          # set gems (dia) are cyan
    glow("eye", "#27DDF0", 1.3); glow("eye2", "#C8FCFF", 1.6)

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

def band(g, P_, pts, t, mats, base=-4, grp=3):
    """Gold band on a closed surface: P_(angle, height px, outwards px) -> world; pts = (angle, upper, lower[, extra thickness])."""
    n = len(pts)
    for c, i in enumerate(range(0, n, grp)):
        L = [pts[j % n] if j < n else (pts[j - n][0] + 360, *pts[j - n][1:]) for j in range(i, min(i + grp, n) + 1)]; R = []
        for j, x in enumerate(L): a = x[0] + (0.15 if j == 0 else -0.15 if j == len(L) - 1 else 0); e = t + (x[3] if len(x) > 3 else 0); R.append([P_(a, x[2], base), P_(a, x[2], e), P_(a, x[1], e), P_(a, x[1], base)])
        bp.loft(g, R, M[mats[c % len(mats)]])
GO = ("gold", "goldup", "gold", "gold2")
TONE = ((("mid2", "deep2", "deep", "deep2", "mid", "rim"), ("rim", "mid", "deep2", "deep2", "mid2", "pale")))
def cry(q, a, b, w, n, s=1, cap=None, kind="m", waist=0.56, foot=0.8, th=0.95, under=False):
    """Crystal of the concept: six-sided column, a ridge looks to n, long point; cap = cyan point down to a zigzag below the waist, None = one colour."""
    a, b = p3(*mir(s, a)), p3(*mir(s, b)); u = (b - a).normalized(); n = V(mir(s, n)); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + v.y * 0.5 > 0 else -v; r = w / 200 / 0.866
    ring = lambda x, k: [a + (b - a) * x + (n * math.cos(t) * th + v * math.sin(t)) * r * k for t in [math.pi / 3 * j for j in range(6)]]
    R0, R1, o = ring(0, foot), ring(waist, 1.0), (a + b) / 2; f = lambda co, k: bp._face(q, bp._tf(q, co), M[k], bp._tf(q, [o])[0]); f(R0, kind + "deep")
    zz = lambda j: waist - 0.06 + (0.055 if j % 2 else -0.055); cut = [R0[j].lerp(R1[j], zz(j) / waist) for j in range(6)] if cap else None
    kq = K_(q) if cap else q; fc = lambda co, k: bp._face(kq, bp._tf(kq, co), M[k], bp._tf(kq, [o])[0])
    for j in range(6):
        k = (j + 1) % 6; f([R0[j], R0[k], *((cut[k], cut[j]) if cap else (R1[k], R1[j]))], kind + TONE[0][j])
        if cap: lw = under and ((R1[j] + R1[k]) / 2 - a.lerp(b, waist)).normalized().z < -0.2; (f if lw else fc)([cut[j], cut[k], R1[k], R1[j]], (kind if lw else "c") + TONE[0][j])
        low = cap and under and ((R1[j] + R1[k]) / 2 - a.lerp(b, waist)).normalized().z < -0.2; (f if low else fc)([R1[j], R1[k], b], ("c" if cap and not low else kind) + TONE[1][j])
def dbl(q, a, b, w, n, s=1, kind="c", waist=0.5, th=0.95):
    """Crystal with two points (wrist, tail tip)."""
    bp.cut(q, p3(*mir(s, a)), p3(*mir(s, b)), w / 100, V(mir(s, n)), M, tuple(tuple(kind + c for c in r) for r in TONE), waist=waist, foot=0.02, th=th)
def octa(q, c, r, hu, hd, kind):
    """Diamond with the same outline from the side and from behind: four ridges, every quarter split into 2 facets."""
    o = p3(*c); T, B = o + Z * hu / 100, o - Z * hd / 100; R = [o + V((math.sin(t), -math.cos(t), 0)) * r / 100 for t in [math.pi / 2 * j for j in range(4)]]; f = lambda co, k: bp._face(q, bp._tf(q, co), M[kind + k], bp._tf(q, [o])[0])
    for j, (u, v) in enumerate((("rim", "mid2"), ("mid2", "deep2"), ("mid", "deep"), ("pale", "mid"))): k = (j + 1) % 4; f([R[j], R[k], T], u); f([R[j], R[k], B], v)
def lb(q, rings, mat, ch=0.3, s=1, caps=True):
    """Leg block: rings (x, y, z, rx, ry) with chamfered corners; mat = key or function(side)."""
    def R(x, y, z, rx, ry): k = min(rx, ry) * ch; return [p3(s * (x + a), y + b, z) for a, b in ((-rx + k, -ry), (rx - k, -ry), (rx, -ry + k), (rx, ry - k), (rx - k, ry), (-rx + k, ry), (-rx, ry - k), (-rx, -ry + k))]
    bp.loft(q, [R(*r) for r in rings], M[mat] if isinstance(mat, str) else (lambda j: M[mat[j % len(mat)]]), caps)
LEG = ("main", "main3", "main", "main", "main2", "main2", "main2", "main")          # front, front-outer corner, outside, rear-outer, rear, rear-inner, inside, front-inner
def bone(q, pts, w, n, mats, t=None, s=1, ch=0.24, over=1.5):
    """Chain of chamfered blocks along pts; w = width per point, t = depth per point."""
    t = t or w
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        A, B = V(a), V(b); d = (B - A).normalized() * over; bp.chunk(q, p3(*mir(s, A - d)), p3(*mir(s, B + d)), V(mir(s, n)), w[i] / 100, t[i] / 100, w[i + 1] / 100, t[i + 1] / 100, M[mats[i % len(mats)]], ch=ch)
def film(q, pts, th, mat, s=1, n=(1, 0, 0), bulge=0.0, shrink=0.0, ctr=None):
    """Thin skin panel through 3D points: fan from the centre, closed solid (th px); bulge = centre moves along n."""
    p = [p3(*mir(s, x)) for x in pts]; c = p3(*mir(s, ctr)) if ctr else sum(p, V()) / len(p); p = [x + (c - x).normalized() * (shrink / 100) for x in p]; nn = V()
    for i in range(len(p)): nn += (p[i] - c).cross(p[(i + 1) % len(p)] - c)
    nn.normalize(); nn = nn if nn.dot(V(mir(s, n))) > 0 else -nn; e = nn * (th / 200); cc = c + nn * (bulge / 100); f = lambda co, o: bp._face(q, bp._tf(q, co), M[mat], bp._tf(q, [o])[0])
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; f([a + e, b + e, cc + e], cc - nn); f([a - e, b - e, cc - e], cc + nn); f([a + e, b + e, b - e, a - e], c)
def extr(q, f, poly, u0, u1, mat, ch=2.0):
    """Extruded profile: f(u, a, b) -> world, poly = (a, b) convex; the two ends are chamfered."""
    c = [sum(p[i] for p in poly) / len(poly) for i in (0, 1)]; k = lambda o, e: [f(o, c[0] + (a - c[0]) * e, c[1] + (b - c[1]) * e) for a, b in poly]; d = ch if u1 > u0 else -ch
    bp.loft(q, [k(u0, 0.93), k(u0 + d, 1), k(u1 - d, 1), k(u1, 0.93)], M[mat])

# ---------------------------------------------------------------- neck, body, tail: back point (y, z), belly point (y, z), half width dark, half width lilac, border (0 back .. 1 belly), chevron
RG = ((668, 88, 612, 140, 31, 27, 0.62, 5), (692, 122, 616, 164, 34, 30, 0.62, 9), (697, 162, 605, 188, 35, 32, 0.62, 12), (697, 197, 593, 211, 37, 34, 0.62, 13), (702, 226, 586, 236, 43, 38, 0.66, 13),
      (722, 233, 585, 268, 48, 50, 0.70, 14), (742, 234, 590, 300, 48, 50, 0.72, 14), (757, 236, 610, 326, 47, 45, 0.74, 14), (770, 240, 632, 352, 46, 34, 0.77, 12), (780, 243, 656, 378, 46, 24, 0.80, 8), (790, 246, 702, 343, 46, 40, 0.74, 0), (803, 251, 742, 333, 46, 42, 0.74, 0), (820, 259, 780, 335, 45, 42, 0.74, 0), (848, 278, 828, 352, 42, 38, 0.66, 0),
      (880, 303, 860, 369, 36, 33, 0.56, 0), (908, 321, 890, 381, 32, 30, 0.56, 0), (937, 336, 922, 392, 29, 27, 0.56, 0), (965, 345, 958, 396, 26, 24, 0.56, 0), (993, 348, 995, 396, 24, 22, 0.56, 0), (1018, 346, 1029, 388, 22, 20, 0.56, 0), (1040, 337, 1060, 371, 19, 17, 0.56, 0), (1058, 323, 1080, 350, 16.5, 15, 0.56, 0), (1070, 308, 1092, 328, 14, 12, 0.56, 0), (1079, 290, 1101, 301, 11.5, 10, 0.56, 0))
def RP(r, x, k, v=0.0, d=None):
    """Point of a section: x = half widths already in px, k = 0 back .. 1 belly, v px along the path d."""
    y, z = r[0] + (r[2] - r[0]) * k, r[1] + (r[3] - r[1]) * k
    if d: y += d[0] * v; z += d[1] * v
    return (x, y, z)
def block(q, u, i, tone=0, dark=1):
    if dark > 1: block(q, u, i, tone, 0); [block(q, u, j, j, 0) for j in range(i + 1, i + dark)]; a, b = RG[i], RG[i + dark]
    else: a, b = RG[i], RG[i + 1]
    n = lambda p, o: (lambda L: ((o[0] - p[0]) / L, (o[1] - p[1]) / L))(max(0.1, math.hypot(o[0] - p[0], o[1] - p[1]))); dt, db = n(a[:2], b[:2]), n(a[2:4], b[2:4]); g = 1.0
    def ring(r, e, poly):                                                     # poly = (x factor, k, chevron yes / no, dark)
        o = []
        for x, k, c, dk in poly: d = (dt[0] + (db[0] - dt[0]) * k, dt[1] + (db[1] - dt[1]) * k); o.append(p3(*RP(r, x * r[4 if dk else 5], k, g * e + (r[7] * 1.55 if c else 0), d)))
        return o
    fl = lambda r: ((0.46, 0.0, 0, 1), (1.0, 0.2, 0, 1), (1.0, r[6], 0, 1), (-1.0, r[6], 0, 1), (-1.0, 0.2, 0, 1), (-0.46, 0.0, 0, 1)); lf = lambda r: r[6] - (0.2 if 7 <= RG.index(r) <= 9 else 0.07); li = lambda r: ((1.0, lf(r), 0, 0), (1.0, r[6] + 0.02, 0, 0), (0.64, 0.95, 0, 0), (0.0, 1.0, 1, 0), (-0.64, 0.95, 0, 0), (-1.0, r[6] + 0.02, 0, 0), (-1.0, lf(r), 0, 0))
    t = (("main3", "main", "main2", "main", "main3", "main"), ("main", "main", "main2", "main", "main", "main3"))[tone % 2]
    if dark: bp.loft(q, [ring(a, 1, fl(a)), ring(b, -1, fl(b))], lambda j: M[t[j]])
    if dark < 2: bp.loft(u, [ring(a, 1, li(a)), ring(b, -1, li(b))], lambda j: M[("lil2", "lil2", "lil3" if tone % 2 else "lil", "lil", "lil2", "lil2", "lil2")[j]])
    if not dark: return
    c = lambda r, e: [p3(*RP(r, x * min(r[4], r[5]) * 0.86, k, e, dt)) for x, k in ((0.4, 0.06), (0.95, 0.24), (0.9, 0.7), (0.5, 0.84), (-0.5, 0.84), (-0.9, 0.7), (-0.95, 0.24), (-0.4, 0.06))]
    bp.loft(D_(q), [c(a, -2.5), c(b, 2.5)], M["main2"])
def D_(q): return D[[k for k, v in P.items() if v is q][0]]
def ridge(c, a, b, w, cap=0.78): cry(c, (0, *a), (0, *b), w * (0.9 if cap and b[0] - a[0] < 22 else 1), (0, 0.9, 0.5) if b[1] < a[1] - 12 else (0, 0.3, 1), cap=cap, th=1.0, waist=(0.6 if b[0] - a[0] > 22 else 0.55) if cap else 0.45, under=b[0] - a[0] > 22)

def _body():
    q, g, u, f, c, d = part("Body", (0, 735, 290))
    for i, n in ((4, 2), (6, 4), (10, 1), (11, 1), (12, 1)): block(q, u, i, i // 2 + n, n)
    for a, b, w in (((742, 241), (750, 221), 15), ((828, 264), (833, 244), 13), ((795, 250), (797, 236), 12)): ridge(c, a, b, w, None)
    for a, b, w in (((765, 245), (782, 212), 26), ((794, 254), (813, 221), 25), ((826, 270), (846, 221), 34)): ridge(c, a, b, w, 0.76)
    # collar + chest gem
    n = (0, -1, 0.06); frame(g, (0, 576, 259), n, (0, 0, 1), 28, 34, 34, 8.5, 12); dia(K_(c), (0, 576, 259), n, (0, 0, 1), 18, 22.5, 22.5, 10); plate(d, [(0, 579, 236), (19, 579, 259), (0, 579, 282), (-19, 579, 259)], n, 6, "ink")
    for s in (1, -1):
        ribbon(g, [(s * 12, 579, 252), (s * 31, 588, 243), (s * 46, 603, 236), (s * 55, 632, 227)], [(s * 0.3, -1, 0.1), (s * 0.5, -1, 0.1), (s * 0.85, -0.6, 0.1), (s * 1, -0.25, 0.1)], 12.5, 11, ("gold", "goldup", "gold"))
        ribbon(g, [(s * 50.5, 694, 306), (s * 50.5, 722, 306), (s * 50.5, 734, 284), (s * 49, 778, 276)], (s, 0, 0.05), 7.5, 9, ("gold", "goldup", "gold"))
        for a, b, w, k in (((52, 706, 216), (62, 731, 160), 21, 0.5), ((43, 696, 214), (42, 711, 180), 13, None), ((61, 700, 216), (73, 716, 187), 14, None), ((52, 690, 216), (51, 698, 190), 12, None)): cry(c, a, b, w, (0.6, -0.8, 0), s, cap=k and 0.78)

def _neck():
    prev = "Body"
    for k, i in enumerate((3, 2, 1, 0)):                                    # Neck1 (low) .. Neck4 (under the head)
        r = RG[i + 1]; q, g, u, f, c, d = part(f"Neck{k + 1}", (0, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2), prev); prev = f"Neck{k + 1}"; block(q, u, i, i + 1)
        a, b, w = (((694, 213), (730, 188), 30), ((694, 178), (735, 151), 31), ((693, 143), (739, 111), 33), ((676, 101), (713, 74), 30))[k]; ridge(c, a, b, w, 0.76)
        a, b, w = (((694, 193), (716, 176), 14), ((694, 159), (715, 135), 14), ((686, 119), (704, 96), 14), ((664, 82), (674, 62), 15))[k]; ridge(c, a, b, w, None)

TJ = {13: 1, 15: 2, 17: 3, 19: 4, 21: 5}
def _tail():
    prev = "Body"; q = None
    for i in range(13, 23):
        if i in TJ: r = RG[i]; key = f"Tail{TJ[i]}"; q, g, u, f, c, d = part(key, (0, (r[0] + r[2]) / 2, (r[1] + r[3]) / 2), prev); prev = key
        block(q, u, i, i)
    for k, big, sm in (("Tail1", (((855, 287), (864, 254), 25), ((880, 305), (892, 257), 33)), (((905, 319), (905, 292), 16),)), ("Tail2", (((930, 335), (935, 285), 33),), (((950, 343), (951, 317), 15),)), ("Tail3", (((974, 350), (976, 305), 30),), (((997, 351), (997, 329), 14),)),
                       ("Tail4", (((1020, 347), (1018, 309), 26),), (((1042, 337), (1037, 322), 12),)), ("Tail5", (((1059, 324), (1049, 299), 19),), ())):
        for a, b, w in big: ridge(C[k], a, b, w, 0.76)
        for a, b, w in sm: ridge(C[k], a, b, w, None)
    # tail tip: straight up, the same from the side and from behind
    q, g, u, f, c, d = part("TailTip", (0, 1090, 292), prev); o = (0, 1090, 249); blk(q, (0, 1089, 300), (0, 1090, 272), (1, 0, 0), 20, 20, "main", w1=16, t1=16)
    dn = V((0.707, -0.707, 0)); dr = V((0.707, 0.707, 0)); dia(K_(c), o, dn, (0, 0, 1), 35, 36, 36, 18, free=True); octa(c, (0, 1090, 217), 15, 25, 18, "m")
    pt = lambda t, z: tuple(V((0, 1090, z)) + dr * t + dn * 10); ribbon(g, [pt(-33, 250), pt(0, 285), pt(33, 250)], dn, 10, 20, ("goldup", "gold"), gap=0.2)          # V in the diagonal plane: readable from the side, from behind and in 3/4
    for x, y, b, w in ((0, 16, 322, 16), (0, -15, 305, 13), (14, 0, 308, 13), (-14, 0, 308, 13)): cry(c, (x * 0.6, 1090 + y * 0.6, 284), (x * 1.25, 1090 + y * 1.1, b), w, (1, 0.3, 0), waist=0.45)

# ---------------------------------------------------------------- head
def _head():
    h, g, u, f, c, d = part("Head", (0, 655, 112), "Neck4")
    def S(y, hw, t, b, k=0.55, e=0.3): return [p3(x, y, z) for x, z in ((-hw * k, t), (hw * k, t), (hw, t + (b - t) * e), (hw, b - (b - t) * 0.12), (hw * 0.86, b), (-hw * 0.86, b), (-hw, b - (b - t) * 0.12), (-hw, t + (b - t) * e))]
    T = lambda j: M[("main3", "main", "main", "main2", "main2", "main2", "main", "main")[j]]
    bp.loft(h, [S(530, 12, 100, 109), S(535, 19, 95, 114), S(543, 21, 93, 115), S(556, 20.5, 93.5, 113), S(574, 24.5, 92, 111), S(592, 31, 88, 109)], T)                       # snout
    bp.loft(h, [S(573, 17, 84, 106), S(586, 29, 72, 108), S(606, 39, 66, 113, 0.5), S(636, 43, 66, 121, 0.5), S(664, 34, 80, 128, 0.5)], T)                              # skull
    for s in (1, -1):
        m = lambda *p: mir(s, p)
        hx(h, [m(30, 596, 100), m(41, 618, 98), m(42, 620, 116), m(29, 598, 110)], [m(22, 640, 96), m(42, 646, 92), m(43, 646, 122), m(22, 640, 122)], "main")             # cheek
        # nostril, eye with dark socket
        hx(h, [m(3, 533, 94), m(13, 533, 93), m(19, 537, 102), m(5, 531, 101)], [m(5, 552, 91), m(13, 553, 91), m(17, 553, 102), m(5, 552, 100)], "main3"); hx(h, [m(6, 538, 89.5), m(13, 539, 89.5), m(15, 533.5, 94), m(4, 532.5, 94)], [m(6, 552, 90), m(13, 552, 90), m(15, 554, 95), m(4, 554, 95)], "main3")
        plate(d, [m(6, 529, 100), m(8.5, 531, 94.5), m(14, 532.5, 95), m(17.5, 535, 99.5), m(13, 532, 102.5)], (s * 0.45, -1, 0.35), 3, "ink")
        en = V((s * 0.62, -0.8, 0.06)).normalized(); E = [(14, 578, 93), (19, 581, 85.5), (35, 596, 81.5), (33, 594, 90), (25, 588, 94.5)]; off = lambda p, k: tuple(V(m(*p)) + V((en.x, en.y, -en.z)) * k); cc = V((25, 587, 88.5))
        plate(h, [off(tuple(cc + (V(p) - cc) * 1.35), 2.2) for p in E], en, 9, "main2"); plate(d, [off(tuple(cc + (V(p) - cc) * 1.16), 3.0) for p in E], en, 6, "ink"); plate(d, [off(p, 3.8) for p in E], en, 6, "eye"); plate(d, [off(p, 4.4) for p in ((24, 587, 85), (29, 591, 83.5), (28, 590, 87), (24, 587, 89))], en, 3, "eye2")
        # gold brow: two blocks, pointed outer end
        ribbon(g, [m(11, 567, 83), m(27, 584, 77), m(36, 603, 73.5)], [(s * 0.45, -0.8, 0.5), (s * 0.7, -0.6, 0.4), (s * 0.85, -0.4, 0.4)], 10, 13, ("gold", "goldup")); hx(g, [m(25, 599, 69), m(37, 602, 69), m(41, 606, 79), m(27, 604, 80)], [m(33, 626, 60), m(44, 628, 59), m(47, 628, 68), m(36, 628, 71)], "gold")
        # horn socket + horn
        K = lambda y, z, r, x: [p3(*m(x + r * math.cos(t), y + 0.55 * r * math.sin(t) * 0.8, z + r * math.sin(t) * 0.75)) for t in [math.pi / 3 * j + 0.3 for j in range(6)]]
        bone(h, [(33, 622, 88), (45, 640, 70), (53, 651, 61)], (34, 31, 27), (0.6, -0.8, 0), ("main", "main3"), s=s, ch=0.3)
        HN = ((50, 645, 64), (66, 668, 50), (74, 682, 38), (68, 692, 26), (51, 703, 8)); HW = (25, 27, 24, 16, 1.0); hp = [V(m(*p)) for p in HN]; R = []
        for i, p in enumerate(hp):
            t = (hp[min(i + 1, 4)] - hp[max(i - 1, 0)]).normalized(); t = V((t.x, t.y, -t.z)); n = V((s * 0.5, -0.9, 0.1)); n = (n - t * n.dot(t)).normalized(); v = t.cross(n); R.append([p3(*p) + (n * math.cos(a) + v * math.sin(a)) * (HW[i] / 200) for a in [math.pi / 3 * j for j in range(6)]])
        bp.shell(K_(c), R, M, lambda i, j: "c" + ((("mid", "deep2", "deep2", "deep2", "mid2", "rim") if s > 0 else ("rim", "mid2", "deep2", "deep2", "deep2", "mid"))[j] if i % 2 else (("mid2", "mid", "deep2", "deep", "mid", "pale") if s > 0 else ("pale", "mid", "deep", "deep2", "mid", "mid2"))[j]), ("cdeep", "cpale"))
        # crown, cheeks
        for a, b, w in (((15, 594, 72), (27, 621, 39), 19), ((29, 608, 70), (41, 639, 47), 15)): cry(c, a, b, w, (0.25, -0.9, 0.4), s, waist=0.5)
        for a, b, w in (((34, 626, 99), (79, 680, 88), 22), ((34, 626, 111), (80, 676, 122), 22), ((33, 622, 121), (65, 658, 147), 20), ((29, 630, 129), (45, 654, 157), 15)): cry(c, a, b, w, (0.45, -0.9, 0.2), s, waist=0.5, th=0.75)
        for a, b, w in (((35, 597, 101), (56, 630, 95), 11), ((35, 597, 109), (56, 628, 112), 11), ((35, 598, 116), (52, 620, 131), 11)):
            A, B = p3(*m(*a)), p3(*m(*b)); bp.cut(g, A, B, w / 100, V((s * 0.7, -0.7, 0.2)), M, (("gold", "gold2", "gold2", "gold2", "gold", "goldup"),) * 2, waist=0.5, foot=0.3)
        # upper teeth
        for x, y, z, L, w in ((3.5, 534, 115, 7, 5.5), (9.5, 535, 115, 8, 5.5), (16, 539, 114, 17, 8.5), (17, 551, 112, 12, 7), (17.5, 561, 111, 9.5, 6.5), (19, 571, 109.5, 9, 6.5), (21.5, 581, 108, 8, 6), (24, 590, 107, 7, 5.5)): tooth(h, m(x, y, z), m(x * 0.97, y + 1.5, z + L), w, s)
    cry(c, (0, 584, 73), (0, 609, 13), 29, (0, -0.9, 0.5), waist=0.5); ridge(c, (648, 73), (662, 50), 17, None)
    fn = (0, -0.88, 0.5); frame(g, (0, 563.5, 75), fn, (0, 0.5, 0.88), 15.5, 17, 16, 5.5, 9); dia(K_(c), (0, 563.5, 75), fn, (0, 0.5, 0.88), 9.5, 11, 10.5, 6); plate(d, [(0, 571, 64), (10, 566, 75), (0, 560, 87), (-10, 566, 75)], fn, 5, "ink")
    # mouth inside (upper)
    bp.loft(h, [[p3(x, 548, z) for x, z in ((-13, 111), (13, 111), (13, 113.5), (-13, 113.5))], [p3(x, 606, z) for x, z in ((-26, 106), (26, 106), (26, 113), (-26, 113))]], M["mouth2"]); hx(h, [(-27, 604, 106), (27, 604, 106), (25, 608, 142), (-25, 608, 142)], [(-27, 618, 106), (27, 618, 106), (25, 618, 142), (-25, 618, 142)], "mouth")
    # ---- lower jaw
    q, g2, u2, f2, c2, d2 = part("Jaw", (0, 622, 122), "Head"); J = lambda t, x, o: (x, 616 + (560 - 616) * t, 131 + (159 - 131) * t + o)                              # t = hinge .. tip, o = below the gum line
    for s in (1, -1):
        m = lambda *p: mir(s, p)
        extr(u2, lambda x, y, z: p3(s * x, y, z), [(603, 130), (633, 130), (633, 143), (613, 141)], 24, 32, "lil2", 2); bp.loft(u2, [[p3(*m(*p)) for p in r] for r in (((26, 602, 113), (39.5, 604, 114), (42, 627, 117), (26, 630, 117)), ((24, 603, 130), (37, 605, 130), (40, 633, 136), (24, 633, 136)), ((22, 608, 143), (31, 608, 143), (31, 630, 147), (22, 630, 147)))], M["lil"])
        bp.hexa(u2, [p3(*m(24, 612, 121)), p3(*m(38, 612, 121)), p3(*m(36, 615, 141)), p3(*m(24, 615, 141))], [p3(*m(15, 560, 154)), p3(*m(24, 562, 154)), p3(*m(22, 566, 168)), p3(*m(14, 566, 168))], M["lil3" if s > 0 else "lil"])
        for x, y, z, L, w in ((3.2, 558, 157, 7.5, 5.5), (9, 558.5, 157, 8, 5.5), (16.5, 562, 156, 17, 8.5), (18.5, 572, 150, 9, 6.5), (21, 581, 145, 9, 6.5), (23.5, 590, 140, 8.5, 6), (26, 598, 135, 8, 6)): tooth(u2, m(x, y, z), m(x * 1.0, y - 1.5, z - L), w, s)
        hx(u2, [m(0, 556, 161), m(19, 559, 160), m(12, 566, 174), m(0, 564, 172)], [m(0, 578, 160), m(21, 578, 158), m(16, 576, 169), m(0, 577, 168)], "lil")                # chin: two wedges with a notch
    hx(u2, [(-22, 556, 153), (22, 556, 153), (17, 557, 167), (-17, 557, 167)], [(-21, 567, 153), (21, 567, 153), (20, 570, 168), (-20, 570, 168)], "lil3")
    hx(u2, [(-17, 565, 157), (17, 565, 157), (16, 568, 167), (-16, 568, 167)], [(-27, 614, 130), (27, 614, 130), (26, 616, 142), (-26, 616, 142)], "mouth")
    for a, b, w0, w1, t0, t1, mt in (((610, 127), (597, 127), 22, 25, 12, 13, "tongue2"), ((597, 127), (583, 137), 25, 24, 13, 12, "tongue"), ((583, 137), (571, 149), 24, 16, 12, 7, "tongue")):
        for s in (1, -1): blk(u2, (s * w0 * 0.26, *a), (s * w1 * 0.26, *b), (0, -0.4, 1), w0 * 0.5, t0, mt, w1=w1 * 0.5, t1=t1, ch=0.3)

def tooth(q, a, b, w, s=1):
    A, B = p3(*a), p3(*b); bp.cut(q, A, B, w / 100, V((s * 0.5, -0.9, 0)), M, (("ivory", "ivory2", "ivory2", "ivory2", "ivory", "ivory"),) * 2, waist=0.35, foot=0.9, th=0.9)

# ---------------------------------------------------------------- legs
def toes(u, q, s, cx, ys, xs, w):
    """Blunt curved claws with a dark knuckle; ys = (root, tip) per claw, the inner claw stands furthest forward."""
    for k, x in enumerate(xs):
        y0, y1 = ys[k]; L = y1 - y0; sp = (x - cx) * 0.22; R = []; lb(q, [(x, y0 - 1, 402, w * 0.5, 9), (x, y0 - 2, 408, w * 0.56, 11), (x, y0 - 2, 430, w * 0.56, 11)], LEG, s=s)
        for t, z0, z1, e in ((0.0, 404, 428, 0.9), (0.28, 401, 427, 1.0), (0.56, 404, 427, 0.97), (0.82, 412.5, 429, 0.78), (1.0, 425, 430, 0.4)):
            h = w / 2 * e; X0 = x + sp * t; R.append([p3(s * (X0 + a * h), y0 + L * t, z) for a, z in ((-0.5, z0), (0.5, z0), (1, z0 + (z1 - z0) * 0.4), (0.8, z1), (-0.8, z1), (-1, z0 + (z1 - z0) * 0.4))])
        bp.loft(u, R, lambda j: M[("claw", "claw", "claw2", "claw2", "claw2", "claw")[j]])
def cuff(g, s, cx, cy, rx, ry, z0, z1):
    """Gold band above a foot: 4 corner pieces with seams in the middle of every side."""
    for a, b, m in ((1, -1, "gold"), (-1, -1, "goldup"), (1, 1, "gold2"), (-1, 1, "gold")):
        f = lambda z, e: [p3(s * (cx + a * 0.35), cy + b * 0.35, z), p3(s * (cx + a * 0.35), cy + b * (ry + e), z), p3(s * (cx + a * (rx + e - 5)), cy + b * (ry + e), z), p3(s * (cx + a * (rx + e)), cy + b * (ry + e - 5), z), p3(s * (cx + a * (rx + e)), cy + b * 0.35, z)]
        bp.loft(g, [f(z1, 1.5), f(z1 - 4, 1.5), f(z0, -1)], M[m])
def _shoulder():
    for s, e in ((1, "L"), (-1, "R")):
        q, g, u, f, c, d = part(f"Shoulder{e}", (s * 83, 668, 250), "Body"); lb(q, [(83, 668, 244, 25, 34), (83, 668, 250, 32, 41), (83, 668, 264, 33, 42)], LEG, s=s)
        def PS(a, h, o): r = math.radians(a); return p3(s * (83 + (34 + o) * math.sin(r)), 668 - (43 + o) * math.cos(r), h)
        pts = []
        for k in range(16): up = k % 2 == 0; lo = 6 * max(0.0, math.sin(math.radians(22.5 * k))); pts.append((22.5 * k + 11.25, (234 if up else 253) + lo * 0.4, (250 if up else 271) + lo * 0.5, 1 if up else 2))
        band(g, PS, pts, 7, ("goldup", "gold", "gold2", "gold"), grp=1)
        for a, b, w, k in (((82, 676, 258), (83, 678, 173), 35, 0.5), ((62, 648, 258), (57, 640, 196), 27, None), ((94, 650, 260), (104, 642, 204), 27, None), ((78, 696, 258), (77, 709, 198), 27, None), ((103, 686, 260), (113, 698, 212), 24, None), ((110, 662, 262), (124, 660, 230), 18, None), ((90, 706, 260), (94, 724, 217), 20, None)): cry(c, a, b, w, (0.65, -0.75, 0), s, cap=k, waist=0.58)
def _legs():
    for s, e in ((1, "L"), (-1, "R")):
        m = lambda *p: mir(s, p)
        # ---- front
        q, g, u, f, c, d = part(f"ThighF{e}", m(90, 667, 262), "Body"); lb(q, [(83, 666, 250, 29, 36), (84, 665, 280, 35.5, 42), (85, 665, 296, 30, 36)], LEG, s=s); lb(q, [(86, 665, 297, 26, 32), (88, 665, 324, 27.5, 33)], LEG, s=s); lb(q, [(86, 665, 285, 24, 30), (89, 664, 318, 25.5, 31.5), (90, 662, 344, 24, 28)], "main2", s=s)
        q, g, u, f, c, d = part(f"ShankF{e}", m(90, 650, 328), f"ThighF{e}"); lb(q, [(89, 665, 325.5, 28, 35), (91, 662, 345, 27, 31), (97, 657, 396, 29, 26)], LEG, s=s)
        n = V((s * 0.1, -1, 0.08)); fc = m(97, 620, 364); hx(g, [m(86, 633, 368), m(109, 633, 368), m(115, 630, 394), m(81, 630, 394)], [m(87, 625, 368), m(108, 625, 368), m(111, 624, 394), m(85, 624, 394)], "main2"); frame(g, fc, n, (0, 0, 1), 21.5, 28, 28, 6.5, 11); dia(K_(c), fc, n, (0, 0, 1), 14, 18.5, 18.5, 9); plate(d, [m(97, 623, 344), m(112, 624, 364), m(97, 623, 384), m(82, 623, 364)], n, 5, "ink")
        ribbon(g, [m(78, 622, 364), m(64, 633, 362), m(61, 655, 364), m(63, 682, 366)], [(-s * 0.4, -1, 0), (-s * 0.8, -0.6, 0), (-s, 0, 0), (-s, 0.3, 0)], 9, 8, ("gold", "goldup", "gold"))
        for a, b, w, k in (((112, 658, 372), (138, 689, 312), 27, 0.5), ((110, 644, 372), (121, 648, 330), 18, None), ((113, 664, 384), (142, 702, 346), 22, None), ((112, 646, 392), (138, 676, 360), 20, None), ((115, 660, 392), (142, 697, 373), 18, None)): cry(c, a, b, w, (0.8, -0.6, 0.1), s, cap=k and 0.78)
        q, g, u, f, c, d = part(f"FootF{e}", m(90, 655, 400), f"ShankF{e}"); cuff(g, s, 99, 645, 35, 40, 391, 406); lb(q, [(99, 652, 404, 31, 33), (100, 654, 430, 33, 34)], LEG, s=s); toes(u, q, s, 100, ((622, 571), (623, 576), (629, 588)), (75, 101, 127), 23.5)
        # ---- hind
        q, g, u, f, c, d = part(f"ThighH{e}", m(79, 808, 300), "Body"); H8 = ((788, 257), (829, 259), (852, 299), (831, 344), (789, 344), (767, 303)); hc = (809, 301); H = lambda x, k: [p3(s * x, hc[0] + (y - hc[0]) * k, hc[1] + (z - hc[1]) * k) for y, z in H8]
        bp.loft(q, [H(38, 0.82), H(56, 1.0), H(98, 1.0), H(115, 0.7)], lambda j: M[("main3", "main", "main2", "main2", "main2", "main")[j]])
        W = [(112, 772, 318), (114, 789, 339), (114, 831, 339), (114, 850, 307)]; N = [(0.85, -0.5, -0.1), (0.85, -0.2, -0.4), (0.85, 0.2, -0.4), (0.85, 0.5, -0.1)]; ribbon(g, [m(*w) for w in ((105, 855, 317), (97, 857, 326), (67, 857, 325), (52, 855, 309))], [(s * a, b, -0.35) for a, b in ((0.7, 0.8), (0.25, 1), (-0.25, 1), (-0.7, 0.8))], 11.5, 13, ("gold", "gold2", "gold")); ribbon(g, [m(*w) for w in W], [(s * a, b, k) for a, b, k in N], 11.5, 13, ("goldup", "gold", "goldup", "gold", "gold2", "gold"))
        lb(q, [(79, 812, 334, 29, 38), (80, 820, 350, 31, 40), (81, 828, 368, 27, 31)], LEG, s=s); lb(q, [(80, 822, 350, 23, 25), (80, 830, 378, 22, 22)], "main2", s=s)
        q, g, u, f, c, d = part(f"ShankH{e}", m(79, 830, 360), f"ThighH{e}"); lb(q, [(79, 830, 358, 25, 27), (78, 834, 396, 28, 26)], LEG, s=s)
        for a, b, w in (((90, 853, 391), (94, 866, 354), 20), ((101, 851, 391), (112, 874, 364), 16), ((78, 855, 392), (80, 872, 374), 15)): cry(c, a, b, w, (0.5, 0.8, 0.1), s)
        q, g, u, f, c, d = part(f"FootH{e}", m(79, 836, 400), f"ShankH{e}"); cuff(g, s, 78, 834, 33, 31, 392, 406); lb(q, [(79, 842, 404, 30, 23), (80, 844, 430, 32, 23)], LEG, s=s); toes(u, q, s, 80, ((828, 781), (829, 785), (834, 796)), (57, 80, 103), 21)

# ---------------------------------------------------------------- wings: points from FRONT (x, z) + SIDE (y, z)
WP = dict(root=(44, 716, 222), arm=(80, 745, 188), elb=(113, 773, 153), wri=(127, 786, 70), p1=(165, 842, 66), p2=(200, 895, 83), p3=(228, 941, 114), tip=(250, 979, 150), o1=(237, 962, 172), oend=(245, 982, 225),
          fm=(155, 842, 117), fk=(180, 886, 156), fe=(183, 901, 226), ftip=(181, 903, 262), n1=(140, 825, 157), n2=(136, 812, 187), vx=(137, 817, 216), mi=(158, 850, 203), b0=(60, 728, 226), b1=(98, 780, 209), n3=(212, 918, 149), p23=(214, 918, 107), mo=(212, 932, 193),
          a1=(228, 957, 202), a2=(197, 916, 203), a3=(170, 876, 207), a4=(147, 833, 204), a5=(117, 798, 206))
YAW = 6
def _wings():
    """The measured wing plane is turned YAW degrees forwards round the root: otherwise the far wing is edge-on in the 3/4 view (the concept shows both)."""
    r = WP["root"]; cs, sn = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); K = {k: (r[0] + (x - r[0]) * cs + (y - r[1]) * sn, r[1] - (x - r[0]) * sn + (y - r[1]) * cs, z) for k, (x, y, z) in WP.items()}; tw = lambda x, y, z: (r[0] + (x - r[0]) * cs + (y - r[1]) * sn, r[1] - (x - r[0]) * sn + (y - r[1]) * cs, z)
    for s, e in ((1, "L"), (-1, "R")):
        m = lambda *p: mir(s, tw(*p)); mk = lambda *p: mir(s, p); out = (0.645, -0.757, 0.1)
        q, g, u, f, c, d = part(f"Wing{e}", mk(*K["root"]), "Body"); q2, g2, u2, f2, c2, d2 = part(f"WingTip{e}", mk(*K["wri"]), f"Wing{e}")
        bone(q, [K["root"], K["arm"], K["elb"]], (40, 35, 29), out, ("main", "main3"), t=(34, 30, 27), s=s); bone(q, [K["elb"], tw(120, 780, 112), K["wri"]], (30, 27, 27), out, ("main3", "main"), t=(28, 26, 26), s=s)
        bone(q, [tw(128, 788, 74), K["fm"], K["fk"]], (17, 17, 17), out, ("main", "main3"), t=(17, 16, 16), s=s); bone(q, [K["fk"], K["fe"], K["ftip"]], (17.5, 15, 1.5), out, ("main", "main2"), t=(16, 14, 1.5), s=s)
        bone(q2, [tw(129, 788, 64), K["p1"], K["p2"], K["p3"]], (21, 19, 17, 17), out, ("main", "main3", "main"), t=(20, 18, 16, 15), s=s); bone(q2, [tw(226, 938, 118), K["o1"], K["oend"]], (14, 12, 1.5), out, ("main", "main2"), t=(14, 12, 1.5), s=s)
        A, B = V(K["p3"]), V(K["tip"]); bp.cut(K_(c2), p3(*mk(*(A - (B - A) * 0.16))), p3(*mk(*B)), 0.25, V(mk(*out)), M, tuple(tuple("c" + k for k in r) for r in TONE), waist=0.25, foot=0.86, th=0.9)
        # clasp, gold V, wrist crystals
        a, b = V(K["p1"]).lerp(V(K["p2"]), 0.72), V(K["p2"]).lerp(V(K["p3"]), 0.12); blk(g2, mk(*a), mk(*b), V(mk(*out)), 26, 23, "gold", w1=25, t1=22, ch=0.2)
        for sg in (1, -1):
            o = V((0.72, -0.68, 0)) * sg; cv = V((128, 786, 0)) + V((0.72, -0.68, 0)) * (15 * sg + 0); dr = V((0.68, 0.72, 0)); pt = lambda t, z: m(*(cv + dr * t + V((0, 0, z)))); ribbon(g, [pt(-28, 60), pt(0, 79), pt(28, 60)], mk(*(V(out) * sg)), 13, 14, ("goldup", "gold"), gap=0.2)
        for sg in (1, -1): o2 = V((0.68, 0.72, 0)) * (14 * sg); dbl(K_(c), m(*(V((130, 787, 70)) + o2)), m(*(V((131, 787, 26)) + o2)), 19, mk(*out), waist=0.5)
        blk(q, m(128, 787, 74), m(128.5, 787, 59), mk(*out), 27, 25, "main3", w1=22, t1=20)
        # membrane: dark seam sheet + panels on both sides of it
        pan = (("wri", "fm", "n1"), ("wri", "n1", "n2", "elb"), ("elb", "n2", "vx", "a5", "b1", "b0", "arm"), ("n1", "fm", "fk", "mi", "n2"), ("n2", "mi", "a4", "vx"), ("fk", "fe", "a3", "mi")); pan2 = (("wri", "p1", "p2", "p23", "n3", "fk", "fm"), ("p23", "p3", "o1", "n3"), ("n3", "o1", "oend", "a1", "mo", "a2", "fe", "fk"))
        for pp, sk, dd, t0 in ((pan, f, d, ("mem", "mem2", "mem", "mem3", "mem2", "mem")), (pan2, f2, d2, ("mem", "mem2", "mem3"))):
            for i, ks in enumerate(pp): ct_ = (V(K["o1"]) + V(K["fk"])) / 2 if "mo" in ks else None; film(dd, [K[k] for k in ks], 1.6, "memline", s, out, ctr=ct_); film(sk, [K[k] for k in ks], 3.4, t0[i], s, out, shrink=1.0, ctr=ct_)

STEPS = [("materials", _materials), ("body", _body), ("neck", _neck), ("tail", _tail), ("head", _head), ("shoulders", _shoulder), ("legs", _legs), ("wings", _wings)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, G, U, F, K, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    line = bk.glow_mat(f"{NAME}_CrystalOutline", (0.012, 0.0, 0.02), 1.0); line.use_backface_culling = True
    fams = ((G, ("gold", "gold2", "goldup"), "goldedge", 0.011), (U, ("lil", "lil2", "lil3"), "liledge", 0.0055), (F, ("mem", "mem2", "mem3"), "mem3", 0.003))
    for k in list(P):                                          # dict order = parents first
        if len(P[k].bm.faces): bp.finish_edges(P[k], [M[x] for x in ("main", "main2", "main3")], M["edge"], width=0.0065)
        else: P[k].finish()
        for fam, ms, e, w in fams:
            if len(fam[k].bm.faces): bp.finish_edges(fam[k], [M[x] for x in ms], M[e], width=w)
        if len(D[k].bm.faces): D[k].finish()
        for fam, em in ((C, "mpale"), (K, "cpale")):            # crystals: light cut edges + coloured outline
            if not len(fam[k].bm.faces): continue
            fam[k].mats.append(M[em]); e = len(fam[k].mats) - 1; ob = fam[k].finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.0045; b.angle_limit = math.radians(13); b.material = e; ob.data.materials[-1] = line
    if hasattr(plates, "dragon_shrine"): PL.update(plates.dragon_shrine(NAME, 2.75, source=(1.0, -1.1)))
    return P

FRAMES, HIT = 210, 106
CHAIN = ("TailTip", "Tail5", "Tail4", "Tail3", "Tail2", "Tail1", "Body", "Neck1", "Neck2", "Neck3", "Neck4", "Head")          # way of the light while he charges

def animate(wild=0.5, frames=FRAMES):
    """7 s loop, crystal roar: breathes, pulls back his neck while the light runs from the tail gem along the ridge into horns and eyes, stamps with the left front foot (HIT),
    whips the head forwards and roars a crystal beam with a wing beat; hexagon light wave, eggs rock, he shakes his head and calms down."""
    import bpy
    c, L, H = bk.controller(NAME, wild), frames, HIT; b = P["Body"]; h = H + 6; e_ = h + 42                                     # h = roar starts, e_ = roar ends
    rot = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "rotation_euler", ax, keys, L, idle, math.pi / 180); loc = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "location", ax, keys, L, idle)
    # body: + around X = front down
    rot("Body", 0, [(44, 0), (80, -5), (96, -6), (H, 3.5), (h + 6, 2), (e_, 2), (e_ + 34, 0)], (0.35, 3, 0.4)); rot("Body", 1, [(54, 0), (74, -2.6), (97, -2.8), (H + 2, 1.2), (h + 14, 0), (L, 0)], (0.3, 1, 1.0)); rot("Body", 2, [(44, 0), (84, -3), (H, 2), (e_, 2), (e_ + 34, 0)])
    loc("Body", 0, [(54, 0), (74, -0.09), (97, -0.1), (H + 2, 0.03), (h + 18, 0)]); loc("Body", 1, [(44, 0), (80, 0.13), (96, 0.15), (H + 2, -0.1), (h + 6, -0.13), (e_, -0.11), (e_ + 34, 0)]); loc("Body", 2, [(44, 0), (80, -0.07), (97, -0.05), (H + 1, -0.13), (h + 8, -0.07), (e_, -0.06), (e_ + 34, 0)], (0.016, 3, 0))
    # neck: S-curve back, then it shoots forwards joint after joint
    for i, (bk_, fw) in enumerate(((-9, 10), (-8, 9), (3, -3), (9, -10))):
        rot(f"Neck{i + 1}", 0, [(44 + 2 * i, 0), (82 + 2 * i, bk_), (H - 2 + i, bk_ * 1.12), (h + i, fw * 1.25), (h + 8 + i, fw), (e_, fw * 0.9), (e_ + 32 + i, 0)], (0.7, 3, 0.6 - 0.5 * i)); rot(f"Neck{i + 1}", 2, [(4, 0), (18 + i, 2.0), (34 + i, 2.0), (52 + i, 0), (H - 2, 0), (h + 2 + i, -0.8), (e_, -0.8), (e_ + 30 + i, 0)], (0.8, 1, 2 - 0.6 * i))
    wob = lambda v, a, n=5, st=6: [(a, 0)] + [(a + 5 + st * j, v * (-1) ** j * (1 - j / (n + 1))) for j in range(n)] + [(a + 8 + st * n, 0)]
    rot("Head", 0, [(44, 0), (84, 12), (H, 14), (h + 4, -14), (e_, -12), (e_ + 30, 0)], (0.8, 3, 1.6)); rot("Head", 2, [(4, 0), (18, 5), (34, 5), (52, 0)] + wob(9, e_ + 8)); rot("Head", 1, [(h + 2, 0), (h + 7, 1.8), (h + 13, -1.8), (h + 19, 1.6), (h + 25, -1.6), (h + 31, 1.2), (h + 37, -0.8), (e_ + 4, 0)] + wob(5, e_ + 10)[1:])
    rot("Jaw", 0, [(1, 0), (14, -9), (40, -9), (62, -19), (H - 2, -21), (h + 3, 8), (h + 12, 6), (h + 24, 8), (e_, 6), (e_ + 12, -12), (e_ + 34, 0)], (0.8, 6, 0))
    # tail: wave from root to tip, lifts while charging, whips at the hit
    for i in range(6):
        k = f"Tail{i + 1}" if i < 5 else "TailTip"; rot(k, 2, None, (2.2 + 0.5 * i, 2, -0.65 * i)); rot(k, 0, [(44 + 3 * i, 0), (86 + 2 * i, 3.2), (H + i, 3.2), (h + 4 + 2 * i, -1.0 if i < 4 else -3), (h + 14 + 2 * i, 1.6), (e_ + 30, 0)], (0.5, 2, 1 - 0.5 * i))
    # wings: open while charging, one strong beat with the roar, half open again
    for s, e in ((1, "L"), (-1, "R")):
        rot(f"Wing{e}", 2, [(46, 0), (84, -26 * s), (H, -28 * s), (h + 6, -14 * s), (h + 18, -22 * s), (e_, -20 * s), (e_ + 34, 0)], (0.8, 1, 0.5)); rot(f"Wing{e}", 1, [(46, 0), (84, -13 * s), (H - 2, -17 * s), (h + 5, 11 * s), (h + 16, -7 * s), (h + 27, 4 * s), (e_, -3 * s), (e_ + 34, 0)], (1.5 * s, 3, 2.6)); rot(f"Wing{e}", 0, [(46, 0), (84, 4), (H, 5), (h + 5, -4), (h + 18, 0)])
        rot(f"WingTip{e}", 1, [(50, 0), (88, -3 * s), (H + 2, -4 * s), (h + 9, 4.5 * s), (h + 20, -2.5 * s), (h + 31, 1.5 * s), (e_ + 30, 0)], (0.9 * s, 3, 1.8))
    # legs: all joints by IK; the left front foot lifts, hangs, hits the floor
    F = lambda a, b_: [((a - 735) / 100, 0.6), ((b_ - 735) / 100, 0.6)]; legs = []
    for e in "LR":
        legs.append(dict(hip=P[f"ThighF{e}"], knee=P[f"ShankF{e}"], foot=P[f"FootF{e}"], sole=F(571, 686), path=[(70, 0, 0, 0), (80, 0.02, 0.1, 10), (90, -0.1, 0.4, 24), (98, -0.2, 0.52, 12), (101, -0.18, 0.47, 4), (H, 0, 0, 0)] if e == "L" else None)); legs.append(dict(hip=P[f"ThighH{e}"], knee=P[f"ShankH{e}"], foot=P[f"FootH{e}"], sole=F(781, 866)))
    leg_rig.solve(b, legs, L, 0.6); sc = bpy.context.scene; r0 = {e: (P[f"Shoulder{e}"].obj.location.copy(), P[f"ThighF{e}"].pivot - b.pivot) for e in "LR"}
    for f in range(1, L + 2):                                               # shoulder armour rides on the thigh, otherwise the leg breaks through the gold band
        sc.frame_set(f)
        for e in "LR":
            t, o = P[f"ThighF{e}"].obj, P[f"Shoulder{e}"].obj; o.location = r0[e][0] + (t.location - r0[e][1]); o.rotation_euler = [x * 0.55 for x in t.rotation_euler]; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    # glow: own copy of the crystal materials per joint, so the light can travel
    fams = [m for m in M if m[0] in "mc" and m[1:] in CRY["m"]]
    for n, k in enumerate(CHAIN):
        a = 46 + 4.2 * n; done = {}
        for o in (C[k].obj, K[k].obj) if len(C[k].bm.faces if not C[k].obj else [1]) else ():
            if not o: continue
            for j, m in enumerate(o.data.materials):
                fk = next((x for x in fams if M[x] == m), None)
                if fk: done.setdefault(fk, m.copy()); done[fk].name = f"{m.name}_{k}"; o.data.materials[j] = done[fk]
        for fk, m in done.items(): v = 1.0 if fk[0] == "c" else 0.8; plates.glow_keys(m, [(a, 0), (a + 8, 0.95 * v), (a + 22, 0.4 * v), (H, 0.5 * v), (h + 2, 0.8 * v), (e_ + 34, 0)], c, 0.05 if fk[0] == "m" else 0.02, idle=(0.05, 3, 0.5 - 0.5 * n, L))
    for fk in fams: v = 0.9 if fk[0] == "c" else 0.6; plates.glow_keys(M[fk], [(70, 0), (H - 2, 0.35 * v), (H + 4, 0.9 * v), (h + 24, 0.45 * v), (e_ + 34, 0)], c, 0.04 if fk[0] == "m" else 0.02, idle=(0.05, 3, 0.4, L))
    for k in ("eye", "eye2"): plates.glow_keys(M[k], [(84, 0), (100, 1.8), (e_, 1.4), (e_ + 34, 0)], c, 0.03, idle=(0.12, 3, 0, L))
    _beam(c, h, e_)
    feet = [(s * x / 100, (y - 735) / 100) for s in (1, -1) for x, y in ((66, 580), (134, 590), (66, 686), (134, 686), (100, 630), (48, 785), (112, 795), (48, 866), (112, 866))]; plates.animate_dragon_shrine(PL, c, L, H, feet)

def _beam(c, h, e_):
    """Crystal beam out of the mouth: cyan core, magenta twisted shards round it (children of the head), loose crystals fly along. Scale 0 outside the roar."""
    import bpy
    hd = P["Head"]; o = p3(0, 590, 134); dv = V((0, -1, 0)); TILT = math.radians(11); rx, ry = X, dv.cross(X).normalized(); rnd = random.Random(8); LB = 2.35
    R_ = lambda t, r, n, a0: [o + dv * (LB * t) + (rx * math.cos(a) + ry * math.sin(a)) * r for a in [a0 + 2 * math.pi * i / n for i in range(n)]]
    core = bp.FPart(f"{NAME}_BeamCore", o, hd, outline=False, bevel=False); bp.loft(core, [R_(0, 0.05, 6, 0), R_(0.12, 0.10, 6, 0.2), R_(0.55, 0.16, 6, 0.6), R_(0.82, 0.19, 6, 0.9), R_(1.08, 0.02, 6, 1.1)], lambda j: M[("cpale", "crim", "cmid2", "cpale", "crim", "cmid")[j]]); core.finish()
    sw = bp.FPart(f"{NAME}_BeamSwirl", o, hd)
    for i in range(15):
        t = 0.1 + 0.055 * i; a = 2.4 * i; r = 0.10 + 0.22 * t; A = o + dv * (LB * t) + (rx * math.cos(a) + ry * math.sin(a)) * r; a2 = a + 0.55; B = o + dv * (LB * (t + 0.2)) + (rx * math.cos(a2) + ry * math.sin(a2)) * (r + 0.13); k = "c" if i % 4 == 3 else "m"
        bp.cut(sw, A, B, 0.10 + 0.06 * t, (A - (o + dv * (LB * t))), M, tuple(tuple(k + x for x in z) for z in TONE), waist=0.55, foot=0.1, th=0.9)
    sw.finish()
    for q, sg in ((core, 1), (sw, -1)):
        q.obj.rotation_mode = 'YXZ'; q.obj.rotation_euler[0] = TILT                 # spin round the beam first, then tilt down
        for ax in range(3): bk.drive_keys(q.obj, "scale", ax, 0.0, [(h - 1, 0), (h + 5, 1.1), (h + 14, 0.96), (h + 26, 1.08), (e_ - 8, 1.0), (e_ + 2, 0)], c)
        bk._drv(q.obj, "rotation_euler", 1, f"{sg * 0.22}*(frame-{h})*smoothstep({h - 2},{h - 1},frame)*(1-smoothstep({e_ + 6},{e_ + 7},frame))", c)
    sc = bpy.context.scene; sc.frame_set(h + 14); bpy.context.view_layer.update(); W = hd.obj.matrix_world.copy(); sc.frame_set(1); dv = V((0, -math.cos(TILT), -math.sin(TILT))); mo = W @ (o + dv * 0.35 - hd.pivot); wd = (W.to_3x3() @ dv).normalized()
    for i in range(44):                                                     # loose crystals
        d = (wd + V([rnd.uniform(-0.3, 0.3) for _ in range(3)])).normalized(); v = d * rnd.uniform(1.5, 2.5); s = rnd.uniform(0.035, 0.085); k = "c" if i % 3 == 0 else "m"; q = bp.FPart(f"{NAME}_Shard{i + 1:02d}", mo); bp.cut(q, mo - d * s * 1.6, mo + d * s * 2.2, s * 1.5, V((1, 0.2, 0.3)), M, tuple(tuple(k + x for x in z) for z in TONE), waist=0.5, foot=0.05); q.finish()
        a, T = h + 2 + 34 * i / 44, rnd.uniform(16, 24); U = f"min(max((frame-{a:.1f})/{T:.1f},0),1)"
        for ax in range(3): bk._drv(q.obj, "location", ax, f"{mo[ax]:.4f}+{v[ax]:.4f}*{U}" + (f"-0.35*{U}*{U}" if ax == 2 else ""), c); bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.15,{U})*(1-smoothstep(0.6,1,{U}))", c)
        bk._drv(q.obj, "rotation_euler", i % 3, f"2.5*{U}", c)
    ld = bpy.data.lights.new(f"{NAME}_BeamLight", 'POINT'); ld.energy = 0.0; ld.color = (0.75, 0.35, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = mo + wd * 0.6; bk.drive_keys(ld, "energy", None, 0.0, [(h - 1, 0), (h + 5, 45), (h + 14, 32), (h + 26, 42), (e_ - 6, 36), (e_ + 4, 0)], c)

def stage_clip(res=1080):
    import bpy
    sc = bpy.context.scene; sc.frame_set(96); bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=22.0, elevation=9.0, lens=85, res=res, margin=0.7); sc.camera.data.shift_y -= 0.075; sc.frame_set(1)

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
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristalldrache.blend")); print("BLEND saved")

def stage(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=22.0, elevation=9.0, lens=85, res=res, margin=0.68)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
