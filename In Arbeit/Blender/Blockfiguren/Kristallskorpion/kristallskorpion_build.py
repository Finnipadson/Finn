"""Kristallskorpion v2 - rebuilt MEASURED from Konzept/kristallskorpion_konzept.webp (/blockfigur bau, concept_tools).

Headless: blender -b --factory-startup --python kristallskorpion_build.py -- <Renders> [sheet|still|clip|export|all|blend] [preset] [wild]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import plates; importlib.reload(plates)
from blocky_kit import Part
from mathutils import Vector

NAME = "Kristallskorpion"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

# ---------------------------------------------------------------- PLAN (measured with concept_tools, H = 2.5 BU above floor)
# category creature (dangerous), preset void, round pedestal r 1.35 (concept: rim width = figure width)
# palette (swatches): MAIN #1E1530 stone blocks · SECOND #3A2466 plates/joints · ACCENT #9A3CF5 crystals (no studs)
#                     FACET #D58CFF light crystal faces · EXTRA #FFC21A pedestal rim · GLOW #FF4FF5 eyes, veins, stinger core
# measured silhouettes (fraction of H):
#   FRONT  width 0.97 H (+-1.21 BU); legs+claws fill full width up to 0.31-0.40 H (knees ~0.9 BU);
#          crown / back crystals +-0.5 BU up to 0.48 H (1.2 BU); tail column 0.22 H wide (0.55 BU) from 0.5 to 1.0 H
#   SIDE   length 1.04 H (2.6 BU, y -1.3..1.3); body mass to 0.35-0.44 H; claws reach y -1.3 at 0.1-0.23 H;
#          tail rises at the back (outer edge y 1.24, inner 0.72), arch top 0.94-0.98 H at y 0..0.9,
#          stinger hangs forward-down, tip at y -0.38, 0.65 H (1.62 BU)
#   BACK   width 0.95 H, tail column 0.2 H wide
# PARTS LIST: 2 scary eye wedges · crown 5 crystals (centre tallest) · 2 big + 2 small fangs · carapace with
#   5 stepped plates · 3 rows of back crystals (centre 4 big, sides 4+4) · rim crystals around the carapace ·
#   2 claw arms (3 blocks, joint bands, 2 crystals each) · 2 pincers (2 curved crystal blades, facet + glow vein) ·
#   8 legs x 3 segments (knee block + knee crystal, crystal foot) · tail 8 thick segments with joint rings, side
#   plates + bolts, crystals along the outer edge · venom bulb + big hooked two-tone stinger · pedestal props
# model faces -Y; its LEFT side is +X
PLAN = {"category": "creature", "preset": "void",
        "palette": dict(main="#1E1530", second="#3A2466", accent="#9A3CF5", glow="#FF4FF5")}
M, P, PL, TOP = {}, {}, {}, [0.0]          # materials, parts, plate, floor height

# ---------------------------------------------------------------- helpers
def cr(part, base, d, r, h, facet=True, tip=False):
    """Crystal: violet body, light facet, optional glowing tip (only where the concept glows)."""
    bk.crystal(part, base, d, r, h, M["accent"], tip_mat=M["glow"] if tip else None, facet=M["facet"] if facet else None)

def pincer_blade(part, root, dirs, length, t, curl_n):
    """Curved crystal pincer blade: chain of tapering crystal boxes, facet strip on top, glow vein, pointed tip."""
    p = Vector(root); n = len(dirs)
    for i, d in enumerate(dirs):
        d = Vector(d).normalized(); L = length / n; q = p + d * L; k = 1 - 0.2 * i
        if i < n - 1:
            bk.seg(part, p - d * 0.03, q + d * 0.03, t * k, M["accent"], w=t * 1.5 * k)
            up = Vector(curl_n).normalized()
            bk.seg(part, p + up * t * k * 0.5, q + up * t * k * 0.45, t * 0.2, M["facet"], w=t * 0.7 * k)
            bk.seg(part, p + up * t * k * 0.58, q + up * t * k * 0.52, t * 0.12, M["glow"], w=t * 0.18)
        else:
            rot = [math.degrees(x) for x in d.to_track_quat('Z', 'Y').to_euler()]
            part.spike(t * 0.8 * k, L * 1.5, p, M["accent"], rot, sides=4)
        p = q
    return p

def tail_segment(part, a, b, th, i):
    """Thick boxy tail segment with second-colour joint ring, raised side plates with bolts, crystal on the outer edge."""
    a, b = Vector(a), Vector(b); d = b - a
    bk.seg(part, a + d * 0.04, b - d * 0.04, th, M["main"], w=th * 0.84)                       # chunky cube, deep not wide
    bk.seg(part, a - d * 0.08, a + d * 0.08, th * 0.7, M["black"], w=th * 0.6)                  # recessed joint core
    bk.seg(part, a + d * 0.06, a + d * 0.16, th * 1.04, M["second"], w=th * 0.9)                # joint rim (second)
    mid = (a + b) / 2; nrm = Vector((0, d.z, -d.y)).normalized()
    if nrm.y < 0 and nrm.z < 0.3: nrm = -nrm                                                    # outer side of the arch
    bk.seg(part, a + d * 0.2 + nrm * th * 0.5, b - d * 0.14 + nrm * th * 0.5, 0.06, M["second"], w=th * 0.6)   # outer top plate
    for sx in (-1, 1):                                                                          # side plates + bolt
        bk.seg(part, mid - d * 0.28 + Vector((sx * th * 0.44, 0, 0)), mid + d * 0.28 + Vector((sx * th * 0.44, 0, 0)),
               th * 0.62, M["main"], w=0.05)
        part.box((0.03, 0.06, 0.06), mid + Vector((sx * th * 0.48, 0, 0)) + nrm * th * 0.12, M["second"])
    if i in (0, 1, 2, 3, 4, 5):                                                                 # crystals along the outer edge
        cr(part, mid + nrm * th * 0.42, nrm + Vector((0, 0.1, 0.25)), 0.075, 0.22 - i * 0.01)

# ---------------------------------------------------------------- steps
def _materials():
    M.update(bk.palette(**PLAN["palette"], prefix=NAME))
    M.update(bk.crystal_mats(NAME, "#9A3CF5", "#D58CFF", "#FF4FF5"))

def _floor():
    TOP[0] = plates.TOP_Z                 # the crystal-cave plate is built AFTER the figure (size = footprint)

def _body():
    z = TOP[0]
    b = Part(f"{NAME}_Body", pivot=(0, 0.1, z + 0.5))
    bk.block_cloud(b, (0, 0.05, z + 0.6), (0.6, 0.84, 0.4), M["main"], cell=0.12, tilt=8, seed=4,
                   alt_mat=M["second"], alt_ratio=0.15)
    for i, y in enumerate((-0.42, -0.16, 0.1, 0.36, 0.6)):                              # 5 stepped carapace plates
        w = 0.9 - i * 0.09; zz = z + 0.98 - i * 0.04
        b.box((w + 0.1, 0.24, 0.1), (0, y, zz), M["second"], (5, 0, 0))
        b.box((w * 0.9, 0.2, 0.06), (0, y + 0.02, zz + 0.06), M["main"], (5, 0, 0))
    for i, y in enumerate((-0.3, 0.0, 0.28, 0.54)):                                     # centre row: 4 big crystals
        cr(b, (0, y, z + 1.02 - i * 0.04), (0, 0.35, 1), 0.12, 0.5 - i * 0.04)
    for sx in (-1, 1):                                                                  # side rows: 4 + 4
        for i, y in enumerate((-0.35, -0.08, 0.2, 0.46)):
            cr(b, (sx * 0.32, y, z + 0.96 - i * 0.04), (sx * 0.45, 0.3, 1), 0.1, 0.42 - i * 0.03)
        for i, y in enumerate((-0.4, -0.05, 0.3, 0.62)):                                # rim crystals pointing outward
            cr(b, (sx * 0.56, y, z + 0.7), (sx * 1, 0.2, 0.55), 0.07, 0.3, facet=False)
    b.box((0.5, 0.3, 0.36), (0, 0.78, z + 0.7), M["main"], (-20, 0, 0))                # tail root block
    P["body"] = b

EYES = [(sx * 0.2, -1.13, 0.66) for sx in (1, -1)]                                      # z relative to the floor

def _head():
    z = TOP[0]
    h = Part(f"{NAME}_Head", pivot=(0, -0.65, z + 0.5), parent=P["body"])
    sockets = [((x, y, z + ez), 0.13) for x, y, ez in EYES]
    bk.block_cloud(h, (0, -0.86, z + 0.56), (0.44, 0.27, 0.28), M["main"], cell=0.1, tilt=8, seed=7, avoid=sockets)
    h.box((0.26, 0.06, 0.08), (0, -1.12, z + 0.4), M["black"])                           # dark mouth slot
    bk.crystal(h, (0, -1.06, z + 0.84), (0, -0.55, -1), 0.07, 0.3, M["accent"], facet=M["facet"])   # forehead crystal
    for (x, y, ez) in EYES:                                                              # scary eyes: glowing wedges
        sx = 1 if x > 0 else -1; e = Vector((x, y, z + ez))
        face = Vector((sx * 0.45, -1.0, 0)).normalized()
        h.box((0.2, 0.05, 0.12), e - face * 0.06, M["black"], (0, 0, sx * -24))          # dark socket back
        bk.blade(h, e + Vector((sx * 0.08, 0, 0.03)) + face * 0.01, (-sx, 0, -0.5), 0.2, 0.08, M["eyeglow"],
                 n=tuple(face), thick=0.035, taper=0.15)
    for sx in (-1, 1):                                                                   # fangs: 2 big outer, 2 small inner
        cr(h, (sx * 0.22, -1.08, z + 0.4), (-sx * 0.25, -0.45, -1), 0.06, 0.36)
        cr(h, (sx * 0.08, -1.12, z + 0.36), (-sx * 0.1, -0.3, -1), 0.04, 0.2, facet=False)
    for x, hgt, lean in ((0, 0.55, 0), (-0.15, 0.4, -0.3), (0.15, 0.4, 0.3), (-0.3, 0.3, -0.65), (0.3, 0.3, 0.65)):
        cr(h, (x, -0.92, z + 0.76), (lean, -0.3, 1), 0.085, hgt)                          # crown of 5 (centre tallest)
    P["head"] = h

def _claws():
    z = TOP[0]
    for sx, side in ((1, "L"), (-1, "R")):
        sh = Vector((sx * 0.52, -0.52, z + 0.56))
        c = Part(f"{NAME}_Claw{side}", pivot=sh, parent=P["body"])
        el = Vector((sx * 0.98, -0.88, z + 0.74)); wr = Vector((sx * 0.94, -1.1, z + 0.72))
        bk.seg(c, sh, el, 0.24, M["main"], w=0.26); bk.seg(c, el, wr, 0.22, M["main"], w=0.24)
        c.box((0.28, 0.1, 0.28), el, M["second"]); c.box((0.26, 0.08, 0.26), wr, M["second"])   # joint bands
        cr(c, el + Vector((0, 0, 0.12)), (sx * 0.3, 0.15, 1), 0.09, 0.42)                  # 3 crystals on the arm
        cr(c, el + Vector((sx * 0.12, 0.06, 0.06)), (sx * 0.9, 0.1, 0.7), 0.07, 0.3)
        cr(c, (el + wr) / 2 + Vector((sx * 0.08, 0, 0.1)), (sx * 0.5, 0, 1), 0.06, 0.24)
        hand = wr + Vector((0, -0.12, 0))
        bk.block_cloud(c, hand, (0.3, 0.3, 0.26), M["main"], cell=0.1, tilt=8, seed=10 + sx)
        c.box((0.36, 0.12, 0.3), hand + Vector((0, 0.12, 0)), M["second"])               # wrist band
        # OPEN pincer: big outer + smaller inner solid crystal, both hooking inward and down toward the floor
        po, pi_ = hand + Vector((sx * 0.1, -0.12, 0.04)), hand + Vector((-sx * 0.16, -0.12, -0.04))
        co = P[f"pinO{side}"] = Part(f"{NAME}_PinO{side}", pivot=po + Vector((0, 0.06, 0)), parent=c)
        ci = P[f"pinI{side}"] = Part(f"{NAME}_PinI{side}", pivot=pi_ + Vector((0, 0.06, 0)), parent=c)
        bk.crystal_chain(co, po,
                         [(-sx * 0.1, -1, 0.0), (-sx * 0.5, -0.9, -0.02), (-sx * 1.0, -0.35, -0.04)], 0.8, 0.16,
                         M["accent"], facet=M["facet"], vein=M["glow"], side=(sx * 0.4, -0.2, 1))
        bk.crystal_chain(ci, pi_,
                         [(-sx * 0.25, -1, -0.02), (sx * 0.15, -1, -0.04), (sx * 0.6, -0.6, -0.06)], 0.54, 0.115,
                         M["accent"], facet=M["facet"], vein=M["glow"], side=(-sx * 0.4, -0.2, 1))
        P[f"claw{side}"] = c

def _legs():
    z = TOP[0]
    for sx, side in ((1, "L"), (-1, "R")):
        for i, (y, fan) in enumerate(((-0.26, -0.3), (-0.02, -0.08), (0.24, 0.24), (0.48, 0.7))):
            hip = Vector((sx * 0.48, y, z + 0.46))
            g = Part(f"{NAME}_Leg{side}{i + 1}", pivot=hip, parent=P["body"])
            knee = Vector((sx * 0.95, y + fan * 0.4, z + 0.92)); ankle = Vector((sx * 1.18, y + fan * 0.75, z + 0.38))
            foot = Vector((sx * 1.2, y + fan * 0.85, z + 0.0))
            bk.seg(g, hip, knee, 0.24, M["main"], w=0.24); bk.seg(g, knee, ankle, 0.21, M["main"], w=0.21)
            cr(g, (hip + knee) / 2 + Vector((0, 0, 0.12)), (sx * 0.3, 0.1, 1), 0.06, 0.26)            # shard on the upper segment
            g.box((0.28, 0.28, 0.16), knee + Vector((0, 0, 0.04)), M["second"])         # knee block
            g.box((0.25, 0.25, 0.08), ankle, M["second"])                                 # ankle band
            cr(g, knee + Vector((sx * 0.02, 0, 0.12)), (sx * 0.25, 0.2, 1), 0.055, 0.24, facet=False)   # knee crystal
            cr(g, ankle, (foot - ankle), 0.1, (foot - ankle).length * 1.2)             # crystal foot
            P[f"leg{side}{i + 1}"] = g

TAIL_PTS = ((0.7, 0.7), (0.92, 1.05), (0.98, 1.5), (0.9, 1.92), (0.7, 2.24), (0.4, 2.44), (0.06, 2.45), (-0.16, 2.27))

def _tail():
    """One Part per segment (each pivots at its joint, parented to the previous one) so the tail can really strike."""
    z = TOP[0]
    pts = [Vector((0, y, z + h)) for y, h in TAIL_PTS]; parent = P["body"]
    for i in range(len(pts) - 1):
        t = P[f"tail{i + 1}"] = Part(f"{NAME}_Tail{i + 1}", pivot=pts[i], parent=parent); parent = t
        tail_segment(t, pts[i], pts[i + 1], 0.5 - i * 0.015, i)
    end = pts[-1]; tan = (pts[-1] - pts[-2]).normalized()
    t = P["sting"] = Part(f"{NAME}_Sting", pivot=end, parent=parent)
    bk.block_cloud(t, end + tan * 0.12 + Vector((0, 0, -0.02)), (0.2, 0.2, 0.2), M["second"], cell=0.1, tilt=6, seed=21)   # venom bulb
    M["sting"] = bk.stud_mat(f"{NAME}_Sting", bk.hex2lin("#9A3CF5"), studs=False, rough=0.25)        # own material: charges up
    bk._principled(M["sting"]).inputs['Emission Color'].default_value = (*bk.hex2lin("#FF4FF5")[:3], 1)
    bk._principled(M["sting"]).inputs['Emission Strength'].default_value = 0.0
    M["stingvein"] = bk.glow_mat(f"{NAME}_StingVein", bk.hex2lin("#FF4FF5"), 6.0)
    bk.crystal_chain(t, end + tan * 0.16 + Vector((0, 0, -0.1)), [(0, -0.6, -1), (0, -0.2, -1), (0, 0.3, -1)], 0.6, 0.2,
                     M["sting"], facet=M["facet"], vein=M["stingvein"], side=(0, -1, 0.2))

STEPS = [("materials", _materials), ("floor", _floor), ("body", _body), ("head", _head),
         ("claws", _claws), ("legs", _legs), ("tail", _tail)]

def build():
    bk.begin(NAME); M.clear(); P.clear()
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    order = (["body", "head", "clawL", "clawR", "pinOL", "pinIL", "pinOR", "pinIR"] + [f"leg{s}{i}" for s in "LR" for i in range(1, 5)]
             + [f"tail{i}" for i in range(1, 8)] + ["sting"])
    for k in order:
        if P[k].obj is None: P[k].finish()
    R = bk.footprint(NAME, TOP[0], pad=0.32)                       # feet stay clear of the crystal clusters
    PL.clear(); PL.update(plates.crystal_cave(NAME, R))
    return P

FRAMES, HIT = 150, 66            # 5 s loop at 30 fps; HIT = the moment the stinger snaps forward and the plate answers
# joint angles of the strike (deg, root -> stinger), solved numerically: tip in front of the face, tail clears crown and back
STRIKE = (20.0, 15.2, 7.8, -0.5, -7.3, -12.5, -15.0, -16.1)
WINDUP = (-5.0, -5.0, -4.0, -2.0, 3.0, 6.0, 8.0, 10.0)

def animate(wild=0.5, frames=FRAMES):
    """Idle (breathing, looking, swaying, snapping pincers) + once per loop: wind-up -> strike -> energy wave in the plate."""
    c, L, H, r = bk.controller(NAME, wild), frames, HIT, math.radians
    bk.animate(P["body"].obj, "breathe", c, L, amp=0.6)
    bk.animate(P["head"].obj, "look", c, L, amp=0.35)
    for i, (w, k) in enumerate(zip(WINDUP, STRIKE)):
        ob = P[f"tail{i + 1}"].obj if i < 7 else P["sting"].obj; d = i * 0.4                    # whip: the tip follows the root
        bk.drive_keys(ob, "rotation_euler", 0, 0.0, [(22 + d, 0), (H - 12 + d, r(w)), (H - 5 + d, r(w)), (H + 1 + d * 0.5, r(k)),
                                                     (H + 10, r(k * 0.95)), (H + 36, 0)], c, idle=(0.012, 2, -0.35 * i, L))
        if i < 7: bk._drv(ob, "rotation_euler", 2, f"0.018*(0.5+w)*sin(2*pi*frame/{L}-{0.4 * i:.2f})", c)
    for ax in range(3):                                                                           # tail stretches into the strike
        bk.drive_keys(P["tail1"].obj, "scale", ax, 1.0, [(H - 5, 0), (H + 1, 0.12), (H + 9, 0.1), (H + 26, 0)], c)
    for side, sx in (("L", 1), ("R", -1)):
        bk._drv(P[f"claw{side}"].obj, "rotation_euler", 2, f"{0.05 * sx:.3f}*(0.4+w)*sin(2*pi*frame/{L}{'+0.8' if sx > 0 else ''})", c)
        for k, sg in (("pinO", -1), ("pinI", 1)):                                               # snap twice, open wide in the strike
            bk.drive_keys(P[k + side].obj, "rotation_euler", 2, 0.0,
                          [(8, 0), (12, sg * sx * 0.16), (18, 0), (H - 8, -sg * sx * 0.12), (H + 2, sg * sx * 0.16), (H + 26, 0)], c)
    gl = lambda m: bk._principled(M[m]).inputs['Emission Strength']
    bk.drive_keys(gl("sting"), "default_value", None, 0.0, [(H - 34, 0), (H - 4, 1.2), (H + 2, 3.0), (H + 12, 1.5), (H + 40, 0)], c)
    bk.drive_keys(gl("stingvein"), "default_value", None, 5.0, [(H - 34, 0), (H - 4, 6), (H + 2, 14), (H + 40, 0)], c)
    bk.drive_keys(gl("eyeglow"), "default_value", None, 14.0, [(H - 20, 0), (H, 14), (H + 40, 0)], c, idle=(2.0, 2, 0, L))
    bk.pulse(M["glow"], c, L)
    return plates.animate_crystal_cave(PL, c, L, HIT)

# moving pieces for Roblox (first object of each group = its joint/pivot); legs ride with the body
def export_groups():
    g = {"Body": [f"{NAME}_Body"] + [f"{NAME}_Leg{s}{i}" for s in "LR" for i in range(1, 5)]}
    for n in ["Head", "ClawL", "ClawR", "PinOL", "PinIL", "PinOR", "PinIR"] + [f"Tail{i}" for i in range(1, 8)] + ["Sting"]:
        g[n] = [f"{NAME}_{n}"]
    g.update(plates.export_groups_crystal_cave(PL)); return g

def run(out_dir, mode="sheet", preset=None, wild=0.5):
    if preset: PLAN["preset"] = preset
    os.makedirs(out_dir, exist_ok=True)
    build(); bk.isolate(NAME)
    bk.setup_stage(NAME, PLAN["preset"], light=2.5, azimuth=32.0, aspect="square", res=1080)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet.png"), views=((0, 6), (90, 6), (180, 6), (32, 16), (0, 89)), size=400))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero.png")))
    if mode in ("export", "all"):                       # before animate(): the export must see the rest pose
        print(bk.export_roblox(NAME, os.path.join(HERE, "roblox"), height_studs=12.0, with_pedestal=True, groups=export_groups())[0])
    if mode not in ("clip", "blend", "all"): return
    animate(wild)
    if mode in ("clip", "all"):
        bk.setup_stage(NAME, PLAN["preset"], light=2.5, azimuth=32.0, aspect="portrait", res=1920, margin=0.66)
        print(bk.render_clip(os.path.join(out_dir, f"{NAME}_{PLAN['preset']}.mp4"), FRAMES, 30))
    if mode in ("blend", "all"):
        import bpy; bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, FRAMES; bpy.context.scene.frame_set(1)
        bk.prepare_viewport(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "kristallskorpion.blend")); print("BLEND saved")

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet", a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0.5)
