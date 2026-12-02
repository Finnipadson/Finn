"""Block effects for stud-style figures. fire_breath = a jet of tilted cubes that leaves the MOUTH:
the blocks are children of the head, start inside the throat, stay thin between the teeth and only widen behind them.
Rest pose: every block has scale 0 (stills, scores and exports are not touched)."""
import math, random
import bpy
from mathutils import Vector
import blocky_kit as bk

def fire_mat(name):
    """One material for all flames: the colour comes from each object's `color` (driven: yellow -> orange -> red).
    Faces that look up are brighter than faces that look down, otherwise pure emission melts the cubes into one blob."""
    m = bk.glow_mat(name, (1.0, 0.3, 0.004), 1.0); nt = m.node_tree; b = bk._principled(m)
    if any(n.type == 'OBJECT_INFO' for n in nt.nodes): return m
    b.inputs['Base Color'].default_value = (0.02, 0.002, 0.0, 1); b.inputs['Roughness'].default_value = 1.0
    oi = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(oi.outputs['Color'], b.inputs['Emission Color'])
    g = nt.nodes.new('ShaderNodeNewGeometry'); d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = (0.35, -0.3, 0.88)
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = -1.0; r.inputs['To Min'].default_value = 0.62; r.inputs['To Max'].default_value = 1.15
    nt.links.new(g.outputs['True Normal'], d.inputs[0]); nt.links.new(d.outputs['Value'], r.inputs['Value']); nt.links.new(r.outputs['Result'], b.inputs['Emission Strength'])
    return m

def fire_breath(name, head, origin, direction, length=1.5, width=0.3, size=0.28, mouth=0.1, n=30, seed=1, mat=None):
    """head = finished Part, origin = point in the throat (world, rest pose), direction = middle between upper and lower jaw.
    width = radius of the jet at its end, size = biggest cube, mouth = cube size between the teeth."""
    rnd = random.Random(seed); mat = mat or fire_mat(f"{name}_Fire"); o, d = Vector(origin), Vector(direction).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d); out = dict(blocks=[], length=length, mouth=mouth / size)
    for i in range(n):
        core = i % 3 == 0; t, r = i * 2.39996 + rnd.uniform(-0.3, 0.3), width * (0.22 if core else rnd.uniform(0.55, 1.0)); k = size * (rnd.uniform(0.85, 1.05) if core else rnd.uniform(0.6, 0.95))
        p = bk.Part(f"{name}_Fire{i + 1:02d}", pivot=o, parent=head, outline=False, bevel=False)
        p.box((k, k, k), o, mat, [rnd.uniform(0, 90) for _ in range(3)]); ob = p.finish(); ob.scale = (0, 0, 0); ob.color = (1.0, 0.4, 0.0, 1)
        out["blocks"].append(dict(ob=ob, p=o - head.pivot, d=d * length * rnd.uniform(0.88, 1.08), off=s * math.cos(t) * r + u * math.sin(t) * r, core=core))
    ld = bpy.data.lights.new(f"{name}_FireLight", 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.36, 0.06); ld.shadow_soft_size = 0.3
    lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.parent = head.obj; lo.location = o + d * length * 0.45 - head.pivot; out["light"] = ld
    return out

def animate_fire(fire, ctrl, start, life=12, repeat=2, rise=0.16, energy=45):
    """Burst: blocks leave the throat one after the other from `start` on; each flies `repeat` times for `life` frames.
    Last flame is gone at start + life * (repeat + 1) (returned) - keep the jaw open until start + life * repeat."""
    n = len(fire["blocks"]); end = start + life * (repeat + 1); q = fire["mouth"]
    for i, b in enumerate(fire["blocks"]):
        a = start + life * i / n; ob = b["ob"]
        U = f"(fmod(max(frame-{a:.2f},0),{life})/{life}*(frame<{a + life * repeat:.2f}))"                     # 0..1 = way of the block, 0 = waiting
        for ax in range(3):
            l, c = b["d"][ax], b["off"][ax]; up = rise if ax == 2 else 0.0                                         # fast start, slows down; the sideways spread grows with the way
            bk._drv(ob, "location", ax, f"{b['p'][ax]:.4f}+{U}*({l * 1.25 + c * 0.6:.4f}+{U}*({up - l * 0.25 + c * 0.4:.4f}))", ctrl)
            bk._drv(ob, "scale", ax, f"min({U}*30,1)*({q:.3g}+{1 - q:.3g}*smoothstep(0.08,0.5,{U}))*(1-smoothstep(0.6,1,{U}))", ctrl)
        y0, y1 = (0.62, 0.2) if b["core"] else (0.4, 0.006)
        bk._drv(ob, "color", 0, f"1-{0.25 if b['core'] else 0.6}*smoothstep(0.35,0.95,{U})", ctrl)               # dark red tips (full red + glow = salmon)
        bk._drv(ob, "color", 1, f"{y0}-{y0 - y1:.3g}*smoothstep(0.05,0.8,{U})", ctrl)
        bk._drv(ob, "rotation_euler", i % 3, f"{1.5 + 0.3 * (i % 4):.2g}*{U}", ctrl)
    bk._drv(fire["light"], "energy", None, f"{energy}*smoothstep({start},{start + 6},frame)*(1-smoothstep({end - life - 2},{end - 2},frame))*(0.85+0.15*sin(frame*1.9))", ctrl)
    return end
