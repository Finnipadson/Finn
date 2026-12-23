"""Wer ragt in einen Bereich? blender -b --python pet_wer_ist_da.py -- <build.py> <out> x0 x1 y0 y1 z0 z1 (px): zaehlt Punkte je Teil und zeigt min/max."""
import sys, runpy, os
a = sys.argv[sys.argv.index("--") + 1:]; B = [float(x) for x in a[2:8]]; sys.argv = [a[0], "--", a[1], "score"]
try: runpy.run_path(a[0], run_name="__main__")
except SystemExit: pass
import bpy
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type != "MESH": continue
    P = [(o.matrix_world @ v.co) * 100 for v in o.data.vertices]; H = [p for p in P if all(B[2 * i] <= p[i] <= B[2 * i + 1] for i in range(3))]
    if H: print("DA", o.name, len(H), [f"{min(p[i] for p in H):.0f}..{max(p[i] for p in H):.0f}" for i in range(3)])
