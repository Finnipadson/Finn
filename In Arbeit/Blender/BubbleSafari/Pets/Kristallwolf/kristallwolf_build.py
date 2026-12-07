"""Kristallwolf v2 - Bubble-Safari-Pet (Kristall, Episch), nach Konzepte/ansichten-kristallwolf-v2.webp + details-kristallwolf-v2.webp
(Idee: idee-kristallwolf-v2.webp). KEINE Plattform. Koerper/Beine/Kopf aus vielen kleinen, leicht gekippten Bloecken (wie im Konzept),
Gesicht, Zaehne, Krallen, Kristalle als einzelne Teile.
Scan: python ../../_Skripte/pet_scan_einzel.py <blatt> kristallwolf-v2 0.66 front=15,15,315,440 side=322,15,908,440 back=912,15,1200,440
      top=1173,543,1424,853 q34=1205,15,1665,440   (Blatt auf 0.66 verkleinert -> gleiche Groesse wie die anderen Pets)
Headless: blender -b --factory-startup --python kristallwolf_build.py -- <ABS Renders> [sheet|still|all|score]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
from mathutils import Euler
# PLAN (sheet px, faces -Y, x+ = its left):
#   body y -118..132, belly z ~55, back z ~140; front legs x +-55 y -95, paws x +-60 (y -122..-74) 4 toes + 4 purple claws;
#   hind legs: thigh y 60..125 z 50..125, shin y ~110, paws y 82..134.  2 cyan diamond gems on the front of the front legs (z 64).
#   head y -198..-92, z 86..200: stepped narrow muzzle (white sides, indigo bridge, black nose y -198), open mouth z 104..128 (magenta,
#   pink tongue), 2+2 fangs + incisors, slanted glowing cyan eyes x +-(8..34) z 152..168, thick dark brows angled down to the nose,
#   pale blaze on the forehead, white jagged cheeks, tall pink-lined ears (tips z ~232).
#   MANE ~40 shards around the head (front ring alternates cyan / purple, swept back, crest cyan to z ~262); white neck ruff to z ~58,
#   white chest V to z ~45. SPINE ridge 7 cyan shards y -5..96. TAIL fan ~16 shards (purple inside, cyan outside, tallest to z ~245).
COL = dict(fur="#474B98", fur_l="#5862B6", fur_d="#363A80", fur_h="#8E9AE4", edge="#A9B2F0", dark="#24265E",
           white="#EEF1F8", white2="#C9CFE8", nose="#15142A", nose_h="#4E4C86", mouth="#9A2462", tongue="#E0609A", teeth="#FFFFFF",
           ear="#D04A9A", ear2="#A83486", ear_l="#F07EBE", toe="#6672CC", toe_l="#8D99E3",
           cy_l="#86E3FF", cy="#3CC6F0", cy_d="#1F86D2", pu_l="#B98CF6", pu="#8B4FE3", pu_d="#5E30B4",
           glow="#5FEFFF", glow_l="#D2FCFF", rim="#10203A", shine="#FFFFFF")
FUR = ("fur", "fur_l", "fur_d", "fur_h", "toe", "toe_l")
CY, PU = ("cy_l", "cy", "cy_d"), ("pu_l", "pu", "pu_d")
DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

def furmat(rnd, *_):
    r = rnd.random()
    return M["fur_d"] if r < 0.13 else M["fur_h"] if r > 0.945 else M["fur_l"] if r < 0.37 else M["fur"]
def whitemat(rnd, *_): return M["white2" if rnd.random() < 0.3 else "white"]

def bricks(q, inside, lo, hi, cell, matf=furmat, seed=1, tilt=2.5, push=0.8, jit=0.06, size=1.05, merge=0.45):
    """Fill a shape with a shell of small, slightly tilted, slightly pushed-out blocks (concept: stacked fur blocks, no planks).
    merge = share of blocks joined with a neighbour into a 2-long brick (irregular masonry, not a voxel grid).
    inside(x, y, z) in px; grid symmetric around x = 0 when lo[0] = -hi[0]."""
    rnd = random.Random(seed); n = [max(1, int(math.ceil((hi[i] - lo[i]) / cell))) for i in range(3)]
    occ = {(i, j, k) for i in range(n[0] + 1) for j in range(n[1] + 1) for k in range(n[2] + 1)
           if inside(lo[0] + i * cell, lo[1] + j * cell, lo[2] + k * cell)}
    surf = {}
    for t in sorted(occ):
        out = [d for d in DIRS if (t[0] + d[0], t[1] + d[1], t[2] + d[2]) not in occ]
        if out:
            nr = sum((V(d) for d in out), V()); nr = nr.normalized() if nr.length > 1e-6 else V((0, 0, 1))
            ax = max(range(3), key=lambda i: abs(nr[i])); surf[t] = (nr, ax, nr[ax] > 0)
    used = set()
    for t in sorted(surf):
        if t in used: continue
        nr, ax, sgn = surf[t]; cells = [t]
        if rnd.random() < merge:
            tang = [i for i in range(3) if i != ax]; rnd.shuffle(tang)
            for ta in tang:
                nb = tuple(t[i] + (1 if i == ta else 0) for i in range(3))
                if nb in surf and nb not in used and surf[nb][1] == ax and surf[nb][2] == sgn: cells.append(nb); break
        used.update(cells)
        c = sum((V((lo[0] + a * cell, lo[1] + b * cell, lo[2] + k * cell)) for a, b, k in cells), V()) / len(cells)
        c = c + nr * rnd.uniform(0, push)
        half = [cell * size * (1 + rnd.uniform(-jit, jit)) / 200 for _ in range(3)]
        if len(cells) == 2:
            ta = next(i for i in range(3) if cells[0][i] != cells[1][i]); half[ta] = (cell + cell * size * 0.98) / 200
        R = Euler([math.radians(rnd.uniform(-tilt, tilt)) for _ in range(3)]).to_matrix()
        pk.box(q, p3(*c), R @ V((1, 0, 0)), R @ V((0, 0, 1)), R @ V((0, 1, 0)), half[0], half[2], half[1], matf(rnd, c, nr))

def blk(q, x0, x1, y0, y1, z0, z1, key, tilt=(0, 0, 0)):
    """Axis block between px bounds (optional small tilt in degrees)."""
    R = Euler([math.radians(t) for t in tilt]).to_matrix(); c = p3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    pk.box(q, c, R @ V((1, 0, 0)), R @ V((0, 0, 1)), R @ V((0, 1, 0)), abs(x1 - x0) / 200, abs(z1 - z0) / 200, abs(y1 - y0) / 200, M[key] if isinstance(key, str) else key)

def shard(q, p, d, r, h, keys, face=(0, -1, 0), flat=0.55, sides=6):
    """Concept crystal shard: short foot, widest at 30 %, long point; flattened so its broad side faces `face`."""
    b, dd = p3(*p), V(d).normalized(); f = V(face) - dd * V(face).dot(dd)
    if f.length < 1e-3: f = V((0, 0, 1)) - dd * dd.z
    f.normalize(); sd = dd.cross(f).normalized()
    ring = lambda t, k: [b + dd * (h / 100 * t) + (sd * math.cos(a) + f * (math.sin(a) * flat)) * (r / 100 * k) for a in [2 * math.pi * (i + 0.5) / sides for i in range(sides)]]
    pk.bp.loft(q, [ring(-0.06, 0.4), ring(0.3, 1.0), ring(0.56, 0.86), ring(1.0, 0.02)], lambda j: M[keys[(0, 1, 2, 1, 2, 2)[j % 6]]])

def gem(q, c, n, w, h):
    """Glowing diamond inlay (LEG GEM box): rhombus foot, raised facets, light centre facet."""
    n, u, s = pk.frame(n); C = p3(*c)
    rh = lambda k, e: [C + s * (x * w * k / 100) + u * (z * h * k / 100) + n * (e / 100) for x, z in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    pk.bp.loft(q, [rh(1.25, -2), rh(1.25, 1.2)], M["dark"])                                  # dark frame
    pk.bp.loft(q, [rh(1.0, 0), rh(1.0, 2.5), rh(0.55, 5.0), rh(0.05, 6.0)], lambda j: M[("glow", "glow_l", "glow", "cy")[j % 4]])

# ---------------------------------------------------------------- body + legs
BT = ((-120, 74, 120, 38), (-104, 58, 136, 50), (-70, 52, 144, 52), (-30, 56, 142, 46), (10, 60, 138, 44), (50, 56, 134, 48),
      (85, 50, 132, 56), (112, 54, 126, 52), (128, 66, 116, 40), (136, 80, 108, 26))
def in_body(x, y, z):
    if not BT[0][0] <= y <= BT[-1][0]: return False
    zb, zt, hw = pk.lerp(BT, y); zc, rz = (zb + zt) / 2, (zt - zb) / 2
    return abs(x / hw) ** 3 + abs((z - zc) / rz) ** 3 <= 1.0
def in_ruff(x, y, z):                                                       # white neck ruff + chest V under the head
    if not (-134 <= y <= -98 and abs(x) <= 25 and z <= 124): return False
    zb = 66 + 9 * ((int((x + 40) // 10) + int((y + 200) // 11)) % 2) + max(0, -116 - y) * 0.9
    zb = max(zb, 52 + abs(x) * 1.6) if y < -112 else zb
    return z >= zb
def in_chest(x, y, z):                                                      # white chest V between the front legs (FRONT view)
    return -102 <= y <= -84 and abs(x) <= 26 and 46 + abs(x) * 1.6 <= z <= 112
def in_col(pts):
    """Leg column through (x, y, z, rx, ry) top -> bottom: square-ish block section."""
    def f(x, y, z):
        for a, b in zip(pts, pts[1:]):
            if b[2] <= z <= a[2]:
                t = (a[2] - z) / max(1e-6, a[2] - b[2]); cx, cy, rx, ry = (a[i] + (b[i] - a[i]) * t for i in (0, 1, 3, 4))
                return abs(x - cx) <= rx and abs(y - cy) <= ry
        return False
    return f

def paw(L, x, y, w, d, s, seed):
    """FRONT PAW box: indigo heel block, 4 lighter toe blocks, 4 purple crystal claws pointing forward-down."""
    rnd = random.Random(seed)
    blk(L, x - w, x + w, y - d * 0.2, y + d, 0, 22, "fur")
    blk(L, x - w * 0.9, x + w * 0.9, y - d * 0.15, y + d * 0.8, 20, 30, "fur_l")
    tw = 2 * w / 4
    for k in range(4):
        tx = x + (k - 1.5) * tw
        blk(L, tx - tw / 2 + 0.8, tx + tw / 2 - 0.8, y - d, y - d * 0.1, 0, 17 + rnd.uniform(-1, 1), ("toe", "toe_l")[k % 2])
        blk(L, tx - tw / 2 + 2, tx + tw / 2 - 2, y - d * 0.9, y - d * 0.35, 16, 20, "toe_l")
        shard(L, (tx, y - d + 3, 9), (0, -1, -0.75), 5.5, 17, PU, face=(0, -1, 0.6), flat=0.6)

def _body():
    q, d = part("Body", (0, 0, 100))
    bricks(q, in_body, (-60, -125, 45), (60, 140, 150), 15, seed=3)
    bricks(q, in_ruff, (-30, -140, 40), (30, -96, 126), 10, whitemat, seed=5, tilt=5, push=1.5, merge=0.2)
    bricks(q, in_chest, (-30, -104, 40), (30, -82, 114), 9, whitemat, seed=6, tilt=5, push=1.0, merge=0.2)
    for x in (-21, -7, 7, 21):                                                   # jagged white tips hanging down from the ruff
        shard(q, (x, -116 + abs(x) * 0.2, 68 + abs(x) * 0.9), (0, -0.1, -1), 6, 14, ("white", "white", "white2"), face=(0, -1, 0))
    for k, y in enumerate((-6, 12, 30, 48, 65, 81, 96)):                        # SPINE RIDGE: 7 cyan shards getting smaller to the tail
        z = pk.lerp(BT, y)[1] - 3; f = 1 - k * 0.09
        shard(q, (0, y, z), (0, 0.42, 1), 16 * f, 46 * f, CY, face=(1, 0, 0), flat=0.75)
    for s in (1, -1):
        for front in (True, False):
            nm = f"Leg{'F' if front else 'B'}{'L' if s > 0 else 'R'}"
            o = 0 if s > 0 else (38 if front else -44)                          # stalking stance (SIDE view): far legs staggered
            if front:
                L, ld = part(nm, (s * 54, -94 + o, 104), "Body")
                bricks(L, in_col([(s * 46, -88 + o, 112, 20, 24), (s * 48, -94 + o, 60, 18, 20), (s * 50, -98 + o, 24, 17, 17)]),
                       (s * 48 - 26, -122 + o, 20), (s * 48 + 26, -64 + o, 115), 11, seed=10 + s)
                gem(L, (s * 47, -115 + o, 66), (s * 0.3, -1, 0), 9, 15)
                paw(L, s * 52, -98 + o, 27, 24, s, 20 + s)
            else:
                L, ld = part(nm, (s * 46, 92 + o, 110), "Body")
                bricks(L, in_col([(s * 44, 88 + o * 0.5, 124, 22, 36), (s * 44, 96 + o * 0.8, 76, 21, 28), (s * 44, 110 + o, 50, 16, 16), (s * 45, 106 + o, 24, 15, 15)]),
                       (s * 44 - 28, 58 + o, 20), (s * 44 + 28, 136, 128), 11, seed=30 + s)
                paw(L, s * 46, 108 + o, 25, 24, s, 40 + s)

# ---------------------------------------------------------------- head
EYE = tuple((a * 1.3, b * 1.3) for a, b in ((-10, -5), (-8, 1), (11, 8), (14, 5), (9, -2), (-2, -7)))                  # slanted eye outline (a = outward, b = up) around its centre
def eye(q, s, c, n):
    """Narrow slanted glowing eye on an oblique face (seen from the front AND the side): thin dark rim, cyan glow,
    light centre, tiny white highlight - not a goggle."""
    n, u, sd = pk.frame(n); C = p3(*c); sd = sd * s
    poly = lambda k, e, da=0, db=0: [C + sd * ((a * k + da) / 100) + u * ((b * k + db) / 100) + n * (e / 100) for a, b in EYE]
    pk.bp.loft(q, [poly(1.18, -2), poly(1.18, 0.8)], M["rim"])
    pk.bp.loft(q, [poly(1.0, 0.4), poly(1.0, 1.5)], M["glow"])
    pk.bp.loft(q, [poly(0.45, 1.0, -1, 0.6), poly(0.45, 2.0, -1, 0.6)], M["glow_l"])
    pk.bp.loft(q, [poly(0.18, 1.4, -5, 2.2), poly(0.18, 2.4, -5, 2.2)], M["shine"])

def wedge(q, y0, x0, z0b, z0t, y1, x1, z1b, z1t, key):
    """Block tapering along y: section (half width x, z bottom..top) at y0 -> at y1."""
    sec = lambda y, x, zb, zt: [p3(-x, y, zb), p3(x, y, zb), p3(x, y, zt), p3(-x, y, zt)]
    pk.bp.hexa(q, sec(y0, x0, z0b, z0t), sec(y1, x1, z1b, z1t), M[key])

def ear(e, s):
    """Tall triangular ear: indigo block prism with a darker back plate, solid pink inner triangle (concept FACE / HEAD SIDE)."""
    n = V((s * 0.22, -1, 0.06)).normalized(); A, B, T = V((s * 20, -128, 184)), V((s * 52, -126, 184)), V((s * 48, -132, 236))
    tri = lambda k, e, dz=0: [p3(*(c + (p - c) * k + n * e + V((0, 0, dz)))) for p in (A, B, T) for c in [(A + B + T) / 3]]
    pk.bp.loft(e, [tri(1.0, -7), tri(1.0, 3)], M["fur"])
    pk.bp.loft(e, [tri(1.07, -5), tri(1.07, -1)], M["fur_d"])
    pk.bp.loft(e, [tri(0.66, 2.5, -3), tri(0.66, 4.5, -3)], M["ear"])
    pk.bp.loft(e, [tri(0.36, 4, -6), tri(0.36, 5.5, -6)], M["ear_l"])

def _head():
    q, d = part("Head", (0, -120, 150), "Body")
    rnd = random.Random(21); F = lambda: furmat(rnd)
    # cranium: chunky blocks, forehead plate leaning back, top blocks, side blocks behind the eyes
    wedge(q, -96, 28, 138, 192, -146, 26, 138, 176, "fur_d")
    blk(q, -24, 24, -156, -140, 164, 186, "fur", (24, 0, 0))                        # forehead plate
    for i, x in enumerate((-22, -8, 8, 22)):
        blk(q, x - 8, x + 8, -144, -100, 180, 194 - abs(x) * 0.25, F(), (12 + rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0))
    blk(q, -9, 9, -156, -112, 182, 199, "fur_h", (14, 0, 0))                        # pale blaze from the nose bridge over the forehead
    for s in (1, -1):
        blk(q, s * 22, s * 36, -146, -100, 150, 184, F(), (0, 0, s * 4))
        blk(q, s * 24, s * 38, -128, -98, 136, 164, F(), (0, s * 3, 0))
        blk(q, s * 8, s * 34, -156, -142, 150, 170, "fur_l", (0, 0, s * -18))         # oblique eye plates (eye looks front + side)
        eye(q, s, (s * 20, -156.5, 161), (s * 0.3, -1, 0.05))
        pk.bp.chunk(q, p3(s * 3, -160, 174.5), p3(s * 37, -151, 185), V((s * 0.3, -1, 0.2)), 0.075, 0.08, 0.055, 0.07, M["dark"], 0.25)   # heavy brow
        blk(q, s * 18, s * 36, -150, -128, 124, 149, "white", (0, 0, s * -10))        # white cheeks (two staggered blocks)
        blk(q, s * 16, s * 34, -140, -116, 112, 132, "white2", (0, s * 6, s * -6))
        for k, (z, L) in enumerate(((112, 24), (124, 26), (136, 22), (148, 16))):     # jagged cheek tips out, down and back
            shard(q, (s * 31, -136 + k * 5, z), (s * 1, 0.4, -0.38 + k * 0.12), 8.5, L * 1.15, ("white", "white", "white2"), face=(0, -1, 0.2), flat=0.45)
        shard(q, (s * 18, -126, 106), (s * 0.5, 0.35, -1), 7, 18, ("white", "white", "white2"), face=(0, -1, 0), flat=0.45)
    # long narrow muzzle wedge: white sides, indigo-grey bridge on top, black nose, white upper lip
    wedge(q, -148, 22, 126, 146, -190, 14, 128, 144, "white")
    wedge(q, -150, 18, 144, 152, -190, 12, 142, 149, "fur_l")
    blk(q, -7, 7, -158, -144, 150, 162, "fur_l", (-14, 0, 0))
    blk(q, -11, 11, -198, -182, 143, 153, "nose", (-12, 0, 0))                          # nose: one solid black cap on the muzzle tip
    blk(q, -7.5, 7.5, -197, -186, 138, 146, "nose", (-6, 0, 0))                                      #   lower part, overlapping (no gap -> no "hole")
    blk(q, -5, 5, -196, -188, 152.5, 154.5, "nose_h", (-12, 0, 0))                        #   highlight on top
    wedge(q, -146, 18, 121, 130, -194, 10, 123, 131, "white2")                         # upper lip
    for s in (1, -1):
        pk.bp.chunk(q, p3(s * 9.5, -189, 125), p3(s * 9.5, -190, 107), V((0, -1, 0)), 0.065, 0.05, 0.012, 0.01, M["teeth"], 0.3)   # upper fangs
        for y in (-176, -164, -152): pk.bp.chunk(q, p3(s * (12.5 + (y + 176) * 0.15), y, 123), p3(s * 12.5, y, 116), V((s, 0, 0)), 0.04, 0.035, 0.01, 0.01, M["teeth"], 0.3)
        pk.bp.chunk(q, p3(s * 3.5, -194, 123), p3(s * 3.5, -194.5, 117), V((0, -1, 0)), 0.04, 0.03, 0.015, 0.012, M["teeth"], 0.3)  # incisors
    J, jd = part("Jaw", (0, -140, 104), "Head")
    up = V((0, 0.4, 1))                                                              # wide open: lower jaw angled ~22 deg down
    pk.bp.chunk(J, p3(0, -132, 100), p3(0, -186, 88), up, 0.44, 0.16, 0.28, 0.11, M["white"], 0.3)
    pk.bp.chunk(J, p3(0, -132, 94), p3(0, -170, 86), up, 0.3, 0.1, 0.22, 0.08, M["white2"], 0.3)
    pk.bp.chunk(J, p3(0, -134, 108), p3(0, -180, 99), up, 0.3, 0.07, 0.2, 0.05, M["tongue"], 0.3)
    pk.bp.chunk(J, p3(0, -136, 112), p3(0, -182, 106), V((0, 0, 1)), 0.36, 0.2, 0.26, 0.24, M["mouth"], 0.2)   # dark mouth inside
    for s in (1, -1):
        pk.bp.chunk(J, p3(s * 10, -182, 93), p3(s * 10, -184, 106), V((0, -1, 0)), 0.055, 0.045, 0.01, 0.01, M["teeth"], 0.3)        # lower fangs
        pk.bp.chunk(J, p3(s * 3.5, -186, 92), p3(s * 3.5, -187, 98), V((0, -1, 0)), 0.035, 0.03, 0.012, 0.01, M["teeth"], 0.3)
        for y, z in ((-170, 96), (-158, 99)): pk.bp.chunk(J, p3(s * 11, y, z), p3(s * 11, y, z + 6), V((s, 0, 0)), 0.035, 0.03, 0.01, 0.01, M["teeth"], 0.3)
    for s in (1, -1):
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 38, -128, 190), "Head")
        ear(e, s)

# ---------------------------------------------------------------- mane, tail
def _mane():
    q, d = part("Mane", (0, -100, 158), "Body")
    C = (0, 158); rnd = random.Random(11)
    def ring(y, a0, a1, step, R, back, length, up=0.0, keys0=0, face=(0, -1, 0)):
        k = 0; a = a0
        while a <= a1 + 0.1:
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            top = max(0.0, s)
            L = length * (1 + 0.25 * top + 0.15 * math.sin(math.radians(2 * a)) ** 2 * (s > 0.3)) * rnd.uniform(0.9, 1.08)
            if 55 < a < 125 and back < 0.6: a += step; k += 1; continue                 # ears + crest stand there
            shard(q, (c * R[0], y, C[1] + s * R[1]), (c, back, s + up), 10.5 * L / 50, L, (CY, PU)[(k + keys0) % 2], face=face)
            a += step; k += 1
    ztop = lambda y: 196 - max(0.0, y + 104) * 0.55
    def in_neck(x, y, z):                                                       # solid neck behind the head: no hollow inside the mane
        return -130 <= y <= -36 and abs(x) <= 31 and 112 <= z <= ztop(y) - 0.025 * x * x
    bricks(q, in_neck, (-34, -132, 110), (34, -34, 200), 12, seed=31)
    for j, y in enumerate((-92, -78, -64, -50)):                                # crystals lying on the neck, flowing back (seen from behind / above)
        for i, x in enumerate((-24, -12, 0, 12, 24)):
            L = (44 - j * 4) * rnd.uniform(0.9, 1.08)
            shard(q, (x, y, ztop(y) - 6 - 0.02 * x * x), (x / 34, 1, 0.5), 0.24 * L, L, (CY, PU)[(i + j) % 2], face=(0, 0, 1), flat=0.7)
    ring(-120, -38, 218, 18, (40, 44), 0.3, 48)                                     # front ring, alternating cyan / purple
    ring(-100, -29, 209, 18, (44, 48), 0.6, 54, keys0=1)
    for sx in (-1, 1):                                                         # SIDE view: rays around the neck (up, back, down)
        for k, (psi, L) in enumerate(((20, 56), (48, 52), (78, 46), (108, 42), (138, 40), (166, 36))):
            ps = math.radians(psi); dv = V((sx * 0.32, math.sin(ps), math.cos(ps)))
            c = V((sx * 22, -80, 160)) + V((0, math.sin(ps), math.cos(ps))) * 40
            shard(q, tuple(c), tuple(dv), 0.24 * L, L, (CY, PU)[(k + (sx > 0)) % 2], face=(1, 0, 0), flat=0.7)
            if k < 4:
                ps2 = math.radians(psi + 14); c2 = V((sx * 36, -72, 160)) + V((0, math.sin(ps2), math.cos(ps2))) * 34
                shard(q, tuple(c2), (sx * 0.7, math.sin(ps2), math.cos(ps2)), 0.22 * L, L * 0.8, (PU, CY)[(k + (sx > 0)) % 2], face=(1, 0, 0), flat=0.7)
    shard(q, (0, -106, 194), (0, 0.12, 1), 13, 60, CY)                               # crest
    for s in (1, -1):
        shard(q, (s * 15, -102, 190), (s * 0.4, 0.2, 1), 10, 48, PU)
        shard(q, (s * 26, -92, 186), (s * 0.7, 0.45, 1), 10, 50, CY)
        shard(q, (s * 10, -76, 192), (s * 0.25, 0.8, 1), 11, 56, CY, face=(0, 0, 1))
    shard(q, (0, -116, 190), (0, -0.15, 1), 9, 36, PU)
    for s in (1, -1): shard(q, (s * 12, -98, 194), (s * 0.25, -0.3, 1), 10, 42, (CY, PU)[s > 0], face=(1, 0, 0))   # mane front-top, up over the head                              # purple point on the forehead
    shard(q, (0, -70, 196), (0, 0.6, 1), 12, 62, PU, face=(1, 0, 0))

def _tail():
    """TAIL FAN box: curved indigo tail stem rising up and back, crystal shards growing ALONG it (purple low / inside,
    cyan outside and on top) -> a bushy cluster from every side, not a flat fan from one point."""
    q, d = part("Tail", (0, 112, 118), "Body")
    stem = lambda t: V((0, 108 + 44 * t, 116 + 66 * t - 16 * t * t))
    def in_stem(x, y, z):
        for k in range(21):
            t = k / 20; c = stem(t); r = 17 - 6 * t
            if abs(x - c.x) <= r and (y - c.y) ** 2 + (z - c.z) ** 2 <= r * r: return True
        return False
    bricks(q, in_stem, (-24, 92, 98), (24, 170, 176), 9, seed=13)
    rnd = random.Random(17); R = V((0, 112, 122))
    for th in range(-12, 112, 10):
        Lc = (56 + 62 * math.exp(-((th - 66) / 40) ** 2)) * rnd.uniform(0.93, 1.05); c, sn = math.cos(math.radians(th)), math.sin(math.radians(th))
        base = R + V((0, c, sn)) * 12
        shard(q, tuple(base), (0, c, sn), 0.3 * Lc, Lc, CY if th > 30 else PU, face=(1, 0, 0), flat=0.7)        # middle layer
        for sx in (-1, 1):
            t2 = math.radians(th + 5 * sx); c2, s2 = math.cos(t2), math.sin(t2)
            shard(q, tuple(base + V((sx * 10, 0, 0))), (sx * 0.3, c2, s2), 0.3 * Lc * 0.86, Lc * 0.86, (PU, CY)[(th // 10 + (sx > 0)) % 2], face=(1, 0, 0), flat=0.7)
            if 0 <= th <= 100:                                                       # outer layers lean out -> round bushy cluster from behind
                shard(q, tuple(base + V((sx * 16, 0, -2))), (sx * 0.8, c, sn), 0.3 * Lc * 0.7, Lc * 0.7, PU if th < 70 else CY, face=(0, -0.2, 1), flat=0.7)
            if 20 <= th <= 90:
                shard(q, tuple(base + V((sx * 22, 2, -6))), (sx * 1.5, c, sn * 0.8), 0.3 * Lc * 0.55, Lc * 0.55, CY if th % 20 else PU, face=(0, -0.2, 1), flat=0.7)

def _tail_back():
    """BACK view: the tail is a round bushy cluster - ring of shards around the tail root radiating sideways / up (x-z plane), leaning back."""
    q = pk.P["Tail"]; R = V((0, 116, 124))
    for k, a in enumerate(range(-30, 211, 30)):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a)); L = 44 + 14 * max(0.0, sn)
        shard(q, tuple(R + V((c * 10, 4, sn * 10))), (c, 0.75, sn), 0.3 * L, L, (PU, CY)[k % 2] if sn > -0.2 else PU, face=(0, 1, 0), flat=0.7)

_build = pk.build
def build_thin(*a, **k):
    P = _build(*a, **k)
    import bpy
    for o in bpy.data.collections[f"BK_{pk.NAME}"].all_objects:
        m = o.modifiers.get("BK_Outline")
        if m and any(t in o.name for t in ("_Body", "_Leg", "_Head", "_Tail")) and "_Print" not in o.name: m.thickness *= 0.55
    return P
pk.build = build_thin

STEPS = [("body", _body), ("mane", _mane), ("tail", _tail), ("tail_back", _tail_back), ("head", _head)]
pk.main("Kristallwolf", "kristallwolf-v2", 0, COL, FUR, STEPS, HERE, light=1.3, side_az=90, gaps=False,
        glow={"cy": 0.15, "cy_l": 0.15, "cy_d": 0.06, "pu": 0.08, "pu_l": 0.12, "pu_d": 0.03, "glow": 0.8, "glow_l": 1.2},
        shots=[((0, -150, 150), 90, 4, 150),                 # A: HEAD SIDE
               ((60, -98, 20), 0, 8, 90),                    # B: FRONT PAW
               ((0, 140, 165), 90, 4, 190),                  # C: TAIL FAN
               ((52, -112, 64), 15, 4, 70),                  # D: LEG GEM
               ((0, 40, 150), 90, 10, 170),                  # E: SPINE RIDGE
               ((0, -80, 165), 180, 8, 220),                 # F: MANE from behind
               ((0, -150, 150), 0, 3, 130)])                 # G: FACE close-up
