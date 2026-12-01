"""Hoehlendrache - crystal cave dragon, built with the blocky-figure skills (/blockfigur bau) from Konzept/hoehlendrache_konzept.webp.

Headless: blender -b --factory-startup --python hoehlendrache_build.py -- <Renders> [sheet|still|clip|export|all|blend] [preset] [wild]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
from blocky_kit import Part
from mathutils import Vector, Matrix

NAME = "Hoehlendrache"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN (read from the concept sheet)
# category creature (mythic, magical-dangerous); preset "crystalcave" = void + cyan glow; round pedestal r 1.75
# palette (swatches): MAIN #2B1E52 armour · SECOND #6B2FE0 wing membranes/joint rings/chest chevrons
#                     ACCENT #F034E6 crystals (cyan tips) · EXTRA #FFC21A pedestal rim only · GLOW #19C3F5 eyes, tips, wing bone lines
#                     white teeth/fangs (sheet shows them white)
# counts: 2 eyes, 4 legs x 3 crystal claws, 2 wings x 4 struts, neck 5 segments, tail 9 segments + blade,
#         crown of 5 crystals, centre spine row 12 crystals, 4 fangs
# proportions (side view, 1 px = 0.00865 BU): wing tips 3.2 above floor, head top 2.75, back 1.86, belly 0.87,
#         body length 1.9 (y -0.95..0.95), snout tip y -1.34, wingspan 3.6, tail lies on the floor curving to +X (dragon's LEFT)
# fixed states: mouth OPEN, wings SPREAD, 4 feet on the ground. Model faces -Y; dragon's LEFT = +X.
CYAN = bk.hex2lin("#19C3F5")
bk.PRESETS["crystalcave"] = dict(bk.PRESETS["void"], glow=CYAN, rim=(0.3, 0.7, 1.0))
PLAN = {"category": "creature", "preset": "crystalcave",
        "palette": dict(main="#2B1E52", second="#6B2FE0", accent="#F034E6", glow="#19C3F5")}
M, P, TOP = {}, {}, [0.0]

# ---------------------------------------------------------------- helpers
def seg(part, a, b, t, mat, w=None, taper=1.0):
    a, b = Vector(a), Vector(b); d = b - a
    rot = [math.degrees(x) for x in d.to_track_quat('Z', 'Y').to_euler()]
    part.box((w or t, t, d.length), (a + b) / 2, mat, rot, taper=taper)

def crystal(part, base, direction, r, h, tip=True, body=None):
    base, dv = Vector(base), Vector(direction).normalized()
    rot = [math.degrees(x) for x in dv.to_track_quat('Z', 'Y').to_euler()]
    part.spike(r, h * 0.8, base, body or M["accent"], rot, sides=4)
    if tip: part.spike(r * 0.38, h * 0.32, base + dv * (h * 0.66), M["glow"], rot, sides=4)

def panel(part, a, b, n, width, mat, thick=0.03):
    """Thin oriented slab from a to b (length), `width` across, normal n (wing membrane strips)."""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized(); u = (b - a)
    if u.length < 1e-4: return
    L = u.length; u.normalize(); v = n.cross(u).normalized(); n = u.cross(v)
    rot = [math.degrees(x) for x in Matrix((u, v, n)).transposed().to_euler('XYZ')]
    part.box((L, width, thick), (a + b) / 2, mat, rot)

def chain(pts, t0, t1):
    """Thickness per segment for a chain of len(pts)-1 segments, t0 -> t1."""
    n = len(pts) - 1
    return [t0 + (t1 - t0) * i / max(n - 1, 1) for i in range(n)]

# ---------------------------------------------------------------- steps
def _materials():
    M.update(bk.palette(**PLAN["palette"], prefix=NAME))
    M["cyancrystal"] = bk.glow_mat(f"{NAME}_CyanCrystal", CYAN, 2.5)

def _pedestal():
    ped, top = bk.pedestal(NAME, PLAN["preset"], style="round", radius=1.75, seed=8)
    TOP[0] = top; z = top
    pr = Part(f"{NAME}_Props")
    for (x, y, s) in ((1.25, -1.05, 1.0), (1.42, -0.8, 0.7), (1.05, -1.25, 0.65)):          # magenta cluster front-left (+X)
        crystal(pr, (x, y, z), (x * 0.25, y * 0.2, 1), 0.08 * s, 0.45 * s)
    for (x, y, s) in ((-1.25, 1.05, 0.9), (-1.42, 0.8, 0.6), (-1.05, 1.28, 0.55)):          # cyan cluster back-right (-X)
        crystal(pr, (x, y, z), (-0.25, 0.2, 1), 0.08 * s, 0.42 * s, tip=False, body=M["cyancrystal"])
    for (x, y, s) in ((-0.62, -0.95, 0.7), (0.65, -0.98, 0.55), (-0.25, -1.15, 0.5)):       # small cyan crystals at the front feet
        crystal(pr, (x, y, z), (x * 0.2, -0.2, 1), 0.06 * s, 0.32 * s, tip=False, body=M["cyancrystal"])
    pr.box((0.22, 0.18, 0.12), (-1.3, -0.75, z + 0.06), M["main"], (0, 0, 20))              # rocks front-right (-X)
    pr.box((0.15, 0.12, 0.08), (-1.1, -1.05, z + 0.04), M["second"], (8, 0, -15))
    P["props"] = pr

def _body():
    z = TOP[0]
    b = Part(f"{NAME}_Body", pivot=(0, 0.1, z + 1.2))
    bk.block_cloud(b, (0, 0.05, z + 1.36), (0.72, 0.98, 0.52), M["main"], cell=0.15, tilt=8, seed=3, alt_mat=M["second"], alt_ratio=0.08)
    bk.block_cloud(b, (0, -0.62, z + 1.45), (0.64, 0.44, 0.5), M["main"], cell=0.14, tilt=7, seed=5)       # raised chest
    for i, zz in enumerate((1.62, 1.44, 1.26, 1.08)):                                                    # chest chevrons (V plates)
        for sx in (-1, 1):
            b.box((0.34 - i * 0.04, 0.05, 0.05), (sx * 0.15, -1.0 + i * 0.025, z + zz), M["second"], (0, sx * 28, 0))   # flat, half inside
    for i in range(4):                                                                                    # spine crystals 1-4 (of 12)
        y = -0.45 + i * 0.4
        crystal(b, (0, y, z + 1.82 - i * 0.03), (0, 0.25, 1), 0.1 - i * 0.004, 0.46 - i * 0.03)
    for sx in (-1, 1):                                                                                    # shoulder clusters
        for dz, lean in ((0.0, 0.6), (0.12, 0.3)):
            crystal(b, (sx * 0.62, -0.45, z + 1.74 + dz), (sx * lean, 0.1, 1), 0.08, 0.38)
    P["body"] = b

def _legs():
    z = TOP[0]; b = P["body"]
    for sx in (-1, 1):
        # front legs: shoulder -> elbow -> wrist -> foot
        sh, el, wr = Vector((sx * 0.62, -0.6, z + 1.2)), Vector((sx * 0.7, -0.66, z + 0.62)), Vector((sx * 0.68, -0.7, z + 0.2))
        seg(b, sh, el, 0.44, M["main"]); seg(b, el, wr, 0.38, M["main"])
        b.box((0.42, 0.42, 0.09), el, M["second"])
        crystal(b, el + Vector((sx * 0.2, 0, 0.05)), (sx, 0.2, 0.6), 0.07, 0.34)                       # elbow crystal
        b.box((0.46, 0.5, 0.18), (sx * 0.68, -0.76, z + 0.09), M["main"])                              # foot
        for cx in (-0.11, 0, 0.11):                                                                       # 3 crystal claws
            crystal(b, (sx * 0.68 + cx * 1.25, -0.98, z + 0.06), (0, -1, -0.15), 0.06, 0.26)
        # hind legs: hip -> knee -> ankle -> foot
        hp, kn, an = Vector((sx * 0.62, 0.6, z + 1.15)), Vector((sx * 0.76, 0.42, z + 0.66)), Vector((sx * 0.72, 0.78, z + 0.3))
        bk.block_cloud(b, (sx * 0.68, 0.55, z + 0.95), (0.28, 0.38, 0.38), M["main"], cell=0.13, tilt=8, seed=7 + sx)   # thigh
        seg(b, kn, an, 0.34, M["main"]); seg(b, an, an + Vector((0, -0.12, -0.24)), 0.32, M["main"])
        b.box((0.38, 0.38, 0.09), kn, M["second"])
        crystal(b, kn + Vector((sx * 0.2, 0, 0.05)), (sx, 0.3, 0.6), 0.07, 0.34)
        b.box((0.44, 0.5, 0.16), (sx * 0.72, 0.6, z + 0.08), M["main"])
        for cx in (-0.1, 0, 0.1):
            crystal(b, (sx * 0.72 + cx * 1.25, 0.38, z + 0.06), (0, -1, -0.15), 0.055, 0.24)

def _neck_head():
    z = TOP[0]
    pts = [Vector((0, y, z + h)) for y, h in ((-0.58, 1.6), (-0.66, 1.8), (-0.72, 1.98), (-0.78, 2.14), (-0.84, 2.28), (-0.9, 2.38))]
    h = Part(f"{NAME}_Head", pivot=pts[0], parent=P["body"])
    for i, th in enumerate(chain(pts, 0.4, 0.3)):                                                       # 5 neck segments
        a, b = pts[i], pts[i + 1]; d = b - a
        seg(h, a - d * 0.1, b + d * 0.05, th, M["main"], w=th * 1.25)
        seg(h, a - d * 0.02, a + d * 0.12, th * 1.12, M["second"], w=th * 1.22)                       # joint ring
        crystal(h, (a + b) / 2 + Vector((0, 0.17, 0.05)), (0, 1, 0.8), 0.06, 0.28)                       # neck spine crystals
    hz, hy = z + 2.45, -0.98
    h.box((0.5, 0.5, 0.4), (0, hy, hz), M["main"])                                                       # skull
    h.box((0.36, 0.42, 0.2), (0, hy - 0.38, hz - 0.02), M["main"])                                      # upper snout
    h.box((0.3, 0.12, 0.06), (0, hy - 0.55, hz + 0.06), M["second"])                                    # nostril plate
    for sx in (-1, 1):
        h.box((0.06, 0.04, 0.04), (sx * 0.08, hy - 0.6, hz + 0.05), M["black"])                          # nostrils
        h.box((0.14, 0.04, 0.07), (sx * 0.16, hy - 0.26, hz + 0.1), M["glow"], (0, sx * -15, 0))         # glowing eyes
        h.box((0.2, 0.14, 0.08), (sx * 0.16, hy - 0.23, hz + 0.19), M["main"], (0, sx * 25, 0))          # brows angled down
    h.box((0.32, 0.46, 0.09), (0, hy - 0.3, hz - 0.3), M["main"], (-22, 0, 0))                          # lower jaw (OPEN)
    h.box((0.24, 0.32, 0.04), (0, hy - 0.25, hz - 0.2), M["accent"], (-12, 0, 0))                       # tongue / mouth inside
    for i in range(4):                                                                                    # square teeth rows
        x = -0.11 + i * 0.073
        h.box((0.04, 0.04, 0.05), (x, hy - 0.55, hz - 0.14), M["white"])
        h.box((0.04, 0.04, 0.05), (x, hy - 0.48, hz - 0.37), M["white"], (-22, 0, 0))
    for sx in (-1, 1):                                                                                    # 4 fangs
        h.spike(0.03, 0.14, (sx * 0.14, hy - 0.5, hz - 0.11), M["white"], (180, 0, 0))
        h.spike(0.03, 0.13, (sx * 0.12, hy - 0.42, hz - 0.36), M["white"], (-22, 0, 0))
    for x, ht, lean in ((0, 0.42, 0), (-0.13, 0.32, -0.35), (0.13, 0.32, 0.35), (-0.24, 0.24, -0.7), (0.24, 0.24, 0.7)):
        crystal(h, (x, hy + 0.08, hz + 0.18), (lean, 0.45, 1), 0.075, ht)                              # crown of 5
    P["head"] = h

def _wings():
    z = TOP[0]
    for sx, side in ((1, "L"), (-1, "R")):
        S = Vector((sx * 0.55, -0.25, z + 1.8))                                                         # shoulder joint
        W = Vector((sx * 1.0, 0.05, z + 2.95))                                                           # wrist
        tips = [Vector((sx * 1.85, 0.25, z + 3.1)), Vector((sx * 1.9, 0.35, z + 2.35)),
                Vector((sx * 1.75, 0.45, z + 1.75)), Vector((sx * 1.3, 0.5, z + 1.45))]
        H = Vector((sx * 0.6, 0.4, z + 1.6))                                                            # membrane root on the flank
        w = Part(f"{NAME}_Wing{side}", pivot=S, parent=P["body"])
        w.box((0.3, 0.3, 0.3), S, M["main"], (0, 0, 20))                                                 # shoulder joint block
        seg(w, S, W, 0.16, M["main"]); seg(w, S + (W - S) * 0.5, W, 0.05, M["glow"], w=0.03)            # arm bone + glow line
        w.box((0.18, 0.18, 0.18), W, M["second"])
        for T in tips:
            seg(w, W, T, 0.09, M["main"], taper=0.7)
            seg(w, W + (T - W) * 0.1, T, 0.03, M["glow"], w=0.02)
            crystal(w, T, (T - W), 0.06, 0.32)                                                           # crystal at each strut tip
        n = (tips[0] - W).cross(tips[2] - W) * sx                                                        # membrane normal (roughly backward)
        sectors = [(tips[0], tips[1]), (tips[1], tips[2]), (tips[2], tips[3])]
        steps = 6
        for A, B in sectors:
            for k in range(1, steps + 1):
                f0, f1 = (k - 1) / steps, k / steps; f = (f0 + f1) / 2
                a, b = W + (A - W) * f, W + (B - W) * f
                wid = ((A - W).length + (B - W).length) / 2 / steps * 1.15
                panel(w, a, b, n, wid, M["accent"] if k == steps else M["second"])                        # stepped strips, magenta edge
        for k in range(1, steps + 1):                                                                      # inner sector to the flank
            f = (k - 0.5) / steps
            a = W + (tips[3] - W) * f; b = S + (H - S) * f
            panel(w, a, b, n, ((tips[3] - W).length / steps) * 1.15, M["second"])
        P[f"wing{side}"] = w

def _tail():
    z = TOP[0]
    pts = [Vector((x, y, z + h)) for x, y, h in ((0, 0.9, 1.15), (0, 1.15, 0.92), (0.04, 1.4, 0.64), (0.12, 1.62, 0.42),
                                                 (0.25, 1.82, 0.28), (0.42, 1.98, 0.22), (0.62, 2.1, 0.21), (0.84, 2.18, 0.22),
                                                 (1.06, 2.22, 0.27), (1.26, 2.22, 0.36))]
    th = chain(pts, 0.36, 0.15)
    t1 = Part(f"{NAME}_Tail1", pivot=pts[0], parent=P["body"])
    t2 = Part(f"{NAME}_Tail2", pivot=pts[5], parent=t1)
    spine = [0.4, 0.36, 0.32, 0.29, 0.26, 0.23, 0.2, 0.18]                                               # spine crystals 5-12
    for i in range(9):
        part = t1 if i < 5 else t2
        a, b = pts[i], pts[i + 1]; d = b - a
        seg(part, a - d * 0.08, b + d * 0.04, th[i], M["main"], w=th[i] * 1.1)
        seg(part, a - d * 0.02, a + d * 0.1, th[i] * 1.12, M["second"], w=th[i] * 1.2)
        if i < 8:
            crystal(part, (a + b) / 2 + Vector((0, 0, th[i] * 0.45)), (0, 0.3, 1), 0.09 * th[i] / 0.36 + 0.02, spine[i])
    end = pts[-1]; tan = (pts[-1] - pts[-2]).normalized()
    crystal(t2, end, tan + Vector((0, 0, 0.35)), 0.12, 0.7)                                              # crystal spear blade
    crystal(t2, end + Vector((0, 0, 0.05)), tan + Vector((0, -0.4, 0.8)), 0.07, 0.35)
    crystal(t2, end + Vector((0, 0, 0.05)), tan + Vector((0, 0.4, 0.8)), 0.07, 0.35)
    P["tail1"], P["tail2"] = t1, t2

STEPS = [("materials", _materials), ("pedestal", _pedestal), ("body", _body), ("legs", _legs),
         ("neck+head", _neck_head), ("wings", _wings), ("tail", _tail)]

def build():
    bk.begin(NAME); M.clear(); P.clear()
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    for k in ["body", "head", "wingL", "wingR", "tail1", "tail2", "props"]:
        if P[k].obj is None: P[k].finish()
    return P

def animate(wild=0.5, frames=120):
    c = bk.controller(NAME, wild)
    bk.animate(P["body"].obj, "breathe", c, frames)
    bk.animate(P["head"].obj, "look", c, frames, amp=0.5)
    bk.animate(P["wingL"].obj, "flap", c, frames, amp=0.35, sign=1)
    bk.animate(P["wingR"].obj, "flap", c, frames, amp=0.35, sign=-1)
    bk.animate(P["tail1"].obj, "sway", c, frames, amp=0.3)
    bk.animate(P["tail2"].obj, "sway", c, frames, amp=0.5, phase=-1.2)
    bk.pulse(M["glow"], c, frames)
    return c

# body parts for per-limb animation in Roblox (first object of each group = joint/pivot)
EXPORT_GROUPS = {
    "Body": [f"{NAME}_Body"],
    "Head": [f"{NAME}_Head"],
    "WingL": [f"{NAME}_WingL"],
    "WingR": [f"{NAME}_WingR"],
    "Tail1": [f"{NAME}_Tail1"],
    "Tail2": [f"{NAME}_Tail2"],
}

def run(out_dir, mode="sheet", preset=None, wild=0.5):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True)
    build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=2.0, azimuth=32.0, aspect="portrait" if mode == "clip" else "square", res=1920 if mode == "clip" else 1080)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=400))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode in ("clip", "all"):
        animate(wild); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), 120, 30))
    if mode in ("export", "all"):
        print(bk.export_roblox(NAME, os.path.join(HERE, "roblox"), height_studs=18.0, with_pedestal=True, groups=EXPORT_GROUPS)[1])
    if mode in ("blend", "all"):
        import bpy; animate(wild); bk.prepare_viewport()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "hoehlendrache.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.5)
