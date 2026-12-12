"""Exact overlay in sheet pixels: model silhouette rendered orthographically with the SAME mapping as the build script (p3)."""
import bpy, os, numpy as np, math
from mathutils import Vector
import concept_tools as ct, sheetdef
LAST = []
def render(objs, d, ctr, w, h, scale_px=100):
    sc = bpy.context.scene; cd = bpy.data.cameras.new("OV"); cd.type = 'ORTHO'; cd.ortho_scale = max(w, h) / scale_px
    cam = bpy.data.objects.new("OV", cd); sc.collection.objects.link(cam); cam.location = ctr + d * 20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    hid = [o for o in sc.objects if o.type in ('MESH', 'CURVE') and o not in objs and not o.hide_render]
    for o in hid: o.hide_render = True
    old = (sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath)
    sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    tmp = os.path.join(bpy.app.tempdir or os.environ.get("TEMP", "."), "ov.png"); sc.render.filepath = tmp; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(write_still=True); img = bpy.data.images.load(tmp, check_existing=False); a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img)
    for o in hid: o.hide_render = False
    sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = old
    bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd); a = a.reshape(h, w, 4)[::-1]; LAST.append(a[..., :3] * a[..., 3:] + (1 - a[..., 3:])); return a[..., 3] > 0.5
def overlay(name, p3, out_png):
    sheet = sheetdef.load(); objs = [o for o in bpy.data.collections[f"BK_{name}"].all_objects if o.type == 'MESH' and "_Pedestal" not in o.name and "_Props" not in o.name]
    rows, txt = [], []
    for v, (x0, y0, x1, y1) in sheetdef.BOXES.items():
        if v == "threeq": continue
        w, h = x1 - x0, y1 - y0; cr = (y0 + y1) / 2
        if v == "front": c = p3((x0 + x1) / 2 - 190.5, 640, cr); d = Vector((0, -1, 0))
        elif v == "side": c = p3(0, (x0 + x1) / 2, cr); d = Vector((1, 0, 0))
        else: c = p3(1043 - (x0 + x1) / 2, 640, cr); d = Vector((0, 1, 0))
        mm = render(objs, d, c, w, h); cm = sheet[v]["mask"]
        H, W = min(cm.shape[0], mm.shape[0]), min(cm.shape[1], mm.shape[1]); cm, mm = cm[:H, :W], mm[:H, :W]
        iou = (cm & mm).sum() / max((cm | mm).sum(), 1); txt.append(f"OVERLAY {v} exact IoU {iou:.0%}")
        img = sheet[v]["rgb"][:H, :W, :3] * 0.35 + 0.65; img[cm & mm] = 0.55; img[cm & ~mm] = (0.95, 0.2, 0.2); img[~cm & mm] = (0.2, 0.4, 1.0)
        for gy in range(0, H, 50): img[gy, :] *= 0.85
        for gx in range(0, W, 50): img[:, gx] *= 0.85
        rows.append(np.pad(img, ((0, 455 - H), (0, 6), (0, 0)), constant_values=1))
    ct.save_rgb(out_png, np.concatenate(rows, axis=1)); print("\n".join(txt))
    ct.save_rgb(out_png.replace(".png", "_model.png"), np.concatenate([np.pad(np.clip(x, 0, 1)[:445], ((0, 445 - min(445, x.shape[0])), (0, 6), (0, 0)), constant_values=1) for x in LAST[-3:]], axis=1))
