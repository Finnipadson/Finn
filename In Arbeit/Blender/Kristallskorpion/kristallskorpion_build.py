"""Kristallskorpion - built with the blocky-figure skills (/blockfigur bau) from Konzept/kristallskorpion_konzept.webp.

Headless: blender -b --factory-startup --python kristallskorpion_build.py -- <Renders> [sheet|still|clip|export|all|blend] [preset] [wild]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
from blocky_kit import Part
from mathutils import Vector

NAME = "Kristallskorpion"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN (read from the concept sheet)
# category creature (magical-dangerous), preset void, round pedestal r 1.45, dark flagstone floor, gold rim, magenta T-marks
# palette (swatches): MAIN #1E1530 stone blocks · SECOND #3A2466 plate tops/joints · ACCENT #9A3CF5 crystals
#                     EXTRA #FFC21A pedestal rim only · GLOW #FF4FF5 eyes, stinger, claw veins, crystal tips
# counts: 2 eyes, crown 5 crystals, 4 fangs, 2 claws x 2 blades, 8 legs (4/side) x 3 segments, 8 tail segments + stinger,
#         2 back rows x 3 crystals, 2 crystals per claw arm
# proportions (side view): total height ~2.4 BU above floor, carapace top ~0.55, body+head length ~1.25,
#         claws reach ~1.0 in front, tail arch top ~2.25 above floor, stinger above the head front
# model faces -Y; its LEFT side is +X
PLAN = {"category": "creature", "preset": "void",
        "palette": dict(main="#1E1530", second="#3A2466", accent="#9A3CF5", glow="#FF4FF5")}
M, P, TOP = {}, {}, [0.0]

# ---------------------------------------------------------------- helpers
def seg(part, a, b, t, mat, w=None, taper=1.0, roll=0.0):
    """Box from point a to point b (thickness t, width w)."""
    a, b = Vector(a), Vector(b); d = b - a
    e = d.to_track_quat('Z', 'Y').to_euler(); rot = [math.degrees(x) for x in e]
    part.box((w or t, t, d.length), (a + b) / 2, mat, rot, taper=taper)

def crystal(part, base, direction, r, h, tip=True):
    """Faceted crystal: violet body + separate glowing magenta tip (crystal colour rule)."""
    base, dv = Vector(base), Vector(direction).normalized()
    rot = [math.degrees(x) for x in dv.to_track_quat('Z', 'Y').to_euler()]
    part.spike(r, h * 0.8, base, M["accent"], rot, sides=4)
    if tip:
        part.spike(r * 0.38, h * 0.32, base + dv * (h * 0.66), M["glow"], rot, sides=4)

def blade(part, root, dirs, length, t, mat=None, vein=True):
    """Curved stepped blade: a chain of tapering segments following the list of directions."""
    p = Vector(root); n = len(dirs)
    for i, d in enumerate(dirs):
        d = Vector(d).normalized(); L = length / n; q = p + d * L
        if i < n - 1:
            seg(part, p, q, t * (1 - 0.22 * i), mat or M["accent"], w=t * 1.4 * (1 - 0.22 * i))
            if vein: seg(part, p + Vector((0, 0, t * 0.5)), q + Vector((0, 0, t * 0.4)), t * 0.18, M["glow"], w=t * 0.25)
        else:
            rot = [math.degrees(x) for x in d.to_track_quat('Z', 'Y').to_euler()]
            part.spike(t * 0.75, L * 1.3, p, mat or M["accent"], rot, sides=4)
        p = q
    return p

# ---------------------------------------------------------------- steps
def _materials():
    M.update(bk.palette(**PLAN["palette"], prefix=NAME))

def _pedestal():
    ped, top = bk.pedestal(NAME, PLAN["preset"], style="round", radius=1.45, seed=5)
    TOP[0] = top
    pr = Part(f"{NAME}_Props", outline=True)
    z = top
    for (x, y, s) in ((0.95, -0.85, 1.0), (1.08, -0.6, 0.7), (0.8, -1.02, 0.6)):      # crystal cluster front-left (+X)
        crystal(pr, (x, y, z), (x * 0.3, y * 0.2, 1), 0.07 * s, 0.38 * s)
    for (x, y, s) in ((-0.95, 0.85, 0.7), (-1.05, 0.65, 0.5)):                        # small cluster rear-right (-X)
        crystal(pr, (x, y, z), (-0.3, 0.2, 1), 0.06 * s, 0.3 * s)
    pr.box((0.18, 0.15, 0.1), (-1.0, -0.8, z + 0.05), M["main"], (0, 0, 20))           # rocks front-right (-X)
    pr.box((0.12, 0.1, 0.07), (-0.82, -1.0, z + 0.035), M["second"], (8, 0, -15))
    P["props"] = pr

def _body():
    z = TOP[0]
    b = Part(f"{NAME}_Body", pivot=(0, 0.05, z + 0.38))
    bk.block_cloud(b, (0, 0.1, z + 0.42), (0.52, 0.62, 0.26), M["main"], cell=0.13, tilt=8, seed=4, alt_mat=M["second"], alt_ratio=0.15)
    for i, y in enumerate((-0.25, 0.0, 0.25, 0.5)):                                    # stepped abdomen plates (second colour)
        w = 0.78 - i * 0.08
        b.box((w + 0.12, 0.22, 0.08), (0, y, z + 0.69 - i * 0.02), M["second"], (4, 0, 0))
        b.box((w * 0.92 + 0.1, 0.2, 0.05), (0, y + 0.02, z + 0.73 - i * 0.02), M["main"], (4, 0, 0))
    for sx in (-1, 1):                                                                 # 2 back rows x 3 crystals
        for y in (-0.2, 0.1, 0.4):
            crystal(b, (sx * 0.24, y, z + 0.74), (sx * 0.35, 0.15, 1), 0.08, 0.4)
    P["body"] = b

def _head():
    z = TOP[0]
    h = Part(f"{NAME}_Head", pivot=(0, -0.45, z + 0.38), parent=P["body"])
    h.box((0.72, 0.36, 0.36), (0, -0.58, z + 0.42), M["main"])
    h.box((0.5, 0.1, 0.12), (0, -0.7, z + 0.45), M["second"])                          # face plate
    for sx in (-1, 1):
        h.box((0.13, 0.03, 0.06), (sx * 0.13, -0.765, z + 0.43), M["glow"], (0, sx * -18, 0))   # glowing angled eyes
        h.box((0.2, 0.09, 0.07), (sx * 0.13, -0.73, z + 0.51), M["main"], (0, sx * 22, 0))      # brows angled down to centre
    for x, s in ((-0.16, 0.8), (-0.06, 1.0), (0.06, 1.0), (0.16, 0.8)):                # 4 mandible fangs
        crystal(h, (x, -0.7, z + 0.28), (x * 0.4, -0.35, -1), 0.035, 0.18 * s, tip=False)
    for x, hgt, lean in ((0, 0.42, 0), (-0.13, 0.3, -0.35), (0.13, 0.3, 0.35), (-0.25, 0.22, -0.6), (0.25, 0.22, 0.6)):
        crystal(h, (x, -0.6, z + 0.58), (lean, -0.25, 1), 0.08, hgt * 1.2)                  # crown of 5 (centre tallest)
    P["head"] = h

def _claws():
    z = TOP[0]
    for sx, side in ((1, "L"), (-1, "R")):
        c = Part(f"{NAME}_Claw{side}", pivot=(sx * 0.38, -0.45, z + 0.36), parent=P["body"])
        sh = Vector((sx * 0.4, -0.45, z + 0.4)); el = Vector((sx * 0.8, -0.55, z + 0.55)); wr = Vector((sx * 0.78, -0.85, z + 0.4))
        seg(c, sh, el, 0.22, M["main"]); seg(c, el, wr, 0.21, M["main"])
        c.box((0.2, 0.06, 0.2), el, M["second"])                                       # joint band
        crystal(c, el + Vector((0, 0, 0.08)), (sx * 0.3, 0.1, 1), 0.05, 0.22)          # 2 crystals on the arm
        crystal(c, (el + wr) / 2 + Vector((sx * 0.05, 0, 0.08)), (sx * 0.4, 0, 1), 0.045, 0.18)
        hand = wr + Vector((0, -0.12, 0))
        bk.block_cloud(c, hand, (0.3, 0.32, 0.24), M["main"], cell=0.1, tilt=8, seed=10 + sx)
        # fixed outer blade + movable inner blade, curving inward (OPEN)
        blade(c, hand + Vector((sx * 0.12, -0.2, 0.03)), [(sx * 0.15, -1, 0.1), (0, -1, -0.15), (-sx * 0.5, -1, -0.35)], 0.78, 0.13)
        blade(c, hand + Vector((-sx * 0.12, -0.2, -0.03)), [(-sx * 0.35, -1, 0.0), (-sx * 0.1, -1, -0.2), (sx * 0.45, -1, -0.4)], 0.66, 0.115)
        P[f"claw{side}"] = c

def _legs():
    z = TOP[0]
    for sx, side in ((1, "L"), (-1, "R")):
        for i, (y, fan) in enumerate(((-0.25, -0.35), (0.0, -0.1), (0.25, 0.12), (0.5, 0.35))):
            g = Part(f"{NAME}_Leg{side}{i + 1}", pivot=(sx * 0.4, y, z + 0.35), parent=P["body"])
            hip = Vector((sx * 0.4, y, z + 0.35)); knee = Vector((sx * 0.8, y + fan * 0.4, z + 0.68))
            ankle = Vector((sx * 1.08, y + fan * 0.75, z + 0.28)); foot = Vector((sx * 1.15, y + fan * 0.85, z + 0.0))
            seg(g, hip, knee, 0.15, M["main"]); seg(g, knee, ankle, 0.13, M["main"])
            g.box((0.17, 0.17, 0.06), knee + Vector((0, 0, 0.05)), M["second"])
            crystal(g, ankle, (foot - ankle), 0.065, (foot - ankle).length * 1.25, tip=False)   # 3rd segment = crystal tip
            P[f"leg{side}{i + 1}"] = g

def _tail():
    z = TOP[0]
    # 9 points (y, z above floor) measured from the concept SIDE view: steep rise behind the body, curl forward over the head
    pts = [Vector((0, y, z + h)) for y, h in ((0.62, 0.52), (0.9, 0.86), (1.04, 1.26), (1.02, 1.68), (0.86, 2.04),
                                               (0.6, 2.28), (0.27, 2.4), (-0.06, 2.36), (-0.28, 2.18))]
    t = Part(f"{NAME}_Tail", pivot=pts[0], parent=P["body"])
    for i in range(8):
        a, b = pts[i], pts[i + 1]; th = 0.36 - i * 0.015; d = b - a
        seg(t, a - d * 0.08, b + d * 0.04, th, M["main"], w=th * 1.08)                 # segments overlap: no gaps
        seg(t, a - d * 0.02, a + d * 0.1, th * 1.1, M["second"], w=th * 1.16)           # joint ring (second colour)
        mid = (a + b) / 2; nrm = Vector((0, d.z, -d.y)).normalized()                    # outward normal of the arch
        if nrm.z < 0 and nrm.y < 0: nrm = -nrm
        if i in (1, 3, 5, 6):
            crystal(t, mid + nrm * th * 0.45, nrm + Vector((0, 0.15, 0.2)), 0.06, 0.26)
    end = pts[-1]; tan = (pts[-1] - pts[-2]).normalized()
    bk.block_cloud(t, end + tan * 0.08, (0.17, 0.18, 0.17), M["accent"], cell=0.1, tilt=6, seed=21)   # venom bulb
    # big hooked crystal stinger: forward first, then hooking down and back (like the TAIL TIP callout)
    tip = blade(t, end + Vector((0, -0.1, -0.05)), [Vector((0, -1, -0.35)), Vector((0, -0.8, -1)), Vector((0, -0.1, -1)), Vector((0, 0.5, -1))], 0.85, 0.19)
    t.spike(0.06, 0.16, tip, M["glow"], (160, 0, 0), sides=4)
    P["tail"] = t

STEPS = [("materials", _materials), ("pedestal", _pedestal), ("body", _body), ("head", _head),
         ("claws", _claws), ("legs", _legs), ("tail", _tail)]

def build():
    bk.begin(NAME); M.clear(); P.clear()
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    order = ["body", "head", "clawL", "clawR"] + [f"leg{s}{i}" for s in "LR" for i in range(1, 5)] + ["tail", "props"]
    for k in order:
        if P[k].obj is None: P[k].finish()
    return P

def animate(wild=0.5, frames=120):
    c = bk.controller(NAME, wild)
    bk.animate(P["body"].obj, "breathe", c, frames)
    bk.animate(P["head"].obj, "look", c, frames, amp=0.4)
    bk.animate(P["clawL"].obj, "sway", c, frames, amp=0.35, phase=0.0)
    bk.animate(P["clawR"].obj, "sway", c, frames, amp=0.35, phase=3.14)
    bk.animate(P["tail"].obj, "nod", c, frames, amp=0.6, phase=1.0)
    bk.pulse(M["glow"], c, frames)
    return c

# body parts for per-limb animation in Roblox (first object of each group = its joint/pivot); legs ride with the body
EXPORT_GROUPS = {
    "Body": [f"{NAME}_Body"] + [f"{NAME}_Leg{s}{i}" for s in "LR" for i in range(1, 5)],
    "Head": [f"{NAME}_Head"],
    "ClawL": [f"{NAME}_ClawL"],
    "ClawR": [f"{NAME}_ClawR"],
    "Tail": [f"{NAME}_Tail"],
}

def run(out_dir, mode="sheet", preset=None, wild=0.5):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True)
    build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=2.5, azimuth=32.0, aspect="portrait" if mode == "clip" else "square", res=1920 if mode == "clip" else 1080)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16)), size=400))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode in ("clip", "all"):
        animate(wild); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), 120, 30))
    if mode in ("export", "all"): print(bk.export_roblox(NAME, os.path.join(HERE, "roblox"), height_studs=12.0, with_pedestal=True, groups=EXPORT_GROUPS)[1])
    if mode in ("blend", "all"):
        import bpy; animate(wild); bk.prepare_viewport()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallskorpion.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.5)
