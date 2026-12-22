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
pk.fein(dichte=12)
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

def shard(q, p, d, r, h, keys, face=None, flat=None, sides=6):
    """Concept crystal = kit crystal prism with a point (same as the Blockfiguren), facets light/mid/dark."""
    pk.kristall(q, p, d, r * 0.78, h, keys, sides=sides)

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

fur = pk.mix("fur", "fur_l", "fur_d", "fur_h")
EX = 0.72
def _body():
    q, d = part("Body", (0, 0, 100))
    pk.ybody(q, BT, lambda i, j: fur(i, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=EX, front="fur", back="fur_d")
    for k in range(13):                                                          # white neck ruff + chest V: fur blades pointing down
        x = -27 + (k % 7) * 9 if k < 7 else -22 + (k - 7) * 9
        z = 104 - (k >= 7) * 22 - abs(x) * 0.3
        pk.fur(q, [((x, -118 + (k >= 7) * 10, z), (x * 0.012, -1, -0.1), (x * 0.006, -0.25, -1))], ("white", "white2"), L=(32, 38), w=(15, 17), seed=50 + k, th=5)
    rnd = random.Random(3); k = 0                                                # layered fur blades (Hirsch / Polarfuchs style)
    for i, y in enumerate(range(-96, 126, 14)):
        for a0 in range(-20, 201, 22):
            aa = a0 + rnd.uniform(-6, 6) + (11 if i % 2 else 0)
            if 72 < aa < 108: continue                                           # spine ridge stays free
            pp, n = pk.ysurf(BT, y, aa, -1, EX); k += 1
            keys = ("fur_d", "fur") if n[2] < -0.3 else ("fur", "fur_l") if n[2] < 0.5 else ("fur_l", "fur_h")
            pk.fur(q, [(pp, n, (0, 0.85, -0.5))], keys, L=(20, 24), w=(14, 16), seed=300 + k, th=4.5)
    pk.pillow(q, (0, 132, 94), (34, 10, 30), lambda j: fur(7, j, j in (2, 3)), (0, 1, 0), ch=0.35)   # round rump (no hollow from behind)
    pk.pillow(q, (0, 140, 70), (17, 6, 10), M["white2"], (0, 1, -0.2), ch=0.35)     # white fluffy patch under the tail (BACK view)
    for k, (x, z) in enumerate(((-11, 76), (11, 76), (0, 72))):                     #   one soft white triangle, not a row of teeth
        pk.fur(q, [((x, 147, z), (x * 0.02, 1, -0.1), (x * -0.012, 0.1, -1))], ("white", "white2"), L=(26, 30), w=(19, 21), seed=700 + k, th=6)
    for k, y in enumerate((-6, 12, 30, 48, 65, 81, 96)):                        # SPINE RIDGE: 7 cyan crystals getting smaller to the tail
        z = pk.lerp(BT, y)[1] - 3; f = 1 - k * 0.09
        shard(q, (0, y, z), (0, 0.42, 1), 16 * f, 46 * f, CY)
    for s in (1, -1):
        for front in (True, False):
            nm = f"Leg{'F' if front else 'B'}{'L' if s > 0 else 'R'}"
            o = 0 if s > 0 else (38 if front else -44)                          # stalking stance (SIDE view): far legs staggered
            if front:
                L, ld = part(nm, (s * 54, -94 + o, 104), "Body")
                pk.limb(L, [(s * 46, -88 + o, 116, 21, 24), (s * 48, -94 + o, 60, 18, 20), (s * 50, -98 + o, 20, 17, 17)], lambda j: fur(2, j, j in (2, 3, 4)))
                gem(L, (s * 47, -114 + o, 66), (s * 0.3, -1, 0), 9, 15)
                for kk, (zz, dx) in enumerate(((104, -8), (100, 8), (90, 0), (44, -7), (40, 8))):   # fur blades on the front of the leg (gem stays free)
                    pk.fur(L, [((s * 47 + dx, -112 + o, zz), (dx * 0.03, -1, 0), (0, -0.2, -1))], ("fur", "fur_l", "fur_h"), L=(16, 18), w=(12, 13), seed=600 + kk + (s > 0) * 9, th=4)
                for kk, (zz, a) in enumerate(((104, 0), (92, 1), (80, 0), (48, 1), (36, 0))):   # fur blades down the outside of the leg
                    for side in ((s, -0.3, 0), (s * 0.4, 0.9, 0)):
                        pk.fur(L, [((s * (47 + 19 * abs(side[0]) / max(abs(side[0]), 0.01) * (1 if side[1] < 0 else 0.6)), -92 + o + 20 * side[1], zz - a * 4), side, (0, 0.2, -1))],
                               ("fur", "fur_l", "fur_d"), L=(16, 19), w=(12, 13), seed=400 + kk * 3 + (s > 0) * 50 + (side[1] > 0), th=4)
                for kk in range(4):                                             # fur on the shoulder
                    pk.fur(L, [((s * 62, -96 + o + kk * 8, 112 - kk * 7), (s, -0.1, 0.1), (0, 0.3, -1))], ("fur", "fur_l"), L=(18, 20), w=(12, 13), seed=80 + kk + (s > 0) * 7, th=4)
                pk.pfote(L, (s * 52, -102 + o, 10), 26, 18, 10, ("fur_l", "toe_l"), toes=4)
                for kk in range(4):                                             # big purple crystal claws
                    shard(L, (s * 52 + (kk - 1.5) * 26 * 0.49, -102 + o - 26, 8), (0, -1, -0.55), 6.5, 19, PU)
            else:
                L, ld = part(nm, (s * 46, 92 + o, 110), "Body")
                hy = 90 + o * 0.5                                               # HAUNCH: big round thigh block, lighter plate outside
                pk.pillow(L, (s * 48, hy, 98), (21, 34, 32), lambda j: fur(1, j, j in (2, 3, 4)), (0, 1, 0))
                pk.pillow(L, (s * 66, hy - 2, 100), (24, 4, 22), lambda j: M["fur_l" if j % 3 else "fur"], (s, 0, 0.05), ch=0.35)
                for kk, (dy, dz) in enumerate(((-12, 112), (6, 116), (14, 98))):         # pale squares on the haunch (concept SIDE / 3/4)
                    pk.pillow(L, (s * 69.5, hy + dy, dz), (5.5, 1.6, 5.5), M["fur_h"], (s, 0, 0.05), ch=0.25)
                gem(L, (s * 70, hy - 8, 92), (s, 0, 0.08), 7, 10)                 # small glowing hip crystal
                for kk in range(5):                                             # fur blades on the back of the haunch, pointing down
                    pk.fur(L, [((s * (54 + (kk % 2) * 8), hy + 30, 118 - kk * 12), (s * 0.3, 1, 0), (0, 0.2, -1))], ("fur", "fur_l", "fur_d"), L=(20, 22), w=(13, 14), seed=90 + kk + (s > 0) * 7, th=4)
                # bent leg: haunch -> hock (back) -> paw (forward); square-ish chunky sections like the front legs
                pk.limb(L, [(s * 47, 98 + o * 0.6, 84, 18, 20), (s * 47, 116 + o, 52, 16, 17)], lambda j: fur(3, j, j in (2, 3)))
                pk.limb(L, [(s * 47, 117 + o, 56, 16, 17), (s * 47, 112 + o, 34, 15, 16), (s * 47, 106 + o, 16, 16, 16)], lambda j: fur(4, j, j in (2, 3)))
                pk.pillow(L, (s * 47, 122 + o, 54), (12, 6, 9), M["fur_d"], (0, 1, -0.3), ch=0.3)           # hock knob at the back
                for kk, zz in enumerate((48, 36)):                                 # fur tuft behind the hock
                    pk.fur(L, [((s * (47 + (kk - 0.5) * 8), 127 + o, zz), (0, 1, 0), (0, 0.4, -1))], ("fur", "fur_l"), L=(15, 17), w=(15, 16), seed=500 + kk + (s > 0) * 9, th=5)
                pk.pfote(L, (s * 47, 100 + o, 10), 28, 20, 10, ("fur_l", "toe_l"), toes=4)
                for kk in range(4):                                             # big purple crystal claws
                    shard(L, (s * 47 + (kk - 1.5) * 28 * 0.49, 100 + o - 28, 8), (0, -1, -0.55), 7, 20, PU)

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

EAR = ((0.0, 1.0), (0.3, 0.78), (0.6, 0.48), (0.85, 0.2), (1.0, 0.05))
def ear(e, s):
    """Tall triangular ear: indigo block prism with a darker back plate, solid pink inner triangle (concept FACE / HEAD SIDE)."""
    n = V((s * 0.22, -1, 0.06)).normalized(); A, B, T = V((s * 20, -128, 184)), V((s * 52, -126, 184)), V((s * 48, -132, 236))
    tri = lambda k, e, dz=0: [p3(*(c + (p - c) * k + n * e + V((0, 0, dz)))) for p in (A, B, T) for c in [(A + B + T) / 3]]
    pk.bp.loft(e, [tri(1.0, -7), tri(1.0, 3)], M["fur"])
    pk.bp.loft(e, [tri(1.07, -5), tri(1.07, -1)], M["fur_d"])
    pk.bp.loft(e, [tri(0.66, 2.5, -3), tri(0.66, 4.5, -3)], M["ear"])
    pk.bp.loft(e, [tri(0.36, 4, -6), tri(0.36, 5.5, -6)], M["ear_l"])

HT = ((-198, 126, 148, 11), (-186, 124, 151, 14), (-170, 122, 154, 17), (-156, 120, 170, 25), (-142, 118, 186, 33), (-124, 116, 196, 37),
      (-106, 118, 196, 35), (-92, 126, 186, 28))
def _head():
    q, d = part("Head", (0, -120, 150), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); sn = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i <= 2 and sn < 0.55: return M["white" if (i + j) % 3 else "white2"]           # white muzzle sides + upper lip
        if 3 <= i <= 5 and sn < 0.0 and abs(c) > 0.3: return M["white" if (i + j) % 3 else "white2"]   # white cheeks
        if i in (3, 4, 5) and sn > 0.6 and abs(c) < 0.35: return M["fur_h"]              # pale blaze over the forehead
        return fur(i, j, sn > 0.55)
    pk.ybody(q, HT, mat, n=18, ex=0.66, front="white", back="fur")
    pk.pillow(q, (0, -199, 147), (10, 6, 6.5), M["nose"], ch=0.45)                     # black nose on the tip
    pk.pillow(q, (0, -194, 153), (7, 6, 2.5), M["nose_h"], (0, -0.2, 1), (0, -1, 0), ch=0.4)
    for s in (1, -1):
        y0 = min(pk.yfront(HT, s * 21 + dx, 161 + dz, 0.66) for dx in (-11, 11) for dz in (-6, 6))
        nE = (s * 0.35, -1, 0.08); eye(q, s, (s * 21, y0 - 0.4, 161), nE)
        n_, u_, sd_ = pk.frame(nE); C_ = p3(s * 21, y0 - 0.4, 161)
        E = lambda a, b, e, C_=C_, n_=n_, u_=u_, sd_=sd_: C_ + sd_ * (a / 100) + u_ * (b / 100) + n_ * e
        pk.braue(q, E, 14, 9, "dark", s, w=15, th=6, lift=1.5, drop=12, depth=0.09)  # heavy angry brow, low at the nose  # heavy angry brow, low at the nose
        pts = []                                                                         # jagged white cheek ruff, out and back
        for k in range(6):
            pts.append(((s * (32 + (k % 3) * 3), -134 + (k % 2) * 8, 112 + k * 8), (s, -0.25, 0.05 * (k - 3)), (s * 0.5, 0.7, -0.3)))
        pk.fur(q, pts, ("white", "white2"), L=(18, 24), w=(10, 13), seed=5 + s, th=5.0)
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
        ear(e, s)                                                               # smooth triangular ear (like Polarfuchs), pink inside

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
    pk.ybody(q, ((-130, 112, 196, 30), (-104, 110, 196, 32), (-70, 110, 177, 32), (-38, 112, 160, 30)), lambda i, j: fur(i + 5, j, True), n=16, ex=0.8, seed=9)
    for j, y in enumerate((-92, -78, -64, -50)):                                # crystals lying on the neck, flowing back (seen from behind / above)
        for i, x in enumerate((-24, -12, 0, 12, 24)):
            L = (44 - j * 4) * rnd.uniform(0.9, 1.08)
            shard(q, (x, y, ztop(y) - 6 - 0.02 * x * x), (x / 34, 1, 0.5), 0.24 * L, L, (CY, PU)[(i + j) % 2], face=(0, 0, 1), flat=0.7)
    ring(-120, -38, 218, 18, (43, 44), 0.3, 48)                                     # front ring, alternating cyan / purple
    ring(-100, -29, 209, 18, (48, 48), 0.6, 54, keys0=1)
    for sx in (-1, 1):                                                         # SIDE view: rays around the neck (up, back, down)
        for k, (psi, L) in enumerate(((20, 56), (48, 52), (78, 46), (108, 42), (138, 40), (166, 36))):
            ps = math.radians(psi); dv = V((sx * 0.7, math.sin(ps), math.cos(ps)))
            c = V((sx * 28, -80, 160)) + V((0, math.sin(ps), math.cos(ps))) * 40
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
    pk.limb(q, [tuple(stem(t)[:]) + (17 - 6 * t,) for t in (0, 0.35, 0.7, 1.0)], lambda j: fur(2, j, j in (2, 3)), up=(1, 0, 0))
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

STEPS = [("body", _body), ("mane", _mane), ("tail", _tail), ("tail_back", _tail_back), ("head", _head)]
pk.main("Kristallwolf", "kristallwolf-v2", 0, COL, FUR, STEPS, HERE, passform=True, light=1.3, side_az=90, gaps=False,
        glow={"cy": 0.15, "cy_l": 0.15, "cy_d": 0.06, "pu": 0.08, "pu_l": 0.12, "pu_d": 0.03, "glow": 0.8, "glow_l": 1.2},
        shots=[((0, -150, 150), 90, 4, 150),                 # A: HEAD SIDE
               ((60, -98, 20), 0, 8, 90),                    # B: FRONT PAW
               ((0, 140, 165), 90, 4, 190),                  # C: TAIL FAN
               ((52, -112, 64), 15, 4, 70),                  # D: LEG GEM
               ((0, 40, 150), 90, 10, 170),                  # E: SPINE RIDGE
               ((0, -80, 165), 180, 8, 220),                 # F: MANE from behind
               ((0, -150, 150), 0, 3, 130)])                 # G: FACE close-up
