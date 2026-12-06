f = "C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/BubbleSafari/Pets/_petkit.py"
s = open(f, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
# top view lit from above (otherwise every head looks like a hollow bowl)
rep('''    for v, d in (("front", V((0, -1, 0))), ("side", V((1, 0, 0))), ("back", V((0, 1, 0))), ("top", V((0, 0, 1)))):
        cam.location = c + d * 10; cam.rotation_euler = (0, 0, 0) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        bk.render_still(os.path.join(out_dir, f"{NAME}_{v}.png"))''',
'''    for v, d in (("front", V((0, -1, 0))), ("side", V((1, 0, 0))), ("back", V((0, 1, 0))), ("top", V((0, 0, 1)))):
        cam.location = c + d * 10; cam.rotation_euler = (0, 0, 0) if v == "top" else (-d).to_track_quat("-Z", "Y").to_euler()
        sun = None
        if v == "top":                                         # light from above, else heads look like hollow bowls
            ld = bpy.data.lights.new(f"{NAME}_TopSun", "SUN"); ld.energy = TOP_SUN; ld.angle = 0.6
            sun = bpy.data.objects.new(ld.name, ld); sc.collection.objects.link(sun); sun.rotation_euler = (0.25, -0.15, 0)
        bk.render_still(os.path.join(out_dir, f"{NAME}_{v}.png"))
        if sun: bpy.data.objects.remove(sun); bpy.data.lights.remove(ld)''')
rep('def ortho_views(out_dir):', 'TOP_SUN = 2.5\ndef ortho_views(out_dir):')
# detail close-ups matching DETAIL A / DETAIL B of the detail sheet
rep('def main(name, world, row, col, fur, steps, here, light=1.0, glow=None):',
'''def detail_views(out_dir, shots):
    """Close-ups for the DETAIL A / DETAIL B boxes: shots = [(target px (x, y, z), azimuth, elevation, size px), ...].
    azimuth 0 = from the front, 90 = its left side, 180 = from behind; elevation 90 = from above (front at the image bottom).
    Orthographic, size = visible width in px. -> detA.png, detB.png"""
    import bpy
    sc = bpy.context.scene; cam = sc.camera; old = (cam.data.type, cam.data.ortho_scale, cam.location.copy(), cam.rotation_euler.copy(), sc.render.resolution_x, sc.render.resolution_y)
    sc.render.resolution_x = sc.render.resolution_y = 480; cam.data.type = "ORTHO"
    for tag, sh in zip("AB", shots or ()):
        if sh is None: continue
        t, az, el, size = sh; T = p3(*t); a, e = math.radians(az), math.radians(el)
        d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.data.ortho_scale = size / 100; cam.location = T + d * 10
        cam.rotation_euler = V((0, 0, math.radians(az))) if el > 89 else (-d).to_track_quat("-Z", "Y").to_euler()
        bk.render_still(os.path.join(out_dir, f"det{tag}.png"))
    cam.data.type, cam.data.ortho_scale, cam.location, cam.rotation_euler, sc.render.resolution_x, sc.render.resolution_y = old

def main(name, world, row, col, fur, steps, here, light=1.0, glow=None, shots=None):''')
rep('''    glow = {colour key: emission strength} for crystals / ice / glowing eyes."""''',
'''    glow = {colour key: emission strength} for crystals / ice / glowing eyes.
    shots = 2 close-ups for DETAIL A / B of the detail sheet, see detail_views()."""''')
rep('if mode in ("still", "all"): print(bk.render_still(os.path.join(out, "hero.png"))); face_view(out)',
    'if mode in ("still", "all"): print(bk.render_still(os.path.join(out, "hero.png"))); face_view(out); detail_views(out, shots)')
open(f, "w", encoding="utf-8").write(s); print("ok")
