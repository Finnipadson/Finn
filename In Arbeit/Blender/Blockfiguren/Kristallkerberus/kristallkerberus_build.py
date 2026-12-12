"""Kristallkerberus - three-headed crystal wolf (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/kristallkerberus_konzept.webp (4 views, 8 boxes incl. TOP VIEW + pedestal) and Konzept/kristallkerberus_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python kristallkerberus_build.py -- <ABSOLUTE Renders> [sheet|still|score|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
bk.WELD = True
from mathutils import Vector, Matrix

NAME = "Kristallkerberus"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# category boss, preset abyss (ice), round charcoal plate with gear ring, cyan glow line, crystal clusters, 3 floating crystals on a dashed orbit.
# Model faces -Y, its LEFT = +X, mirror-symmetrical (3/4 + FRONT + TOP win over the SIDE view, which draws the far legs staggered).
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU):  x = front view column - 190.5 (+ = its left = image right),
#   col = column of the SIDE view (smaller = further forward; 640 = 0), row = sheet row (445 = ground, the plate floor).
# Measured (sheet px): front 17..364 x 18..445 (w/h 0.81), side 391..875 x 31..445 (w/h 1.17), back 904..1182 (w/h 0.68).
#   centre head: eye row 133 / side col 440, crest tip row 18, cheeks +-83, snout tip col 393; side heads: x +-115, eye row 190, col 482, scale 0.72, yaw 22 deg out
#   front legs x +-105 (col 535), hind legs x +-80 (col 805), cuffs rows 365-408, paws 408-445, body top row 195-220, belly row 330
#   tail root (col 790, row 225), fan cols 735-895 rows 58-245, back view width +-65
# PARTS LIST (detail checklist): 3 heads (each: crest 5 crystals, forehead diamond on the centre head, 2 ears with indigo inside, V brow of 2 charcoal plates,
#   2 red slanted eyes + highlight, white muzzle + cheek fur 5 blades per side, black nose, open jaw: 2 long upper fangs + 4 small, 2 lower fangs + 2 small, pink tongue,
#   back-of-head mane 7 dark blades), neck + mane, chest mane 4 rows of white blades + V tip, chest gem (charcoal frame + cyan diamond),
#   2 shoulder clusters (3 crystals) + 2 leg crystals per front leg, front-leg diamond in charcoal frame, 4 cuffs (charcoal, 2 cyan glow lines, 3 front + 2 side
#   studs, 4 corner spikes), 4 paws with 3 cyan claws = 12, 2 hip plates (octagon + cyan C line) + thigh diamond, spine ridge 7 crystals + 6 charcoal spikes,
#   tail fan 8 cyan + 5 indigo blades.
PLAN = {"category": "boss", "preset": "abyss"}
COL = dict(main="#2B3576", main2="#33408A", shade="#232B62", print="#4152A3", second="#24263A", metal="#6C7190", white="#EEF1F8", white2="#C9CDE0",
           pink="#C8456E", tongue="#E27A98", mouth="#A8355F")
LIGHT, FLOOR, GROW, Y0 = 2.3, 0.30, 445, 640
M, P, D = {}, {}, {}
V = Vector

def p3(x, col, row): return V((x / 100, (col - Y0) / 100, (GROW - row) / 100 + FLOOR))
def part(key, pivot, parent=None, frame=None):
    """Part + its print part (eyes, glow lines: no ink outline, no bevel). frame = local coordinate system (heads)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", pivot, P.get(parent))
    d = D[key] = bp.FPart(f"{NAME}_{key}_Print", pivot, q, outline=False, bevel=False)
    if frame is not None: q.frame = d.frame = frame
    return q, d

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(c), studs=False, rough=0.5) for k, c in COL.items()}, ink=bk.stud_mat(f"{NAME}_Core", h("#0A0C1E"), studs=False, rough=0.9))
    for k in ("main", "main2", "shade"): M[k] = bk.stud_mat(f"{NAME}_{k}S", h(COL[k]), studs=True, rough=0.55, cell=0.2, stud=0.42, contrast=0.55)
    M["edge"] = bk.stud_mat(f"{NAME}_edge", h("#5A6BC0"), studs=False, rough=0.45)
    def glow(k, hx, e, base=0.55):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); bk._principled(m).inputs['Roughness'].default_value = 0.3
    for k, hx, e in (("pale", "#D2F7FF", 0.55), ("rim", "#8FE6FF", 0.5), ("mid2", "#4CC9F5", 0.5), ("mid", "#33B0EC", 0.45), ("deep2", "#2290D6", 0.4), ("deep", "#176BB4", 0.35),
                     ("glow", "#56D8FF", 2.2), ("eye", "#FF2B2B", 1.6), ("hl", "#FFFFFF", 3.0)): glow(k, hx, e, 0.6 if k == "eye" else 0.1 if k in ("glow", "hl") else 0.55)

# ---------------------------------------------------------------- shared shapes (work in any part frame)
def box(q, c, s, mat, taper=1.0):
    """Axis box centre c, size s; taper < 1 = smaller top."""
    (x, y, z), (a, b, h) = c, (s[0] / 2, s[1] / 2, s[2] / 2); t = taper
    bp.hexa(q, [V((x - a, y - b, z - h)), V((x + a, y - b, z - h)), V((x + a, y + b, z - h)), V((x - a, y + b, z - h))],
            [V((x - a * t, y - b * t, z + h)), V((x + a * t, y - b * t, z + h)), V((x + a * t, y + b * t, z + h)), V((x - a * t, y + b * t, z + h))], mat)
def frame_of(u, n):
    """Orthonormal (u, side, n) for a blade along u whose flat side faces n."""
    u = V(u).normalized(); n = V(n); n = (n - u * n.dot(u)).normalized(); return u, u.cross(n), n
def wedge(q, root, tip, w, th, n, mat, tipw=0.12, mid=0.45, midk=1.0):
    """Pointed flat blade root -> tip: rectangular root w x th, widest at `mid`, sharp end. Flat side faces n."""
    root, tip = V(root), V(tip); u, s, n = frame_of(tip - root, n)
    rect = lambda c, k, kt: [c + s * (a * w / 2 * k) + n * (b * th / 2 * kt) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bp.loft(q, [rect(root, 0.9, 1.0), rect(root + (tip - root) * mid, midk, 0.8), rect(tip, tipw, 0.3)], mat)
def pyr(q, c, n, w, h, mat, up=(0, 0, 1)):
    """Square pyramid on a surface (studs, spikes)."""
    c, n = V(c), V(n).normalized(); a = V(up) - n * n.dot(V(up))
    if a.length < 1e-3: a = V((1, 0, 0)) - n * n.x
    a = a.normalized(); b = n.cross(a)
    bp.loft(q, [[c + (a * x + b * y) * w / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [c + n * h + (a * x + b * y) * 0.02 * w for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], mat)
def cut(q, base, tip, w, n=(0, -1, 0.2), **k): bp.cut(q, V(base), V(tip), w, n, M, **k)
CRY = lambda: [M[c] for c in ("pale", "mid2", "deep2", "deep", "mid", "rim")]
def diamond(q, c, ax_u, ax_v, n, hw, hh, depth, mats=None, frame=None, fk=1.3, fdepth=None):
    """Flat cut diamond on a surface: centre c, half width hw along ax_u, half height hh along ax_v, raised by depth along n;
    frame = charcoal frame material (wider ring behind)."""
    c, u, v, n = V(c), V(ax_u).normalized(), V(ax_v).normalized(), V(n).normalized(); R = lambda k, e: [c + n * e + u * (x * hw * k) + v * (y * hh * k) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0))]
    if frame is not None: bp.loft(q, [R(fk, -depth * 0.6), R(fk, fdepth if fdepth is not None else depth * 0.35)], frame)
    bp.loft(q, [R(1.0, -depth * 0.5), R(1.0, depth * 0.45), R(0.1, depth)], mats or (lambda j: CRY()[j % 6]))
def mir(fn):
    for s in (1, -1): fn(s)

# ---------------------------------------------------------------- head (local px: x = its left, y = forward is NEGATIVE, z = up; origin = eye level, eye plane)
def head(q, d, j, big):
    m, m2, sh, wh, wh2, dk, ink = M["main"], M["main2"], M["shade"], M["white"], M["white2"], M["second"], M["ink"]
    # skull: crown + lower skull + back block (chamfered)
    bp.hexa(q, [V((-56, -12, -6)), V((56, -12, -6)), V((58, 72, -6)), V((-58, 72, -6))], [V((-44, -6, 42)), V((44, -6, 42)), V((46, 62, 40)), V((-46, 62, 40))], m)
    bp.hexa(q, [V((-50, -6, -36)), V((50, -6, -36)), V((52, 74, -30)), V((-52, 74, -30))], [V((-60, -10, -5)), V((60, -10, -5)), V((60, 74, -5)), V((-60, 74, -5))], m2)
    bp.hexa(q, [V((-48, 60, -34)), V((48, 60, -34)), V((40, 104, -28)), V((-40, 104, -28))], [V((-46, 60, 36)), V((46, 60, 36)), V((36, 100, 26)), V((-36, 100, 26))], sh)
    bp.loft(q, [[V((x * 0.86, y, z)) for x, y in ((-56, -8), (56, -8), (58, 70), (-58, 70))] for z in (-30, 36)], ink)       # dark core: no holes between blocks
    # snout: indigo bridge on top, white muzzle, black nose
    bp.hexa(q, [V((-15, -10, 2)), V((15, -10, 2)), V((11, -58, -10)), V((-11, -58, -10))], [V((-12, -10, 16)), V((12, -10, 16)), V((9, -58, -2)), V((-9, -58, -2))], m)
    bp.hexa(q, [V((-30, -6, -34)), V((30, -6, -34)), V((16, -60, -31)), V((-16, -60, -31))], [V((-24, -6, -2)), V((24, -6, -2)), V((12, -60, -8)), V((-12, -60, -8))], wh)
    for s in (1, -1): bp.hexa(q, [V((s * 24, -6, -30)), V((s * 31, -4, -30)), V((s * 18, -58, -28)), V((s * 15, -60, -28))], [V((s * 24, -6, -4)), V((s * 31, -4, -10)), V((s * 18, -58, -14)), V((s * 12, -60, -10))], wh2)
    bp.hexa(q, [V((-14, -52, -22)), V((14, -52, -22)), V((12, -72, -19)), V((-12, -72, -19))], [V((-16, -52, 4)), V((16, -52, 4)), V((14, -74, -1)), V((-14, -74, -1))], dk)
    # mouth cavity (dark pink) + pink back wall
    bp.hexa(q, [V((-23, -6, -80)), V((23, -6, -80)), V((14, -54, -80)), V((-14, -54, -80))], [V((-23, -6, -34)), V((23, -6, -34)), V((14, -54, -34)), V((-14, -54, -34))], M["mouth"]); box(q, (0, -6, -56), (40, 6, 38), M["pink"])
    def side(s):
        # white face plates under the eyes + cheek fur blades (flat side to the FRONT: broad in the front view)
        bp.hexa(q, [V((s * 26, -14, -38)), V((s * 54, -12, -38)), V((s * 56, 10, -38)), V((s * 26, 10, -38))], [V((s * 24, -16, -6)), V((s * 56, -14, -6)), V((s * 58, 10, -6)), V((s * 24, 10, -6))], wh)
        for i, (r, t, w) in enumerate((((40, 8, 2), (88, 2, 6), 26), ((42, 8, -12), (90, 4, -24), 26), ((40, 6, -27), (84, 2, -44), 24), ((36, 2, -40), (66, -4, -62), 20))):
            wedge(q, V((s * r[0], r[1] - i, r[2])), V((s * t[0], t[1] - i, t[2])), w, 12, (0, -1, 0.1), wh if i % 2 == 0 else wh2)
        # brow: thick charcoal plate, inner end LOW (V), in front of the eye
        bp.hexa(q, [V((s * 5, -22, 6)), V((s * 64, -20, 22)), V((s * 64, -20, 40)), V((s * 5, -22, 24))], [V((s * 5, -4, 6)), V((s * 62, -2, 22)), V((s * 62, -2, 40)), V((s * 5, -4, 24))], dk)
        # eye: dark socket, red slanted wedge (thick outer end), wraps round the outer corner so it reads from the side
        bp.hexa(q, [V((s * 12, -16, -8)), V((s * 50, -14, -2)), V((s * 50, -14, 16)), V((s * 12, -16, 8))], [V((s * 12, -10, -8)), V((s * 52, -8, -2)), V((s * 52, -8, 16)), V((s * 12, -10, 8))], dk)
        e = [V((s * 16, 0, -1)), V((s * 47, 0, 5)), V((s * 47, 0, 14)), V((s * 24, 0, 6))]
        bp.hexa(d, [p + V((0, -19, 0)) for p in e], [p + V((0, -15, 0)) for p in e], M["eye"])
        bp.hexa(d, [V((s * 47, -17, 5)), V((s * 51, -17, 5)), V((s * 51, -2, 6)), V((s * 47, -2, 6))], [V((s * 47, -17, 14)), V((s * 53, -17, 14)), V((s * 53, -2, 13)), V((s * 47, -2, 13))], M["eye"])
        box(d, (s * 40, -20, 10), (4, 2, 4), M["hl"])
        # ears: charcoal pyramid + indigo inside
        bp.loft(q, [[V((s * 46, 10, 30)), V((s * 80, 10, 30)), V((s * 80, 44, 30)), V((s * 46, 44, 30))], [V((s * 83, 30, 92)), V((s * 84, 30, 92)), V((s * 84, 31, 92)), V((s * 83, 31, 92))]], dk)
        bp.loft(q, [[V((s * 52, 6, 36)), V((s * 74, 6, 36)), V((s * 74, 12, 36)), V((s * 52, 12, 36))], [V((s * 78, 22, 80)), V((s * 79, 22, 80)), V((s * 79, 23, 80)), V((s * 78, 23, 80))]], m2)
        # teeth: long upper fang, small upper teeth, lower fang + small lower tooth (lower ones in the jaw part)
        wedge(q, V((s * 16, -52, -30)), V((s * 15, -54, -60)), 10, 7, (0, -1, 0), wh, 0.1, 0.3)
        for x, y in ((5, -58), (10, -57), (21, -40), (25, -26)): wedge(q, V((s * x, y, -31)), V((s * x, y - 1, -42)), 5, 5, (0, -1, 0), wh, 0.1, 0.3)
        wedge(j, V((s * 15, -45, -78)), V((s * 14, -47, -60)), 9, 6, (0, -1, 0), wh, 0.1, 0.3)
        for x, y in ((6, -49), (21, -28)): wedge(j, V((s * x, y, -77)), V((s * x, y - 1, -68)), 5, 5, (0, -1, 0), wh, 0.1, 0.3)
        # crest crystals beside the big one + behind
        cut(q, (s * 24, 16, 30), (s * 40, 26, 96), 26, (0, -1, 0.1)); cut(q, (s * 30, 60, 26), (s * 46, 86, 80), 22, (s, -0.4, 0.3))
        # mane: dark blades round the back of the skull, pointing back
        for a, ln in ((25, 1.0), (62, 0.95), (100, 0.85), (140, 0.75)):
            r = math.radians(a); c = V((s * 46 * math.sin(r), 86, 6 + 34 * math.cos(r))); t = c + V((s * 30 * math.sin(r), 50 * ln, 34 * math.cos(r) * ln)); wedge(q, c, t, 30, 14, (s * math.sin(r), 0.2, math.cos(r)), sh if a % 2 else m)
    mir(side)
    wedge(q, V((0, 88, 30)), V((0, 140, 60)), 30, 14, (0, 0.2, 1), m)
    # lower jaw (open, in its own part), tongue
    bp.hexa(j, [V((-26, -2, -90)), V((26, -2, -90)), V((11, -52, -95)), V((-11, -52, -95))], [V((-28, -2, -66)), V((28, -2, -66)), V((15, -52, -79)), V((-15, -52, -79))], wh)
    bp.hexa(j, [V((-17, -4, -77)), V((17, -4, -77)), V((10, -44, -80)), V((-10, -44, -80))], [V((-17, -4, -68)), V((17, -4, -68)), V((10, -44, -73)), V((-10, -44, -73))], M["tongue"])
    # crest: big centre crystal (+ forehead diamond on every head, as drawn)
    cut(q, (0, 12, 30), (0, 26, 118), 40, (0, -1, 0.1)); cut(q, (0, 58, 32), (0, 82, 104), 32, (0, -0.2, 1)); cut(q, (0, 96, 20), (0, 128, 80), 26, (0, -0.2, 1))
    diamond(q, (0, -9, 40), (1, 0, 0), (0, 0.15, 1), (0, -1, 0.15), 19, 27, 7, frame=dk, fk=1.28)

HEADS = {"C": dict(c=(0, 456, 133), yaw=0.0, s=1.0), "L": dict(c=(116, 482, 183), yaw=22.0, s=0.76), "R": dict(c=(-116, 482, 183), yaw=-22.0, s=0.76)}
def _heads():
    for k, h in HEADS.items():
        F = Matrix.Translation(p3(*h["c"])) @ Matrix.Rotation(math.radians(h["yaw"]), 4, 'Z') @ Matrix.Scale(h["s"] / 100, 4)
        q, d = part(f"Head{k}", F @ V((0, 70, -30)), "Neck", F); j, _ = part(f"Jaw{k}", F @ V((0, 0, -60)), f"Head{k}", F)
        head(q, d, j, k == "C")

# ---------------------------------------------------------------- body (courses of plates round a profile)
BODY = ((500, 240, 345, 80), (540, 205, 345, 92), (600, 195, 336, 96), (660, 200, 330, 93), (720, 208, 326, 91), (776, 222, 326, 88), (804, 246, 316, 66))   # col, top row, bottom row, half width
def prof(col):
    for a, b in zip(BODY, BODY[1:]):
        if col <= b[0]: t = max(0.0, (col - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return list(BODY[-1][1:])
def ring(col, a, k=1.0, e=0.0):
    T, B, W = prof(col); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); mid, rz = (T + B) / 2, (B - T) / 2; g = lambda v: math.copysign(abs(v) ** 0.6, v)
    return p3((W * k + e) * g(c), col, mid - (rz * k + e) * g(s))

def _body():
    q, d = part("Body", p3(0, 640, 270)); m, m2, sh = M["main"], M["main2"], M["shade"]; cols = (500, 528, 558, 590, 622, 654, 686, 718, 746, 772, 792, 804); N = 16
    for i, (y0, y1) in enumerate(zip(cols, cols[1:])):
        for jn in range(N):
            a, b = 360 / N * (jn + 0.5 * (i % 2)), 360 / N * (jn + 1 + 0.5 * (i % 2)); g = 0.6; e = 1.3 * ((i * 3 + jn) % 3) - 1
            bp.hexa(q, [ring(y0 + 0.4, a + g, 0.84), ring(y0 + 0.4, b - g, 0.84), ring(y1 - 0.4, b - g, 0.84), ring(y1 - 0.4, a + g, 0.84)], [ring(y0 + 0.4, a + g, 1, e), ring(y0 + 0.4, b - g, 1, e), ring(y1 - 0.4, b - g, 1, e), ring(y1 - 0.4, a + g, 1, e)], (m, m2, m, sh)[(i * 5 + jn) % 4])
    bp.loft(q, [[ring(c, 22.5 * jn, 0.9) for jn in range(N)] for c in cols], M["ink"])
    # rump cap
    bp.loft(q, [[ring(803, 22.5 * jn, 0.98) for jn in range(N)], [ring(812, 22.5 * jn, 0.62) for jn in range(N)]], sh)
    # chest block in front of the body (carries the mane) + neck
    bp.hexa(q, [p3(-92, 472, 352), p3(92, 472, 352), p3(96, 530, 352), p3(-96, 530, 352)], [p3(-88, 466, 225), p3(88, 466, 225), p3(94, 530, 230), p3(-94, 530, 230)], m)
    n, _ = part("Neck", p3(0, 520, 280), "Body")
    bp.chunk(n, p3(0, 520, 300), p3(0, 505, 120), (0, -1, 0), 1.9, 1.2, 1.5, 1.1, m2)
    for s in (1, -1): bp.chunk(n, p3(s * 55, 520, 300), p3(s * 108, 505, 195), (0, -1, 0), 0.95, 1.15, 0.8, 0.95, m)
    for i, (c, r) in enumerate(((535, 120), (552, 150), (568, 180))):                                  # neck mane: dark blades along the back of the neck
        for s in (-1, 0, 1): wedge(n, p3(s * 45, c, r), p3(s * 70, c + 48, r - 30 + abs(s) * 10), 0.34, 0.14, (s * 0.6, 0.3, 1), sh if (i + s) % 2 else m)
    # spine ridge: 7 crystals leaning back + 6 charcoal spikes between
    for i, (c, h, w) in enumerate(((590, 100, 50), (622, 84, 46), (652, 70, 42), (682, 60, 38), (710, 52, 34), (738, 46, 30), (764, 40, 26))):
        T = prof(c)[0]; cut(q, p3(0, c, T + 12), p3(0, c + h * 0.3, T - h), w / 100, (0, -0.3, 1))
        if i < 6: c2 = c + 15; T2 = prof(c2)[0]; pyr(q, p3(0, c2, T2 + 6), (0, 0.35, 1), 0.2, 0.32, M["second"])
    # shoulder clusters: 3 crystals per side, up / forward / out
    def sh_cl(s):
        for a, b, w in (((96, 600, 282), (122, 562, 212), 40), ((100, 616, 276), (138, 604, 200), 46), ((94, 632, 286), (124, 650, 226), 36)): cut(q, p3(s * a[0], a[1], a[2]), p3(s * b[0], b[1], b[2]), w / 100, (s, -0.3, 0.3))
    mir(sh_cl)
    # chest mane: white blades in rows, each lower row one step forward, + V tip
    rows = ((225, 270, (-84, -56, -28, 0, 28, 56, 84), 0), (255, 302, (-72, -44, -16, 16, 44, 72), 3), (284, 332, (-60, -30, 0, 30, 60), 6), (310, 350, (-36, -12, 12, 36), 9), (330, 364, (0,), 12))
    for r0, r1, xs, f in rows:
        for i, x in enumerate(xs): wedge(q, p3(x, 466 - f, r0), p3(x * 1.08, 462 - f - 6, r1), 0.34, 0.12, (0, -1, 0.25), M["white"] if (i + f) % 2 == 0 else M["white2"])
    for s in (1, -1): wedge(q, p3(s * 82, 484, 240), p3(s * 112, 488, 285), 0.3, 0.12, (s * 0.3, -1, 0.2), M["white"])
    def chest_side(s):                                         # white fur on the sides of neck + chest: the SIDE view shows it broad (cols 445-530)
        for i, (c, r0, r1, x) in enumerate(((464, 238, 284, 94), (484, 240, 290, 100), (504, 246, 292, 104), (470, 268, 320, 98), (490, 272, 328, 104), (476, 300, 348, 96), (496, 304, 344, 102))):
            wedge(q, p3(s * x, c, r0), p3(s * (x + 12), c + 10, r1), 0.3, 0.12, (s, -0.25, 0.1), M["white"] if i % 2 == 0 else M["white2"])
    mir(chest_side)
    # chest gem: charcoal frame + cyan diamond
    diamond(q, p3(0, 451, 290), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.29, 0.36, 0.08, frame=M["second"], fk=1.42, fdepth=0.03)

# ---------------------------------------------------------------- legs
def leg(key, s, x, col, top, thigh):
    q, d = part(f"Leg{key}{'L' if s > 0 else 'R'}", p3(s * x, col, top), "Body"); m, m2, dk, gl = M["main"], M["main2"], M["second"], M["glow"]
    tc, tw, tt = thigh
    bp.chunk(q, p3(s * x, tc, top), p3(s * x, col, 366), (0, -1, 0), tw, tt, 0.78, 0.86, m)
    bp.chunk(q, p3(s * x, (tc + col) / 2, top + 50), p3(s * x, col, 340), (s, 0, 0), tt * 0.72, tw * 0.98, 0.7, 0.78, m2)
    # cuff (rows 366-408): charcoal band, 2 cyan glow lines, studs + 4 corner spikes
    cx, cy = s * x, col; W, Dp = (100, 116) if key == "F" else (92, 112)
    box(q, (p3(cx, cy, 387)), (W / 100, Dp / 100, 0.42), dk)
    for r in (371, 401): box(d, p3(cx, cy, r), (W / 100 + 0.012, Dp / 100 + 0.012, 0.035), gl)
    for u in (-30, 0, 30): pyr(q, p3(cx + u, cy - Dp / 2, 386), (0, -1, 0), 0.15, 0.1, M["metal"], up=(1, 0, 1))
    for u in (-26, 26): pyr(q, p3(cx + s * W / 2, cy + u, 386), (s, 0, 0), 0.15, 0.1, M["metal"], up=(0, 1, 1))
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): c = p3(cx + a * W / 2, cy + b * Dp / 2, 386); pyr(q, c, (a * 0.8, b * 0.6, 0), 0.12, 0.26, M["metal"])
    # paw + 3 cyan claws in front
    bp.hexa(q, [p3(cx - 46, cy - 50, 444), p3(cx + 46, cy - 50, 444), p3(cx + 46, cy + 52, 444), p3(cx - 46, cy + 52, 444)], [p3(cx - 44, cy - 46, 408), p3(cx + 44, cy - 46, 408), p3(cx + 44, cy + 50, 408), p3(cx - 44, cy + 50, 408)], m)
    for u in (-28, 0, 28): cut(q, p3(cx + u, cy - 40, 410), p3(cx + u * 1.05, cy - 64, 445), 0.26, (0, -1, 0.3), waist=0.5, foot=0.8)
    return q, d

def _legs():
    def side(s):
        q, d = leg("F", s, 97, 540, 270, (536, 0.84, 0.94))
        diamond(q, p3(s * 97, 492, 333), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.15, 0.22, 0.05, frame=M["second"], fk=1.35, fdepth=0.02)
        for a, b, w in (((s * 122, 526, 335), (s * 140, 512, 286), 24), ((s * 114, 549, 330), (s * 126, 552, 292), 20)): cut(q, p3(*a), p3(*b), w / 100, (s, -0.3, 0.2))
        q, d = leg("B", s, 73, 802, 255, (765, 0.86, 1.0))
        # hip plate: charcoal octagon on the outer thigh, cyan C line, thigh diamond
        O = [(715, 226), (775, 229), (800, 251), (800, 300), (780, 330), (720, 330), (694, 305), (692, 256)]; X0 = s * 120
        pl = lambda cc, rr, e: p3(X0 + s * e, cc, rr) + V((0, 0, 0))
        bp.loft(q, [[pl(c, r, -26) for c, r in O], [pl(c, r, 0) for c, r in O], [pl(c + (747 - c) * 0.1, r + (278 - r) * 0.1, 8) for c, r in O]], M["second"])
        C = [(710, 300), (712, 264), (736, 246), (770, 249), (788, 272), (780, 298)]
        for a, b in zip(C, C[1:]): bp.bar(d, pl(*a, 9), pl(*b, 9), V((s, 0, 0)), 0.035, 0.02, M["glow"])
        diamond(q, pl(748, 300, 8), (0, 1, 0), (0, 0, 1), (s, 0, 0), 0.12, 0.19, 0.05)
    mir(side)

# ---------------------------------------------------------------- tail: fan of crystal blades round a curved root
TAIL = ((788, 240), (806, 208), (816, 174), (816, 146))
TAIL_CY = (((804, 196), (736, 116), 0, 32), ((800, 214), (745, 168), 0, 28), ((812, 172), (790, 58), -14, 34), ((815, 168), (836, 62), 14, 32), ((816, 172), (871, 92), -40, 32),
           ((816, 186), (894, 148), 44, 32), ((814, 200), (890, 205), -54, 30), ((808, 214), (866, 242), 58, 26), ((812, 182), (852, 118), 62, 28), ((812, 182), (852, 118), -62, 28))
TAIL_IN = (((806, 200), (772, 118), 10), ((812, 184), (812, 82), 0), ((815, 188), (856, 112), -20), ((815, 204), (870, 175), 24), ((808, 216), (845, 236), -30))
def _tail():
    """Fan of crystal blades radiating from a short curved stem: tips measured in the SIDE view, sideways spread from the BACK view."""
    q, d = part("Tail", p3(0, 788, 240), "Body"); pts = [p3(0, *a) for a in TAIL]; W = (0.46, 0.4, 0.34, 0.3)
    for i in range(3): bp.chunk(q, pts[i], pts[i + 1], (0, 1, 0), W[i], W[i], W[i + 1], W[i + 1], M["main"] if i % 2 else M["main2"])
    for x, r0, r1, w in ((0, 248, 345, 0.36), (24, 250, 330, 0.3), (-24, 250, 330, 0.3), (46, 252, 312, 0.26), (-46, 252, 312, 0.26)):     # rump fur under the tail (BACK view)
        wedge(q, p3(x, 800, r0), p3(x * 1.1, 822, r1), w, 0.16, (x / 60, 1, 0), M["main2"] if x else M["shade"])
    for i, k in ((0, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)):                    # indigo web between neighbouring cyan blades: one closed fan
        a, b = TAIL_CY[i], TAIL_CY[k]; tp = ((a[1][0] + b[1][0]) / 2, (a[1][1] + b[1][1]) / 2); c = p3(0, 812, 186); e = c + (p3((a[2] + b[2]) / 2, *tp) - c) * 0.72
        wedge(q, c, e, 0.42, 0.2, (1, 0, 0), M["shade"] if i % 2 else M["main2"], 0.15, 0.5)
    for r, tp, x in TAIL_IN: wedge(q, p3(0, *r), p3(x, *tp), 0.38, 0.22, (1, 0, 0), M["main2"] if x % 20 else M["shade"], 0.12, 0.4)
    for r, tp, x, w in TAIL_CY: cut(q, p3(x * 0.15, *r), p3(x, *tp), w * 1.3 / 100, (1, 0, 0.2), waist=0.42, th=0.5)
    for (r, a, x0, w0), (_, b, x1, w1) in zip(TAIL_CY[2:8], TAIL_CY[3:8]):           # second layer between the outer blades: a dense fan, not single spikes
        r2 = ((r[0] + 814) / 2, (r[1] + 180) / 2); tp = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); c = p3(0, 814, 182); e = p3(0, *tp); e = c + (e - c) * 0.86
        cut(q, p3(0, *r2), e + V(((x0 + x1) / 200, 0, 0)), (w0 + w1) / 200 * 1.25, (1, 0, 0.2), waist=0.42, th=0.5)

# ---------------------------------------------------------------- pedestal (not scored)
def _pedestal():
    R = 2.05; pt = bk.Part(f"{NAME}_Pedestal"); dk, gl = M["second"], M["glow"]
    floor = bk.stud_mat(f"{NAME}_Floor", bk.hex2lin("#2B3576"), cell=0.2, stud=0.42, contrast=0.55)
    pt.prism(32, R, 0.17, (0, 0, 0), dk); pt.prism(32, R * 1.004, 0.03, (0, 0, 0.17), gl); pt.prism(32, R, 0.06, (0, 0, 0.2), dk); pt.prism(32, R * 0.9, 0.05, (0, 0, 0.25), floor)
    for i in range(24):
        t = 2 * math.pi * (i + 0.5) / 24; r = R * 1.045
        pt.box((0.34, 0.16, 0.2), (r * math.cos(t), r * math.sin(t), 0.1), dk, (0, 0, math.degrees(t) + 90))
        if i % 2 == 0: pt.box((0.16, 0.012, 0.035), ((r + 0.081) * math.cos(t), (r + 0.081) * math.sin(t), 0.13), gl, (0, 0, math.degrees(t) + 90))
    pt.finish()
    pr = bp.FPart(f"{NAME}_Props", (0, 0, 0)); rnd = random.Random(5)
    for ang in (220, 330, 70):                                                    # crystal clusters on the rim
        t = math.radians(ang); c = V((R * 0.86 * math.cos(t), R * 0.86 * math.sin(t), FLOOR - 0.02))
        for k in range(3):
            a = t + rnd.uniform(-0.5, 0.5); o = V((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.02, 0.12); h = rnd.uniform(0.22, 0.42)
            cut(pr, c + o, c + o + V((o.x * 1.5, o.y * 1.5, h)), rnd.uniform(0.09, 0.14), (math.cos(a), math.sin(a), 0))
    for ang in (200, 270, 340):                                                   # 3 floating crystals on a dashed orbit
        t = math.radians(ang); c = V(((R + 0.22) * math.cos(t), (R + 0.22) * math.sin(t), 0.62)); diamond(pr, c, (math.sin(t), -math.cos(t), 0), (0, 0, 1), (math.cos(t), math.sin(t), 0), 0.07, 0.13, 0.05)
    for i in range(36):
        if i % 2: continue
        t = 2 * math.pi * i / 36; r = R + 0.22; box(pr, V((r * math.cos(t), r * math.sin(t), 0.5)), (0.05, 0.05, 0.02), gl)
    pr.finish()

STEPS = [("materials", _materials), ("body", _body), ("heads", _heads), ("legs", _legs), ("tail", _tail)]

def build(pedestal=True):
    bk.begin(NAME); [x.clear() for x in (M, P, D)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["main2"], M["shade"]), M["edge"], 0.01)
        if len(D[k].bm.faces): D[k].finish()
    if pedestal: _pedestal()
    return P

# ---------------------------------------------------------------- checks
WORK = os.path.join(HERE, "_work")
CALLOUTS = [(10, 532, 205, 792), (219, 532, 401, 792), (415, 532, 601, 792), (615, 532, 788, 792), (801, 532, 984, 792), (997, 532, 1207, 792), (1220, 532, 1413, 792)]
DETAILS = [(15, 27, 413, 415), (430, 27, 828, 415), (844, 27, 1243, 415), (1259, 27, 1657, 415), (15, 480, 402, 871), (419, 480, 770, 871), (786, 480, 1199, 871), (1215, 480, 1658, 871)]
def checks(out_dir, tag="v1"):
    sys.path.insert(0, WORK); import concept_tools as ct, sheetdef; importlib.reload(ct); importlib.reload(sheetdef)
    sheet = sheetdef.load(); res = ct.score_views(NAME, sheet, os.path.join(out_dir, f"score_{tag}.png"))
    import overlay; importlib.reload(overlay); overlay.overlay(NAME, p3, os.path.join(out_dir, f"overlay_{tag}.png"))
    hc = lambda k, x, y, z: tuple(Matrix.Translation(p3(*HEADS[k]["c"])) @ Matrix.Rotation(math.radians(HEADS[k]["yaw"]), 4, 'Z') @ Matrix.Scale(HEADS[k]["s"] / 100, 4) @ V((x, y, z)))
    C = hc("C", 0, -10, 0); L = hc("L", 0, -10, 0); chest = tuple(p3(0, 450, 290)); paw = tuple(p3(-105, 500, 400)); tail = tuple(p3(0, 815, 150)); spine = tuple(p3(0, 680, 200)); mid = tuple(p3(0, 640, 250))
    ct.detail_sheet(sheetdef.CONCEPT, [(C, 0, 4, 3.3, 50), (L, 80, 4, 2.6, 50), (chest, 0, 4, 2.6, 50), (paw, 0, 4, 2.4, 50), (tail, 90, 4, 3.2, 50), (spine, 90, 8, 3.6, 50), (mid, 0, 89.9, 9.5, 50)],
                    os.path.join(out_dir, f"details_{tag}.png"), size=260, boxes=CALLOUTS)
    ct.detail_sheet(sheetdef.H + "/Konzept/kristallkerberus_details.webp", [(C, 0, 4, 3.0, 50), (C, 90, 4, 3.0, 50), (L, -35, 6, 2.4, 50), (chest, 0, 4, 2.4, 50), (tuple(p3(105, 500, 350)), 0, 4, 2.6, 50),
                    (paw, 0, 10, 1.9, 50), (tuple(p3(105, 700, 250)), 90, 6, 4.0, 50), (tail, 90, 4, 3.4, 50)], os.path.join(out_dir, f"details2_{tag}.png"), size=230, boxes=DETAILS)
    ct.face_check(C, os.path.join(out_dir, f"face_{tag}.png"), dist=3.6, size=240)
    return res

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=28.0, elevation=9.0, lens=85, res=1080, margin=0.8)
    tag = os.environ.get("KK_TAG", "v1")
    if mode in ("sheet", "score", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, f"sheet_{tag}.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=420, margin=0.86))
    if mode in ("score", "all"): checks(out_dir, tag)
    if mode in ("still", "score", "all"): print(bk.render_still(os.path.join(out_dir, f"hero_{tag}.png")))
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallkerberus.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
