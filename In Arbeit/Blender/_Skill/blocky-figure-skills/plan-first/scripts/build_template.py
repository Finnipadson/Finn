"""build_template.py - 'plan first' build script (one script, rerunnable, one function per part).

Copy this file to <Model>/<model>_build.py, rename NAME, edit PLAN + the step functions.
Run headless:   blender -b --factory-startup --python <model>_build.py -- <out_dir> [sheet|still|clip|export|all] [preset] [wild]
Run via MCP:    KIT_DIR=r"...\\stud-style\\scripts"; exec(open(r"...\\<model>_build.py", encoding="utf-8").read())
                (then call run(...) yourself)

The example below builds an ORIGINAL test figure: "Lantern Owl" (blocky owl guarding a lantern).
"""
import sys, os, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "stud-style", "scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
from blocky_kit import Part

NAME = "LanternOwl"

# ---------------------------------------------------------------- PLAN (parts list, written BEFORE code)
# category: creature | prop | building | boss       (drives size + effect budget, see decision-logic.md)
# palette 60/30/10: main #3F6FD8 blue, second #E9E2CF cream, accent #FFC21A gold, glow from preset
PLAN = {
    "category": "creature",
    "preset": "abyss",
    "palette": dict(main="#3F6FD8", second="#E9E2CF", accent="#FFC21A", glow="#38E6FF", extra="#24314F"),
    "height_bu": 2.6,
}
M = {}       # materials, filled in _materials
P = {}       # parts, filled by steps
TOP = [0.0]  # pedestal top z

def _materials():
    M.update(bk.palette(**PLAN["palette"], prefix=NAME))

PED = {"style": "round", "radius": 1.3}     # start radius; build() fits it to the finished figure (bk.fit_pedestal)

def _pedestal():
    ped, top = bk.pedestal(NAME, PLAN["preset"], **PED)
    P["pedestal"] = ped; TOP[0] = top

def _body():
    z = TOP[0]
    b = Part(f"{NAME}_Body", pivot=(0, 0, z + 0.2))
    bk.block_cloud(b, (0, 0, z + 0.75), (0.55, 0.45, 0.6), M["main"], cell=0.16, seed=2)
    b.box((0.62, 0.12, 0.7), (0, -0.4, z + 0.62), M["second"])              # cream belly plate
    for i, zz in enumerate((0.45, 0.62, 0.79)):                               # chevron feather marks
        b.box((0.36 - i * 0.06, 0.03, 0.05), (0, -0.475, z + zz), M["extra"], (0, 0, 0))
    b.box((0.7, 0.5, 0.08), (0, 0, z + 1.28), M["accent"])                    # gold collar band
    P["body"] = b

def _feet():
    z = TOP[0]; b = P["body"]
    for s in (-1, 1):
        for t in (-1, 0, 1):
            b.box((0.08, 0.2, 0.07), (s * 0.2 + t * 0.09, -0.25, z + 0.035), M["accent"], (0, 0, t * 15))

def _wings():
    z = TOP[0]
    for s, side in ((-1, "L"), (1, "R")):
        w = Part(f"{NAME}_Wing{side}", pivot=(s * 0.55, 0, z + 1.15), parent=P["body"])
        for k in range(5):                                                    # stepped, tilted feather blocks
            w.box((0.14, 0.4 - k * 0.04, 0.22), (s * (0.62 + k * 0.03), 0.02 * k, z + 1.05 - k * 0.17), M["main"] if k % 2 == 0 else M["extra"], (0, s * (8 + k * 3), 0))
        w.box((0.05, 0.3, 0.04), (s * 0.7, -0.05, z + 0.62), M["glow"])        # glowing wing tip line
        P[f"wing{side}"] = w

def _head():
    z = TOP[0] + 1.3
    h = Part(f"{NAME}_Head", pivot=(0, 0, z), parent=P["body"])
    h.box((0.9, 0.75, 0.66), (0, 0, z + 0.34), M["main"])
    h.box((0.8, 0.06, 0.5), (0, -0.39, z + 0.32), M["second"])                # face disc
    for s in (-1, 1):                                                          # ear tufts
        h.box((0.16, 0.16, 0.3), (s * 0.36, 0, z + 0.75), M["main"], (0, s * -20, 0), taper=0.5)
    bk.eyes(h, (0, -0.44, z + 0.38), spacing=0.4, size=0.26, mats=M, pupil=0.5, brow=M["extra"])
    h.spike(0.07, 0.16, (0, -0.47, z + 0.17), M["accent"], rot=(100, 0, 0))   # beak
    h.box((0.5, 0.3, 0.06), (0, 0, z + 0.7), M["accent"])                     # crown plate
    h.box((0.1, 0.03, 0.1), (0, -0.16, z + 0.74), M["glow"], (0, 45, 0))      # crown gem
    P["head"] = h

def _lantern():
    z = TOP[0]
    l = Part(f"{NAME}_Lantern", pivot=(0.85, -0.35, z + 0.65))
    l.box((0.28, 0.28, 0.05), (0.85, -0.35, z + 0.45), M["accent"])
    l.box((0.2, 0.2, 0.3), (0.85, -0.35, z + 0.63), M["glow"])
    l.box((0.28, 0.28, 0.05), (0.85, -0.35, z + 0.81), M["accent"])
    l.spike(0.12, 0.12, (0.85, -0.35, z + 0.835), M["accent"])
    P["lantern"] = l

def _fx():
    fx = Part(f"{NAME}_Halo", pivot=(0, 0, TOP[0] + 1.0), outline=False, bevel=False)
    bk.dash_ring(fx, (0, 0, TOP[0] + 1.0), 1.05, 40, [M["glow"], M["accent"]], size=(0.12, 0.035, 0.035), tilt=(12, 0, 0))
    bk.sparkles(fx, 14, 1.15, (TOP[0] + 0.4, TOP[0] + 2.4), [M["glow"]], size=0.045)
    P["fx"] = fx

STEPS = [
    ("materials", _materials),
    ("pedestal", _pedestal),
    ("body", _body),
    ("feet", _feet),
    ("wings", _wings),
    ("head", _head),
    ("lantern", _lantern),
    ("fx", _fx),
]

def build():
    bk.begin(NAME); M.clear(); P.clear()
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    order = ["body", "wingL", "wingR", "head", "lantern", "fx"]                 # parents before children
    for key in order:
        if key in P and P[key].obj is None: P[key].finish()
    R = bk.fit_pedestal(NAME, PLAN["preset"], **PED)     # plate fits the figure; build pedestal props AFTER this with R
    return P

def animate(wild=0.5, frames=120):
    c = bk.controller(NAME, wild)
    bk.animate(P["body"].obj, "breathe", c, frames)
    bk.animate(P["head"].obj, "look", c, frames)
    bk.animate(P["wingL"].obj, "flap", c, frames, sign=1)
    bk.animate(P["wingR"].obj, "flap", c, frames, sign=-1)
    bk.animate(P["lantern"].obj, "bob", c, frames, phase=1.0)
    bk.animate(P["fx"].obj, "spin", c, frames, turns=1)
    bk.pulse(M["glow"], c, frames)
    return c

def run(out_dir, mode="sheet", preset=None, wild=0.5):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True)
    build(); bk.isolate(NAME)
    aspect = "portrait" if mode == "clip" else "square"
    bk.setup_stage(NAME, PLAN["preset"], aspect=aspect, res=960 if mode == "clip" else 1080)
    if mode in ("sheet", "all"): print(bk.contact_sheet(NAME, os.path.join(out_dir, f"{NAME}_sheet.png")))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, f"{NAME}_hero.png")))
    if mode in ("clip", "all"):
        animate(wild); print(bk.render_clip(os.path.join(out_dir, f"{NAME}_loop.mp4"), frames=120, fps=30))
    if mode in ("export", "all"): print(bk.export_roblox(NAME, os.path.join(out_dir, "roblox"), height_studs=8.0)[1])
    if mode in ("blend", "all"):
        import bpy; animate(wild); bk.prepare_viewport()      # opens in Rendered view, through the camera
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, f"{NAME}.blend"))

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.5)
