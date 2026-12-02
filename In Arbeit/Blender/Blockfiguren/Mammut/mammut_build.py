"""Mammut - crowned ice mammoth king (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/mammut_konzept.webp (4 views, top view, boxes) and Konzept/mammut_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python mammut_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
bk.WELD = True
from mathutils import Vector

NAME = "Mammut"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, stands on a round frost shrine. Model faces -Y, its LEFT = +X, perfectly mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view, centre 184.5), y = column of the side
# view - 595 (minus = front), z = row (484 = ground). Feet centre y = 55 = plate centre.
# PARTS LIST: crown (hexagon, snowflake, 2 wings), 5 + 2 tiny head crystals, 2 brows of 3 blocks, 2 eyes + sockets, 2 cheek plates with rune,
#   2 cheek tufts, trunk 8 segments + gold band + tip, 2 tusks of 9 segments with 2 gold rings + diamonds, 2 ears (roof of 3, violet + lilac blades),
#   body of plates, saddle: 2 bevelled plates with squares per side, gold trim, rump squares, belt with hexagon gem per side, 9 spine crystals,
#   side banner (flap, frame, snowflake, gem, ice crystal) and chest banner per side, coat 3 rows, belly fringe,
#   4 legs (courses, chevron runes, gold rods, band, 10 toes all round as drawn in front, side and back), tail with 3 rings + crystal tuft
bk.PRESETS["frost"] = dict(bk.PRESETS["abyss"], bg_top=(0.03, 0.07, 0.2), bg_bottom=(0.2, 0.42, 0.62), bloom=0.3, key=(0.95, 0.97, 1.0))
PLAN = {"category": "boss", "preset": "frost"}
COL = dict(main="#454A72", edge="#757DAE", dark="#272A4A", mid="#3B4066", fur="#D3D0E6", fur2="#B7B3D4", under="#9A95BF", pale="#CFE3F3", violet="#C88FE0", violet2="#AE72CC", gold="#E9A02A", gold2="#F6BC52", white="#F1EFFA")
LIGHT, G = 2.0, 484 + 86                                      # 86 px = floor height of the plate
M, P, D, PL = {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - 55) / 100, (G - z) / 100))
def part(key, pivot, parent=None, **k):
    """Part + its decal part (eyes, runes, printed squares: no ink outline, no bevel)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); return q, D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.35 if "gold" in k else 0.55) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#0C0E22"), studs=False, rough=0.9))
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    glow("glow", (0.03, 0.8, 1.0), 1.15, (0.0, 0.03, 0.05)); glow("eye", (0.04, 0.85, 1.0), 1.5, (0.0, 0.03, 0.05)); glow("flake", (0.2, 0.85, 1.0), 1.3, (0.02, 0.1, 0.14))
    glow("cry", (0.0, 0.62, 0.95), 0.6, (0.005, 0.35, 0.5)); glow("cry2", (0.12, 0.95, 1.0), 0.85, (0.05, 0.5, 0.6)); glow("cry3", (0.0, 0.36, 0.8), 0.55, (0.0, 0.2, 0.38))
    for k, c in (("ice1", "#CDE6F6"), ("ice2", "#9CCFEA"), ("ice3", "#6FB4DC")): M[k] = bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.4)

# ---------------------------------------------------------------- shared shapes
def CRY(): return [M[c] for c in ("cry2", "cry", "cry3", "cry", "cry2", "cry")]
def gem(q, a, b, r, flat=1.0, mats=None, waist=0.5, sides=6, turn=0.5):
    a, b = p3(*a), p3(*b); bp.gem(q, a, b - a, r / 100, (b - a).length, mats or CRY(), flat, sides=sides, turn=turn, waist=waist)
def mir(fn):
    for s in (1, -1): fn(s, lambda x, y, z: p3(s * x, y, z))
def blade(q, a, b, n, w, th, mat, neck=0.8, sh=0.62, tip=0.1):
    """Fur / feather blade a -> b (world): flat back, ridge in the middle, pointed end; n = direction the ridge faces, w / th in pixels."""
    u = (b - a).normalized(); n = (n - u * n.dot(u)).normalized(); s = u.cross(n); w, th = w / 200, th / 100
    r = lambda t, k, e: [a + (b - a) * t + s * (x * w * k) + n * (y * th * e) for x, y in ((-1, -0.5), (1, -0.5), (1, 0.2), (0.25, 0.6), (-0.25, 0.6), (-1, 0.2))]
    bp.loft(q, [r(0, neck, 0.8), r(sh, 1.0, 1.0), r(1, tip, 0.35)], mat)
    i = lambda t, k, x: [a + (b - a) * t + u * x + s * (p * (w * k + 0.008)) + n * y for p, y in ((-1, -0.022), (1, -0.022), (1, 0.012), (-1, 0.012))]; bp.loft(q, [i(0, neck, 0), i(sh, 1.0, 0.004), i(1, tip, 0.012)], M["ink"])      # ink twin: dark line between neighbours
def frame(q, f, O, I, mat, d0=-0.05, d1=0.05, closed=True, mats=None):
    """Mitred frame: f(u, v, depth) -> world, O / I = outer and inner outline."""
    n = len(O)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; k = [O[i], O[j], I[j], I[i]]; bp.hexa(q, [f(*a, d0) for a in k], [f(*a, d1) for a in k], mats[i % len(mats)] if mats else mat)
def plate(q, f, pts, mat, d0, d1, k=1.0):
    """Convex 4-corner plate in a frame function; k < 1 = bevelled front."""
    c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]; t = [(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k) for a, b in pts]; bp.hexa(q, [f(*a, d0) for a in pts], [f(*a, d1) for a in t], mat)
def line(q, f, pts, w, mat, e, th=0.03):
    for a, b in zip(pts, pts[1:]): A, B = f(*a, e), f(*b, e); n = f(*a, e + 0.1) - A; bp.bar(q, A, B, n, w / 100, th, mat)
def beam(q, pts, w, h, mat, caps=0.015):
    """Square gold trim through [(world point, normal)]; w = width on the surface, h = height, pixels."""
    R = []
    for i, (c, n) in enumerate(pts):
        u = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); n = (n - u * n.dot(u)).normalized(); s = u.cross(n)
        a = (pts[i][0] - pts[i - 1][0]).normalized() if 0 < i else u; m = 1 / max(0.6, abs(a.dot(u))); R.append([c + s * (x * w * m / 200) + n * (y * h / 100) for x, y in ((-1, -0.5), (1, -0.5), (1, 0.45), (0.6, 0.6), (-0.6, 0.6), (-1, 0.45))])
    for a, b in zip(R, R[1:]): bp.loft(q, [a, b], mat)

# ---------------------------------------------------------------- body
BODY = ((-112, 188, 46), (-90, 168, 66), (-50, 158, 94), (0, 164, 106), (40, 168, 108), (80, 177, 107), (110, 187, 103), (140, 202, 96), (160, 216, 87), (180, 237, 70), (194, 262, 42))      # y, top row, half width
MID = 330
def prof(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: t = max(0.0, (y - a[0]) / (b[0] - a[0])); return a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
    return BODY[-1][1:]
def ring(y, a, k=1.0, e=0.0):
    """Body surface: a = angle (0 = its left side, 90 = top, 270 = belly)."""
    T, W = prof(y); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); bot = 52 if y > -60 else 14; k = k * (1 - 0.15 * min(1.0, max(0.0, (38 - math.degrees(math.asin(max(-1.0, min(1.0, s))))) / 26)))
    return p3((W * k + e) * math.copysign(abs(c) ** (1.0 if s >= 0 else 0.6), c), y, MID - s * (((MID - T) if s >= 0 else bot) * k + e))
def surf(y, z, s=1, e=0.0):
    """(point, normal) on the flank at side-view (y, z)."""
    def q(y, z): T, W = prof(y); return V((s * W * math.sqrt(max(0.0, 1 - (max(0.0, MID - z) / max(MID - T, 1)) ** 2)), y, z))
    c = q(y, z); a, b = q(y + 2, z) - q(y - 2, z), q(y, z + 2) - q(y, z - 2); n = V((a.x, a.y, -a.z)).cross(V((b.x, b.y, -b.z))); n = n.normalized(); n = n if n.x * s > 0 else -n
    return p3(*c) + n * e / 100, n

def _body():
    q, d = part("Body", (0, 55, 300)); m, dk = M["main"], M["mid"]; ys = (-112, -90, -62, -30, 2, 34, 66, 98, 126, 150, 170, 186, 194); N = 16
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for j in range(N):
            a, b = 360 / N * (j + 0.5 * (i % 2)), 360 / N * (j + 1 + 0.5 * (i % 2)); g = 0.5; e = 1.2 * ((i * 3 + j) % 3) - 1
            bp.hexa(q, [ring(y0 + 0.4, a + g, 0.84), ring(y0 + 0.4, b - g, 0.84), ring(y1 - 0.4, b - g, 0.84), ring(y1 - 0.4, a + g, 0.84)], [ring(y0 + 0.4, a + g, 1, e), ring(y0 + 0.4, b - g, 1, e), ring(y1 - 0.4, b - g, 1, e), ring(y1 - 0.4, a + g, 1, e)], m if (i * 5 + j) % 4 else dk)
    bp.loft(q, [[ring(y, 22.5 * j, 0.9) for j in range(N)] for y in ys], M["ink"])
    for y0, k0, y1, k1, c in ((-111, 0.97, -118, 0.82, dk), (-117, 0.74, -123, 0.6, m), (-122, 0.5, -127, 0.36, dk)): bp.loft(q, [[ring(y0, 22.5 * j, k0) for j in range(N)], [ring(y1, 22.5 * j, k1) for j in range(N)]], c)      # chest (visible when the trunk is raised)
    # spine crystals: 9 in one row
    for y0, z0, y1, z1, r in ((-46, 168, -41, 129, 9), (-24, 170, 1, 115, 16), (14, 178, 62, 92, 23), (55, 182, 76, 137, 12.5), (83, 190, 122, 133, 18), (126, 204, 155, 160, 15.5), (149, 219, 172, 188, 13), (167, 235, 190, 210, 11.5), (180, 252, 203, 241, 10)):
        gem(q, (0, y0, z0), (0, y1, z1), r, 0.92)

# coat: plan curve around the body at a row
def plan(v, z):
    """v = 0 (front end of the coat) ... 1 (beside the tail); returns (x, y) and the outward normal for the left side."""
    X = 88 + 10 * min(1, max(0, (z - 240) / 100)) ** 0.7; pts = [V((X * 0.83, -70)), V((X * 0.98, -48)), V((X, -5)), V((X, 60)), V((X, 112)), V((X * 0.93, 150)), V((X * 0.72, 178)), V((X * 0.4, 191)), V((X * 0.1, 194))]
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    s = v * L[-1]; i = max(k for k in range(len(pts) - 1) if s >= L[k] - 1e-6); t = (s - L[i]) / (L[i + 1] - L[i]); u = (pts[i + 1] - pts[i]).normalized(); return pts[i] + (pts[i + 1] - pts[i]) * t, V((u.y, -u.x))

def _coat():
    q = P["Body"]; rnd = random.Random(4)
    def side(s, f):
        for r, (z0, z1, n, e0, e1) in enumerate(((306, 367, 11, -4, 10), (272, 331, 11, -3, 14), (238, 295, 11, -3, 18))):
            for i in range(n):
                v = min(0.985, (i + (0.5 if r != 1 else 0.02)) / n); b, nb = plan(v, z1); dz = 24 if r == 2 and b.y > 104 else 10 if r == 1 and b.y > 104 else 0; a, na = plan(v, z0 + dz); j = rnd.uniform(-3, 3) + dz * 0.6; z = z0 + dz; h = 1.6 * (i % 2)
                if (r == 2 and a.y < -40) or (r and 42 < b.y < 114): continue
                A, B = f(a.x + na.x * (e0 + h), a.y + na.y * (e0 + h), z), f(b.x + nb.x * (e1 + h), b.y + nb.y * (e1 + h), z1 + j); blade(q, A, B, V((s * nb.x, nb.y, 0.15)), 28, 12, M["fur"] if (i * 2 + r) % 4 else M["fur2"], 1.0, 0.64, 0.06)
                u = (B - A) * 0.7; o = V((s * nb.x, nb.y, 0)); t = V((-o.y, o.x, 0)) * 0.2; bp.hexa(q, [A - t - o * 0.12, A + t - o * 0.12, A + u + t - o * 0.12, A + u - t - o * 0.12], [A - t - o * 0.03, A + t - o * 0.03, A + u + t - o * 0.03, A + u - t - o * 0.03], M["under"])      # lining: no dark holes between the blades
        for i, (x, y, z0, z1, w) in enumerate(((84, 30, 345, 384, 22), (80, 46, 348, 391, 22), (84, 62, 345, 386, 22), (80, 78, 348, 380, 20), (50, 38, 350, 390, 22), (48, 62, 350, 393, 22),           # fringe between the legs
                                               (30, -84, 318, 377, 22), (52, -90, 316, 368, 22), (74, -86, 318, 380, 22), (88, -72, 322, 374, 20), (10, -84, 318, 384, 22), (66, -112, 305, 362, 18))):     # fringe under the chest
            n = V((s * 0.4, -1, 0)) if y < -60 else V((s, 0, 0)); blade(q, f(x, y, z0), f(x, y, z1), n, w, 10, M["fur2"])
    mir(side)

# ---------------------------------------------------------------- saddle, banners, belt
FRM = [(34, 252), (122, 252), (123, 303), (80, 342), (35, 303)]; FRI = [(45, 259), (112, 259), (112, 299), (80, 327), (46, 299)]
def _saddle():
    q, d = P["Body"], D["Body"]; g, g2 = M["gold"], M["gold2"]
    def side(s, f):
        sf = lambda y, z, e: surf(y, z, s, e * 100)[0]
        for A, S in (([(6, 176), (50, 181), (60, 221), (16, 216)], [(18, 187), (40, 189), (47, 208), (27, 206)]), ([(55, 182), (99, 190), (107, 223), (65, 221)], [(69, 193), (90, 196), (95, 213), (75, 210)])):      # 2 bevelled plates with a printed square
            plate(q, sf, A, M["main"], -0.06, 0.065, 0.84); plate(d, sf, S, M["white"], 0.03, 0.075)
        for S in ([(131, 211), (141, 214), (146, 224), (136, 221)], [(157, 225), (165, 229), (169, 238), (161, 234)]): plate(d, sf, S, M["white"], -0.02, 0.035)
        S = lambda y, z, e=2.0: surf(y, z, s, e); W = lambda x, y, z, n: (f(x, y, z), V((s * n[0], n[1], n[2])))
        beam(q, [W(33, -100, 164, (0.2, 0, 1)), W(34, -64, 159, (0.2, 0, 1)), W(35, -47, 150, (0.3, -0.3, 1)), W(50, -42, 168, (0.8, -0.1, 0.6)), S(-38, 182), S(-5, 190), S(11, 221), S(33, 242)], 11, 11, g)
        beam(q, [W(8, 104, 184, (0.1, 0, 1)), S(106, 190), S(120, 221), S(112, 244)], 10, 10, g)
        beam(q, [S(108, 251), S(124, 253), S(146, 245), S(160, 250)], 10, 10, g); beam(q, [S(160, 250), S(176, 253), S(189, 266), W(9, 199, 270, (0, 1, 0.2))], 10, 10, g)
        hx = lambda k, cy=160, cz=250: [(cy, cz - 23 * k), (cy + 17 * k, cz - 11 * k), (cy + 17 * k, cz + 10 * k), (cy, cz + 23 * k), (cy - 17 * k, cz + 10 * k), (cy - 17 * k, cz - 11 * k)]
        c, n = surf(160, 250, s); n = (n + V((0, 0.75, 0))).normalized(); c = c + n * 0.03; t = V((-s * 0.5, 1, 0)); t = (t - n * t.dot(n)).normalized(); w = t.cross(n); w = w if w.z > 0 else -w; hf = lambda y, z, e: c + t * ((y - 160) / 100) - w * ((z - 250) / 100) + n * e
        frame(q, hf, hx(1.0), hx(0.6), g, -0.03, 0.1, mats=[g2, g, g, g, g, g2]); bp.loft(q, [[hf(*a, -0.03) for a in hx(0.62)], [hf(*a, 0.06) for a in hx(0.62)]], M["dark"]); bp.loft(q, [[hf(*a, 0.05) for a in hx(0.5)], [hf(*a, 0.14) for a in hx(0.08)]], lambda k: CRY()[k])
        # side banner (own part, swings)
        b, bd = part(f"Banner{'L' if s > 0 else 'R'}", (s * 106, 78, 240), "Body"); bf = lambda y, z, e: f(112 + (z - 250) * 0.135 + e * 100, y, z)
        fl = [(31, 231), (112, 231), (122, 252), (34, 252)]; bp.hexa(b, [f(88, *fl[0]), f(88, *fl[1]), f(102, *fl[2]), f(102, *fl[3])], [f(99, *fl[0]), f(99, *fl[1]), f(115, *fl[2]), f(115, *fl[3])], M["edge"])
        fp = lambda y, z, e: f(99 + (z - 231) * 0.762 + e * 100, y, z); [bp.hexa(bd, [fp(*a, -0.01) for a in k], [fp(*a, 0.012) for a in k], M["glow"]) for k in ([(40, 232.5), (108, 232.5), (109, 237), (42, 237)], [(42, 236.8), (56, 236.8), (51, 243), (45, 248)], [(70, 236.8), (86, 236.8), (80, 249), (77, 249)], [(96, 236.8), (109, 236.8), (112, 247), (105, 242)])]
        bp.loft(b, [[bf(*a, -0.08) for a in FRI], [bf(*a, -0.01) for a in FRI]], M["dark"]); frame(b, bf, FRM, FRI, g, -0.09, 0.045, mats=[g2, g, g, g, g])
        bp.snowflake(bd, bf(80, 278, 0.0), V((0, s, 0)), bf(80, 268, 0) - bf(80, 278, 0), V((s, 0, 0.13)), 0.235, M["flake"], 0.03)
        dm = lambda k: [(80, 321 - 10 * k), (80 + 8 * k, 322), (80, 321 + 9 * k), (80 - 8 * k, 322)]; bp.loft(b, [[bf(*a, -0.02) for a in dm(1)], [bf(*a, 0.06) for a in dm(0.06)]], lambda k: CRY()[k])
        gem(b, (s * 113, 80, 328), (s * 116, 80, 388), 14, waist=0.3)
        # chest banner
        n = V((s * 0.85, -0.53, 0)); t = V((s * 0.53, 0.85, 0)); c = f(82, -97, 340); cf = lambda u, z, e: c + t * (u / 100) + V((0, 0, (340 - z) / 100)) + n * e
        O, I = [(-25, 290), (25, 284), (24, 347), (-1, 390), (-24, 347)], [(-17, 298), (17, 293), (16, 343), (-1, 374), (-16, 343)]
        bp.loft(q, [[cf(*a, -0.07) for a in I], [cf(*a, 0.0) for a in I]], M["dark"]); frame(q, cf, O, I, g, -0.08, 0.04, mats=[g2, g, g, g, g])
        dm = lambda k: [(0, 338 - 15 * k), (7 * k, 338), (0, 338 + 15 * k), (-7 * k, 338)]; bp.loft(q, [[cf(*a, -0.01) for a in dm(1)], [cf(*a, 0.05) for a in dm(0.06)]], lambda k: CRY()[k]); line(d, cf, [(-8, 313), (0, 304), (8, 313)], 4, M["glow"], 0.005)
    mir(side)

# ---------------------------------------------------------------- legs
def _legs():
    g, g2 = M["gold"], M["gold2"]; E = 2 / 2.7
    def side(s, f):
        for key, cx, cy, hx, hy in (("F", 72, -22, 41, 46), ("B", 65, 130, 39, 46)):
            q, d = part(f"Leg{key}{'L' if s > 0 else 'R'}", (s * cx, cy, 335), "Body"); sg = lambda v, e: math.copysign(abs(v) ** e, v)
            def pt(a, z, k=1.0, e=0.0): c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return f(cx + (hx * k + e) * sg(c, E), cy + (hy * k + e) * sg(n, E), z)
            def course(z0, z1, k0, k1, n, off, mat, ki=0.75, gap=0.6):
                for i in range(n): a, b = 360 / n * (i + off) + gap, 360 / n * (i + 1 + off) - gap; bp.hexa(q, [pt(a, z0 + 0.4, ki), pt(b, z0 + 0.4, ki), pt(b, z1 - 0.4, ki), pt(a, z1 - 0.4, ki)], [pt(a, z0 + 0.4, k0), pt(b, z0 + 0.4, k0), pt(b, z1 - 0.4, k1), pt(a, z1 - 0.4, k1)], mat(i))
            m = lambda i: M["main"] if i % 4 else M["mid"]; N = 8
            course(330, 360, 0.8, 0.82, N, 0.5, m, 0.6); course(360, 390, 0.84, 0.97, N, 0.0, m, 0.7); course(390, 421, 0.98, 1.0, N, 0.5, m); course(440, 456, 0.93, 1.0, 10, 0.5, m)
            bp.loft(q, [[pt(22.5 * j, z, 0.88) for j in range(16)] for z in (385, 476)], M["ink"])
            course(420, 441, 1.1, 1.1, 12, 0.0, lambda i: g2 if i % 3 == 0 else g, 0.8, 0.0)
            for i in range(10):                                                                        # toes: chamfered tops, all round
                a, b = 36 * (i - 0.5) + 1.0, 36 * (i + 0.5) - 1.0; sec = lambda z, k: [pt(a, z, 0.7), pt(b, z, 0.7), pt(b - 2 * (k < 1.15), z, k), pt(a + 2 * (k < 1.15), z, k)]
                bp.loft(q, [sec(451, 1.04), sec(460, 1.17), sec(483.8, 1.2)], M["fur"])
            # runes and rods on the front / outer / rear face: w = world axis along the face
            def onface(dr, u, z, e):
                if dr == "x": v = max(0.0, 1 - abs(u - cy) ** 2.7 / hy ** 2.7) ** (1 / 2.7); return f(cx + hx * v + e * 100, u, z)
                v = max(0.0, 1 - abs(u - cx) ** 2.7 / hx ** 2.7) ** (1 / 2.7); return f(u, cy + dr * (hy * v + e * 100), z)
            F = lambda dr: (lambda u, z, e: onface(dr, u, z, e))
            def chev(dr, u):
                for k in ([(u - 14, 403), (u, 394), (u, 402), (u - 14, 412)], [(u, 394), (u + 14, 403), (u + 14, 412), (u, 402)]): bp.hexa(d, [F(dr)(*a, -0.02) for a in k], [F(dr)(*a, 0.035) for a in k], M["glow"])
            def rod(dr, u):
                for k in ([(u - 9, 389), (u, 379), (u + 9, 389), (u, 397)], [(u - 4, 392), (u + 4, 392), (u + 4, 412), (u - 4, 412)], [(u - 5.5, 410), (u + 5.5, 410), (u + 5.5, 421), (u - 5.5, 421)]): bp.hexa(q, [F(dr)(*a, -0.03) for a in k], [F(dr)(*a, 0.045) for a in k], g)
            chev("x", cy - 25); rod("x", cy + 10 if key == "F" else cy + 5)
            if key == "F": chev(-1, 60); rod(-1, 89)
            else: chev(-1, 55); rod(1, 88)
    mir(side)

# ---------------------------------------------------------------- head
HP = ((20, -176), (54, -142), (68, -116), (68, -78)); HC = -118
HR = ((139, 0.36, 0.4), (147, 0.74, 0.74), (163, 0.95, 0.93), (190, 1.0, 1.0), (222, 1.0, 1.0), (248, 0.93, 0.96), (262, 0.66, 0.8))      # row, scale x, scale y
def hring(i, k=1.0):
    z, kx, ky = HR[i]; h = [(x * kx * k, HC + (y - HC) * ky * k) for x, y in HP]; a = [(-x, y) for x, y in h[::-1]]; full = h + a; out = []      # 8 corners, long edges split
    for j, (p, n) in enumerate(zip(full, full[1:] + full[:1])): m = 2 if j in (3, 7, 0, 6) else 1; out += [(p[0] + (n[0] - p[0]) * t / m, p[1] + (n[1] - p[1]) * t / m) for t in range(m)]
    return [p3(x, y, z) for x, y in out]
def hf(x, z, e, s=1):
    """Face surface: x from the centre, row z, e = height over it (BU)."""
    (x0, y0), (x1, y1), (x2, y2), _ = HP
    if x <= x0: y, n = y0, V((0, -1, 0))
    elif x <= x1: y, n = y0 + (y1 - y0) * (x - x0) / (x1 - x0), V((0.707, -0.707, 0))
    else: y, n = y1 + (y2 - y1) * (x - x1) / (x2 - x1), V((0.88, -0.47, 0))
    return p3(s * x, y, z) + V((s * n.x, n.y, 0)) * e

def _head():
    q, d = part("Head", (0, -92, 230), "Body"); m, dk = M["main"], M["mid"]; g, g2 = M["gold"], M["gold2"]
    for i in range(len(HR) - 1):
        A, B, a, b = hring(i), hring(i + 1), hring(i, 0.8), hring(i + 1, 0.8); n = len(A)
        for j in range(n):
            k = (j + 1) % n; sh = lambda p, r, w=0.006: p + (r - p).normalized() * w
            bp.hexa(q, [a[j], a[k], b[k], b[j]], [sh(A[j], A[k]), sh(A[k], A[j]), sh(B[k], B[j]), sh(B[j], B[k])], m if (i * 3 + j) % 4 else dk)
    bp.loft(q, [hring(i, 0.9) for i in range(len(HR))], M["ink"]); T = hring(0, 1.0); bp.loft(q, [[x + V((0, 0, -0.05)) for x in T], [x + V((0, 0, 0.02)) for x in T]], m)
    # crown: hexagon with snowflake, wings
    C = lambda x, z, e: p3(x, -182 + (178 - z) * 0.36 - e * 94, z - e * 34); O = [(0, 136), (37, 161), (34, 197), (0, 219), (-34, 197), (-37, 161)]; I = [(0, 149), (26, 166), (24, 191), (0, 205), (-24, 191), (-26, 166)]
    frame(q, C, O, I, g, -0.17, 0.03, mats=[g2, g, g, g, g, g2]); bp.loft(q, [[C(*a, -0.2) for a in I], [C(*a, -0.04) for a in I]], M["dark"])
    bp.hexa(q, [C(-30, 150, -0.35), C(30, 150, -0.35), C(27, 206, -0.3), C(-27, 206, -0.3)], [C(-33, 160, -0.14), C(33, 160, -0.14), C(30, 198, -0.14), C(-30, 198, -0.14)], dk)
    bp.snowflake(d, C(0, 178, 0.01), V((1, 0, 0)), C(0, 168, 0) - C(0, 178, 0), V((0, -0.94, 0.34)), 0.225, M["flake"], 0.07)
    def side(s, f):
        x = lambda *pts: [f(*p) for p in pts]
        w = [((34, -184, 165), (32, -185, 192)), ((54, -168, 163), (53, -168, 187)), ((73, -141, 160), (73, -139, 180)), ((83, -116, 156), (84, -112, 173)), ((93, -90, 146), (92, -89, 149))]          # crown wing: 4 tapering plates, tip turned up
        bp.loft(q, [[f(*a), f(*b), f(b[0] - o, b[1] + o, b[2] - 1), f(a[0] - o, a[1] + o, a[2] + 1)] for (a, b), o in zip(w, (10, 10, 10, 8, 1.5))], g)
        bp.hexa(q, x((64, -122, 170), (73, -94, 164), (73, -94, 175), (64, -122, 183)), x((73, -126, 170), (79, -92, 164), (78, -92, 180), (74, -126, 183)), g)
        gem(q, (s * 34, -122, 160), (s * 45, -86, 116), 15.5); gem(q, (s * 60, -108, 168), (s * 72, -74, 132), 11.5); gem(q, (s * 74, -84, 186), (s * 83, -74, 170), 6)
        # brow: 3 thick blocks, inner end low
        U, L = [(14, 213), (34, 201), (54, 194), (68, 192)], [(16, 224), (38, 215), (57, 209), (74, 202)]; H = lambda a, e: hf(*a, e, s)
        for i in range(3): e0, e1 = (0.16, 0.16, 0.14, 0.08)[i:i + 2]; bp.hexa(q, [H(U[i], -0.06), H(U[i + 1], -0.06), H(L[i + 1], -0.06), H(L[i], -0.06)], [H((U[i][0] + 0.5, U[i][1] + 2), e0), H((U[i + 1][0] - 0.5, U[i + 1][1] + 2), e1), H((L[i + 1][0] - 0.5, L[i + 1][1] - 1), e1), H((L[i][0] + 0.5, L[i][1] - 1), e0)], M["fur"])
        # socket ring and half-disc eye
        so = [(15, 226), (20, 241), (35, 249), (55, 246), (67, 233), (68, 209)]; si = [(22, 227), (27, 237), (39, 241), (50, 237), (55, 228), (55, 209)]
        for i in range(5): k = [so[i], so[i + 1], si[i + 1], si[i]]; bp.hexa(q, [H(a, -0.06) for a in k], [H(a, 0.06) for a in k], m)
        bp.hexa(q, [H(a, -0.05) for a in ((18, 214), (57, 208), (57, 238), (24, 242))], [H(a, 0.012) for a in ((18, 214), (57, 208), (57, 238), (24, 242))], M["ink"])
        e = [(23, 224), (52, 213), (52.5, 226), (47, 235), (38, 238), (29, 236)]; bp.loft(d, [[H(a, 0.0) for a in e], [H(a, 0.045) for a in e]], M["eye"])
        cr = [(30, 222), (48, 215), (48, 224), (43, 230), (36, 231)]; bp.loft(d, [[H(a, 0.04) for a in cr], [H(a, 0.056) for a in cr]], M["flake"])
        # cheek: navy plate with rune, lilac blocks on its outer side, pale tuft
        bp.hexa(q, x((33, -135, 248), (62, -135, 248), (60, -135, 279), (33, -135, 279)), x((34, -171, 250), (61, -164, 250), (59, -165, 278), (34, -172, 278)), m)
        R = lambda u, z, e: f(u, -172 + (u - 34) * 0.26 - e * 100, z)
        for k in ([(42, 259), (48, 263), (48, 268), (44, 271)], [(48, 263), (53, 262), (53, 267), (48, 268)], [(53, 262), (55, 259), (57, 270), (53, 267)]): bp.hexa(d, [R(*a, -0.01) for a in k], [R(*a, 0.03) for a in k], M["flake"])
        bp.hexa(q, x((50, -162, 250), (50, -126, 249), (50, -123, 273), (50, -165, 273)), x((66, -157, 253), (66, -131, 252), (70, -127, 272), (70, -161, 272)), M["fur"])
        for y0, y1, z1 in ((-164, -151.5, 282), (-150.5, -137.5, 287), (-136.5, -124, 283)): bp.hexa(q, x((50, y0, 273.5), (50, y1, 273.5), (50, y1 - 2, z1), (50, y0 + 2, z1)), x((69, y0, 273.5), (69, y1, 273.5), (65, y1 - 3, z1), (65, y0 + 3, z1)), M["fur"])
        for a, b, w in (((65, -141, 240), (69, -144, 271), 15), ((67, -128, 237), (75, -131, 288), 18), ((69, -114, 236), (78, -114, 300), 18)): blade(q, f(*a), f(*b), V((s * 0.8, -0.6, 0.1)), w, 11, M["pale"], 0.7, 0.45)
    mir(side)
    gem(q, (0, -136, 166), (0, -106, 100), 20.5)

# ---------------------------------------------------------------- tubes: trunk, tusks, tail
def transport(F, up):
    """Twist-free frames along a path: side vector per point."""
    out = []; s = None
    for i in range(len(F)):
        u = (F[min(i + 1, len(F) - 1)] - F[max(i - 1, 0)]).normalized(); s = u.cross(up) if s is None else s - u * s.dot(u); s = s.normalized(); out.append(s)
    return out
def tube(q, c, w, n, mats, k=1.0, fr=None, flat=1.0, turn=0.5):
    """One segment c[0] -> c[-1] with widths w (px); mats(j) per facet."""
    R = []
    for i, p in enumerate(c):
        u = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); s = fr[i]; s = (s - u * s.dot(u)).normalized(); v = s.cross(u)
        R.append([p + (s * math.cos(a) + v * math.sin(a) * flat) * (w[i] * k / 200) for a in [2 * math.pi * (j + turn) / n for j in range(n)]])
    bp.loft(q, R, mats)
TRUNK = ((0, -172, 228, 50, 50), (0, -179, 251, 66, 55), (0, -183, 279, 64, 55), (0, -184, 306, 61, 54), (0, -184, 330, 58, 53), (0, -182, 350, 55, 52), (0, -179, 368, 51, 51), (0, -176, 380, 48, 50))
def _trunk():
    J = lambda y, z, w: [p3(w, y, z), p3(-w, y, z)]; h = P["Head"]                                          # lower jaw behind the trunk (the sheet is silent): only seen when it trumpets
    for a, b, w0, w1, y0, y1, m in ((250, 281, 27, 25, -152, -112, "main"), (281, 296, 22, 15, -150, -122, "fur")): bp.hexa(h, J(y0, a, w0) + J(y1, a, w0)[::-1], J(y0 + 3, b, w1) + J(y1 - 4, b, w1)[::-1], M[m])
    n = 10; S = lambda y, z, w, t, k=1.0, off=0.0: [p3(w / 2 * k * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), y + t / 2 * k * math.copysign(abs(math.sin(a)) ** 0.75, math.sin(a)), z + off) for a in [2 * math.pi * (j + 0.5) / n for j in range(n)]]
    for i, (a, b) in enumerate(((0, 2), (2, 5), (5, 7), (7, 8))):
        y, z = TRUNK[a][1:3]; part(f"Trunk{i + 1}", (0, y, z), f"Trunk{i}" if i else "Head"); q = P[f"Trunk{i + 1}"]
        for j in range(a, min(b, 7)):
            (_, y0, z0, w0, t0), (_, y1, z1, w1, t1) = TRUNK[j], TRUNK[j + 1]; bp.loft(q, [S(y0, z0 + 0.6, w0, t0, 0.97), S(y0 + (y1 - y0) * 0.3, z0 + (z1 - z0) * 0.3, w0 if j else 63, t0, 1.035), S(y1, z1 - 0.6, w1, t1, 1.0)], M["main"] if j % 3 else M["mid"])
        _, y, z, w, t = TRUNK[a]; bp.loft(q, [S(y, z - 13, w, t, 0.6), S(y, z - 6, w, t, 0.85), S(y, z + 2, w, t, 0.93)], M["mid"])      # ball joint: no gap when the trunk curls
        if i < 3: bp.loft(q, [S(TRUNK[j][1], TRUNK[j][2] - (3 if j == a else 0), TRUNK[j][3], TRUNK[j][4], 0.88) for j in range(a, b + 1)], M["ink"])
    q = P["Trunk4"]; bp.loft(q, [S(-176, 379, 50, 52, 1.06), S(-175, 394, 48, 51, 1.06)], M["gold"]); bp.loft(q, [S(-175, 390, 42, 45, 0.9), S(-174, 402, 42, 45, 1.0), S(-173, 421, 39, 42, 1.0), S(-173, 433, 26, 30, 0.95)], M["fur"])

TUSK = ((47, -144, 274, 31), (47, -145, 300, 35), (52, -148, 325, 39), (63, -155, 347, 41), (80, -168, 361, 42), (99, -184, 365, 45), (120, -204, 358, 48), (134, -220, 336, 46), (137, -224, 309, 41), (130, -217, 283, 33), (115, -201, 264, 21), (95, -181, 252, 1.5))
def _tusks():
    q = P["Head"]; g = M["gold"]
    def side(s, f):
        pts = [f(*a[:3]) for a in TUSK]; F = bp.resample(pts, 66); T = transport(F, V((s, 0.2, 0))); w = lambda i: (lambda t, k: TUSK[k][3] + (TUSK[min(k + 1, 11)][3] - TUSK[k][3]) * (t - k))(i / 6, min(int(i / 6), 10)); n = 10
        idx = [min(range(67), key=lambda i: (F[i] - p).length) for p in pts]; W = [0.0] * 67
        for a, b, x, y in zip(idx, idx[1:], TUSK, TUSK[1:]):
            for i in range(a, b + 1): W[i] = x[3] + (y[3] - x[3]) * (i - a) / max(b - a, 1)
        c = (("fur",) * 3, ("fur", "pale", "fur"), ("ice1", "pale", "ice2"), ("ice1", "ice2", "ice1"), ("fur",) * 3, ("ice1", "ice2", "ice3"), ("ice2", "ice3", "cry"), ("cry", "cry2", "cry3"), ("cry", "cry2", "cry3"), ("cry", "cry2", "cry3"), ("cry2", "cry", "cry2"))
        for k in range(11):
            a, b = idx[k], idx[k + 1]; mid = (a + b) // 2; u = (F[b] - F[a]).normalized() * 0.004; tube(q, [F[a] + u, F[mid], F[b] - u], [W[a], W[mid] * 1.02, W[b]], n, lambda j, k=k: M[c[k][j % 3]], fr=[T[a], T[mid], T[b]])
        t = lambda i: (F[i + 1] - F[i - 1]).normalized()
        for i in (idx[3] + 3, idx[5] - 1): tube(q, [F[i] - t(i) * 0.055, F[i] + t(i) * 0.055], [W[i], W[i]], n, g, 1.17, fr=[T[i]] * 2)
        i = (idx[3] + 3 + idx[5] - 1) // 2
        for nn in (V((-s * 0.72, -0.69, 0.1)), V((s * 0.9, 0.2, 0.35))):                                     # diamonds on the front (inner) and on the outer side
            u = t(i); nn = (nn - u * nn.dot(u)).normalized(); v = u.cross(nn); c0 = F[i] + nn * (W[i] / 200 * 0.93); o = [(0, 0.125), (0.065, 0), (0, -0.125), (-0.065, 0)]
            bp.loft(q, [[c0 + u * a + v * b for a, b in o], [c0 + nn * 0.065 + u * a * 0.06 + v * b * 0.06 for a, b in o]], lambda j: CRY()[j])
    mir(side)

def _tail():
    pts = [p3(0, *a) for a in ((186, 250), (199, 262), (211, 279), (219, 300), (223, 323), (223, 345), (223, 360))]; F = bp.polyline(bp.resample(pts, 60)); g = M["gold"]; W = lambda t: 27 - 3 * t
    for i, t in enumerate((0.0, 0.42, 0.72)): c = F(t); part(f"Tail{i + 1}", (0, c.y * 100 + 55, G - c.z * 100), f"Tail{i}" if i else "Body")
    for k, (a, b, m) in enumerate(((0.0, 0.14, "main"), (0.14, 0.28, "fur"), (0.28, 0.42, "main"), (0.42, 0.56, "main"), (0.56, 0.72, "fur"), (0.72, 0.86, "fur"), (0.86, 1.0, "main"))):
        q = P[f"Tail{1 if b <= 0.42 else 2 if b <= 0.72 else 3}"]; tube(q, [F(a + 0.005), F((a + b) / 2), F(b - 0.005)], [W(a), W(a) * 1.04, W(b)], 8, M[m], fr=[V((1, 0, 0))] * 3)
    for t, k in ((0.3, 1), (0.6, 2), (0.88, 3)): u = (F(min(1, t + 0.03)) - F(t - 0.03)).normalized(); tube(P[f"Tail{k}"], [F(t) - u * 0.065, F(t) + u * 0.065], [W(t)] * 2, 10, g, 1.32, fr=[V((1, 0, 0))] * 2)
    for s in (1, -1): a, b = F(0.4), F(0.52); bp.bar(D["Tail2"], a + V((s * 0.125, 0, 0)), b + V((s * 0.125, 0, 0)), V((s, 0, 0)), 0.035, 0.03, M["glow"])
    a, b = F(0.42), F(0.52); n = V((0, 1, 0.3)); bp.bar(D["Tail2"], a + n * 0.13, b + n * 0.125, n, 0.035, 0.03, M["glow"])
    q = P["Tail3"]; gem(q, (0, 223, 356), (0, 223, 433), 24, waist=0.42)
    for i in range(6): t = math.pi * (i + 0.5) / 3; x, y = math.cos(t), math.sin(t); gem(q, (x * 11, 223 + y * 11, 384), (x * 23, 223 + y * 23, 355), 7.5)

# ---------------------------------------------------------------- ears
def _ears():
    def side(s, f):
        q, d = part(f"Ear{'L' if s > 0 else 'R'}", (s * 70, -108, 205), "Head"); n = V((s * 1.35, -1, 0)).normalized(); E = lambda x, z, e=0.0: f(x, 6 + 1.35 * (x - 157), z) + n * (e + max(0.0, z - 203) * 0.0032)
        T = [(66, 203), (85, 179), (110, 175), (136, 199)]; L = [(71, 215), (92, 197), (106, 192), (124, 205)]
        for i in range(3): bp.hexa(q, [E(*T[i], -0.16), E(*T[i + 1], -0.16), E(*L[i + 1], -0.12), E(*L[i], -0.12)], [E(*T[i], 0.1), E(*T[i + 1], 0.1), E(*L[i + 1], 0.15), E(*L[i], 0.15)], M["main"])
        fur, fur2, v, v2 = M["fur"], M["fur2"], M["violet"], M["violet2"]
        for i, (a, b, w, m) in enumerate((((103, 192), (151, 233), 30, fur), ((99, 197), (143, 254), 32, fur2), ((94, 203), (127, 274), 32, fur), ((88, 209), (109, 290), 32, fur2), ((79, 215), (90, 292), 31, fur))): blade(q, E(*a, 0.06 - i * 0.065), E(*b, 0.06 - i * 0.065), n, w, 8, m, 0.8, 0.7, 0.1)      # long outer blades, each one step lower than its neighbour
        for i, (a, b, w, m) in enumerate((((103, 195), (130, 220), 24, v), ((95, 202), (119, 241), 26, v2), ((85, 208), (102, 255), 26, v), ((75, 211), (84, 257), 24, v2))): blade(q, E(*a, 0.15 - i * 0.06), E(*b, 0.15 - i * 0.06), n, w, 8, m, 0.85, 0.66, 0.08)                             # violet rows
        for i, (a, b, w, m) in enumerate((((105, 190), (119, 205), 22, v), ((96, 194), (107, 220), 23, v), ((84, 200), (93, 230), 23, v))): blade(q, E(*a, 0.26 - i * 0.05), E(*b, 0.26 - i * 0.05), n, w, 8, m, 0.85, 0.66, 0.08)
    mir(side)

STEPS = [("materials", _materials), ("body", _body), ("coat", _coat), ("saddle + banners", _saddle), ("legs", _legs), ("head", _head), ("trunk", _trunk), ("tusks", _tusks), ("ears", _ears), ("tail", _tail)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["mid"], M["dark"]), M["edge"], 0.01)
        if len(D[k].bm.faces): D[k].finish()
    PL.update(plates.frost_shrine(NAME, 2.1))
    return P

FRAMES, HIT, REAR = 180, 104, 19
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes with planted feet, ears, trunk and tail swing; it crouches, rears up on the hind legs, trumpets a cloud of snow and stamps at HIT - the shrine answers."""
    import bpy
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; b = P["Body"].obj; none = [(1, 0), (2, 0)]
    rot = lambda k, ax, keys, idle, rest=0.0: bk.drive_keys(P[k].obj, "rotation_euler", ax, r(rest), [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L))
    # rearing = rotation round the hind hips: the body pivot moves along, the hind legs turn back by the same angle -> their feet do not slide
    A, hip = -r(REAR), P["LegBL"].pivot - P["Body"].pivot; hy, hz = hip.y, hip.z; dy, dz = hy - (hy * math.cos(A) - hz * math.sin(A)), hz - (hy * math.sin(A) + hz * math.cos(A)); up = lambda v: [(H - 42, 0), (H - 17, v), (H - 9, v), (H, 0)]
    rot("Body", 0, up(-REAR), (0, 1, 0)); bk.drive_keys(b, "location", 1, b.location[1], up(dy), c)
    bk.drive_keys(b, "location", 2, b.location[2], [(H - 58, 0), (H - 42, -0.05), (H - 17, dz), (H - 9, dz), (H, 0), (H + 6, -0.07), (H + 26, 0)], c, idle=(0.018, 2, 0, L)); bk.drive_keys(b, "location", 0, 0.0, none, c, idle=(0.02, 1, 0.5, L))
    for k in ("LegFL", "LegFR", "LegBL", "LegBR"):
        o = P[k].obj; bk.drive_keys(o, "location", 2, o.location[2], [(H - 58, 0), (H - 42, 0.05), (H - 17, 0), (H, 0), (H + 6, 0.07), (H + 26, 0)], c, idle=(-0.018, 2, 0, L)); bk.drive_keys(o, "location", 0, o.location[0], none, c, idle=(-0.02, 1, 0.5, L))
        if k[3] == "B": rot(k, 0, up(REAR), (0, 1, 0))
    rot("LegFL", 0, [(H - 40, 0), (H - 19, -12), (H - 9, 6), (H, 0)], (0, 1, 0)); rot("LegFR", 0, [(H - 40, 0), (H - 21, 14), (H - 9, -5), (H, 0)], (0, 1, 0))
    rot("Head", 0, [(H - 58, 0), (H - 42, 4), (H - 17, -9), (H - 9, -9), (H + 2, 6), (H + 14, -2), (H + 34, 0)], (1.3, 2, 1.0)); rot("Head", 2, none, (3.5, 1, 1.2)); rot("Head", 1, none, (1.2, 1, 2.4))
    for i, (u, d, w, t) in enumerate(((-20, -2, 1.5, 1.5), (-29, -5, 2.6, 2.6), (-30, -7, 3.6, 3.6), (-27, -7, 4.0, 4.0))):      # trunk: up (trumpet), down (stamp), idle forward / sideways
        e = 2.5 * i; rot(f"Trunk{i + 1}", 0, [(H - 50 + e, 0), (H - 40 + e, -d * 0.5), (H - 20 + e, u), (H - 9 + e, u), (H + 3 + e, d), (H + 16 + e, -d * 0.5), (H + 38 + e, 0)], (w, 2, 1.0 - 0.8 * i)); rot(f"Trunk{i + 1}", 1, none, (t, 1, 0.8 - 0.8 * i))
    for k, s in (("L", 1), ("R", -1)):
        rot(f"Ear{k}", 2, [(H - 44, 0), (H - 19, -14 * s), (H - 9, -14 * s), (H + 3, -3 * s), (H + 12, -13 * s), (H + 36, 0)], (-4.0 * s, 3, 0.3 if s > 0 else 0.7), -4.5 * s)
        rot(f"Banner{k}", 1, [(H - 4, 0), (H + 5, -11 * s), (H + 15, -2 * s), (H + 24, -5 * s), (H + 42, 0)], (-1.5 * s, 2, 0.6), -1.8 * s)
    for i, v in enumerate((4.0, 5.5, 7.0)): e = 3 * i; rot(f"Tail{i + 1}", 1, none, (v, 2, 0.5 - 0.8 * i)); rot(f"Tail{i + 1}", 0, [(H - 40 + e, 0), (H - 16 + e, 7), (H - 8 + e, 7), (H + 4 + e, -2), (H + 14 + e, 5), (H + 40 + e, 0)], (1.2, 2, 0.4))
    plates.glow_keys(M["eye"], [(H - 44, 0), (H - 16, 0.9), (H + 8, 1.0), (H + 44, 0)], c, 0.15, idle=(0.12, 2, 0, L)); plates.glow_keys(M["glow"], [(H - 4, 0), (H + 3, 1.5), (H + 16, 0.9), (H + 48, 0)], c, 0.18, idle=(0.2, 3, 0.6, L)); plates.glow_keys(M["flake"], [(H - 40, 0), (H - 14, 0.8), (H + 4, 1.1), (H + 44, 0)], c, 0.12, idle=(0.15, 2, 0, L))
    for k, v in (("cry2", 0.35), ("cry", 0.35), ("cry3", 0.3)): plates.glow_keys(M[k], [(H - 4, 0), (H + 4, v), (H + 18, v * 0.6), (H + 46, 0)], c, 0.12, idle=(0.05, 3, -1.5, L))
    # snow blown out of the raised trunk
    sc = bpy.context.scene; sc.frame_set(H - 12); bpy.context.view_layer.update(); m = P["Trunk4"].obj.matrix_world; tip = m @ (p3(0, -173, 425) - P["Trunk4"].pivot); d = (tip - m @ (p3(0, -174, 395) - P["Trunk4"].pivot)).normalized(); sc.frame_set(1)
    plates.snow_puff(NAME, "Breath", [(tip, d)], H - 20, c, PL["snow"], n=34, spread=0.45, reach=1.35, seed=3, stagger=14)
    feet = [(p3(s * 72, -60, 470), V((s * 0.3, -0.8, 0.45))) for s in (1, -1)]
    return plates.animate_frost_shrine(PL, c, L, H, feet)

def stage_clip(res=1080):
    """Square clip with room for the raised trunk."""
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=32.0, elevation=9.0, lens=85, res=res, margin=0.77)

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=22.0, elevation=8.0, lens=85, res=1080, margin=0.76)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.86))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"):
        stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "mammut.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
