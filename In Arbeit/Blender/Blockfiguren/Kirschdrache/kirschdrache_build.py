"""Kirschdrache - Eastern cherry-blossom dragon, built with the blocky-figure skills (/blockfigur) from Konzept/kirschdrache_konzept.webp (views) and
Konzept/kirschdrache_details.webp (8 close-ups). Everything is measured in sheet pixels.

Headless: blender -b --factory-startup --python kirschdrache_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
import leg_rig; importlib.reload(leg_rig)
bk.WELD = True
from mathutils import Vector, Matrix

NAME = "Kirschdrache"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN
# boss, serpentine body on four splayed legs, no wings, mouth open, round cherry-blossom courtyard. Model faces -Y, its LEFT = +X, mirror-symmetrical.
# ALL COORDINATES ARE SHEET PIXELS (100 px = 1 BU): x = column of the FRONT view - 170, y = column of the SIDE view (578 = plate centre), z = row (359 = floor)
# measured: height 349 px (antler tips row 10), length 490 px (snout 330 .. tail fan 820), front feet +-150, hind feet +-140, head width +-42, mane +-88
# PARTS LIST  head: snout with 2 nostrils, 2 glowing eyes, 2 gold brow plates, gold nose ridge, 2 small gold horns, upper teeth + 2 fangs, lower jaw with teeth + 2 fangs, tongue,
#   2 whiskers, pink mane (3 layers), chin beard;  antlers: 2 x (3 tines with gold tips, gold base ring, 3 blossoms), 2 lanterns (gold caps, 8 glowing windows, knot, tassel)
#   neck + body + tail: 18 scale segments (red, printed studs + gold lattice), cream belly plates with gold edges, pink spine fur, 5 back blossoms
#   chest: gold armour with 2 wine panels + gold scrolls, blossom brooch on a gold flower, 2 gold pauldrons with upturned tips, red knot with gold cap + tassel
#   legs: 4 x (upper leg, gold cuff with 2 bands, paw with 3 toes + thumb, 4 gold claws, elbow fur tuft, pink sparks at the claws);  tail: gold ring, pink fan (3 layers), red knot tassel
# CONFLICTS  side view draws the hind legs twice (x 590-690 and 720-800) -> one pair at y 752 (top + 3/4 + back show 4 legs);  feet: front 4 claws, callout 5, prompt 3 + thumb -> 3 + thumb
#   back view shows no tail curl above the body -> the pink fan behind the head IS the tail fan (same rows as in the side view)
PLAN = {"category": "boss", "preset": "studio"}
COL = dict(red="#B8142F", red2="#9C0F27", red3="#C92740", pink="#FA9DB8", pink2="#EE7C9F", pink3="#FDBCCD", pink4="#FFE1E8", lred="#C21A35", lred2="#A3132B", lred3="#D23149", gold="#F2B33D", gold2="#D69527", gold3="#F7C964",
           cream="#F4DCD3", cream2="#E6C4B8", wine="#5E0E1F", wine2="#490A17", wine3="#741A2C", mouth="#9C1E3A", tongue="#E8668F", ink="#12080B",
           rededge="#E8566C", goldedge="#FFE09A", furedge="#FFD6E7", wineedge="#94304A")
LIGHT = 1.0
TOP = 0.6; Y0 = 578; GR = 359
M, P, G, K, W, E, D, PL = {}, {}, {}, {}, {}, {}, {}, {}
V = Vector; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

def p3(x, y, z): return V((x / 100, (y - Y0) / 100, (GR - z) / 100 + TOP))
mir = lambda s, p: (s * p[0], p[1], p[2])
wd = lambda v: V((v[0], v[1], -v[2]))                                        # pixel direction -> world direction

def part(key, pivot, parent=None):
    """One joint = red scales P + gold G + pink fur/flowers K + wine W + cream E (each family has its own edge colour) + decals D (glow, no outline)."""
    q = P[key] = bp.FPart(f"{NAME}_{key}", p3(*pivot), P.get(parent)); mk = lambda n, **k: bp.FPart(f"{NAME}_{key}_{n}", p3(*pivot), q, **k)
    G[key] = mk("Gold"); K[key] = mk("Fur"); W[key] = mk("Wine"); E[key] = mk("Cream"); D[key] = mk("Print", outline=False, bevel=False); return q, G[key], K[key], W[key], E[key], D[key]

def lattice(m, hx, k=5, w=0.09):
    """Gold lattice lines every k printed studs (the scale pattern of the concept)."""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; sep = next(n for n in nt.nodes if n.type == 'SEPXYZ'); bs = bk._principled(m); src = bs.inputs['Base Color'].links[0].from_socket; f = []
    for comp in ('X', 'Y'):
        a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 1 / k; a.inputs[2].default_value = 0.5; L(sep.outputs[comp], a.inputs[0])   # +0.5: tiny faces (uv 0,0) are not on a line
        p = N('ShaderNodeMath'); p.operation = 'PINGPONG'; p.inputs[1].default_value = 0.5; L(a.outputs[0], p.inputs[0])
        t = N('ShaderNodeMath'); t.operation = 'LESS_THAN'; t.inputs[1].default_value = w / k; L(p.outputs[0], t.inputs[0]); f.append(t)
    mx = N('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(f[0].outputs[0], mx.inputs[0]); L(f[1].outputs[0], mx.inputs[1])
    mi = N('ShaderNodeMix'); mi.data_type = 'RGBA'; L(mx.outputs[0], mi.inputs['Factor']); L(src, mi.inputs[6]); mi.inputs[7].default_value = (*bk.hex2lin(hx)[:3], 1); L(mi.outputs[2], bs.inputs['Base Color'])

def _materials():
    h = bk.hex2lin
    for k in COL:
        red = k in ("red", "red2", "red3"); M[k] = bk.stud_mat(f"{NAME}_{k}", h(COL[k]), studs=red, rough=0.4 if "gold" in k else 0.6, cell=0.07, stud=0.62, contrast=0.8)
        bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.35 if "gold" in k else 0.12
        if red: lattice(M[k], "#E9A53A")
    def glow(k, hx, e, base=0.5):
        c = h(hx)[:3]; m = M[k] = bk.glow_mat(f"{NAME}_{k}", c, e); s = bk._principled(m).inputs; s['Base Color'].default_value = (*[x * base for x in c], 1); s['Roughness'].default_value = 0.35
    for k, hx, e in (("eye", "#FF4FA0", 1.6), ("eye2", "#FFD2E6", 2.0), ("win", "#FF6FAE", 1.1), ("win2", "#FFC15A", 1.0), ("spark", "#FF4FA0", 1.3)): glow(k, hx, e)

FUR = lambda: dict(rim=M["pink3"], deep=M["pink2"], deep2=M["pink2"], mid=M["pink"], mid2=M["pink"], pale=M["pink4"])
FL = lambda: dict(petal=M["pink"], petal2=M["pink2"], petal_in=M["pink4"], gold=M["gold"], gold2=M["gold2"])
def fur(q, a, b, w, n=(1, 0, 0), s=1, th=4.5, bend=0.0): bp.leaf(q, p3(*mir(s, a)), p3(*mir(s, b)), w / 100, V(mir(s, n)), th / 100, FUR(), bend=bend)
def flower(q, c, n, r, s=1, cup=16, turn=0.0): plates.blossom(q, p3(*mir(s, c)), V(mir(s, n)), r / 100, FL(), cup=cup, turn=turn)

# ---------------------------------------------------------------- shared shapes (same as Knochendrache)
def blk(q, a, b, front, w, t, mat="red", w1=None, t1=None, ch=0.16): bp.chunk(q, p3(*a), p3(*b), front, w / 100, t / 100, (w1 or w) / 100, (t1 or t) / 100, M[mat], ch=ch)
def plate(q, pts, n, t, mat, bevel=0.0):
    """Flat plate: polygon (pixels) as the outer face, t pixels thick against n; a bigger polygon becomes one closed solid."""
    f = [p3(*p) for p in pts]; n = V(n).normalized(); b = [p - n * t / 100 for p in f]; c = sum(f, V()) / len(f)
    if bevel: f = [c + (p - c) * (1 - bevel) for p in f]
    bp.loft(q, [b, f], M[mat])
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
def shell(q, rings, mats, s=1):
    """Closed solid through rings of pixel points."""
    bp.loft(q, [[p3(*mir(s, x)) for x in r] for r in rings], M[mats] if isinstance(mats, str) else (lambda j: M[mats[j % len(mats)]]))
def thorn(q, pts, ws, n, mats, s=1, t=None, ch=0.26, step=1.12):
    """Horn of separate pieces: every piece starts a step wider than the one before ended; the last one runs to a point."""
    t = t or ws
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V(a), V(b); d = (b - a).normalized() * (1.2 if i else 0); e = step if i else 1.0; l = i == len(pts) - 2; bp.chunk(q, p3(*mir(s, a - d)), p3(*mir(s, b)), V(mir(s, n)), ws[i] * e / 100, t[i] * e / 100, (0.9 if l else ws[i + 1]) / 100, (0.9 if l else t[i + 1]) / 100, M[mats[i % len(mats)]], ch=ch)

# ---------------------------------------------------------------- spine: neck, body and tail as one chain of scale segments
SP = [(438, 138, 24, 24), (462, 160, 27, 28), (452, 189, 30, 31), (434, 221, 36, 35), (448, 252, 50, 42), (482, 274, 49, 36), (522, 275, 47, 34), (562, 259, 45, 33),
      (602, 243, 44, 33), (642, 237, 43, 33), (682, 247, 42, 32), (716, 262, 40, 31), (750, 263, 37, 29), (778, 244, 34, 28), (790, 211, 32, 27), (790, 179, 30, 25),
      (785, 150, 28, 24), (786, 124, 26, 22), (794, 104, 23, 20), (806, 90, 20, 17), (818, 80, 16, 14)]
# neck: high S - from the back of the head it swings back, then forward and down into the chest, cream throat in front (concept SIDE)
# body waves: low behind the chest, hump in the middle, low at the hips; the tail rises as an S and ends in a gold ring and a fountain plume (body sheet)
OWN = ["Neck2", "Neck2", "Neck1"] + ["Body"] * 9 + ["Tail1"] * 2 + ["Tail2"] * 2 + ["Tail3"] * 2 + ["Tail4"] * 2
def sp(u):
    """Point on the spine (Catmull-Rom through SP, float index): centre (0, y, z), tangent t (towards the tail), dorsal normal n, half width w, half height h - all in pixels."""
    i = max(0, min(len(SP) - 2, int(u))); f = u - i; Q = [V(SP[max(0, min(len(SP) - 1, j))]) for j in (i - 1, i, i + 1, i + 2)]
    a = 0.5 * (2 * Q[1] + (Q[2] - Q[0]) * f + (2 * Q[0] - 5 * Q[1] + 4 * Q[2] - Q[3]) * f * f + (3 * Q[1] - Q[0] - 3 * Q[2] + Q[3]) * f ** 3)
    d = 0.5 * ((Q[2] - Q[0]) + 2 * (2 * Q[0] - 5 * Q[1] + 4 * Q[2] - Q[3]) * f + 3 * (3 * Q[1] - Q[0] - 3 * Q[2] + Q[3]) * f * f)
    t = V((0, d[0], d[1])).normalized(); n = V((0, t.z, -t.y)); return V((0, a[0], a[1])), t, n, a[2], a[3]
OCT = ((1, 0.52), (0.62, 1), (-0.62, 1), (-1, 0.52), (-1, -0.52), (-0.62, -1), (0.62, -1), (1, -0.52))
BELLY = ((1.05, -0.42), (0.7, -1.08), (-0.7, -1.08), (-1.05, -0.42), (-0.95, -0.42), (-0.6, -0.97), (0.6, -0.97), (0.95, -0.42))
BELLYN = ((1.07, 0.0), (1.07, -0.53), (0.66, -1.07), (-0.66, -1.07), (-1.07, -0.53), (-1.07, 0.0), (-0.95, 0.0), (-0.95, -0.5), (-0.6, -0.95), (0.6, -0.95), (0.95, -0.5), (0.95, 0.0))     # wide cream throat
BELLY2 = ((0.55, -0.92), (-0.55, -0.92), (-0.5, -1.08), (0.5, -1.08))      # narrow cream strip on the back of the rising tail
def _spine():
    for k in ("Body", "Neck1", "Neck2", "Tail1", "Tail2", "Tail3", "Tail4"):
        part(k, (0, SP[{"Neck2": 2, "Neck1": 3, "Body": 8, "Tail1": 12, "Tail2": 14, "Tail3": 16, "Tail4": 18}[k]][0], SP[{"Neck2": 2, "Neck1": 3, "Body": 8, "Tail1": 12, "Tail2": 14, "Tail3": 16, "Tail4": 18}[k]][1]), {"Neck2": "Neck1", "Neck1": "Body", "Body": None, "Tail1": "Body", "Tail2": "Tail1", "Tail3": "Tail2", "Tail4": "Tail3"}[k])
    for i in range(len(SP) - 1):
        k = OWN[i]
        q, g, e = P[k], G[k], E[k]
        ring = lambda u, sh, S, gr=0: [p3(*(sp(u)[0] + X * (a * (sp(u)[3] + gr)) + sp(u)[2] * (b * (sp(u)[4] + gr)) + sp(u)[1] * sh)) for a, b in S]
        US = ((i, -1.5), (i + 1 / 3, 0), (i + 2 / 3, 0), (i + 1, 1.5))          # 4 rings per scale segment: the chain bends smoothly
        bp.loft(q, [ring(u, sh, OCT) for u, sh in US], lambda j: M[("red", "red3", "red3", "red", "red2", "red2", "red2", "red2")[j]])
        if i < 12:                                                          # thin seam between belly plates (seen from below)
            c, t, n, w, h = sp(i); bp.bar(e, p3(*(c - n * (h * 1.1) + X * (w * 0.66))), p3(*(c - n * (h * 1.1) - X * (w * 0.66))), V(wd(-n)), 0.025, 0.02, M["cream2"])
        if i < 13: bp.loft(e, [ring(u, sh * 3, (BELLYN if i < 3 else BELLY) if i < 12 else BELLY2) for u, sh in ((i, -0.8), (i + 1 / 3, 0), (i + 2 / 3, 0), (i + 1, 0.8))], M["cream"])        # cream belly plate (gold edge) on the lower side / back of the rising tail
    # pink fur crest (body sheet): two rows of broad leaf blades lying back, forming chevrons seen from above; blossoms sit on top of the spine
    u, j = 4.6, 0
    while u < 12.9:
        c, t, n, w, h = sp(u); k = OWN[int(u)]; p = (u - 4.6) / 8.3; L = (34 + 22 * math.sin(math.pi * p) ** 0.7) * (0.88 + 0.24 * ((j * 0.618) % 1)); r = c + n * (h * 0.82)
        for s in (1, -1): fur(K[k], r + X * (s * w * 0.3), r + X * (s * w * 0.3) + (n * 0.45 + t * 0.85 + X * (s * 0.25)).normalized() * L, 48, (s, 0, 0.35), bend=0.25)
        u += 0.62; j += 1
    for u, r, tn, sx in ((5.4, 21, 0.2, 1), (7.4, 23, 0.9, -1), (9.4, 23, 0.4, 1), (11.4, 21, 1.2, -1)):     # big blossoms on top of the spine, tilted to alternate sides
        c, t, n, w, h = sp(u); flower(K[OWN[int(u)]], c + n * (h + 18) + X * (sx * 16) - t * 4, wd(n * 0.6 + X * (sx * 0.75) - t * 0.2), r * 1.1, cup=22, turn=tn)
    # hindquarters: blossom with a fur collar on the back of the tail root
    c, t, n, w, h = sp(13.3); k = K[OWN[13]]
    for xs in (-1, -0.5, 0, 0.5, 1): r = c - n * (h * 0.8) + X * (xs * w * 0.5); fur(k, r, r + (-t * 0.75 - n * 0.45 + X * (xs * 0.55)).normalized() * 40, 30, (0, 0.6, -0.8), bend=0.2)
    flower(k, c - n * (h + 6), wd(-n * 0.9 - t * 0.3), 17, cup=24, turn=0.5)
    # tail: plain red column rising behind the hips; gold ring near the tip, a fountain plume of broad blades from the tip, knot hanging on the back
    c, t, n, w, h = sp(19.0); g = G["Tail4"]; bp.loft(g, [[p3(*(c + X * (a * (w + 4)) + n * (b * (h + 4)) + t * dt)) for a, b in OCT] for dt in (-6, 6)], M["gold"])
    c, t, n, w, h = sp(19.95); k = K["Tail4"]
    for ang, L in ((-1.1, 52), (-0.75, 64), (-0.4, 74), (-0.05, 80), (0.3, 78), (0.65, 72), (1.0, 64), (1.35, 52)):
        dv = (t * math.cos(ang) + n * math.sin(ang)).normalized(); fur(k, c - t * 4, c + dv * L, 44, (1, 0, 0), bend=0.25)
        for s in (1, -1): fur(k, c - t * 6, c + (dv * 0.85 + X * (s * 0.45)).normalized() * L * 0.8, 36, (0.9, 0, s * 0.45), bend=0.2)
    c, t, n, w, h = sp(19.0); kc = c - n * (h + 6); g = G["Tail4"]; bp.bar(g, p3(*(c - n * (h + 2))), p3(*(kc + V((0, 0, 4)))), V((1, 0, 0)), 0.04, 0.04, M["gold"])
    q, g, k, w, e, d = part("TailTassel", tuple(kc), "Tail4"); knot(q, g, tuple(kc + V((0, 0, 10))), 0.75, kc.z + 48)

def knot(q, g, c, k, z1):
    """Red Chinese knot (diamond + 5 loops) facing -Y at c, gold cap, tassel down to row z1. k = size factor."""
    f = loc(1, c, (1, 0, 0), (0, 0, -1)); pl(q, f, [(0, 9 * k), (9 * k, 0), (0, -9 * k), (-9 * k, 0)], -3 * k, 3 * k, "lred", 0.85); pl(q, f, [(0, 5 * k), (5 * k, 0), (0, -5 * k), (-5 * k, 0)], 3 * k, 4.2 * k, "lred2", 0.8)
    for x, y in ((-12, 3), (12, 3), (-8, -9), (8, -9), (0, 12)):
        R = [(x * k + 5.5 * k * math.cos(a), y * k + 5.5 * k * math.sin(a)) for a in [math.pi / 3 * j for j in range(7)]]
        for (a0, b0), (a1, b1) in zip(R, R[1:]): bp.bar(q, f(a0, b0, 0), f(a1, b1, 0), V((0, -1, 0)), 0.034 * k, 0.03 * k, M["lred3"])
    o = lambda z, r: [p3(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for a in [math.pi / 4 * j + 0.39 for j in range(8)]]; z0 = c[2] + 14 * k
    bp.loft(g, [o(z0, 4 * k), o(z0 + 5 * k, 5 * k)], M["gold"]); bp.loft(q, [o(z0 + 5 * k, 5.5 * k), o(z0 + 10 * k, 6.5 * k), o(z1, 9.5 * k), o(z1 + 1, 8 * k)], lambda j: M["lred" if j % 2 else "lred2"])

# ---------------------------------------------------------------- head
def _head():
    q, g, k, w, e, d = part("Head", (0, 438, 135), "Neck2")
    R6 = lambda y, x, zt, zb: [(x * 0.55, y, zt), (x, y, zt + (zb - zt) * 0.3), (x, y, zb - 6), (x * 0.6, y, zb), (-x * 0.6, y, zb), (-x, y, zb - 6), (-x, y, zt + (zb - zt) * 0.3), (-x * 0.55, y, zt)]
    shell(q, [R6(452, 26, 102, 150), R6(426, 40, 88, 150), R6(404, 37, 95, 140)], ("red3", "red", "red", "red2", "red2", "red", "red", "red3"))
    shell(q, [R6(406, 30, 98, 137), R6(370, 25, 102, 137), R6(338, 22, 105, 136), R6(333, 19, 108, 133)], ("red3", "red", "red", "red2", "red2", "red", "red", "red3"))
    for s in (1, -1): blk(d, (s * 9, 334, 117), (s * 9, 331, 117), (0, 0, 1), 7, 6, "ink")                                       # nostrils
    blk(g, (0, 340, 104), (0, 402, 95), (0, 0, 1), 11, 6, "gold", w1=15)                                                     # nose ridge
    shell(w, [R6(398, 20, 137, 174), R6(352, 17, 137, 178)], "mouth")                                                       # mouth inside
    for s in (1, -1):
        blk(g, (s * 9, 392, 109), (s * 42, 412, 92), (s * 0.3, -1, 0.5), 13, 11, "gold", w1=16)                                 # brow angled down to the nose
        blk(g, (s * 40, 410, 93), (s * 40, 438, 98), (s, -0.3, 0.6), 9, 7, "gold2")
        f = loc(s, (31, 397, 119), (0.83, 0.55, 0), (0, 0, -1)); pl(d, f, ((-13.5, 5.5), (-9.5, -4), (11, -9.5), (15, -2.5), (7, 7)), -2, 3, "eye", 0.9); pl(d, f, ((-1, 1.5), (3, -3), (7, -3), (5.5, 1.5)), 3, 4.2, "eye2")
        thorn(g, [(40, 412, 94), (44, 414, 72), (47, 419, 52), (49, 427, 33)], (14, 12, 9, 1), (0, -1, 0), ("gold", "gold3"), s, step=1.08)     # small horns
        for y in range(344, 398, 9): blk(q, (s * 21, y, 135), (s * 21, y, 142), (s, 0, 0), 6, 7, "cream")                   # upper teeth
        thorn(q, [(15, 342, 134), (15, 343, 148), (14, 345, 163)], (8, 7, 1), (0, -1, 0), ("cream", "cream2"), s, step=1.0)   # upper fang
        # whisker
        pts = [(20, 345, 131), (48, 350, 142), (78, 355, 156), (104, 359, 170), (122, 362, 178), (133, 364, 171), (132, 365, 159), (122, 366, 155), (115, 367, 162), (119, 368, 170), (126, 368, 166)]
        for a, b in zip(pts, pts[1:]): bp.bar(k, p3(*mir(s, a)), p3(*mir(s, b)), V((0, -1, 0.3)), 0.055, 0.045, M["pink3"])
        # antler: wine branches, gold tips and base ring, 3 blossoms
        bone(w, [(30, 432, 92), (50, 445, 70), (70, 458, 48)], (14, 13, 12), (0, -1, 0), ("wine", "wine3"), s=s)
        bone(w, [(70, 458, 48), (62, 460, 29)], (11, 10), (0, -1, 0), ("wine3",), s=s); bp.chunk(g, p3(s * 62, 460, 32), p3(s * 57, 462, 12), V((0, -1, 0)), 0.15, 0.15, 0.12, 0.12, M["gold"]); bp.chunk(g, p3(s * 57, 462, 13), p3(s * 56, 462, 7), V((0, -1, 0)), 0.1, 0.1, 0.07, 0.07, M["gold3"])
        bone(w, [(70, 458, 48), (82, 468, 31)], (11, 10), (0, -1, 0), ("wine",), s=s); bp.chunk(g, p3(s * 82, 468, 34), p3(s * 87, 476, 14), V((0, -1, 0)), 0.15, 0.15, 0.12, 0.12, M["gold"]); bp.chunk(g, p3(s * 87, 476, 15), p3(s * 88, 478, 9), V((0, -1, 0)), 0.1, 0.1, 0.07, 0.07, M["gold3"])
        bone(w, [(52, 447, 66), (80, 462, 64), (100, 478, 62), (112, 490, 60)], (11, 10, 10, 9), (0, 0, 1), ("wine3", "wine", "wine3"), s=s)
        bp.chunk(g, p3(s * 112, 490, 63), p3(s * 118, 494, 46), V((0, -1, 0)), 0.14, 0.14, 0.11, 0.11, M["gold"]); bp.chunk(g, p3(s * 118, 494, 47), p3(s * 119, 495, 41), V((0, -1, 0)), 0.09, 0.09, 0.06, 0.06, M["gold3"]); bp.chunk(g, p3(s * 29, 431, 97), p3(s * 34, 435, 86), V((0, -1, 0)), 0.19, 0.19, 0.18, 0.18, M["gold"])
        for c, r, tn in (((68, 452, 50), 14, 0.3), ((94, 468, 59), 12, 1.0), ((58, 456, 30), 11, 0.6)): flower(k, c, (0.2, -1, 0.35), r, s, cup=14, turn=tn)
        # mane: three layers round the head, the outer ones point backwards
    for ry0, r0, ry1, r1, n, ph, wb in ((418, 30, 448, 70, 13, 0.0, 26), (440, 34, 505, 90, 15, 0.5, 32), (470, 38, 560, 84, 13, 0.25, 32), (500, 36, 568, 92, 11, 0.7, 34)):
        for j in range(n):
            a = 2 * math.pi * (j + ph) / n; sx, cz = math.sin(a), math.cos(a); kz = 1.0 if cz > 0 else 1.15
            if ry0 < 460 and cz < -0.45: continue                       # keep the throat free (concept: cream neck visible below the jaw)
            fur(k, (r0 * sx, ry0, 128 - r0 * cz), (r1 * sx, ry1, 128 - r1 * cz * kz), wb, (0.25 * cz * (1 if sx >= 0 else -1), -1, 0.25 * abs(sx)))
    # lanterns hang from the outer antler tips
    for s, e_ in ((1, "L"), (-1, "R")): lantern(s, e_)
    # jaw
    q, g, k, w, e, d = part("Jaw", (0, 412, 145), "Head"); pv = p3(0, 412, 145); RJ = Matrix.Translation(pv) @ Matrix.Rotation(math.radians(9), 4, "X") @ Matrix.Translation(-pv)
    for fp in (q, g, k, w, e, d): fp.frame = RJ
    shell(q, [R6(414, 27, 140, 168), R6(384, 22, 155, 184), R6(352, 18, 165, 187), R6(347, 15, 168, 185)], ("red2", "red", "red", "red2", "red2", "red", "red", "red2"))
    blk(q, (0, 400, 161), (0, 362, 168), (0, 0, 1), 26, 6, "tongue", w1=18)                                                  # tongue
    plate(e, [(-13, 352, 189), (13, 352, 189), (19, 404, 174), (-19, 404, 174)], (0, 0, 1), 3, "cream")               # cream chin
    for s in (1, -1):
        for y in range(360, 400, 9): blk(q, (s * 17, y, 157 + (400 - y) * 0.2), (s * 17, y, 150 + (400 - y) * 0.2), (s, 0, 0), 6, 6, "cream")
        thorn(q, [(12, 354, 166), (12, 353, 155), (12, 352, 146)], (7, 6, 1), (0, -1, 0), ("cream", "cream2"), s, step=1.0)
    for x, y, l in ((0, 362, 30), (11, 368, 27), (-11, 368, 27), (21, 378, 22), (-21, 378, 22)): fur(k, (x, y, 182), (x * 1.5, y - 8, 182 + l), 20, (0, -1, 0))      # chin beard

def lantern(s, e):
    q, g, k, w, e_, d = part(f"Lantern{e}", (s * 112, 490, 62), "Head"); cx, cy = s * 112, 490
    oc = lambda r, z: [p3(cx + r * math.cos(a), cy + r * math.sin(a), z) for a in [math.pi / 4 * j + math.pi / 8 for j in range(8)]]
    bp.bar(w, p3(cx, cy, 61), p3(cx, cy, 73), V((0, -1, 0)), 0.03, 0.03, M["wine"])
    bp.loft(g, [oc(7, 72), oc(11, 75), oc(11, 79)], M["gold"]); bp.loft(q, [oc(13, 79), oc(18, 86), oc(18, 104), oc(13, 111)], lambda j: M[("lred", "lred3", "lred", "lred2", "lred2", "lred", "lred3", "lred")[j]])
    bp.loft(g, [oc(12, 110), oc(12, 115), oc(8, 117)], M["gold"])
    for j in (1, 3, 5, 7):                                                  # glowing windows on 4 faces
        a0, a1 = math.pi / 4 * j + math.pi / 8 + 0.17, math.pi / 4 * (j + 1) + math.pi / 8 - 0.17; pt = lambda a, r, z: p3(cx + r * math.cos(a), cy + r * math.sin(a), z)
        bp.hexa(d, [pt(a0, 17.6, 89), pt(a1, 17.6, 89), pt(a1, 17.6, 101), pt(a0, 17.6, 101)], [pt(a0, 18.6, 90), pt(a1, 18.6, 90), pt(a1, 18.6, 100), pt(a0, 18.6, 100)], M["win"])
    for sy in (1, -1): plates.blossom(d, p3(cx, cy + sy * 19.4, 95), V((0, sy, 0)), 0.07, dict(petal=M["cream"], petal2=M["cream2"], petal_in=M["pink4"], gold=M["gold"], gold2=M["gold2"]), cup=8)
    o = lambda z, r: [p3(cx + r * math.cos(a), cy + r * math.sin(a), z) for a in [math.pi / 4 * j for j in range(8)]]
    bp.loft(q, [o(118, 3), o(121, 5), o(124, 3)], M["lred3"]); bp.loft(g, [o(125, 3.5), o(128, 4.5)], M["gold"]); bp.loft(q, [o(128, 4.5), o(132, 5), o(144, 6.5), o(146, 5.5)], lambda j: M["lred" if j % 2 else "lred2"])

# ---------------------------------------------------------------- chest: breast, gold armour, brooch, pauldrons, knot
def _chest():
    q, g, k, w, e, d = P["Body"], G["Body"], K["Body"], W["Body"], E["Body"], D["Body"]
    B8 = lambda y, x, zt, zb: [(x * 0.6, y, zt), (x, y, zt + 14), (x, y, zb - 12), (x * 0.6, y, zb), (-x * 0.6, y, zb), (-x, y, zb - 12), (-x, y, zt + 14), (-x * 0.6, y, zt)]
    shell(q, [B8(386, 38, 238, 292), B8(404, 54, 230, 299), B8(440, 58, 228, 300), B8(476, 53, 230, 300)], ("red3", "red", "red", "red2", "red2", "red", "red", "red3"))
    plate(e, [(-30, 383.5, 232), (30, 383.5, 232), (30, 383.5, 294), (-30, 383.5, 294)], (0, -1, 0), 4, "cream")
    f = loc(1, (0, 381, 250), (1, 0, 0), (0, 0, -1)); A = [(0, 22), (22, 26), (48, 30), (70, 32), (78, 20), (70, 4), (50, -4), (28, -10), (12, -18), (0, -22)]; A = A + [(-x, y) for x, y in reversed(A[1:-1])]
    pl(g, f, A, 0, 6, "gold", 0.95)
    for s in (1, -1):
        pl(w, f, [(s * x, y) for x, y in ((26, 18), (56, 24), (64, 14), (56, 2), (30, -2))], 5.5, 7.5, "wine", 0.9)
        sc = [(36, 8), (46, 15), (55, 11), (52, 4), (45, 6), (47, 10)]
        for a, b in zip(sc, sc[1:]): bp.bar(g, f(s * a[0], a[1], 7.5), f(s * b[0], b[1], 7.5), V((0, -1, 0)), 0.03, 0.02, M["gold3"])
        PA = [(52, 236), (66, 228), (84, 226), (97, 233), (99, 248), (88, 258), (70, 256), (56, 250)]                           # pauldron
        shell(g, [[(x0 + (x - x0) * kk, y, z0 + (z - z0) * kk) for x, z in PA] for y, kk, x0, z0 in ((400, 0.85, 76, 242), (412, 1.0, 76, 242), (454, 1.0, 76, 242), (466, 0.86, 76, 242))], ("gold3", "gold", "gold", "gold2", "gold2", "gold2", "gold", "gold3"), s)
        thorn(g, [(90, 406, 229), (98, 401, 219), (102, 397, 210)], (13, 10, 1), (0, -1, 0), ("gold", "gold3"), s, step=1.0); thorn(g, [(90, 460, 229), (98, 465, 219), (102, 469, 211)], (12, 9, 1), (0, 1, 0), ("gold", "gold3"), s, step=1.0)
    for j, (y0, hw) in enumerate(((-27, 34), (-38, 29), (-49, 23))):                     # cream chevron belly plates
        pl(e, f, [(0, y0), (hw, y0 - 6), (hw, y0 - 13), (0, y0 - 7), (-hw, y0 - 13), (-hw, y0 - 6)], 0, 4, "cream" if j % 2 == 0 else "cream2", 0.95)
    plates.blossom(g, f(0, 2, 8), V((0, -1, 0)), 0.28, dict(petal=M["gold"], petal2=M["gold2"], petal_in=M["gold3"], gold=M["gold3"], gold2=M["gold2"]), cup=0, th=0.12, inner=False)
    plates.blossom(k, f(0, 2, 12), V((0, -1, 0)), 0.21, FL(), cup=10, turn=math.pi / 10)
    q, g, k, w, e, d = part("Knot", (0, 374, 280), "Body"); knot(q, g, (0, 374, 292), 1.0, 345)

# ---------------------------------------------------------------- legs: upper leg, gold cuff, paw with 3 toes + thumb, elbow fur, sparks
def _legs():
    for s, e in ((1, "L"), (-1, "R")):
        for key, sh, el, cf, py, X0 in (("F", (52, 440, 248), (88, 446, 286), (100, 442), 438, 96), ("H", (42, 748, 256), (70, 755, 286), (82, 755), 754, 82)):
            q, g, k, w, e_, d = part(f"Thigh{key}{e}", (s * X0, sh[1], sh[2]), "Body")
            lb(q, [(sh[0], sh[1], sh[2] - 10, 27, 34), (sh[0] + (el[0] - sh[0]) * 0.5, (sh[1] + el[1]) / 2, (sh[2] + el[2]) / 2, 28, 34), (el[0], el[1], el[2], 25, 31)], ("red", "red3", "red2", "red3"), s=s)
            for i, (a, b2, wb) in enumerate((((12, 4, -12), (34, 30, -58), 22), ((16, 12, -4), (44, 40, -42), 22), ((10, 16, 4), (30, 52, -22), 20), ((18, -2, -16), (36, 10, -56), 18))):       # elbow fur
                fur(k, (el[0] + a[0], el[1] + a[1], el[2] + a[2]), (el[0] + a[0] + (b2[0] - a[0]) * 1.2, el[1] + a[1] + (b2[1] - a[1]) * 1.2, el[2] + a[2] + (b2[2] - a[2]) * 1.2), wb * 1.6, (0.8, 0.5, 0), s)       # big thigh tufts (body sheet)
            q, g, k, w, e_, d = part(f"Shank{key}{e}", (s * X0, el[1], el[2]), f"Thigh{key}{e}")
            lb(q, [(el[0], el[1], el[2] - 4, 25, 31), (cf[0], cf[1], 300, 23, 30), (cf[0], cf[1], 333, 23, 30)], ("red", "red3", "red2", "red3"), s=s)
            for z0, z1 in ((296, 307), (317, 328)): lb(g, [(cf[0], cf[1], z0, 27, 35), (cf[0], cf[1], z0 + 2, 28, 36), (cf[0], cf[1], z1 - 2, 28, 36), (cf[0], cf[1], z1, 27, 35)], ("gold3", "gold", "gold", "gold2", "gold2", "gold", "gold", "gold3"), s=s)
            q, g, k, w, e_, d = part(f"Foot{key}{e}", (s * X0, cf[1], 330), f"Shank{key}{e}"); px = cf[0] + (10 if key == "F" else 6)
            lb(q, [(cf[0], cf[1], 329, 23, 30), (px, py - 4, 340, 32, 40), (px, py - 6, 357, 33, 42)], ("red", "red3", "red2", "red3"), s=s)
            for t in (-27, 0, 27):                                          # three toes with gold claws
                st, ct = math.sin(math.radians(t)), math.cos(math.radians(t)); P_ = lambda r, z: (px + r * st, py - r * ct, z)
                bone(q, [P_(30, 346), P_(50, 345)], (17, 15), (0, 0, 1), ("red3", "red"), t=(18, 16), s=s)
                thorn(g, [P_(48, 338), P_(60, 342), P_(68, 350), P_(72, 359)], (13, 11, 8, 1), (st, -ct, 0), ("gold", "gold3", "gold2"), s, step=1.0)
            bone(q, [(px - 16, py + 26, 346), (px - 22, py + 42, 348)], (14, 12), (0, 0, 1), ("red3",), s=s); thorn(g, [(px - 22, py + 40, 341), (px - 27, py + 52, 347), (px - 29, py + 60, 359)], (11, 9, 1), (-0.4, 1, 0), ("gold", "gold3"), s, step=1.0)
            for zz in ((px + 44, py - 58, 351), (px + 50, py - 30, 344)):            # pink sparks at the outer claws
                pts = [(zz[0], zz[1], zz[2]), (zz[0] + 7, zz[1] + 5, zz[2] - 8), (zz[0] + 5, zz[1] + 7, zz[2] - 2), (zz[0] + 12, zz[1] + 12, zz[2] - 10)]
                for a, b2 in zip(pts, pts[1:]): bp.bar(d, p3(*mir(s, a)), p3(*mir(s, b2)), V((s, 0, 0)), 0.022, 0.018, M["spark"])

STEPS = [("materials", _materials), ("spine", _spine), ("chest", _chest), ("head", _head), ("legs", _legs)]

def build():
    bk.begin(NAME); [x.clear() for x in (M, P, G, K, W, E, D, PL)]
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    fams = ((G, ("gold", "gold2", "gold3"), "goldedge", 0.006), (K, ("pink", "pink2", "pink3", "pink4"), "furedge", 0.004), (W, ("wine", "wine2", "wine3", "mouth"), "wineedge", 0.005), (E, ("cream", "cream2"), "gold3", 0.006))
    for k in list(P):                                          # dict order = parents first
        if len(P[k].bm.faces): bp.finish_edges(P[k], [M[x] for x in ("red", "red2", "red3")], M["rededge"], width=0.005)
        else: P[k].finish()
        for fam, ms, e, w in fams:
            if len(fam[k].bm.faces): bp.finish_edges(fam[k], [M[x] for x in ms], M[e], width=w)
        if len(D[k].bm.faces): D[k].finish()
    if hasattr(plates, "blossom_court"): PL.update(plates.blossom_court(NAME, 2.75))
    return P

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    stage()
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 14), (0, 89)), size=480, margin=0.92))
    if mode in ("still", "all"): stage(); print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    sc = bpy.context.scene; sc.frame_set(1)
    if mode in ("blend", "all"): bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kirschdrache.blend")); print("BLEND saved")

def stage(res=1080): bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=58.0, elevation=11.0, lens=85, res=res, margin=0.68)

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
