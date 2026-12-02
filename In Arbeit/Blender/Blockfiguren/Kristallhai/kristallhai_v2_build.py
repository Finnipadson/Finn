"""Kristallhai v2 - built FROM the concept sheet: visual hull from the silhouettes + colours sampled from the concept
(concept_tools), then kit pedestal, measured with score_views. v1 (hand-placed blocks) stays in kristallhai_build.py.

Headless: blender -b --factory-startup --python kristallhai_v2_build.py -- <Renders> [sheet|still|score|blend|export|all]
"""
import sys, os, math, importlib
KIT_DIR = globals().get("KIT_DIR") or os.path.expanduser(r"~/.claude/skills/stud-style/scripts")
sys.path.insert(0, os.path.abspath(KIT_DIR))
import blocky_kit as bk; importlib.reload(bk)
import concept_tools as ct; importlib.reload(ct)
from blocky_kit import Part

NAME = "Kristallhai2"
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
CONCEPT = os.path.join(HERE, "Konzept", "kristallhai_konzept.webp")

PLAN = {"category": "creature", "preset": "abyss",
        "palette": {"main": "#141C4A", "second": "#2448C8", "accent": "#3FA9FF", "white": "#E3ECFF", "glow": "#19E0FF"},
        "height_bu": 2.3, "cell": 0.075}
M, P, S = {}, {}, {}

def _concept(out_dir):
    rgb = ct.load_rgb(CONCEPT); fg, _ = ct.fg_mask(rgb)
    views = dict(zip(ct.VIEW_ORDER, [b for b, _ in ct.find_views(rgb, fg)]))
    x0, y0, x1, y1 = views["back"]; views["back"] = (x0 + 65, y0, x1, y1)      # manual: cut off the SIDE view's tail fin (debug png)
    S.update(ct.analyze_sheet(CONCEPT, out_dir, boxes=views))

def _materials():
    pal = PLAN["palette"]
    M.update(bk.palette(pal["main"], pal["second"], pal["accent"], pal["glow"], prefix=NAME))
    M["white"] = bk.stud_mat(f"{NAME}_White", bk.hex2lin(pal["white"]), studs=False, rough=0.35)

def _pedestal():
    ped, top = bk.pedestal(NAME, PLAN["preset"], style="round", radius=1.15, seed=12)
    P["top"] = top

def _body():
    hull = ct.visual_hull(S, PLAN["height_bu"], PLAN["cell"])
    roles = ct.color_voxels(hull, S, PLAN["palette"])
    occ = hull["occ"]; c = hull["cell"]; o = hull["origin"]
    L = occ.shape[1] * c; y_min = o.y; z_mid = o.z + occ.shape[2] * c * 0.45 + P["top"]
    half_w = occ.shape[0] * c / 2
    zb = P["top"]
    joints = {"Body": (0, y_min + 0.4 * L, z_mid), "Head": (0, y_min + 0.3 * L, z_mid), "Jaw": (0, y_min + 0.26 * L, z_mid - 0.15),
              "FinL": (0.25, y_min + 0.35 * L, z_mid - 0.2), "FinR": (-0.25, y_min + 0.35 * L, z_mid - 0.2),
              "Tail1": (0, y_min + 0.62 * L, z_mid), "Tail2": (0, y_min + 0.78 * L, z_mid)}
    P["body"] = Part(f"{NAME}_Body", pivot=joints["Body"])
    P["head"] = Part(f"{NAME}_Head", pivot=joints["Head"], parent=P["body"])
    P["jaw"] = Part(f"{NAME}_Jaw", pivot=joints["Jaw"], parent=P["head"])
    P["finL"] = Part(f"{NAME}_FinL", pivot=joints["FinL"], parent=P["body"])
    P["finR"] = Part(f"{NAME}_FinR", pivot=joints["FinR"], parent=P["body"])
    P["tail1"] = Part(f"{NAME}_Tail1", pivot=joints["Tail1"], parent=P["body"])
    P["tail2"] = Part(f"{NAME}_Tail2", pivot=joints["Tail2"], parent=P["tail1"])
    def group(p):
        f = (p.y - y_min) / L
        if f < 0.3: return "jaw" if p.z < z_mid - 0.12 else "head"
        if abs(p.x) > 0.38 * half_w * 2 * 0.5 + 0.22 and p.z < z_mid and f < 0.6: return "finL" if p.x > 0 else "finR"
        if f > 0.78: return "tail2"
        if f > 0.62: return "tail1"
        return "body"
    mats = {"main": M["main"], "second": M["second"], "accent": M["accent"], "white": M["white"], "glow": M["glow"]}
    n = ct.hull_to_parts(hull, roles, mats, P, group, z_base=zb, tilt=3.0, jitter=0.06)
    print("VOXELS", n, occ.shape)

STEPS = [("materials", _materials), ("pedestal", _pedestal), ("body", _body)]

def build(out_dir):
    bk.begin(NAME); M.clear(); P.clear()
    if not S: _concept(out_dir)
    for label, fn in STEPS:
        fn(); print(f"[build] {label}")
    for k in ["body", "head", "jaw", "finL", "finR", "tail1", "tail2"]:
        P[k].finish()

def run(out_dir, mode="sheet"):
    os.makedirs(out_dir, exist_ok=True)
    build(out_dir); bk.isolate(NAME)
    if mode in ("score", "all"): ct.score_views(NAME, S, os.path.join(out_dir, "score.png"))
    bk.setup_stage(NAME, PLAN["preset"], light=2.0, azimuth=32.0, res=1080)
    if mode in ("sheet", "all"):
        print(bk.contact_sheet(NAME, os.path.join(out_dir, "sheet_v2.png"), views=((0, 6), (90, 6), (180, 6), (32, 16)), size=400))
    if mode in ("still", "all"): print(bk.render_still(os.path.join(out_dir, "hero_v2.png")))

if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    run(a[0], a[1] if len(a) > 1 else "sheet")
