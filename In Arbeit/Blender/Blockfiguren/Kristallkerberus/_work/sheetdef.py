"""Concept sheet of the Kristallkerberus: view boxes, grounds and mask clean-up (shared by analyze + score)."""
import concept_tools as ct, numpy as np
H = r"C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/Blockfiguren/Kristallkerberus"
CONCEPT = H + "/Konzept/kristallkerberus_konzept.webp"
BOXES = {"front": (10, 10, 386, 455), "side": (387, 10, 890, 455), "back": (892, 10, 1205, 455), "threeq": (1208, 10, 1672, 455)}
GROUNDS = {"front": 436, "side": 436, "back": 436, "threeq": 436}
GAPS = {"front": [(0, 352)], "side": [(505, 300)], "back": [(0, 0)], "threeq": [(0, 355), (1480, 300)]}
def load(out_dir=H + "/_work"):
    s = ct.analyze_sheet(CONCEPT, out_dir, boxes=BOXES, grounds=GROUNDS)
    for v, regions in GAPS.items():                  # daylight between the legs: only below the white fur (fur = background colour)
        x0, y0 = BOXES[v][:2]; c = s[v]["rgb"][..., :3]; hi, lo = c.max(-1), c.min(-1); light = (lo > 0.7) & (hi - lo < 0.08); keep = np.zeros_like(light)
        for ax, ay in regions: keep[max(0, ay - y0):, max(0, ax - x0):] = True
        s[v]["mask"] = s[v]["mask"] & ~(light & keep)
    for v in BOXES:                                  # floor shadow under the paws (grey-violet) is not figure
        c = s[v]["rgb"][..., :3]; hi, lo = c.max(-1), c.min(-1); m = s[v]["mask"]; sh = (lo > 0.45) & (hi - lo < 0.2); sh[:405] = False; s[v]["mask"] = m & ~sh
    return s
