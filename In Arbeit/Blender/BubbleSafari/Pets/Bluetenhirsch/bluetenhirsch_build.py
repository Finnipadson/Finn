"""Bluetenhirsch - Bubble-Safari-Pet (Wiese, Episch), nach Konzepte/ansichten-bluetenhirsch.webp + details-bluetenhirsch.webp. KEINE Plattform.
Koerper/Beine/Kopf aus vielen kleinen, leicht gekippten Bloecken (wie Kristallwolf v2), Geweih aus Ast-Bloecken mit Blueten + Blaettern.
Scan: python ../../_Skripte/pet_scan_einzel.py <blatt> bluetenhirsch 0.66 front=20,5,400,455 side=405,5,800,455 back=820,5,1210,455
      q34=1225,5,1640,455 top=1212,545,1432,858
Headless: blender -b --factory-startup --python bluetenhirsch_build.py -- <ABS Renders> [sheet|still|all|score]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
from mathutils import Euler
# PLAN (sheet px 0.66, faces -Y, x+ = its left, ground z 0):
#   SIDE: nose y -112 z 170, head y -112..-56 z 158..212, ears z 200..226 sideways; neck y -86..-50 z 130..175 (cream front);
#     body y -84..88, belly z 66, back z 146; tail y 64..86 z 136..164 upright; front legs y -76..-28, hind legs y 8..80 (staggered).
#   FRONT: torso +-34, garland flowers on the shoulders to +-48 (z 110..145), legs x +-20 (hw 12), head +-30 at the eyes (z 188),
#     ears out to +-52 at z 206..222, antlers from (+-14, z 212) up and out to +-96, top z 294.
#   TOP: antlers spread wide right behind the head, body +-35, cream rump/tail at the back, white spots in 2 rows on the back.
#   PARTS: 2 antlers (beam + 4 tines = 5 ends) with ~8 pink + 2 white blossoms and leaves each; neck garland (pink + white flowers,
#     leaves) continuing along both back sides to the hip; leaf rings at the knees + above the hooves; cream socks + knee patches;
#     2-toe dark hooves; white back spots (2 x 5); cream chest + belly + inner legs + muzzle + rump patch; big blue eyes, nose, smile.
COL = dict(fur="#D8812A", fur_l="#E89338", fur_d="#BE6C1C", fur_h="#F0A448",          # measured vs concept (round 8) edge="#E8B870",
           cream="#FFF2DC", cream2="#F6E0BA", spot="#FBF3E4",
           ant="#6E3A16", ant_l="#874C22", ant_d="#4E260C", hoof="#6A4028", hoof_l="#86532F",
           pink="#FF96BC", pink2="#EC6E9E", petal="#FFFFFF", petal2="#EFE6EA", yolk="#FFD23A", yolk2="#F2B51E",
           leaf="#64B046", leaf2="#4C9434", leafl="#86C85A",
           rim="#2A1A12", eye="#2E9CE6", iris="#9FE2FF", shine="#FFFFFF", pup="#123A70", nose="#4A2C1E", dark="#3A2416",
           ear="#F4B6BE", ear2="#E59AA6", ear3="#FBD6D6")
FUR = ("fur", "fur_l", "fur_d", "fur_h", "cream", "cream2")
fur = pk.mix("fur", "fur_l", "fur_d", "fur_h")
cream = lambda i, j=0: M["cream2" if (i * 3 + j) % 5 == 0 else "cream"]

# ---------------------------------------------------------------- body
BT = ((-84, 100, 130, 24), (-76, 88, 142, 32), (-62, 76, 148, 37), (-44, 68, 147, 35), (-30, 66, 146, 33), (10, 66, 144, 32), (44, 68, 146, 33),
      (58, 72, 148, 33), (68, 82, 146, 30), (76, 98, 140, 22))
def body_mat(i, j):
    a = pk.ang(j, 18); s = math.sin(math.radians(a))
    if s < -0.55: return cream(i, j)                                           # belly
    if i <= 1 and s < 0.3: return cream(i, j)                                  # chest
    return fur(i, j, s > 0.55)

def _body():
    q, d = part("Body", (0, 0, 100))
    pk.ybody(q, BT, body_mat, n=18, ex=0.7, front="cream", back="fur")
    pk.pillow(q, (0, -80, 116), (13, 5, 22), cream, (0, -1, 0.1), ch=0.35)       # cream chest plate (FRONT)
    pk.pillow(q, (0, 77, 118), (16, 4, 20), cream, (0, 1, 0), ch=0.35)            # cream rump patch (BACK)
    rnd = random.Random(4)                                                     # white back spots (BACK FLOWERS box: 2 rows)
    for y in (-30, -8, 14, 36, 58):
        for s in (1, -1):
            x = s * (8 + rnd.uniform(-1.5, 1.5)); z = pk.lerp(BT, y)[1] - 0.5
            pk.pillow(q, (x, y + rnd.uniform(-3, 3), z), (4.2, 1.6, 4.2), M["spot"], (s * 0.15, 0, 1), (0, 1, 0), ch=0.2)
    for y, z in ((40, 118), (62, 106), (24, 100)):                             # spots on the flank / haunch (SIDE)
        for s in (1, -1): pk.pillow(q, (s * 33.5, y, z), (4, 1.4, 4), M["spot"], (s, 0, 0.1), ch=0.2)
    # neck: front-up into the head, cream throat
    pk.limb(q, [(0, -54, 126, 24, 30), (0, -60, 150, 22, 27), (0, -64, 172, 17, 22)], lambda j: fur(3, j, j in (3, 4, 5)), up=(0, -1, 0))
    pk.pillow(q, (0, -86, 146), (15, 6, 26), cream, (0, -1, 0.35), ch=0.35)       # throat (cream down the neck front)
    # tail: short upright, brown outside, cream inside / back
    T, _ = part("Tail", (0, 68, 140), "Body")
    pk.pillow(T, (0, 68, 150), (11, 8, 15), lambda j: fur(4, j, True), (0, 0.55, 0.85), (0, -1, 0), ch=0.35)
    pk.pillow(T, (0, 74, 146), (8, 4, 12), cream, (0, 1, 0.35), ch=0.35)

def hoof(L, x, y):
    """Dark split hoof (2 toe blocks) + lighter top rim (HOOF box)."""
    for s2 in (-1, 1):
        pk.pillow(L, (x + s2 * 6, y - 1, 6), (5.8, 9.5, 6.5), lambda j: M["hoof_l" if j in (3, 4) else "hoof"], ch=0.3)
    pk.pillow(L, (x, y + 1, 14), (12, 10, 3), M["hoof"], ch=0.3)

def leaf_ring(q, c, r, z, n=6, seed=1):
    pk.wreath(q, c, r, r, z, step=360 // n, w=7, L=9, seed=seed)

def _legs():
    """Slender legs; measured SIDE stance: near front leg reaches forward, far hind leg back (hooves y -78..-22 / 5..83)."""
    for s in (1, -1):
        for front in (True, False):
            nm = f"Leg{'F' if front else 'B'}{'L' if s > 0 else 'R'}"
            if front:
                y = -54 + (0 if s > 0 else 20); x = s * 20; db = -12 if s > 0 else 4
                Y = lambda z, y=y, db=db: y + db * (1 - z / 104) ** 1.2
                L, _ = part(nm, (x, y, 100), "Body")
                pk.limb(L, [(x, y, 104, 16, 17), (x, Y(66) + 2, 66, 13, 13), (x, Y(50), 50, 12, 12), (x, Y(16), 16, 11.5, 11.5)], lambda j: fur(2, j, j in (3, 4)))
            else:
                y = 54 + (0 if s > 0 else -32); x = s * 22; db = 4 if s > 0 else -10
                Y = lambda z, y=y, db=db: y + 6 + db * (1 - z / 80) ** 1.2
                L, _ = part(nm, (x, y, 104), "Body")
                pk.pillow(L, (x, y + 2, 98), (15, 18, 30), lambda j: fur(1, j, j in (3, 4)), (0, 1, 0))     # haunch
                pk.limb(L, [(x, y + 6, 80, 15, 16), (x, Y(50) + 10, 50, 12, 12.5), (x, Y(34) + 4, 34, 11.5, 11.5), (x, Y(16), 16, 11.5, 11.5)], lambda j: fur(2, j, j in (3, 4)))
            pk.limb(L, [(x, Y(44), 44, 12.8, 12.8), (x, Y(36), 36, 12.8, 12.8)], cream, up=(1, 0, 0))      # cream knee band
            pk.limb(L, [(x, Y(26), 26, 12.6, 12.6), (x, Y(16), 16, 12.6, 12.6)], cream, up=(1, 0, 0))      # cream sock above the hoof
            hoof(L, x, Y(0))
            leaf_ring(L, (x, Y(30)), 13, 30, 5, seed=20 + (s > 0) + 2 * front)                    # leaf rings (FRONT LEG box)
            leaf_ring(L, (x, Y(58)), 14, 60 if front else 56, 4, seed=30 + (s > 0) + 2 * front)

# ---------------------------------------------------------------- garland (neck + along the back)
def _garland():
    q = pk.P["Body"]
    # neck ring: leaves + big pink flowers on the shoulders, white ones between
    pk.wreath(q, (0, -58), 30, 28, 138, tilt=6, step=20, w=12, L=17, seed=6,
              flowers=((330, "pink", 15), (210, "pink", 15), (0, "pink", 15), (180, "pink", 15), (30, "petal", 8), (150, "petal", 8),
                       (290, "pink", 10), (250, "pink", 10), (60, "pink", 10), (120, "pink", 10)))
    for s in (1, -1):                                                          # big flowers low on the shoulders (FRONT)
        pk.flower(q, (s * 38, -66, 116), (s, -0.6, 0.2), 13, "pink", 0.7 + s)
        pk.lf(q, (s * 36, -64, 106), (s * 46, -60, 96), (s, -0.6, 0), 10, 1 + (s > 0))
    for s in (1, -1):                                                          # along both back sides to the hip
        pts = []
        for k, y in enumerate(range(-40, 84, 14)):
            zt = pk.lerp(BT, y)[1]; hw = pk.lerp(BT, y)[2]
            pts.append(((s * (hw - 4), y, zt - 6 - 4 * math.sin(k)), (0, 1, -0.1), (s, 0, 0.8)))
        pk.tuft(q, pts, 7 + (s > 0), 8, 11)
        for y, kind, r in ((-34, "pink", 12), (-20, "pink", 9), (34, "pink", 9), (56, "petal", 8)):      # concept: cluster on the shoulder, few on the back
            zt = pk.lerp(BT, y)[1]; hw = pk.lerp(BT, y)[2]
            pk.flower(q, (s * (hw - 1), y, zt - 9), (s, 0, 0.75), r, kind, y * 0.07 + (s > 0))

# ---------------------------------------------------------------- head
HT = ((-109, 163, 179, 10), (-102, 160, 185, 14), (-94, 159, 190, 18), (-89, 160, 196, 25), (-86, 162, 204, 30), (-74, 166, 211, 31),
      (-62, 169, 213, 30), (-54, 172, 208, 26), (-48, 176, 200, 20))
EX_, EZ = 16, 189
def _head():
    q, d = part("Head", (0, -80, 170), "Body")
    def mat(i, j):
        a = pk.ang(j, 18); s = math.sin(math.radians(a)); c = math.cos(math.radians(a))
        if i <= 2 and s < 0.0: return cream(i, j)                              # cream muzzle + lower jaw
        if i <= 1 and abs(c) > 0.6: return cream(i, j)
        return fur(i + 4, j, s > 0.5)
    pk.ybody(q, HT, mat, n=18, ex=0.6, front="cream", back="fur")
    pk.pillow(q, (0, -110, 179), (7, 3.5, 5), M["nose"], ch=0.45)               # nose
    pk.pillow(q, (0, -109, 182), (3.5, 3, 1.6), M["ant_l"], (0, -0.3, 1), (0, -1, 0), ch=0.4)
    for s in (1, -1):                                                          # gentle smile
        pk.line(d, [(0, -110, 175), (0, -109.8, 171), (s * 5, -108.6, 168), (s * 9, -105, 170)], 1.6, 1.3, key="dark")
        y0 = pk.yfront(HT, s * EX_, EZ, 0.6)
        n = (s * 0.18, -1, 0.04)
        E = pk.eye(q, (s * EX_, y0 - 0.3, EZ), n, 9.5, 11.5, ("rim", "eye", "iris", "shine"))
        nn, u, sd = pk.frame(n); C = p3(s * EX_, y0 - 0.3, EZ)                         # dark pupil
        pk.bp.loft(q, [pk.oct_pts(C + nn * 0.02 + u * 0.005, sd, u, 0.04, 0.05, 0.35), pk.oct_pts(C + nn * 0.03 + u * 0.005, sd, u, 0.036, 0.046, 0.35)], M["pup"])
        pk.bp.loft(q, [pk.oct_pts(C + nn * 0.032 + u * 0.035 - sd * 0.02, sd, u, 0.02, 0.022, 0.3), pk.oct_pts(C + nn * 0.04 + u * 0.035 - sd * 0.02, sd, u, 0.017, 0.019, 0.3)], M["shine"])
    for s in (1, -1):
        e, _ = part(f"Ear{'L' if s > 0 else 'R'}", (s * 34, -58, 210), "Head")
        pk.ohr(e, (s * 30, -60, 208), (s * 70, -48, 226), (s * 0.45, -1, 0.35), 32, 8, ("fur", "fur_l"), ("ear2", "ear", "ear3"), rows=7, seed=3 + s)

# ---------------------------------------------------------------- antlers
def _antlers():
    for s in (1, -1):
        q, _ = part(f"Antler{'L' if s > 0 else 'R'}", (s * 14, -60, 212), "Head")
        X = lambda p: (s * p[0] * 0.93, p[1], 206 + (p[2] - 206) * 0.92)            # measured: antlers 7 % too wide, 8 % too tall
        beam = [(12, -60, 208, 7.5), (30, -56, 222, 7), (50, -40, 234, 6.5), (68, -14, 244, 6), (80, 14, 252, 5.5), (86, 34, 264, 5)]
        tines = [((30, -56, 222), (28, -66, 246), (30, -72, 270), 5.5), ((30, -56, 222), (36, -30, 220), (40, -6, 228), 5), ((50, -40, 234), (48, -50, 262), (52, -56, 290), 5.2),
                 ((54, -36, 236), (78, -36, 232), (96, -40, 240), 5), ((68, -14, 244), (70, -14, 270), (74, -12, 294), 4.8),
                 ((80, 14, 252), (82, 10, 276), (84, 6, 286), 4.6)]
        mat = lambda j: M[("ant", "ant_l", "ant", "ant_d")[j % 4]]
        pk.limb(q, [X(p[:3]) + (p[3],) for p in beam], mat, ch=0.18)
        ends = [beam[-1][:3]]
        for a, m, b, r in tines:
            pk.limb(q, [X(a) + (r,), X(m) + (r * 0.9,), X(b) + (r * 0.8,)], mat, ch=0.18)
            ends.append(b)
        rnd = random.Random(40 + s)
        for k, e in enumerate(ends):                                           # blossom cluster at every tip: 1-2 pink + leaves
            kind = "petal" if k in (1, 3) and s > 0 or k == 2 and s < 0 else "pink"
            n = V((s * 0.4, -0.7, 0.6)).normalized()
            pk.flower(q, X((e[0], e[1] - 3, e[2] + 1)), tuple(n), 12.5 if kind == "pink" else 9.5, kind, k * 1.3 + s)
            for t in range(2):
                dv = V((s * rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.8, 0.2))).normalized()
                pk.lf(q, X(e), tuple(V(X(e)) + dv * 17), (s * 0.3, -1, 0.3), 10, t + k)
        for a, b in ((beam[2], beam[3]), (beam[3], beam[4]), (beam[1], beam[2]), (beam[4], beam[5])):     # blossoms along the beam
            m = tuple((a[i] + b[i]) / 2 for i in range(3))
            pk.flower(q, X((m[0], m[1] - 7, m[2] + 5)), (s * 0.3, -0.8, 0.5), 10.5, "pink", m[2] * 0.1)
            pk.lf(q, X(m), X((m[0] + 6, m[1] + 4, m[2] - 9)), (s * 0.4, -1, 0.2), 8, int(m[2]))

STEPS = [("body", _body), ("legs", _legs), ("garland", _garland), ("head", _head), ("antlers", _antlers)]
pk.main("Bluetenhirsch", "bluetenhirsch", 0, COL, FUR, STEPS, HERE, light=1.5, side_az=90, gaps=False,
        passform=True, shots=[((0, -80, 190), 90, 4, 110),                 # A: HEAD SIDE
               ((50, -66, 255), 0, 6, 110),                 # B: ANTLER
               ((0, -60, 130), 25, 10, 140),                # C: GARLAND
               ((20, -56, 20), 60, 6, 60),                  # D: HOOF / FRONT LEG
               ((0, 10, 150), 0, 70, 170),                  # E: BACK FLOWERS from above
               ((0, 90, 130), 180, 6, 90)])                 # F: TAIL from behind
