"""Kristallhai - crystal deep-sea shark, built with the blocky-figure skills (/blockfigur bau) from Konzept/kristallhai_konzept.webp.

Headless: blender -b --factory-startup --python kristallhai_build.py -- <Renders> [sheet|still|clip|export|all|blend] [preset] [wild]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
from blocky_kit import Part
from mathutils import Vector, Matrix

NAME = "Kristallhai"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN (read from the concept sheet)
# category creature (menacing, kid-friendly); preset abyss; round pedestal r 1.15; the shark FLOATS above it (sheet: no pillar)
# palette (swatches): MAIN #141C4A armour · SECOND #2448C8 mouth inside / segment rings · ACCENT #3FA9FF crystal fins
#                     EXTRA white #E3ECFF teeth + jaw rims · EXTRA gold #FFC21A pedestal rim · GLOW #19E0FF eyes, body squares, mouth lines
# counts: 2 eyes, 10 upper + 10 lower teeth, head + 8 body segments, ONE big glow square per segment side (sheet),
#         5 dorsal blades + 3 crown crystals, 2 pectoral fins x 4 blades, 2 pelvic fins, 1 anal fin, tail 2 lobes x 3 blades
# proportions (side view, 1 px = 0.00615 BU): length 3.6 (head -1.85 .. tail fin 1.8), body centre 1.2 above the pedestal,
#         head 1.0 wide/high, segments taper 0.5 -> 0.2 radius, fins up to 2.3 above the pedestal
# fixed states: jaws OPEN, pectoral fins SPREAD, body straight. Model faces -Y; shark's LEFT = +X.
PLAN = {"category": "creature", "preset": "abyss",
        "palette": dict(main="#141C4A", second="#2448C8", accent="#3FA9FF", glow="#19E0FF")}
M, P, TOP = {}, {}, [0.0]
ZC = [0.0]   # body centre height

# ---------------------------------------------------------------- helpers
def blade(part, base, d, length, width, mat, n=(1, 0, 0), thick=0.05, taper=0.06):
    """Flat crystal blade: length along d, lying in the plane with normal n, tapering to a point."""
    u = Vector(d).normalized(); nv = Vector(n)
    v = nv.cross(u)
    if v.length < 1e-4: v = Vector((0, 0, 1)).cross(u)
    v.normalize(); nv = u.cross(v)
    rot = [math.degrees(x) for x in Matrix((v, nv, u)).transposed().to_euler('XYZ')]
    part.box((width, thick, length), Vector(base) + u * (length / 2), mat, rot, taper=taper)
    if mat is M.get("accent"):                                   # light facet on both faces (concept: two-tone crystals)
        for sgn in (1, -1):
            part.box((width * 0.42, thick * 0.35, length * 0.82), Vector(base) + u * (length * 0.41) + v * (width * 0.12)
                     + nv * (sgn * thick * 0.55), M["facet"], rot, taper=taper)

def seg(part, a, b, t, mat, w=None, taper=1.0):
    """Box from point a to point b (thickness t, width w)."""
    a, b = Vector(a), Vector(b); d = b - a
    rot = [math.degrees(x) for x in d.to_track_quat('Z', 'Y').to_euler()]
    part.box((w or t, t, d.length), (a + b) / 2, mat, rot, taper=taper)

def crystal(part, base, direction, r, h, tip=True):
    base, dv = Vector(base), Vector(direction).normalized()
    rot = [math.degrees(x) for x in dv.to_track_quat('Z', 'Y').to_euler()]
    part.spike(r, h * 0.8, base, M["accent"], rot, sides=4)
    if tip: part.spike(r * 0.38, h * 0.32, base + dv * (h * 0.66), M["glow"], rot, sides=4)

def segment(part, y0, length, r, z, glow=True):
    """Octagonal armour ring along +Y (flat top), second-colour joint ring, one glow square per side."""
    ap = r * math.cos(math.radians(22.5))
    part.prism(8, r, length * 0.92, (0, y0 + length * 0.04, z), M["main"], rot=(-90, 0, 0), phase=math.radians(22.5))
    part.prism(8, r * 1.05, length * 0.1, (0, y0, z), M["second"], rot=(-90, 0, 0), phase=math.radians(22.5))
    part.box((r * 0.85, length * 0.7, 0.07), (0, y0 + length * 0.52, z + ap + 0.02), M["main"])          # raised top plate
    if glow:
        for sx in (-1, 1):
            q = min(length * 0.6, r * 0.6)
            part.box((0.02, q, q), (sx * (ap + 0.008), y0 + length * 0.52, z + r * 0.08), M["glow"])        # big glow square
            d = q * 0.28
            part.box((0.02, d, d), (sx * (ap * 0.8 + 0.008), y0 + length * 0.52, z - r * 0.62), M["glow"])  # small glow dot

# ---------------------------------------------------------------- steps
def _materials():
    M.update(bk.palette(**PLAN["palette"], prefix=NAME))
    M["white"] = bk.stud_mat(f"{NAME}_White", bk.hex2lin("#E3ECFF"), studs=False, rough=0.35)
    M["accent"] = bk.stud_mat(f"{NAME}_Accent", bk.hex2lin("#3FA9FF"), studs=False, rough=0.25)      # crystals: no studs
    M["facet"] = bk.stud_mat(f"{NAME}_Facet", bk.hex2lin("#9EDCFF"), studs=False, rough=0.2)
    M["eyeglow"] = bk.glow_mat(f"{NAME}_EyeGlow", bk.hex2lin("#19E0FF"), 16.0)                        # eyes glow out of the shadow

def _pedestal():
    ped, top = bk.pedestal(NAME, PLAN["preset"], style="round", radius=1.15, seed=12)
    TOP[0] = top; ZC[0] = top + 1.2; z = top
    pr = Part(f"{NAME}_Props")
    for (x, y, s) in ((0.78, -0.62, 1.0), (0.92, -0.42, 0.7), (0.6, -0.8, 0.6)):      # ice cluster front-left (+X)
        crystal(pr, (x, y, z), (x * 0.3, y * 0.2, 1), 0.07 * s, 0.42 * s)
    for (x, y, s) in ((-0.8, 0.6, 0.8), (-0.62, 0.78, 0.55)):                          # cluster back-right (-X) + coral block
        crystal(pr, (x, y, z), (-0.3, 0.2, 1), 0.06 * s, 0.34 * s)
    pr.box((0.26, 0.22, 0.16), (-0.9, 0.38, z + 0.08), M["main"], (0, 0, 15))
    pr.box((0.18, 0.15, 0.1), (-0.85, -0.6, z + 0.05), M["main"], (0, 0, 25))           # rocks front-right (-X)
    pr.box((0.12, 0.1, 0.07), (-0.66, -0.8, z + 0.035), M["second"], (8, 0, -15))
    P["props"] = pr

def _body():
    zc = ZC[0]
    b = Part(f"{NAME}_Body", pivot=(0, -0.3, zc))
    radii = [0.62, 0.6, 0.56, 0.5]
    for i, r in enumerate(radii):                                                       # segments 1-4 (deeper body)
        segment(b, -0.92 + i * 0.27, 0.27, r, zc - 0.04 + i * 0.015)
    for i, (y, h) in enumerate(((-0.95, 1.12), (-0.62, 1.12), (-0.3, 1.0), (0.02, 0.84), (0.32, 0.64))):
        blade(b, (0, y, zc + 0.46), (0, 0.6, 1), h, 0.6 - i * 0.04, M["accent"], thick=0.07, taper=0.14)
        if i < 4:                                                                         # in-between crystals: dense crest
            blade(b, (0, y + 0.16, zc + 0.45), (0, 0.7, 1), h * 0.62, 0.36, M["accent"], thick=0.06, taper=0.12)         # 5 dorsal blades
        for sx in (-1, 1):                                                                   # side blades -> wide crest
            blade(b, (sx * 0.12, y + 0.05, zc + 0.42), (sx * 0.42, 0.6, 1), h * 0.5, 0.2, M["accent"], n=(1, 0, -sx * 0.4), thick=0.06)
    for sx in (-1, 1):                                                                   # pelvic fins
        blade(b, (sx * 0.22, 0.0, zc - 0.4), (sx * 0.35, 0.8, -1), 0.72, 0.3, M["accent"], n=(sx, 0, 0.3), thick=0.06)
        blade(b, (sx * 0.2, 0.12, zc - 0.38), (sx * 0.25, 1.1, -0.8), 0.5, 0.22, M["accent"], n=(sx, 0, 0.3), thick=0.05)
    P["body"] = b

MOUTH = {"yf": -1.92, "rx": 0.52, "rz_up": 0.38, "rz_low": 0.62, "depth": 0.62}

def jaw_arc(upper, n=11):
    """3-D rim of a jaw: front centre at the snout, running back to the mouth corners (hinge).
    From the front the two arcs form the oval mouth, from the side they form the open V wedge."""
    zc = ZC[0] - 0.02; m = MOUTH; pts = []
    for i in range(n + 1):
        t = math.pi * i / n                                   # 0 = shark's right corner ... pi = left corner
        sx = math.sin(t)
        z = zc + (m["rz_up"] if upper else -m["rz_low"]) * sx
        pts.append((Vector((-m["rx"] * math.cos(t), m["yf"] + m["depth"] * (1 - sx), z)), t))
    return pts

def jaw_rim(part, upper, mat):
    pts = jaw_arc(upper)
    for (a, _), (b, _) in zip(pts, pts[1:]):
        seg(part, a, b, 0.11, mat, w=0.13)

def jaw_teeth(part, upper, n=8, size=0.21):
    """Flat triangular teeth along the rim, flat side facing outward (front teeth face the front)."""
    pts = jaw_arc(upper, n * 2)
    for i in range(1, n * 2, 2):
        p, t = pts[i]
        k = 0.7 + 0.45 * math.sin(t)                          # front teeth biggest
        d = Vector((0.25 * math.cos(t), 0.15, -1 if upper else 1))
        nrm = Vector((-math.cos(t), -max(math.sin(t), 0.2), 0))
        blade(part, p, d, size * k, size * 0.62 * k, M["white"], n=nrm, thick=0.05, taper=0.04)

def _head():
    zc = ZC[0]; m = MOUTH
    h = Part(f"{NAME}_Head", pivot=(0, -0.92, zc), parent=P["body"])
    eyes_at = [(sx * 0.33, -1.95, zc + 0.5) for sx in (-1, 1)]
    bk.block_cloud(h, (0, -1.3, zc + 0.48), (0.62, 0.58, 0.36), M["main"], cell=0.13, tilt=6, seed=31,
                   avoid=[(e, 0.17) for e in eyes_at])                                    # skull with free eye sockets   # skull / upper jaw
    h.box((0.92, 0.55, 0.12), (0, -1.62, zc + 0.28), M["main"], (-14, 0, 0))               # snout plate over the upper rim
    h.box((0.78, 0.4, 0.62), (0, -1.3, zc - 0.02), M["second"])                           # throat (dark blue)
    for gx in (-0.2, 0, 0.2):
        h.box((0.04, 0.02, 0.44), (gx, -1.52, zc - 0.04), M["glow"])                       # glow lines in the throat
    jaw_rim(h, True, M["white"]); jaw_teeth(h, True)
    for sx in (-1, 1):
        bk.block_cloud(h, (sx * 0.55, -1.3, zc + 0.06), (0.16, 0.34, 0.34), M["main"], cell=0.12, tilt=6, seed=40 + sx)   # cheeks
        # creepy eyes ON the face (the skull block cloud reaches y = -1.95): deep dark socket, narrow slanted
        # glowing slit with a white-hot core, heavy brow hanging over the upper half -> hooded, menacing look
        ex, ez, ey = sx * 0.33, zc + 0.5, -1.95                                                       # inside the free socket
        h.box((0.34, 0.06, 0.2), (ex, ey + 0.1, ez), M["black"], (0, sx * 20, 0))                       # back of the socket
        h.box((0.26, 0.03, 0.05), (ex, ey + 0.02, ez - 0.01), M["eyeglow"], (0, sx * 20, 0))             # narrow glowing slit
        h.box((0.14, 0.02, 0.016), (ex - sx * 0.02, ey + 0.002, ez - 0.012), M["white"], (0, sx * 20, 0)) # white-hot core
        h.box((0.38, 0.16, 0.09), (ex + sx * 0.01, ey - 0.02, ez + 0.11), M["main"], (-14, sx * 26, 0))  # heavy brow over the socket
        for k in (-1, 1):                                                                                # small brow spikes
            crystal(h, (ex + sx * (0.08 + 0.08 * k), ey - 0.04, ez + 0.1), (sx * 0.4, -0.3, 1), 0.035, 0.16, tip=False)
        h.box((0.03, 0.24, 0.035), (sx * 0.7, -1.62, zc + 0.46), M["eyeglow"], (0, 0, sx * -14))      # thin eye slit on the side
    for x, ht in ((0, 0.72), (-0.17, 0.56), (0.17, 0.56), (-0.34, 0.4), (0.34, 0.4), (-0.5, 0.34), (0.5, 0.34), (-0.62, 0.26), (0.62, 0.26)):   # crown fan
        crystal(h, (x, -1.22, zc + 0.84 - abs(x) * 0.3), (x * 1.5, 0.45, 1), 0.08, ht)
    P["head"] = h

def _jaw():
    zc = ZC[0]
    j = Part(f"{NAME}_Jaw", pivot=(0, -1.3, zc - 0.05), parent=P["head"])
    jaw_rim(j, False, M["white"]); jaw_teeth(j, False)
    bk.block_cloud(j, (0, -1.58, zc - 0.5), (0.48, 0.36, 0.14), M["main"], cell=0.12, tilt=6, seed=44)    # lower jaw shell
    j.box((0.7, 0.4, 0.12), (0, -1.45, zc - 0.62), M["main"], (-14, 0, 0))                # chin plate
    P["jaw"] = j

def _fins():
    """Pectoral fins after the FIN close-up: a layered fan of jagged crystal blades under the front body,
    sweeping from down-outward to back-outward; a second, shorter layer in front makes the jagged edge;
    a root plate + small crystals hide the joint. Fan plane faces front-outward (broad in FRONT and SIDE)."""
    zc = ZC[0]
    for sx, side in ((1, "L"), (-1, "R")):
        root = Vector((sx * 0.46, -0.72, zc - 0.14))                                       # fin root at mid body height
        f = Part(f"{NAME}_Fin{side}", pivot=root, parent=P["body"])
        d0, d1 = Vector((sx * 0.8, 0.22, -0.42)), Vector((sx * 0.28, 0.5, -0.9))         # fan: out-down -> down-back
        n_front = d0.cross(d1).normalized() * sx                                          # faces the FRONT view
        n_side = Vector((sx, 0, 0.15)).normalized()                                       # faces the SIDE view
        for i, L in enumerate((0.95, 0.9, 0.84, 0.76, 0.68, 0.58)):                       # main layer: twisted 3-D fan
            f_ = i / 5; d = d0.lerp(d1, f_).normalized(); n = n_front.lerp(n_side, f_).normalized()
            blade(f, root + Vector((0, i * 0.045, -i * 0.02)), d, L, 0.38 - i * 0.015, M["accent"], n=tuple(n), thick=0.06)
        for i, L in enumerate((0.6, 0.5, 0.42)):                                          # shorter front layer (jagged edge)
            f_ = 0.1 + i * 0.35; d = d0.lerp(d1, f_).normalized(); n = n_front.lerp(n_side, f_).normalized()
            blade(f, root + Vector((sx * 0.04, -0.06 + i * 0.05, 0.03)) + n * 0.04, d, L, 0.28, M["accent"], n=tuple(n), thick=0.05)
        f.box((0.22, 0.3, 0.16), root + Vector((-sx * 0.04, 0.05, 0.05)), M["main"], (0, sx * -20, 0))   # root plate
        for k in range(2):                                                                # small root crystals
            crystal(f, root + Vector((sx * 0.06, 0.1 + k * 0.12, 0.08)), (sx * 0.6, 0.4, 0.5), 0.05, 0.22)
        P[f"fin{side}"] = f

def _tail():
    zc = ZC[0]
    t1 = Part(f"{NAME}_Tail1", pivot=(0, 0.16, zc + 0.06), parent=P["body"])
    for i, r in enumerate((0.44, 0.37)):                                                 # segments 5-6
        segment(t1, 0.16 + i * 0.26, 0.26, r, zc + 0.06 + i * 0.015)
    blade(t1, (0, 0.5, zc - 0.28), (0, 0.9, -1), 0.62, 0.3, M["accent"], thick=0.06)      # anal fin
    for k, (yy, hh) in enumerate(((0.3, 0.5), (0.56, 0.4))):                             # crest continues on the tail
        blade(t1, (0, yy, zc + 0.06 + 0.4 - k * 0.05), (0, 0.8, 1), hh, 0.3, M["accent"], thick=0.06, taper=0.12)
    blade(t1, (0, 0.62, zc - 0.26), (0, 1.3, -0.8), 0.42, 0.22, M["accent"], thick=0.05)
    t2 = Part(f"{NAME}_Tail2", pivot=(0, 0.68, zc + 0.09), parent=t1)
    for i, r in enumerate((0.28, 0.23)):                                                 # segments 7-8
        segment(t2, 0.68 + i * 0.24, 0.24, r, zc + 0.09 + i * 0.015)
    end = Vector((0, 1.16, zc + 0.12))
    t2.box((0.2, 0.16, 0.26), end, M["main"])                                            # tail stem block
    for d, L in (((0, 0.45, 1), 1.05), ((0, 0.85, 1), 0.92), ((0, 1.3, 1), 0.72)):        # upper lobe (bigger)
        blade(t2, end, d, L, 0.34, M["accent"], thick=0.07)
    for d, L in (((0, 0.5, -1), 0.95), ((0, 0.9, -1), 0.78), ((0, 1.4, -1), 0.58)):      # lower lobe
        blade(t2, end, d, L, 0.3, M["accent"], thick=0.07)
    P["tail1"], P["tail2"] = t1, t2

STEPS = [("materials", _materials), ("pedestal", _pedestal), ("body", _body), ("head", _head),
         ("jaw", _jaw), ("fins", _fins), ("tail", _tail)]

def build():
    bk.begin(NAME); M.clear(); P.clear()
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    for k in ["body", "head", "jaw", "finL", "finR", "tail1", "tail2", "props"]:
        if P[k].obj is None: P[k].finish()
    return P

def animate(wild=0.5, frames=120):
    c = bk.controller(NAME, wild)
    bk.animate(P["body"].obj, "bob", c, frames, amp=1.5)
    bk.animate(P["head"].obj, "look", c, frames, amp=0.3)
    bk.animate(P["jaw"].obj, "nod", c, frames, amp=1.2)
    bk.animate(P["finL"].obj, "flap", c, frames, amp=0.3, sign=1)
    bk.animate(P["finR"].obj, "flap", c, frames, amp=0.3, sign=-1)
    bk.animate(P["tail1"].obj, "sway", c, frames, amp=0.5)
    bk.animate(P["tail2"].obj, "sway", c, frames, amp=0.8, phase=-1.2)
    bk.pulse(M["glow"], c, frames)
    return c

# body parts for per-limb animation in Roblox (first object of each group = joint/pivot)
EXPORT_GROUPS = {
    "Body": [f"{NAME}_Body"], "Head": [f"{NAME}_Head"], "Jaw": [f"{NAME}_Jaw"],
    "FinL": [f"{NAME}_FinL"], "FinR": [f"{NAME}_FinR"], "Tail1": [f"{NAME}_Tail1"], "Tail2": [f"{NAME}_Tail2"],
}

def run(out_dir, mode="sheet", preset=None, wild=0.5):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True)
    build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=2.0, azimuth=32.0, aspect="portrait" if mode == "clip" else "square", res=1920 if mode == "clip" else 1080)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16)), size=400))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode in ("clip", "all"):
        animate(wild); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), 120, 30))
    if mode in ("export", "all"):
        print(bk.export_roblox(NAME, os.path.join(HERE, "roblox"), height_studs=14.0, with_pedestal=True, groups=EXPORT_GROUPS)[1])
    if mode in ("blend", "all"):
        import bpy; animate(wild); bk.prepare_viewport()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallhai.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.5)
