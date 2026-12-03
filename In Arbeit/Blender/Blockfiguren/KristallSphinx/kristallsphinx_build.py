"""Kristall-Sphinx - winged Egyptian temple cat, built with the blocky-figure skills (/blockfigur) from Konzept/kristallsphinx_konzept.webp (views) and
Konzept/kristallsphinx_details.webp (8 close-ups). Everything is measured in sheet pixels.

Headless: blender -b --factory-startup --python kristallsphinx_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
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

NAME = "KristallSphinx"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# creature, stands on an octagonal temple base. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = column of the FRONT view - 200, y = column of the SIDE view - 600, z = row (493 = floor)
# PARTS LIST: head: skull, muzzle (2 blocks), dusty-rose nose, 2 almond eyes (rim, violet, white), gold brow band, brow diamond + gem, crown crystal, 2 gold prongs,
#   2 gold crown stripes, 2 ears (dusty rose inside, gold clasp), 3 whiskers per side, 2 upper fangs, 4 small upper teeth, 2 lower fangs, 5 small lower teeth, tongue, beard of 3 blocks;
#   headdress: dome of 6 tiers (blue / gold), 2 side lobes of 4 blocks, 2 lappets of 5 blocks; 2 earrings (gold pyramid, spike, 4 beads, hanging gem)
#   chest: gem in a diamond frame, per side 5 upper + 7 lower gold feathers, 3 chevrons, gold neck band, purple cloth
#   body: courses of plates; shoulder gem, flank border (purple field), hip shield + gem
#   4 legs: plates, guard (diamond frame + gem, stem, 3 gold feathers per side), 2 purple plates, ankle band, paw with 4 toes + 4 gold claws
#   2 wings: 9 gold arm blocks, dark plates, stepped gold band, 1 gold + 9 purple long feathers, 6 short ones at the root
#   tail: 14 segments, 4 gold rings, spiral of 7 gold claw blocks, floating gem.   14 gems in total.
PLAN = {"category": "creature", "preset": "abyss"}
COL = dict(main="#664F50", up="#7B6061", shade="#564244", dark="#362729", edge="#836A68", rose="#B65C53", rose2="#7E3A38", nose="#B5647A", snout="#77595A",
           gold="#F0A92E", gold2="#E0962A", goldup="#FFC04A", goldedge="#FFE08E", blue="#1F3F7A", blue2="#1A3468", blueedge="#4A6FB4",
           pur="#6A2598", pur2="#521A78", purup="#8A35B8", puredge="#B468DA", ivory="#FFF8E8", ivory2="#EADBC0")
LIGHT = 2.2
TOP = 0.72
M, P, D, C, G, U, PL = {}, {}, {}, {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, y / 100, (493 - z) / 100 + TOP))

def part(key, pivot, parent=None):
    """One joint = blocks P (brown) + gold G + cloth / feathers U (each family has its own edge colour) + decals D (no outline) + crystals C."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent)); mk = lambda n, **k: bp.FPart(f"{NAME}_{key}_{n}", p3(*pivot), q, **k)
    D[key] = mk("Print", outline=False, bevel=False); C[key] = mk("Crystal"); G[key] = mk("Gold"); U[key] = mk("Cloth"); return q, G[key], U[key], C[key], D[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.46 if "gold" in k else 0.55) for k in COL}, ink=bk.stud_mat(f"{NAME}_Core", h("#0C0708"), studs=False, rough=0.9))
    for k in ("ink", "main", "up", "dark", "shade", "snout", "pur", "pur2", "purup", "blue", "blue2"): bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.0 if k == "ink" else 0.12
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); s = bk._principled(m).inputs; s['Base Color'].default_value = (*[x * base for x in c], 1); s['Roughness'].default_value = 0.35; s["Specular IOR Level"].default_value = 0.2
    for k, hx, e in (("white", "#F8DCFF", 0.8), ("pale", "#EE9CFF", 0.65), ("rim", "#D850FF", 0.6), ("mag", "#C428FF", 0.6), ("mid2", "#A81CF8", 0.6), ("mid", "#8A12EC", 0.55), ("deep2", "#640AD0", 0.5), ("deep", "#4A06A6", 0.5),
                     ("fine", "#FBD8FF", 0.7), ("eye", "#7E10FF", 0.95), ("core", "#FBEAFF", 1.5)): glow(k, hx, e)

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
def feather(q, root, tip, w, n, th, mats, shape=((0.0, 0.62), (0.4, 1.0), (0.74, 0.92)), hook=0.3, side=1):
    """Flat faceted blade with a raised ridge on both faces: upper edge straight, lower edge runs up to the point (hook = where the point sits)."""
    b, t = p3(*root), p3(*tip); u = (t - b).normalized(); n = V(n); n = (n - u * n.dot(u)).normalized(); v = n.cross(u) * side; h = th / 100; R = []
    for x, k in shape: c = b + (t - b) * x; R.append([c + v * (w / 200 * k), c + n * h * (0.6 + 0.4 * k), c - v * (w / 200 * k), c - n * h * (0.6 + 0.4 * k)])
    e = t + v * (w / 200 * hook); R.append([e + v * 0.006, e + n * 0.006, e - v * 0.006, e - n * 0.006]); bp.shell(q, R, {k: M[k] for k in mats}, lambda i, j: mats[0] if j in (0, 3) else mats[1], (mats[1], mats[0]))
def limb(q, rings, n=8, phase=22.5, seed=1, inner=None, jit=0.02, flare=0.05, top=True, tones=("main", "up", "main", "shade")):
    """Leg / neck / thigh made of courses of plates: rings = (x, y, z, rx, ry)."""
    rnd = random.Random(seed); R = [(p3(x, y, z), V((1, 0, 0)), V((0, 1, 0)), rx / 100, ry / 100) for x, y, z, rx, ry in rings]
    bp.barrel(q, R, n, lambda i, a: M["dark"] if inner and inner(a) else M[rnd.choice(tones)], M["ink"], phase=phase, flare=flare, gap=0.016, thick=0.22, seed=seed, jitter=jit)
    if top:                                                  # closed, stepped top (seen from above)
        c, au, av, ru, rv = R[0]; q8 = lambda k, h: [c + au * (ru * k * math.cos(t)) + av * (rv * k * math.sin(t)) + V((0, 0, h)) for t in [math.radians(phase) + 2 * math.pi * i / n for i in range(n)]]
        bp.loft(q, [q8(0.98, -0.02), q8(0.96, 0.03), q8(0.62, 0.09)], M["main"])
def collar(g, c, rx, ry, h, slant, mat="gold", n=8, t=3):
    """Closed band around a limb, tilted: slant = rows that the back is lower than the front."""
    x, y, z = c; P8 = lambda k, e, dz: [p3(x + (rx + e) * k * math.cos(a), y + (ry + e) * k * math.sin(a), z + dz + slant / 2 * math.sin(a)) for a in [math.pi / 8 + math.pi / 4 * i for i in range(8)]]
    bp.loft(g, [P8(1, -1, h / 2 + 0.5), P8(1, t, h / 2 - 1.5), P8(1, t, -h / 2 + 1.5), P8(1, -1, -h / 2 - 0.5)], lambda j: M["gold" if j % 2 else "goldup" if j in (4, 6) else "gold2"])

# ---------------------------------------------------------------- body: column, top row, bottom row, half width
BODY = ((-146, 268, 322, 30), (-126, 250, 344, 54), (-96, 240, 358, 64), (-62, 236, 364, 66), (-26, 240, 362, 62), (8, 254, 356, 55), (40, 272, 352, 51), (74, 284, 350, 52), (106, 293, 350, 48), (134, 304, 342, 34))
def surf(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: t = max(0.0, (y - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return BODY[-1][1:]
def flank(y, z):
    """x of the body side at (y, z)."""
    t, b, w = surf(y); k = (z - (t + b) / 2) / ((b - t) / 2); return w * math.sqrt(max(0.05, 1 - k * k))
def _body():
    b, g, u, c, d = part("Body", (0, 0, 310)); rnd = random.Random(5)
    R = [(p3(0, y, (t + o) / 2), V((1, 0, 0)), V((0, 0, 1)), w / 100, (o - t) / 200) for y, t, o, w in BODY]
    bp.barrel(b, R, 12, lambda i, a: M["dark" if -125 < a < -55 else rnd.choice(("up", "main", "up")) if a > 35 and a < 145 else rnd.choice(("main", "main", "shade"))], M["ink"], phase=15, flare=0.03, gap=0.018, thick=0.16, seed=3, jitter=0.022, cap=M["main"])
    x0 = [p3(x, -146, z) for x, z in ((26, 285), (14, 270), (-14, 270), (-26, 285), (-26, 310), (-12, 322), (12, 322), (26, 310))]; bp.loft(b, [x0, [p + V((0, -0.08, 0)) + (p3(0, -146, 296) - p) * 0.25 for p in x0]], M["main"])
    # neck: 4 courses
    limb(b, ((0, -82, 252, 54, 50), (0, -76, 232, 51, 49), (0, -68, 210, 48, 44), (0, -62, 190, 43, 40), (0, -60, 176, 38, 36)), n=12, phase=15, seed=8, flare=0.06)
    # spine plates
    for y0, y1 in ((-16, 12), (16, 42), (46, 74), (78, 104)): blk(b, (0, y0, surf(y0)[0] + 4), (0, y1, surf(y1)[0] + 4), (0, 0, 1), 34, 14, "up")
    # gold neck band: from the chest over the shoulders round the neck
    L = [(22, -152, 268), (46, -132, 260), (62, -100, 248), (66, -64, 238), (50, -34, 232), (18, -20, 230)]; N = [(0.25, -1, 0.35), (0.6, -0.8, 0.5), (0.9, -0.3, 0.6), (0.85, 0.2, 0.65), (0.6, 0.6, 0.6), (0.1, 0.8, 0.6)]
    for s in (1, -1): ribbon(g, [mir(s, p) for p in L], [mir(s, n) for n in N], 15, 10, ["gold", "gold2", "gold", "goldup", "gold"])
    blk(g, (-17, -21, 231), (17, -21, 231), (0, 0.8, 0.6), 15, 10, "gold")
    # chest jewel
    n = (0, -1, -0.12); up = (0, 0.02, 1); cc = (0, -160, 292); frame(g, cc, n, up, 28, 37, 39, 9.5, 14); dia(c, (0, -161, 290), n, up, 18.5, 27, 27, 17)
    plate(b, [(0, -153, 262), (20, -152, 292), (0, -152, 322), (-20, -152, 292)], n, 8, "dark")
    for i, (tip, w, h) in enumerate(((334, 21, 26), (345, 22, 26), (355, 20, 26))):                                  # 3 chevrons, the lowest one lies deepest
        y = -157 + 3.5 * i; m = ("goldup", "gold", "gold2")[i]
        for s in (1, -1): hx(g, [(0, y + 12, tip - 17), (s * w, y + 16, tip - 17 - h), (s * w, y + 16, tip - h + 5), (0, y + 12, tip)], [(0, y, tip - 17), (s * w, y + 5, tip - 17 - h), (s * w, y + 5, tip - h + 5), (0, y, tip)], m if s < 0 else ("gold", "gold2", "gold2")[i])
    # gold feathers that wrap round the chest: y of the chest at |x|
    cy = lambda x: -155 + 0.0085 * x * x
    for s in (1, -1):
        F = lambda x, z, o=0.0: (s * x, cy(x) - o, z); nn = lambda x: (s * min(0.9, 0.017 * x), -1, 0.05)
        LOW = (((30, 294), (37, 316)), ((36, 294), (49, 314)), ((42, 291), (61, 310)), ((48, 287), (71, 303)), ((53, 281), (79, 293)), ((57, 274), (84, 280)), ((59, 266), (85, 264)))
        HIGH = (((26, 288), (52, 290)), ((27, 284), (61, 281)), ((29, 280), (68, 271)), ((32, 275), (74, 259)), ((36, 270), (80, 244)))
        for i, (a, t) in enumerate(LOW): feather(g, F(*a, 3 - 0.2 * i), F(*t, 3), 15.5, nn((a[0] + t[0]) / 2), 4, ("goldup" if i % 2 else "gold", "gold2"), hook=0.5, side=s, shape=((0, 0.5), (0.4, 0.85), (0.78, 1.0)))
        for i, (a, t) in enumerate(HIGH): feather(g, F(*a, 9), F(*t, 7), 14, nn((a[0] + t[0]) / 2), 4.5, ("goldup", "gold"), hook=0.5, side=s, shape=((0, 0.5), (0.4, 0.9), (0.75, 0.95)))
        plate(u, [F(24, 258, -1), F(48, 250, -1), F(62, 258, -1), F(36, 282, -1)], nn(40), 8, "pur")                                  # cloth behind the jewel
        # shoulder gem
        sn = (s * 1, -0.18, 0.12); frame(g, (s * 82, -70, 291), sn, (0, 0, 1), 16, 26, 27, 4, 9); dia(c, (s * 82, -70, 291), sn, (0, 0, 1), 12.5, 21, 21, 10)
        # flank: gold border and purple field
        B = ((-66, 251), (-52, 260), (-36, 280), (-30, 300), (-16, 319), (9, 325), (15, 296), (19, 278)); bx = lambda y, z, o: (s * (max(flank(y, z), flank(y, z + 12)) + o), y, z); ribbon(g, [bx(y, z, 6) for y, z in B], [(s, 0, 0.18 if z < 300 else -0.15) for y, z in B], 13, 12, ["gold", "goldup", "gold", "gold2", "gold", "gold2", "gold"])
        plate(u, [bx(-50, 256, 2), bx(-24, 250, 2), bx(-10, 268, 2), bx(-27, 298, 2), bx(-36, 282, 2)], (s, 0, 0.2), 8, "pur")
        for y, z, w in ((26, 301, 8), (38, 297, 5)): blk(g, bx(y, z, 3), bx(y + w, z - 2, 3), (s, 0, 0), 6, 6, "gold2")                      # broken gold chips

# ---------------------------------------------------------------- head
yf = lambda x: -160 + 1.12 * abs(x)
def _head():
    h, g, u, c, d = part("Head", (0, -70, 190), "Body")
    bp.loft(h, [[p3(x * a, y, z0 + (z - 160) * k) for x, z in ((1, 150), (0.75, 128), (-0.75, 128), (-1, 150), (-0.95, 180), (-0.6, 200), (0.6, 200), (0.95, 180))] for y, a, k, z0 in ((-58, 44, 1, 160), (-104, 43, 1, 160), (-124, 34, 0.8, 160), (-146, 15, 0.45, 163))], M["dark"])
    hx(h, [(-13, -120, 150), (13, -120, 150), (13, -120, 172), (-13, -120, 172)], [(-10, -184, 166), (10, -184, 166), (12, -180, 178), (-12, -180, 178)], "snout")                         # bridge of the nose
    hx(h, [(-9, -150, 153), (9, -150, 153), (13, -150, 162), (-13, -150, 162)], [(-8, -179, 164.5), (8, -179, 164.5), (11, -178, 170), (-11, -178, 170)], "up")
    hx(d, [(-9, -176, 166), (9, -176, 166), (5, -176, 178), (-5, -176, 178)], [(-7, -187.5, 167.5), (7, -187.5, 167.5), (2, -188, 174), (-2, -188, 174)], "nose"); hx(d, [(-1.3, -184, 174), (1.3, -184, 174), (1, -184, 185), (-1, -184, 185)], [(-1, -187.8, 174), (1, -187.8, 174), (0.8, -187, 184), (-0.8, -187, 184)], "ink")
    hx(d, [(-17, -100, 178), (17, -100, 178), (17, -100, 212), (-17, -100, 212)], [(-15, -150, 181), (15, -150, 181), (15, -138, 208), (-15, -138, 208)], "ink")                             # throat
    for s in (1, -1):
        m = lambda *p: [mir(s, x) for x in p]
        hx(h, m((0.6, -146, 161), (18, -144, 163), (18, -144, 186), (0.6, -146, 186)), m((0.6, -185, 171), (12, -183, 169.5), (14.5, -180, 183), (0.6, -185, 185)), "main")                       # muzzle
        hx(h, m((12, -146, 161), (27, -128, 161), (28, -126, 187), (14, -140, 187)), m((12.5, -181, 170), (20, -170, 168), (20.5, -168, 183), (14.5, -179, 184.5)), "up")
        for x, z in ((7, 176), (11, 180), (5, 181)): hx(d, m((x - 0.8, -183, z - 0.8), (x + 0.8, -183, z - 0.8), (x + 0.8, -183, z + 0.8), (x - 0.8, -183, z + 0.8)), m((x - 0.8, -185.6 + x * 0.1, z - 0.8), (x + 0.8, -185.6 + x * 0.1, z - 0.8), (x + 0.8, -185.6 + x * 0.1, z + 0.8), (x - 0.8, -185.6 + x * 0.1, z + 0.8)), "ink")
        f = lambda x, z, o=0.0: (s * x, yf(x) - o, z)
        pl = lambda q, pts, t, mat: hx(q, [(s * p[0] * 0.92, yf(p[0]) + t, p[1]) for p in pts], [f(p[0], p[1], p[2] if len(p) > 2 else 0) for p in pts], mat)
        pl(h, ((10, 158, 3), (33, 158, 2), (36, 172, 2), (20, 172, 5)), 16, "up"); pl(h, ((20, 170, 3), (41, 166, 1), (39, 184, 1), (21, 186, 2)), 18, "main")                                     # cheek
        pl(h, ((32, 140, 0), (43, 136, 0), (43, 168, 0), (31, 160, 1)), 18, "main"); pl(h, ((9, 152, 1), (36, 137, 0), (36, 152, 0), (11, 162, 1)), 14, "dark")                                       # temple, eye socket
        hx(h, m((20, -143, 181), (41, -113, 176), (36, -98, 202), (20, -124, 207)), m((14, -132, 181), (30, -100, 176), (28, -90, 202), (14, -108, 207)), "main")                                     # cheek, corner of the mouth
        hx(h, m((38, -118, 136), (40, -70, 130), (40, -70, 186), (38, -110, 186)), m((45, -112, 140), (46, -76, 134), (45, -76, 182), (43, -104, 180)), "main")                                        # side of the head
        # eye
        E = ((11, 160.5), (18, 162), (27.5, 157), (35, 145), (24, 147), (16, 152)); o = (22.5, 154)
        for mat, k, e, t in (("ink", 1.34, 2.2, 4), ("eye", 1.14, 3.4, 4), ("core", 0.74, 4.3, 3)): Q = [(o[0] + (x - o[0]) * k, o[1] + (z - o[1]) * k) for x, z in E]; bp.loft(d, [[p3(s * a, yf(a) + t, b) for a, b in Q], [p3(*f(a, b, e)) for a, b in Q]], M[mat])
        # gold brow band, two blocks
        by = lambda x: -171 + 1.4 * x
        for x0, x1, z0, z1, mt in ((1, 22, 137, 129, "gold"), (22.6, 42, 129, 120.5, "goldup")): hx(g, m((x0, by(x0) + 13, z0 + 1), (x1, by(x1) + 13, z1 + 1), (x1, by(x1) + 13, z1 + 15), (x0, by(x0) + 13, z0 + 18)), m((x0, by(x0), z0 + 2), (x1, by(x1), z1 + 1), (x1, by(x1), z1 + 15), (x0, by(x0) - 1, z0 + 19 if x0 < 5 else z0 + 16)), mt)
        hx(g, m((40, -117, 122), (43, -112, 120.5), (43, -112, 136), (40, -117, 137)), m((44, -86, 124), (46, -86, 123), (46, -86, 137), (44, -86, 138)), "gold2")
        # whiskers
        for a, b in (((19, 171), (43, 164)), ((19, 174.5), (45, 175)), ((20, 178), (41, 186))): bp.bar(g, p3(*f(*a, 6.5)), p3(*f(*b, 4)), (s * 0.7, -0.7, 0), 0.013, 0.014, M["gold"])
        # fangs, teeth
        bp.claw(h, [p3(s * 12.5, -171, 181), p3(s * 13.5, -174, 189), p3(s * 11.5, -172, 199)], 0.075, 0.07, (0, -1, 0), M, (("ivory",) * 3,) * 3 + (("ivory2",) * 3,) * 3, prof=(1, 0.7, 0.02))
        for x, l in ((2.6, 5.5), (7.2, 6.5)): hx(h, m((x - 2, -184 + x * 0.3, 182), (x + 2, -184 + x * 0.3, 182), (x + 2, -179 + x * 0.3, 182), (x - 2, -179 + x * 0.3, 182)), m((x - 0.3, -182 + x * 0.3, 184 + l), (x + 0.3, -182 + x * 0.3, 184 + l), (x + 0.3, -181.5 + x * 0.3, 184 + l), (x - 0.3, -181.5 + x * 0.3, 184 + l)), "ivory")
    # lower jaw with tongue, teeth, beard
    j, g2, _, _, d2 = part("Jaw", (0, -112, 192), "Head"); from mathutils import Matrix; pv = p3(0, -112, 192)
    for q in (j, g2, d2): q.frame = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(6), 4, 'X') @ Matrix.Translation(-pv)                     # wide open
    hx(j, [(-21, -104, 198), (21, -104, 198), (18, -104, 211), (-18, -104, 211)], [(-13, -160, 209), (13, -160, 209), (11, -157, 219), (-11, -157, 219)], "main"); hx(d2, [(-14, -104, 194), (14, -104, 194), (14, -104, 199), (-14, -104, 199)], [(-10, -156, 206), (10, -156, 206), (10, -156, 210), (-10, -156, 210)], "ink")
    hx(j, [(-13, -160, 207), (13, -160, 207), (10, -158, 219), (-10, -158, 219)], [(-11, -165, 208), (11, -165, 208), (8, -163, 217), (-8, -163, 217)], "up")
    for s in (1, -1):
        m = lambda *p: [mir(s, x) for x in p]
        hx(j, m((15, -104, 186), (25, -102, 184), (22, -104, 210), (15, -104, 210)), m((10.5, -160, 204), (14.5, -160, 203.5), (13, -160, 213), (10, -160, 213)), "main")
        hx(d2, m((0.4, -108, 190), (9, -108, 191), (9, -108, 200), (0.4, -108, 200)), m((0.4, -148, 202), (7, -147, 200.5), (7, -147, 206), (0.4, -148, 206)), "rose")
        hx(d2, m((0.4, -148, 202), (7, -147, 200.5), (7, -147, 206), (0.4, -148, 206)), m((0.4, -155, 206.5), (4.5, -153, 205.5), (4.5, -153, 208), (0.4, -155, 208)), "rose")
        bp.claw(j, [p3(s * 10.5, -158, 208), p3(s * 11.5, -160, 201), p3(s * 10.5, -158, 193)], 0.07, 0.066, (0, -1, 0), M, (("ivory",) * 3,) * 3 + (("ivory2",) * 3,) * 3, prof=(1, 0.7, 0.02))
        for x in (0, 3.6, 7.0):
            if x or s > 0: hx(j, m((x - 1.5, -163, 209), (x + 1.5, -163, 209), (x + 1.5, -159, 209), (x - 1.5, -159, 209)), m((x - 0.3, -161.5, 203.5), (x + 0.3, -161.5, 203.5), (x + 0.3, -161, 203.5), (x - 0.3, -161, 203.5)), "ivory")
    for z0, z1, a, b, y, mt in ((214, 223, 8, 9.2, -163, "goldup"), (223.4, 231, 9, 10.2, -162, "gold"), (231.4, 243, 10.4, 12, -161, "goldup")):
        hx(g2, [(-a, y + 11, z0), (a, y + 11, z0), (a, y, z0), (-a, y, z0)], [(-b, y + 13, z1), (b, y + 13, z1), (b, y + 2, z1), (-b, y + 2, z1)], mt)
    hx(g2, [(-12, -148, 243), (12, -148, 243), (12, -159, 243), (-12, -159, 243)], [(-0.6, -148, 249), (0.6, -148, 249), (0.6, -158, 249), (-0.6, -158, 249)], "gold2")
    # brow diamond, crown
    n = (0, -1, 0.3); up = (0, 0.3, 1); frame(g, (0, -163, 126), n, up, 14.5, 30, 30, 5.6, 11); dia(c, (0, -164, 127), n, up, 8.8, 16, 17, 7.5)
    CR = (("deep2", "deep", "deep", "mid", "mag", "rim"), ("mid2", "deep2", "mid", "mid2", "rim", "white"))
    bp.cut(c, p3(0, -142, 124), p3(0, -122, 53), 0.31, (0, -1, 0.2), M, CR, waist=0.42, foot=0.6, th=0.85)
    for s in (1, -1):
        bp.claw(g, [p3(s * 13, -150, 134), p3(s * 17, -146, 120), p3(s * 17, -139, 105)], 0.11, 0.1, (s, -1, 0), M, (("gold", "goldup", "goldup"),) * 3 + (("gold2",) * 3,) * 3, prof=(1, 0.95, 0.02))
        L = [(s * 18, -126, 111), (s * 20, -111, 102), (s * 20, -92, 97.5), (s * 19, -72, 96)]; ribbon(g, L, [(s * 0.3, -0.5, 1), (s * 0.3, -0.2, 1), (s * 0.3, 0, 1), (s * 0.3, 0.3, 1)], 11, 7, ["goldup", "gold", "gold"])
    # ears: own joints
    for s, e in ((1, "L"), (-1, "R")):
        q, g3, u3, _, d3 = part(f"Ear{e}", (s * 46, -88, 126), "Head"); I, O, K, B, T = [mir(s, p) for p in ((30, -108, 117), (69, -84, 139), (62, -62, 137), (36, -64, 110), (63, -84, 72))]; Bo = mir(s, (73, -78, 108))
        W = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)); cen = p3(*W(W(I, K, 0.5), T, 0.3))
        F = lambda co, mt: bp._face(q, bp._tf(q, [p3(*x) for x in co]), M[mt], bp._tf(q, [cen])[0])
        F((I, O, Bo, T), "main"); F((O, K, Bo), "shade"); F((K, T, Bo), "up"); F((K, B, T), "main"); F((B, I, T), "up"); F((I, O, K, B), "dark")
        nrm = (p3(*O) - p3(*I)).cross(p3(*T) - p3(*I)).normalized(); nrm = nrm if nrm.y < 0 else -nrm; c3 = V(W(W(I, O, 0.56), T, 0.36)); S = [V(x) for x in (I, O, Bo, T)]; sh = lambda k, o: [p3(*(c3 + (x - c3) * k)) + nrm * o for x in S]
        a, b = sh(0.8, -0.02), sh(0.8, 0.008); bp.hexa(d3, a, b, M["rose"]); a2, b2 = sh(0.74, 0.0), sh(0.74, 0.012); w = lambda L: [L[0], L[0] + (L[1] - L[0]) * 0.45, L[0] + (L[3] - L[0]) * 0.62 + (L[1] - L[0]) * 0.16, L[0] + (L[3] - L[0]) * 0.62]; bp.hexa(d3, w(a2), w(b2), M["rose2"])
        R = [p3(*x) + nrm * 0.03 for x in S]                                                                                       # raised rims
        for i, k in ((1, 2), (2, 3), (3, 0)): A, Z = R[i], R[k]; ca = lambda p: p + (p3(*c3) + nrm * 0.03 - p) * 0.14; bp.hexa(q, [A - nrm * 0.05, Z - nrm * 0.05, ca(Z) - nrm * 0.05, ca(A) - nrm * 0.05], [A, Z, ca(Z), ca(A)], M["up" if i == 3 else "main"])
        dia(g3, (s * 50, -110, 144), (s * 0.5, -1, 0), (0, 0, 1), 7.5, 10, 9, 7, True, (("goldup",) * 3, ("gold",) * 3, ("gold",) * 3, ("gold2",) * 3)); blk(g3, (s * 53, -106, 142), (s * 66, -98, 126), (s * 0.4, -1, 0), 8, 8, "gold", w1=3, t1=3)
        # earring: gold pyramid, spike, beads, hanging gem
        q, g4, _, c4, _ = part(f"Ring{e}", (s * 52, -106, 150), "Head"); GC = (("goldup",) * 3, ("gold", "goldup", "gold"), ("gold", "gold", "gold2"), ("gold2",) * 3)
        dia(g4, (s * 52, -106, 169), (s * 0.55, -1, 0), (0, 0, 1), 13, 18, 18, 13, True, GC); blk(g4, (s * 52, -107, 184), (s * 52, -107, 204), (s * 0.4, -1, 0), 8, 7, "gold", w1=2, t1=2)
        for i, z in enumerate((178, 185.5, 193, 201)): dia(g4, (s * (66 + 1.2 * i), -101, z), (s * 0.4, -1, 0), (0, 0, 1), 3.4, 4.4, 4.4, 3.4, True, GC)
        dia(c4, (s * 71, -101, 226), (s * 0.55, -1, 0), (0, 0, 1), 9.5, 20, 20, 8, True)

# ---------------------------------------------------------------- headdress
def _nemes():
    h, g, u = P["Head"], G["Head"], U["Head"]
    # tiers: (z back, y back, z side, half width) at the top edge and the flared bottom edge; front = forehead
    T = (("blue", (96, -70, 96, 20, -100, 99), (108, -50, 112, 40, -117, 125)), ("gold", (106, -54, 105, 38, -64, 105), (119, -31, 118, 54, -65, 118)), ("blue2", (117, -37, 115, 49, -63, 115), (140, -18, 135, 63, -64, 135)),
         ("gold", (137, -20, 133, 64, -60, 133), (154, -8, 147, 74, -61, 147)), ("blue2", (151, -13, 144, 69, -56, 144), (178, 1, 167, 79, -57, 167)), ("gold", (175, 0, 165, 80, -54, 165), (197, 9, 185, 86, -55, 185)))
    for i, (mt, a, b) in enumerate(T):
        def ring(r, k=1.0, dz=0.0):
            zb, yb, zs, w, yfr, zf = r; yc = -66.0 if i == 0 else -50.0; out = []
            for j in range(16):
                t = 2 * math.pi * (j + 0.5) / 16; x, c = math.sin(t), math.cos(t); f = max(c, 0.0); out.append(p3(w * k * x , yc + ((yb - yc) if c > 0 else (yc - yfr)) * c * k, zs + (zb - zs) * f ** 1.2 + (zf - zs) * max(-c, 0) + dz))
            return out
        q = g if mt == "gold" else u; tone = {"gold": ("gold", "goldup", "gold", "gold2"), "blue": ("blue", "blue", "blue2", "blue"), "blue2": ("blue", "blue2", "blue", "blue")}[mt]
        bp.loft(q, [ring(a, 0.8, 4), ring(a), ring(b), ring(b, 0.86, 0)], lambda j, tone=tone: M[tone[j % 4]], caps=False)
        bp.loft(h, [ring(a, 0.84, 6), ring(b, 0.88, -1)], M["ink"])
        if i == 0: bp.loft(u, [ring(a, 1.0, 1), ring(a, 0.5, -2.5)], M["blue"])
    # blue lining under the last tier
    for s in (1, -1):
        m = lambda *p: [mir(s, x) for x in p]
        # side lobes: 4 blocks, getting wider
        LB = ((60, 129, -84, -62), (66, 141.5, -88, -56), (76, 157, -91, -50), (87, 174, -94, -44), (72, 189, -92, -62))
        for i, (a, b) in enumerate(zip(LB, LB[1:])):
            q, mt = ((g, "gold"), (u, "blue"), (g, "gold"), (u, "blue2"))[i]; e = 1.5 if q is g else 0
            hx(q, m((38, a[2] - e, a[1]), (a[0] + e, a[2] - e + 4, a[1]), (a[0] + e, a[3] + e, a[1]), (38, a[3] + e, a[1])), m((38, b[2] - e, b[1] - 0.5), (b[0] + e, b[2] - e + 4, b[1] - 0.5), (b[0] + e, b[3] + e, b[1] - 0.5), (38, b[3] + e, b[1] - 0.5)), mt)
        # blue cloth between lobe and lappet
        hx(u, m((30, -116, 172), (52, -112, 172), (52, -84, 172), (30, -84, 172)), m((29, -122, 186), (60, -112, 186), (60, -92, 186), (29, -94, 186)), "blue")
        # lappets: 5 blocks
        q, g2, u2, _, _ = part(f"Lappet{'L' if s > 0 else 'R'}", (s * 44, -108, 184), "Head")
        LP = ((29, 61, -122, -94, 184), (28, 60.5, -128, -100, 201), (27, 57, -134, -108, 216.5), (25.5, 53.5, -140, -116, 231.5), (23.5, 50, -146, -125, 246.5), (21, 47, -153, -134, 263))
        for i, (a, b) in enumerate(zip(LP, LP[1:])):
            e = 1.6 if i % 2 == 0 else 0.0; y = lambda k, x: k[2] + (6 if x else 0)
            hx(g2 if i % 2 == 0 else u2, m((a[0] - e, a[2] - e, a[4]), (a[1] + e, a[2] - e + 7, a[4]), (a[1] + e, a[3] + e, a[4]), (a[0] - e, a[3] + e, a[4])), m((b[0] - e, b[2] - e, b[4] - 0.4), (b[1] + e, b[2] - e + 7, b[4] - 0.4), (b[1] + e, b[3] + e, b[4] - 0.4), (b[0] - e, b[3] + e, b[4] - 0.4)), ("goldup" if i == 2 else "gold") if i % 2 == 0 else "blue")

# ---------------------------------------------------------------- legs
def _paw(q, g, s, cx, y0, y1, hw):
    """4 toes with 4 curved gold claws, heel of two plates. y0 = tip of the claws, y1 = heel."""
    for a, b, mt in ((y0 + 40, y0 + 68, "main"), (y0 + 68.6, y1, "shade")): hx(q, [(s * (cx - hw + 2), a, 493), (s * (cx + hw - 2), a, 493), (s * (cx + hw - 2), b, 493), (s * (cx - hw + 2), b, 493)], [(s * (cx - hw + 2), a, 477), (s * (cx + hw - 2), a, 477), (s * (cx + hw - 3), b, 477), (s * (cx - hw + 3), b, 477)], mt)
    hx(q, [(s * (cx - hw + 3), y0 + 36, 477), (s * (cx + hw - 3), y0 + 36, 477), (s * (cx + hw - 4), y1 - 1, 477), (s * (cx - hw + 4), y1 - 1, 477)], [(s * (cx - hw + 6), y0 + 42, 459), (s * (cx + hw - 6), y0 + 42, 459), (s * (cx + hw - 7), y1 - 4, 459), (s * (cx - hw + 7), y1 - 4, 459)], "main")
    w = 2 * hw / 4
    for i in range(4):
        x = cx - hw + w * (i + 0.5); o = (9, 0, 5, 18)[i]; yt = y0 + 12 + o; k = w / 2 - 0.5
        hx(q, [(s * (x - k), yt, 493), (s * (x + k), yt, 493), (s * (x + k), y0 + 42, 493), (s * (x - k), y0 + 42, 493)], [(s * (x - k), yt + 1, 474), (s * (x + k), yt + 1, 474), (s * (x + k), y0 + 42, 474), (s * (x - k), y0 + 42, 474)], "main")
        hx(q, [(s * (x - k), yt + 1, 474), (s * (x + k), yt + 1, 474), (s * (x + k), y0 + 46, 474), (s * (x - k), y0 + 46, 474)], [(s * (x - k + 2.5), yt + 11, 459), (s * (x + k - 2.5), yt + 11, 459), (s * (x + k - 2.5), y0 + 54, 455), (s * (x - k + 2.5), y0 + 54, 455)], "up" if i in (1, 2) else "main")
        R = []                                                                                               # claw: pointed top, wide middle, narrow at the floor
        for yy, z, h, t in ((yt + 5, 464.5, 0.5, 1), (yt - 2, 472, 4.8, 6), (yt - 8, 481, 6.2, 9), (yt - 12 + 0.5, 493, 4.6, 8)): R.append([p3(s * (x - h), yy + t, z), p3(s * (x - h * 0.9), yy + t * 0.3, z), p3(s * x, yy - 1.0, z), p3(s * (x + h * 0.9), yy + t * 0.3, z), p3(s * (x + h), yy + t, z), p3(s * x, yy + t + 2, z)])
        bp.shell(g, R, M, lambda a, j: ("goldup", "goldup", "gold", "gold2", "gold2", "gold2")[j] if a else "goldup", ("gold", "gold2"))
def _guard(s, g, u, c, o, n, k, back, dz=0.0):
    """Diamond frame with gem, stem down to the ankle band, 3 gold feathers sweeping back on both sides, 2 purple plates. o = centre of the gem, k = size."""
    n = V((s * n[0], n[1], n[2])).normalized(); r = V((0, 0, 1)).cross(n).normalized(); P0 = V((s * o[0], o[1], o[2])); at = lambda a, z, e=0.0: tuple(P0 + V((r.x * a + n.x * e, r.y * a + n.y * e, z)))
    frame(g, at(0, 0), n, (0, 0, 1), 22 * k, 35 * k, 36 * k, 8 * k, 11); dia(c, at(0, 0, 0.5), n, (0, 0, 1), 13.5 * k, 24 * k, 26 * k, 10 * k)
    e = (437 if back else 438) - o[2]; hx(g, [at(-13 * k, 16 * k, -1), at(13 * k, 16 * k, -1), at(13 * k, 16 * k, -13), at(-13 * k, 16 * k, -13)], [at(-10 * k, e + 6, 4), at(10 * k, e + 6, 4), at(10 * k, e + 6, -12), at(-10 * k, e + 6, -12)], "gold")
    for a in (() if back else (1, -1)): hx(u, [at(a * 10, 23 * k, -5), at(a * 21, 23 * k, -10), at(a * 22, 23 * k, -30), at(a * 10, 23 * k, -14)], [at(a * 10, e + 4, -3), at(a * 20, e + 4, -8), at(a * 21, e + 4, -28), at(a * 10, e + 4, -14)], "purup")

def _legs():
    for s, e in ((1, "L"), (-1, "R")):
        inn = lambda a, s=s: abs((a if s > 0 else 180 - a) % 360 - 180) < 40
        # front leg
        q, g, u, c, d = part(f"ThighF{e}", (s * 50, -75, 295), "Body")
        limb(q, [(s * x, y, z, rx, ry) for x, y, z, rx, ry in ((58, -70, 260, 13, 22), (60, -70, 274, 17, 31), (60, -70, 297, 19, 35), (57, -73, 318, 18, 33), (52, -78, 332, 18, 29))], seed=11, inner=inn)
        limb(q, [(s * x, y, z, rx, ry) for x, y, z, rx, ry in ((50, -84, 324, 20, 27), (50, -86, 350, 20, 27), (49, -90, 382, 19.5, 27))], seed=12, inner=inn, phase=22.5)
        q, g, u, c, d = part(f"ShankF{e}", (s * 50, -93, 378), f"ThighF{e}")
        limb(q, [(s * x, y, z, rx, ry) for x, y, z, rx, ry in ((49, -90, 374, 20.5, 27), (49, -95, 400, 20.5, 26), (49, -100, 424, 20, 24), (49, -104, 446, 19, 22))], seed=13, inner=inn)
        _guard(s, g, u, c, (50, -126, 394), (0.14, -1, 0.0), 1.0, False)
        for a in (1, -1):
            for i, (r0, t0, w) in enumerate((((18, -123, 392), (25, -48, 352), 19), ((18, -122, 402), (25, -62, 384), 13), ((16, -120, 412), (23, -72, 402), 10))):
                if a * 1 < 0 and i == 0: t0 = (25, -84, 366)
                feather(g, (s * (49 + a * r0[0]), r0[1], r0[2]), (s * (49 + a * t0[0]), t0[1], t0[2]), w, (s * a, 0, 0), 4, ("goldup", "gold"), hook=0.4, side=-s * a, shape=((0, 0.8), (0.5, 1.0), (0.86, 0.96)))
        q, g, u, c, d = part(f"FootF{e}", (s * 50, -104, 455), f"ShankF{e}"); collar(g, (s * 49, -105, 452), 23, 27, 18, 12); _paw(q, g, s, 52, -179, -83, 34)
        hx(g, [(s * 40, -79, 446), (s * 60, -79, 446), (s * 60, -74, 446), (s * 40, -74, 446)], [(s * 40, -80, 434), (s * 60, -80, 434), (s * 60, -75, 434), (s * 40, -75, 434)], "gold2")
        # hind leg
        q, g, u, c, d = part(f"ThighH{e}", (s * 66, 92, 315), "Body")
        limb(q, [(s * x, y, z, rx, ry) for x, y, z, rx, ry in ((50, 92, 284, 14, 30), (55, 92, 298, 22, 44), (60, 90, 318, 28, 49), (64, 89, 340, 30, 48), (67, 94, 362, 28, 43), (68, 104, 380, 25, 37), (68, 120, 396, 22, 30))], seed=21, inner=inn, flare=0.03)
        S = ((50, 284), (110, 292), (127, 326), (95, 376), (43, 328)); cx = lambda y, z: 78 + 0.22 * (z - 284) + (0 if 60 < y < 112 else -6); ins = [(84 + (y - 84) * 0.87, 324 + (z - 324) * 0.87) for y, z in S]; sn = (s * 1, 0.06, 0.2)
        ribbon(g, [(s * (cx(y, z) + 6), y, z) for y, z in ins], sn, 14, 13, ["goldup", "gold", "gold2", "gold2", "gold"], closed=True); plate(q, [(s * (cx(y, z) + 0), 84 + (y - 84) * 0.72, 324 + (z - 324) * 0.72) for y, z in S], sn, 8, "shade")
        frame(g, (s * 93, 88, 328), sn, (0, 0, 1), 16, 25, 27, 3.4, 8); dia(c, (s * 93, 88, 328), sn, (0, 0, 1), 13, 21.5, 23, 10)
        q, g, u, c, d = part(f"ShankH{e}", (s * 69, 132, 392), f"ThighH{e}")
        limb(q, [(s * x, y, z, rx, ry) for x, y, z, rx, ry in ((69, 130, 382, 22, 29), (70, 137, 404, 23, 26), (70, 141, 426, 22, 25), (71, 143, 450, 20, 23))], seed=22, inner=inn)
        _guard(s, g, u, c, (74, 108, 421), (0.62, -1, 0.0), 0.8, True)
        for a in (1, -1):
            for i, (r0, t0, w) in enumerate((((20, 114, 418), (27, 166, 384), 17), ((20, 115, 425), (26, 158, 405), 12), ((18, 115, 432), (25, 152, 421), 10))): feather(g, (s * (70 + a * r0[0]), r0[1], r0[2]), (s * (70 + a * t0[0]), t0[1], t0[2]), w, (s * a, 0, 0), 4, ("goldup", "gold"), hook=0.4, side=-s * a, shape=((0, 0.8), (0.5, 1.0), (0.86, 0.96)))
        blk(g, (s * 50, 162, 394), (s * 92, 162, 394), (0, 1, 0), 18, 10, "gold")
        q, g, u, c, d = part(f"FootH{e}", (s * 71, 142, 456), f"ShankH{e}"); collar(g, (s * 71, 142, 459), 24, 27, 18, 12); _paw(q, g, s, 76, 85, 171, 35)

# ---------------------------------------------------------------- wings: x, y, z of the arm centre line
ARM = ((54, -42, 250), (62, -4, 232), (75, 18, 205), (88, 31, 181), (98, 37, 157), (106, 39, 130), (108, 42, 103), (106, 62, 88), (102, 106, 70))
def wx(y, z, k=0.45):
    """x of the wing surface at side-view position (y, z): x of the nearest arm point + a part of the distance (the wing is cupped outwards)."""
    best = None
    for a, b in zip(ARM, ARM[1:]):
        d = (b[1] - a[1], b[2] - a[2]); t = max(0, min(1, ((y - a[1]) * d[0] + (z - a[2]) * d[1]) / (d[0] ** 2 + d[1] ** 2))); e = math.hypot(y - a[1] - d[0] * t, z - a[2] - d[1] * t)
        if best is None or e < best[0]: best = (e, a[0] + (b[0] - a[0]) * t)
    return best[1] + k * best[0]
def wn(s, y, z):
    """Outward normal of the wing surface."""
    a, b, c = p3(wx(y, z), y, z), p3(wx(y + 5, z), y + 5, z), p3(wx(y, z - 5), y, z - 5); n = (b - a).cross(c - a); n = n if n.x > 0 else -n; n.normalize(); return V((s * n.x, n.y, n.z))
# long feathers: root (y, z), tip (x, y, z), width
FEA = (((120, 88), (116, 238, 47), 25), ((146, 98), (146, 229, 68), 30), ((132, 116), (166, 243, 88), 33), ((110, 140), (182, 230, 130), 35), ((102, 166), (184, 197, 177), 36), ((92, 188), (181, 161, 227), 36), ((76, 208), (172, 128, 264), 34), ((58, 224), (152, 92, 290), 33), ((38, 238), (130, 54, 306), 30), ((18, 244), (104, 26, 306), 25))
def _wings():
    for s, e in ((1, "L"), (-1, "R")):
        m = lambda p: mir(s, p); W = lambda y, z, o=0.0: (s * (wx(y, z) + o), y, z); n0 = (s * 0.9, -0.36, 0.1)
        q, g, u, c, d = part(f"Wing{e}", m((54, -40, 250)), "Body"); q2, g2, u2, _, _ = part(f"WingTip{e}", m(ARM[5]), f"Wing{e}")
        w0 = (27, 26, 25, 24, 23, 24, 26, 27)
        for i, (a, b) in enumerate(zip(ARM, ARM[1:])):                                              # 8 arm blocks + pointed 9th
            k = g if i < 5 else g2; A, B = V(a), V(b); L = (B - A).normalized(); blk(k, m(A - L * (9 if i == 0 else 1)), m(B + L * 2.5), n0, w0[i], 22, ("gold", "goldup", "gold", "gold", "goldup", "goldup", "gold", "gold")[i], w1=w0[i] * 0.93, ch=0.24)
        feather(g2, m((105, 70, 82)), m((104, 99, 54)), 20, n0, 9, ("goldup", "gold"), hook=0.2, side=s); feather(g2, m((102, 98, 75)), m((97, 154, 44)), 27, n0, 11, ("goldup", "gold"), hook=0.35, side=s, shape=((0, 0.95), (0.35, 1.0), (0.7, 0.8)))
        # dark plates between arm and band
        IN = ((-2, 246), (22, 226), (38, 203), (47, 180), (51, 156), (53, 133), (56, 110), (72, 99), (112, 84)); OUT = ((14, 246), (34, 236), (50, 216), (64, 198), (76, 176), (88, 152), (94, 126), (106, 110), (124, 98))
        for i in range(8):
            f = [W(*IN[i]), W(*IN[i + 1]), W(*OUT[i + 1]), W(*OUT[i])]; t = [V(p3(*p)) for p in f]; cc = sum(t, V()) / 4; t = [cc + (p - cc) * 0.95 for p in t]; o = wn(s, sum(x[1] for x in f) / 4, sum(x[2] for x in f) / 4) * 0.055; bp.hexa(q if i < 5 else q2, [p - o for p in t], [p + o for p in t], M[("main", "up", "shade")[i % 3]])
        # stepped gold band
        ST = (((-4, 242), (20, 244), (40, 231)), ((37, 225), (50, 222), (64, 206)), ((56, 197), (83, 198), (84, 171)), ((72, 161), (104, 161), (101, 133)), ((80, 121), (124, 118), (143, 89)))
        for i, t in enumerate(ST): N = [wn(s, *x) for x in t]; ribbon(g if i < 4 else g2, [tuple(V(W(*x)) + V((k.x, k.y, -k.z)) * 10) for x, k in zip(t, N)], N, 19 if i > 1 else 15, 20, ["gold", "goldup"], gap=0.2)
        # feathers: every one has its own joint
        for i, (r, t, w) in enumerate(FEA):
            R, T = V(W(*r)), V(m(t)); a, b = [V(m(FEA[k][1])) for k in (max(i - 1, 0), min(i + 1, 9))]; n = (p3(*T) - p3(*R)).cross(p3(*b) - p3(*a)); n = n if n.x * s > 0 else -n; n = V((s * 0.95, -0.25, 0.15)) if i == 0 else n; w *= 1.0 if i == 0 else 1.16
            fq, fg, fu, _, _ = part(f"Feather{e}{i}", tuple(R), f"WingTip{e}" if i < 4 else f"Wing{e}"); n.normalize()
            if i == 0: feather(fg, tuple(R - (T - R) * 0.06), tuple(T), w, n, 8, ("goldup", "gold"), hook=0.42, side=s, shape=((0, 0.9), (0.5, 1.0), (0.82, 0.95)))
            else: k = n.cross((p3(*T) - p3(*R)).normalized()); n = n + k * (0.2 if k.z > 0 else -0.2)                    # tilted like roof tiles: dark gaps between the feathers
            if i: feather(fu, tuple(R - (T - R) * 0.12), tuple(T), w, n, 6, ("purup", "pur"), hook=0.42, side=s, shape=((0, 0.7), (0.5, 1.0), (0.78, 0.9)))
        # 6 short feathers at the root (outside) and a row of coverts on the inner face
        for i, (r, t, w) in enumerate((((-22, 250), (-27, 284), 16), ((-8, 250), (-11, 296), 19), ((7, 250), (8, 302), 21), ((-18, 245), (-18, 271), 16), ((-3, 246), (-1, 277), 17), ((13, 246), (17, 280), 18))):
            o = 8 if i < 3 else 13; feather(u, W(*r, o), W(*t, o + 4), w, (s, -0.2, 0.1), 4.5, ("purup", "pur") if i > 2 else ("pur", "pur2"), hook=0.2, side=s, shape=((0, 0.8), (0.3, 1.0), (0.55, 0.92)))
        for i in range(1, 9):
            r, t, w = FEA[i]; R, T = V(W(*r)), V(m(t)); X = R + (T - R) * 0.46; o = (-9 * s, 0, 0); n = V((s, -0.4, 0)); feather(u if i > 3 else u2, tuple(R + (T - R) * 0.07 + V(o)), tuple(X + V(o)), w * 0.8, n, 4, ("purup", "pur"), hook=0.0, side=s)

# ---------------------------------------------------------------- tail: centre line in the side view (y, z), radius
def _tail():
    path = [(0, y, z) for y, z in ((128, 314), (152, 326), (176, 338), (204, 347), (226, 341), (241, 324), (247, 301), (249, 276), (245, 254))]; pts = bp.resample([V(p) for p in path], 14); prev = "Body"; joints = {0: 1, 3: 2, 6: 3, 9: 4, 12: 5}; rad = lambda i: 18 - 5.5 * i / 14
    rings = {2: 1, 5: 1, 8: 1, 11: 1}; q = g = None
    for i in range(14):
        a, b = pts[i], pts[i + 1]; d = (b - a).normalized()
        if i in joints: key = f"Tail{joints[i]}"; q, g, u, c, dd = part(key, tuple(a), prev); prev = key
        blk(q, tuple(a - d * 0.8), tuple(b + d * 1.2), (1, 0, 0), 2 * rad(i) + 1, 2 * rad(i) + 1, ("main", "up", "main", "shade")[i % 4], w1=2 * rad(i) - 1, t1=2 * rad(i) - 1, ch=0.28)
        if i in rings: k = 2 * rad(i) + 7; blk(g, tuple(a + d * 1), tuple(b - d * 1), (1, 0, 0), k, k, "gold" if i % 2 else "goldup", ch=0.28)
    # spiral: 7 claw-shaped gold blocks, outer end pointed
    SP = [(245, 254), (238, 231), (220, 217), (197, 216), (179, 229), (171, 250), (177, 271), (199, 291)]; ctr = V((0, 206, 251))
    for i, (a, b) in enumerate(zip(SP, SP[1:])):
        a, b = V((0, *a)), V((0, *b)); d = (b - a).normalized(); o = ((a + b) / 2 - ctr).normalized()
        if i in (0, 3, 5): key = f"Curl{i}"; q, g, u, c, dd = part(key, tuple(a), prev); prev = key
        w = 25 - 1.2 * i; t = 24 - 1.6 * i
        if i < 6:
            A, B = a - d * 2, b + d * 2; X = V((1, 0, 0)); ring = lambda p, i0, o0, h: [p3(*(p + o * y + X * x)) for x, y in ((-h, i0), (h, i0), (h, o0 * 0.55), (h * 0.5, o0), (-h * 0.5, o0), (-h, o0 * 0.55))]
            tip = B + d * 4; bp.loft(g, [ring(A, -w * 0.46, w * 0.42, t * 0.42), ring(a + d * 10, -w * 0.46, w * 0.5, t / 2), ring(B, -w * 0.44, w * 0.72, t / 2), ring(tip, -w * 0.2, w * 1.0, t * 0.12)], lambda j, i=i: M[("gold2", "gold", "goldup", "goldup", "goldup", "gold")[j]])
        else: bp.claw(g, [p3(*(a - d * 3)), p3(*((a + b) / 2 + o * 2)), p3(*b)], 0.2, 0.17, (1, 0, 0), M, (("gold", "gold", "goldup"),) * 3 + (("gold2", "gold2", "gold"),) * 3, prof=(1.0, 0.85, 0.02))
    q, g, u, c, d = part("TailGem", (0, 205, 250), "Curl0"); dia(c, (0, 205, 250), (1, 0, 0), (0, 0, 1), 17.5, 24.5, 24.5, 13, True)

STEPS = [("materials", _materials), ("body", _body), ("head", _head), ("headdress", _nemes), ("legs", _legs), ("wings", _wings), ("tail", _tail)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, G, U, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    line = bk.glow_mat(f"{NAME}_CrystalOutline", (0.06, 0.0, 0.18), 1.0); line.use_backface_culling = True
    edge = ((G, ("gold", "gold2", "goldup"), "goldedge", 0.011), (U, ("pur", "pur2", "purup"), "puredge", 0.008))
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], [M[x] for x in ("main", "up", "shade", "dark", "snout")], M["edge"], width=0.0065)
        for fam, ms, e, w in edge:
            if len(fam[k].bm.faces): bp.finish_edges(fam[k], [M[x] for x in ms], M[e], width=w)
        if len(D[k].bm.faces): D[k].finish()
        if len(C[k].bm.faces):                                 # crystals: light cut edges + violet outline
            C[k].mats.append(M["rim"]); e = len(C[k].mats) - 1; ob = C[k].finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.0045; b.angle_limit = math.radians(13); b.material = e; ob.data.materials[-1] = line
    PL.update(plates.temple_shrine(NAME, 2.12, source=(0.52, -1.35))); return P

FRAMES, HIT = 180, 104
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: breathes, ears twitch, the tail with the floating gem swings, the left front paw scrapes; then the sphinx leans back, lifts paw and wings, stamps at HIT,
    beats the wings twice and roars - the light runs from the paw through the temple floor."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians; b = P["Body"].obj; none = [(1, 0), (2, 0)]
    rot = lambda k, ax, keys, idle=None: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L) if idle else None)
    # body: + around X = front down
    rot("Body", 0, [(H - 46, 0), (H - 14, -2.6), (H - 5, -3.0), (H + 1, 2.2), (H + 12, -1.2), (H + 28, -1.0), (H + 58, 0)], (0.35, 2, 0.8))
    bk.drive_keys(b, "location", 2, b.location[2], [(H - 46, 0), (H - 14, -0.05), (H - 5, -0.05), (H + 1, -0.09), (H + 12, 0.0), (H + 58, 0)], c, idle=(0.015, 2, 0, L)); bk.drive_keys(b, "location", 1, b.location[1], [(H - 46, 0), (H - 14, 0.1), (H - 5, 0.11), (H + 1, -0.05), (H + 16, -0.03), (H + 58, 0)], c)
    sh = [(3, 0), (14, 1), (H - 8, 1), (H + 12, 0)]; bk.drive_keys(b, "location", 0, b.location[0], [(f, -0.09 * v) for f, v in sh], c, idle=(0.014, 1, 0.5, L)); bk.drive_keys(b, "rotation_euler", 1, 0.0, [(f, r(-1.6 * v)) for f, v in sh], c)           # weight on the right side
    # head: lowers, then roars upwards; cloth ends and earrings keep hanging
    hk = [(H - 46, 0), (H - 14, 5), (H - 5, 5.5), (H + 4, -8), (H + 28, -7), (H + 58, 0)]; rot("Head", 0, hk, (0.9, 2, 1.6)); rot("Head", 2, [(16, 0), (27, 7), (42, 7), (56, 0)], (1.2, 1, 1.0)); rot("Head", 1, [(H + 2, 0), (H + 8, 2.2), (H + 14, -2.2), (H + 20, 1.6), (H + 27, 0)], (0.9, 1, 2.2))
    rot("Jaw", 0, [(H - 40, 0), (H - 10, -5), (H - 3, -5), (H + 5, 11), (H + 30, 10), (H + 46, 0)], (1.2, 2, 2.0))
    for s, e in ((1, "L"), (-1, "R")):
        rot(f"Lappet{e}", 0, [(f + 2, -0.95 * v) for f, v in hk], (0.8, 2, 4.4)); rot(f"Ring{e}", 0, [(f + 3, -1.3 * v) for f, v in hk], (2.5, 2, 0.6)); rot(f"Ring{e}", 1, [(H, 0), (H + 8, -7 * s), (H + 17, 5 * s), (H + 26, -3 * s), (H + 38, 0)], (2.2, 2, 1.4))
        t = 30 if s > 0 else 62; rot(f"Ear{e}", 2, [(t, 0), (t + 4, 12 * s), (t + 8, -3 * s), (t + 12, 8 * s), (t + 17, 0)], (1.6 * s, 2, 0.4)); rot(f"Ear{e}", 0, [(H - 4, 0), (H + 5, -11), (H + 30, -10), (H + 48, 0)])
        # wings: fold up, beat down twice; the tips and every feather follow late
        w = lambda d, k, u=-8: [(H - 46 + d, 0), (H - 12 + d, u * s), (H - 5 + d, u * s), (H + 4 + d, 34 * k * s), (H + 14 + d, 3 * k * s), (H + 23 + d, 27 * k * s), (H + 52 + d, 0)]
        rot(f"Wing{e}", 1, w(0, 1.0), (1.8 * s, 2, 0.2)); rot(f"Wing{e}", 0, [(H - 46, 0), (H - 12, -4), (H - 5, -4), (H + 4, 5), (H + 24, 3), (H + 54, 0)], (0.8, 2, 1.0)); rot(f"WingTip{e}", 1, w(3, 0.4, -6), (1.4 * s, 2, -0.5))
        for i in range(10):
            f = (4.5 - i) / 4.5; rot(f"Feather{e}{i}", 0, [(H - 4, 0), (H + 6, 3.5 * f), (H + 26, 2.5 * f), (H + 54, 0)], (0.9, 2, -0.45 * i)); d = 3 + 0.35 * i
            rot(f"Feather{e}{i}", 1, [(H - 4 + d, 0), (H + 1 + d, -7 * s), (H + 9 + d, 5 * s), (H + 18 + d, -4 * s), (H + 32 + d, 0)], (1.1 * s, 2, -0.4 * i - 0.8))
    # tail: a wave from the root to the curl, whips up with the roar
    for i, k in enumerate(("Tail1", "Tail2", "Tail3", "Tail4", "Tail5", "Curl0", "Curl3", "Curl5")):
        d = 1.5 * i; rot(k, 2 if i < 3 else 1, none, ((4.5, 4.5, 4.0, -3.5, -3.0, -2.0, -1.0, -1.0)[i], 2, -0.5 * i)); rot(k, 0, [(H - 44 + d, 0), (H - 10 + d, -2.0), (H - 3 + d, -2.2), (H + 7 + d, 4.0 if i < 5 else -3.0), (H + 20 + d, 1.5), (H + 50 + d, 0)], (0.9, 2, 1.2 - 0.5 * i))
    g = P["TailGem"].obj; bk._drv(g, "rotation_euler", 2, f"2*pi*frame/{L}", c); bk.drive_keys(g, "location", 2, g.location[2], none, c, idle=(0.025, 3, 0, L))
    for k, v, u in (("eye", 1.1, 0.1), ("core", 0.8, 0.0), ("white", 0.35, 0.0), ("pale", 0.4, 0.05), ("rim", 0.5, 0.06), ("mag", 0.6, 0.06), ("mid2", 0.6, 0.06), ("mid", 0.6, 0.05), ("deep2", 0.6, 0.04), ("deep", 0.5, 0.03)): plates.glow_keys(M[k], [(H - 34, 0), (H - 5, 0.35 * v), (H + 5, v), (H + 24, 0.6 * v), (H + 56, 0)], c, u, idle=(0.06, 2, 0.4, L))
    # paws stay on the floor; the left front paw scrapes twice and stamps
    S = [(4, 0, 0, 0), (14, 0.05, 0.22, 32), (22, -0.2, 0.16, 10), (28, -0.26, 0, 0), (40, 0.06, 0, 8), (47, 0.05, 0.2, 30), (54, -0.18, 0.15, 10), (60, -0.24, 0, 0), (71, 0.02, 0, 5), (77, -0.06, 0.1, 18), (89, -0.46, 0.48, 24), (H - 6, -0.54, 0.56, 20), (H - 3, -0.4, 0.4, 10), (H - 1, -0.14, 0.13, 2), (H, 0, 0, 0)]
    fl = PL["floor"]; leg_rig.solve(P["Body"], [dict(hip=P[f"Thigh{k}"], knee=P[f"Shank{k}"], foot=P[f"Foot{k}"], sole=[(P[f"Foot{k}"].pivot.y + y, fl) for y in ((-0.74, 0.2) if k[0] == "F" else (-0.56, 0.28))], path=S if k == "FL" else None) for k in ("FL", "FR", "HL", "HR")], L, fl)
    feet = [(s * x / 100, y / 100) for s in (1, -1) for x, y in ((35, -150), (70, -150), (35, -95), (70, -95), (60, 100), (95, 100), (60, 160), (95, 160))]; return plates.animate_temple_shrine(PL, c, L, H, feet)

def stage_clip(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=33.0, elevation=9.0, lens=85, res=res, margin=0.84)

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
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallsphinx.blend")); print("BLEND saved")

def stage(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=33.0, elevation=8.0, lens=85, res=res, margin=0.78)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
