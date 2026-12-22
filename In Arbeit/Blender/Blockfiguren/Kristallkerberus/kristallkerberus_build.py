"""Kristallkerberus VERSION 2 - three-headed crystal wolf (boss), rebuilt from scratch with /blockfigur bau from
Konzept/kristallkerberus_konzept.webp (4 views + boxes), kristallkerberus_details.webp (8 detail boxes) and
kristallkerberus_ansichten.webp (8 views, new). Version 1 (12.12.2026) is in the git history.

Headless: blender -b --factory-startup --python kristallkerberus_build.py -- <ABSOLUTE Renders> [quick|sheet|still|score|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
bk.WELD = True
import bpy
from mathutils import Vector, Matrix

NAME = "Kristallkerberus"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# Model faces -Y, its LEFT = +X, mirror-symmetrical. BODY COORDINATES ARE SHEET-1 PIXELS (100 px = 1 BU):
#   x = front column - 192, col = SIDE view column (smaller = further forward), row = sheet row (445 = ground).
# HEAD COORDINATES ARE SHEET-2 PIXELS (boxes CENTRE HEAD FRONT / SIDE share their rows): x = column - 217, y = side column - 565, z = 230 - row.
# PARTS LIST: 3 heads (3 crest crystals + 1 behind, forehead gem, 2 framed ears, 2 brows, 2 red eyes with bright core, bridge, nose, muzzle,
#   3 white cheek blades + 1 indigo blade per side, 2 fangs + 3 front + 3 side teeth above, 2 fangs + 2 front + 2 side teeth below, tongue, open jaw, ruff),
#   3 necks of bricks, chest wreath (15 radiating blades + side fur), chest gem in charcoal frame, 2 x 3 shoulder crystals, brick body,
#   4 spine crystals + charcoal pairs + 2 indigo tips, 4 legs of bricks, 4 cuffs (octagon, 2 glow lines, pyramids all round), 4 paws x 3 claws,
#   front-leg diamonds + outer leg crystals, 2 hook-shaped hip plates with glow line, thigh diamonds, tail (indigo blades inside, cyan fan outside), gear pedestal.
PLAN = {"category": "boss", "preset": "studio"}
COL = dict(main="#414FAE", main2="#38459E", main3="#2C367F", lite="#5768CC", shade="#28306E", dark="#1A2050", second="#30324A", second2="#4A4C68", second3="#1E1F32", metal="#9A9CB4", metal2="#5E607A",
           white="#F0F2FA", white2="#C6CBE4", white3="#A6ACCE", pink="#E0608C", pink2="#C8456E", mouth="#3A1030")
LIGHT, FLOOR, GROW, Y0, X0 = 1.42, 0.36, 445, 640, 192
M, P, D, K = {}, {}, {}, {}
V = Vector

def p3(x, col, row): return V((x / 100, (col - Y0) / 100, (GROW - row) / 100 + FLOOR))
def part(key, pivot, parent=None, frame=None):
    """Part key + print part (eyes, glow lines: no outline) + crystal part (light facet edges, navy outline)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", pivot, P.get(parent))
    d = D[key] = bp.FPart(f"{NAME}_{key}_Print", pivot, q, outline=False, bevel=False)
    k = K[key] = bp.FPart(f"{NAME}_{key}_Crystal", pivot, q)
    if frame is not None: q.frame = d.frame = k.frame = frame
    return q, d, k

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.6) for k, c in COL.items()})
    M["ink"] = bk.stud_mat(f"{NAME}_Core", h("#0E1230"), studs=False, rough=0.9)
    for k in ("main", "main2", "main3"): M[k] = bk.stud_mat(f"{NAME}_{k}S", h(COL[k]), rough=0.6, cell=0.2, stud=0.42, contrast=1.0)
    for k, c in COL.items():                                       # soft self light: shadows stay blue / lilac like in the sheets, never black
        bs = bk._principled(M[k]); bs.inputs['Emission Color'].default_value = (*h(c), 1); bs.inputs['Emission Strength'].default_value = 0.35 if k.startswith('white') else 0.28
    M["edge"] = bk.stud_mat(f"{NAME}_edge", h("#5E6DC8"), studs=False, rough=0.5)
    M["edgeW"] = bk.stud_mat(f"{NAME}_edgeW", h("#FFFFFF"), studs=False, rough=0.5)
    M["edgeD"] = bk.stud_mat(f"{NAME}_edgeD", h("#5A5C78"), studs=False, rough=0.5)
    def glow(k, hx, e, base):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); bs = bk._principled(m); bs.inputs['Base Color'].default_value = (*[x * base for x in c], 1); bs.inputs['Roughness'].default_value = 0.35
    for k, hx, e in (("pale", "#A8F7FF", 0.78), ("rim", "#62EDFF", 0.74), ("mid2", "#2ADFFF", 0.72), ("mid", "#0ECBFA", 0.7), ("deep2", "#0AA9EE", 0.66), ("deep", "#0C88D8", 0.6), ("edgeC", "#D8FDFF", 0.9)): glow(k, hx, e, 0.22)
    for k, hx, e in (("glow", "#45E4FA", 1.0), ("eye", "#FF1818", 1.1), ("hot", "#FFE9E4", 1.5)): glow(k, hx, e, 0.1)
    m = M["inkblue"] = bk.outline_mat().copy(); m.name = f"{NAME}_InkBlue"; bs = bk._principled(m)
    for i in ('Base Color', 'Emission Color'): bs.inputs[i].default_value = (*h("#12307E"), 1)

# ---------------------------------------------------------------- shapes
def face(q, co, mat, n):
    """One face whose normal looks along n."""
    c = bp._tf(q, co); mid = sum(c, V()) / len(c); nn = (q._m().to_3x3().inverted().transposed() @ V(n)).normalized(); bp._face(q, c, mat, mid - nn)
def fr(u, n):
    u = V(u).normalized(); n = V(n); n = (n - u * n.dot(u)).normalized(); return u, u.cross(n), n
def fur(q, root, tip, w, n, hi, lo, th=None, mid=0.42, rk=0.72, bow=None, back=None, k2=None, ink=0.0):
    """Chunky pointed blade with a ridge: upper facet `hi`, lower facet `lo`. bow = vector of the bend; n = side the ridge looks to."""
    root, tip = V(root), V(tip); L = (tip - root).length; u, s, n = fr(tip - root, n); s = s if s.z + 0.3 * abs(s.x) * (1 if s.x * root.x < 0 else -1) >= 0 else -s; th = th if th is not None else w * 0.28; bow = V(bow or (0, 0, 0))
    def ring(t, k):
        c = root + (tip - root) * t + bow * (4 * t * (1 - t)); a, b = w / 2 * k, th * max(k, 0.05)
        return [c + s * a, c + n * b, c - s * a, c - s * a * 0.6 - n * b * 0.9, c + s * a * 0.6 - n * b * 0.9]
    T = [(0, rk), (mid, 1.0)] + ([(mid + (1 - mid) * 0.5, k2 or 0.62)] if bow.length > 0 else []) + [(1, 0.03)]
    b = back or lo
    if ink:                                                        # thin dark twin behind the blade = drawn line where blades overlap
        c = lambda t, k, e: [root + (tip - root) * t + s * (a * (w / 2 * k + ink)) - n * (th * 0.35 + e) for a in (1, -1)]
        t1 = tip + u * ink * 1.6; bp.loft(q, [c(t, k, 0) + c(t, k, ink * 0.5)[::-1] for t, k in T[:-1]] + [[t1 + s * ink * 0.2, t1 - s * ink * 0.2, t1 - s * ink * 0.2 - n * ink * 0.5, t1 + s * ink * 0.2 - n * ink * 0.5]], M["ink"])
    bp.loft(q, [ring(t, k) for t, k in T], lambda j: (hi, lo, lo, b, b)[j])
def cry(k, base, tip, w, n=(0, -1, 0.2), waist=0.52, foot=0.6, th=0.8):
    """Cut crystal as drawn: narrow foot, wide shoulders, pale point."""
    bp.cut(k, V(base), V(tip), w, n, M, cols=(("mid2", "deep2", "deep", "deep", "deep2", "mid"), ("pale", "mid", "deep2", "deep2", "mid2", "rim")), waist=waist, foot=foot, th=th)
def claw_(k, base, tip, w, n):
    """Claw: light upper half, saturated lower half (light comes from above)."""
    b, t = V(base), V(tip); u, sd, n = fr(t - b, n); sd = sd if sd.x > 0 else -sd
    R = lambda x, q, o: [b + (t - b) * x + (n * (math.cos(a) * 0.9 + o) + sd * math.sin(a)) * w / 1.732 * q for a in [math.pi / 3 * i for i in range(6)]]
    C = (("rim", "mid2", "deep2", "deep2", "rim", "pale"), ("mid", "deep2", "deep", "deep", "mid", "mid2"))
    bp.shell(k, [R(0, 0.42, -0.1), R(0.42, 1.0, 0.14), R(1, 0.03, 0)], M, lambda i, j: C[i][j], ("rim", "deep"))
def leafc(k, base, tip, w, n, bow=(0, 0, 0), th=0.42, foot=0.5, mid=0.42, k2=0.74):
    """Curved crystal blade of the tail fan: broad side to n, ridge in the middle, pale point."""
    b, t = V(base), V(tip); u, sd, n = fr(t - b, n); sd = sd if sd.z + 0.4 * sd.y > 0 else -sd; bow = V(bow)
    R = lambda x, q: [b + (t - b) * x + bow * (4 * x * (1 - x)) + (sd * p + n * r * th) * (w / 2 * q) for p, r in ((1, 0), (0.12, 1), (-1, 0), (0.12, -1))]
    C = (("mid2", "mid", "mid", "mid2"), ("rim", "mid2", "mid2", "rim"), ("pale", "rim", "rim", "pale"))
    bp.shell(k, [R(0, foot), R(mid, 1), R(mid + (1 - mid) * 0.48, k2), R(1, 0.02)], M, lambda i, j: C[i][j], ("deep2", "pale"))
def cap4(k, c, u, v, n, hw, hh, depth, mats=("pale", "mid", "mid2", "rim")):
    """Four-facet diamond lying on a surface. Facets: upper right, lower right, lower left, upper left."""
    c, u, v, n = V(c), V(u).normalized(), V(v).normalized(), V(n).normalized(); R = [c + v * hh, c + u * hw, c - v * hh, c - u * hw]; top = c + n * depth; lo = c - n * depth * 0.5
    for j in range(4): a, b = R[j], R[(j + 1) % 4]; o = (a + b) / 2 - c; face(k, [a, b, top], M[mats[j]], n + o.normalized() * 0.3); face(k, [a, b, lo], M["deep"], o - n * 0.01)
def frame4(q, c, u, v, n, hw, hh, bar, depth, mat, mat2):
    """Raised charcoal diamond frame (outer half sizes hw, hh; bar = width as part of the size)."""
    c, u, v, n = V(c), V(u).normalized(), V(v).normalized(), V(n).normalized(); R = lambda k, e: [c + n * e + (v * hh, u * hw, -v * hh, -u * hw)[j] * k for j in range(4)]
    A, B, C, E = R(1.0, -depth), R(1.0, depth * 0.5), R(1 - bar * 0.45, depth), R(1 - bar, depth * 0.55)
    for j in range(4):
        i = (j + 1) % 4; o = ((A[j] + A[i]) / 2 - (c - n * depth)).normalized(); mm = mat2 if j in (0, 3) else mat
        face(q, [A[j], A[i], B[i], B[j]], mat, o); face(q, [B[j], B[i], C[i], C[j]], mm, n + o * 0.5); face(q, [C[j], C[i], E[i], E[j]], mat, n - o * 0.5)
    face(q, E, M["second3"], n); face(q, A, mat, -n)
def pyr(q, c, n, w, h):
    """Four-sided stud / spike with light and dark facets."""
    c, n = V(c), V(n).normalized(); a = V((0, 0, 1)) - n * n.z; a = a.normalized(); b = n.cross(a); R = [c - n * 0.02 + (a, b, -a, -b)[j] * w / 2 for j in range(4)]; t = c + n * h
    for j in range(4): i = (j + 1) % 4; face(q, [R[j], R[i], t], M["metal"] if j in (0, 3) else M["metal2"], (R[j] + R[i]) / 2 - c + n * 0.2)
    face(q, R, M["metal2"], -n)
def bricks(q, R, ts, N, seed=1, th=0.58, gap=0.7, mats=None, phase=0.0, core=0.7, rough=1.6, joint=0.0045):
    """Masonry of plates: R(t, angle, k, e) = surface point. Staggered joints, every plate a bit in or out, dark core behind."""
    rnd = random.Random(seed); mats = mats or [M[x] for x in ("main", "main2", "main", "main3", "main2")]
    for i, (a, b) in enumerate(zip(ts, ts[1:])):
        g = (b - a) * 0.02
        for j in range(N):
            a0, a1 = [phase + 360 / N * (j + d + 0.5 * (i % 2)) for d in (0, 1)]; e = rnd.uniform(-rough, rough); e2 = e + rnd.uniform(-rough, rough) * 0.5; m = rnd.choice(mats)
            def pq(t, kk, x):
                A, B = R(t, a0, kk, x), R(t, a1, kk, x); w = (B - A) * min(0.2, joint / max((B - A).length, 1e-4)); return A + w, B - w
            i0, i1 = pq(a + g, th, 0); i3, i2 = pq(b - g, th, 0); o0, o1 = pq(a + g, 1, e); o3, o2 = pq(b - g, 1, e2)
            bp.hexa(q, [i0, i1, i2, i3], [o0, o1, o2, o3], m)
    bp.loft(q, [[R(t, 360 / 16 * j, core, 0) for j in range(16)] for t in ts], M["ink"])
def lerp(tab, t):
    for a, b in zip(tab, tab[1:]):
        if t <= b[0]: f = max(0.0, (t - a[0]) / (b[0] - a[0])); return [x + (y - x) * f for x, y in zip(a[1:], b[1:])]
    return list(tab[-1][1:])
SE = lambda v, p: math.copysign(abs(v) ** p, v)
def mir(fn):
    for s in (1, -1): fn(s)

# ---------------------------------------------------------------- head (sheet-2 pixels)
def head(q, d, k, j, jk):
    m, m2, m3, li, sh, dk, dk2, W, W2, W3 = [M[x] for x in ("main", "main2", "main3", "lite", "shade", "second", "second2", "white", "white2", "white3")]
    oct_ = lambda y, hw, z0, z1, c=0.3: [V((x, y, z)) for x, z in ((-hw, z0 + (z1 - z0) * c), (-hw * (1 - c), z0), (hw * (1 - c), z0), (hw, z0 + (z1 - z0) * c), (hw, z1 - (z1 - z0) * c), (hw * (1 - c), z1), (-hw * (1 - c), z1), (-hw, z1 - (z1 - z0) * c))]
    # skull, bridge, muzzle, nose
    bp.loft(q, [oct_(-36, 22, -14, 16), oct_(6, 42, -34, 48), oct_(75, 82, -55, 88), oct_(135, 88, -80, 92), oct_(185, 74, -78, 78)], lambda i: (m2, m3, m2, m2, m, m, m, m)[i])
    bp.hexa(q, [V((-23, -82, -16)), V((23, -82, -16)), V((28, -14, -12)), V((-28, -14, -12))], [V((-20, -82, -3)), V((20, -82, -3)), V((22, -14, 10)), V((-22, -14, 10))], li)
    mz = lambda y, hw, z0, z1: [V((x, y, z)) for x, z in ((-hw, z0 + 8), (-hw + 7, z0), (hw - 7, z0), (hw, z0 + 8), (hw, z1 - 12), (hw * 0.62, z1), (-hw * 0.62, z1), (-hw, z1 - 12))]
    bp.loft(q, [mz(-101, 40, -56, -17), mz(-88, 49, -62, -12), mz(-14, 57, -48, -13), mz(36, 62, -48, -16)], lambda i: (W2, W2, W2, W2, W, W, W, W)[i])
    nz = lambda y, a, z0, z1: [V((x, y, z)) for x, z in ((-a * 0.55, z0), (a * 0.55, z0), (a, z0 + 12), (a, z1 - 4), (a - 5, z1), (-a + 5, z1), (-a, z1 - 4), (-a, z0 + 12))]
    bp.loft(q, [nz(-113, 18, -32, -14), nz(-108, 24, -38, -10), nz(-78, 24, -36, -6)], lambda i: (dk, dk, dk, dk2, dk2, dk2, dk, dk)[i])
    bp.hexa(q, [V((-12, -106, -44)), V((12, -106, -44)), V((12, -88, -44)), V((-12, -88, -44))], [V((-13, -107, -34)), V((13, -107, -34)), V((13, -88, -34)), V((-13, -88, -34))], dk)
    bp.hexa(d, [V((-1.6, -103, -60)), V((1.6, -103, -60)), V((1.6, -90, -60)), V((-1.6, -90, -60))], [V((-1.6, -104, -42)), V((1.6, -104, -42)), V((1.6, -90, -42)), V((-1.6, -90, -42))], M["ink"])
    # mouth cavity (behind the tongue) and palate
    bp.hexa(q, [V((-41, 34, -128)), V((41, 34, -128)), V((44, 62, -112)), V((-44, 62, -112))], [V((-46, 6, -47)), V((46, 6, -47)), V((50, 62, -47)), V((-50, 62, -47))], M["mouth"])
    bp.hexa(q, [V((-34, -86, -65)), V((34, -86, -65)), V((44, 0, -51)), V((-44, 0, -51))], [V((-34, -86, -58)), V((34, -86, -58)), V((44, 0, -44)), V((-44, 0, -44))], M["mouth"])
    tooth = lambda pq, x, y, z, ln, w, yy=0.0: fur(pq, (x, y, z), (x * 0.97, y + yy, z + ln), w, (0.25 * (1 if x > 0 else -1 if x < 0 else 0), -1, 0), W, W2, th=w * 0.38, mid=0.3, rk=0.95)
    block = lambda pq, x, y, z0, z1, a, b: bp.hexa(pq, [V((x - a * 0.8, y - b, z0)), V((x + a * 0.8, y - b, z0)), V((x + a * 0.8, y + b, z0)), V((x - a * 0.8, y + b, z0))], [V((x - a, y - b, z1)), V((x + a, y - b, z1)), V((x + a, y + b, z1)), V((x - a, y + b, z1))], W)
    for x in (-15, 0, 15): block(q, x, -90, -74, -58, 6, 4)
    def side(s):
        X = lambda x, y, z: V((s * x, y, z))
        # white face plate behind the muzzle, cheek blades (3 white, 1 indigo above), short blade at the mouth corner
        bp.hexa(q, [X(38, 50, -104), X(62, 46, -100), X(84, 112, -112), X(40, 112, -112)], [X(38, 6, -15), X(63, 4, -14), X(98, 108, 8), X(40, 108, 8)], W)
        N = (s * 0.72, -0.68, 0.12)
        fur(q, X(84, 92, 26), X(144, 214, 18), 44, (s * 0.7, -0.6, 0.35), li, m2, th=13)
        nv = V(N); fur(q, X(68, 40, -16) + nv * 13, X(151, 166, -10) + nv * 6, 58, N, W, W2, th=15, mid=0.56, rk=0.95, ink=3.2)
        fur(q, X(62, 40, -56) + nv * 5, X(147, 194, -68), 74, N, W, W2, th=17, mid=0.54, rk=0.9, ink=3.2)
        fur(q, X(54, 46, -90) + nv * 2, X(116, 144, -130) + nv * 10, 62, N, W, W2, th=16, mid=0.5, rk=0.9, ink=3.2)
        # brow: heavy charcoal beam, inner end low, light top facet
        a = [X(13, -52, 2), X(13, -52, 24), X(16, -20, 40), X(18, -14, 4)]; b = [X(54, -10, 30), X(50, -10, 58), X(48, 26, 72), X(54, 24, 28)]; c = [X(95, 58, 42), X(93, 56, 72), X(78, 84, 88), X(80, 88, 44)]
        bp.loft(q, [a, b, c], lambda i: (dk, dk2, dk2, dk)[i])
        # eye: black socket, red slanted wedge, hot core; turned to the outer corner
        n = V((s * 0.66, -0.75, 0.05)).normalized()
        sock = [X(16, -24, -14), X(62, 20, -13), X(72, 34, 34), X(20, -22, 16)]; bp.hexa(q, [v - n * 14 for v in sock], [v + n * 0.5 for v in sock], M["second3"])
        eye = [X(20, -20, -11), X(56, 15, -10), X(63, 23, 22), X(30, -10, 4)]; bp.hexa(d, eye, [v + n * 6 for v in eye], M["eye"])
        ec = sum(eye, V()) / 4 + X(2, 2, -2); hot = [ec + (v - ec) * 0.42 + n * 6 for v in eye]; bp.hexa(d, hot, [v + n * 1.5 for v in hot], M["hot"])
        # ear: thick back, raised rim, sunken indigo inside
        O = [X(46, 92, 86), X(128, 146, 18), X(145, 160, 72), X(120, 188, 152)]; o = sum(O, V()) / 4; nn = (O[1] - O[0]).cross(O[3] - O[0]); nn = nn if nn.y < 0 else -nn; nn.normalize()
        ctr = V((o.x, o.y, o.z - 12)); I = lambda k, e: [ctr + (v - ctr) * k + nn * e for v in O]
        B, E, R, S = [v - nn * (30 if i < 3 else 6) + (ctr - v) * 0.18 for i, v in enumerate(O)], I(1.0, 0), I(0.84, 9), I(0.6, -2)
        for i in range(4):
            i2 = (i + 1) % 4; out = (O[i] + O[i2]) / 2 - ctr
            face(q, [B[i], B[i2], E[i2], E[i]], dk, out - nn * 0.3 * out.length); face(q, [E[i], E[i2], R[i2], R[i]], dk2 if i in (3, 2) else dk, nn + out.normalized() * 0.5); face(q, [R[i], R[i2], S[i2], S[i]], M["second3"], nn - out.normalized() * 0.5)
        face(q, S, sh, nn); face(q, B, dk, -nn)
        # teeth: long fang, 3 along the side; lower jaw: fang, 2 along the side
        tooth(q, s * 34, -84, -57, -42, 18, 4)
        for y, z in ((-52, -58), (-34, -55), (-17, -52)): block(q, s * 47, y, z - 11, z + 3, 4.5, 6)
        tooth(j, s * 28, -36, -146, 40, 17, -8)
        block(j, s * 8, -39, -144, -130, 6.5, 4)
        for x, y, z, ln in ((33, -14, -138, 20), (38, 8, -128, 20)): tooth(j, s * x, y, z, ln, 14, -5)
        # lower jaw wall: from the hinge forward and down to the chin
        bp.loft(j, [[X(28, y0, z0), X(o - 2, y0, z0), X(o, y1, z1), X(28 + (o - 42) * 0.6, y1, z1)] for y0, z0, y1, z1, o in ((-40, -168, -42, -139, 41), (4, -161, -4, -134, 46), (38, -140, 30, -96, 56), (66, -118, 34, -58, 61))], lambda i: (W2, W, W, W2)[i])
        fur(j, X(34, -4, -158), X(30, -14, -181), 26, (s * 0.8, -0.6, 0), W2, W3, th=8)
        # crest: outer crystals lean back and out
        cry(k, X(38, 118, 74), X(72, 214, 164), 58, (0, -0.8, 0.5)); fur(q, X(26, 30, 70), X(44, 62, 106), 36, (0, -1, 0.4), li, m2)
        # two indigo blades behind the cheek fur (SIDE view); the back of the head is smooth masonry
        for a, y0, y1, r1, w in ((72, 104, 208, 103, 66), (108, 100, 200, 104, 66)):
            r = math.radians(a); S_, C_ = math.sin(r), math.cos(r); fur(q, X(74 * S_, y0, 2 + 74 * C_), X(r1 * S_, y1, 2 + (r1 - 8) * C_), w, (s * S_, -0.2, C_ + 0.01), li, m2, th=12)
    mir(side)
    # back of the head: courses of plates that run smoothly into the neck (rear views); they belong to the head and turn with it
    NB = ((112, 86, 6, 86), (152, 96, 3, 92), (192, 100, -6, 92), (232, 99, -24, 88), (268, 95, -52, 80), (300, 89, -90, 69), (328, 80, -138, 54))        # y, half width, centre z, half height
    def nb(y, a, kk=1.0, e=0.0):
        hw, cz, hz = lerp(NB, y); c, z = math.cos(math.radians(a)), math.sin(math.radians(a)); return V(((hw * kk + e) * SE(c, 0.85), y, cz + (hz * kk + e) * SE(z, 0.85)))
    bricks(q, nb, (112, 156, 200, 242, 286, 328), 11, seed=11, rough=1.0, joint=0.5, phase=6); bp.loft(q, [[nb(327, 22.5 * i, 0.95) for i in range(16)], [nb(332, 22.5 * i, 0.5) for i in range(16)]], m2)
    # chin block with boss, jaw floor, tongue with groove
    bp.loft(j, [[V((x, y, z)) for x, z in ((-hw, z0 + 6), (-hw + 8, z0), (hw - 8, z0), (hw, z0 + 6), (hw, z1), (-hw, z1))] for y, hw, z0, z1 in ((-49, 36, -166, -142), (-42, 42, -171, -139), (4, 44, -160, -134))], lambda i: (W2, W2, W2, W, W, W)[i])
    bp.hexa(j, [V((-14, -54, -178)), V((14, -54, -178)), V((16, -14, -176)), V((-16, -14, -176))], [V((-17, -55, -146)), V((17, -55, -146)), V((17, -14, -146)), V((-17, -14, -146))], W)
    bp.hexa(j, [V((-32, -34, -150)), V((32, -34, -150)), V((42, 60, -108)), V((-42, 60, -108))], [V((-30, -34, -140)), V((30, -34, -140)), V((41, 40, -96)), V((-41, 40, -96))], M["mouth"])
    bp.loft(j, [[V((x, y, z + e)) for x, e in ((-w, -5), (w, -5), (w, 3), (w * 0.5, 7), (0, 3), (-w * 0.5, 7), (-w, 3))] for y, w, z in ((-28, 19, -130), (-14, 27, -118), (18, 29, -86), (32, 24, -66))], lambda i: (M["pink2"], M["pink2"], M["pink"], M["pink2"], M["pink"], M["pink"], M["pink2"])[i])
    # crest centre + the one behind, forehead gem
    cry(k, (0, 70, 74), (0, 142, 200), 68, (0, -1, 0.45), waist=0.6); cry(k, (0, 190, 58), (0, 292, 112), 56, (0, -0.4, 1))
    cry(k, (0, -30, 16), (0, 50, 114), 62, (0, -0.8, 0.6), waist=0.5, foot=0.05, th=0.55)

HEADS = {"C": dict(c=(0, 448, 134), yaw=0.0, roll=0.0, s=1.0), "L": dict(c=(130, 481, 191), yaw=20.0, roll=8.0, s=0.77), "R": dict(c=(-130, 481, 191), yaw=-20.0, roll=-8.0, s=0.77)}
def head_frame(k):
    h = HEADS[k]; s = h["s"] / 100
    return Matrix.Translation(p3(*h["c"])) @ Matrix.Rotation(math.radians(h["yaw"]), 4, 'Z') @ Matrix.Rotation(math.radians(h["roll"]), 4, 'Y') @ Matrix.Diagonal((0.55 * s, 0.48 * s, 0.53 * s, 1))
def _heads():
    for k in HEADS:
        F = head_frame(k); q, d, c = part(f"Head{k}", F @ V((0, 170, -20)), f"Neck{k}", F); j, _, jk = part(f"Jaw{k}", F @ V((0, 40, -70)), f"Head{k}", F); head(q, d, c, j, jk)

# ---------------------------------------------------------------- body
BODY = ((484, 232, 330, 78), (505, 215, 340, 98), (545, 190, 344, 108), (592, 180, 343, 104), (640, 194, 337, 94), (690, 211, 328, 86), (740, 223, 322, 78), (780, 233, 318, 66), (800, 244, 318, 60))   # col, top, bottom, half width
def ring(col, a, k=1.0, e=0.0):
    T, B, W = lerp(BODY, col); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); mid, rz = (T + B) / 2, (B - T) / 2
    return p3((W * k + e) * SE(c, 0.72), col, mid - (rz * k + e) * SE(s, 0.72))
chest = lambda x, row, off=0.0: p3(x, 464 + 27 * (abs(x) / 95) ** 2 + max(0, row - 300) * 0.22 - off, row)

def _body():
    q, d, k = part("Body", p3(0, 660, 270)); W, W2, W3, dk, dk2 = M["white"], M["white2"], M["white3"], M["second"], M["second2"]
    bricks(q, ring, (484, 505, 532, 560, 588, 616, 644, 671, 698, 724, 750, 776, 800), 16, seed=3)
    bricks(q, lambda t, a, k=1.0, e=0.0: p3(*[(lambda P0: (P0.x * 100 * (1 - 0.45 * t), 800 + 6 * t * (1 if k > 0.99 else 0.2), 282 + (GROW - (P0.z - FLOOR) * 100 - 282) * (1 - 0.45 * t)))(ring(800, a, k * 0.99, e))][0]), (0, 1), 10, seed=9)
    bp.loft(q, [[ring(800, 22.5 * j, 0.6) for j in range(16)], [ring(800, 22.5 * j, 0.56) + V((0, 0.06, 0)) for j in range(16)]], M["main3"])
    bp.loft(q, [[ring(487, 22.5 * j, 0.97) for j in range(16)], [ring(476, 22.5 * j, 0.8) for j in range(16)]], M["main2"])
    # spine: 4 crystals leaning back, pairs of charcoal spikes behind each, 2 indigo tips
    for c0, r0, c1, r1, w in ((590, 186, 630, 116, 48), (634, 202, 667, 150, 43), (670, 216, 697, 176, 37), (702, 228, 727, 192, 32)): cry(k, p3(0, c0, r0), p3(0, c1, r1), w / 100, (0, -0.4, 1), waist=0.5)
    for c0, r0, c1, r1, w in ((586, 184, 606, 142, 34), (606, 194, 633, 157, 34), (644, 206, 670, 184, 32), (680, 218, 703, 201, 28)):
        for s in (1, -1): fur(q, p3(s * 21, c0, r0 + 3), p3(s * 33, c1, r1 + 2), w / 74, (s, -0.2, 0.7), dk2, dk, th=0.12, rk=0.9)
    for c0, r0, c1, r1, w in ((728, 232, 748, 206, 24), (752, 238, 769, 205, 22)): fur(q, p3(0, c0, r0), p3(0, c1, r1), w / 100, (0, -0.4, 1), M["lite"], M["main2"], th=0.09)
    # chest wreath: white blades radiate from the gem, upper ones lie on the lower ones
    fur(q, chest(0, 312, 12), chest(0, 376, 15), 0.52, (0, -1, 0.1), W, W2, th=0.1, mid=0.35, ink=0.016)
    def side(s):
        for x0, r0, x1, r1, w, off, a, b in ((10, 318, 20, 364, 32, 3, W2, W3), (22, 304, 42, 351, 36, 9, W, W2), (56, 296, 66, 339, 34, 1, W2, W3), (30, 290, 47, 325, 36, 15, W, W2), (54, 272, 101, 288, 36, 2, W2, W3), (42, 282, 77, 317, 38, 8, W, W2), (56, 262, 87, 231, 36, 7, W2, W3), (44, 272, 97, 259, 38, 14, W, W2), (24, 268, 56, 230, 42, 20, W, W2)):
            fur(q, chest(s * x0, r0, off), chest(s * x1, r1, off + 1), w / 100, (s * abs(x1) / 160, -1, 0.1), a, b, th=0.085, mid=0.5, rk=0.9, ink=0.016)
        # fur on the flanks of the chest (SIDE view: tips at cols 485-533)
        for x0, c0, r0, x1, c1, r1, w, a, b in ((70, 478, 306, 82, 497, 346, 32, W2, W3), (88, 482, 286, 121, 522, 318, 36, W2, W3), (90, 484, 266, 125, 532, 264, 34, W, W2)):
            fur(q, p3(s * x0, c0, r0), p3(s * x1, c1, r1), w / 100, (s, -0.7, 0.1), a, b, th=0.07, ink=0.016)
    mir(side)
    g = p3(0, 450, 292); frame4(q, g, (1, 0, 0), (0, 0.04, 1), (0, -1, 0.04), 0.325, 0.43, 0.36, 0.09, dk, dk2); cap4(k, g + V((0, -0.05, 0)), (1, 0, 0), (0, 0.04, 1), (0, -1, 0.04), 0.215, 0.3, 0.11)
    # shoulder clusters: 3 crystals + indigo blades under them
    def cl(s):
        N = (s, -0.35, 0.25)
        for a, b, w in (((104, 556, 300), (120, 564, 244), 27), ((106, 574, 282), (124, 616, 208), 42), ((102, 588, 292), (130, 638, 239), 34)): cry(k, p3(s * a[0], *a[1:]), p3(s * b[0], *b[1:]), w / 100, N, waist=0.5, foot=0.35)
        for a, b, w in (((106, 552, 306), (124, 594, 268), 26), ((104, 570, 304), (118, 612, 284), 22)): fur(q, p3(s * a[0], *a[1:]), p3(s * b[0], *b[1:]), w / 100, N, M["lite"], M["main2"])
    mir(cl)

def _necks():
    U = V((1, 0, 0))
    for key, s, pts in (("C", 0, ((0, 502, 136, 44, 42), (0, 522, 168, 50, 48), (0, 542, 204, 60, 56), (0, 562, 240, 72, 62))), ("L", 1, ((112, 518, 192, 32, 32), (95, 540, 214, 37, 36), (78, 562, 240, 44, 42))), ("R", -1, ((-112, 518, 192, 32, 32), (-95, 540, 214, 37, 36), (-78, 562, 240, 44, 42)))):
        q, _, _ = part(f"Neck{key}", p3(*pts[-1][:3]), "Body"); c = [p3(*p[:3]) for p in pts]; n = len(pts); f = bp.polyline(c)
        def R(t, a, k=1.0, e=0.0):
            i = min(int(t), n - 2); u = t - i; ctr = c[i] + (c[i + 1] - c[i]) * u; w = V((0, 0.62, -0.78)); v = w.cross(U).normalized(); v = v if v.z > 0 else -v; rx, rz = [pts[i][m] + (pts[i + 1][m] - pts[i][m]) * u for m in (3, 4)]; ang = math.radians(a)
            return ctr + (U * math.cos(ang) * (rx * k + e) + v * math.sin(ang) * (rz * k + e)) / 100
        bricks(q, R, [i * 0.5 for i in range(2 * n - 1)] if s == 0 else [i / 2 for i in range(2 * n - 1)], 12, seed=7 + s, phase=15)

# ---------------------------------------------------------------- legs
FRONT = ((232, 40, 98, 520, 588), (258, 40, 118, 506, 602), (300, 46, 123, 503, 607), (335, 52, 127, 505, 604), (372, 56, 130, 506, 592))   # row, inner x, outer x, front col, back col
HIND = ((236, 26, 62, 706, 788), (262, 32, 86, 694, 796), (298, 36, 101, 691, 799), (326, 38, 107, 700, 800), (350, 41, 110, 728, 807), (384, 45, 112, 750, 814))
def octo(cx, cy, a, b, row, ch): return [p3(cx + x, cy + y, row) for x, y in ((-a + ch, -b), (a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch))]
def leg(key, s, tab, rows, cx, a, cuff, paw, claw, seed):
    lr = "L" if s > 0 else "R"; q, d, k = part(f"Leg{key}{lr}", p3(s * (tab[0][1] + tab[0][2]) / 2, (tab[1][3] + tab[1][4]) / 2, tab[1][0]), "Body")
    def R(row, an, kk=1.0, e=0.0):
        x0, x1, c0, c1 = lerp(tab, row); c, z = math.cos(math.radians(an)), math.sin(math.radians(an)); return p3(s * ((x0 + x1) / 2 + ((x1 - x0) / 2 * kk + e) * SE(c, 0.55)), (c0 + c1) / 2 + ((c1 - c0) / 2 * kk + e) * SE(z, 0.55), row)
    bricks(q, R, rows, 10, seed=seed, phase=18)
    t0 = rows[0]; bp.loft(q, [[R(t0 + 1, 22.5 * i, 0.98) for i in range(16)], [R(t0, 22.5 * i, 0.6) + V((0, 0, 0.03)) for i in range(16)]], M["main2"])
    c0, c1, r0, r1 = cuff; cy = (c0 + c1) / 2; b = (c1 - c0) / 2; CX = s * cx; f, fd, fk = part(f"Foot{key}{lr}", p3(CX, cy, r0 + 4), f"Leg{key}{lr}")
    dk, dk2 = M["second"], M["second2"]; O = lambda e, row: octo(CX, cy, a + e, b + e, row, 17)
    bp.loft(f, [O(-3, r0), O(0, r0 + 4), O(1, (r0 + r1) / 2), O(0, r1 - 4), O(-3, r1)], dk)
    for r in (r0 + 3.5, r1 - 3.5): bp.loft(fd, [O(1.2, r - 2.6), O(1.2, r + 2.6)], M["glow"])
    rm = (r0 + r1) / 2; w, h = 0.19, 0.17
    for u in (-15, 15): pyr(f, p3(CX + u, cy - b, rm), (0, -1, 0), w, h)
    for x in (-1, 1):
        pyr(f, p3(CX + x * (a - 8.5), cy - b + 8.5, rm), (x, -1, 0), w, h)
        for u in (-14, 18): pyr(f, p3(CX + x * a, cy + u, rm), (x, 0, 0), w, h + 0.02)
    pyr(f, p3(CX, cy + b, rm), (0, 1, 0), w, h)
    # paw: heel block of plates, 3 toes, 3 claws
    p0, p1 = paw; pc = (p0 + p1) / 2; pb = (p1 - p0) / 2; m, m2, m3 = M["main"], M["main2"], M["main3"]
    pr = lambda t, an, kk=1.0, e=0.0: p3(CX + ((a - 3 + 2 * t) * kk + e) * SE(math.cos(math.radians(an)), 0.45), pc + ((pb - 2 + 2 * t) * kk + e) * SE(math.sin(math.radians(an)), 0.45), 407 + 37.5 * t)
    bricks(f, pr, (0, 0.98), 12, seed=seed + 4, phase=15, rough=0.8)
    for i, u in enumerate((-28.5, 0, 28.5)):
        x = CX + u; F = p0 - 10; hw = 13
        bp.loft(f, [[p3(x + X * hw, F + y, r) for X, y in ((-1, 5), (-0.6, 0), (0.6, 0), (1, 5), (1, 40), (-1, 40))] for r, hw in ((444.5, 13.6), (424, 13.6))] + [[p3(x + X * 10, F + y, 408) for X, y in ((-1, 12), (-0.6, 8), (0.6, 8), (1, 12), (1, 40), (-1, 40))]], (m2, m3, m2)[i])
        claw_(fk, p3(x, F + 7, 408), p3(x, claw, 446), 0.205, (0, -1, 0.35))
    return q, d, k

def _legs():
    def side(s):
        q, d, k = leg("F", s, FRONT, (232, 252, 274, 297, 320, 345, 372), 100, 46, (490, 588, 368, 412), (503, 582), 474, 21)
        n = (s * 0.42, -0.9, 0.05); c = p3(s * 99, 503.5, 345); frame4(q, c + V((0, 0.02, 0)), (0.9, s * 0.42, 0), (0, 0, 1), n, 0.2, 0.285, 0.34, 0.05, M["second"], M["second2"]); cap4(k, c + V(n) * 0.03, (0.9, s * 0.42, 0), (0, 0, 1), n, 0.155, 0.235, 0.09)
        cry(k, p3(s * 119, 566, 338), p3(s * 131, 582, 290), 0.25, (s, -0.4, 0.2), waist=0.5, foot=0.3)
        q, d, k = leg("B", s, HIND, (236, 258, 280, 303, 326, 350, 384), 86, 42, (743, 829, 375, 415), (758, 829), 729, 33)
        # hip plate: hook-shaped charcoal arch that follows the round thigh, glow line on it
        hx = lambda row: lerp(((228, 60), (245, 78), (262, 92), (280, 102), (300, 108), (332, 111)), row)[0]
        H = lambda c, r, e=0.0: p3(s * (hx(r) + e), c, r - e * 0.35)
        ST = (((727, 329), (741, 312)), ((688, 301), (729, 291)), ((688, 276), (731, 285)), ((701, 247), (737, 278)), ((738, 230), (750, 271)), ((768, 239), (765, 270)), ((789, 262), (775, 277)), ((785, 287), (776, 287)))
        mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        bp.loft(q, [[H(*o, -10), H(*o, 5), H(*mix(o, i, 0.22), 11), H(*mix(o, i, 0.8), 11), H(*i, 5), H(*i, -10)] for o, i in ST], lambda j: (M["second"], M["second2"], M["second"], M["second"], M["second3"], M["second"])[j])
        for L in (((727, 316), (696, 288)), ((706, 284), (718, 256), (742, 246), (770, 262), (766, 271), (750, 265), (740, 272))):
            for a, b in zip(L, L[1:]): bp.bar(d, H(*a, 11.5), H(*b, 11.5), V((s, 0, 0.35)), 0.042, 0.035, M["glow"])
        # thigh diamond on its charcoal shield
        S = ((743, 300), (763, 286), (785, 291), (795, 309), (773, 345), (750, 327)); sc = (767, 312); T = lambda c, r, e: p3(s * (105 + e), c, r)
        bp.loft(q, [[T(*p, -10) for p in S], [T(*p, 2) for p in S], [T(*mix(p, sc, 0.16), 6) for p in S]], M["second"])
        cap4(k, T(766, 313, 5), (0, s, 0), (0, 0, 1), (s, 0, 0), 0.145, 0.225, 0.09)
    mir(side)

# ---------------------------------------------------------------- tail (SIDE view shape, sideways spread from BACK + TOP)
def _tail():
    q, d, k = part("Tail", p3(0, 788, 248), "Body"); li, m, m2, m3 = M["lite"], M["main"], M["main2"], M["main3"]
    pts = ((780, 246, 34, 24), (800, 244, 32, 24), (818, 228, 28, 21), (828, 204, 24, 17), (828, 180, 16, 12)); c = [p3(0, *p[:2]) for p in pts]; rg = []
    for i, p in enumerate(pts):
        u = (c[min(i + 1, 4)] - c[max(i - 1, 0)]).normalized(); rg.append((c[i], V((1, 0, 0)), u.cross(V((1, 0, 0))), p[2] / 100, p[3] / 100))
    rnd = random.Random(4); bp.barrel(q, rg, 8, lambda i, a: rnd.choice((m, m2, m3)), M["ink"], flare=0.06, thick=0.3, cap=m2)
    t, td, tk = part("TailTip", p3(0, 822, 222), "Tail")
    B = lambda pq, x0, c0, r0, x1, c1, r1, w, n, hi=li, lo=m2, th=None, bow=(0, 0.06, 0.02): fur(pq, p3(x0, c0, r0), p3(x1, c1, r1), w / 100, n, hi, lo, th=th or w / 330, mid=0.42, rk=0.7, bow=bow)
    # indigo blades: big inner ones (seen from the side), overlapping scales up the back
    for s in (1, -1):
        N = (s, 0.1, 0.1)
        B(t, s * 7, 828, 214, s * 9, 790, 116, 44, N, bow=(0, 0.14, 0.03)); B(t, s * 13, 816, 218, s * 17, 775, 149, 36, N, bow=(0, 0.1, 0.02)); B(q, s * 16, 804, 230, s * 20, 769, 186, 30, N, bow=(0, 0.07, 0)); B(q, s * 17, 792, 242, s * 18, 766, 206, 24, N, bow=(0, 0.05, 0))
        B(q, s * 24, 792, 252, s * 36, 822, 206, 26, N, m, m3); B(q, s * 28, 800, 258, s * 44, 838, 226, 24, (s, 0.5, 0), li, m2); B(q, s * 22, 802, 264, s * 40, 834, 248, 20, (s, 0.5, -0.3), m, m3)
        B(t, s * 14, 832, 232, s * 40, 846, 184, 34, (s * 0.5, 1, 0), li, m2); B(q, s * 18, 822, 250, s * 46, 842, 240, 28, (s * 0.4, 1, 0), m, m3)
        B(t, s * 8, 846, 226, s * 38, 860, 186, 40, (s * 0.3, 1, 0), li, m2, bow=(0, 0.03, 0)); B(q, s * 12, 836, 250, s * 48, 850, 222, 36, (s * 0.3, 1, 0), m, m3, bow=(0, 0.03, 0)); B(q, s * 10, 824, 262, s * 36, 838, 250, 28, (s * 0.3, 1, -0.2), li, m2, bow=(0, 0.02, 0)); B(t, s * 12, 842, 200, s * 26, 852, 150, 34, (s * 0.2, 1, 0), m2, m3)
    B(t, 0, 850, 234, 0, 864, 156, 46, (0, 1, 0.1), li, m2, bow=(0, 0.03, 0)); B(q, 0, 842, 256, 0, 858, 220, 42, (0, 1, 0), m, m2, bow=(0, 0.02, 0)); B(q, 0, 804, 252, 0, 807, 296, 40, (0, 1, 0.1), li, m2, bow=(0, 0.02, 0))
    # cyan fan: broad curved crystal blades, every root sits under the indigo blades
    leafc(tk, p3(0, 838, 176), p3(0, 798, 56), 0.54, (1, 0, 0), (0, 0.13, 0.03), th=0.9)
    leafc(tk, p3(0, 822, 146), p3(0, 757, 92), 0.36, (1, 0, 0), (0, 0.06, 0.07), th=0.8); leafc(tk, p3(0, 810, 172), p3(0, 741, 133), 0.34, (1, 0, 0), (0, 0.05, 0.08), th=0.8); leafc(k, p3(0, 798, 202), p3(0, 757, 179), 0.24, (1, 0, 0), (0, 0.03, 0.05), th=0.8)
    for s in (1, -1):
        leafc(tk, p3(s * 24, 840, 196), p3(s * 59, 853, 90), 0.56, (s * 0.9, 0.8, 0), (0, 0.1, 0))
        leafc(tk, p3(s * 32, 832, 226), p3(s * 73, 874, 152), 0.44, (s * 0.8, 0.9, 0), (0, 0.1, -0.05))
        leafc(k, p3(s * 32, 816, 246), p3(s * 71, 861, 211), 0.32, (s * 0.8, 0.8, 0.1), (0, 0.05, -0.04)); leafc(k, p3(s * 18, 800, 262), p3(s * 46, 834, 250), 0.2, (s, 0.4, -0.2))

# ---------------------------------------------------------------- pedestal (concept box PEDESTAL): gear drum, glow ring, indigo floor, clusters, floating crystals
def _pedestal():
    R = 2.62; C = V((0, 0.1, 0)); pt = bk.Part(f"{NAME}_Pedestal"); dk, dk2, gl = M["second"], M["second2"], M["glow"]; fl = bk.stud_mat(f"{NAME}_Floor", bk.hex2lin("#2C3572"), cell=0.4, stud=0.4, contrast=0.35, rough=0.7)
    pr = lambda r, h, z, m, t=None: pt.prism(48, r, h, C + V((0, 0, z)), m, top_radius=t)
    pr(R * 0.97, 0.12, 0, dk); pr(R, 0.1, 0.05, dk2); pr(R * 1.004, 0.04, 0.15, gl); pr(R * 0.985, 0.13, 0.19, dk, R * 0.96); pr(R * 0.9, 0.012, 0.318, gl); pr(R * 0.885, 0.045, FLOOR - 0.045, fl)
    for i in range(12):
        t = 2 * math.pi * (i + 0.5) / 12; o = V((math.cos(t), math.sin(t), 0)); a = math.degrees(t) + 90
        pt.box((0.62, 0.34, 0.27), C + o * R * 1.0 + V((0, 0, 0.135)), dk, (0, 0, a), taper=0.94)
        t2 = 2 * math.pi * i / 12; o2 = V((math.cos(t2), math.sin(t2), 0)); pt.box((0.5, 0.2, 0.09), C + o2 * R * 0.93 + V((0, 0, 0.345)), dk2, (0, 0, math.degrees(t2) + 90), taper=0.95)
    pt.finish()
    k = bp.FPart(f"{NAME}_Props", (0, 0, 0)); rnd = random.Random(5)
    for ang, big in ((256, 0.34), (346, 0.42), (62, 0.55), (212, 0.42)):
        t = math.radians(ang); c = C + V((R * 0.9 * math.cos(t), R * 0.9 * math.sin(t), FLOOR - 0.05))
        for i, (du, dv, h) in enumerate(((0, 0, 1.0), (0.17, 0.05, 0.62), (-0.15, 0.03, 0.7), (0.05, -0.14, 0.45))):
            b = c + V((-math.sin(t) * du - math.cos(t) * dv, math.cos(t) * du - math.sin(t) * dv, 0)); cry(k, b, b + V(((b - c).x * 0.9, (b - c).y * 0.9, big * h)), 0.24 * big * (0.6 + h * 0.6) / 0.5, (0.3, -1, 0.2), waist=0.55)
    for ang, z in ((205, 1.5), (18, 1.7), (90, 2.4)):
        t = math.radians(ang); c = C + V(((R + 0.1) * math.cos(t), (R + 0.1) * math.sin(t), z)); cry(k, c - V((0, 0, 0.21)), c + V((0, 0, 0.21)), 0.2, (0, -1, 0), waist=0.5, foot=0.03)
    finish_crystal(k)

def finish_crystal(k):
    """Crystals: bright thin facet edges and a navy instead of a black outline."""
    if not len(k.bm.faces): return
    k.mats.append(M["edgeC"]); e = len(k.mats) - 1; ob = k.finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.007; b.angle_limit = math.radians(12); b.material = e; ob.data.materials[-1] = M["inkblue"]; ob.modifiers["BK_Outline"].thickness = 0.016

STEPS = [("materials", _materials), ("body", _body), ("necks", _necks), ("heads", _heads), ("legs", _legs), ("tail", _tail)]
def build(pedestal=True):
    bk.begin(NAME); [x.clear() for x in (M, P, D, K)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for key in list(P):
        blue = [M[x] for x in ("main", "main2", "main3", "lite", "shade")]
        bp.finish_edges(P[key], blue, M["edge"], 0.009)
        if len(D[key].bm.faces): D[key].finish()
        finish_crystal(K[key])
    for ob in bpy.data.collections[f"BK_{NAME}"].all_objects:                      # finer ink on the small face parts
        o = ob.modifiers.get("BK_Outline")
        if o and "_Crystal" not in ob.name: o.thickness = 0.014 if ("HeadL" in ob.name or "HeadR" in ob.name or "Jaw" in ob.name) else 0.018
    if pedestal: _pedestal()
    return P

# ---------------------------------------------------------------- checks
WORK = os.path.join(HERE, "_work")
KON = lambda n: os.path.join(HERE, "Konzept", f"kristallkerberus_{n}.webp")
CALLOUTS = [(10, 532, 205, 792), (219, 532, 401, 792), (415, 532, 601, 792), (615, 532, 788, 792), (801, 532, 984, 792), (997, 532, 1207, 792), (1220, 532, 1413, 792)]
DETAILS = [(15, 27, 413, 415), (430, 27, 828, 415), (844, 27, 1243, 415), (1259, 27, 1657, 415), (15, 480, 402, 871), (419, 480, 770, 871), (786, 480, 1199, 871), (1215, 480, 1658, 871)]
VIEWS = [(12, 30, 410, 416), (424, 30, 829, 416), (843, 30, 1249, 416), (1264, 30, 1661, 416), (12, 483, 410, 868), (424, 483, 829, 868), (843, 483, 1249, 868), (1264, 483, 1661, 868)]
def checks(out_dir, tag, what="all"):
    sys.path.insert(0, WORK); import concept_tools as ct, sheetdef; importlib.reload(ct); importlib.reload(sheetdef)
    mid = tuple(p3(0, 635, 250))
    j = lambda n: os.path.join(out_dir, f"{n}_{tag}.png"); ped = [o for o in bpy.data.collections[f"BK_{NAME}"].all_objects if "_Pedestal" in o.name or "_Props" in o.name]
    for o in ped: o.hide_render = True
    ct.detail_sheet(KON("ansichten"), [(mid, 0, 5, 12.4, 80), (mid, 30, 6, 14.5, 85), (mid, 90, 5, 13.2, 80), (mid, 145, 8, 13.2, 80), (mid, 180, 5, 12.4, 80), (mid, 215, 8, 13.2, 80), (mid, 270, 5, 13.2, 80), (mid, 0, 89.9, 13.2, 80)], j("ansichten"), size=400, boxes=VIEWS)
    for o in ped: o.hide_render = False
    hc = lambda k, x, y, z: tuple(head_frame(k) @ V((x, y, z)))
    C, S, L = hc("C", 0, 20, 0), hc("C", 0, 60, 10), hc("L", 0, 30, -10); ch = tuple(p3(0, 460, 290)); paw = tuple(p3(-100, 510, 405)); lg = tuple(p3(100, 530, 370)); tail = tuple(p3(0, 815, 160))
    ct.detail_sheet(KON("details"), [(C, 0, 3, 5.2, 85), (S, 90, 3, 5.2, 85), (L, -15, 6, 4.4, 85), (ch, 0, 3, 4.0, 85), (lg, 0, 5, 4.6, 85), (paw, 0, 8, 2.9, 85), (tuple(p3(100, 720, 250)), 90, 5, 6.0, 85), (tail, 90, 3, 5.4, 85)], j("details2"), size=400, boxes=DETAILS)
    if what != "all": return
    ct.score_views(NAME, sheetdef.load(), j("score"))
    import overlay; importlib.reload(overlay); overlay.overlay(NAME, p3, j("overlay"))
    ct.detail_sheet(KON("konzept"), [(C, 0, 3, 5.2, 85), (L, 70, 3, 4.4, 85), (ch, 0, 3, 4.0, 85), (paw, 0, 4, 3.6, 85), (tail, 90, 3, 5.0, 85), (tuple(p3(0, 660, 205)), 90, 6, 4.4, 85), (mid, 0, 89.9, 13.2, 80)], j("details"), size=300, boxes=CALLOUTS)
    ct.face_check(C, j("face"), dist=3.6, size=300)

def run(out_dir, mode="sheet", preset=None):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME); tag = os.environ.get("KK_TAG", "v2")
    bk.setup_stage(NAME, PLAN["preset"], light=float(os.environ.get("KK_LIGHT", LIGHT)), azimuth=30.0, elevation=7.0, lens=85, res=int(os.environ.get("KK_RES", 1080)), margin=0.7)
    bpy.context.scene.view_settings.view_transform = 'Standard'                    # palette colours stay true (PBR Neutral turns the indigo into black-blue)
    if mode == "neck":
        import concept_tools as ct; n = tuple(p3(0, 550, 170)); ped = [o for o in bpy.data.collections[f"BK_{NAME}"].all_objects if "_Pedestal" in o.name or "_Props" in o.name]
        for o in ped: o.hide_render = True
        ct.detail_sheet(KON("ansichten"), [(n, a, 8, 8.0, 80) for a in (90, 145, 180, 215)], os.path.join(out_dir, f"neck_{tag}.png"), size=480, boxes=[VIEWS[i] for i in (2, 3, 4, 5)])
        for o in ped: o.hide_render = False
    if mode == "quick": checks(out_dir, tag, "quick")
    if mode in ("score", "all"): checks(out_dir, tag)
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, f"sheet_{tag}.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=420, margin=0.86))
    if mode in ("still", "quick", "score", "all"): print(bk.render_still(os.path.join(out_dir, f"hero_{tag}.png")))
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallkerberus.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
