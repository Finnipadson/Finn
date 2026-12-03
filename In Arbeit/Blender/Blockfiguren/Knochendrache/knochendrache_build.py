"""Knochendrache - undead bone dragon, built with the blocky-figure skills (/blockfigur) from Konzept/knochendrache_konzept.webp (views) and
Konzept/knochendrache_details.webp (8 close-ups). Everything is measured in sheet pixels.

Headless: blender -b --factory-startup --python knochendrache_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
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
from mathutils.geometry import delaunay_2d_cdt

NAME = "Knochendrache"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# boss, four planted legs, torn wings spread, mouth open, round graveyard plate. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = column of the FRONT view - 248, y = column of the SIDE view (735 = plate centre), z = row (407 = floor)
# PARTS LIST  head: skull with 2 nostrils, 2 black sockets with green eyes, brow bones, cheekbones with back bar, 2 upper fangs + 4 front + 4 per side, 2 lower fangs + 2 front + 3 per side,
#   green throat, chin spike, dark V crown with 2 crystals + 2 dark spikes, 2 big horns (5 pieces), 2 small horns (3), 2 cheek spikes per side
#   neck: 5 throat plates, 5 back shells, 4 dark spine plates with spikes;  chest: breastplate, 2 collarbones, 3 ribs per side, crystal heart, torn banner with trident
#   shoulder: roofed frame with skull relief, 3 crystals, shard, spike block;  flank: 5 ribs per side, vertebrae, 2 back spikes;  hip: octagon shield with roof, 2 crystals
#   front leg: bone, cuff with 3 bands, upright plate, 2 thorns, 3 crystals, 4 claws in dark knuckles;  hind leg: thigh, shank, shin armour with 2 bands, 3 claws
#   wing: arm with dark cuff, elbow bone, wrist collar, horn claw, 2 crystals, 2 finger plates, 2 fingers with knobs, torn membrane with 3 holes;  tail: 6 bones, 5 rings, 5 crystals, 4-prong socket, big crystal
PLAN = {"category": "boss", "preset": "void"}
COL = dict(bone="#D3B899", bone2="#B3967C", bone3="#E2CAAD", boneedge="#F4E4CC", old="#AE937C", old2="#93796A", dark="#50444B", dark2="#403539", dark3="#61535A", darkedge="#9A8690",
           arm="#5C4B64", arm2="#4B3D53", arm3="#6E5B78", armedge="#A893B4", horn="#654670", horn2="#533A5D", horn3="#755382", mem="#7C4C7C", mem2="#633D65", mem3="#895789", memline="#472D4B",
           ink="#0D0A0F", void="#141014")
LIGHT = 2.2
TOP = 0.6; Y0 = 735
M, P, D, C, A, B, F, PL = {}, {}, {}, {}, {}, {}, {}, {}
V = Vector; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (407 - z) / 100 + TOP))

def part(key, pivot, parent=None):
    """One joint = dark horn P + bone B + armour A + membrane F (each family has its own edge colour) + crystals C + decals D (no outline)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent)); mk = lambda n, **k: bp.FPart(f"{NAME}_{key}_{n}", p3(*pivot), q, **k)
    D[key] = mk("Print", outline=False, bevel=False); C[key] = mk("Crystal"); B[key] = mk("Bone"); A[key] = mk("Armour"); F[key] = mk("Skin"); return q, B[key], A[key], F[key], C[key], D[key]

CRY = {"g": dict(pale=("#C6FF62", 0.5), rim=("#9DF53A", 0.46), mid2=("#83E82C", 0.44), mid=("#6BD620", 0.42), deep2=("#4CB017", 0.36), deep=("#348A12", 0.32))}
def _materials():
    h = bk.hex2lin
    M.update({k: bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=False, rough=0.62) for k in COL})
    for k in COL: bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.1
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); s = bk._principled(m).inputs; s['Base Color'].default_value = (*[x * base for x in c], 1); s['Roughness'].default_value = 0.35; s["Specular IOR Level"].default_value = 0.2
    for f, t in CRY.items():
        for k, (hx, e) in t.items(): glow(f + k, hx, e, 0.38)
    for k, hx, e in (("h0", "#1D6A0E", 0.4), ("h1", "#2F9A12", 0.5), ("h2", "#55CC18", 0.6), ("h3", "#7BE81E", 0.7), ("core", "#C6F51A", 0.95), ("eye", "#7BE02A", 1.1), ("eye2", "#E6FF6A", 1.6), ("sign", "#7BE02A", 0.75), ("th0", "#123F0C", 0.4), ("th1", "#1E6E10", 0.5), ("th2", "#2F9A18", 0.6)): glow(k, hx, e)

# ---------------------------------------------------------------- shared shapes
mir = lambda s, p: (s * p[0], p[1], p[2])
def hx(q, A, B, mat): bp.hexa(q, [p3(*x) for x in A], [p3(*x) for x in B], M[mat])
def blk(q, a, b, front, w, t, mat="bone", w1=None, t1=None, ch=0.16): bp.chunk(q, p3(*a), p3(*b), front, w / 100, t / 100, (w1 or w) / 100, (t1 or t) / 100, M[mat], ch=ch)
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
def band(g, P_, pts, t, mats, base=-4, grp=3):
    """Gold band on a closed surface: P_(angle, height px, outwards px) -> world; pts = (angle, upper, lower[, extra thickness])."""
    n = len(pts)
    for c, i in enumerate(range(0, n, grp)):
        L = [pts[j % n] if j < n else (pts[j - n][0] + 360, *pts[j - n][1:]) for j in range(i, min(i + grp, n) + 1)]; R = []
        for j, x in enumerate(L): a = x[0] + (0.15 if j == 0 else -0.15 if j == len(L) - 1 else 0); e = t + (x[3] if len(x) > 3 else 0); R.append([P_(a, x[2], base), P_(a, x[2], e), P_(a, x[1], e), P_(a, x[1], base)])
        bp.loft(g, R, M[mats[c % len(mats)]])
TONE = ((("mid2", "deep2", "deep", "deep2", "mid", "rim"), ("rim", "mid", "deep2", "deep2", "mid2", "pale")))
def cry(q, a, b, w, n, s=1, waist=0.42, foot=0.55, th=0.95):
    """Crystal of the concept: narrow foot, widest at the waist, long point, a ridge looks to n, light top left."""
    bp.cut(q, p3(*mir(s, a)), p3(*mir(s, b)), w / 100, V(mir(s, n)), M, tuple(tuple("g" + c for c in r) for r in TONE), waist=waist, foot=foot, th=th)
def lb(q, rings, mat, ch=0.3, s=1, caps=True):
    """Leg block: rings (x, y, z, rx, ry) with chamfered corners; mat = key or function(side)."""
    def R(x, y, z, rx, ry): k = min(rx, ry) * ch; return [p3(s * (x + a), y + b, z) for a, b in ((-rx + k, -ry), (rx - k, -ry), (rx, -ry + k), (rx, ry - k), (rx - k, ry), (-rx + k, ry), (-rx, ry - k), (-rx, -ry + k))]
    bp.loft(q, [R(*r) for r in rings], M[mat] if isinstance(mat, str) else (lambda j: M[mat[j % len(mat)]]), caps)
def bone(q, pts, w, n, mats, t=None, s=1, ch=0.24, over=1.5):
    """Chain of chamfered blocks along pts; w = width per point, t = depth per point."""
    t = t or w
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        A, B = V(a), V(b); d = (B - A).normalized() * over; bp.chunk(q, p3(*mir(s, A - d)), p3(*mir(s, B + d)), V(mir(s, n)), w[i] / 100, t[i] / 100, w[i + 1] / 100, t[i + 1] / 100, M[mats[i % len(mats)]], ch=ch)

def loc(s, c, u, v):
    """Local drawing board: f(a along u, b along v, h outwards) -> world; c, u, v in pixels (z = row, so up is negative)."""
    c, u, v = V(c), V(u).normalized(), V(v); v = (v - u * v.dot(u)).normalized(); n = u.cross(v); n = n if n.x * 2 - n.y > 0 else -n; return lambda a, b, h=0.0: p3(*mir(s, c + u * a + v * b + n * h))
def pl(q, f, poly, h0, h1, mat, k=1.0, ctr=None):
    """Polygon (a, b) on a drawing board as a solid from height h0 to h1, upper face scaled by k."""
    c = ctr or [sum(x[i] for x in poly) / len(poly) for i in (0, 1)]; bp.loft(q, [[f(a, b, h0) for a, b in poly], [f(c[0] + (a - c[0]) * k, c[1] + (b - c[1]) * k, h1) for a, b in poly]], (lambda j: M[mat[j % len(mat)]]) if isinstance(mat, tuple) else M[mat])
def rim(q, f, pts, w, h0, h1, mats, closed=False):
    """Mitred frame on a drawing board: one block per section, outer corner line = pts, w wide (inwards = left of the path)."""
    P2 = [V((x[0], x[1])) for x in pts]; n = len(P2); I = []
    for i in range(n):
        a = (P2[i] - P2[i - 1]).normalized() if i or closed else None; b = (P2[(i + 1) % n] - P2[i]).normalized() if i < n - 1 or closed else None; nn = [V((-d.y, d.x)) for d in (a, b) if d]; m = sum(nn, V((0, 0))); m.normalize(); I.append(P2[i] + m * (w / max(0.4, m.dot(nn[0]))))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; d = (P2[j] - P2[i]).normalized() * 0.3; o, p, r, t = P2[i] + d, P2[j] - d, I[j] - d, I[i] + d; k = lambda x, y, e: x + (y - x) * e
        bp.hexa(q, [f(*x, h0) for x in (o, p, r, t)], [f(*x, h1) for x in (k(o, t, 0.14), k(p, r, 0.14), k(r, p, 0.14), k(t, o, 0.14))], M[mats[i % len(mats)] if isinstance(mats, tuple) else mats])
def shell(q, rings, mats, s=1):
    """Closed solid through rings of pixel points."""
    bp.loft(q, [[p3(*mir(s, x)) for x in r] for r in rings], M[mats] if isinstance(mats, str) else (lambda j: M[mats[j % len(mats)]]))
def thorn(q, pts, ws, n, mats, s=1, t=None, ch=0.26, step=1.12):
    """Horn of separate pieces: every piece starts a step wider than the one before ended; the last one runs to a point."""
    t = t or ws
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); d = (b - a).normalized() * (1.2 if i else 0); e = step if i else 1.0; l = i == len(pts) - 2; bp.chunk(q, p3(*mir(s, a - d)), p3(*mir(s, b)), V(mir(s, n)), ws[i] * e / 100, t[i] * e / 100, (0.9 if l else ws[i + 1]) / 100, (0.9 if l else t[i + 1]) / 100, M[mats[i % len(mats)]], ch=ch)
def finger(q, pts, w, k, n, s=1, tip=True):
    """Finger bone: shafts with diamond-shaped knobs at the joints."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); d = (b - a).normalized(); l = i == len(pts) - 2; pt = tip and l; bp.chunk(q, p3(*mir(s, a + d * (k * 0.3 if i else 0))), p3(*mir(s, b - d * (0 if l else k * 0.3))), V(mir(s, n)), w / 100, w * 0.9 / 100, (0.9 if pt else w * 0.92) / 100, (0.9 if pt else w * 0.84) / 100, M["bone"], ch=0.2)
        if l: break
        c = V(pts[i + 2]); e = (c - b).normalized()
        for x, y, m in ((b - d * k * 0.52, b, "bone3"), (b + e * k * 0.52, b, "bone2")): bp.chunk(q, p3(*mir(s, x)), p3(*mir(s, y)), V(mir(s, n)), w * 1.02 / 100, w * 0.94 / 100, k / 100, k * 0.92 / 100, M[m], ch=0.2)
def tooth(q, a, b, w, s=1):
    a, b = p3(*mir(s, a)), p3(*mir(s, b)); bp.cut(q, a, b, w / 100, V((s * 0.5, -0.9, 0)), M, (("bone3", "bone", "bone2", "bone2", "bone", "bone3"),) * 2, waist=0.35, foot=0.9, th=0.9)

# ---------------------------------------------------------------- body: dark inside, ribs, heart, spine
def _body():
    q, b, a, f, c, d = part("Body", (0, 735, 270))
    O = lambda y, zt, zb, w: [(w * 0.45, y, zt), (w, y, zt + 12), (w, y, zb - 16), (w * 0.5, y, zb), (-w * 0.5, y, zb), (-w, y, zb - 16), (-w, y, zt + 12), (-w * 0.45, y, zt)]
    shell(q, [O(668, 230, 290, 26), O(712, 240, 293, 31), O(760, 250, 291, 30), O(800, 262, 296, 27)], ("void", "void", "dark2", "dark2", "dark2", "void", "void", "dark2"))
    shell(q, [O(798, 254, 318, 36), O(820, 258, 334, 42), O(846, 274, 336, 36), O(872, 300, 346, 22)], ("dark3", "dark", "dark2", "dark2", "dark2", "dark", "dark3", "dark"))
    # heart: layers of cut crystal, bright core, dark green glow behind it
    HX = lambda y, k, zc=268: [(x * k, y, zc + z * k) for x, z in ((0, -30), (20, -20), (24, 4), (0, 31), (-24, 4), (-20, -20))]
    shell(d, [HX(668, 1.5), HX(655, 1.48), HX(650, 1.2)], ("h0", "th1", "th1", "th1", "th1", "h0"))
    c, d = part("Heart", (0, 640, 268), "Body")[4:]                      # own joint: it beats
    bp.loft(c, [[p3(*x) for x in r] for r in (HX(664, 0.9), HX(640, 1.0), HX(628, 0.86), HX(621, 0.5))], lambda j: M[("h2", "h1", "h1", "h2", "h3", "h3")[j]]); shell(d, [HX(624, 0.49), HX(620.2, 0.45)], "core")
    for s in (1, -1):
        # front ribs: from the flank round to a point in front of the heart
        for R, w in ((((13, 622, 256), (31, 628, 251.5), (47, 644, 243), (53, 672, 237), (50, 706, 235)), 10.8), (((12, 624, 281), (33, 631, 274), (50, 648, 262), (54, 676, 254), (50, 708, 252)), 10.8), (((14, 636, 296), (31, 641, 291), (46, 655, 282), (49, 680, 274), (46, 708, 271)), 10.2)):
            r = list(reversed(R)); bone(b, r[:4], (w * 0.8, w * 0.9, w, w), (0, 0, 1), ("bone2", "bone", "bone"), t=(w * 0.9,) * 4, s=s, ch=0.22, over=0.3); R0, R1 = V(r[3]), V(r[4])
            bp.chunk(b, p3(*mir(s, R0 + (R0 - R1) * 0.04)), p3(*mir(s, R1)), V((0, 0, 1)), w * 1.08 / 100, w * 1.02 / 100, 0.01, 0.01, M["bone3"], ch=0.22)
        bone(b, [(9, 633, 231), (27, 634, 232), (50, 652, 224)], (13, 14, 14), (0, 0, 1), ("bone3", "bone"), t=(13, 14, 13), s=s)          # collarbone
        # flank ribs: from the spine round to the belly, lower end swings forwards
        for i, (y, zt, w) in enumerate(((716, 236, 51), (737, 241, 51), (757, 247, 49), (775, 254, 45), (791, 261, 40))):
            zb = 301 - i * 1.5; bone(b, [(8, y + 5, zt), (w * 0.72, y + 4, zt + 5), (w, y + 3, zt + 20), (w * 0.98, y, (zt + zb) / 2 + 6), (w * 0.8, y - 8, zb - 8), (w * 0.5, y - 15, zb + 3)], (9, 10, 10, 10, 10, 8), (0, 1, 0), ("bone3", "bone3", "bone", "bone", "bone2"), t=(11, 12, 12.5, 12.5, 12, 9), s=s, ch=0.22)
        for i, (y, z) in enumerate(((728, 238), (750, 244), (771, 250), (791, 258), (808, 266))): blk(b, mir(s, (14, y - 9, z - 2)), mir(s, (17, y + 13, z + 5)), (s * 0.6, 0, 0.8), 15, 13, ("bone3", "bone")[i % 2])          # vertebrae
        # purple collar shards beside the throat
        shell(a, [[(24, 652, 224), (46, 660, 226), (44, 672, 218), (25, 668, 216)], [(25, 648, 208), (36, 656, 203), (36, 664, 203), (25, 662, 206)], [(22, 648, 200), (24, 650, 198), (24, 653, 198), (22, 652, 200)]], ("horn", "horn3", "horn2", "horn2"), s)
        shell(q, [[(14, 650, 222), (30, 654, 222), (30, 668, 220), (14, 666, 218)], [(15, 650, 212), (22, 653, 206), (22, 660, 206), (15, 660, 210)]], ("dark3", "dark", "dark2", "dark2"), s)
    S = ((-11, 215), (11, 215), (14, 224), (0, 248), (-14, 224)); shell(b, [[(x, 646, z) for x, z in S], [(x, 628 + abs(x) * 0.5 - (z - 215) * 0.1, z) for x, z in S], [(x * 0.35, 622.5 - (z - 215) * 0.05, 224 + (z - 224) * 0.35) for x, z in S]], ("bone3", "bone2", "bone2", "bone", "bone"))          # breastplate
    # dark spine plates along the back, spikes on three of them
    SP = [((0, 694, 206), (0, 722, 224), 24), ((0, 716, 221), (0, 744, 233), 24), ((0, 738, 231), (0, 768, 240), 25), ((0, 762, 237), (0, 792, 250), 25), ((0, 786, 247), (0, 816, 262), 25), ((0, 810, 258), (0, 840, 275), 25), ((0, 834, 271), (0, 862, 296), 23)]
    for i, (p, r, w) in enumerate(SP): blk(q, p, r, (0, 0.4, 1), w * 0.62, 12, ("dark3", "dark")[i % 2], w1=w, t1=15)
    for R, w in ((((0, 752, 238), (0, 776, 232), (0, 797, 216)), 25), (((0, 790, 253), (0, 812, 248), (0, 833, 232)), 25), (((0, 836, 279), (0, 848, 273), (0, 858, 261)), 17)): thorn(q, R, (w, w * 0.8, 1), (0, 0.5, 1), ("dark", "dark3"), t=(20, 17, 1), step=1.0)
    # banner: folded cloth with three torn tips, trident; own joint at the upper edge
    f, c, d = part("Banner", (0, 645, 290), "Body")[3:]
    for s in (1, -1): shell(f, [[(x, y + e, z) for x, y, z in ((11.5, 641, 288), (20, 655, 288), (20, 656, 352), (19, 655, 373), (15.5, 650, 358), (12, 643, 362))] for e in (0, 2.4)], "mem2", s)
    for pp, m in ((((-11, 290), (11, 290), (11, 358), (6.5, 364), (-7, 366), (-11, 358)), "mem"), (((-7, 365.6), (6.5, 363.6), (1.5, 387)), "mem")): bp.loft(f, [[p3(x, y, z) for x, z in pp] for y in (640, 642.6)], M[m])
    shell(f, [[(x, y, z) for x, z in ((-13, 288), (13, 288), (13, 297), (-13, 297))] for y in (639, 644)], "mem3")
    def sg(pts, w): [bp.bar(d, p3(x0, 639.4, z0), p3(x1, 639.4, z1), V((0, -1, 0)), w / 100, 0.012, M["sign"]) for (x0, z0), (x1, z1) in zip(pts, pts[1:])]
    sgp = lambda pts: bp.loft(d, [[p3(x, y, z) for x, z in pts] for y in (640, 638.7)], M["sign"])
    sgp(((0, 303), (3.2, 312), (0, 316), (-3.2, 312))); sgp(((-4.4, 339), (4.4, 339), (0, 352))); sg([(0, 310), (0, 342)], 2.6)
    for s in (1, -1): sg([(s * 1, 322), (s * 6, 320), (s * 9.5, 315)], 2.6); sgp([(s * x, z) for x, z in ((6.8, 316), (10.8, 305), (10.8, 317))]); sg([(s * 1, 343), (s * 6, 338), (s * 9.5, 331)], 2.8); sgp([(s * x, z) for x, z in ((5.5, 332), (10.8, 325), (10.6, 335))]); sg([(s * 3, 317), (s * 5, 314)], 2.0)

def _neck():
    prev = "Body"; TH = ((199, 224, 634, 25, 20), (178, 203, 629, 22, 17), (156, 180, 633, 20, 15), (135, 159, 638, 17.5, 13), (116, 140, 641, 14, 11)); BK = ((686, 194, 217, 36), (683, 169, 196, 33), (679, 145, 172, 30), (673, 123, 149, 27), (660, 106, 128, 23))
    CO = ((0, 680, 222), (0, 672, 196), (0, 665, 172), (0, 661, 148), (0, 654, 128), (0, 640, 112)); SPK = (None, ((0, 697, 148), (0, 707, 190), (737, 164)), ((0, 685, 120), (0, 698, 154), (730, 143)), ((0, 660, 94), (0, 683, 124), (709, 110)), ((0, 632, 80), (0, 660, 100), (676, 94)))
    for k in range(5):
        q, b, a, f, c, d = part(f"Neck{k + 1}", CO[k], prev); prev = f"Neck{k + 1}"; bone(q, [CO[k], CO[k + 1]], (40 - 3 * k, 37 - 3 * k), (0, 1, 0), ("dark2",), t=(36 - 2 * k, 35 - 2 * k))
        z0, z1, y, w1, w0 = TH[k]; R = lambda z, yf, w, v: [(0, yf, z + v), (w, yf + 11, z - 3), (w * 0.9, yf + 25, z - 7), (-w * 0.9, yf + 25, z - 7), (-w, yf + 11, z - 3)]; shell(b, [R(z0, y + 15, w0 * 0.86, 2), R(z1 - 5, y, w1, 9), R(z1, y + 3, w1 * 0.95, 9), R(z1 - 3, y + 12, w1 * 0.7, 8)], ("bone3", "bone", "bone2", "bone", "bone3"))
        y, z0, z1, w = BK[k]; sl = 10 if k < 3 else 16; S = lambda z, yc, w: [(w * 0.82, yc - 12, z + 4), (w, yc, z + 1), (w * 0.86, yc + 12, z - 2), (w * 0.42, yc + 19, z - 5), (-w * 0.42, yc + 19, z - 5), (-w * 0.86, yc + 12, z - 2), (-w, yc, z + 1), (-w * 0.82, yc - 12, z + 4)]
        shell(b, [S(z0, y - sl / 2, w * 0.74), S(z1 - 5, y + sl / 2, w), S(z1, y + sl / 2 - 1, w * 0.96), S(z1 - 2, y + sl / 2 - 2, w * 0.7)], ("bone3", "bone", "bone", "bone3", "bone", "bone", "bone3", "bone2"))
        shell(q, [S(z1 - 3, y + sl / 2 - 1, w * 0.92), S(z1 + 4.5, y + sl / 2 - 1, w * 0.9)], "dark2"); y, z1, w1 = TH[k][2], TH[k][1], TH[k][3]; shell(q, [R(z1 - 3, y + 4, w1 * 0.9, 8), R(z1 + 3.5, y + 6, w1 * 0.88, 9)], "dark2")          # dark joints under the shingles
        if SPK[k]: p, r, t = SPK[k]; blk(q, p, r, (0, 1, 0.3), 9, 14, "dark3", w1=23, t1=18); m = V(p).lerp(V(r), 0.62); e = V((0, *t)); thorn(q, [m, m.lerp(e, 0.45) + V((0, 0, -3)), e], (22, 17, 1), (0, 0, 1), ("dark", "dark3"), t=(19, 15, 1), step=1.0)

# ---------------------------------------------------------------- head
def _head():
    q, b, a, f, c, d = part("Head", (0, 640, 118), "Neck5"); m = lambda s, *p: mir(s, p)
    R = lambda y, t, zt, w, zs, u, zb: [(t, y, zt), (w, y, zs), (u, y, zb), (-u, y, zb), (-w, y, zs), (-t, y, zt)]
    shell(b, [R(549.2, 5, 110, 10, 116, 8, 121), R(554, 7, 106, 14.5, 114, 13.5, 123.5), R(566, 7.5, 104.5, 16.5, 113, 15.5, 122.5), R(577, 8, 101, 15, 110, 15, 121)], ("bone", "bone3", "bone2", "bone3", "bone", "bone3"))
    shell(b, [R(576, 8, 101, 11, 108, 14, 119), R(598, 12, 94, 14, 104, 17, 118)], ("bone2", "bone", "bone2", "bone", "bone2", "bone3")); shell(b, [R(597, 18, 93, 24, 104, 20, 120), R(632, 19, 92, 25, 106, 20, 121)], ("bone", "bone2", "bone2", "bone2", "bone", "bone"))
    shell(q, [R(628, 16, 92, 24, 104, 20, 126), R(654, 10, 96, 18, 110, 14, 130)], ("dark", "dark2", "dark2", "dark2", "dark", "dark3")); shell(d, [R(556, 10, 120, 11.5, 121, 11, 122.2), R(600, 12, 119, 15, 121, 15, 124)], "void")
    n = (0, -0.8, 0.6)
    for s in (1, -1):
        # nostril, socket, eye
        pl(d, loc(s, (5.2, 551.2, 110.2), (1, 0.3, 0), (0, 0.42, -1)), ((0.5, 6.5), (3.4, 0.5), (1.2, -6), (-3, -3.6), (-3.2, 1.5)), -3, 2.2, "ink", 0.92)
        shell(d, [[(7, 571, 109), (8, 573, 101.5), (25, 591, 94), (28, 597, 112), (14, 579, 115)], [(8, 592, 108), (9, 592, 101), (20, 600, 95), (20, 601, 112), (12, 595, 114)]], "ink", s)
        fe = loc(s, (17.4, 583.4, 104.6), (0.70, 0.72, -0.1), (0, 0, -1)); pl(d, fe, ((-5.5, -3), (-2, -5.4), (3.5, -4.4), (5.6, 0), (4, 3.2), (-3.5, 1.4)), -1, 2, "eye", 0.9); pl(d, fe, ((-2.4, -1.8), (0, -3.2), (2.6, -1.4), (2, 1.2), (-1, 0.9)), 1, 2.7, "eye2", 0.9)
        # brow bone
        shell(b, [[(2, 566, 106), (7, 570, 108), (6, 574, 102), (2, 574, 101)], [(15, 570, 100.5), (19, 575, 102), (16, 582, 94), (11, 580, 93)], [(25, 581, 93), (30, 589, 96.5), (27, 596, 87), (18, 592, 87)], [(26, 602, 93), (29, 606, 96), (28, 608, 90), (21, 604, 91)]], ("bone", "bone2", "bone", "bone3"), s)
        # cheekbone: under the eye out to the corner, then the long bar to the back
        shell(b, [[(13, 563, 111), (15, 564, 117), (12, 575, 119), (11, 575, 110)], [(21, 576, 113.5), (24, 578, 119), (18, 588, 120), (17, 588, 112)], [(31, 590, 108), (35, 593, 113), (28, 602, 119), (24, 602, 110)], [(29, 606, 107), (31, 608, 113), (27, 612, 115), (24, 612, 108)]], ("bone3", "bone2", "bone", "bone"), s)
        shell(b, [[(27, 600, 107), (31, 600, 112), (27, 600, 116), (22, 600, 110)], [(28, 630, 103), (31, 630, 107), (28, 630, 112), (24, 630, 107)], [(28, 648, 102.5), (29, 648, 104), (28, 649, 106), (26, 649, 104)]], ("bone3", "bone", "bone2", "bone2"), s)
        # dark horn cheek pieces: two spikes per side
        for p0, p1, p2, w in (((24, 628, 109), (40, 634, 112), (54, 640, 103), 17), ((22, 632, 123), (34, 637, 130), (45.5, 643, 125.5), 13.5)): thorn(a, [p0, p1, p2], (w, w * 0.95, 1), (0, 1, 0), ("horn2", "horn"), s, t=(w * 1.1, w, 1), step=1.0); blk(a, mir(s, p1), m(s, p1[0] + 4, p1[1] + 2, p1[2] + w * 0.8), (0, 1, 0), w * 0.6, w * 0.6, "horn2", w1=1, t1=1)
        # big horns, small horns
        thorn(a, [(17, 602, 92), (33, 619, 83), (49, 645, 73), (46, 669, 56), (36, 668, 41), (13, 646, 31.5)], (20, 21, 19.5, 16, 11, 1), (0.3, -0.6, 0.7), ("horn2", "horn", "horn3", "horn", "horn3"), s, t=(21, 22, 20, 16, 11, 1), step=1.2)
        thorn(a, [(22, 634, 97), (33, 655, 91), (43, 677, 90), (50, 699, 66)], (13, 13, 11.5, 1), (0.6, 0, 0.8), ("horn2", "horn", "horn3"), s, step=1.18)
        # upper teeth
        tooth(b, (11.3, 556.5, 120.5), (10.6, 553.5, 140.5), 7.8, s); tooth(b, (2.5, 553, 120.5), (2.4, 550.5, 129.5), 4, s); tooth(b, (6.5, 554, 120.5), (6.3, 551, 131), 4.2, s)
        for y, l, w in ((564, 9.5, 5), (571, 9, 5), (578, 8.5, 4.8), (585, 7.5, 4.5)): tooth(b, (13.4, y, 120), (13.2, y, 121 + l), w, s)
    # crown
    shell(q, [[(0, 563, 104), (6, 571, 98), (0, 575, 92), (-6, 571, 98)], [(0, 590, 92), (17, 596, 90), (0, 598, 77), (-17, 596, 90)], [(0, 618, 88), (16, 618, 86), (0, 622, 71), (-16, 618, 86)]], ("dark", "dark3", "dark3", "dark")); ribbon(a, [(-27, 594, 84), (-13, 581, 90), (0, 567, 98.5), (13, 581, 90), (27, 594, 84)], [(-0.3, -0.7, 0.6), n, n, n, (0.3, -0.7, 0.6)], 9, 9, ("arm3", "arm", "arm", "arm3"))
    cry(c, (0, 574, 97), (0, 582, 69.5), 12.5, n); cry(c, (0, 605, 83), (0, 616.5, 46.5), 18, (0, -1, 0.3))
    for s in (1, -1): thorn(q, [(14, 590, 91), (17, 593, 79), (20.5, 594, 65)], (11, 8.5, 1), (0, 1, 0), ("dark3", "dark"), s, step=1.0)
    # throat: glowing green, darker towards the palate
    for p, r, w, w1, k in (((0, 601, 116), (0, 600, 130), 36, 36, "th0"), ((0, 600, 130), (0, 596, 143), 36, 33, "th1"), ((0, 596, 143), (0, 586, 157), 33, 22, "th2")): blk(d, p, r, (0, 1, 0), w, 16, k, w1=w1, t1=14)
    # jaw
    q, b, a, f, c, d = part("Jaw", (0, 614, 124), "Head")
    for s in (1, -1):
        shell(b, [[(19, 607, 120), (28, 609, 119), (27, 625, 121), (19, 624, 121)], [(20, 602, 137), (30, 604, 135), (28, 625, 134), (20, 622, 133)], [(17, 595, 147), (27, 598, 146), (24, 613, 148), (18, 611, 147)]], ("bone", "bone2", "bone2", "bone2"), s); blk(b, m(s, 27, 600, 139), m(s, 33, 606, 133), (0, 1, 0), 10, 10, "bone3", w1=2, t1=2)
        shell(b, [[(17, 597, 139), (26, 599, 138), (25, 609, 148), (17, 607, 147)], [(12, 578, 152), (19, 580, 151), (18, 588, 161), (12, 586, 161)], [(8, 566, 157), (14, 570, 157), (12, 582, 166), (7, 580, 167)]], ("bone3", "bone", "bone2", "bone"), s)
        tooth(b, (10.5, 567, 159), (11.5, 563, 143.5), 6.8, s); tooth(b, (4, 564.5, 159), (4, 561, 148.5), 5, s)
        for y, z, l in ((575, 156, 9), (582, 151, 8.5), (589, 146, 8)): x = 13 + (y - 575) * 0.42; tooth(b, (x, y, z), (x, y - 1, z - l), 4.6, s)
        shell(q, [[(16, 604, 146), (24, 606, 146), (22, 622, 138), (16, 620, 138)], [(15, 606, 152), (20, 608, 152), (19, 621, 150), (15, 620, 150)]], "dark2", s)
    shell(b, [[(-13, 566, 157), (13, 566, 157), (13, 584, 157), (-13, 584, 157)], [(-13, 564, 162), (13, 564, 162), (12, 584, 168), (-12, 584, 168)], [(-8, 568, 168), (8, 568, 168), (7, 580, 171), (-7, 580, 171)]], ("bone3", "bone", "bone2", "bone"))
    for x, z, w in ((0, 179, 11), (9.5, 171, 7), (-9.5, 171, 7)): blk(b, (x, 572, 162), (x * 0.95, 573, z), (0, 1, 0), w, w, "bone", w1=0.9, t1=0.9)
    blk(d, (0, 600, 146), (0, 574, 158), (0, 0, 1), 26, 4, "th2", w1=18)

# ---------------------------------------------------------------- tail
def _tail():
    T = ((850, 312, 40, 40), (880, 327, 37, 37), (911, 345, 33, 34), (950, 350, 30, 29), (991, 338, 26, 27), (1016, 317, 21, 23), (1029, 294, 17, 19)); prev = "Body"
    for i in range(6):
        y0, z0, w0, h0 = T[i]; y1, z1, w1, h1 = T[i + 1]; key = f"Tail{i + 1}"; q, b, a, f, c, d = part(key, (0, y0, z0), prev); prev = key; A0, A1 = V((0, y0, z0)), V((0, y1, z1)); up = V((0, 0, 1))
        bone(b, [A0, A0.lerp(A1, 0.5) + V((0, 0.8, 1.2)), A1], (w0, (w0 + w1) / 2, w1), up, ("bone", "bone3"), t=(h0, (h0 + h1) / 2, h1), ch=0.26)
        if i: u = ((A1 - A0).normalized() + (A0 - V((0, T[i - 1][0], T[i - 1][1]))).normalized()).normalized(); bone(q, [A0 - u * 5.5, A0 + u * 5.5], (w0 + 9, w0 + 9), up, ("dark",), t=(h0 + 9, h0 + 9), ch=0.24, over=0)          # dark ring
    for k, p, r, w in (("Tail1", (866, 306), (889, 298), 11), ("Tail2", (893, 322), (916, 315), 11), ("Tail3", (928, 333), (943, 317), 12), ("Tail4", (961, 333), (974, 315), 11), ("Tail5", (996, 317), (997, 304), 10)):
        p, r = V((0, *p)), V((0, *r)); e = (r - p).normalized(); blk(P[k], p - e * 5 + V((0, 1, 5)), p + e * 5, (1, 0, 0), 13, 11, "dark", w1=8, t1=7); cry(C[k], p - e * 2, r, w, (0.6, 0, 0.8), th=1.0)
    q, b, a, f, c, d = part("TailTip", (0, 1029, 296), prev); ax = V((0, 0.22, -0.97)); o = V((0, 1031, 290))
    ring = lambda h, r: [o + V((r * math.cos(t), r * math.sin(t) * 0.98, 0)) + ax * h for t in [math.pi / 4 * j + math.pi / 8 for j in range(8)]]; shell(a, [ring(-9, 12), ring(-3, 19), ring(8, 21), ring(11, 17)], ("arm3", "arm", "arm2", "arm", "arm3", "arm", "arm2", "arm"))
    for dx, dy, h in ((0, -1, 27), (0, 1, 12), (1, 0, 24), (-1, 0, 24)): e = V((dx, dy, 0)); p = o + e * 18 + ax * 2; thorn(a, [p - ax * 7, p + e * 7 + ax * 4, p + e * 8 + ax * h], (17, 14, 1), (dy, dx, 0), ("arm", "arm3"), t=(11, 11, 1), step=1.0)
    cry(c, (0, 1034, 284), (0, 1053, 225), 32, (0.75, -0.6, 0), waist=0.4, foot=0.62)

# ---------------------------------------------------------------- shoulder armour: roofed frame with a skull
def skull(b, d, f, k=1.0, mats=("old", "old2"), eyes=True):
    """Skull relief on a drawing board (about 48 x 50 px at k = 1)."""
    S = lambda pts: [(x * k, y * k) for x, y in pts]
    pl(b, f, S(((-12, 24), (12, 24), (22, 14), (24, -2), (14, -14), (-14, -14), (-24, -2), (-22, 14))), -3, 7 * k, mats[0], 0.82); pl(b, f, S(((-24, 0), (24, 0), (25, -7), (13, -14), (-13, -14), (-25, -7))), -3, 5.5 * k, mats[0], 0.92); pl(b, f, S(((-13, -8), (13, -8), (11, -19), (-11, -19))), -3, 6.5 * k, mats[1], 0.9)
    for x in (-9.6, -4.8, 0, 4.8, 9.6): pl(b, f, S(((x - 2.1, -17), (x + 2.1, -17), (x + 1.8, -25.5 + abs(x) * 0.18), (x - 1.8, -25.5 + abs(x) * 0.18))), -2, 7.4 * k, "bone2", 0.85)
    for s in (1, -1):
        e = S(((s * 4, 1), (s * 5.5, -6), (s * 13, -7.5), (s * 18, -2), (s * 17, 7))); pl(d, f, e, 2, 7.6 * k, "ink", 0.97); pl(b, f, S(((s * 2, 4), (s * 3, 0.5), (s * 18, 7), (s * 19, 12))), 3, 10 * k, mats[0], 0.85)
        if eyes: pl(d, f, S([(s * 11 + 2.4 * math.cos(t), -1.8 + 2.4 * math.sin(t)) for t in [math.pi / 3 * j for j in range(6)]]), 6, 8.4 * k, "h1", 0.9)
    pl(d, f, S(((0, -3), (-4, -12), (-1, -10.5), (1, -10.5), (4, -12))), 3, 7.5 * k, "ink", 0.97, ctr=(0, -8 * k))
def _shoulder():
    for s, e in ((1, "L"), (-1, "R")):
        q, b, a, f, c, d = part(f"Shoulder{e}", mir(s, (66, 700, 240)), "Body"); g = loc(s, (76, 690, 238), (0.577, 0.817, 0), (0.12, -0.08, -1)); PO = ((-34, 37), (-46, 2), (-9, -37), (36, -19), (45, -2), (10, 26))
        pl(q, g, PO, -26, 2, ("dark", "dark", "dark2", "dark2", "dark", "dark3"), 1.0); pl(a, g, [(x * 0.86, y * 0.86) for x, y in PO], 0, 3.5, "horn2")
        rim(a, g, ((-34, 38), (-47, 2), (-9, -38), (37, -20), (47, -4)), 9.5, 0, 13, ("arm3", "arm", "arm", "arm2")); rim(a, g, ((60, -9), (12, 33), (-35, 44), (-50, 22)), 11.5, 0, 17, ("arm3", "arm3", "arm"))
        fs = loc(s, (76, 690, 238), (0.577, 0.817, 0.1), (0.12, -0.08, -1)); skull(b, d, lambda x, y, h=0.0: fs(x - 2, y + 1, h + 4), 1.08)
        pl(q, g, ((-46, 20), (12, 34), (58, -6), (48, -14), (-40, 0)), -30, -8, ("dark", "dark3", "dark", "dark2", "dark2"), 1.0)
        for p, r, w in (((80, 712, 222), (83, 727, 178), 27), ((97, 726, 230), (101, 741, 209), 16), ((62, 690, 212), (63, 696, 194), 12)): cry(c, p, r, w, (0.8, -0.6, 0.1), s)
        thorn(q, [(70, 722, 262), (84, 736, 262), (92, 752, 256)], (20, 17, 1), (0, 0, 1), ("dark", "dark3"), s, step=1.0)
        shell(q, [[(34, 718, 222), (60, 716, 222), (62, 744, 224), (36, 746, 224)], [(36, 720, 192), (60, 718, 190), (62, 742, 192), (38, 744, 194)], [(46, 736, 162), (49, 735, 161), (50, 741, 161), (47, 742, 162)]], ("dark3", "dark", "dark2", "dark"), s)          # spike block of the wing root

# ---------------------------------------------------------------- legs
def toes(q, b, s, xs, tips, w, L=44, cx=0, zk=379):
    """Fat curved claws that come out of dark knuckle arches."""
    for x, yt in zip(xs, tips):
        y0 = yt + L; sp = (x - cx) * 0.17; lb(q, [(x, y0 + 3, zk - 2, w * 0.36, 9), (x, y0 + 1, zk + 6, w * 0.6, 14), (x, y0 + 3, 407, w * 0.62, 14)], ("dark3", "dark3", "dark", "dark", "dark2", "dark2", "dark", "dark3"), s=s); R = []
        for t, z0, z1, e in ((0.0, zk + 2, 403, 0.8), (0.32, zk + 1.5, 401, 0.94), (0.6, zk + 5, 402.5, 0.88), (0.84, zk + 13, 406, 0.68), (1.0, 401.5, 407, 0.36)):
            h = w / 2 * e; x0 = x + sp * t; y = y0 - 3 + (yt - y0 + 3) * t; R.append([p3(s * (x0 + k * h), y, z) for k, z in ((-0.34, z0), (0.34, z0), (1, z0 + (z1 - z0) * 0.45), (0.75, z1), (-0.75, z1), (-1, z0 + (z1 - z0) * 0.45))])
        bp.loft(b, R, lambda j: M[("bone3", "bone", "bone2", "bone2", "bone2", "bone")[j]])
DK = ("dark3", "dark3", "dark", "dark2", "dark2", "dark2", "dark2", "dark"); AR = ("arm3", "arm3", "arm", "arm2", "arm2", "arm2", "arm2", "arm"); BN = ("bone3", "bone3", "bone", "bone2", "bone2", "bone2", "bone", "bone"); AB = ("arm3", "arm", "arm2", "arm", "arm2", "arm2", "arm", "arm3")
def ringf(s, cen, r0, r1):
    """Surface of an eight-sided cuff: f(angle, row, outwards); cen(row) = centre."""
    def f(t, z, o): cx, cy = cen(z); r = math.radians(t); k = max(abs(math.sin(r)), abs(math.cos(r)), 0.76); return p3(s * (cx + (r0 + o) * math.sin(r) / k), cy - (r1 + o) * math.cos(r) / k, z)
    return f
def _legs():
    for s, e in ((1, "L"), (-1, "R")):
        m = lambda *p: mir(s, p)
        # ---- front
        q, b, a, f, c, d = part(f"ThighF{e}", m(84, 700, 256), "Body"); bone(b, [(64, 704, 246), (68, 700, 278), (79, 688, 310)], (27, 27, 26), (0, 1, 0), ("bone2", "bone"), t=(27, 26, 25), s=s)
        q, b, a, f, c, d = part(f"ShankF{e}", m(84, 684, 312), f"ThighF{e}"); lb(a, [(88, 690, 303, 15, 18), (90, 688, 338, 17, 20)], AR, s=s); lb(q, [(91, 687, 337, 15.5, 18), (94, 672, 380, 14, 15)], DK, s=s); CF = lambda z: (88 + (z - 303) * 0.085, 690 - max(0, z - 318) * 0.3)
        band(a, ringf(s, CF, 16, 19), [(-40, 302, 313), (40, 302, 313), (90, 306, 318), (140, 305, 318), (220, 304, 316), (270, 303, 315)], 6, AB, grp=1)
        band(a, ringf(s, CF, 17, 19), [(-28, 328, 340), (28, 328, 340), (62, 340, 353), (95, 350, 364), (140, 343, 357), (220, 331, 345), (268, 342, 355), (306, 338, 351)], 10, AB, grp=1); band(a, ringf(s, CF, 15.5, 16.5), [(-30, 355, 367), (30, 355, 367), (62, 361, 374), (95, 367, 381), (140, 371, 386), (220, 369, 384), (268, 364, 378), (306, 360, 373)], 7, AB, grp=1)
        blk(a, m(101, 694, 318), m(100, 713, 275), (0, 1, 0.3), 12, 14, "arm3", w1=8.5, t1=9); thorn(a, [(74, 694, 314), (62, 698, 303)], (13, 1), (0, 1, 0), ("arm",), s); thorn(a, [(107, 702, 346), (118, 716, 340), (130, 727, 330)], (16, 12, 1), (0, 1, 0), ("arm2", "arm"), s, step=1.0)
        for p, r, w in (((106, 698, 344), (120, 711, 304), 17), ((104, 712, 318), (114, 727, 294), 13), ((108, 720, 334), (117, 734, 318), 8.5)): cry(c, p, r, w, (0.8, -0.6, 0.1), s)
        q, b, a, f, c, d = part(f"FootF{e}", m(84, 672, 378), f"ShankF{e}"); lb(b, [(94, 668, 370, 18, 17), (95, 662, 384, 27, 23), (95, 660, 396, 38, 22)], BN, s=s); lb(q, [(95, 664, 392, 38, 24), (95, 666, 407, 41, 28)], DK, s=s); lb(q, [(95, 686, 388, 14, 9), (95, 690, 407, 18, 13)], DK, s=s)
        toes(q, b, s, (55, 82, 109, 135), (606, 594, 603, 622), 25, L=36, cx=95)
        # ---- hind
        q, b, a, f, c, d = part(f"ThighH{e}", m(58, 816, 292), "Body"); bone(b, [(53, 820, 286), (57, 797, 322)], (30, 31), (0, 1, 0), ("bone",), t=(38, 33), s=s); g = loc(s, (70, 820, 294), (0, 1, 0), (-0.39, 0, -0.92)); H8 = ((-7, 30), (-27, 15), (-27, -11), (-15, -30), (5, -34), (25, -21), (30, 3), (15, 26))
        pl(q, g, H8, -26, 3, DK, 1.0); pl(a, g, [(x * 0.82, y * 0.82) for x, y in H8], 0, 7, "arm", 0.8); rim(a, g, H8, 9.5, 0, 12, AR, closed=True); rim(a, g, ((43, -15), (24, 18), (0, 36), (-20, 27), (-39, -5)), 11, -4, 16, ("arm3", "arm3", "arm", "arm"))
        for pts in (((-13, 9), (-2, 2), (7, -3), (14, -12)), ((-2, 2), (-4, -9)), ((2, 15), (6, 7))): [bp.bar(d, g(*x, 7.4), g(*y, 7.4), g(0, 0, 1) - g(0, 0, 0), 0.014, 0.008, M["dark2"]) for x, y in zip(pts, pts[1:])]
        shell(q, [[(52, 842, 300), (66, 842, 300), (72, 846, 322), (56, 846, 324)], [(54, 862, 324), (60, 862, 324), (62, 862, 330), (56, 862, 331)]], "dark", s)
        for p, r, w in (((58, 835, 276), (58, 855, 251), 17), ((62, 850, 291), (63, 869, 273), 12.5)): cry(c, p, r, w, (0.8, -0.5, 0.2), s)
        q, b, a, f, c, d = part(f"ShankH{e}", m(58, 796, 324), f"ThighH{e}"); bone(b, [(59, 796, 318), (58, 820, 333), (57, 860, 350)], (32, 29, 25), (0, 0, 1), ("bone3", "bone"), t=(32, 27, 23), s=s)
        q, b, a, f, c, d = part(f"FootH{e}", m(58, 852, 352), f"ShankH{e}"); lb(a, [(57, 859, 338, 13, 14), (57, 856, 360, 14, 16), (57, 852, 388, 15, 18)], AR, s=s); PH = ringf(s, lambda z: (57, 859 - (z - 338) * 0.14), 14, 16)
        band(a, PH, [(-40, 346, 358), (40, 346, 358), (90, 341, 354), (140, 334, 350), (220, 334, 350), (270, 341, 354)], 4.5, AB, grp=1); band(a, PH, [(-35, 372, 385), (35, 372, 385), (90, 371, 386), (140, 374, 389), (220, 374, 389), (270, 371, 386)], 6.5, AB, grp=1)
        lb(q, [(57, 846, 380, 19, 22), (57, 844, 394, 24, 26), (57, 846, 407, 25, 30)], DK, s=s); lb(q, [(57, 866, 388, 12, 8), (57, 868, 407, 16, 12)], DK, s=s); toes(q, b, s, (38, 58, 78), (797, 793, 814), 21, L=33, cx=58, zk=380)

# ---------------------------------------------------------------- wings: x, z from FRONT / BACK, y from SIDE; the leading finger is a compromise (FRONT hangs 40-60 px lower than SIDE)
WP = dict(sh=(48, 736, 204), arm=(73, 768, 152), cuf=(81, 780, 118), wri=(90, 781, 64), kn=(102, 805, 150), l1=(164, 846, 107), l2=(204, 894, 151), l3=(225, 936, 224), lt=(201, 954, 304), m1=(140, 831, 118), m2=(157, 855, 184), m3=(158, 865, 248), mt=(146, 861, 294))
YAW = 0
EA = ((206, 276), (198, 246), (203, 238), (191, 229), (183, 248), (174, 236), (167, 251), (161, 264)); EB = ((139, 229), (129, 224), (119, 227), (117, 209), (109, 214), (102, 212), (104, 196), (97, 194), (88, 204), (77, 200), (66, 211))
HOLES = (((184, 192), 14, 27), ((192, 221), 7, 13), ((126, 186), 12, 23))
def _wings():
    import numpy as np
    r = WP["sh"]; cs, sn = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); tw = lambda x, y, z: (r[0] + (x - r[0]) * cs + (y - r[1]) * sn, r[1] - (x - r[0]) * sn + (y - r[1]) * cs, z); K = {k: V(tw(*v)) for k, v in WP.items()}
    pts = np.array([WP[k] for k in WP], float); G_ = np.c_[pts[:, 0], pts[:, 2], np.ones(len(pts))]; co = np.linalg.lstsq(G_, pts[:, 1], rcond=None)[0]; rs = pts[:, 1] - G_ @ co
    def yy(x, z): w = 1 / (((pts[:, 0] - x) ** 2 + (pts[:, 2] - z) ** 2) ** 1.5 + 1e-3); return float(x * co[0] + z * co[1] + co[2] + (w * rs).sum() / w.sum())
    xz = lambda k: (WP[k][0], WP[k][2]); lr = lambda a, b, t: tuple(p + (o - p) * t for p, o in zip(xz(a), xz(b)))
    def cloth(q, loop, holes, s, th=2.6):
        """Torn skin with real holes: constrained triangulation in the front view, depth from the finger joints."""
        ins = lambda p, L: sum(((a[1] > p[1]) != (b[1] > p[1])) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(L, L[1:] + L[:1])) % 2 == 1
        loops = [list(loop)] + [list(h) for h in holes]; v, ed = [], []
        for L in loops: o = len(v); v += [V((x / 100, z / 100)) for x, z in L]; ed += [(o + i, o + (i + 1) % len(L)) for i in range(len(L))]
        res = delaunay_2d_cdt(v, ed, [], 0, 1e-6); vo, fo = res[0], res[2]; W3 = [p3(*mir(s, tw(x.x * 100, yy(x.x * 100, x.y * 100), x.y * 100))) for x in vo]; keep = []
        for t in fo:
            c = (sum(vo[i].x for i in t) / 3 * 100, sum(vo[i].y for i in t) / 3 * 100)
            if ins(c, loops[0]) and not any(ins(c, h) for h in loops[1:]): keep.append((list(t), c))
        nn = V()
        for t, _c in keep: e1, e2 = vo[t[1]] - vo[t[0]], vo[t[2]] - vo[t[0]]; nn += (W3[t[1]] - W3[t[0]]).cross(W3[t[2]] - W3[t[0]]) * (1 if e1.x * e2.y - e1.y * e2.x > 0 else -1)
        nn = nn.normalized() * (th / 200); cnt = {}
        for t, c in keep:
            w = xz("wri"); dd = math.hypot(c[0] - w[0], c[1] - w[1]); mt = "memline" if dd < 62 else "mem2" if dd < 92 else "mem3" if int(c[0] * 7 + c[1] * 3) % 5 == 0 else "mem"; o = (W3[t[0]] + W3[t[1]] + W3[t[2]]) / 3
            for e in (1, -1): bp._face(q, bp._tf(q, [W3[i] + nn * e for i in t]), M[mt], bp._tf(q, [o])[0])
            for a, b in zip(t, t[1:] + t[:1]): k = (min(a, b), max(a, b)); cnt[k] = None if k in cnt else (a, b, o)
        for x in cnt.values():
            if x: a, b, o = x; bp._face(q, bp._tf(q, [W3[a] + nn, W3[b] + nn, W3[b] - nn, W3[a] - nn]), M["mem2"], bp._tf(q, [o])[0])
    for s, e in ((1, "L"), (-1, "R")):
        out = (0.7, -0.7, 0.1); wo = V(mir(s, out)); m = lambda p: mir(s, p); q, b, a, f, c, d = part(f"Wing{e}", m(K["sh"]), "Body"); q2, b2, a2, f2, c2, d2 = part(f"WingTip{e}", m(K["wri"]), f"Wing{e}")
        bone(b, [K["sh"], K["arm"], K["cuf"], K["wri"]], (22, 20, 19, 18), out, ("bone", "bone3", "bone2"), t=(21, 19, 18, 17), s=s); u = (K["arm"] - K["sh"]).normalized(); blk(a, m(K["sh"] - u * 8), m(K["sh"] + u * 8), wo, 37, 37, "arm", w1=33, t1=33, ch=0.28)
        # dark cuff on the arm
        u = (K["wri"] - K["cuf"]).normalized(); o = K["cuf"]; blk(q, m(o + u * 1), m(o + u * 17), wo, 25, 24, "dark", w1=21, t1=20, ch=0.26); blk(q, m(o + u * 16), m(o + u * 32), wo, 21, 20, "dark3", w1=25, t1=23, ch=0.26); thorn(q, [o + u * 10, o + u * 15 + V((-9, -16, 0))], (14, 1), out, ("dark3",), s)
        # elbow bone: wrist -> knob -> shoulder; middle finger; leading finger
        finger(b, [K["wri"], K["kn"], K["sh"].lerp(K["kn"], 0.12)], 15.5, 21, out, s, tip=False); finger(b, [K["wri"], K["m1"], K["m2"], K["m3"], K["mt"]], 15, 21.5, out, s); finger(b2, [K["wri"], K["l1"], K["l2"], K["l3"], K["lt"]], 16, 23, out, s)
        # collar, horn claw
        ax = V((-0.45, -0.42, -0.78)).normalized(); o = K["wri"] + V((1, 0, 2)); blk(a2, m(o - ax * 9), m(o), wo, 33, 31, "arm2", w1=43, t1=40, ch=0.28); blk(a2, m(o), m(o + ax * 11), wo, 43, 40, "arm3", w1=37, t1=34, ch=0.28)
        thorn(q2, [o + ax * 8, V(tw(86, 774, 38)), V(tw(80, 768, 25)), V(tw(60, 748, 17)), V(tw(38, 727, 16))], (31, 27, 22, 13, 1), out, ("dark", "dark3", "dark", "dark3"), s, t=(30, 26, 20, 12, 1), step=1.05)
        # crystals and dark plates on the leading finger
        L1, L2 = K["l1"] - K["wri"], K["l2"] - K["l1"]; up = lambda L: (V((0, 0, -1)) - L.normalized() * V((0, 0, -1)).dot(L.normalized())).normalized(); o1, o2 = up(L1), up(L2)
        for t, h, w, g in ((0.27, 30, 18.5, 12), (0.46, 20, 13, 9)): p = K["wri"] + L1 * t + o1 * 7; cry(c2, p, p + o1 * h + L1.normalized() * g, w, out, s)
        for p, r, h0, h1, w, t, mt, oo in ((K["wri"] + L1 * 0.12, K["wri"] + L1 * 0.55, 7, 7, 15, 8, "dark", o1), (K["wri"] + L1 * 0.56, K["wri"] + L1 * 1.04, 12, 14, 17, 10, "dark3", o1), (K["l1"] + L2 * 0.08, K["l1"] + L2 * 0.78, 12, 14, 17, 10, "dark3", o2)): blk(q2, m(p + oo * h0), m(r + oo * h1), V(m(oo)), w, t, mt, w1=14, t1=7, ch=0.2)
        p = K["wri"] + L1 * 0.56; blk(q2, m(p + o1 * 2), m(p + o1 * 20), V(m(L1)), 19, 10, "dark", ch=0.2); p = K["l1"] + L2 * 0.78; blk(q2, m(p + o2 * 13), m(p + o2 * 4 + L2.normalized() * 12), wo, 10, 12, "dark", w1=3, t1=3)
        # skin
        hole = lambda c_, w, h: [(c_[0] - w * 0.1, c_[1] - h / 2), (c_[0] + w / 2, c_[1] - h * 0.08), (c_[0] + w * 0.1, c_[1] + h / 2), (c_[0] - w / 2, c_[1] + h * 0.08)]
        cloth(f2, [xz("wri"), xz("l1"), xz("l2"), xz("l3"), lr("l3", "lt", 0.7), *EA, lr("m3", "mt", 0.55), xz("m3"), xz("m2"), xz("m1")], [hole(*HOLES[0]), hole(*HOLES[1])], s); cloth(f, [xz("wri"), xz("m1"), xz("m2"), xz("m3"), *EB, xz("sh"), xz("kn")], [hole(*HOLES[2])], s); cloth(f, [xz("wri"), xz("kn"), xz("sh"), xz("arm"), xz("cuf")], [], s)

STEPS = [("materials", _materials), ("body", _body), ("neck", _neck), ("head", _head), ("tail", _tail), ("shoulders", _shoulder), ("legs", _legs), ("wings", _wings)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, D, C, A, B, F, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    line = bk.glow_mat(f"{NAME}_CrystalOutline", (0.004, 0.02, 0.0), 1.0); line.use_backface_culling = True
    fams = ((B, ("bone", "bone2", "bone3"), "boneedge", 0.0075), (A, ("arm", "arm2", "arm3", "horn", "horn2", "horn3"), "armedge", 0.0065), (F, ("mem", "mem2", "mem3"), "mem3", 0.003))
    for k in list(P):                                          # dict order = parents first
        if len(P[k].bm.faces): bp.finish_edges(P[k], [M[x] for x in ("dark", "dark2", "dark3")], M["darkedge"], width=0.006)
        else: P[k].finish()
        for fam, ms, e, w in fams:
            if len(fam[k].bm.faces): bp.finish_edges(fam[k], [M[x] for x in ms], M[e], width=w)
        if len(D[k].bm.faces): D[k].finish()
        if len(C[k].bm.faces):                                  # crystals: light cut edges + dark green outline
            C[k].mats.append(M["gpale"]); e = len(C[k].mats) - 1; ob = C[k].finish(); b = ob.modifiers["BK_Bevel"]; b.width = 0.0045; b.angle_limit = math.radians(13); b.material = e; ob.data.materials[-1] = line
    if hasattr(plates, "grave_shrine"): PL.update(plates.grave_shrine(NAME, 2.5, source=(0.0, -0.9)))
    return P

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
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "knochendrache.blend")); print("BLEND saved")

FRAMES, HIT = 210, 106
BEATS = (10, 18, 44, 52, 70, 77, 86, 92, 98, 103, 108, 168, 176, 196)               # heart: calm double beats, faster and faster while he charges
# way of the light: it starts in the heart and runs through ribs + neck into the head, through the spine into the tail gem, into shoulders and wings
CHAIN = {"Body": 62, **{f"Neck{i + 1}": 68 + 5 * i for i in range(5)}, "Head": 93, "Jaw": 95, **{f"Tail{i + 1}": 70 + 4 * i for i in range(6)}, "TailTip": 94,
         **{k + e: a for e in "LR" for k, a in (("Shoulder", 70), ("ThighF", 72), ("ShankF", 77), ("FootF", 82), ("ThighH", 74), ("ShankH", 79), ("FootH", 84), ("Wing", 74), ("WingTip", 84))}}

def animate(wild=0.5, frames=FRAMES):
    """7 s loop, soul roar: the heart beats faster, green light runs from it through the bones, jaw chatters, he pulls back his neck, stamps (HIT), shoots forwards and roars a stream of
    soul flames and ghost skulls with a wing beat; light wave in the graveyard, skull piles clatter; he shakes his head and calms down."""
    import bpy
    c, L, H = bk.controller(NAME, wild), frames, HIT; b = P["Body"]; h = H + 6; e_ = h + 42                                     # h = roar starts, e_ = roar ends
    rot = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "rotation_euler", ax, keys, L, idle, math.pi / 180); loc_ = lambda k, ax, keys, idle=None: leg_rig.bake(P[k], "location", ax, keys, L, idle)
    wob = lambda v, a, n=5, st=6: [(a, 0)] + [(a + 5 + st * j, v * (-1) ** j * (1 - j / (n + 1))) for j in range(n)] + [(a + 8 + st * n, 0)]
    rattle = lambda v, a, e, st=3: [(a, 0)] + [(f, v * (-1) ** j) for j, f in enumerate(range(a + st, e, st))] + [(e + st, 0)]          # loose bones
    # body: + around X = front down
    rot("Body", 0, [(44, 0), (80, -5), (96, -6), (H, 3.5), (h + 6, 2), (e_, 2), (e_ + 34, 0)], (0.35, 3, 0.4)); rot("Body", 1, [(54, 0), (74, -2.6), (97, -2.8), (H + 2, 1.2), (h + 14, 0), (L, 0)], (0.3, 1, 1.0)); rot("Body", 2, [(44, 0), (84, -3), (H, 2), (e_, 2), (e_ + 34, 0)])
    loc_("Body", 0, [(54, 0), (74, -0.08), (97, -0.09), (H + 2, 0.03), (h + 18, 0)]); loc_("Body", 1, [(44, 0), (80, 0.12), (96, 0.14), (H + 2, -0.09), (h + 6, -0.12), (e_, -0.1), (e_ + 34, 0)]); loc_("Body", 2, [(44, 0), (80, -0.06), (97, -0.05), (H + 1, -0.12), (h + 8, -0.06), (e_, -0.05), (e_ + 34, 0)], (0.016, 3, 0))
    # neck: S-curve back, then it shoots forwards joint after joint
    for i, (bk_, fw) in enumerate(((-8, 8), (-7, 8), (-3, 2), (3, -5), (8, -9))):
        rot(f"Neck{i + 1}", 0, [(44 + 2 * i, 0), (82 + 2 * i, bk_), (H - 2 + i, bk_ * 1.12), (h + i, fw * 1.25), (h + 8 + i, fw), (e_, fw * 0.9), (e_ + 32 + i, 0)], (0.6, 3, 0.6 - 0.5 * i)); rot(f"Neck{i + 1}", 2, [(4, 0), (18 + i, 1.8), (34 + i, 1.8), (52 + i, 0), (H - 2, 0), (h + 2 + i, -0.8), (e_, -0.8), (e_ + 30 + i, 0)], (0.7, 1, 2 - 0.6 * i)); rot(f"Neck{i + 1}", 1, rattle(1.1 * (-1) ** i, h + i, e_ - 2))
    rot("Head", 0, [(44, 0), (84, 11), (H, 13), (h + 4, -13), (e_, -11), (e_ + 30, 0)], (0.8, 3, 1.6)); rot("Head", 2, [(4, 0), (18, 5), (34, 5), (52, 0), (h + 4, 0), (h + 14, -6), (h + 28, 6), (e_ - 2, 0)] + wob(9, e_ + 8)); rot("Head", 1, rattle(1.6, h + 2, e_) + wob(5, e_ + 12)[1:])
    # jaw: closes, the teeth chatter, wide open for the roar, one clap at the end
    rot("Jaw", 0, [(1, 0), (14, -5), (40, -5), (58, -10)] + [(62 + 4 * j, -6.5 if j % 2 == 0 else -11) for j in range(9)] + [(H, -11), (h + 3, 9), (h + 12, 6), (h + 24, 9), (e_, 6), (e_ + 12, -10), (e_ + 18, -5), (e_ + 23, -10), (e_ + 42, 0)], (0.6, 6, 0))
    # tail: wave from root to tip, lifts while charging, bones rattle in the roar
    for i in range(7):
        k = f"Tail{i + 1}" if i < 6 else "TailTip"; rot(k, 2, None, (2.0 + 0.5 * i, 2, -0.65 * i)); rot(k, 0, [(44 + 3 * i, 0), (86 + 2 * i, 2.8), (H + i, 2.8), (h + 4 + 2 * i, -1.0 if i < 4 else -3), (h + 14 + 2 * i, 1.6), (e_ + 30, 0)], (0.5, 2, 1 - 0.5 * i)); rot(k, 1, rattle(2.4 * (-1) ** i, h + 2 + i, e_ - 2))
    # wings: open while charging, one strong beat with the roar, half open again
    for s, e in ((1, "L"), (-1, "R")):
        rot(f"Wing{e}", 2, [(46, 0), (84, -22 * s), (H, -24 * s), (h + 6, -12 * s), (h + 18, -18 * s), (e_, -16 * s), (e_ + 34, 0)], (0.8, 1, 0.5)); rot(f"Wing{e}", 1, [(46, 0), (84, -12 * s), (H - 2, -16 * s), (h + 5, 11 * s), (h + 16, -7 * s), (h + 27, 4 * s), (e_, -3 * s), (e_ + 34, 0)], (1.5 * s, 3, 2.6)); rot(f"Wing{e}", 0, [(46, 0), (84, 4), (H, 5), (h + 5, -4), (h + 18, 0)])
        rot(f"WingTip{e}", 1, [(50, 0), (88, -3 * s), (H + 2, -4 * s), (h + 9, 5 * s), (h + 20, -3 * s), (h + 31, 1.5 * s), (e_ + 30, 0)], (0.9 * s, 3, 1.8)); rot(f"WingTip{e}", 2, [(50, 0), (90, -5 * s), (H + 2, -6 * s), (h + 10, 4 * s), (h + 24, 0)], (0.8 * s, 2, 0.4))
    # banner: hangs, only swings forwards (the body is behind it)
    rot("Banner", 0, [(44, 0), (70, -3), (90, -9), (H - 2, -12), (h + 2, -2), (h + 10, -20), (h + 19, -5), (h + 28, -14), (h + 37, -4), (e_ + 4, -8), (e_ + 16, -2), (e_ + 34, 0)], (1.2, 3, 2.0)); rot("Banner", 1, [(54, 0), (74, 4), (97, 5), (H + 6, -5), (h + 10, 4), (h + 22, -3), (h + 36, 0)], (1.5, 2, 0.6))
    # legs: all joints by IK; the left front foot lifts, hangs, hits the floor
    S_ = lambda a, b_: [((a - 735) / 100, 0.6), ((b_ - 735) / 100, 0.6)]; legs = []
    for e in "LR":
        legs.append(dict(hip=P[f"ThighF{e}"], knee=P[f"ShankF{e}"], foot=P[f"FootF{e}"], sole=S_(594, 703), path=[(70, 0, 0, 0), (80, 0.02, 0.1, 10), (90, -0.09, 0.3, 24), (98, -0.17, 0.4, 12), (101, -0.15, 0.36, 4), (H, 0, 0, 0)] if e == "L" else None)); legs.append(dict(hip=P[f"ThighH{e}"], knee=P[f"ShankH{e}"], foot=P[f"FootH{e}"], sole=S_(793, 880)))
    leg_rig.solve(b, legs, L, 0.6); sc = bpy.context.scene; r0 = {e: (P[f"Shoulder{e}"].obj.location.copy(), P[f"ThighF{e}"].pivot - b.pivot) for e in "LR"}
    for f in range(1, L + 2):                                               # shoulder armour rides on the thigh, otherwise the leg breaks through it
        sc.frame_set(f)
        for e in "LR":
            t, o = P[f"ThighF{e}"].obj, P[f"Shoulder{e}"].obj; o.location = r0[e][0] + (t.location - r0[e][1]); o.rotation_euler = [x * 0.55 for x in t.rotation_euler]; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    # heart: beat + charge, lights the ribs from inside
    charge = leg_rig.smooth([(1, 0), (56, 0), (100, 0.8), (h + 2, 1), (e_ - 8, 0.7), (e_ + 30, 0), (L + 1, 0)]); beat = lambda f: sum(math.exp(-((f - t) / (2.2 if f < t else 4.0)) ** 2) for t in BEATS) if 1 < f <= L else 0.0
    ld = bpy.data.lights.new(f"{NAME}_HeartLight", 'POINT'); ld.color = (0.25, 1.0, 0.08); ld.shadow_soft_size = 0.1; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.parent = b.obj; lo.location = p3(0, 608, 268) - b.pivot
    hm = [bk._principled(M[k]).inputs["Emission Strength"] for k in ("h0", "h1", "h2", "h3", "core")]; e0 = [x.default_value for x in hm]; ho = P["Heart"].obj
    for f in range(1, L + 2):
        v, w = beat(f) - beat(L + 1), charge(f)
        for x, y in zip(hm, e0): x.default_value = y * (1 + 0.75 * v + 0.6 * w); x.keyframe_insert("default_value", frame=f)
        ho.scale = [1 + 0.09 * v + 0.03 * w] * 3; ho.keyframe_insert("scale", frame=f); ld.energy = 1.2 + 5 * v + 7 * w; ld.keyframe_insert("energy", frame=f)
    # glow: own copy of crystal, throat and bone materials per joint, so the light can travel; bones get a green shine
    fams = {M[k]: k for k in M if k[0] == "g" and k[1:] in CRY["g"] or k in ("th0", "th1", "th2", "sign")}; green = (*bk.hex2lin("#46C814")[:3], 1)
    for n, (k, a) in enumerate(CHAIN.items()):
        done = {}
        for o in [x.obj for x in (C[k], D[k]) if x.obj]:
            for j, m in enumerate(o.data.materials):
                if m in fams: done.setdefault(m, m.copy()).name = f"{m.name}_{k}"; o.data.materials[j] = done[m]
        for m0, m in done.items(): v = 1.5 if fams[m0][0] == "t" else 0.75; plates.glow_keys(m, [(a, 0), (a + 8, 0.95 * v)] + [(a + 22, 0.4 * v)] * (a < 81) + [(H, 0.5 * v), (h + 2, 0.9 * v), (e_ + 34, 0)], c, 0.02, idle=(0.04, 3, 0.5 - 0.5 * n, L))
        if B[k].obj and k[:5] not in ("Thigh", "Shank"):
            for j, m in enumerate(B[k].obj.data.materials):
                if not m: continue
                m2 = m.copy(); m2.name = f"{m.name}_{k}"; B[k].obj.data.materials[j] = m2; s_ = bk._principled(m2).inputs; s_["Emission Color"].default_value = green; s_["Emission Strength"].default_value = 0.0; v = 0.75 if k == "Body" or k[0] in "NT" else 0.3
                bk.drive_keys(s_["Emission Strength"], "default_value", None, 0.0, [(a - 2, 0), (a + 5, v)] + [(a + 20, 0.1)] * (a < 83) + [(H, 0.1), (h + 3, 0.5 * v), (e_ - 6, 0.3 * v), (e_ + 24, 0)], c)
    plates.glow_keys(M["sign"], [(64, 0), (76, 0.9), (H, 0.6), (h + 2, 1.3), (e_ + 34, 0)], c, 0.02, idle=(0.1, 3, 0.4, L))
    for k in ("eye", "eye2"): plates.glow_keys(M[k], [(90, 0), (103, 1.7), (e_, 1.3), (e_ + 34, 0)], c, 0.03, idle=(0.12, 3, 0, L))
    _souls(c, h, e_)
    feet = [(s * x / 100, (y - 735) / 100) for s in (1, -1) for x, y in ((45, 605), (95, 596), (140, 605), (45, 700), (140, 700), (95, 650), (30, 795), (86, 795), (58, 835), (30, 878), (86, 878))]; plates.animate_grave_shrine(PL, c, L, H, feet)

def _souls(c, h, e_):
    """Soul stream out of the mouth: twisted green flames (children of the head) in two counter-rotating layers, ghost skulls with flame tails and sparks fly along. Scale 0 outside the roar."""
    import bpy
    hd = P["Head"]; o = p3(0, 588, 143); dv = V((0, -1, 0)); TILT = math.radians(12); rnd = random.Random(5); LB = 2.2; pt = lambda t, r, a: o + dv * (LB * t) + (X * math.cos(a) - Z * math.sin(a)) * r
    G = lambda *k: tuple("g" + x for x in k); T1, T2 = (G("mid", "deep2", "deep2", "mid2", "rim", "mid2"), G("mid2", "mid", "deep2", "mid", "pale", "rim")), (G("deep2", "deep", "deep", "deep2", "mid", "mid2"), G("mid", "deep2", "deep", "deep2", "mid2", "mid"))
    R_ = lambda t, r, a0: [pt(t, r, a0 + math.pi / 3 * i) for i in range(6)]
    T3 = (G("mid2", "mid", "mid", "rim", "pale", "rim"), G("rim", "mid2", "mid", "rim", "pale", "pale"))
    for nm, n, sg, r0, r1, w0, col in (("In", 6, 1, 0.05, 0.10, 0.09, T1), ("Out", 11, -1, 0.10, 0.24, 0.09, T2)):
        q = bp.FPart(f"{NAME}_Soul{nm}", o, hd)
        if nm == "In": bp.loft(q, [R_(0, 0.04, 0), R_(0.12, 0.09, 0.2), R_(0.5, 0.13, 0.6), R_(0.8, 0.15, 0.9), R_(1.2, 0.015, 1.2)], lambda j: M[("gpale", "grim", "gmid2", "gpale", "grim", "gmid2")[j]])          # bright core
        for i in range(n):                                                  # one flame = two pieces, the outer one curls away
            t = 0.04 + 0.72 * i / n; a = 2.4 * i; r = r0 + (r1 - r0) * t; A, B_, C_ = pt(t, r, a), pt(t + 0.2, r + 0.05 + 0.05 * t, a + 0.4), pt(t + 0.5, r + 0.17 * t + 0.01, a + 1.15); w = w0 + 0.10 * t; nn = A - o - dv * (LB * t)
            bp.chunk(q, A, B_, nn, w * 0.6, w * 0.55, w, w * 0.85, M[col[0][4]], ch=0.28); bp.cut(q, B_ - (C_ - B_) * 0.05, C_, w * 1.04, nn, M, T3 if i % 3 == 0 else col, waist=0.25, foot=0.9, th=0.85)
        q.finish(); q.obj.rotation_mode = 'YXZ'; q.obj.rotation_euler[0] = TILT
        for ax in range(3): bk.drive_keys(q.obj, "scale", ax, 0.0, [(h - 1, 0), (h + 5, 1.1), (h + 14, 0.94), (h + 24, 1.08), (e_ - 8, 1.0), (e_ + 2, 0)], c)
        bk._drv(q.obj, "rotation_euler", 1, f"{sg * 0.2}*(frame-{h})*smoothstep({h - 2},{h - 1},frame)*(1-smoothstep({e_ + 6},{e_ + 7},frame))", c)
    sc = bpy.context.scene; sc.frame_set(h + 14); bpy.context.view_layer.update(); W = hd.obj.matrix_world.copy(); sc.frame_set(1); d0 = V((0, -math.cos(TILT), -math.sin(TILT))); mo = W @ (o + d0 * 0.3 - hd.pivot); wd = (W.to_3x3() @ d0).normalized(); u = wd.cross(Z).normalized(); v_ = u.cross(wd)
    SK = dict(bone=M["gmid2"], bone2=M["gdeep2"], bone3=M["grim"], ink=M["void"])
    for i in range(7):                                                      # ghost skulls: spiral out of the mouth, grow, dissolve
        ph = 2.4 * i; s = rnd.uniform(0.42, 0.54); q = bp.FPart(f"{NAME}_Ghost{i + 1}", mo, bevel=False); iq = bp.FPart(f"{NAME}_Ghost{i + 1}_Ink", mo, q, outline=False, bevel=False); cc = mo - Z * s * 0.5; plates.skull_stone(q, iq, cc, 0, s, SK)
        for x, z, l, w in ((0, 0.62, 1.15, 0.5), (0.26, 0.42, 0.85, 0.36), (-0.26, 0.42, 0.85, 0.36), (0, 0.24, 0.7, 0.34)): A = cc + V((x, 0.3, z)) * s; bp.cut(q, A, A + V((x * 0.5, l, 0.12)) * s, w * s, V((x, 0, z - 0.4)), M, T2, waist=0.3, foot=0.9, th=0.9)
        q.finish(); iq.finish(); a, T = h + 2 + 5 * i, rnd.uniform(26, 32); U = f"min(max((frame-{a:.1f})/{T:.1f},0),1)"; ln = rnd.uniform(2.1, 2.7); rr = rnd.uniform(0.45, 0.65)
        for ax in range(3):
            bk._drv(q.obj, "location", ax, f"{mo[ax]:.3f}+{wd[ax] * ln:.3f}*{U}+{rr * u[ax]:.3f}*{U}*sin(5*{U}+{ph:.2f})+{rr * v_[ax] + (0.25 if ax == 2 else 0):.3f}*{U}*cos(5*{U}+{ph:.2f})", c); bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.3,{U})*(1-smoothstep(0.72,1,{U}))", c)
        bk._drv(q.obj, "rotation_euler", 1, f"0.35*sin(9*{U}+{ph:.2f})", c); q.obj.rotation_euler[0] = math.asin(-wd.z) * 0.6
    for i in range(30):                                                     # sparks
        d = (wd + V([rnd.uniform(-0.32, 0.32) for _ in range(3)])).normalized(); vv = d * rnd.uniform(1.3, 2.4); s = rnd.uniform(0.03, 0.065); q = bp.FPart(f"{NAME}_Spark{i + 1:02d}", mo); bp.cut(q, mo - d * s * 1.4, mo + d * s * 2.4, s * 1.5, V((1, 0.2, 0.3)), M, T1, waist=0.4, foot=0.3); q.finish(); a, T = h + 2 + 34 * i / 30, rnd.uniform(16, 24); U = f"min(max((frame-{a:.1f})/{T:.1f},0),1)"
        for ax in range(3): bk._drv(q.obj, "location", ax, f"{mo[ax]:.4f}+{vv[ax]:.4f}*{U}" + (f"+0.5*{U}*{U}" if ax == 2 else ""), c); bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.15,{U})*(1-smoothstep(0.6,1,{U}))", c)
        bk._drv(q.obj, "rotation_euler", i % 3, f"2.5*{U}", c)
    ld = bpy.data.lights.new(f"{NAME}_SoulLight", 'POINT'); ld.energy = 0.0; ld.color = (0.3, 1.0, 0.1); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = mo + wd * 0.6; bk.drive_keys(ld, "energy", None, 0.0, [(h - 1, 0), (h + 5, 40), (h + 14, 28), (h + 26, 38), (e_ - 6, 32), (e_ + 4, 0)], c)

def stage_clip(res=1080):
    import bpy
    sc = bpy.context.scene; sc.frame_set(96); bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=24.0, elevation=9.0, lens=85, res=res, margin=0.65); sc.camera.data.shift_y -= 0.06; sc.frame_set(1)

def stage(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=19.0, elevation=9.0, lens=85, res=res, margin=0.68)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
