"""Rosenpfau - Bubble-Safari-Pet (Wiese, Legendaer), nach Konzepte/ansichten-rosenpfau.webp + details-rosenpfau.webp. KEINE Plattform.
Scan: python ../../_Skripte/pet_scan_einzel.py <blatt> rosenpfau 0.66 front=8,5,445,458 side=448,5,812,458 back=815,5,1232,458
      q34=1238,5,1662,458 top=1172,548,1435,858   (danach Bodenschatten aus den Masken entfernt)
Headless: blender -b --factory-startup --python rosenpfau_build.py -- <ABS Renders> [sheet|still|all|score]"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import _petkit as pk; importlib.reload(pk)
from _petkit import p3, V, M, part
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
           wing="#7FA6F2", wing_l="#A9C4FA", wing_d="#5C84DE", crest="#3A8EE8", crest_l="#5CB6F6",
           teal="#2EC2BE", teal_l="#5ADCD2", teal_d="#1E9A9C", gold="#FFC21A", gold_d="#D99A10",
           pink="#F06A9E", pink2="#C84A7E", pink_l="#FF96C0", gem="#E83CB4", gem_l="#FF7AD8",
           leaf="#5DAE47", leaf2="#43902F", leafl="#7CC65A", beak="#FFC21A", beak_d="#E09A10",
           leg="#3A3C6E", leg_d="#2A2A50", leg_l="#4C4E86",
           rim="#141838", eye="#2E9CE6", iris="#8FDCFF", shine="#FFFFFF", white="#F4F8FF", pup="#0E2A66", lid="#2448B0")
FUR = ("blue", "blue_l", "blue_d", "blue_h", "wing", "wing_l")
blue = pk.mix("blue", "blue_l", "blue_d", "blue_h")

def rose(q, c, n, r, seed=0.0, leaves=True):
    """Concept rose (ROSE CROWN box): chunky octagon cup, 5 thick outer petals, a turned square petal layer and a bud; 2-3 leaves under it."""
    nn, u, sd = pk.frame(n); C = p3(*c); R = r / 100
    pk.bp.loft(q, [pk.oct_pts(C - nn * R * 0.2, sd, u, R * 0.62, R * 0.62), pk.oct_pts(C + nn * R * 0.35, sd, u, R * 0.8, R * 0.8)], M["pink2"])
    for i in range(5):
        a = seed + 2 * math.pi * i / 5; ps, pu = sd * math.cos(a) + u * math.sin(a), u * math.cos(a) - sd * math.sin(a)
        pk.box(q, C + ps * R * 0.6 + nn * R * 0.32, pu, nn * 0.5 + ps * 0.5, (ps - nn * 0.6).normalized() * -1, R * 0.36, R * 0.3, R * 0.1, M["pink"], 0.85)
    for k, (f_, h, rot, key) in enumerate(((0.5, 0.45, 0.785, "pink_l"), (0.34, 0.62, 0.2, "pink"), (0.17, 0.78, 0.785, "pink2"))):
        a = rot + seed; s2 = sd * math.cos(a) + u * math.sin(a); u2 = u * math.cos(a) - sd * math.sin(a)
        pk.box(q, C + nn * (R * h), s2, u2, nn, R * f_, R * f_, R * 0.12, M[key], 0.8)
    if leaves:
        for k in (-1, 1, 0):
            d = (sd * k * 0.95 - u * (0.6 if k else 1.0)).normalized()
            pk.leaf(q, C + d * R * 0.5, C + d * R * 1.45, nn, r * 0.6, pk.LF[(k > 0) + int(seed * 3) % 2], 4.0, 2.0)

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
    T = 4.5 / 100
    prof = ((0.18, 0.16), (0.35, 0.42), (0.55, 0.78), (0.75, 1.0), (0.9, 0.9), (1.0, 0.38))
    Df = V((D.x, 0, D.z)); By = V((0, D.y, 0))                                        # curved: rises steeply, bends back toward the tip
    P = lambda t: H + Df * (L * t / 100) + By * (L * t ** 1.7 / 100)
    sec = lambda t, f, e=0.0: [P(t) + side * (x * w * f / 200) + nrm * (z * T + e) for x, z in ((-1, -1), (1, -1), (1.08, 0), (1, 1), (-1, 1), (-1.08, 0))]
    pk.bp.loft(q, [sec(t, f) for t, f in prof], lambda j: M[("teal", "teal_l", "teal", "teal_d", "teal", "teal_l")[j % 6]])
    pk.bp.loft(q, [sec(t, f * 0.18, 0.001) for t, f in ((0.18, 1), (0.7, 1))], M["teal_d"])                         # shaft line
    if not eye: return
    gc = P(0.78) + nrm * T                                                                          # gem eye on the front face
    hexr = lambda rr, e: [gc + side * (math.cos(t) * rr * 0.82 / 100) + d * (math.sin(t) * rr * 1.15 / 100) + nrm * e for t in [math.pi * i / 3 for i in range(6)]]
    R0 = w * 0.42
    pk.bp.loft(q, [hexr(R0, -0.004), hexr(R0, 0.03), hexr(R0 * 0.8, 0.034)], lambda j: M["gold" if j % 2 else "gold_d"])
    pk.bp.loft(q, [hexr(R0 * 0.6, 0.01), hexr(R0 * 0.6, 0.042), hexr(R0 * 0.22, 0.06)], lambda j: M[("gem", "gem_l", "gem")[j % 3]])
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
BT = ((-116, 78, 124, 20), (-108, 58, 138, 31), (-88, 48, 146, 37), (-56, 46, 148, 40), (-28, 46, 146, 40), (0, 52, 140, 36), (22, 64, 128, 26))
def _body():
    q, d = part("Body", (0, 0, 100))
    pk.ybody(q, BT, lambda i, j: blue(i, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=0.7, front="blue", back="blue")
    pk.limb(q, [(0, -78, 130, 21, 22), (0, -70, 150, 18, 18), (0, -62, 168, 17, 16)], lambda j: blue(3, j, j in (3, 4)), up=(0, -1, 0))   # neck
    for s in (1, -1):                                                          # folded wings: 3 rows of broad flat feather plates lying on the body (WING FEATHER box)
        for row, (z, L, w, keys) in enumerate(((132, 30, 24, ("wing_d", "wing")), (114, 38, 28, ("wing", "wing_d")), (94, 46, 30, ("wing_l", "wing")))):
            for k, y in enumerate(range(-72 + row * 6, 14, 17)):
                x = s * (pk.lerp(((0, 38), (0.5, 41), (1, 37)), (y + 74) / 88)[0] + 2 + row * 2.5)
                fl = V((s * (0.15 + row * 0.1), 0.6, -0.8)).normalized(); A = p3(x, y, z); B = A + fl * (L / 100) + V((s * 0.05, 0, 0))
                pk.leaf(q, A, B, V((s, 0.05, 0.2)), w, (keys[0], keys[1]), 4.5, 2.5, 0.5, 0.75)
    for k, x in enumerate((-22, -11, 0, 11, 22)):                               # lower tail coverts under the fan (BACK view)
        pk.fur(q, [((x, 50, 78 + abs(x) * 0.3), (x * 0.02, 1, -0.2), (x * 0.01, 0.3, -1))], ("wing", "wing_l"), L=(36, 40), w=(13, 15), seed=60 + k, th=5)
    for s in (1, -1):
        L, _ = part(f"Leg{'L' if s > 0 else 'R'}", (s * 18, -46, 50), "Body")
        pk.pillow(L, (s * 18, -46, 50), (14, 14, 12), lambda j: blue(2, j, False), (0, -1, 0))                    # thigh
        pk.limb(L, [(s * 18, -46, 40, 9.5, 9.5), (s * 18, -48, 10, 8.5, 8.5)], lambda j: M["leg" if j % 3 else "leg_l"])
        pk.limb(L, [(s * 18, -47, 36, 10.5, 10.5), (s * 18, -47, 28, 10.5, 10.5)], lambda j: M["gold" if j % 2 else "gold_d"], up=(1, 0, 0))   # anklet
        pk.pillow(L, (s * 18, -50, 6), (10, 10, 5), M["leg"], (0, -1, 0))
        for t in (-1, 0, 1):                                                     # 3 toes forward + 1 back
            pk.bp.chunk(L, p3(s * 18 + t * 5, -50, 8), p3(s * 18 + t * 17, -80, 4), V((0, 0, 1)), 0.11, 0.08, 0.06, 0.05, M["leg_d" if t else "leg"], 0.3)
        pk.bp.chunk(L, p3(s * 18, -44, 7), p3(s * 18, -26, 4), V((0, 0, 1)), 0.08, 0.09, 0.04, 0.05, M["leg_d"], 0.3)

def _collar():
    q = pk.P["Body"]
    for k, (x, y, z, r) in enumerate(((0, -116, 122, 19), (-28, -108, 124, 16.5), (28, -108, 124, 16.5), (-46, -88, 130, 14), (46, -88, 130, 14))):
        rose(q, (x, y, z), (x / 50, -1, 0.2), r, k * 0.7)
    for s in (1, -1):
        for k, (x, z) in enumerate(((10, 110), (30, 114), (44, 120))):
            pk.lf(q, (s * x, -104 + abs(x) * 0.4, z + 4), (s * (x + 8), -108 + abs(x) * 0.4, z - 10), (s * 0.3, -1, 0), 10, k + (s > 0))

# ---------------------------------------------------------------- head
HT = ((-94, 166, 200, 19), (-86, 158, 216, 28), (-72, 154, 227, 31), (-54, 154, 230, 31), (-38, 158, 225, 27), (-28, 165, 212, 18))
EX_, EZ = 15, 198
def _head():
    q, d = part("Head", (0, -58, 190), "Body")
    pk.ybody(q, HT, lambda i, j: blue(i + 2, j, math.sin(math.radians(pk.ang(j, 18))) > 0.5), n=18, ex=0.62, front="blue", back="blue")
    B = part("Beak", (0, -84, 186), "Head")[0]                                  # beak: yellow pyramid, darker lower half
    pk.bp.chunk(B, p3(0, -90, 184), p3(0, -120, 170), V((0, 0, 1)), 0.17, 0.12, 0.03, 0.02, M["beak"], 0.3)
    pk.bp.chunk(B, p3(0, -90, 176), p3(0, -112, 168), V((0, 0, 1)), 0.13, 0.06, 0.015, 0.015, M["beak_d"], 0.3)
    for s in (1, -1):
        y0 = pk.yfront(HT, s * EX_, EZ, 0.62); n = (s * 0.28, -1, 0.05)
        E = pk.eye(q, (s * EX_, y0 - 0.3, EZ), n, 11, 12, ("blue", "white", "white", "shine"), shine=False, iris=False)
        nn, u, sd = pk.frame(n); C = p3(s * EX_, y0 - 0.3, EZ)
        pk.bp.loft(q, [pk.oct_pts(C + nn * 0.012 - u * 0.01, sd, u, 0.082, 0.09, 0.35), pk.oct_pts(C + nn * 0.026 - u * 0.01, sd, u, 0.078, 0.086, 0.35)], lambda j: M["eye" if j % 4 else "iris"])   # big blue iris
        pk.bp.loft(q, [pk.oct_pts(C + nn * 0.02, sd, u, 0.04, 0.05, 0.35), pk.oct_pts(C + nn * 0.03, sd, u, 0.036, 0.046, 0.35)], M["pup"])
        pk.bp.loft(q, [pk.oct_pts(C + nn * 0.034 + u * 0.03 - sd * 0.02, sd, u, 0.016, 0.018, 0.3), pk.oct_pts(C + nn * 0.042 + u * 0.03 - sd * 0.02, sd, u, 0.013, 0.015, 0.3)], M["shine"])
        pk.bp.hexa(q, [E(-6 * s, 11, 0.0), E(13 * s, 10.5, 0.0), E(19 * s, 16, 0.0), E(-6 * s, 13, 0.0)], [x + nn * 0.035 for x in [E(-6 * s, 11, 0.0), E(13 * s, 10.5, 0.0), E(19 * s, 16, 0.0), E(-6 * s, 13, 0.0)]], M["rim"])   # thick lash line, flicked out
    C_, _ = part("Crest", (0, -48, 228), "Head")                                # 4 blue crest blades fanning up
    for k, (x, a) in enumerate(((-15, -26), (-5, -9), (5, 9), (15, 26))):
        dv = V((math.sin(math.radians(a)), 0.25, math.cos(math.radians(a))))
        pk.bp.chunk(C_, p3(x * 0.6, -48, 222), p3(x * 0.7, -46, 222) + dv * 0.5, V((0, -1, 0)), 0.08, 0.09, 0.13, 0.07, M[("crest", "crest_l")[k % 2]], 0.4)
    R_, _ = part("Crown", (0, -58, 228), "Head")                                # rose crown: 5 roses + leaves
    for k, (a, r) in enumerate(((270, 17), (215, 15), (325, 15), (160, 13), (20, 13))):
        t = math.radians(a); rose(R_, (math.cos(t) * 26, -54 + math.sin(t) * 20, 226 + (4 if a == 270 else 0)), (math.cos(t) * 0.7, math.sin(t) * 0.9, 0.55), r, k * 0.9)
    pk.wreath(R_, (0, -54), 28, 22, 220, step=30, w=13, L=18, seed=5)

STEPS = [("body", _body), ("fan", _fan), ("collar", _collar), ("head", _head)]
pk.main("Rosenpfau", "rosenpfau", 0, COL, FUR, STEPS, HERE, light=1.5, side_az=90, gaps=False,
        glow={"gem": 0.35, "gem_l": 0.6},
        shots=[((0, -66, 200), 90, 4, 100),                 # A: HEAD SIDE
               ((0, 46, 260), 0, 4, 90),                    # B: TAIL FEATHER (top one)
               ((0, -58, 228), 0, 10, 90),                  # C: ROSE CROWN
               ((0, -50, 25), 0, 6, 80),                    # D: FOOT
               ((44, -20, 100), 90, 6, 100),                # E: WING
               ((0, 46, 150), 180, 4, 300)])                # F: fan from behind
