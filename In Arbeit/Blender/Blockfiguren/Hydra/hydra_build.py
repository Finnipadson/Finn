"""Hydra - five-headed lava dragon (boss), built with the blocky-figure skills (/blockfigur bau) from
Konzept/hydra_konzept.webp (4 views, top view) and Konzept/hydra_details.webp (8 detail boxes).

Headless: blender -b --factory-startup --python hydra_build.py -- <ABSOLUTE Renders> [sheet|still|clip|blend|all]
"""
import sys, os, math, random, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import blocky_parts as bp; importlib.reload(bp)
import plates; importlib.reload(plates)
import effects; importlib.reload(effects)
from mathutils import Vector, Matrix

NAME = "Hydra"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN (measured: 1 px of the 1672 px sheet = 0.011 BU)
# category boss, preset lava, round lava plate. Model faces -Y, dragon's LEFT = +X.
# PARTS LIST: 5 heads (A centre 1.0, B/C upper, D/E lower 0.82): 2 eyes, 2 brows, 4 horns (2 big + 2 small), 3 cheek spikes
#   per side, upper teeth 4 front + 2 fangs + 3 per side, lower 4 front + 2 fangs + 3 per side, tongue, chin spike
# 5 necks (A 8 segments, others 6-7): sand front plate + plum back + red spike per segment
# collar: overlapping basalt plates in 2 rows, plum V plate in front with a lava V below, basalt V at the back
# chest: 5 courses of sand plates + lava crack tree; torso = courses of plum plates; spine = red spikes
# front legs: shingled upper arm, forearm, basalt cuff with 4 spikes, bone elbow spike, 4 toes + 4 claws
# hind legs: plated haunch, shin, 3 toes + 3 claws; tail 11 segments (sand belly, red spikes) + basalt arrow blade
# wings: 3-piece arm with knuckles, bone hook, 4 fingers, 4 membrane panels with stepped edge + lava veins
# resolved conflicts: see README / final message (small heads 4 horns like the views, plum V plate like the views)
bk.PRESETS["ember"] = dict(bk.PRESETS["lava"], bg_top=(0.025, 0.014, 0.02), bg_bottom=(0.27, 0.085, 0.035), bloom=0.35)   # warm dark: plum stands out
PLAN = {"category": "boss", "preset": "ember"}
COL = dict(main="#6E3A5C", sand="#C08C58", red="#A8241F", red2="#8E1C1B", dark="#5C5866", bone="#E8D8AA", glow="#FF6A1A", eye="#FFB31F")
M, P, PL, FIRE, TOP = {}, {}, {}, {}, [plates.TOP_Z]
V = Vector

def part(name, pivot=(0, 0, 0), parent=None, **k):
    """Part whose coordinates are measured from the plate floor (z = 0 = floor)."""
    return bp.FPart(f"{NAME}_{name}", pivot, parent, base=Matrix.Translation((0, 0, TOP[0])), **k)

def lava(name, col, strength):
    """Saturated glow: almost black base colour (lit bright base + emission = salmon pink), colour only from the emission."""
    m = bk.glow_mat(name, col, strength); bk._principled(m).inputs['Base Color'].default_value = (0.03, 0.004, 0.0, 1); return m

def _materials():
    h = bk.hex2lin; s = lambda k, c, studs=True, r=0.55: bk.stud_mat(f"{NAME}_{k}", h(c), studs=studs, rough=r, cell=bp.STUD, stud=0.4, contrast=0.55)
    M.update(main=s("Main", COL["main"]), sand=s("Sand", COL["sand"]), dark=s("Basalt", COL["dark"]),
             red=s("Red", COL["red"], False, 0.45), mem=s("Membrane", COL["red"], False, 0.7), mem2=s("Membrane2", COL["red2"], False, 0.7),
             bone=s("Bone", COL["bone"], False, 0.4), ink=s("Core", "#1C0F20", False, 0.9),
             glow=lava(f"{NAME}_Glow", (1.0, 0.19, 0.002), 1.25), hot=lava(f"{NAME}_Hot", (1.0, 0.31, 0.004), 1.3),
             eyerim=lava(f"{NAME}_EyeRim", (1.0, 0.12, 0.002), 1.0), eye=lava(f"{NAME}_Eye", (1.0, 0.36, 0.006), 1.35),
             tongue=lava(f"{NAME}_Tongue", (1.0, 0.13, 0.006), 0.75))

# ---------------------------------------------------------------- torso
PROF = ((1.42, 0.62), (1.27, 0.84), (1.1, 1.0), (0.92, 1.02), (0.74, 0.92), (0.58, 0.7), (0.47, 0.4))       # chest: (z, radius factor)
def chest(th, z, off=0.0):
    """Point on the chest surface: th = angle from the front (deg, + = dragon's left), z above the floor."""
    f = next((a[1] + (b[1] - a[1]) * (a[0] - z) / (a[0] - b[0]) for a, b in zip(PROF, PROF[1:]) if b[0] <= z <= a[0]), PROF[-1][1])
    t = math.radians(th); n = V((math.sin(t), -math.cos(t), 0))
    return V((0.56 * f * math.sin(t), -0.36 - 0.66 * f * math.cos(t), z)) + n * off

def _body():
    b = P["body"] = part("Body", (0, 0.1, 0.9))
    X, Z = V((1, 0, 0)), V((0, 0, 1))
    rings = [(V((0, y, z)), X, Z, rx, rz) for y, z, rx, rz in ((-0.62, 1.04, 0.5, 0.42), (-0.4, 1.03, 0.6, 0.5), (-0.12, 1.0, 0.63, 0.52), (0.16, 0.94, 0.6, 0.48),
                                                              (0.42, 0.87, 0.52, 0.42), (0.66, 0.79, 0.42, 0.34), (0.86, 0.71, 0.33, 0.28))]
    bp.barrel(b, rings, 12, lambda i, a: M["sand"] if a < -60 and a > -120 else M["main"], M["ink"], phase=15, flare=0.035, seed=4)
    # chest shield: 6 courses of sand plates, each course flares over the one below
    for i, ((z1, _), (z0, _)) in enumerate(zip(PROF, PROF[1:])):
        n = 7 if i % 2 else 8; A = 78.0
        for k in range(n):
            t0, t1 = -A + 2 * A * k / n + 1.0, -A + 2 * A * (k + 1) / n - 1.0
            q = lambda z, o: [chest(t0, z, o - 0.12), chest(t0, z, o), chest(t1, z, o), chest(t1, z, o - 0.12)]
            bp.hexa(b, q(z0 + 0.008, 0.028), q(z1 - 0.004, 0.0), M["sand"])
    b.box((0.5, 0.5, 0.5), (0, -0.4, 0.98), M["ink"])
    # lava crack tree on the chest
    def crack(pts, w, mat=None):
        for (t0, z0), (t1, z1) in zip(pts, pts[1:]):
            p, q = chest(t0, z0, 0.036), chest(t1, z1, 0.036); n = chest((t0 + t1) / 2, (z0 + z1) / 2, 1) - chest((t0 + t1) / 2, (z0 + z1) / 2)
            bp.bar(b, p, q, n, w, 0.02, mat or M["glow"])
    crack([(0, 1.02), (0, 0.9), (0, 0.8), (0, 0.7), (0, 0.6), (0, 0.5)], 0.05, M["hot"])
    for s in (-1, 1):
        crack([(0, 0.84), (s * 10, 0.91), (s * 13, 1.01), (s * 27, 1.09)], 0.028)                            # branches climb steeply (flat ones read as ribs)
        crack([(0, 0.64), (s * 16, 0.71), (s * 20, 0.85), (s * 30, 0.91), (s * 33, 1.03)], 0.03); crack([(s * 20, 0.85), (s * 15, 0.92)], 0.02)
        crack([(s * 30, 0.91), (s * 42, 0.94)], 0.02); crack([(s * 16, 0.71), (s * 30, 0.7)], 0.02)
    # spine spikes between collar and tail
    for y, z, r in ((0.5, 1.28, 0.12), (0.72, 1.12, 0.115)):
        b.spike(r, 0.27, (0, y, z - 0.04), M["red"], (-28, 0, 0))

def _collar():
    """Mantle of overlapping basalt plates, the plum V plate with the lava V, basalt V at the back."""
    c = P["body"]
    def plate(t, half, z1, z0, r1, r0, mat, point=0.0, lift=0.0, th=0.075):
        """One plate: angle t from the front, from (z1, radius r1) down to (z0, r0); point > 0 = lower edge runs to a point."""
        def pt(a, r, z, o):
            a = math.radians(a); n = V((math.sin(a), -math.cos(a), 0.9)).normalized()
            return V((0.8 * r * math.sin(a), -0.12 - 0.74 * r * math.cos(a), z)) + n * (o + lift)
        a, b = t - half, t + half
        bot = [pt(a + half * point, r0, z0, 0), pt(a + half * point, r0, z0, th), pt(b - half * point, r0, z0, th), pt(b - half * point, r0, z0, 0)]
        top = [pt(a, r1, z1, 0), pt(a, r1, z1, th), pt(b, r1, z1, th), pt(b, r1, z1, 0)]
        bp.hexa(c, bot, top, mat)
    for s in (-1, 1):
        for t, half, z0, r0 in ((37, 15, 1.22, 1.1), (64, 14, 1.2, 1.1), (90, 15, 1.2, 1.07), (120, 17, 1.22, 1.03), (150, 16, 1.24, 0.96)):      # lower row
            plate(s * t, half, 1.5, z0, 0.72, r0, M["dark"], 0.25)
        for t, half, z0, r0 in ((64, 14, 1.36, 0.95), (100, 18, 1.38, 0.88), (136, 18, 1.38, 0.86)):     # upper row
            plate(s * t, half, 1.6, z0, 0.6, r0, M["dark"], 0.15, 0.06)
        c.spike(0.07, 0.2, (s * 0.8, 0.02, 1.36), M["dark"], (0, s * 50, 0))                                                   # shoulder points
        # V plate: two plum beams meeting in a point in front of the chest; lava V below
        o, i = V((s * 0.31, -0.82, 1.53)), V((0, -1.04, 1.32)); d = V((0, 0, -0.21)); f = V((0, -0.1, 0.02))
        bp.hexa(c, [o + d, i + d, i + d + f, o + d + f], [o, i, i + f, o + f], M["main"])
        o2, i2 = V((s * 0.31, -0.87, 1.33)), V((0, -1.1, 1.11))
        bp.hexa(c, [o2 + V((0, 0, -0.05)), i2 + V((0, 0, -0.1)), i2 + V((0, -0.04, -0.1)), o2 + V((0, -0.04, -0.05))],
                [o2, i2, i2 + V((0, -0.04, 0)), o2 + V((0, -0.04, 0))], M["hot"])
        o3, i3 = o2 + V((0, 0, -0.05)), i2 + V((0, 0, -0.1))
        bp.hexa(c, [o3 + V((0, 0.03, -0.05)), i3 + V((0, 0.03, -0.1)), i3 + V((0, -0.03, -0.1)), o3 + V((0, -0.03, -0.05))],
                [o3 + V((0, 0.03, 0)), i3 + V((0, 0.03, 0)), i3 + V((0, -0.03, 0)), o3 + V((0, -0.03, 0))], M["main"])
        # two big basalt plates per side continue the V over the neck roots to the shoulder (detail box 5)
        for a, b, b2, a2 in (((0.28, -0.92, 1.56), (0.6, -0.86, 1.5), (0.53, -0.96, 1.21), (0.34, -0.98, 1.29)), ((0.55, -0.86, 1.52), (0.9, -0.48, 1.4), (0.88, -0.62, 1.1), (0.64, -0.92, 1.17))):
            k = 0.0 if a[0] < 0.5 else 0.035; q = lambda p, o: V((s * (p[0] + o * 0.3), p[1] - o, p[2] + o * 0.2))
            bp.hexa(c, [q(a2, k - 0.02), q(b2, k - 0.02), q(b2, k + 0.08), q(a2, k + 0.08)], [q(a, k - 0.02), q(b, k - 0.02), q(b, k + 0.05), q(a, k + 0.05)], M["dark"])
        for x, y, z in ((0.45, -0.94, 1.49), (0.75, -0.74, 1.43)): bk.blade(c, (s * x, y, z), (s * 0.5, -0.25, 0.75), 0.17, 0.2, M["dark"], n=(s * 0.4, -0.8, 0.4), thick=0.08, taper=0.1)   # raised points
        # back V
        o, i = V((s * 0.42, 0.42, 1.68)), V((0, 0.6, 1.5)); d = V((0, 0, -0.3)); f = V((0, 0.12, 0.02))
        bp.hexa(c, [o + d, i + d, i + d + f, o + d + f], [o, i, i + f, o + f], M["dark"])
    c.box((0.95, 0.8, 0.26), (0, -0.12, 1.4), M["ink"])
    bp.chunk(c, (0, 0.5, 1.4), (0, -0.2, 1.72), (0, 0, 1), 0.62, 0.3, 0.46, 0.26, M["main"])                  # saddle between the necks (seen from above)
    for y, z in ((0.34, 1.6), (0.1, 1.71)): c.spike(0.1, 0.24, (0, y, z - 0.02), M["red"], (-24, 0, 0))

# ---------------------------------------------------------------- necks + heads
HEADS = {  # base -> head end of the neck, head centre, yaw (deg, + = towards dragon's left), pitch, scale, segments, neck width
    "A": dict(path=((0, -0.38, 1.35), (0, -0.4, 1.75), (0, -0.42, 2.12), (0, -0.5, 2.44), (0, -0.68, 2.72), (0, -0.95, 2.88)), c=(0, -1.17, 2.92), yaw=0, pitch=3, s=1.0, n=8, w=0.5),
    "C": dict(path=((0.26, -0.22, 1.42), (0.38, 0.03, 1.8), (0.47, 0.2, 2.18), (0.55, 0.23, 2.5), (0.64, 0.12, 2.74), (0.78, -0.1, 2.82)), c=(0.92, -0.27, 2.8), yaw=42, pitch=4, s=0.82, n=7, w=0.39),
    "E": dict(path=((0.36, -0.42, 1.42), (0.5, -0.64, 1.7), (0.68, -0.86, 1.89), (0.88, -1.12, 1.95), (1.04, -1.34, 1.91)), c=(1.17, -1.5, 1.87), yaw=40, pitch=6, s=0.82, n=6, w=0.39)}
for a, b in (("B", "C"), ("D", "E")):
    h = HEADS[b]; HEADS[a] = dict(h, path=tuple((-x, y, z) for x, y, z in h["path"]), c=(-h["c"][0], *h["c"][1:]), yaw=-h["yaw"])

def belly_chain(p, pts, w0, w1, side, spike=1.0, start=0, parts=None, n_total=None):
    """Chain of block segments: plum back, overlapping sand belly plate, red spike (detail box 4).
    side = constant sideways axis; belly direction = side x tangent."""
    n = len(pts) - 1
    for i in range(n):
        q = parts[i] if parts else p
        a, b = pts[i], pts[i + 1]; t = (b - a).normalized(); L = (b - a).length; f = side.cross(t).normalized(); s = t.cross(f)
        w = w0 + (w1 - w0) * i / max(n - 1, 1); d = w * 0.95
        a2, b2 = a - t * L * 0.06, b + t * L * 0.1
        bp.chunk(q, a2 - f * d * 0.13, b2 - f * d * 0.13, f, w * 1.04, d * 0.78, w * 0.93, d * 0.72, M["main"])
        o = lambda x, y, z: a + s * x + f * y + t * z
        lo, hi = -0.1 * L, L * 1.02
        bp.hexa(q, [o(-w * 0.42, d * 0.12, lo), o(w * 0.42, d * 0.12, lo), o(w * 0.37, d * 0.61, lo), o(-w * 0.37, d * 0.61, lo)],
                [o(-w * 0.4, d * 0.12, hi), o(w * 0.4, d * 0.12, hi), o(w * 0.32, d * 0.43, hi), o(-w * 0.32, d * 0.43, hi)], M["sand"])
        if spike:
            r = min(L * 0.46, w * 0.29) * spike
            bp.spike_dir(q, (a + b) / 2 - f * d * 0.48, -f - t * 0.1, r, r * 2.1, M["red"])

def _head(k):
    H = HEADS[k]; yaw = Matrix.Rotation(math.radians(H["yaw"]), 4, 'Z')
    side = yaw @ V((1, 0, 0)); pts = bp.resample([V(p) for p in H["path"]], H["n"])
    # neck: 3 animatable pieces
    cut = [0, math.ceil(H["n"] / 3), math.ceil(2 * H["n"] / 3)]; necks = []; par = P["body"]
    for j, c0 in enumerate(cut):
        g = P[f"neck{k}{j + 1}"] = part(f"Neck{k}{j + 1}", pts[c0], par); necks.append(g); par = g
    belly_chain(None, pts, H["w"] * 1.1, H["w"] * 0.86, side, parts=[necks[sum(i >= c for c in cut) - 1] for i in range(H["n"])])
    frame = Matrix.Translation(H["c"]) @ yaw @ Matrix.Rotation(math.radians(H["pitch"]), 4, 'X') @ Matrix.Scale(H["s"], 4)
    for m, c, e in (("eyerim", (1.0, 0.12, 0.002), 1.0), ("eye", (1.0, 0.36, 0.006), 1.35), ("tongue", (1.0, 0.13, 0.006), 0.75)):
        M[m] = M[m + k] = lava(f"{NAME}_{m.capitalize()}{k}", c, e)                       # own glow per head: each one flashes in its own roar
    h = P[f"head{k}"] = part(f"Head{k}", pts[-1], par); h.frame = frame
    J = V((0, -0.0, -0.17)); j = P[f"jaw{k}"] = part(f"Jaw{k}", frame @ J, h)
    j.frame = frame @ Matrix.Translation(J) @ Matrix.Rotation(math.radians(35), 4, 'X')
    head_shape(h, j, k == "A")

def head_shape(h, j, big):
    """Dragon head in local coordinates: snout towards -Y, origin = skull centre (detail boxes 1-3)."""
    S, m, dk, bone = bp.slab, M["main"], M["ink"], M["bone"]
    S(h, (0.2, 0.40, -0.18, 0.13), (-0.02, 0.50, -0.14, 0.17), m)                    # back of the skull
    S(h, (-0.02, 0.50, -0.13, 0.165), (-0.12, 0.46, -0.11, 0.155), m)                # forehead
    S(h, (-0.12, 0.44, -0.12, 0.13), (-0.31, 0.25, -0.095, 0.055), m)                # face wedge: its slanted sides carry the eyes
    S(h, (-0.30, 0.27, -0.095, 0.06), (-0.5, 0.235, -0.095, 0.035), m)               # snout
    S(h, (-0.46, 0.3, -0.10, 0.085), (-0.6, 0.27, -0.09, 0.065), m)               # nose block
    S(h, (-0.20, 0.12, 0.08, 0.135), (-0.42, 0.10, 0.04, 0.075), m)                  # ridge plates on the snout
    S(h, (0.12, 0.2, 0.1, 0.20), (-0.1, 0.16, 0.1, 0.195), m)                        # crown plate
    S(h, (0.08, 0.38, -0.2, -0.09), (-0.5, 0.17, -0.11, -0.085), dk)                 # dark palate
    for s in (-1, 1):
        h.box((0.06, 0.03, 0.055), (s * 0.066, -0.597, -0.002), dk)                   # nostril front
        h.box((0.02, 0.05, 0.05), (s * 0.142, -0.53, 0.0), dk)                       # nostril side
        S(h, (0.02, 0.07, -0.17, -0.05), (-0.16, 0.06, -0.135, -0.055), m, x0=s * 0.235, x1=s * 0.205)    # cheek plate
        S(h, (-0.17, 0.055, -0.125, -0.06), (-0.47, 0.05, -0.125, -0.06), m, x0=s * 0.195, x1=s * 0.12)   # upper lip
        # eye: dark socket, orange rim, yellow wedge - lies on the slanted face side, reads from the front AND the side
        n = V((s * 0.82, -0.75, 0.22)).normalized(); e = V((s * 0.185, -0.215, 0.045)); u = V((s * 0.62, 0.7, 0.16)).normalized(); v = n.cross(u) * s
        v = v if v.z > 0 else -v
        for k, (mat, off) in enumerate(((dk, 0.004), (M["eyerim"], 0.014), (M["eye"], 0.024))):
            g = (1.45, 1.22, 0.86)[k]
            quad = [e + (u * a + v * b) * g + n * off for a, b in ((-0.085, -0.028), (0.07, -0.045), (0.085, 0.05), (-0.03, 0.028))]
            bp.hexa(h, [q - n * 0.03 for q in quad], quad, mat)
        # brow: one heavy wedge from the nose bridge up to the horn, hangs over the eye
        a, b = V((s * 0.03, -0.36, 0.055)), V((s * 0.245, -0.06, 0.16))
        bp.hexa(h, [a, V((s * 0.125, -0.335, 0.045)), V((s * 0.295, -0.12, 0.115)), V((s * 0.14, -0.02, 0.13))],
                [V((s * 0.035, -0.31, 0.125)), V((s * 0.11, -0.31, 0.115)), V((s * 0.27, -0.09, 0.225)), V((s * 0.12, -0.02, 0.235))], m)
        # 3 cheek spikes, swept back
        for z, l, dz in ((0.06, 0.33, 0.12), (-0.05, 0.35, -0.02), (-0.15, 0.3, -0.18)):
            bp.spike_dir(h, (s * 0.2, 0.0, z), (s * 0.84, 0.6, dz), 0.082, l, m)
        # horns
        if big:
            bp.horn(h, [(s * 0.17, 0.05, 0.12), (s * 0.29, 0.17, 0.19), (s * 0.375, 0.31, 0.28), (s * 0.39, 0.4, 0.4), (s * 0.32, 0.42, 0.52), (s * 0.2, 0.37, 0.61)], 0.105, bone)
            bp.horn(h, [(s * 0.085, 0.0, 0.17), (s * 0.095, 0.05, 0.29), (s * 0.1, 0.12, 0.42)], 0.05, bone)
        else:
            bp.horn(h, [(s * 0.16, 0.05, 0.13), (s * 0.21, 0.18, 0.24), (s * 0.25, 0.33, 0.33), (s * 0.25, 0.48, 0.43), (s * 0.2, 0.6, 0.56)], 0.08, bone)
            bp.horn(h, [(s * 0.09, -0.02, 0.17), (s * 0.12, 0.06, 0.27), (s * 0.14, 0.17, 0.4)], 0.05, bone)
        # upper teeth: long fang, second fang, 3 side teeth
        for y, x, l, r in ((-0.545, 0.115, 0.2, 0.05), (-0.455, 0.13, 0.14, 0.042), (-0.375, 0.147, 0.1, 0.036), (-0.3, 0.168, 0.1, 0.036), (-0.225, 0.19, 0.09, 0.034)):
            bp.spike_dir(h, (s * x, y, -0.09), (s * 0.06, -0.05, -1), r, l, bone)
        for x in (0.028,):
            bp.spike_dir(h, (s * x, -0.575, -0.085), (0, 0, -1), 0.034, 0.09, bone)
    bp.spike_dir(h, (0, 0.17, 0.12), (0, 0.8, 0.6), 0.075, 0.2, M["red"])
    # lower jaw (closed position = along -Y; the part frame opens it)
    S(j, (0.08, 0.36, -0.1, -0.01), (-0.2, 0.37, -0.085, -0.01), m); S(j, (-0.19, 0.36, -0.085, -0.01), (-0.46, 0.3, -0.075, -0.01), m)
    S(j, (-0.41, 0.33, -0.095, 0.03), (-0.52, 0.27, -0.075, 0.03), m)                                      # front lip
    S(j, (0.0, 0.26, -0.02, 0.0), (-0.42, 0.18, -0.02, 0.0), dk)
    for a, b in (((0.02, 0.15, 0.0, 0.05), (-0.15, 0.15, 0.02, 0.075)), ((-0.14, 0.15, 0.02, 0.07), (-0.29, 0.13, 0.015, 0.06)), ((-0.28, 0.12, 0.015, 0.055), (-0.39, 0.07, 0.03, 0.06))):
        S(j, a, b, M["tongue"])
    for s in (-1, 1):
        S(j, (0.06, 0.07, -0.06, 0.06), (-0.2, 0.055, -0.04, 0.03), m, x0=s * 0.165, x1=s * 0.155)          # side rails
        S(j, (-0.2, 0.05, -0.04, 0.03), (-0.43, 0.045, -0.04, 0.025), m, x0=s * 0.155, x1=s * 0.135)
        for y, x, l, r in ((-0.475, 0.115, 0.15, 0.046), (-0.39, 0.135, 0.1, 0.036), (-0.31, 0.143, 0.09, 0.034), (-0.23, 0.15, 0.08, 0.032)):
            bp.spike_dir(j, (s * x, y, 0.022), (s * 0.08, 0, 1), r, l, bone)
        for x in (0.034,):
            bp.spike_dir(j, (s * x, -0.49, 0.025), (0, -0.05, 1), 0.037, 0.1, bone)
    bp.spike_dir(j, (0, -0.47, -0.06), (0, 0.05, -1), 0.085, 0.24, M["dark"])

# ---------------------------------------------------------------- legs
def claw(p, b, d, l, r):
    """Curved bone claw: 3 pieces, first forward, then down to the floor."""
    b, d = V(b), V(d).normalized()
    bp.horn(p, [b, b + d * l * 0.42 + V((0, 0, 0.012)), b + d * l * 0.78 - V((0, 0, l * 0.09)), b + d * l * 1.0 - V((0, 0, l * 0.33))], r, M["bone"], sides=6)

def foot(p, c, yaw, n, w, l, claw_l):
    """Paw: instep block, n knuckled toes in a fan, one claw per toe (detail box 6)."""
    c = V(c); R = Matrix.Rotation(math.radians(yaw), 3, 'Z'); m = M["main"]
    f = lambda x, y, z: c + R @ V((x, y, z))
    bp.hexa(p, [f(-w * 0.36, l * 0.4, 0), f(w * 0.36, l * 0.4, 0), f(w * 0.46, -l * 0.25, 0), f(-w * 0.46, -l * 0.25, 0)],
            [f(-w * 0.28, l * 0.34, 0.3), f(w * 0.28, l * 0.34, 0.3), f(w * 0.36, -l * 0.15, 0.2), f(-w * 0.36, -l * 0.15, 0.2)], m)
    tw = w / n
    for i in range(n):
        k = i - (n - 1) / 2; a = math.radians(k * 13); d = V((math.sin(a), -math.cos(a), 0)); s = V((math.cos(a), math.sin(a), 0))
        o = V((k * tw * 1.0, -l * 0.12, 0)); e = o + d * l * 0.42
        def q(v, hw, z): return [f(*(v - s * hw)) + V((0, 0, z)), f(*(v + s * hw)) + V((0, 0, z))]
        A, B = q(o, tw * 0.46, 0), q(e, tw * 0.5, 0); A2, B2 = q(o, tw * 0.38, 0.235), q(e - d * 0.03, tw * 0.4, 0.155)
        bp.hexa(p, [A[0], A[1], B[1], B[0]], [A2[0], A2[1], B2[1], B2[0]], m)
        A, B = q(e - d * 0.1, tw * 0.5, 0.0), q(e + d * 0.045, tw * 0.45, 0.015); A2, B2 = q(e - d * 0.08, tw * 0.42, 0.2), q(e + d * 0.03, tw * 0.36, 0.15)
        bp.hexa(p, [A[0], A[1], B[1], B[0]], [A2[0], A2[1], B2[1], B2[0]], m)                                 # knuckle
        claw(p, f(*(e + d * 0.0)) + V((0, 0, 0.13)), R @ d, claw_l, tw * 0.5)

def _legs():
    Y = V((0, -1, 0))
    for sx, side in ((1, "L"), (-1, "R")):
        st = -0.3 if sx < 0 else 0.0                                                   # dragon's right front leg steps forward
        g = P[f"armF{side}"] = part(f"LegF{side}", (sx * 0.56, -0.3, 1.2), P["body"])
        pts = bp.resample([V((sx * 0.5, -0.26, 1.3)), V((sx * 0.68, -0.34 + st * 0.2, 1.0)), V((sx * 0.84, -0.46 + st * 0.6, 0.68)), V((sx * 0.94, -0.62 + st, 0.36)), V((sx * 0.97, -0.68 + st, 0.2))], 6)
        W = (0.6, 0.6, 0.54, 0.46, 0.43, 0.42)
        for i in range(6):                                                              # shingles: every piece hangs over the next
            t = (pts[i + 1] - pts[i]).normalized()
            bp.chunk(g, pts[i] - t * 0.03, pts[i + 1] + t * 0.05, Y, W[i] * 0.9, W[i] * 0.9, W[i] * 1.06, W[i] * 1.04, M["main"])
        cu, t = pts[4] + (pts[5] - pts[4]) * 0.3, (pts[5] - pts[4]).normalized()         # basalt cuff
        bp.chunk(g, cu - t * 0.1, cu, Y, 0.5, 0.5, 0.62, 0.6, M["dark"]); bp.chunk(g, cu, cu + t * 0.1, Y, 0.62, 0.6, 0.56, 0.54, M["dark"])
        for s in (-1, 1):
            for dz, l in ((-0.045, 0.16), (0.05, 0.15)): bp.spike_dir(g, cu + t * dz + V((s * 0.27, 0.02, 0)), (s, 0.25, 0.35), 0.075, l * 1.35, M["dark"])
            bp.spike_dir(g, cu + V((s * 0.13, 0.27, 0)), (s * 0.3, 1, 0.5), 0.075, 0.22, M["dark"])
        el = pts[3]; bp.spike_dir(g, el + V((sx * 0.14, 0.16, 0.02)), (sx * 0.55, 0.55, 1), 0.085, 0.34, M["bone"])   # bone elbow spike
        for q, l in ((pts[2], 0.17), (pts[4], 0.2)): bp.spike_dir(g, q + V((sx * 0.2, 0.1, 0.0)), (sx, 0.45, 0.6), 0.065, l, M["dark"])
        foot(g, (sx * 0.99, -0.8 + st, 0), sx * 8, 4, 0.8, 0.62, 0.35)
        # hind leg: plated haunch, shin, foot
        h = P[f"legH{side}"] = part(f"LegH{side}", (sx * 0.5, 0.4, 0.85), P["body"])
        c = V((sx * 0.62, 0.42, 0.7)); U, Z = V((1, 0, 0)), V((0, 1, 0))
        rings = [(c + V((sx * dx, dy, dz)), U, Z, r * 0.38, r * 0.48) for dz, r, dx, dy in ((-0.4, 0.66, 0.1, 0.1), (-0.22, 0.92, 0.05, 0.04), (-0.03, 1.02, 0.02, 0), (0.16, 0.95, 0, 0), (0.32, 0.74, -0.04, 0), (0.43, 0.45, -0.08, 0))]
        bp.barrel(h, rings, 10, lambda i, a: M["main"], M["ink"], phase=10, flare=0.035, seed=9, cap=M["main"])
        pts = [V((sx * 0.82, 0.62, 0.62)), V((sx * 0.92, 0.68, 0.4)), V((sx * 0.95, 0.58, 0.16))]
        for a, b, w in ((pts[0], pts[1], 0.42), (pts[1], pts[2], 0.36)):
            bp.chunk(h, a, b + (b - a) * 0.15, Y, w * 1.05, w * 1.05, w, w, M["main"])
        foot(h, (sx * 0.97, 0.42, 0), sx * 12, 3, 0.58, 0.54, 0.28)

# ---------------------------------------------------------------- tail
TAIL = ((0, 0.78, 0.74), (0, 1.1, 0.56), (-0.04, 1.4, 0.38), (-0.2, 1.64, 0.25), (-0.5, 1.8, 0.2), (-0.88, 1.8, 0.2), (-1.26, 1.66, 0.22), (-1.6, 1.38, 0.28), (-1.8, 1.02, 0.38), (-1.74, 0.72, 0.5), (-1.54, 0.58, 0.58))
def _tail():
    pts = bp.resample([V(p) for p in TAIL], 12); par = P["body"]; parts = []
    for k in range(4):
        g = P[f"tail{k + 1}"] = part(f"Tail{k + 1}", pts[k * 3], par); par = g; parts += [g] * 3
    n = 12
    for i in range(n):
        q = parts[i]; a, b = pts[i], pts[i + 1]; t = (b - a).normalized(); L = (b - a).length
        f = V((0, 0, -1)) - t * t.dot(V((0, 0, -1))); f.normalize(); s = t.cross(f); w = 0.5 - 0.36 * i / (n - 1); d = w * 0.86
        bp.chunk(q, a - t * L * 0.05, b + t * L * 0.1, f, w * 1.06, d * 1.0, w * 0.93, d * 0.9, M["main"])
        o = lambda x, y, z: a + s * x + f * y + t * z
        bp.hexa(q, [o(-w * 0.38, 0, -0.03 * L), o(w * 0.38, 0, -0.03 * L), o(w * 0.32, d * 0.56, -0.03 * L), o(-w * 0.32, d * 0.56, -0.03 * L)],
                [o(-w * 0.36, 0, L), o(w * 0.36, 0, L), o(w * 0.28, d * 0.5, L), o(-w * 0.28, d * 0.5, L)], M["sand"])
        r = 0.1 - 0.055 * i / (n - 1); bp.spike_dir(q, (a + b) / 2 - f * d * 0.42, -f + t * 0.3, r, r * 2.4, M["red"])
    e, g = pts[-1], parts[-1]; t = (pts[-1] - pts[-2]).normalized(); s = t.cross(V((0, 0, 1))).normalized(); u = s.cross(t); s, u = s * 0.8 + u * 0.6, u * 0.8 - s * 0.6   # arrow blade (detail box 8)
    bp.chunk(g, e - t * 0.03, e + t * 0.12, u, 0.16, 0.14, 0.13, 0.12, M["dark"])
    o = lambda x, y, z: e + t * (x + 0.08) + s * y + u * z
    for k in (-1, 1):
        for zz in (-1, 1):                                                              # 4 facets: ridge in the middle, thin outer edge
            pass
        bp.hexa(g, [o(0.06, 0, -0.055), o(-0.06, k * 0.2, -0.012), o(0.14, k * 0.13, -0.012), o(0.46, 0, -0.008)],
                [o(0.06, 0, 0.055), o(-0.06, k * 0.2, 0.012), o(0.14, k * 0.13, 0.012), o(0.46, 0, 0.008)], M["dark"])

# ---------------------------------------------------------------- wings
def _wings():
    for sx, side in ((1, "L"), (-1, "R")):
        m3 = lambda *p: V((sx * p[0], p[1], p[2]))
        S, E, E2, W = m3(0.4, 0.12, 1.48), m3(1.12, 0.6, 2.2), m3(1.4, 0.8, 2.48), m3(1.66, 0.95, 2.92)
        F = [[W, m3(2.1, 1.62, 2.78), m3(2.28, 1.95, 2.12), m3(2.36, 2.06, 1.2)], [W, m3(1.86, 1.36, 2.38), m3(1.95, 1.58, 1.75), m3(1.95, 1.6, 1.04)],
             [W, m3(1.5, 1.02, 2.2), m3(1.47, 1.1, 1.6), m3(1.4, 1.06, 1.03)], [W, m3(1.3, 0.82, 2.15), m3(1.14, 0.76, 1.65), m3(1.0, 0.66, 1.12)]]
        arm = [W, E2, E, m3(0.55, 0.3, 1.42)]
        a = P[f"wing{side}"] = part(f"Wing{side}", S, P["body"]); w = P[f"hand{side}"] = part(f"Hand{side}", W, a)
        n = (F[0][3] - W).cross(F[2][3] - W).normalized(); n = n if n.y < 0 else -n        # membrane normal, pointing to the front
        for p, q, t0, t1, c in ((S, E, 0.27, 0.22, 4), (E, E2, 0.21, 0.19, 1), (E2, W, 0.19, 0.17, 2)):       # arm in block segments
            ps = [p + (q - p) * i / c for i in range(c + 1)]
            for i in range(c):
                d = (q - p).normalized(); ta, tb = t0 + (t1 - t0) * i / c, t0 + (t1 - t0) * (i + 1) / c
                bp.chunk(a, ps[i], ps[i + 1] + d * 0.02, n, ta * 1.05, ta * 1.05, tb, tb, M["main"])
        bp.chunk(a, E - (E2 - E) * 0.12, E + (E2 - E) * 0.2, n, 0.27, 0.27, 0.26, 0.26, M["main"])            # knuckle rings
        bp.chunk(w, W + V((0, 0, -0.13)), W + V((0, 0, 0.12)), n, 0.28, 0.28, 0.31, 0.31, M["main"])
        bp.horn(w, [W + V((0, 0, 0.05)), W + m3(-0.05, -0.08, 0.2), W + m3(-0.14, -0.24, 0.28), W + m3(-0.28, -0.46, 0.22)], 0.125, M["bone"], sides=6)
        for k, f in enumerate(F):
            t = 0.115 if k == 0 else 0.095
            for i in range(3):
                p, q = f[i], f[i + 1]; d = (q - p).normalized(); r0, r1 = (1.15, 1.0, 0.82)[i], (1.0, 0.82, 0.35)[i]
                bp.chunk(w, p, q + d * 0.01, n, t * r0, t * r0, t * r1, t * r1, M["main"])
                if i: bp.chunk(w, p - d * 0.06, p + d * 0.06, n, t * 1.5, t * 1.5, t * 1.4, t * 1.4, M["main"])
        edges = [bp.polyline(f) for f in F] + [bp.polyline(arm)]
        mem = P[f"mem{side}"] = part(f"Membrane{side}", W, w, bevel=False)
        for k in range(4):
            panel(mem, edges[k], edges[k + 1], n, 5 if k < 3 else 6, 8, 3 + k + (0 if sx > 0 else 0), inner=(k == 3))

def panel(p, A, B, n, nu, nv, seed, inner=False):
    """Wing membrane panel between two finger curves: brick tiles, stepped lower edge (3 notches), lava vein on both faces."""
    rnd = random.Random(seed); X = lambda u, v: A(v) + (B(v) - A(v)) * u
    for i in range(nu):
        u0, u1 = i / nu, (i + 1) / nu; mid = abs((i + 0.5) / nu - 0.5) * 2
        end = 0.84 + 0.1 * mid ** 2 + (0.05 if i % 2 else -0.03) + rnd.uniform(-0.015, 0.015)
        v = 0.03; sh = 0.5 if i % 2 else 0.0; k = 0
        while v < end - 0.02:
            v1 = min(end, v + (1 - 0.03) / nv * (0.5 if (k == 0 and sh) else 1.0)); e = 0.0035
            q = [X(u0, v), X(u1, v), X(u1, v1), X(u0, v1)]; c = sum(q, V()) / 4; q = [x + (c - x) * 0.05 for x in q]
            o = rnd.uniform(-0.004, 0.004)
            bp.hexa(p, [x - n * (0.014 - o) for x in q], [x + n * (0.014 + o) for x in q], M["mem"] if rnd.random() < 0.7 else M["mem2"]); v = v1; k += 1
    fl = (lambda u: 1 - u) if seed % 2 else (lambda u: u); cutv = (1.0, 0.9, 1.0, 0.82)[seed % 4]
    tree = [((0.5, 0.2), (0.44, 0.36), (0.54, 0.5), (0.4, 0.66), (0.46, 0.76)), ((0.44, 0.36), (0.24, 0.46), (0.2, 0.56)), ((0.54, 0.5), (0.74, 0.58), (0.78, 0.7)), ((0.4, 0.66), (0.22, 0.72))]
    for br_i, br in enumerate(tree):
        if br_i == 3 and seed % 4 < 2: continue
        br = [(fl(u), v * cutv) for u, v in br]
        for (u0, v0), (u1, v1) in zip(br, br[1:]):
            for sg in (1, -1): bp.bar(p, X(u0, v0) + n * sg * 0.022, X(u1, v1) + n * sg * 0.022, n * sg, 0.017 if br_i == 0 else 0.012, 0.012, M["glow"])

STEPS = [("materials", _materials), ("body", _body), ("collar", _collar), ("head A", lambda: _head("A")), ("head B", lambda: _head("B")), ("head C", lambda: _head("C")),
         ("head D", lambda: _head("D")), ("head E", lambda: _head("E")), ("legs", _legs), ("tail", _tail), ("wings", _wings)]

def build():
    bk.begin(NAME); M.clear(); P.clear(); PL.clear()
    for label, fn in STEPS: fn(); print(f"[build] {label}")
    for q in P.values():                                      # dict order = parents first
        if q.obj is None: q.finish()
    R = bk.footprint(NAME, TOP[0], pad=0.18, overhang=0.7)
    PL.update(plates.lava_rift(NAME, R))
    _fire()
    return P

MOUTH, MOUTH_DIR = V((0, -0.12, -0.215)), V((0, -math.cos(math.radians(25)), -math.sin(math.radians(25))))   # head coordinates: throat, middle between the open jaws
def _fire():
    """One fire jet per head: starts in the throat, child of the head, so it always follows the mouth."""
    fm = effects.fire_mat(f"{NAME}_Fire")
    for i, k in enumerate(HEADS):
        h = P[f"head{k}"]; F = Matrix.Translation((0, 0, TOP[0])) @ h.frame; o = F @ MOUTH; d = (F @ (MOUTH + MOUTH_DIR)) - o; big = k == "A"
        FIRE[k] = effects.fire_breath(f"{NAME}_{k}", h, o, d, *((2.1, 0.4, 0.27, 0.125, 60) if big else (1.45, 0.27, 0.19, 0.1, 38)), seed=11 + i, mat=fm)

FRAMES, HIT = 180, 100           # 6 s loop; the four side heads roar one after the other, then A roars and the lava answers
ROAR = {"D": 18, "E": 34, "B": 50, "C": 66, "A": 96}
JAW_REST = -12.0                 # deg: mouths are a little less open between the roars

def turn(ob, axis, rest, keys, ctrl, idle=None):
    """Rotation around any axis (deg) - heads look in five directions, Euler angles would tilt them."""
    ob.rotation_mode = 'AXIS_ANGLE'; ob.rotation_axis_angle = (math.radians(rest), *axis)
    bk.drive_keys(ob, "rotation_axis_angle", 0, math.radians(rest), [(f, math.radians(v)) for f, v in keys], ctrl, idle=idle)

def animate(wild=0.5, frames=FRAMES):
    c, L = bk.controller(NAME, wild), frames; r = math.radians
    bk.animate(P["body"].obj, "breathe", c, L, amp=0.3)
    for i, (k, t) in enumerate(ROAR.items()):
        big = k == "A"; end = t + (58 if big else 40); hold = t + (32 if big else 24); g = 1.3 if big else 1.5; ph = 1.3 * i
        ax = Matrix.Rotation(r(HEADS[k]["yaw"]), 3, 'Z') @ V((1, 0, 0))                          # + = head goes down / jaw opens
        beat = lambda w, q, d=0: [(t - 17 + d, 0), (t - 6 + d, w * g), (t - 2 + d, w * g), (t + 4 + d, q * g), (hold, q * g * 0.85), (end, 0)]
        turn(P[f"neck{k}2"].obj, ax, 0, beat(-5, 6), c, (0.022, 1, ph, L))
        turn(P[f"neck{k}3"].obj, ax, 0, beat(-8, 9, 1), c, (0.03, 2, ph + 0.6, L))
        turn(P[f"head{k}"].obj, ax, 0, beat(9, {'A': -20, 'B': -24, 'C': -24}.get(k, -17), 1), c, (0.03, 2, ph + 2.2, L))
        turn(P[f"jaw{k}"].obj, ax, JAW_REST, [(t - 14, 0), (t - 4, -3), (t + 3, -JAW_REST + 13), (hold, -JAW_REST + 8), (end - 6, 0)], c, (0.03, 3, ph, L))
        bk._drv(P[f"neck{k}1"].obj, "rotation_euler", 2, f"{0.06 if big else 0.045}*(0.5+w)*sin(2*pi*frame/{L}+{ph:.2f})", c)
        fl = [(t - 14, 0), (t + 2, 0.9), (hold, 0.7), (end, 0)]
        for m, up in (("eyerim", 0.2), ("eye", 0.25), ("tongue", 0.3)): plates.glow_keys(M[m + k], fl, c, up, idle=(0.08, 2, ph, L))
        effects.animate_fire(FIRE[k], c, t + 1, *((14, 2, 0.2, 110) if big else (11, 2, 0.12, 40)))                # fire while the jaw is open
    for m in ("glow", "hot"): plates.glow_keys(M[m], [(HIT - 34, 0), (HIT - 2, 0.6), (HIT + 4, 1.1), (HIT + 24, 0.6), (HIT + 60, 0)], c, 0.28, idle=(0.15, 2, 0, L))
    for side, sx in (("L", 1), ("R", -1)):                                                       # wings: slow beat, thrown open with the big roar
        w = [(HIT - 24, 0), (HIT - 6, sx * 0.07), (HIT + 4, -sx * 0.16), (HIT + 26, -sx * 0.12), (HIT + 62, 0)]
        bk.drive_keys(P[f"wing{side}"].obj, "rotation_euler", 1, 0.0, w, c, idle=(-sx * 0.05, 2, 0, L))
        bk.drive_keys(P[f"hand{side}"].obj, "rotation_euler", 1, 0.0, [(f + 3, v * 0.7) for f, v in w], c, idle=(-sx * 0.05, 2, -0.9, L))
    for i in range(4): bk._drv(P[f"tail{i + 1}"].obj, "rotation_euler", 2, f"{0.022 + 0.012 * i:.3f}*(0.5+w)*sin(2*pi*frame/{L}-{0.6 * i:.1f})", c)
    feet = [(x * 1.0 + dx, y + dy) for x, y in ((1, -0.8), (-1, -1.1), (1, 0.42), (-1, 0.42)) for dx in (-0.3, 0, 0.3) for dy in (-0.45, -0.2, 0.15)]
    return plates.animate_lava_rift(PL, c, L, HIT, still=feet + [p[:2] for p in TAIL[2:9]])

def run(out_dir, mode="sheet", preset=None):
    import bpy
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True); build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=32.0, elevation=10.0, res=1080, margin=0.73)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=480, margin=0.62))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode not in ("clip", "blend", "all"): return
    animate()
    if mode in ("clip", "all"):
        bk.setup_stage(NAME, PLAN["preset"], light=LIGHT, azimuth=32.0, elevation=10.0, aspect="portrait", res=1920, margin=CLIP_MARGIN)
        sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1350                       # 4:5, the wings need width
        print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, FRAMES; bpy.context.scene.frame_set(1)
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hydra.blend")); print("BLEND saved")
LIGHT, CLIP_MARGIN = 2.3, 0.585

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]; run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None)
