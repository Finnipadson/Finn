"""Rosenpfau - Bubble-Safari-Pet (Wiese, Legendaer), nach Konzepte/ansichten-rosenpfau.webp + details-rosenpfau.webp. KEINE Plattform.
Scan: python ../../_Skripte/pet_scan_einzel.py <blatt> rosenpfau 0.66 front=8,5,445,458 side=448,5,812,458 back=815,5,1232,458
      q34=1238,5,1662,458 top=1172,548,1435,858   (danach Bodenschatten aus den Masken entfernt)
Headless: blender -b --factory-startup --python rosenpfau_build.py -- <ABS Renders> [sheet|still|all|score]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
pk.fein(dichte=12)
# PLAN (sheet px 0.66, faces -Y, x+ = its left, ground z 0):
#   FRONT: fan = half wheel +-141 wide, top z 287, lowest side feathers at z ~50 (x +-100); body z 40..160, wings to +-55 at z 70..90;
#     head z 160..235 (+-24), rose crown z 215..240, blue crest to z 265; rose collar across the chest z 115..140; legs x +-18, z 0..45.
#   SIDE (beak tip = y -100): head y -92..-40, beak tip y -100 z 172; chest front y -90; body to y 50; fan from the rump leaning
#     back: top feather tip y ~100 z 287, upper-side feathers to y ~137 z 220 (bowl shape); feet y -60..0.
#   TOP: fan arc behind the body, centre feather furthest back, side feathers further forward; body narrow, beak at the front.
#   PARTS: 11 tail feathers (teal blade, gold hex frame, pink gem) / 11 gems (glow); crest 4 blue blades; rose crown 5 roses + leaves;
#     rose collar 5 roses + leaves; 2 folded wings of 3 layered light-blue feather rows; lower tail coverts (BACK); 2 legs,
#     gold anklets, feet 3 toes forward + 1 back; beak yellow 2-tone; eyes big blue, half lids (proud).
COL = dict(blue="#2E5AD0", blue_l="#4672E2", blue_d="#2448B0", blue_h="#5C88EE", edge="#7FA0F0",
           wing="#5E8CF0", wing_l="#8DB6FA", wing_d="#5B66D8", crest="#2E86E8", crest_l="#52B4F6",
           teal="#22AEAA", teal_l="#3CCAC0", teal_d="#178A8C", gold="#FFC21A", gold_d="#D99A10",
           pink="#E8508E", pink2="#C03070", pink_l="#F870A8", gem="#D82CC0", gem_l="#FF80E8",
           leaf="#5DAE47", leaf2="#43902F", leafl="#7CC65A", beak="#FFC21A", beak_d="#E09A10",
           leg="#3A3C6E", leg_d="#2A2A50", leg_l="#4C4E86",
           rim="#141838", eye="#2A7FE0", iris="#7CCBFF", shine="#FFFFFF", white="#F4F8FF", pup="#0C1C4A", lid="#2448B0")
FUR = ("blue", "blue_l", "blue_d", "blue_h", "wing", "wing_l")
blue = pk.mix("blue", "blue_l", "blue_d", "blue_h")

def rose(q, c, n, r, seed=0.0, leaves=True):
    """ROSE CROWN box: dark octagon cup, 5 thick outer petals tilted out, 2 turned square petal layers, square bud; big pointed leaves under it."""
    nn, u, sd = pk.frame(n); C = p3(*c); R = r / 100
    pk.bp.loft(q, [pk.oct_pts(C - nn * R * 0.15, sd, u, R * 0.55, R * 0.55), pk.oct_pts(C + nn * R * 0.3, sd, u, R * 0.72, R * 0.72)], M["pink2"])
    for i in range(5):
        a = seed + math.pi / 2 + 2 * math.pi * i / 5; ps, pu = sd * math.cos(a) + u * math.sin(a), u * math.cos(a) - sd * math.sin(a)
        pn = (nn * 0.75 + ps * 0.66).normalized()                              # petal face tilted outward
        pk.box(q, C + ps * R * 0.66 + nn * R * 0.3, pu, (ps - pn * pn.dot(ps)).normalized(), pn, R * 0.4, R * 0.3, R * 0.11, M["pink"], 0.8)
    for k, (f_, h, rot, key) in enumerate(((0.46, 0.55, 0.785, "pink_l"), (0.22, 0.8, 0.2, "pink"))):
        a = rot + seed; s2 = sd * math.cos(a) + u * math.sin(a); u2 = u * math.cos(a) - sd * math.sin(a)
        pk.box(q, C + nn * (R * h), s2, u2, nn, R * f_, R * f_, R * 0.14, M[key], 0.75)
    if leaves:
        for k in (-1, 1):
            d = (sd * k - u * 0.7).normalized()
            pk.leaf(q, C + d * R * 0.45, C + d * R * 1.55, nn, r * 0.75, pk.LF[(k > 0) + int(seed * 3) % 2], 4.5, 2.5)

# ---------------------------------------------------------------- tail fan
HUB = (0, -16, 122)
ANG = [-38 + 25.6 * k for k in range(11)]                 # 11 feathers from lower-left to lower-right (front view, degrees)
def fdir(a):
    """Front-view direction (c, s) + backward lean measured from the SIDE view: low/side feathers lean back ~0.55, the top one 0.2."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    back = (0.42 + 0.42 * min(1.0, abs(c) / 0.5)) * (0.9 + 0.12 * s)             # lowest feathers curl in again
    return V((c, back, s)), c, s

def feather(q, a, L, w, eye=True, lean=0.0):
    D, c, s = fdir(a); D = D + V((0, lean, 0)); H = p3(*HUB); d = D.normalized(); side = V((-s, 0, c)).normalized(); nrm = d.cross(side).normalized()
    if nrm.y > 0: nrm = -nrm                                                  # flat side faces the front
    T = 4.0 / 100
    prof = ((0.16, 0.14), (0.32, 0.38), (0.5, 0.74), (0.68, 1.0), (0.84, 0.92), (0.95, 0.5), (1.02, 0.06))
    Df = V((D.x, 0, D.z)); By = V((0, D.y, 0))                                        # curved: rises steeply, bends back toward the tip
    P = lambda t: H + Df * (L * t / 100) + By * (L * t ** 1.7 / 100)
    SEC = ((-1, 0), (-0.45, 1), (0, 1.7), (0.45, 1), (1, 0), (0.45, -1), (0, -1.7), (-0.45, -1))   # ridge along the spine, front = +nrm
    sec = lambda t, f, e=0.0: [P(t) + side * (x * w * f / 200) + nrm * (z * T + e) for x, z in SEC]
    pk.bp.loft(q, [sec(t, f) for t, f in prof], lambda j: M[("teal_l", "teal_l", "teal", "teal_d", "teal_d", "teal", "teal", "teal_l")[j]])
    if not eye: return
    gc = P(0.74) + nrm * T * 1.2                                                                    # gem eye on the front face
    hexr = lambda rr, e: [gc + side * (math.cos(t) * rr * 0.78 / 100) + d * (math.sin(t) * rr * 1.3 / 100) + nrm * e for t in [math.pi * (i / 3 + 1 / 6) for i in range(6)]]
    R0 = w * 0.47
    pk.bp.loft(q, [hexr(R0, -0.006), hexr(R0, 0.03), hexr(R0 * 0.74, 0.036)], lambda j: M["gold" if j in (1, 2, 3) else "gold_d"])
    pk.bp.loft(q, [hexr(R0 * 0.62, 0.012), hexr(R0 * 0.62, 0.042), hexr(R0 * 0.3, 0.064)], lambda j: M["gem_l" if j in (2, 3) else "gem"])
    gb = P(0.93) - nrm * T                                                                          # back: gold tip rim
    rim = lambda e, f: [gb + side * (x * w * f / 200) + d * (y * L / 100) - nrm * e for x, y in ((-0.9, -0.05), (0.9, -0.05), (0.4, 0.06), (-0.4, 0.06))]
    pk.bp.loft(q, [rim(-0.004, 0.85), rim(0.012, 0.85)], M["gold"])

def _fan():
    q, _ = part("Fan", HUB, "Body")
    for k, a in enumerate(ANG):
        feather(q, a, 166 - 22 * abs(math.cos(math.radians(a))), 42)
    for a in ANG[:-1]:                                                         # under-layer of plain teal blades between the eye feathers
        a += 12.8; feather(q, a, (166 - 22 * abs(math.cos(math.radians(a)))) * 0.86, 34, eye=False, lean=0.14)
    pk.pillow(q, (0, HUB[1] + 2, HUB[2]), (26, 8, 26), lambda j: blue(5, j, j in (3, 4)), (0, 1, 0.2), ch=0.35)       # fan root (BACK)

# ---------------------------------------------------------------- body, wings, legs
BT = ((-118, 74, 122, 20), (-110, 54, 136, 31), (-90, 44, 144, 37), (-58, 42, 144, 40), (-28, 44, 138, 39), (0, 52, 128, 34), (22, 64, 116, 24))
def _body():
    q, d = part("Body", (0, 0, 100))
    pk.ybody(q, BT, lambda i, j: blue(i, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=0.82, front="blue", back="blue")
    pk.limb(q, [(0, -80, 128, 18, 20), (0, -72, 148, 14, 15), (0, -64, 166, 14, 14)], lambda j: blue(3, j, j in (3, 4)), up=(0, -1, 0))   # neck
    for s in (1, -1):                                                          # folded wings: 3 rows of broad flat feather plates lying on the body (WING FEATHER box)
        for row, (z, L, w, keys) in enumerate(((136, 30, 26, ("wing_l", "wing")), (120, 34, 28, ("wing_l", "wing")), (104, 38, 30, ("wing", "wing_d")), (88, 42, 30, ("wing_d", "wing")))):
            for k, y in enumerate(range(-74 + row * 7, 16, 15)):              # scale-like rows of feather plates, light on top, darker below
                x = s * (pk.lerp(((0, 38), (0.5, 41), (1, 37)), (y + 74) / 88)[0] + 3 + row * 2)
                fl = V((s * (0.2 + row * 0.12), 0.5, -0.85)).normalized(); A = p3(x, y, z); B = A + fl * (L / 100) + V((s * 0.04, 0, 0))
                pk.leaf(q, A, B, V((s, 0.05, 0.2)), w, keys, 6.0, 2.5, 0.62, 0.9)
    for s in (1, -1):                                                          # wing fronts: feathers fanning down-outward under the collar (FRONT view skirt)
        for lay, (dz, keys) in enumerate(((0, ("wing", "wing_d")), (-14, ("wing_l", "wing")))):
            for k, a in enumerate((12, 28, 44, 60)):
                t = math.radians(a); A = p3(s * (22 + k * 4), -100 + k * 7 + lay * 4, 122 + dz - k * 4)
                dv = V((s * math.sin(t), 0.2, -math.cos(t))).normalized()
                pk.leaf(q, A, A + dv * ((46 + lay * 6 - k * 2) / 100), V((s * 0.35, -1, 0.1)), 26 - lay * 2, keys, 6.0, 3.0, 0.6, 0.8)
    for k, x in enumerate((-22, -11, 0, 11, 22)):                               # lower tail coverts under the fan (BACK view)
        pk.fur(q, [((x, 50, 78 + abs(x) * 0.3), (x * 0.02, 1, -0.2), (x * 0.01, 0.3, -1))], ("wing", "wing_l"), L=(36, 40), w=(13, 15), seed=60 + k, th=5)
    for s in (1, -1):
        L, _ = part(f"Leg{'L' if s > 0 else 'R'}", (s * 18, -46, 50), "Body")
        pk.pillow(L, (s * 18, -46, 50), (14, 14, 12), lambda j: blue(2, j, False), (0, -1, 0))                    # thigh
        pk.limb(L, [(s * 18, -46, 40, 9.5, 9.5), (s * 18, -48, 10, 8.5, 8.5)], lambda j: M["leg" if j % 3 else "leg_l"])
        pk.limb(L, [(s * 18, -47, 36, 10.5, 10.5), (s * 18, -47, 28, 10.5, 10.5)], lambda j: M["gold" if j % 2 else "gold_d"], up=(1, 0, 0))   # anklet
        pk.pillow(L, (s * 18, -50, 9), (12, 12, 7), M["leg"], (0, -1, 0))                                      # FOOT: chunky pad
        for t in (-1, 0, 1):                                                     # 3 thick claw toes fanned forward + 1 back
            A = p3(s * 18 + t * 6, -52, 9); B_ = p3(s * 18 + t * 17, -82, 3)
            pk.bp.chunk(L, A, B_, V((0, 0, 1)), 0.11, 0.12, 0.07, 0.07, M["leg" if t == 0 else "leg_l"], 0.35)
            pk.bp.chunk(L, B_, B_ + (B_ - A).normalized() * 0.09 - V((0, 0, 0.02)), V((0, 0, 1)), 0.07, 0.07, 0.015, 0.015, M["leg_d"], 0.3)   # claw tip
        pk.bp.chunk(L, p3(s * 18, -44, 9), p3(s * 18, -24, 4), V((0, 0, 1)), 0.08, 0.09, 0.03, 0.03, M["leg_d"], 0.3)

def _collar():
    q = pk.P["Body"]
    for k, (x, y, z, r) in enumerate(((0, -118, 120, 18), (-24, -110, 130, 16), (24, -110, 130, 16), (-38, -92, 140, 14), (38, -92, 140, 14))):
        rose(q, (x, y, z), (x / 50, -1, 0.2), r, k * 0.7)
    for s in (1, -1):
        for k, (x, z) in enumerate(((10, 120), (30, 124), (44, 130))):
            pk.lf(q, (s * x, -104 + abs(x) * 0.4, z + 4), (s * (x + 8), -108 + abs(x) * 0.4, z - 10), (s * 0.3, -1, 0), 10, k + (s > 0))

# ---------------------------------------------------------------- head
HT = ((-94, 166, 198, 20), (-86, 160, 210, 29), (-74, 158, 218, 31), (-60, 158, 220, 31), (-48, 162, 215, 27), (-40, 168, 206, 18))
EX_, EZ = 18, 190
def _head():
    q, d = part("Head", (0, -58, 190), "Body")
    pk.ybody(q, HT, lambda i, j: blue(i + 2, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=0.85, front="blue", back="blue")
    B = part("Beak", (0, -84, 186), "Head")[0]                                  # BEAK: big yellow pyramid pointing down-forward, orange underside
    pk.bp.chunk(B, p3(0, -88, 186), p3(0, -128, 166), V((0, -0.3, 1)), 0.22, 0.14, 0.03, 0.02, M["beak"], 0.35)
    pk.bp.chunk(B, p3(0, -90, 177), p3(0, -120, 164), V((0, -0.3, 1)), 0.18, 0.07, 0.02, 0.015, M["beak_d"], 0.35)
    for s in (1, -1):                                                         # EYES: almond white, big blue iris, navy pupil, shine, thick lash flicked out
        y0 = pk.yfront(HT, s * EX_, EZ, 0.85); n = V((s * 0.55, -1, 0.05)).normalized()
        nn, u, sd = pk.frame(n); C = p3(s * EX_, y0 + 0.4, EZ)
        al = lambda rx, rz, e, dz=0.0: [C + sd * (math.cos(t) * rx / 100) + u * (dz + (math.sin(t) * rz * (1.0 if math.sin(t) > 0 else 0.8)) / 100) + nn * e
                                         for t in [2 * math.pi * (k + 0.5) / 12 for k in range(12)]]
        pk.bp.loft(q, [al(13.5, 13, -0.04), al(13.5, 13, 0.006)], M["rim"])
        pk.bp.loft(q, [al(12, 11.5, -0.02), al(12, 11.5, 0.016)], M["white"])
        pk.bp.loft(q, [al(9, 10, 0.0, -0.005), al(8.6, 9.6, 0.026, -0.005)], lambda j: M["iris" if j in (8, 9, 10) else "eye"])
        pk.bp.loft(q, [al(5, 6, 0.0, -0.005), al(4.6, 5.6, 0.034, -0.005)], M["pup"])
        pk.bp.loft(q, [al(2.6, 2.8, 0.02, 0.035), al(2.2, 2.4, 0.042, 0.035)], M["shine"])
        P_ = lambda a, b, e=0.0: C + sd * (s * a / 100) + u * (b / 100) + nn * e      # a > 0 = outer corner
        lid = [P_(-14, 8, 0.0), P_(14, 10.5, 0.0), P_(14, 15, 0.0), P_(-14, 15, 0.0)]     # half-closed lid in body blue, sloping down inward = proud look
        pk.bp.hexa(q, lid, [x + nn * 0.04 for x in lid], M["blue"])
        lash = [P_(-13, 6, 0.0), P_(14, 8.5, 0.0), P_(14, 12, 0.0), P_(-13, 9.5, 0.0)]     # thick black lash on the lid edge
        pk.bp.hexa(q, lash, [x + nn * 0.05 for x in lash], M["rim"])
        F = [P_(13, 8.5, 0.0), P_(21, 13, 0.0), P_(20, 17, 0.0), P_(13, 12, 0.0)]           # outer flick
        pk.bp.hexa(q, F, [x + nn * 0.05 for x in F], M["rim"])
    C_, _ = part("Crest", (0, -48, 224), "Head")                                # CREST: 5 faceted blades fanning up, centre tallest
    for k, (x, a, h) in enumerate(((-17, -30, 0.36), (-8, -14, 0.46), (0, 0, 0.54), (8, 14, 0.46), (17, 30, 0.36))):
        dv = V((math.sin(math.radians(a)), 0.15 + abs(a) / 45, math.cos(math.radians(a))))
        b0 = p3(x * 0.6, -46, 214)
        pk.bp.chunk(C_, b0, b0 + dv * h, V((0, -1, 0)), 0.08, 0.07, 0.12, 0.06, M[("crest", "crest_l")[k % 2]], 0.45)
        pk.bp.chunk(C_, b0 + dv * h, b0 + dv * (h + 0.05) + V((math.sin(math.radians(a)) * 0.03, 0, 0)), V((0, -1, 0)), 0.12, 0.06, 0.03, 0.03, M["crest_l"], 0.3)   # angled cut tip
    R_, _ = part("Crown", (0, -58, 222), "Head")                                # ROSE CROWN: big centre rose, 2 front side roses, 2 behind, leaves
    for k, (x, y, z, r, n) in enumerate(((0, -76, 226, 17, (0, -1, 0.8)), (-27, -68, 222, 14.5, (-0.6, -1, 0.7)), (27, -68, 222, 14.5, (0.6, -1, 0.7)),
                                        (-22, -44, 228, 13, (-0.5, 0.3, 1)), (22, -44, 228, 13, (0.5, 0.3, 1)))):
        rose(R_, (x, y, z), n, r, k * 0.9)
    for s in (1, -1):                                                          # leaves hanging out at the sides of the crown
        for k, (y, z, L) in enumerate(((-74, 216, 22), (-58, 212, 24), (-40, 216, 20))):
            pk.lf(R_, (s * 28, y, z), (s * (28 + L * 0.5), y - 4, z - L * 0.85), (s, -0.3, 0.1), 15, k + (s > 0))

STEPS = [("body", _body), ("fan", _fan), ("collar", _collar), ("head", _head)]
pk.main("Rosenpfau", "rosenpfau", 0, COL, FUR, STEPS, HERE, passform=True, light=1.5, side_az=90, gaps=False,
        glow={"gem": 0.35, "gem_l": 0.6},
        shots=[((0, -62, 200), 0, 4, 95),                    # A: FACE FRONT
               ((0, -62, 200), 90, 4, 95),                   # B: FACE SIDE
               ((-60, 40, 230), 0, 4, 100),                  # C: MANE (fan feathers, image left = its right)
               ((44, -30, 110), 90, 4, 80),                  # D: WING FEATHER
               ((-120, 60, 160), 0, 4, 80),                  # E: TAIL FEATHER
               ((0, -62, 228), 0, 8, 90),                    # F: ROSE CROWN
               ((0, -50, 25), 0, 6, 80),                     # G: FOOT
               ((0, 20, 150), 0, 90, 320)])                  # H: TOP VIEW                # F: fan from behind
