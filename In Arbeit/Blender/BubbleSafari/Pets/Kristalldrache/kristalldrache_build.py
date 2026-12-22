"""Kristalldrache v2 - Bubble-Safari-Pet (Kristall, selten), Blockfiguren-Bauweise, nach ansichten-kristall-selten.webp Zeile 3
+ details-kristall-selten.webp Zeile 3 (3/4, FACE, DETAIL A Kopf, DETAIL B Fluegel). KEINE Plattform.
Headless: blender -b --factory-startup --python kristalldrache_build.py -- <ABS Renders> [sheet|still|all|score]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px = mask px, ground z 0, faces -Y, x+ = its left; side px X -> y = X - 160), measured on the concept grid:
#   FRONT 313 x 266: wings RAISED, wrist knob x +-105 z 248, outer corner x +-150 z 178, finger tips (cyan crystal claws)
#     x +-153 z 115 / +-110 z 102 / +-72 z 106; membrane purple at the bones -> magenta -> pink at the scalloped edge.
#     head z 180..240 (crest to z 262), eyes magenta x +-15 z 206, mouth OPEN z 165..192; pale lavender belly plates x +-25 from z 50
#     up the throat to z 165 (stacked V-scales); big cyan crystal on each shoulder x +-62 z 60..100; chunky front legs x +-62,
#     paws x +-(42..84) with 4 lilac claws; hind paws visible outside at x +-92.
#   SIDE 332 x 263: snout y -155 z 200..215, skull back y -60, eye y -115 z 207; lower jaw tip y -140 z 160; S-neck centre y ~-82,
#     front edge y -105 (pale plates), crest crystals sweep back from the forehead to y -30 and down the neck; body y -100..100,
#     belly z 45, back z 118; haunch y -10..60 z 20..110 with a cyan hip crystal; tail drops to y 140 z 45, curls up to a cyan tip
#     crystal y 140 z 125; crystal spikes (cyan / purple) along spine and tail.
#   TOP: wings spread sideways x +-155, tail straight back, head forward.
# CONFLICT: SIDE (drawn turned) shows the wing reaching far back (to y +155); TOP shows only ~80 px depth -> TOP + FRONT win,
#   wings lean back moderately (WT).
COL = dict(fur="#4C32AC", fur_l="#6143CD", fur_d="#392389", fur2="#8452E9", dark="#241660", belly="#BDBEF6", belly2="#A096EC", belly3="#D4D6FB",
           pink="#F06CE6", pink_l="#F8A6F2", mag="#C548F0", mem="#6A48D4", mem_d="#5236B8", mem_l="#8452E9", bone="#3A2490", bone_l="#4F35B0",
           cy="#4BADF2", cy_l="#9DE4FF", cy_d="#2B6FD0", pu="#8452E9", pu_l="#C59AF6", pu_d="#5A35B8",
           mouth="#5A1048", tongue="#E060A8", teeth="#F4F0FF", claw="#D9B8F8", claw_l="#F2E2FF", glow="#FF4CE8", glow_l="#FFC4F6",
           rim="#1A0E40", nose="#1A0E40", shine="#FFFFFF")
FUR = ("fur", "fur_l", "fur_d", "belly", "belly2")
fur = pk.mix("fur", "fur_l", "fur_d", "fur2")
CY = ("cy_l", "cy", "cy_d"); PU = ("pu_l", "pu", "pu_d")
EX = 0.7
def kr(q, p, d, r, h, keys): pk.kristall(q, p, d, r, h, keys, sides=6)
def plate(q, c, n, w, h, key, d=2.6):
    """Flat chunky belly / throat plate, its lower edge tilted out (roof tiles)."""
    pk.pillow(q, c, (w, d, h), M[key], n, (0, 0, 1), ch=0.3, taper=0.8)
def scales(q, T, kind, rows, angs, flow, keyf, L=17, w=13, e=-1, ex=EX, seed=1, skip=None):
    """Overlapping block scales (leaf blades, Hirsch / wolf fur style) on a ybody / zbody surface."""
    rnd = random.Random(seed); k = 0
    for i, r in enumerate(rows):
        for a in angs:
            aa = a + rnd.uniform(-5, 5) + (9 if i % 2 else 0)
            p, n = (pk.ysurf if kind == "y" else pk.zsurf)(T, r, aa, e, ex)
            if skip and skip(p, n): continue
            k += 1; pk.fur(q, [(p, n, flow(p, n))], keyf(p, n), L=(L, L * 1.15), w=(w, w * 1.1), seed=seed * 100 + k, th=4.5)

# ---------------------------------------------------------------- body, legs
BT = ((-104, 58, 110, 30), (-86, 46, 124, 43), (-56, 42, 130, 50), (-16, 44, 124, 48), (24, 46, 118, 46), (60, 48, 110, 42), (86, 54, 100, 32), (102, 62, 90, 20))
def _body():
    q, d = part("Body", (0, -10, 90))
    pk.ybody(q, BT, lambda i, j: fur(i, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=EX, seed=3, front="fur", back="fur_d")
    dark = lambda p, n: ("fur_d", "fur") if n[2] < -0.3 else ("fur", "fur_l") if n[2] < 0.5 else ("fur_l", "fur2")
    scales(q, BT, "y", range(-80, 100, 13), [a for a in range(-30, 211, 20) if not 78 < a < 102], lambda p, n: (0, 0.85, -0.45), dark, seed=3,
           skip=lambda p, n: p[1] < -70 and abs(p[0]) < 34 and n[2] < 0.6)
    # pale belly: clean overlapping plates in a brick pattern (FRONT / 3/4: pale strip from the throat down between the front legs)
    for r, z in enumerate(range(52, 134, 9)):
        xs = (-12, 0, 12) if r % 2 == 0 else (-18, -6, 6, 18)
        for k, x in enumerate(xs):
            if abs(x) > 12 + min(r, 5) * 1.6: continue
            y = (pk.yfront(BT, x, z, EX) or -100) - 2.2
            plate(q, (x, y, z), (x * 0.01, -1, -0.15), 8.5, 6.5, ("belly", "belly3", "belly", "belly2")[(r + k) % 4])
    for s in (1, -1):
        o = 0 if s > 0 else 22                                                     # SIDE: the far legs stand a little behind
        L, ld = part(f"LegF{'L' if s > 0 else 'R'}", (s * 56, -84 + o, 104), "Body")
        pk.limb(L, [(s * 52, -82 + o, 102, 18, 19), (s * 57, -77 + o, 80, 17, 18), (s * 58, -72 + o, 58, 16, 17)], lambda j: fur(2, j, j in (2, 3, 4)))          # upper arm, elbow back
        pk.limb(L, [(s * 60, -72 + o, 62, 16, 17), (s * 62, -90 + o, 22, 15, 15)], lambda j: fur(4, j, j in (2, 3)))              # forearm forward
        pk.pillow(L, (s * 62, -68 + o, 58), (14, 12, 12), M["fur_d"], (0, 1, 0), ch=0.35)                                       # elbow
        for k, z in enumerate((100, 86, 72, 44, 32)):                                                                            # leg scales
            pk.fur(L, [((s * 76, -84 + o + (z < 60) * -10, z), (s, -0.2, 0), (0, 0.3, -1))], ("fur", "fur_l", "fur_d"), L=(15, 17), w=(12, 13), seed=60 + k + (s > 0) * 9, th=4)
        pk.pillow(L, (s * 58, -84 + o, 96), (15, 17, 15), lambda j: fur(1, j, j in (2, 3, 4)), (0, -1, 0), (s * 0.35, 0, 1), ch=0.45, taper=0.72)   # rounded shoulder
        for k, (x, y, z, n) in enumerate(((74, -74, 82, (1, 0.3, 0)), (74, -66, 68, (1, 0.4, 0)), (68, -62, 82, (0.5, 1, 0)), (68, -58, 66, (0.5, 1, 0)),
                                           (74, -82, 60, (1, 0, 0)), (62, -60, 96, (0.4, 1, 0.3)))):                 # scales on the outside / back of the upper arm
            pk.fur(L, [((s * (x - 2), y + o, z), (s * n[0], n[1], n[2]), (0, 0.2, -1))], ("fur", "fur_l", "fur_d") if k % 2 else ("fur_l", "fur2", "fur"),
                   L=(13, 15), w=(12, 13), seed=400 + k + (s > 0) * 30, th=4)
        for r, y in enumerate((-98, -86, -74)):                                                    # shoulder scales: overlapping blades over the top and outside
            for k, a in enumerate((100, 70, 40, 10, -20)):
                aa = math.radians(a + (12 if r % 2 else 0)); n = V((s * math.cos(aa), 0, math.sin(aa)))
                pc = V((s * 58, y + o, 96)) + V((n.x * 14, 0, n.z * 14))
                pk.fur(L, [(tuple(pc), tuple(n), (s * 0.3 * math.sin(aa), 0.25, -1))], ("fur_l", "fur", "fur_d") if (r + k) % 2 else ("fur2", "fur_l", "fur"),
                       L=(13, 15), w=(12, 13), seed=300 + r * 10 + k + (s > 0) * 50, th=4)
        for k, (dx, y, z) in enumerate(((-7, -106, 102), (7, -106, 100), (0, -105, 86), (-6, -102, 72), (6, -101, 70),       # scales on the front of the leg
                                        (0, -96, 54), (-5, -100, 40), (5, -101, 38), (0, -104, 26))):
            pk.fur(L, [((s * (58 + dx + (z < 60) * 3), y + o, z), (s * 0.15, -1, 0.1), (0, -0.25, -1))], ("fur_l", "fur", "fur_d") if k % 2 else ("fur2", "fur_l", "fur"),
                   L=(13, 15), w=(12, 13), seed=150 + k + (s > 0) * 20, th=4)
        pk.pfote(L, (s * 63, -100 + o, 10), 24, 18, 10, ("fur_l", "fur2"), toes=4)
        for k in range(4):                                                                                                       # lilac claws
            kr(L, (s * 63 + (k - 1.5) * 24 * 0.49, -100 + o - 26, 7), (0, -1, -0.5), 5, 14, ("claw_l", "claw", "pu_l"))
        kr(L, (s * 66, -104 + o, 82), (s * 0.45, -0.55, 1), 11, 40, CY)                                                          # BIG shoulder crystal
        kr(L, (s * 76, -92 + o, 78), (s * 0.9, -0.1, 0.7), 7, 24, CY)
        kr(L, (s * 70, -100 + o, 92), (s * 0.8, -0.5, 0.6), 6, 18, PU)
        oh = 0 if s > 0 else -16
        H, hd = part(f"LegB{'L' if s > 0 else 'R'}", (s * 36, 14 + oh, 96), "Body")
        pk.ybody(H, tuple((y + oh, zb, zt, hw, s * 38) for y, zb, zt, hw in ((-24, 48, 86, 13), (-10, 34, 102, 18), (10, 28, 110, 21), (32, 30, 106, 20), (52, 46, 88, 14))),
                 lambda i, j: fur(i + 3, j, math.sin(math.radians(pk.ang(j, 14))) > 0.4), n=14, ex=EX, seed=21 + (s > 0), front='fur', back='fur_d')   # round thigh
        scales(H, ((-18 + oh, 40, 104, 20, s * 37), (16 + oh, 34, 110, 22, s * 37), (50 + oh, 40, 104, 20, s * 37)), "y", (-10 + oh, 16 + oh, 40 + oh),
               (-30, -5, 20, 45) if s > 0 else (135, 160, 185, 210), lambda p, n: (0, 0.7, -0.7), dark, L=16, w=13, seed=70 + (s > 0))
        pk.limb(H, [(s * 38, 30 + oh, 52, 16, 17), (s * 38, 52 + oh, 30, 14, 15), (s * 38, 44 + oh, 14, 14, 14)], lambda j: fur(5, j, j in (2, 3)))
        pk.pfote(H, (s * 38, 38 + oh, 10), 24, 18, 10, ("fur_l", "fur2"), toes=4)
        for k in range(4):
            kr(H, (s * 38 + (k - 1.5) * 24 * 0.49, 38 + oh - 26, 7), (0, -1, -0.5), 5, 14, ("claw_l", "claw", "pu_l"))
        kr(H, (s * 56, 12 + oh, 78), (s * 1, -0.2, 0.55), 9, 30, CY)                                                            # hip crystal (SIDE)
        kr(H, (s * 54, 30 + oh, 96), (s * 0.8, 0.4, 0.8), 6, 20, PU)
    for k, y in enumerate((-58, -36, -14, 8, 30, 52, 74)):                                     # spine: big cyan crystals, purple ones beside
        z = pk.ysurf(BT, y, 90, -4, EX)[0][2]; f = 1 - k * 0.06
        kr(q, (0, y, z), (0, 0.35, 1), 9 * f, 32 * f, CY)
        for sx in (1, -1): kr(q, (sx * 12, y + 9, z - 3), (sx * 0.55, 0.4, 1), 5.5 * f, 18 * f, PU)

def _tail():
    q, d = part("Tail", (0, 90, 78), "Body")
    C = [(0, 82, 80, 20, 18), (0, 106, 56, 17, 15), (0, 128, 40, 14, 12), (0, 150, 34, 12, 10), (0, 170, 54, 10, 9), (0, 180, 74, 8, 7),
         (0, 176, 96, 7, 6), (0, 164, 112, 6, 5)]
    pk.tube(q, C, lambda i, j: fur(i // 2, j, 3 < j < 12), n=14, ex=EX, seed=5, cap1="fur_d")
    for t in [x * 0.5 for x in range(1, 13)]:                                                  # tail scales on the sides
        for a in (20, 160, -40, 220):
            p, n = pk.tube_surf(C, t, a, -1, EX); c0, c1 = V(C[min(int(t), 6)][:3]), V(C[min(int(t), 6) + 1][:3])
            pk.fur(q, [(p, n, tuple((c1 - c0).normalized()))], ("fur", "fur_l", "fur_d"), L=(14, 16), w=(11, 12), seed=int(t * 40 + a), th=4)
    for k in range(1, 14):                                                                     # crystal spikes along the top, smaller to the tip
        p, n = pk.tube_surf(C, k * 0.5, 90, -2, EX)
        kr(q, p, n, 6.5 - k * 0.25, 22 - k * 0.8, CY if k % 2 else PU)
    kr(q, (0, 160, 115), (0, -0.55, 1), 7, 28, CY)                                              # cyan tip crystal
    kr(q, (0, 164, 112), (0.6, -0.2, 0.8), 4.5, 16, PU); kr(q, (0, 164, 112), (-0.6, -0.2, 0.8), 4.5, 16, PU)

# ---------------------------------------------------------------- wings (DETAIL B)
WT = 0.24          # wings lean back with height (TOP view: ~80 px deep)
def wing(s):
    W, wd = part(f"Wing{'L' if s > 0 else 'R'}", (s * 40, -4, 126), "Body")
    Y = lambda x, y, z: V((s * x, y, z))
    S, EL, WR, CO = Y(40, -4, 126), Y(53, -2, 214), Y(96, -14, 246), Y(154, 118, 190)          # flat top edge out to x 152 (FRONT)          # root over the front of the body (SIDE X 145), wrist high
    TIPS = [Y(164, 74, 122), Y(122, 18, 118), Y(80, -6, 122)]        # cupped: inner panels face the front, outer the side
    th = 0.04
    def col(t, k):                                       # t = 0 at the bones .. 1 at the free edge: purple -> magenta -> pink
        h = k % 3
        if t < 0.14: return ("mem_d", "mem", "mem_d")[h]
        if t < 0.28: return ("mem", "mem_l", "mem")[h]
        if t < 0.44: return ("mem_l", "mag", "mem_l")[h]
        if t < 0.62: return ("mag", "pink", "mag")[h]
        return ("pink", "pink_l", "pink")[h]
    def panel(apex, a, b, k0, sag=0.16, NR=7, NC=3, bones=(True, True)):
        """Membrane fan between two bones: small tiles (mosaic), scalloped free edge (sag), gradient from the apex."""
        A, B, C = apex, a, b
        nrm = (B - A).cross(C - A).normalized()
        if nrm.y > 0: nrm = -nrm
        edge = lambda u: B.lerp(C, u).lerp(A, math.sin(math.pi * u) * sag)
        P = lambda t, u: (A + (edge(u) - A) * t) / 100
        for i in range(NR):
            for j in range(NC):
                t0, t1, u0, u1 = i / NR, (i + 1) / NR, j / NC, (j + 1) / NC
                c4 = [P(t0, u0), P(t0, u1), P(t1, u1), P(t1, u0)]
                cen = sum(c4, V()) / 4; c4 = [cen + (p - cen) * 0.95 for p in c4]
                off = nrm * ((i + j) % 2) * 0.006
                pk.bp.hexa(W, [p - nrm * th / 2 + off for p in c4], [p + nrm * th / 2 + off for p in c4], M[col((t0 + t1) / 2, i * 2 + j + k0)])
        return nrm
    nrm = panel(WR, CO, TIPS[0], 0, sag=0.08, NR=9, NC=3)            # all fingers fan out from the wrist (bat wing, scalloped)
    panel(WR, TIPS[0], TIPS[1], 1, sag=0.09, NR=8, NC=3)
    panel(WR, TIPS[1], TIPS[2], 2, sag=0.09, NR=8, NC=3)
    panel(WR, TIPS[2], S, 1, sag=0.08, NC=2)
    panel(WR, S, EL, 0, sag=0.0, NR=5, NC=2)                                                   # arm membrane up to the elbow (FRONT: wing reaches in to the neck)
    bone = lambda j: M["bone" if j % 2 else "bone_l"]
    seg = lambda a, b, r0, r1: pk.limb(W, [tuple(a) + (r0, r0), tuple(b) + (r1, r1)], bone, up=(0, -1, 0))
    seg(S, EL, 10, 8.5); seg(EL, WR, 8.5, 7.5); seg(WR, CO, 7.5, 5.5)
    pk.pillow(W, tuple(EL), (10, 9, 9), M["fur_d"], ch=0.35)                                     # elbow knob                                                    # arm, top bone
    for a in TIPS: seg(WR, a, 6, 4.5)                                                           # fingers
    for a, b, n_, r in ((S, EL, 1, 8), (EL, WR, 1, 7.5), (WR, CO, 4, 7), (WR, TIPS[0], 2, 6), (WR, TIPS[1], 1, 6), (WR, TIPS[2], 1, 6)):   # knuckle blocks (DETAIL B: mostly on the top bone)
        for k in range(n_):
            p = a.lerp(b, (k + 1) / (n_ + 1)); pk.pillow(W, tuple(p), (r, r * 0.8, r * 0.75), M["fur_d"], tuple((b - a).normalized()), tuple(nrm), ch=0.35)
    for a in TIPS:                                                                              # cyan crystal claws at the finger tips
        kr(W, tuple(a), (0, 0.05, -1), 5, 14, CY)
    kr(W, tuple(CO), (s * 0.35, 1, -0.45), 4.5, 16, CY)
    pk.pillow(W, tuple(WR), (11, 10, 10), M["fur_d"], ch=0.35)                                   # wrist knob
    kr(W, tuple(WR + V((0, 0, 4))), (-s * 0.35, -0.1, 1), 6.5, 20, PU)                          # thumb claw on the wrist (purple)
    kr(W, tuple(WR + V((s * 4, 0, 2))), (s * 0.5, -0.3, 0.8), 4, 12, CY)

def _wings():
    for s in (1, -1): wing(s)

# ---------------------------------------------------------------- neck, head (FACE, DETAIL A)
NC_ = [(0, -78, 112, 28, 28), (0, -84, 138, 24, 25), (0, -88, 160, 21, 22), (0, -88, 180, 19, 20), (0, -86, 198, 18, 19)]
def _neck():
    q, d = part("Neck", (0, -80, 130), "Body")
    pk.tube(q, NC_, lambda i, j: fur(i + 3, j, False), n=16, ex=EX, seed=8)
    ctr = lambda z: pk.lerp(((112, -78), (138, -84), (160, -88), (180, -88), (198, -86)), z)[0]
    for r, z in enumerate(range(124, 192, 9)):                                                  # pale throat plates (brick pattern)
        rad = 28 - (z - 112) * 0.115
        for k, x in enumerate((-7, 7) if r % 2 else (-11, 0, 11)):
            if abs(x) > rad * 0.5: continue
            plate(q, (x, ctr(z) - math.sqrt(max(rad * rad * 0.74 - x * x, 1)) - 2.0, z), (x * 0.02, -1, -0.12), 8, 6, ("belly", "belly3", "belly", "belly2")[(r + k) % 4])
    for t in [x * 0.5 for x in range(0, 9)]:                                                    # side scales on the neck
        for a in (10, 170):
            p, n = pk.tube_surf(NC_, t, a, -1, EX)
            pk.fur(q, [(p, n, (0, 0.3, -1))], ("fur", "fur_l", "fur_d"), L=(14, 16), w=(12, 13), seed=int(t * 30 + a), th=4)
    for k, (y, z) in enumerate(((-68, 186), (-64, 166), (-60, 146), (-55, 126))):              # crest continues down the back of the neck
        kr(q, (0, y, z), (0, 0.6, 0.8), 7 - k * 0.5, 20 - k * 2, CY if k % 2 == 0 else PU)
        for sx in (1, -1): kr(q, (sx * 10, y + 2, z - 6), (sx * 0.5, 1, 0.3), 4.5, 15, PU if k % 2 == 0 else CY)

EYE = tuple((a * 0.92, b * 0.92) for a, b in ((-9, -4), (-7, 2), (5, 6), (11, 4), (10, -2), (1, -5)))           # slanted almond eye, outer corner up (a = outward, b = up)
def eye(q, s, c, n):
    n, u, sd = pk.frame(n); C = p3(*c); sd = sd * s
    poly = lambda k, e, da=0, db=0: [C + sd * ((a * k + da) / 100) + u * ((b * k + db) / 100) + n * (e / 100) for a, b in EYE]
    pk.bp.loft(q, [poly(1.22, -2), poly(1.22, 0.8)], M["rim"])
    pk.bp.loft(q, [poly(1.0, 0.4), poly(1.0, 1.5)], M["glow"])
    pk.bp.loft(q, [poly(0.45, 1.0, 1, 0.5), poly(0.45, 2.0, 1, 0.5)], M["glow_l"])
    pk.bp.loft(q, [poly(0.18, 1.4, -3, 2), poly(0.18, 2.4, -3, 2)], M["shine"])
    return lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + n * e

# DETAIL A / 3/4: long low snout with a slight upturn at the nose, flat skull, eye set back under a heavy brow; the head is SHORT
# behind the eye - the long crystal mane sweeps back from the skull over the neck (not an upright crown).
# DETAIL A / FACE: blocky dragon head built from chunky blocks - squared cranium, long flat snout with a raised nose block,
# glowing eyes set INTO the skull under heavy V-brows (angry), pale cheek plates, thick lower jaw opened ~30 deg with a pale
# underside, jagged white teeth on both jaws, pink tongue, crystal mane sweeping back.
HINGE = V((0, -92, 190)); JD = V((0, -0.87, -0.5)); JU = V((0, -0.5, 0.87))                        # lower jaw: direction / its up
def _head():
    q, d = part("Head", (0, -104, 214), "Neck")
    blk = lambda c, r, key, n=(0, -1, 0), up=(0, 0, 1), ch=0.34, taper=0.84: pk.pillow(q, c, r, M[key] if isinstance(key, str) else key, n, up, ch=ch, taper=taper)
    blk((0, -96, 212), (21, 17, 18), lambda j: fur(1, j, j in (3, 4, 5)))                          # cranium
    blk((0, -84, 206), (18, 8, 15), "fur_d")                                                      # back of the skull
    blk((0, -137, 203), (12.5, 24, 9.5), lambda j: fur(2, j, j in (3, 4)), taper=0.9)             # long flat snout
    blk((0, -161, 206), (11, 4.5, 8.5), "fur", taper=0.8)                                         # squared nose block
    blk((0, -156, 214.5), (8, 7, 3), "fur_l")                                                     # raised nose bump on top
    for k, y in enumerate((-142, -128, -114)):                                                    # plates along the snout ridge
        blk((0, y, 213.5 + k * 1.5), (7 - k * 0.3 + k, 5.5, 2.4), "fur2" if k % 2 == 0 else "fur_l")
    blk((0, -122, 186), (10.5, 26, 5), "mouth")                                                   # dark mouth inside (roof)
    for s in (1, -1):
        blk((s * 5, -165.6, 209), (2.4, 1.2, 2.0), "nose", ch=0.4)                                 # nostrils on the nose front
        blk((s * 11.5, -134, 194), (2.6, 22, 3.2), "belly2", taper=0.9)                            # pale upper lip edge
        blk((s * 18, -104, 199), (4, 11, 9), "fur2", (s, -0.3, 0))                                # pale cheek plate (DETAIL A)
        blk((s * 20, -95, 207), (3.5, 8, 6), "fur_l", (s, -0.1, 0))
        for k, y in enumerate((-152, -139, -126)):                                                # plates along the snout side
            blk((s * 12.2, y, 205.5 - k * 0.5), (1.6, 6, 4.5 + k * 0.6), "fur_l" if k % 2 == 0 else "fur2", (s, 0, 0), (0, 0, 1))
        # eye: dark socket block on the front-side corner of the cranium, glowing almond eye inside, V brow above
        nE = V((s * 0.55, -0.83, 0.08)).normalized(); c = V((s * 14.5, -113.4, 214))
        blk(tuple(c - nE * 1.0), (7, 2, 5), "rim", tuple(nE), ch=0.3)
        eye(q, s, tuple(c + nE * 0.6), tuple(nE))
        blk((s * 9.5, -117, 223.5), (9, 6, 3.4), "fur_d", (0, -1, 0), (-s * 0.42, 0, 1))           # heavy brow, low at the nose (angry V)
        blk((s * 18, -110, 225), (5, 7, 3.4), "fur_d", (s * 0.6, -0.8, 0), (s * 0.25, 0, 1))
        pk.bp.chunk(q, p3(s * 8, -150, 194), p3(s * 8, -150.5, 179), V((0, -1, 0)), 0.05, 0.042, 0.008, 0.008, M["teeth"], 0.3)   # big upper fangs
        for k in range(6):                                                                     # jagged triangular upper tooth row
            y = -142 + k * 8; x = 10 + k * 0.8; L = 7 if k % 2 == 0 else 4.5
            pk.bp.chunk(q, p3(s * x, y, 192), p3(s * x, y, 192 - L), V((s, 0, 0)), 0.045, 0.04, 0.006, 0.006, M["teeth"], 0.3)
        kr(q, (s * 19, -88, 192), (s * 1, 0.45, -0.1), 5.5, 24, PU)                               # cheek spikes at the jaw hinge (FRONT: head wider there)
        kr(q, (s * 18, -98, 186), (s * 1, 0.2, -0.35), 4.5, 18, CY)
        kr(q, (s * 22, -100, 206), (s * 1, 0.5, 0.15), 4, 16, CY)
    # crystal mane: long crystals sweep BACK and up from the skull in 3 layers (centre, middle, outer), cyan / purple alternating
    for x, y, z, n, r, h, k in (
            (0, -112, 228, (0, 0.55, 1), 7, 26, PU), (0, -100, 232, (0, 0.45, 1), 10, 46, CY), (0, -86, 230, (0, 1, 0.6), 9, 44, PU),
            (0, -76, 222, (0, 1, 0.42), 8, 38, CY),
            (9, -108, 228, (0.3, 0.45, 1), 7, 32, CY), (12, -96, 228, (0.35, 1, 0.75), 8, 38, PU), (12, -84, 224, (0.4, 1, 0.5), 8, 40, CY),
            (12, -74, 214, (0.45, 1, 0.3), 7, 32, PU),
            (19, -100, 220, (0.75, 0.9, 0.55), 6.5, 30, CY), (21, -88, 214, (0.8, 1, 0.3), 7, 34, PU), (20, -78, 204, (0.8, 1, 0.1), 6, 28, CY)):
        for sx in ((1,) if x == 0 else (1, -1)):
            kr(q, (sx * x, y, z), (sx * n[0], n[1], n[2]), r, h, k)
    # lower jaw (thick, pale underside, teeth on top)
    J, jd = part("Jaw", tuple(HINGE), "Head")
    at = lambda t, u=0, x=0: tuple(HINGE + JD * t + JU * u + V((x, 0, 0)))
    pk.pillow(J, at(32, 0), (11, 32, 5.5), lambda j: fur(4, j, j in (3, 4)), tuple(JD), tuple(JU), ch=0.34, taper=0.88)   # jaw
    pk.pillow(J, at(34, -6), (9.5, 28, 3), M["belly"], tuple(JD), tuple(JU), ch=0.34)                                     # pale chin / throat underside
    pk.pillow(J, at(62, 0.5), (8.5, 3.5, 6), M["fur_l"], tuple(JD), tuple(JU), ch=0.34)                                   # squared chin front
    pk.pillow(J, at(36, 5), (7, 22, 1.5), M["tongue"], tuple(JD), tuple(JU), ch=0.35)                                      # tongue
    for s in (1, -1):
        pk.pillow(J, at(20, 1, s * 11), (2.5, 12, 6), M["belly2"], tuple(JD), tuple(JU), ch=0.3)                           # pale jaw side plate
        a = V(at(57, 5, s * 6.5)); pk.bp.chunk(J, p3(*(a - JU * 1)), p3(*(a + JU * 11)), JD, 0.045, 0.036, 0.007, 0.007, M["teeth"], 0.3)  # lower fangs
        for k in range(5):
            a = V(at(48 - k * 8, 5, s * (8.5 - k * 0.3))); L = 6 if k % 2 else 4.5
            pk.bp.chunk(J, p3(*(a - JU * 1)), p3(*(a + JU * L)), V((s, 0, 0)), 0.04, 0.036, 0.006, 0.006, M["teeth"], 0.3)

STEPS = [("body", _body), ("tail", _tail), ("wings", _wings), ("neck", _neck), ("head", _head)]
pk.main("Kristalldrache", "kristall-selten", 2, COL, FUR, STEPS, HERE, passform=True, light=1.2, side_az=70, gaps=0.4,
        glow={"glow": 3.0, "glow_l": 2.0, "cy": 1.1, "cy_l": 1.0, "cy_d": 0.6, "pink": 0.25, "pink_l": 0.2, "mag": 0.15},
        shots=[((0, -110, 210), 70, 6, 160), ((110, -20, 170), 15, 4, 220)])     # A: Kopf von der Seite (DETAIL A), B: linker Fluegel (DETAIL B)
