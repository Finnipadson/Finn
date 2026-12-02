"""Kristallhai - crystal deep-sea shark, built with the blocky-figure skills (/blockfigur) from Konzept/kristallhai_konzept.webp. Second version
(2026-12): everything measured in sheet pixels, cut crystal fins (bp.leaf), plate from the sheet.

Headless: blender -b --factory-startup --python kristallhai_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
bk.WELD = True
from mathutils import Vector

NAME = "Kristallhai"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# creature, floats over a round plate. Model faces -Y, its LEFT = +X, mirror-symmetrical (only the plate props are not).
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = pixels from the centre line (front view), y = column of the SIDE view (626 = plate centre), z = row (437 = ground)
# PARTS LIST: lip band 14 blocks, 12 upper teeth on white gum blocks, 14 lower lip blocks + blue courses, 12 lower teeth, 2 white corner arches,
#   skull of plates, 4 ridge plates, 2 brows with mark, 2 eyes (socket, blue, cyan, white core), 2 cheek plates with a diamond, 2 cheek blocks, collar,
#   tongue of 5 planks with light arcs, 6 body rings (big square on the side, small one on the bevel, blue belly), 7 dorsal crystals with dark
#   blocks between, 7 pairs of shoulder crystals, pectoral fins (6 dark plates, 8 blades), ventral fins 4 + 2 blades, tail: 2 blocks, 2 dark plates, 10 blades
bk.PRESETS["crystal"] = dict(bk.PRESETS["abyss"], bg_top=(0.004, 0.012, 0.05), bg_bottom=(0.025, 0.13, 0.28), bloom=0.35, key=(0.95, 0.97, 1.0))
PLAN = {"category": "creature", "preset": "crystal"}
COL = dict(main="#151D56", up="#323A98", edge="#4551C2", dark="#0D1238", belly="#2448C8", chin="#6478F0", white="#E6E8FF", gum="#6E74C8", tooth="#F2F8FF", tooth2="#A9D4FF", throat="#060B40", wall="#13258A")
LIGHT = 2.2
M, P, D, C, PL = {}, {}, {}, {}, {}
V = Vector

def p3(x, y, z): return V((x / 100, (y - 626) / 100, (437 - z) / 100))

def part(key, pivot, parent=None, **k):
    """Blocks + decals (glow marks: no outline, no bevel) + crystals (blue outline), all turn around the same joint."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent), **k)
    D[key] = bp.FPart(f"{NAME}_{key}_Print", p3(*pivot), q, outline=False, bevel=False); C[key] = bp.FPart(f"{NAME}_{key}_Crystal", p3(*pivot), q, bevel=False); return q, D[key], C[key]

def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.45) for k in COL}, ink=bk.stud_mat(f"{NAME}_Core", h("#04061A"), studs=False, rough=0.9))
    for k in ("ink", "throat", "main", "up", "dark", "belly"): bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.0 if k in ("ink", "throat") else 0.05      # no grey shine at flat angles
    def glow(k, col, e, base):
        m = M[k] = bk.glow_mat(f"{NAME}_{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1)
    for k in ("glow",) + tuple(f"ring{i}" for i in range(8)): glow(k, (0.02, 0.8, 1.0), 1.2, (0.0, 0.03, 0.05))
    glow("glow2", (0.0, 0.42, 0.95), 0.8, (0.0, 0.03, 0.05)); glow("eye", (0.03, 0.8, 1.0), 1.7, (0.0, 0.03, 0.05)); glow("core", (0.75, 1.0, 1.0), 1.6, (0.3, 0.4, 0.4)); glow("halo", (0.0, 0.12, 0.95), 0.9, (0.0, 0.03, 0.3))
    glow("rim", (0.0, 0.7, 1.0), 0.85, (0.0, 0.36, 0.5)); glow("mid2", (0.0, 0.26, 1.0), 0.6, (0.0, 0.2, 0.65)); glow("mid", (0.0, 0.13, 1.0), 0.55, (0.0, 0.1, 0.6)); glow("deep2", (0.0, 0.06, 0.85), 0.5, (0.0, 0.05, 0.5)); glow("deep", (0.0, 0.02, 0.55), 0.45, (0.0, 0.015, 0.32)); glow("pale", (0.4, 0.95, 1.0), 0.8, (0.35, 0.65, 0.7))
    glow("tongue", (0.0, 0.05, 0.85), 0.5, (0.0, 0.04, 0.5)); glow("tongue2", (0.0, 0.1, 1.0), 0.55, (0.0, 0.07, 0.55))

# ---------------------------------------------------------------- shared shapes
loft = bp.loft
def leaf(q, base, tip, w, n, th, bend=0.0, **k): bp.leaf(q, p3(*base), p3(*tip), w / 100, n, th / 100, M, bend=-bend if abs(n[0]) > 0.9 else bend, **k)
def plate(q, quad, x0, x1, mat, s=1):
    """Plate on the flank: 4 side-view points (y, z), from x0 to x1 (number or 4 numbers)."""
    f = lambda x: [p3(s * (x[i] if isinstance(x, tuple) else x), *a) for i, a in enumerate(quad)]; bp.hexa(q, f(x0), f(x1), mat); return f(x1)
def mark(q, f, w, h, mat, out, lift=0.006, at=(0.5, 0.5)):
    """Printed glow parallelogram on a 4-corner face: w along edge 0-1, h along edge 0-3 (pixels)."""
    a, b, c, d = [V(x) for x in f]; u, v = (b - a) + (c - d), (d - a) + (c - b); n = u.cross(v).normalized(); n = n if n.dot(V(out)) > 0 else -n
    u, v = u.normalized() * w / 200, v.normalized() * h / 200; o = a * (1 - at[0]) * (1 - at[1]) + b * at[0] * (1 - at[1]) + c * at[0] * at[1] + d * (1 - at[0]) * at[1] + n * lift
    q4 = [o + u * x + v * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(q, [x - n * 0.012 for x in q4], [x + n * 0.004 for x in q4], mat)

# ---------------------------------------------------------------- body
BODY = ((515, 118, 284, 86), (550, 126, 286, 84), (598, 138, 279, 77), (645, 147, 269, 69), (690, 155, 261, 59), (732, 163, 249, 47), (772, 172, 239, 35), (806, 181, 226, 24))      # y, top row, bottom row, half width
SEC = ((1, -0.26), (1, 0.28), (0.7, 0.8), (0.26, 1), (-0.26, 1), (-0.7, 0.8), (-1, 0.28), (-1, -0.26), (-0.72, -0.76), (-0.27, -1), (0.27, -1), (0.72, -0.76))      # cross-section, 12 corners
def prof(y):
    for a, b in zip(BODY, BODY[1:]):
        if y <= b[0]: t = max(0.0, (y - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return BODY[-1][1:]
def ring(y, j, k=1.0, e=0.0, cut=0.0):
    """Corner j of the body at column y: k = scale, e = extra pixels, cut = 0..1 towards the next corner."""
    t, b, w = prof(y); (x0, z0), (x1, z1) = SEC[j % 12], SEC[(j + 1) % 12]; x, z = x0 + (x1 - x0) * cut, z0 + (z1 - z0) * cut
    return p3(x * (w * k + e), y - 15 * (w / 84) * (1 - abs(x)), (t + b) / 2 - z * ((b - t) / 2 * k + e))
def course(key, i, y0, y1, big, small):
    """Armour ring: 12 chamfered blocks; big square on the side, small one on the bevel, blue belly."""
    q, d = P[key], D[key]
    for j in range(12):
        m = M["belly"] if j > 6 else M["main"] if j in (0, 6, 3) else M["up"]; g = 0.012
        A = [ring(y0, j, 0.93, 0, g), ring(y1, j, 0.93, 0, g), ring(y1, j, 0.93, 0, 1 - g), ring(y0, j, 0.93, 0, 1 - g)]; bp.hexa(q, [ring(y0, j, 0.8, 0, g), ring(y1, j, 0.8, 0, g), ring(y1, j, 0.8, 0, 1 - g), ring(y0, j, 0.8, 0, 1 - g)], A, m)
        F = [ring(y0 + 4, j, 1, 1.5, 0.06), ring(y1 - 4, j, 1, 1.5, 0.06), ring(y1 - 4, j, 1, 1.5, 0.94), ring(y0 + 4, j, 1, 1.5, 0.94)]; bp.hexa(q, A, F, m)
        o = sum(F, V()) / 4 - p3(0, (y0 + y1) / 2, sum(prof((y0 + y1) / 2)[:2]) / 2)
        if j in (0, 6): mark(d, F, big, big * 1.12, M[f"ring{i}"], o)
        if j in (1, 5): mark(d, F, small, small, M[f"ring{i}"], o)
        if j in (7, 11): mark(d, F, small * 0.8, small * 0.9, M["glow2"], o, at=(0.5, 0.4 if j == 7 else 0.6))
def core(key, ys): loft(P[key], [[ring(y, j, 0.84) for j in range(12)] for y in ys], M["ink"])

def _body():
    part("Body", (0, 575, 206)); part("Body2", (0, 648, 207), "Body"); part("Tail1", (0, 694, 207), "Body2"); part("Tail2", (0, 774, 205), "Tail1"); part("Tail3", (0, 806, 203), "Tail2"); part("Fluke", (0, 836, 187), "Tail3")
    for key, i, y0, y1, a, b in (("Body", 1, 553, 597, 20, 17), ("Body", 2, 603, 645, 20, 16), ("Body2", 3, 652, 691, 19, 15), ("Tail1", 4, 698, 733, 17, 13), ("Tail1", 5, 739, 771, 14.5, 11), ("Tail2", 6, 777, 805, 10, 8)): course(key, i, y0, y1, a, b)
    for j in range(12):                                                  # collar behind the head: staggered dark blocks
        for y0, y1, e, m in ((520, 533, 1.5, "main" if j % 2 else "up"), (533, 548, -1.5, "up" if j % 2 else "main")):
            m = "belly" if j in (8, 9, 10) else "dark" if j > 6 and m == "up" else m
            F = [ring(y0 + 1.5, j, 1, e, 0.05), ring(y1 - 1.5, j, 1, e, 0.05), ring(y1 - 1.5, j, 1, e, 0.95), ring(y0 + 1.5, j, 1, e, 0.95)]; bp.hexa(P["Body"], [ring(y0, j, 0.8, 0, 0.01), ring(y1, j, 0.8, 0, 0.01), ring(y1, j, 0.8, 0, 0.99), ring(y0, j, 0.8, 0, 0.99)], F, M[m])
            if y0 == 533 and j in (0, 1, 5, 6): mark(D["Body"], F, 6.5, 9, M["glow"], sum(F, V()) / 4 - p3(0, 535, 203))
    core("Body", (505, 550, 598, 646)); core("Body2", (644, 694)); core("Tail1", (692, 732, 774)); core("Tail2", (772, 808))
    X = (1, 0, 0)
    # dorsal crystals (middle) with dark blocks between them
    for key, b, t, w, th, bend in (("Body", (0, 503, 122), (0, 509, 85), 22, 8, -0.05), ("Body", (0, 524, 124), (0, 551, 53), 40, 11, -0.06), ("Body", (0, 583, 138), (0, 641, 21), 72, 14, -0.075), ("Body2", (0, 653, 150), (0, 694, 78), 48, 11, -0.08),
                                   ("Tail1", (0, 701, 162), (0, 732, 110), 36, 9, -0.08), ("Tail1", (0, 744, 171), (0, 763, 133), 26, 7, -0.08), ("Tail2", (0, 772, 178), (0, 783, 144), 18, 6, -0.08)):
        leaf(C[key], b, t, w, X, th, bend=bend, rim=0.17 if w > 30 else 0.2)
    for s in (1, -1):
        for key, b, t, w, th in (("Body", (9, 562, 134), (12, 596, 87), 18, 5), ("Body", (11, 606, 140), (13, 633, 94), 18, 5), ("Body", (9, 540, 126), (12, 560, 92), 13, 4), ("Body2", (8, 670, 152), (9, 684, 119), 12, 4), ("Tail1", (7, 716, 164), (8, 724, 138), 9, 3.5)):
            leaf(C[key], (s * b[0], *b[1:]), (s * t[0], *t[1:]), w, (s, 0, 0.1), th, bend=-0.05 * s, pale=True)
        for key, y0, y1, z0, z1, x0, x1 in (("Body", 509, 533, 112, 127, 0.3, 17), ("Body", 534, 548, 119, 130, 8, 27), ("Body", 572, 603, 122, 140, 12, 30), ("Body", 606, 628, 136, 146, 0.3, 17), ("Body2", 634, 646, 138, 148, 0.3, 13), ("Body2", 654, 682, 142, 156, 9, 20),
                                            ("Tail1", 696, 716, 152, 163, 7, 16), ("Tail1", 738, 752, 162, 170, 0.3, 11), ("Tail2", 776, 790, 170, 179, 0.3, 9)):
            plate(P[key], ((y0, z1 + 3), (y1, z1 + 6), (y1 - 2, z0 + 5), (y0 + 4, z0)), x0, x1, M["main"], s)
        # shoulder crystals: fan over the collar, seen from the front and the back
        for b, t, w, th in (((28, 549, 120), (45, 562, 66), 25, 8), ((36, 541, 122), (40, 543, 92), 13, 5), ((50, 546, 130), (62, 560, 88), 19, 7), ((70, 545, 150), (91, 556, 107), 25, 8), ((80, 536, 166), (100, 551, 144), 16, 5), ((83, 535, 186), (102, 549, 168), 13, 4.5), ((83, 535, 204), (99, 548, 188), 12, 4.5)):
            leaf(C["Body"], (s * b[0], *b[1:]), (s * t[0], *t[1:]), w, (-s * 0.2, -1, 0.25) if b[2] < 140 else (s * 0.7, -0.8, 0.5), th, bend=0.06 * s, pale=w < 16)
        leaf(C["Tail1"], (s * 14, 706, 254), (s * 24, 728, 292), 13, (s, 0.2, 0.2), 4, bend=0.05 * s)
        for x, y, z, a in ((30, 560, 283, 22), (46, 540, 275, 20), (18, 590, 280, 19), (40, 610, 268, 17)): leaf(C["Body"], (s * x, y, z - 6), (s * x * 1.15, y + a, z + 10), a * 0.65, (s * 0.5, 0, -1), 4)       # loose crystal scales under the belly
        leaf(C["Tail1"], (s * 9, 733, 238), (s * 11, 768, 261), 15, (s, 0, 0), 4, pale=True)
    for key, b, t, w, th, bend in (("Tail1", (0, 735, 246), (0, 816, 287), 34, 9, 0.07), ("Tail1", (0, 724, 250), (0, 767, 283), 18, 7, 0.06), ("Tail1", (0, 758, 238), (0, 797, 254), 17, 7, 0.05), ("Body2", (0, 684, 256), (0, 711, 281), 19, 7, 0.06)): leaf(C[key], b, t, w, X, th, bend=bend)

# ---------------------------------------------------------------- head
SK = ((366, 26, 143, 160), (388, 31, 133, 160), (412, 37, 125, 161), (440, 51, 119, 166), (472, 73, 115, 178), (486, 84, 115, 187), (500, 87, 115, 197), (524, 87, 117, 206))      # y, half width, top row, base row
SH = ((1, 0), (0.99, 0.42), (0.82, 0.85), (0.3, 1.0), (-0.3, 1.0), (-0.82, 0.85), (-0.99, 0.42), (-1, 0))
def sk(y, j, k=1.0, e=0.0, cut=0.0):
    for p, q in zip(SK, SK[1:]):
        if y <= q[0]: t = max(0.0, (y - p[0]) / (q[0] - p[0])); w, top, base = [p[i] + (q[i] - p[i]) * t for i in (1, 2, 3)]; break
    else: _, w, top, base = SK[-1]
    (x0, z0), (x1, z1) = SH[j], SH[min(j + 1, 7)]; x, z = x0 + (x1 - x0) * cut, z0 + (z1 - z0) * cut; return p3(x * (w * k + e), y, base - z * ((base - top) * k + e))
def sx(y, z):
    """Half width of the skull at side-view point (y, z)."""
    h = (437 - z) / 100
    for j in range(3):
        a, b = sk(y, j), sk(y, j + 1)
        if a.z <= h <= b.z: return 100 * (a.x + (b.x - a.x) * (h - a.z) / max(b.z - a.z, 1e-6))
    return 100 * (sk(y, 0).x if h < sk(y, 0).z else sk(y, 3).x)
UP = ((0, 355, 155), (26, 358, 155), (48, 371, 156), (62, 391, 157), (71, 415, 159), (77, 440, 163), (82, 465, 172), (85, 492, 187))            # lip band
LO = ((0, 374, 290), (24, 377, 289), (44, 388, 286), (56, 405, 279), (64, 425, 269), (70, 445, 258), (76, 465, 246), (80, 481, 233))            # lower lip
def arc(pts, n): return bp.resample([V((-x, y, z)) for x, y, z in pts[:0:-1]] + [V(p) for p in pts], n)
def at_(path, u):
    """Point and direction of a path (pixels) at fraction u of its length."""
    f = bp.polyline(path); return f(u), (f(min(u + 0.01, 1)) - f(max(u - 0.01, 0))).normalized()
def outward(p, u): n = V((u.y, -u.x, 0)).normalized(); return n if n.dot(V((p.x, p.y - 470, 0))) > 0 else -n
def blocks(q, path, w, t, mat, gap=0.5, ch=0.12):
    """Row of chamfered blocks along a lip: w = height, t = depth."""
    for a, b in zip(path, path[1:]):
        u = b - a; e = u.normalized() * gap; bp.chunk(q, p3(*(a + e)), p3(*(b - e)), outward((a + b) / 2, u), w / 100, t / 100, w / 100, t / 100, mat, ch=ch)
def tooth(q, c, u, d, r, l):
    """Four-sided point with a ridge in front."""
    u, d = V((u.x, u.y, 0)).normalized(), V(d).normalized(); w = u.cross(d).normalized(); r, l = r / 100, l / 100; b = [c + u * r, c + w * r * 0.95, c - u * r, c - w * r * 0.95]
    loft(q, [[c + (x - c) * 0.8 - d * 0.04 for x in b], b, [c + d * l + (x - c) * 0.03 for x in b]], lambda j: M["tooth" if j in (0, 3) else "tooth2"])

def _head():
    h, d, c = part("Head", (0, 522, 200), "Body"); up = arc(UP, 14)
    for i, (a, b) in enumerate(zip(SK, SK[1:])):
        for j in range(7):
            y0, y1 = a[0] + 0.5, b[0] - 0.5; g = 0.02; m = M["main"] if j in (0, 1, 5, 6) or (i + j) % 2 else M["up"]
            bp.hexa(h, [sk(y0, j, 0.82, 0, g), sk(y0, j, 0.82, 0, 1 - g), sk(y1, j, 0.82, 0, 1 - g), sk(y1, j, 0.82, 0, g)], [sk(y0, j, 1, 0, g), sk(y0, j, 1, 0, 1 - g), sk(y1, j, 1, 1.2, 1 - g), sk(y1, j, 1, 1.2, g)], m)
    loft(h, [[sk(y, j, 0.9) for j in range(8)] for y in (367, 388, 412, 440, 472, 486, 500, 524)], M["ink"])
    blocks(h, up, 20, 21, M["main"])
    for i, (a, b) in enumerate(zip(up, up[1:])):                         # shelf between lip and skull: one stone per lip block
        e = (b - a).normalized() * 0.7; a, b, hh = a + e, b - e, 2.5 * (i % 2)
        i2 = lambda p, k, z: p3(p.x * k, p.y + (470 - p.y) * 0.22, p.z + z); o2 = lambda p, z: p3(p.x * 0.97, p.y + 3, p.z + z)
        if max(a.y, b.y) < 462: bp.hexa(h, [o2(a, -4), o2(b, -4), i2(b, 0.62, -4), i2(a, 0.62, -4)], [o2(a, -10 - hh), o2(b, -10 - hh), i2(b, 0.62, -12 - hh), i2(a, 0.62, -12 - hh)], M["up" if i % 2 else "main"])
    # gum blocks + teeth
    gum = [V((p.x * 0.985, p.y + 1.5, p.z + 17)) for p in arc(UP, 60)]; blocks(h, [V((p.x * 0.96, p.y + 4, p.z - 1)) for p in gum[6:55:4]], 14, 11, M["gum"], gap=0)
    for i in range(12):
        p, t = at_(gum, 0.5 + (i - 5.5) * 0.0715); n = outward(p, t); e = t * 8.6; k = 1 - 0.012 * abs(i - 5.5)
        bp.chunk(h, p3(*(p - e)), p3(*(p + e)), n, 0.19 * k, 0.17, 0.19 * k, 0.17, M["white"], ch=0.16); tooth(h, p3(*(p + V((0, 0, 8.5)))), t, (n.x * 0.1, n.y * 0.1, -1), 9.8 * k, 24)
    # ridge plates from the nose over the skull
    for (y0, a0, t0), (y1, a1, t1), x, m in (((374, 151, 141), (398, 142, 130), 24, "up"), ((386, 142, 133), (434, 130, 118), 22, "up"), ((418, 130, 119), (480, 122, 106), 21, "main"), ((474, 124, 113), (516, 122, 110), 23, "up")):
        T = [p3(-x + 2, y0 + 2, t0), p3(x - 2, y0 + 2, t0), p3(x - 1, y1, t1), p3(-x + 1, y1, t1)]; bp.hexa(h, [p3(-x, y0, a0), p3(x, y0, a0), p3(x, y1, a1), p3(-x, y1, a1)], T, M[m])
        if y0 < 400: [mark(d, T, 4, 5, M["glow2"], (0, 0, 1), at=(0.5 + s * 0.3, 0.3)) for s in (1, -1)]
    for s in (1, -1):
        m3 = lambda x, y, z: p3(s * x, y, z)
        # brow: heavy plate, low at the nose, high at the back, stands out over the eye
        A = [m3(24, 394, 137), m3(45, 408, 132), m3(80, 476, 119), m3(46, 476, 117)]; B = [m3(24, 398, 126), m3(42, 412, 120), m3(76, 477, 106), m3(42, 477, 102)]; bp.hexa(h, A, B, M["up"]); mark(d, B, 8, 16, M["glow2"], (0, 0, 1), at=(0.55, 0.45))
        bp.hexa(h, [m3(32, 388, 147), m3(48, 396, 149), m3(48, 412, 148), m3(36, 408, 146)], [m3(31, 390, 138), m3(44, 398, 142), m3(44, 411, 142), m3(34, 408, 136)], M["main"])
        # eye on the slanted cheek: socket, blue halo, cyan wedge, white core
        E = ((417, 154), (443, 138), (471, 127), (466, 150), (447, 157)); O = (448, 145); n = (m3(sx(470, 145), 470, 145) - m3(sx(424, 145), 424, 145)).cross(V((0, 0, 1))); n = (n if n.x * s > 0 else -n).normalized()
        for mat, kk, o, q, dy in (("ink", 1.28, 1.0, h, 0), ("halo", 1.12, 2.6, d, 3), ("eye", 0.88, 4.2, d, 0), ("core", 0.45, 5.4, d, 1)):
            pts = [(O[0] + dy + (y - O[0]) * kk, O[1] + (z - O[1]) * kk) for y, z in E]; f = [m3(sx(y, z), y, z) + n * o / 100 for y, z in pts]; loft(q, [[x - n * 0.07 for x in f], f], M[mat])
        # cheek: plate with a diamond, block with a small square, plates behind the eye
        plate(h, ((470, 172), (494, 152), (521, 155), (517, 182)), 72, (86, 90, 94, 94), M["main"], s)
        dm = [m3(x, y, z) for x, y, z in ((90.0, 481, 169), (92.6, 498, 160), (95.2, 513, 167), (93.2, 496, 177))]; loft(d, [[x - V((s * 0.03, 0, 0)) for x in dm], [x + V((s * 0.012, 0, 0)) for x in dm]], M["glow"])
        f = plate(h, ((493, 186), (522, 178), (527, 206), (497, 210)), 72, (93, 95, 95, 92), M["main"], s); mark(d, f, 9, 9, M["glow"], (s, 0, 0), at=(0.6, 0.42))
        plate(h, ((474, 150), (488, 133), (493, 150), (478, 160)), 62, (79, 87, 89, 83), M["main"], s)
        bp.hexa(h, [m3(58, 480, 128), m3(84, 482, 146), m3(88, 514, 147), m3(60, 506, 126)], [m3(60, 482, 117), m3(86, 486, 136), m3(91, 512, 139), m3(62, 504, 117)], M["up"])
        # white corner of the mouth + the two small white blocks behind it
        bp.chunk(h, m3(82, 462, 188), m3(84, 487, 205), (s, 0, 0), 0.2, 0.2, 0.25, 0.22, M["white"], ch=0.16); bp.chunk(h, m3(84, 486, 201), m3(81, 482, 243), (s, 0, 0), 0.25, 0.22, 0.24, 0.2, M["white"], ch=0.16)
        plate(h, ((496, 215), (512, 209), (514, 221), (498, 229)), 70, 89, M["white"], s); plate(h, ((513, 209), (523, 205), (523, 215), (515, 221)), 70, 88, M["white"], s)
        # walls of the throat
        plate(h, ((437, 172), (492, 180), (492, 246), (440, 250)), 56, 72, M["throat"], s); plate(h, ((427, 168), (437, 170), (441, 250), (431, 254)), 54, 62, M["wall"], s)
    bp.hexa(h, [p3(-74, 490, 205), p3(74, 490, 205), p3(40, 372, 168), p3(-40, 372, 168)], [p3(-74, 490, 180), p3(74, 490, 180), p3(40, 372, 158), p3(-40, 372, 158)], M["throat"]); h.box((1.5, 0.1, 0.8), p3(0, 492, 218), M["throat"])

def _jaw():
    j, d, c = part("Jaw", (0, 497, 214), "Head"); blocks(j, arc(LO, 14), 19, 19, M["white"], ch=0.14)
    blocks(j, [V((p.x * 0.95, p.y + 5, p.z + 14)) for p in arc(LO, 14)], 17, 18, M["chin"], ch=0.16)
    fine = arc(LO, 60); blocks(j, [V((p.x * 0.95, p.y + 4, p.z - 5)) for p in fine[4:57:4]], 12, 11, M["gum"], gap=0)
    for i in range(12):
        p, t = at_(fine, 0.5 + (i - 5.5) * 0.073); n = outward(p, t); tooth(j, p3(*(p + V((0, 0, -9)) - n)), t, (n.x * 0.06, n.y * 0.06, 1), 11.0, 29 - 0.5 * abs(i - 5.5))
    CH = ((386, 40, 290, 305), (410, 57, 278, 308), (436, 67, 264, 303), (462, 75, 250, 296), (490, 80, 236, 290), (520, 82, 222, 284))                  # underside: blue plates, lighter towards the throat
    def f(i, k, s=1.0): y, w, t, b = CH[i]; return p3(w * s * (1, 0.86, 0.45, -0.45, -0.86, -1)[k], y, t + (b - t) * s * (0, 0.62, 1, 1, 0.62, 0)[k])
    for i in range(5):
        for k in range(5):
            m = M["chin" if i == 0 else "mid2" if (i, k) in ((3, 0), (3, 4)) else "mid" if k in (0, 4) and i in (1, 2) or (i, k) in ((2, 1), (2, 3)) else "belly"]
            bp.hexa(j, [f(i, k, 0.82), f(i, k + 1, 0.82), f(i + 1, k + 1, 0.82), f(i + 1, k, 0.82)], [f(i, k), f(i, k + 1), f(i + 1, k + 1, 0.975), f(i + 1, k, 0.975)], m)
    loft(j, [[f(i, k, 0.86) for k in range(6)] for i in range(6)], M["ink"])
    # tongue: 5 planks, a trough that rises to the throat, light arcs
    U = lambda x, y, o=0: p3(x, y, 288 - (y - 388) * 0.54 - 11 * (x / 60) ** 2 - o); W = lambda y: 34 + 30 * min(1, (y - 388) / 60)
    for i in range(5):
        a, b = -1 + 0.4 * i + 0.01, -1 + 0.4 * (i + 1) - 0.01
        for y0, y1 in ((388, 436), (436, 488)): bp.hexa(j, [U(a * W(y0), y0, -14), U(b * W(y0), y0, -14), U(b * W(y1), y1, -14), U(a * W(y1), y1, -14)], [U(a * W(y0), y0), U(b * W(y0), y0), U(b * W(y1), y1), U(a * W(y1), y1)], M["tongue" if i % 2 == 0 else "tongue2"])
    for y, a, b in ((414, -0.62, 0.62), (436, -0.95, -0.5), (436, 0.5, 0.95), (452, -0.9, -0.55), (452, 0.55, 0.9)):
        n = 6 if b - a > 1 else 2; X = [a + (b - a) * k / n for k in range(n + 1)]
        for x0, x1 in zip(X, X[1:]): bp.bar(d, U(x0 * W(y), y - 6 * (1 - x0 * x0), 0.7), U(x1 * W(y), y - 6 * (1 - x1 * x1), 0.7), (0, -0.47, 0.88), 0.028, 0.02, M["glow"])

# ---------------------------------------------------------------- fins
def _pectoral():
    for s, side in ((1, "L"), (-1, "R")):
        q, d, c = part(f"Fin{side}", (s * 74, 548, 240), "Body"); m = lambda p: p3(s * p[0], p[1], p[2])
        n = (m((167, 709, 330)) - m((98, 592, 262))).cross(m((126, 658, 247)) - m((98, 590, 242))).normalized(); n = n if n.x * s > 0 else -n
        for b, t, w, th, o, be, pale in (((92, 580, 256), (174, 711, 338), 54, 9, 0, 0.05, 0), ((96, 584, 250), (157, 667, 273), 27, 7, 0.5, 0.03, 0), ((92, 576, 240), (144, 660, 249), 21, 6, 1, 0.02, 0), ((88, 566, 232), (119, 632, 232), 16, 5, 1, 0.0, 1),
                                         ((88, 564, 258), (126, 635, 322), 30, 7, -1, 0.05, 0), ((82, 552, 254), (106, 585, 301), 22, 6, -1, 0.05, 0), ((102, 578, 258), (128, 622, 296), 19, 8, 9, 0.0, 1), ((106, 596, 250), (142, 654, 270), 14, 6, 9, 0.0, 1)):
            bp.leaf(c, m(b) + n * o / 100, m(t) + n * o * 0.6 / 100, w / 100, n, th / 100, M, bend=-be * s, pale=bool(pale), rim=0.17)
        for a, b, w, t, o, mt, k in (((72, 530, 240), (90, 562, 246), 34, 26, 2, "main", 0), ((88, 556, 246), (108, 588, 260), 27, 20, 6, "up", 1), ((84, 552, 232), (104, 590, 240), 17, 18, 6, "up", 1), ((104, 590, 243), (116, 614, 249), 14, 13, 5, "main", 0),
                                     ((78, 540, 258), (92, 560, 268), 17, 15, 0, "main", 0), ((104, 584, 262), (116, 604, 275), 17, 13, 1, "main", 0)):
            A, B = m(a) + n * o / 100, m(b) + n * o / 100; bp.chunk(q, A, B, n, w / 100, t / 100, w * 0.86 / 100, t * 0.85 / 100, M[mt], ch=0.16)
            if k: e = (B - A).normalized(); r = e.cross(n); o2 = (A + B) / 2 + n * (t * 0.925 / 200 + 0.004); qd = [o2 + e * x * 0.05 + r * y * 0.032 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(d, [x - n * 0.015 for x in qd], [x + n * 0.004 for x in qd], M["glow"])

def _tail():
    q, d = P["Tail3"], D["Tail3"]; X = (1, 0, 0)
    bp.chunk(q, p3(0, 805, 203), p3(0, 835, 187), X, 0.54, 0.4, 0.5, 0.36, M["main"], ch=0.26); bp.chunk(q, p3(0, 798, 206), p3(0, 846, 182), X, 0.36, 0.28, 0.34, 0.26, M["ink"], ch=0.26)
    q2, d2, c2 = P["Fluke"], D["Fluke"], C["Fluke"]; bp.chunk(q2, p3(0, 839, 185), p3(0, 866, 168), X, 0.46, 0.35, 0.42, 0.31, M["main"], ch=0.26)
    for s in (1, -1):
        e, r = V((0, 0.88, 0.47)), V((0, -0.47, 0.88))
        def sq(dd, y, z, x, w, h, mt):
            f = [p3(s * x, y, z) + e * a * w / 200 + r * b * h / 200 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = V((s * 0.01, 0, 0)); bp.hexa(dd, [p - o * 2 for p in f], [p + o for p in f], M[mt])
        sq(d, 820, 195, 19.2, 10, 17, "ring7"); sq(d2, 852.5, 176.5, 16.7, 10, 17, "ring7")
        plate(q2, ((838, 200), (866, 192), (874, 214), (882, 246)), 1, (14, 14, 12, 9), M["main"], s); plate(q2, ((842, 152), (864, 144), (878, 116), (858, 130)), 1, (14, 14, 9, 12), M["main"], s)
        for y, z, x in ((856, 212, 13.6), (864, 223, 12.6), (862, 136, 12.6)): sq(d2, y, z, x, 5, 7, "glow")
    for b, t, w, th, be in (((0, 850, 166), (0, 936, 46), 66, 11, -0.06), ((0, 832, 166), (0, 863, 89), 25, 9, -0.05), ((0, 822, 170), (0, 840, 117), 16, 7, -0.05), ((0, 858, 172), (0, 928, 122), 32, 9, -0.04), ((0, 856, 180), (0, 910, 172), 22, 8, -0.04),
                            ((0, 846, 198), (0, 924, 315), 60, 11, 0.06), ((0, 832, 204), (0, 862, 276), 25, 9, 0.05), ((0, 824, 206), (0, 842, 254), 15, 7, 0.05), ((0, 862, 196), (0, 917, 254), 27, 9, 0.04), ((0, 860, 190), (0, 915, 219), 22, 8, 0.04)): leaf(c2, b, t, w, X, th, bend=be, rim=0.17)

STEPS = [("materials", _materials), ("body", _body), ("head", _head), ("jaw", _jaw), ("pectoral fins", _pectoral), ("tail", _tail)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    blue = bk.glow_mat(f"{NAME}_CrystalOutline", (0.0, 0.035, 0.3), 1.0); blue.use_backface_culling = True
    for k in list(P):                                          # dict order = parents first
        bp.finish_edges(P[k], (M["main"], M["up"], M["dark"]), M["edge"])
        for x in (D, C):
            if len(x[k].bm.faces): x[k].finish()
        if getattr(C[k], "obj", None): C[k].obj.data.materials[-1] = blue
    PL.update(plates.tide_shrine(NAME, 1.78)); return P

FRAMES, HIT = 180, 104
def animate(wild=0.5, frames=FRAMES):
    """6 s loop: swims calmly (body wave head -> tail, fins row), rears up with the jaws wide open, snaps shut at HIT - light runs from the head to the tail fin,
    the plate answers with a wave of slabs and flying crystal splinters."""
    c, L, H = bk.controller(NAME, wild), frames, HIT; r = math.radians
    rot = lambda k, ax, keys, idle: bk.drive_keys(P[k].obj, "rotation_euler", ax, 0.0, [(f, r(v)) for f, v in keys], c, idle=(r(idle[0]), idle[1], idle[2], L))
    none = [(1, 0), (2, 0)]; b = P["Body"].obj                                                        # + around X = nose down / jaw open
    bk.drive_keys(b, "location", 2, b.location[2], [(H - 44, 0), (H - 12, 0.2), (H - 6, 0.2), (H + 1, 0.08), (H + 18, 0.2), (H + 62, 0)], c, idle=(0.045, 1, 0, L))
    bk.drive_keys(b, "location", 1, b.location[1], [(H - 44, 0), (H - 12, 0.16), (H - 5, 0.18), (H + 1, -0.22), (H + 12, -0.18), (H + 56, 0)], c)
    rot("Body", 0, [(H - 44, 0), (H - 12, -9), (H - 6, -9), (H + 1, 3), (H + 18, -2), (H + 60, 0)], (1.2, 1, 1.4)); rot("Body", 1, none, (1.8, 1, 0.6)); rot("Body", 2, none, (2.4, 3, 0))
    for i, (k, a) in enumerate((("Body2", 3.5), ("Tail1", 5.5), ("Tail2", 7.0), ("Tail3", 8.0), ("Fluke", 9.0))):
        rot(k, 2, none, (a, 3, -0.8 - 0.55 * i)); d = 2 * i; rot(k, 0, [(H - 40, 0), (H - 12 + d, -2), (H - 5 + d, -2), (H + 3 + d, 3), (H + 18 + d, -1), (H + 50, 0)], (0.5, 1, 0.5 * i))
    rot("Head", 0, [(H - 40, 0), (H - 12, -6), (H - 6, -6), (H, 4), (H + 14, 0)], (1.0, 1, 2.0)); rot("Head", 2, none, (1.8, 3, 1.2))
    rot("Jaw", 0, [(H - 38, 0), (H - 10, 8), (H - 5, 8), (H, -32), (H + 9, -30), (H + 42, 0)], (2.0, 2, 0.5))
    for k, s in (("FinL", -1), ("FinR", 1)):
        bk.drive_keys(P[k].obj, "rotation_euler", 1, s * 0.07, [(H - 44, 0), (H - 12, s * 0.34), (H - 5, s * 0.34), (H + 3, s * 0.02), (H + 20, s * 0.26), (H + 64, 0)], c, idle=(s * 0.08, 2, 0, L)); rot(k, 0, none, (3.0, 2, -1.4))
    for i in range(1, 8): a = H + 1 + 3 * i; plates.glow_keys(M[f"ring{i}"], [(a - 5, 0), (a + 3, 1.6), (a + 12, 0.9), (a + 34, 0)], c, 0.15, idle=(0.22, 3, -0.6 * i, L))
    for k, v, u in (("eye", 1.0, 0.15), ("halo", 0.7, 0.1), ("glow", 0.8, 0.15), ("rim", 0.45, 0.1), ("mid2", 0.4, 0.12), ("mid", 0.3, 0.1), ("pale", 0.4, 0.0)): plates.glow_keys(M[k], [(H - 30, 0), (H - 6, 0.4 * v), (H + 3, v), (H + 16, 0.6 * v), (H + 46, 0)], c, u, idle=(0.08, 3, 0.4, L))
    return plates.animate_tide_shrine(PL, c, L, H, bite=p3(0, 395, 215))

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=48.0, elevation=9.0, lens=85, res=1080, margin=0.78)
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.92))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate(); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FRAMES; sc.frame_set(1)
    if mode in ("clip", "all"): stage_clip(); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallhai.blend")); print("BLEND saved")

def stage_clip(res=1080):
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=48.0, elevation=11.0, lens=85, res=res, margin=0.76)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
