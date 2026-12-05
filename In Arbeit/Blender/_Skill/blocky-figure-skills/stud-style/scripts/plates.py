"""plates.py - themed, ANIMATED display plates for the blocky-figure skills (used together with blocky_kit).

A plate = static base (plinth, gold band, ring of blocks) + moving parts (slabs, crystals, splinters ...), each its own
Part with the pivot at its own centre, so Blender drivers and Roblox scripts move the very same pieces.

    import plates
    TOP[0] = plates.TOP_Z                              # floor height is constant - build the figure on it first
    ... build + finish the figure ...
    R = bk.footprint(NAME, plates.TOP_Z, pad=0.3)      # plate size from the finished figure
    PL = plates.crystal_cave(NAME, R, colors)
    plates.animate_crystal_cave(PL, ctrl, frames, hit) # energy wave from the centre to the rim, starting at frame `hit`

Every object name ends with "_Pedestal", so scoring, footprint and export treat it as the base.
"""
import math, random
import bpy
from mathutils import Vector
import blocky_kit as bk
from blocky_kit import Part

TOP_Z = 0.42                     # top of the floor slabs (all themes)
CAVE = dict(stone="#1E1530", edge="#3A2466", crystal="#9A3CF5", facet="#D58CFF", gold="#FFC21A", glow="#FF4FF5", slab="#33284F", slab_edge="#5A3FA0")

# ----------------------------------------------------------------------------- geometry
def _clip(poly, m, n, d):
    """Keep the side of a convex polygon where (p - m).n <= -d."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        fa = (a[0] - m[0]) * n[0] + (a[1] - m[1]) * n[1] + d; fb = (b[0] - m[0]) * n[0] + (b[1] - m[1]) * n[1] + d
        if fa <= 0: out.append(a)
        if fa * fb < 0:
            t = fa / (fa - fb); out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out

def broken_floor(radius, seeds, gap=0.09, sides=48):
    """Break a disc into one straight-edged slab per seed point (Voronoi cells) with cracks of even width `gap`."""
    disc = [(radius * math.cos(2 * math.pi * i / sides), radius * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    cells = []
    for i, s in enumerate(seeds):
        poly = disc
        for j, o in enumerate(seeds):
            if i == j: continue
            dx, dy = o[0] - s[0], o[1] - s[1]; L = math.hypot(dx, dy)
            poly = _clip(poly, ((s[0] + o[0]) / 2, (s[1] + o[1]) / 2), (dx / L, dy / L), gap / 2)
        cells.append(poly)
    return cells

def poly_prism(part, poly, z0, z1, mat, edge_mat, chamfer=0.055):
    """Convex slab from a 2-D polygon (counter-clockwise) with a light chamfered top edge."""
    pv = part.pivot; inset = []; m = len(poly)
    for i, (x, y) in enumerate(poly):                                    # true offset: chamfer equally wide on every side
        (ax, ay), (bx, by) = poly[i - 1], poly[(i + 1) % m]
        u = Vector((x - ax, y - ay)).normalized(); w = Vector((bx - x, by - y)).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-w.y, w.x)); q = (n1 + n2) * (chamfer / max(0.2, 1 + n1.dot(n2)))
        inset.append((x + q.x, y + q.y))
    rings = [[part.bm.verts.new(Vector((x, y, z)) - pv) for x, y in r] for r, z in ((poly, z0), (poly, z1 - chamfer), (inset, z1))]
    mi, ei, n = part._mi(mat), part._mi(edge_mat), len(poly)
    def face(vs, m):
        f = part.bm.faces.new(vs); f.material_index = m
        for l in f.loops: l[part.uv].uv = (l.vert.co.x, l.vert.co.y + l.vert.co.z)
    for i in range(n):
        j = (i + 1) % n
        face((rings[0][i], rings[0][j], rings[1][j], rings[1][i]), mi); face((rings[1][i], rings[1][j], rings[2][j], rings[2][i]), ei)
    face(rings[2], mi); face(rings[0][::-1], mi)

def flat_ring(part, r0, r1, z, mat, sides=48):
    """Flat annulus facing up (light under the cracks)."""
    mi, pv = part._mi(mat), part.pivot
    P = lambda r, i: part.bm.verts.new(Vector((r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides), z)) - pv)
    for i in range(sides):
        vs = (P(r0, i), P(r1, i), P(r1, i + 1), P(r0, i + 1)) if r0 > 1e-4 else (P(0, 0), P(r1, i), P(r1, i + 1))
        f = part.bm.faces.new(vs); f.material_index = mi
        for l in f.loops: l[part.uv].uv = (l.vert.co.x, l.vert.co.y)

# ----------------------------------------------------------------------------- theme: crystal cave
def crystal_cave(name, radius, colors=None, seed=5, n_rings=6, cluster_angles=(-90, -35, 35, 90, 145, 215), splinters=8, mats=None):
    """Broken stone floor (1 centre + 4 inner + 8 outer slabs) over a glowing crystal vein, gold band, ring of 20 stone
    blocks with 10 T marks, 6 crystal clusters that can shoot up, floating splinters. Returns a dict for the animation."""
    C = dict(CAVE, **(colors or {})); lin = bk.hex2lin; rnd = random.Random(seed); R, z = radius, TOP_Z
    stone = bk.stud_mat(f"{name}_PedStone", lin(C["stone"]), studs=False, rough=0.6)
    slab = bk.stud_mat(f"{name}_PedSlab", lin(C["slab"]), studs=False, rough=0.75)     # lighter than the plinth, reads as stone
    sedge = bk.stud_mat(f"{name}_PedSlabEdge", lin(C["slab_edge"]), studs=False, rough=0.5)
    edge = bk.stud_mat(f"{name}_PedEdge", lin(C["edge"]), studs=False, rough=0.5)
    gold = bk.stud_mat(f"{name}_PedGold", lin(C["gold"]), studs=False, rough=0.3)
    cry = bk.stud_mat(f"{name}_PedCrystal", lin(C["crystal"]), studs=False, rough=0.25)
    facet = bk.stud_mat(f"{name}_PedFacet", lin(C["facet"]), studs=False, rough=0.2)
    ink = bk.stud_mat(f"{name}_PedInk", (0.004, 0.003, 0.008), studs=False, rough=0.9)
    tmark = bk.glow_mat(f"{name}_PedMark", lin(C["glow"]), 3.0)
    vein = [bk.glow_mat(f"{name}_PedVein{i + 1}", lin(C["glow"]), 1.0) for i in range(n_rings)]
    for m in vein: bk._principled(m).inputs['Base Color'].default_value = (0.02, 0.0, 0.02, 1)   # only emission: calm = dim ember, not lit pink
    out = dict(name=name, radius=R, vein=vein, tmark=tmark, slabs=[], clusters=[], splinters=[])

    # static base
    b = Part(f"{name}_Pedestal")
    b.prism(48, R * 0.97, 0.26, (0, 0, 0), stone)
    b.prism(48, R * 1.015, 0.07, (0, 0, 0.23), gold)
    b.prism(48, R * 0.93, z - 0.13 - 0.28, (0, 0, 0.28), stone)
    n = 20
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n - math.pi / 2; a = math.degrees(t) + 90; r = R * 1.03; w = 2 * math.pi * r / n * 0.9
        c = Vector((r * math.cos(t), r * math.sin(t), 0.115))
        b.box((w, 0.2, 0.23), c, stone, (0, 0, a)); b.box((w * 0.9, 0.17, 0.03), c + Vector((0, 0, 0.12)), edge, (0, 0, a))
        if i % 2 == 0:
            g = c + Vector((math.cos(t), math.sin(t), 0)) * 0.104
            b.box((w * 0.42, 0.012, 0.045), g + Vector((0, 0, 0.045)), tmark, (0, 0, a)); b.box((w * 0.14, 0.012, 0.1), g + Vector((0, 0, -0.02)), tmark, (0, 0, a))
    b.finish(); out["base"] = b

    # light under the cracks: concentric rings, one material each, so a wave can travel outward
    v = Part(f"{name}_Vein_Pedestal", outline=False, bevel=False); rv = R * 0.935
    for i, m in enumerate(vein): flat_ring(v, rv * i / n_rings, rv * (i + 1) / n_rings, z - 0.05, m)
    v.prism(48, rv, 0.07, (0, 0, z - 0.125), vein[-1])                 # side of the light layer (seen under raised slabs)
    v.finish(); out["vein_part"] = v

    # slabs
    seeds = [(0.0, 0.0)]; n_in = 7 if mats else 5                    # mats = crystal materials of the figure: finer floor + cut crystals (bp.cut) on stone collars
    for cnt, rr, off, jit in (((6, 0.42, 0, 0.03), (11, 0.83, 0.1, 0.03)) if mats else ((4, 0.46, 0, 0.03), (8, 0.86, 0, 0.035))):
        for i in range(cnt):
            t = 2 * math.pi * i / cnt - math.pi / 2 + off
            seeds.append((R * (rr * math.cos(t) + rnd.uniform(-jit, jit)), R * (rr * math.sin(t) + rnd.uniform(-jit, jit))))
    for i, poly in enumerate(broken_floor(R * 0.965, seeds, gap=0.075 if mats else 0.09)):
        cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
        s = Part(f"{name}_Slab{i + 1:02d}_Pedestal", pivot=(cx, cy, z - 0.06), bevel=False)
        poly_prism(s, poly, z - 0.11, z, slab, sedge); s.finish()
        ht = Part(f"{name}_Hair{i + 1:02d}_Pedestal", pivot=(cx, cy, z - 0.06), parent=s, outline=False, bevel=False)
        p = Vector((cx, cy, z)); a = rnd.uniform(0, 360)                # one short hairline crack per slab
        for _ in range(3):
            q = p + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * rnd.uniform(0.07, 0.13) * R / 2
            bk.seg(ht, p, q, 0.012, ink, w=0.012); p = q; a += rnd.uniform(-60, 60)
        ht.finish(); out["slabs"].append((s, math.hypot(cx, cy) / R, math.atan2(cy, cx), i < n_in, ht))

    # crystal clusters (collar is static, crystals are one part with the pivot on the floor)
    for i, deg in enumerate(cluster_angles):
        t = math.radians(deg); rc = R * (0.92 if mats else 0.9); c = Vector((rc * math.cos(t), rc * math.sin(t), z))
        k = Part(f"{name}_Collar{i + 1}_Pedestal"); k.prism(6, 0.17, 0.05, c - Vector((0, 0, 0.005)), stone, top_radius=0.15)
        if mats:
            for j in range(6): u = math.pi / 3 * j + t; k.box((0.13, 0.1, 0.09 + 0.03 * (j % 2)), c + Vector((0.17 * math.cos(u), 0.17 * math.sin(u), 0.035)), (slab, sedge)[j % 2], (0, 0, math.degrees(u) + 90))
        k.finish(); g = Part(f"{name}_Cluster{i + 1}_Pedestal", pivot=c + Vector((0, 0, 0.02)))
        if mats:
            import blocky_parts as bp
            for j, (dx, dy, w, h) in enumerate(((0, 0, 0.17, 0.5), (0.11, 0.04, 0.12, 0.3), (-0.11, -0.02, 0.13, 0.34), (0.03, -0.1, 0.1, 0.2), (-0.03, 0.1, 0.11, 0.26))):
                u = Vector((dx * math.sin(t) + dy * math.cos(t), -dx * math.cos(t) + dy * math.sin(t), 0)); b0 = c + u * 0.7; bp.cut(g, b0, b0 + u * 1.1 + Vector((0, 0, h)), w, (0, -1, 0.2), mats, (("mag", "mid", "deep2", "deep", "mid", "mag"), bp.GEM[1]), waist=0.55, foot=0.75, th=0.9)
            g.mats.append(mats["fine"]); e = len(g.mats) - 1; ob = g.finish(); v_ = ob.modifiers["BK_Bevel"]; v_.width = 0.008; v_.angle_limit = math.radians(13); v_.material = e; out["clusters"].append((g, k)); continue
        for dx, dy, r, h in ((0, 0, 0.075, 0.36), (0.1, 0.03, 0.055, 0.22), (-0.09, -0.05, 0.05, 0.18)):
            u = Vector((dx * math.sin(t) + dy * math.cos(t), -dx * math.cos(t) + dy * math.sin(t), 0))
            full_crystal(g, c + u + Vector((0, 0, 0.02)), (u.x * 2.2, u.y * 2.2, 1), r, h, cry, facet)
        g.finish(); out["clusters"].append((g, k))

    # floating splinters
    for i in range(splinters):
        t = 2 * math.pi * (i + 0.5) / splinters + rnd.uniform(-0.12, 0.12); r = R * rnd.uniform(0.98, 1.06)
        c = Vector((r * math.cos(t), r * math.sin(t), z + rnd.uniform(0.3, 0.5))); h = rnd.uniform(0.08, 0.12)
        f = Part(f"{name}_Splinter{i + 1}_Pedestal", pivot=c)
        f.spike(h * 0.38, h, c, cry if i % 2 else facet); f.spike(h * 0.38, h * 0.8, c, facet if i % 2 else cry, (180, 0, 0)); f.finish()
        out["splinters"].append(f)
    return out

def full_crystal(part, base, d, r, h, mat, facet):
    """Natural crystal: six-sided column that widens slightly, then a pointed cap (not a plain cone); light front facets."""
    dv = Vector(d).normalized(); rot = bk._rot_to(dv); hb = h * 0.58; r1 = r * 1.15
    part.prism(6, r * 0.85, hb, base, mat, rot, top_radius=r1)
    part.spike(r1, h - hb, Vector(base) + dv * hb, mat, rot, sides=6, phase=0.0)
    side = (Vector((0, -1, 0)) - dv * dv.dot(Vector((0, -1, 0)))).normalized()
    bk.seg(part, Vector(base) + side * r * 0.78, Vector(base) + dv * hb + side * r1 * 0.88, r * 0.12, facet, w=r * 0.55)

def animate_crystal_cave(pl, ctrl, frames=150, hit=70, speed=20, feet=(), grow=1.2, flash=1.0):
    """Calm: the floor breathes, the vein glows weakly, splinters float. At frame `hit` an energy wave starts in the
    centre and runs to the rim in `speed` frames: light, slabs, T marks and crystals follow one after the other.
    Returns the timeline (frame, value) per piece - the Roblox script uses the same numbers."""
    L, tl = frames, {}; near = {min(range(len(pl["slabs"])), key=lambda i: (pl["slabs"][i][0].pivot.xy - Vector(f[:2])).length) for f in feet}      # slabs with a foot on them hardly move
    assert hit - 8 > 1 and hit + speed + 55 < L, "wave must start and end inside the loop"
    for i, m in enumerate(pl["vein"]):
        a = hit + speed * i / len(pl["vein"])
        tl[f"Vein{i + 1}"] = ks = [(a - 3, 0), (a + 2, flash * (9.0 - 0.8 * i)), (a + 14, flash * (4.0 - 0.3 * i)), (a + 44, 0)]
        bk.drive_keys(bk._principled(m).inputs['Emission Strength'], "default_value", None, 0.3, ks, ctrl, idle=(0.12, 2, -0.7 * i, L))
    tl["Mark"] = ks = [(hit + speed - 3, 0), (hit + speed + 3, 9.0), (hit + speed + 16, 4.0), (hit + speed + 50, 0)]
    bk.drive_keys(bk._principled(pl["tmark"]).inputs['Emission Strength'], "default_value", None, 0.9, ks, ctrl, idle=(0.25, 2, 0, L))
    for i, (s, r, t, inner, _) in enumerate(pl["slabs"]):
        a = hit + speed * r; up = (0.13 if inner else 0.15) * (0.0 if i in near else 1.0)
        tl[f"Slab{i + 1:02d}"] = ks = [(a - 1, 0), (a + 5, up), (a + 14, up * 0.45), (a + 32, 0)]
        ob = s.obj; bk.drive_keys(ob, "location", 2, ob.location[2], ks, ctrl, idle=None if i in near else (0.012, 1, 1.9 * i, L))
        if not inner and i not in near:                                                    # outer slabs tip outward while they are up
            for ax, v in ((0, math.cos(t - math.pi / 2)), (1, math.sin(t - math.pi / 2))):
                bk.drive_keys(ob, "rotation_euler", ax, 0.0, [(f, -0.5 * v * q) for f, q in ks], ctrl)
    for i, (g, _) in enumerate(pl["clusters"]):
        a = hit + speed - 1 + (i * 5 % 6) * 0.8
        tl[f"Cluster{i + 1}"] = ks = [(a, 0), (a + 5, grow), (a + 10, grow * 0.85), (a + 22, grow * 0.85), (a + 46, 0)]
        for ax, amp in ((0, 0.3), (1, 0.3), (2, 1.0)): bk.drive_keys(g.obj, "scale", ax, 1.0, [(f, amp * q) for f, q in ks], ctrl)
    for i, f in enumerate(pl["splinters"]):
        a = hit + speed
        tl[f"Splinter{i + 1}"] = ks = [(a, 0), (a + 9, 0.28), (a + 48, 0)]
        bk.drive_keys(f.obj, "location", 2, f.obj.location[2], ks, ctrl, idle=(0.04, 2, 2.1 * i, L))
        bk._drv(f.obj, "rotation_euler", 2, f"2*pi*{1 if i % 2 else -1}*frame/{L}", ctrl)
    return tl

def export_groups_crystal_cave(pl):
    """Groups for bk.export_roblox: every moving piece separately; base + vein are addressed by colour name."""
    n = pl["name"]; g = {}
    for i, (s, *_r, h) in enumerate(pl["slabs"]): g[f"Slab{i + 1:02d}"] = [s.name, h.name]
    for i, (c, _) in enumerate(pl["clusters"]): g[f"Cluster{i + 1}"] = [c.name]
    for i, f in enumerate(pl["splinters"]): g[f"Splinter{i + 1}"] = [f.name]
    return g

# ----------------------------------------------------------------------------- theme: lava rift
LAVA = dict(stone="#4A4652", edge="#625D6C", slab="#4E4A57", slab_edge="#6A6575", gold="#FFC21A", glow="#FF6A1A", hot="#FFB31F")

def lava_rift(name, radius, colors=None, seed=7, n_rings=6, rocks=((-90, 1.0), (205, 1.15), (-25, 0.95), (62, 0.9), (118, 0.8))):
    """Broken basalt floor (1 + 5 + 9 slabs) over glowing lava, gold band made of single bricks, ring of 20 basalt blocks with
    10 glowing plus marks, rock groups near the rim (angle in deg, scale; -90 = front). Same dict as crystal_cave, so
    animate_crystal_cave can drive it (clusters = rocks, no splinters)."""
    C = dict(LAVA, **(colors or {})); lin = bk.hex2lin; rnd = random.Random(seed); R, z = radius, TOP_Z
    mk = lambda k, c, r=0.7, st=False: bk.stud_mat(f"{name}_Ped{k}", lin(c), studs=st, rough=r)
    stone, edge, slab, sedge, gold = mk("Stone", C["stone"]), mk("Edge", C["edge"]), mk("Slab", C["slab"], 0.8, True), mk("SlabEdge", C["slab_edge"]), mk("Gold", C["gold"], 0.3)
    bk.stud_mat(f"{name}_PedSlab", lin(C["slab"]), rough=0.8, cell=0.25, stud=0.4, contrast=0.4)
    ink = mk("Ink", "#0A0709", 0.9); mark = bk.glow_mat(f"{name}_PedMark", (1.0, 0.25, 0.004), 1.0)
    vein = [bk.glow_mat(f"{name}_PedVein{i + 1}", (1.0, 0.17, 0.002), 1.0) for i in range(n_rings)]
    for m in vein: bk._principled(m).inputs['Base Color'].default_value = (0.03, 0.004, 0.0, 1)
    bk._principled(mark).inputs['Base Color'].default_value = (0.03, 0.004, 0.0, 1)
    out = dict(name=name, radius=R, vein=vein, tmark=mark, slabs=[], clusters=[], splinters=[], embers=[])
    b = Part(f"{name}_Pedestal")
    b.prism(48, R * 0.97, 0.26, (0, 0, 0), stone); b.prism(48, R * 0.985, 0.07, (0, 0, 0.23), ink); b.prism(48, R * 0.93, z - 0.41, (0, 0, 0.28), stone)
    ng = 44
    for i in range(ng):                                                     # gold band = single bricks with ink joints
        t = 2 * math.pi * (i + 0.5) / ng; w = 2 * math.pi * R / ng * 0.965; h = 0.085 + rnd.uniform(-0.006, 0.006)
        b.box((w, 0.1, h), (R * 0.985 * math.cos(t), R * 0.985 * math.sin(t), 0.277), gold, (0, 0, math.degrees(t) + 90))
    n = 20
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n - math.pi / 2; a = math.degrees(t) + 90; big = i % 2 == 0; r = R * (1.035 if big else 1.02); w = 2 * math.pi * r / n * 0.93
        c = Vector((r * math.cos(t), r * math.sin(t), 0.115)); b.box((w, 0.2, 0.23), c, stone, (0, 0, a)); b.box((w * 0.92, 0.17, 0.02), c + Vector((0, 0, 0.122)), edge, (0, 0, a))
        if big:
            g = c + Vector((math.cos(t), math.sin(t), 0)) * 0.1
            b.box((0.17, 0.012, 0.17), g, ink, (0, 0, a))
            b.box((0.125, 0.03, 0.038), g, mark, (0, 0, a)); b.box((0.038, 0.03, 0.125), g, mark, (0, 0, a))
    b.finish(); out["base"] = b
    v = Part(f"{name}_Vein_Pedestal", outline=False, bevel=False); rv = R * 0.935
    for i, m in enumerate(vein): flat_ring(v, rv * i / n_rings, rv * (i + 1) / n_rings, z - 0.05, m)
    v.prism(48, rv, 0.07, (0, 0, z - 0.125), vein[-1]); v.finish(); out["vein_part"] = v
    seeds = [(0.0, 0.0)]
    for cnt, rr, off, jit in ((5, 0.46, 0.2, 0.06), (9, 0.86, 0, 0.05)):
        for i in range(cnt):
            t = 2 * math.pi * i / cnt - math.pi / 2 + off
            seeds.append((R * (rr * math.cos(t) + rnd.uniform(-jit, jit)), R * (rr * math.sin(t) + rnd.uniform(-jit, jit))))
    out["seeds"] = seeds
    for i, poly in enumerate(broken_floor(R * 0.965, seeds, gap=0.085)):
        cx = sum(p[0] for p in poly) / len(poly); cy = sum(p[1] for p in poly) / len(poly)
        s = Part(f"{name}_Slab{i + 1:02d}_Pedestal", pivot=(cx, cy, z - 0.06), bevel=False); poly_prism(s, poly, z - 0.11, z, slab, sedge, chamfer=0.035); s.finish()
        ht = Part(f"{name}_Hair{i + 1:02d}_Pedestal", pivot=(cx, cy, z - 0.06), parent=s, outline=False, bevel=False); p = Vector((cx, cy, z)); a = rnd.uniform(0, 360)
        for _ in range(4):
            q = p + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * rnd.uniform(0.07, 0.13) * R / 2
            if q.xy.length > R * 0.9: break                                # stay on the floor
            bk.seg(ht, p, q, 0.012, ink, w=0.014); p = q; a += rnd.uniform(-60, 60)
        ht.finish(); out["slabs"].append((s, math.hypot(cx, cy) / R, math.atan2(cy, cx), i < 6, ht))
    for i, (deg, k) in enumerate(rocks):
        t = math.radians(deg); c = Vector((R * 0.86 * math.cos(t), R * 0.86 * math.sin(t), z))
        g = Part(f"{name}_Rock{i + 1}_Pedestal", pivot=c)
        for dx, dy, r, h, lean in ((0, 0, 0.12, 0.42, 0), (0.15, 0.03, 0.09, 0.24, 0.25), (-0.14, -0.04, 0.085, 0.2, -0.25), (0.02, 0.13, 0.08, 0.15, 0)):
            u = Vector((dx * math.sin(t) + dy * math.cos(t), -dx * math.cos(t) + dy * math.sin(t), -0.01)) * k
            g.prism(5, r * k * 1.15, h * k * 0.3, c + u, stone, bk._rot_to((u.x * lean, u.y * lean, 1)), top_radius=r * k * 0.95); g.spike(r * k * 0.97, h * k * 0.75, c + u + Vector((0, 0, h * k * 0.27)), stone, (0, 0, 0), sides=5, phase=0)
        g.finish(); out["clusters"].append((g, g))
    # lava blocks: wait hidden under the floor in the cracks, get thrown up by the wave
    hot = bk.glow_mat(f"{name}_PedEmber", (1.0, 0.24, 0.002), 1.0); bk._principled(hot).inputs['Base Color'].default_value = (0.03, 0.004, 0.0, 1)
    pairs = sorted((math.dist(a, b), a, b) for k, a in enumerate(seeds) for b in seeds[k + 1:])[:30]
    for i, (_, a, b) in enumerate(pairs):
        s = rnd.uniform(0.07, 0.13); c = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - 0.19))
        e = Part(f"{name}_Ember{i + 1:02d}_Pedestal", pivot=c, outline=False, bevel=False); e.box((s, s, s), c, hot, (20, 30, rnd.uniform(0, 90))); e.finish(); out["embers"].append((e, c.xy.length / R))
    for i in range(4):                                                      # light of the lava on the figure, dark until the wave comes
        ld = bpy.data.lights.new(f"{name}_LavaLight{i + 1}", 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.32, 0.05); ld.shadow_soft_size = 0.25
        lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); t = math.pi / 2 * i - math.pi / 2
        lo.location = (R * 0.62 * math.cos(t) * (i > 0), R * 0.62 * math.sin(t) * (i > 0), z + 0.14); out.setdefault("lights", []).append((ld, 0.62 * (i > 0)))
    return out

def glow_keys(mat, keys, ctrl, g_up=0.25, idle=None):
    """Flash of a saturated glow material: keys = (frame, 0..n). Strength rises AND the colour moves from orange to yellow
    (strength alone turns orange into salmon / white)."""
    b = bk._principled(mat); e, c = b.inputs['Emission Strength'], b.inputs['Emission Color']
    bk.drive_keys(e, "default_value", None, e.default_value, keys, ctrl, idle=idle)
    bk.drive_keys(c, "default_value", 1, c.default_value[1], [(f, v * g_up) for f, v in keys], ctrl)

def animate_lava_rift(pl, ctrl, frames=180, hit=100, speed=20, still=()):
    """Calm: lava glows and breathes. At frame `hit` a pressure wave runs from the centre to the rim: lava flares yellow, crust slabs
    lift, lava blocks are thrown up, plus marks light up. still = (x, y) points where the figure touches the floor (feet, tail):
    those slabs only tremble, otherwise they would cut through the feet. Returns the timeline (Roblox uses the same numbers)."""
    L, tl = frames, {}; assert hit > 12 and hit + speed + 55 <= L, "wave must start and end inside the loop"
    near = lambda p: min(range(len(pl["seeds"])), key=lambda i: math.dist(pl["seeds"][i], p)); ride = {}
    for g, _ in pl["clusters"]: ride.setdefault(near(g.pivot.xy), []).append(g.obj)         # rocks ride on their slab
    carry = {min(range(len(pl["seeds"])), key=lambda i: math.dist(pl["seeds"][i], p)) for p in still}
    for i, m in enumerate(pl["vein"]):
        a = hit + speed * i / len(pl["vein"]); tl[f"Vein{i + 1}"] = ks = [(a - 3, 0), (a + 3, 1.0), (a + 14, 0.7), (a + 46, 0)]
        glow_keys(m, ks, ctrl, 0.3, idle=(0.14, 2, -0.8 * i, L))
    a = hit + speed; tl["Mark"] = ks = [(a - 3, 0), (a + 3, 1.0), (a + 16, 0.7), (a + 50, 0)]; glow_keys(pl["tmark"], ks, ctrl, 0.25, idle=(0.12, 2, 0, L))
    for i, (s, r, t, inner, _) in enumerate(pl["slabs"]):
        a = hit + speed * r; up = 0.014 if i in carry else (0.13 if inner else 0.2); ob = s.obj
        tl[f"Slab{i + 1:02d}"] = ks = [(a - 1, 0), (a + 5, up), (a + 14, up * 0.5), (a + 32, 0)]
        bk.drive_keys(ob, "location", 2, ob.location[2], ks, ctrl, idle=(0.003 if i in carry else 0.01, 1, 1.9 * i, L))
        for q in ride.get(i, ()): bk.drive_keys(q, "location", 2, q.location[2], ks, ctrl, idle=(0.003 if i in carry else 0.01, 1, 1.9 * i, L))
        if not inner and i not in carry and i not in ride:
            for ax, v in ((0, math.cos(t - math.pi / 2)), (1, math.sin(t - math.pi / 2))): bk.drive_keys(ob, "rotation_euler", ax, 0.0, [(f, -0.5 * v * q) for f, q in ks], ctrl)
    for i, (ld, r) in enumerate(pl["lights"]):
        a = hit + speed * r; bk.drive_keys(ld, "energy", None, 0.0, [(a - 3, 0), (a + 4, 60), (a + 16, 35), (a + 46, 0)], ctrl)
    for i, (e, r) in enumerate(pl["embers"]):
        a = hit + speed * r + (i * 7 % 5); h = 0.75 + 0.15 * (i * 5 % 7); ob = e.obj
        tl[f"Ember{i + 1:02d}"] = ks = [(a, 0), (a + 11, h), (a + 14, h), (a + 28, 0)]
        bk.drive_keys(ob, "location", 2, ob.location[2], ks, ctrl); bk._drv(ob, "rotation_euler", 0, f"2*pi*{1 + i % 2}*smoothstep({a:.4g},{a + 28:.4g},frame)", ctrl)
    return tl

# ----------------------------------------------------------------------------- theme: ocean shrine (Walhai)
OCEAN = dict(stone="#1B1D4E", wall="#14163A", cobble="#2B3160", cobble2="#39407A", gold="#E3A233", violet="#8F1FA3", green="#136B58")
OCEAN_POSTS = (30, 68, 112, 150)

def ocean_shrine(name, radius, colors=None, seed=5):
    """Round drum with two gold bands, 8 posts with gold claw caps + crystals, wave panels, trident medallion in front, cobbled
    floor with a stepped pool (glowing water disc + 7 crystals), 4 x 2 corals on the diagonals. Moving parts for an animation:
    water (disc + rings), crystals, posts (their crystals), corals. Angles: 0 = front (-Y), + = towards +X."""
    import blocky_parts as bp
    C = dict(OCEAN, **(colors or {})); lin = bk.hex2lin; rnd = random.Random(seed); R, z = radius, TOP_Z; V = Vector
    mk = lambda k, c, r=0.7: bk.stud_mat(f"{name}_Ped{k}", lin(c), studs=False, rough=r)
    stone, wall, cob, cob2, gold, violet, green = mk("Stone", C["stone"]), mk("Wall", C["wall"]), mk("Cobble", C["cobble"], 0.8), mk("Cobble2", C["cobble2"], 0.8), mk("Gold", C["gold"], 0.3), mk("Violet", C["violet"], 0.5), mk("Green", C["green"], 0.5)
    ink = mk("Ink", "#07081C", 0.9)
    def glow(k, col, e, base=(0.0, 0.03, 0.05)):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    mark, water, foam = glow("Mark", (0.02, 0.72, 1.0), 1.1), glow("Water", (0.0, 0.42, 0.85), 0.75), glow("Foam", (0.06, 0.85, 1.0), 1.1)
    cry = [glow("Cry2", (0.1, 0.85, 1.0), 0.75, (0.05, 0.45, 0.6)), glow("Cry", (0.0, 0.5, 0.95), 0.55, (0.005, 0.3, 0.5)), glow("Cry3", (0.0, 0.25, 0.75), 0.5, (0.0, 0.15, 0.35))]
    cry = [cry[0], cry[1], cry[2], cry[1]]; out = dict(name=name, radius=R, mark=mark, water_mat=water, foam=foam, posts=[], crystals=[], corals=[], water=[])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); et = lambda d: V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0)); up = V((0, 0, 1))
    def wedge(q, a, b, r0, r1, z0, z1, mat, ch=0.0):
        """Block of a ring between the angles a..b, radii r0..r1; ch = chamfer of the outer top edge."""
        f = lambda d, r, h: er(d) * r + up * h
        bp.hexa(q, [f(a, r0, z0), f(b, r0, z0), f(b, r1, z0), f(a, r1, z0)], [f(a, r0, z1), f(b, r0, z1), f(b, r1 - ch, z1), f(a, r1 - ch, z1)], mat)
    def cobbles(q, n, r0, r1, z0, z1, off=0.0, ch=0.03):
        for i in range(n):
            a = off + 360 * i / n; wedge(q, a + 10 / n, a + 350 / n, r0, r1, z0, z1 + rnd.uniform(-0.008, 0.008), cob if rnd.random() < 0.65 else cob2, ch)
    b = Part(f"{name}_Pedestal"); g = Part(f"{name}_Print_Pedestal", outline=False, bevel=False)
    b.prism(48, R * 0.95, 0.36, (0, 0, 0), wall); b.prism(48, R * 0.93, z - 0.31, (0, 0, 0.3), ink)
    n = 48
    for i in range(n):                                                        # two gold bands made of single bricks, dark foot between
        a = 360 * i / n; wedge(b, a + 0.12, a + 7.38, R * 0.86, R, 0.0, 0.1, gold, 0.015); wedge(b, a + 0.12, a + 7.38, R * 0.86, R * 0.985, 0.335, 0.425, gold, 0.015)
    cobbles(b, 34, R * 0.74, R * 0.9, 0.36, 0.445); cobbles(b, 26, R * 0.58, R * 0.715, 0.36, 0.46, 4)
    for i in range(48): wedge(g, 7.5 * i, 7.5 * i + 7.5, R * 0.712, R * 0.742, 0.36, 0.436, mark)                         # glowing ring in the floor
    b.prism(40, R * 0.57, 0.12, (0, 0, 0.36), ink); cobbles(b, 22, R * 0.36, R * 0.56, 0.4, 0.555, 3, 0.05)                   # stepped pool
    b.prism(40, R * 0.36, 0.2, (0, 0, 0.4), ink); cobbles(b, 16, R * 0.255, R * 0.37, 0.5, 0.665, 8, 0.04)
    for i in range(48): wedge(g, 7.5 * i, 7.5 * i + 7.5, R * 0.366, R * 0.386, 0.5, 0.572, mark)
    # posts
    for s in (1, -1):
        for d0 in OCEAN_POSTS:
            d = s * d0; e, t = er(d), et(d); bx = lambda c, sz, m, q=b: q.box(sz, e * c[0] + t * c[1] + up * c[2], m, (0, 0, d))
            bx((R * 0.965, 0, 0.21), (0.27, 0.22, 0.42), stone); bx((R * 0.975, 0, 0.05), (0.33, 0.26, 0.1), stone); bx((R * 0.975, 0, 0.115), (0.3, 0.25, 0.035), gold)
            bx((R * 0.965, 0, 0.455), (0.33, 0.28, 0.09), gold)                                                             # claw cap: lintel + two bent claws + top plate
            for k in (1, -1):
                f = lambda r, w, h: e * r + t * (k * w) + up * h; r0, r1 = R * 0.965 - 0.13, R * 0.965 + 0.14
                bp.hexa(b, [f(r0, 0.11, 0.36), f(r1, 0.11, 0.33), f(r1, 0.185, 0.33), f(r0, 0.185, 0.36)], [f(r0, 0.05, 0.56), f(r1 - 0.03, 0.05, 0.56), f(r1 - 0.02, 0.15, 0.5), f(r0, 0.15, 0.5)], gold)
            bx((R * 0.955, 0, 0.545), (0.2, 0.2, 0.06), gold)
            for c, sz in (((R * 0.965 + 0.112, 0, 0.235), (0.05, 0.02, 0.15)), ((R * 0.975 + 0.132, 0, 0.048), (0.16, 0.02, 0.045))): bx(c, sz, mark, g)
            c = e * R * 0.955 + up * 0.57; q = Part(f"{name}_Post{len(out['posts']) + 1}_Pedestal", pivot=c); hx = lambda r, h: [c + (e * math.cos(a) + t * math.sin(a)) * r + up * h for a in [math.pi * k / 3 for k in range(6)]]
            bp.loft(q, [hx(0.075, -0.02), hx(0.085, 0.14), hx(0.004, 0.29)], lambda j: cry[j % 4]); q.finish(); out["posts"].append((q, math.radians(d)))
    # wave panels between the posts
    for d in (49, 90, 131, 180, -131, -90, -49):
        sg = 1 if d > 0 else -1; k = 1.25 if abs(d) in (90, 180) else 0.92
        for q0, q1, m, dep in ((-1, 1, gold, 0),):
            f = lambda u, h, o=0.0: er(d + math.degrees(u * k * sg / (R * 0.95))) * (R * 0.952 + o) + up * (0.222 + h)
            pts = [(-0.18 + 0.36 * i / 10, 0.045 * math.sin(2 * math.pi * i / 10)) for i in range(11)]
            for i, (p, q) in enumerate(zip(pts, pts[1:])): bp.bar(g, f(*p), f(*q), er(d), 0.03 + 0.014 * math.sin(math.pi * (i + 0.5) / 10), 0.018, mark)
            for p, w in (((-0.09, -0.03), 0.028), ((0.09, 0.03), 0.028)): bp.bar(g, f(p[0] - w / 2, p[1]), f(p[0] + w / 2, p[1]), er(d), w, 0.018, mark)
    # medallion with gold wings
    c = V((0, -R - 0.02, 0.28)); f = lambda x, y, o=0.0: c + V((x, -o, y)); H = ((0, 0.29), (0.245, 0.15), (0.205, -0.14), (0, -0.285), (-0.205, -0.14), (-0.245, 0.15)); I = [(x * 0.76, y * 0.76) for x, y in H]
    for i in range(6):
        j = (i + 1) % 6; bp.hexa(b, [f(*H[i], -0.1), f(*H[j], -0.1), f(*I[j], -0.1), f(*I[i], -0.1)], [f(*[k * 0.95 for k in H[i]], 0.05), f(*[k * 0.95 for k in H[j]], 0.05), f(*I[j], 0.065), f(*I[i], 0.065)], gold)
    for q in ((0, 1, 2, 3), (3, 4, 5, 0)): bp.hexa(b, [f(*I[k], -0.1) for k in q], [f(*I[k], 0.02) for k in q], wall)
    bp.trident(g, f(0, 0.012, 0.033), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.36, mark)
    for s in (1, -1):
        for y, l, t in ((0.13, 0.2, 0.0), (0.065, 0.15, 0.02), (0.0, 0.1, 0.04)):
            a = [(0.2, y - 0.035), (0.2 + l, y + 0.05), (0.2 + l * 1.06, y + 0.1), (0.2, y + 0.04)]; w = lambda x, o: -0.02 - t + o - 0.22 * max(0, x - 0.2)
            bp.hexa(b, [f(s * x, v, w(x, -0.07)) for x, v in a], [f(s * x, v, w(x, 0.03)) for x, v in a], gold)
    # rocks + corals on the diagonals
    for sx in (1, -1):
        for sy in (1, -1):
            for x, y, r, h in ((0.86, 1.12, 0.12, 0.14), (1.2, 0.82, 0.13, 0.16), (1.0, 0.72, 0.09, 0.1), (0.6, 1.22, 0.09, 0.09)):
                b.prism(5, r, h, (sx * x, sy * y, z), cob2 if r > 0.1 else cob, (0, 0, rnd.uniform(0, 72)), top_radius=r * 0.62)
            for mat, x, y, k in ((violet, 1.03, 1.0, 1.0), (green, 0.8, 0.84, 1.08)):
                o = V((sx * x, sy * y, z)); q = Part(f"{name}_Coral{len(out['corals']) + 1}_Pedestal", pivot=o); w = 0.075 * k; a = 45 * sx * sy
                u = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); bx = lambda x, h0, h1, ww=w: q.box((ww, w, (h1 - h0) * k), o + u * x * k + up * ((h0 + h1) / 2 * k), mat, (0, 0, a))
                bx(0, -0.02, 0.26); bx(0, 0.262, 0.48, w * 0.96); bx(-0.075, 0.13, 0.2, w * 1.3); bx(-0.135, 0.13, 0.33); bx(0.075, 0.18, 0.25, w * 1.3); bx(0.135, 0.18, 0.37); q.finish(); out["corals"].append((q, math.atan2(o.y, o.x)))
    b.finish(); g.finish(); out["base"] = b
    # water disc in 3 rings (own parts) + 7 crystals fanned out
    for i, (r0, r1, m) in enumerate(((0.0, 0.09, foam), (0.09, 0.185, water), (0.185, 0.262, foam))):
        q = Part(f"{name}_Water{i + 1}_Pedestal", pivot=(0, 0, 0.6), outline=False, bevel=False); k = 24
        for j in range(k): wedge(q, 360 * j / k, 360 * (j + 1) / k, max(R * r0, 0.004), R * r1, 0.55, 0.668 + 0.006 * (i == 2), m)
        q.finish(); out["water"].append(q)
    for i in range(7):
        c = V((0, 0, 0.64)) if i == 0 else V((0.15 * math.cos(math.pi * (i - 1) / 3), 0.15 * math.sin(math.pi * (i - 1) / 3), 0.64))
        q = Part(f"{name}_PoolCrystal{i + 1}_Pedestal", pivot=c); bp.gem(q, c, V((c.x * 2.6, c.y * 2.6, 1)), 0.15 if i == 0 else 0.11, 0.36 if i == 0 else 0.26, cry); q.finish(); out["crystals"].append(q)
    return out

OCEAN_RINGS = ((0.275, 0.355, 0.665, 10, 0.2), (0.4, 0.55, 0.555, 16, 0.32), (0.585, 0.71, 0.46, 22, 0.36), (0.748, 0.895, 0.445, 28, 0.34))     # r0, r1 (x R), floor height, blocks, wave height

def ocean_water(pl, drops=44, bubbles=12, seed=3, free=None):
    """Moving water for `ocean_shrine`, hidden inside the drum in the rest pose: 4 rings of water blocks with foam crests, splash cubes,
    bubbles. Call it only for the animation. free = [(x, y), ...] floor points with open space above (bubbles rise there)."""
    import blocky_parts as bp
    nm, R, rnd = pl["name"], pl["radius"], random.Random(seed); V = Vector; er = lambda d, r, h: V((math.sin(math.radians(d)) * r, -math.cos(math.radians(d)) * r, h))
    def mat(k, col, e, base):
        m = bk.glow_mat(f"{nm}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    blue = [mat("Wave1", (0.0, 0.22, 0.75), 0.4, (0.0, 0.12, 0.38)), mat("Wave2", (0.0, 0.32, 0.85), 0.5, (0.0, 0.17, 0.45))]; foam = mat("WaveFoam", (0.1, 0.85, 1.0), 0.8, (0.1, 0.5, 0.6)); cry = bpy.data.materials[f"{nm}_PedCry2"]
    pl.update(waves=[], drops=[], bubbles=[], lights=[])
    for k, (r0, r1, top, n, up) in enumerate(OCEAN_RINGS):
        for i in range(n):
            a, b = 360 * i / n + 0.5 + 5 * k, 360 * (i + 1) / n - 0.5 + 5 * k; m = (a + b) / 2; z1 = top - 0.035; h = up + 0.05
            q = bk.Part(f"{nm}_Wave{k + 1}_{i + 1:02d}_Pedestal", pivot=er(m, R * (r0 + r1) / 2, z1 - h), outline=True); rm = r0 + (r1 - r0) * 0.45
            bl = lambda ra, rb, za, zb, c, mt: bp.hexa(q, [er(a, R * ra, za), er(b, R * ra, za), er(b, R * rb, za), er(a, R * rb, za)], [er(a, R * ra + c, zb), er(b, R * ra + c, zb), er(b, R * rb - c, zb), er(a, R * rb - c, zb)], mt)
            bl(r0, r1, z1 - h, z1 - 0.07, 0.0, blue[i % 2]); bl(rm, r1 + 0.008, z1 - 0.07, z1, 0.012, foam)
            q.finish(); pl["waves"].append((q, k, (r0 + r1) / 2, up * (1.0 if i % 2 else 0.8) * rnd.uniform(0.92, 1.08)))
    for i in range(drops):
        t = 2.39996 * i; diag = math.sin(2 * t) ** 2; r = R * rnd.uniform(0.1, 0.24); c = V((r * math.cos(t), r * math.sin(t), 0.5)); s = rnd.uniform(0.06, 0.135); e = R * (rnd.uniform(0.95, 1.3) if diag > 0.5 and i % 3 else rnd.uniform(0.45, 0.86))
        q = bk.Part(f"{nm}_Drop{i + 1:02d}_Pedestal", pivot=c, outline=True, bevel=False); q.box((s, s, s), c, (foam, blue[1], cry)[i % 3], [rnd.uniform(0, 90) for _ in range(3)]); q.finish()
        pl["drops"].append((q, V((e * math.cos(t), e * math.sin(t), 0.22 if e < R * 0.9 else -0.1)) - c, (0.28 + 0.75 * diag) * rnd.uniform(0.8, 1.1), rnd.uniform(0, 7)))
    free = free or [(R * 0.65 * math.cos(a), R * 0.65 * math.sin(a)) for a in (0.8, 2.3, 3.9, 5.4)]
    for i in range(bubbles):
        x, y = free[i % len(free)]; c = V((x + rnd.uniform(-0.09, 0.09), y + rnd.uniform(-0.12, 0.12), 0.25)); s = rnd.uniform(0.045, 0.09)
        q = bk.Part(f"{nm}_Bubble{i + 1:02d}_Pedestal", pivot=c, outline=True, bevel=False); q.box((s, s, s), c, (cry, foam)[i % 2], [rnd.uniform(0, 90) for _ in range(3)]); q.finish(); pl["bubbles"].append((q, i / bubbles, rnd.uniform(1.5, 2.3)))
    for i in range(3):                                                          # light of the splash on the belly
        ld = bpy.data.lights.new(f"{nm}_SeaLight{i + 1}", 'POINT'); ld.energy = 0.0; ld.color = (0.1, 0.7, 1.0); ld.shadow_soft_size = 0.3
        lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = ((0, R * 0.6, -R * 0.6)[i], (-R * 0.35, 0.1, 0.1)[i], 0.85); pl["lights"].append(ld)
    return pl

def animate_ocean_shrine(pl, ctrl, frames=180, hit=104, speed=16):
    """Calm: low ripples wash over the floor from the pool to the rim, bubbles rise, corals sway. At frame `hit` the sea breaks out of the pool:
    splash cubes fly and fall back, a high and a smaller second wave run to the rim, corals bend, post crystals jump. Returns the timeline."""
    L, tl = frames, {}; assert hit > 8 and hit + speed + 48 <= L, "wave must start and end inside the loop"
    if "waves" not in pl: ocean_water(pl)
    for i, q in enumerate(pl["water"]): bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(hit - 22, 0), (hit - 4, -0.07), (hit + 4, 0.07), (hit + 16, -0.02), (hit + 34, 0)], ctrl, idle=(0.012, 4, -1.3 * i, L))
    for q, k, r, up in pl["waves"]:
        a = hit + speed * (r - 0.3) / 0.55; ks = [(a - 2, 0), (a + 5, up), (a + 15, up * 0.12), (a + 23, up * 0.5), (a + 40, 0)]; tl[q.name] = ks
        bk.drive_keys(q.obj, "location", 2, q.obj.location[2], ks, ctrl, idle=(0.06, 4, -1.5 * k + (0.5 if up < OCEAN_RINGS[k][4] * 0.9 else 0), L))
    for q, d, h, dt in pl["drops"]:
        a, T = hit + dt, 20 + 9 * min(h, 1.4); U = f"min(max((frame-{a:.2f})/{T:.1f},0),1)"; o = q.obj.location.copy(); tl[q.name] = [(a, 0), (a + T / 2, h), (a + T, 0)]
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{o[ax]:.4f}+{d[ax]:.4f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"{o[2]:.4f}+{U}*({d[2]:.4f}+{4 * h:.4f}*(1-{U}))", ctrl); bk._drv(q.obj, "rotation_euler", int(dt) % 3, f"5*{U}", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"1-smoothstep(0.86,1,{U})", ctrl)
    for i, (q, ph, h) in enumerate(pl["bubbles"]):
        U = f"fmod((frame-1)/{L / 2}+{ph:.4f},1)"; o = q.obj.location.copy(); bk._drv(q.obj, "location", 2, f"{o[2]:.4f}+{h + 0.2:.3f}*{U}", ctrl); bk._drv(q.obj, "location", 0, f"{o[0]:.4f}+0.05*sin(9*{U}+{i})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"(0.5+0.6*{U})*(1-smoothstep(0.88,1,{U}))", ctrl)
    for i, q in enumerate(pl["crystals"]): bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(hit - 22, 0), (hit - 4, -0.1), (hit + 5, 0.12), (hit + 18, 0.02), (hit + 34, 0)], ctrl, idle=(0.01, 2, 0.9 * i, L))
    for i, (q, _) in enumerate(pl["posts"]):
        a = hit + speed + 2; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 2, 0), (a + 5, 0.15), (a + 12, 0.1), (a + 26, 0)], ctrl, idle=(0.008, 2, 0.8 * i, L))
    for i, (q, t) in enumerate(pl["corals"]):
        a = hit + speed * 0.8
        for ax, v in ((0, -math.sin(t)), (1, math.cos(t))): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(a, 0), (a + 7, 0.3 * v), (a + 17, -0.12 * v), (a + 27, 0.06 * v), (a + 40, 0)], ctrl, idle=(0.05, 2, 0.8 * i + ax, L))
    fl = lambda a, v: [(a - 4, 0), (a + 3, v), (a + 16, v * 0.6), (a + 44, 0)]
    for m, v, u in (("Mark", 0.7, 0.15), ("Foam", 0.6, 0.1), ("Water", 0.5, 0.2), ("Cry2", 0.5, 0.05), ("Cry", 0.5, 0.2), ("Cry3", 0.4, 0.2)): glow_keys(bpy.data.materials[f"{pl['name']}_Ped{m}"], fl(hit + (speed if m == "Mark" else 0), v), ctrl, u, idle=(0.08, 4, 0, L))
    for i, ld in enumerate(pl["lights"]): bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 5, 45), (hit + 18, 28), (hit + 46, 0)], ctrl)
    return tl


# ----------------------------------------------------------------------------- theme: trident shrine (Kraken)
SHRINE = dict(stone="#3E4559", stone2="#4B546C", wall="#262D45", gold="#DDA03A", coral="#B23A9C")
SHRINE_WAVES = (((-34, 13, 1.5), (-24, 9, 4), (-14, -4, 6), (-4, -12, 6.5), (6, -10, 5.5), (11, -3, 4), (7, 2, 3), (2, 0, 2)), ((-5, -3, 3), (-5, 6, 5), (2, 12, 5), (12, 9, 4.5), (20, 3, 4.5), (27, 6, 4), (34, 14, 1.5)), ((-23, 15, 1.5), (-17, 11, 3.5), (-9, 15, 1.5)))

def trident_shrine(name, radius, colors=None, seed=7):
    """Tall round stone drum: stepped foot with rocks + 4 corals, two gold bands, 7 posts with crystals (every 45 degrees), trident on a pillar in
    front, 8 wave panels, floor with 2 glow rings, rock pile with crystals, 4 corals on the floor. Floor height 0.78."""
    import blocky_parts as bp
    C = dict(SHRINE, **(colors or {})); rnd = random.Random(seed); R, Z = radius, 0.78; V = Vector; up = V((0, 0, 1))
    mk = lambda k, c, r=0.75: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, coral, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.3), mk("Coral", C["coral"], 0.5), mk("Ink", "#090B18", 0.9)
    def glow(k, col, e, base=(0.0, 0.03, 0.05)):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    mark = glow("Mark", (0.02, 0.72, 1.0), 1.1); cry = [glow("Cry2", (0.1, 0.85, 1.0), 0.75, (0.05, 0.45, 0.6)), glow("Cry", (0.0, 0.5, 0.95), 0.55, (0.005, 0.3, 0.5)), glow("Cry3", (0.0, 0.25, 0.75), 0.5, (0.0, 0.15, 0.35))]; cry = [cry[0], cry[1], cry[2], cry[1]]
    out = dict(name=name, radius=R, mark=mark, posts=[], crystals=[], corals=[])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); et = lambda d: V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
    def wedge(q, a, b, r0, r1, z0, z1, mat, ch=0.0):
        f = lambda d, r, h: er(d) * r + up * h
        bp.hexa(q, [f(a, r0, z0), f(b, r0, z0), f(b, r1, z0), f(a, r1, z0)], [f(a, r0, z1), f(b, r0, z1), f(b, r1 - ch, z1), f(a, r1 - ch, z1)], mat)
    b = Part(f"{name}_Pedestal"); g = Part(f"{name}_Print_Pedestal", outline=False, bevel=False); pick = lambda: st if rnd.random() < 0.6 else st2
    b.prism(48, R * 0.9, Z - 0.03, (0, 0, 0), ink)
    for k, (z0, z1) in enumerate(((0.2, 0.35), (0.35, 0.5), (0.5, 0.66))):                                  # masonry wall
        for i in range(32): a = 11.25 * i + 5.6 * (k % 2); wedge(b, a + 0.12, a + 11.13, R * 0.86, R * 0.935, z0 + 0.004, z1 - 0.004, wall)
    for i in range(32): a = 11.25 * i; wedge(b, a + 0.12, a + 11.13, R * 0.82, R * 0.985, 0.655, 0.775, gold, 0.015); wedge(b, a + 0.12, a + 11.13, R * 0.82, R * 0.98, 0.19, 0.275, gold, 0.012)
    # stepped foot: two rings of blocks of different width, higher rock piles on the diagonals
    for r0, r1, n, z1, jit in ((0.8, 1.06, 22, 0.19, 0.0), (0.9, 1.155, 26, 0.12, 0.02)):
        a = 0.0; ws = [rnd.uniform(0.7, 1.3) for _ in range(n)]; k = 360 / sum(ws)
        for w in ws: wedge(b, a + 0.25, a + w * k - 0.25, R * r0, R * r1 + rnd.uniform(-jit, jit), 0.0, z1 + rnd.uniform(-0.015, 0.015), pick(), 0.02); a += w * k
    # floor
    for r0, r1, n, o in ((0.0, 0.3, 8, 0), (0.3, 0.55, 14, 9), (0.55, 0.82, 22, 3)):
        for i in range(n): a = o + 360 * i / n; wedge(b, a + 0.3 / max(r1, 0.3), a + 360 / n - 0.3 / max(r1, 0.3), max(R * r0 + 0.004, 0.01), R * r1 - 0.004, 0.7, Z - 0.005 + rnd.uniform(-0.004, 0.004), pick())
    for r in (0.35, 0.54):
        for i in range(48): wedge(g, 7.5 * i, 7.5 * i + 7.5, R * r - 0.018, R * r + 0.018, 0.72, Z + 0.006, mark)
    # posts
    def obelisk(q, c, e, t, r, h):
        hx = lambda k, z: [c + (e * math.cos(a) + t * math.sin(a)) * k + up * z for a in [math.pi * j / 3 for j in range(6)]]; bp.loft(q, [hx(r, -0.02), hx(r, h * 0.66), hx(0.004, h)], lambda j: cry[j % 4])
    for d in (45, 90, 135, 180, -135, -90, -45):
        e, t = er(d), et(d); bx = lambda r, z, sz, m, q=b: q.box((sz[0], sz[1], sz[2]), e * r + up * z, m, (0, 0, d)); hi = abs(d) == 90
        bx(R * 0.93, 0.4, (0.2, 0.2, 0.6), st2); bx(R * 0.93, 0.52, (0.215, 0.205, 0.012), ink); bx(R * 0.93, 0.36, (0.215, 0.205, 0.012), ink)
        bx(R * 0.94, 0.735 + 0.03 * hi, (0.28, 0.27, 0.19), gold); bx(R * 0.945, 0.215, (0.26, 0.25, 0.14), gold)
        for z, k in ((0.735 + 0.03 * hi, 0.055), (0.215, 0.045)): c = e * (R * 0.94 + 0.13) + up * z; bp.loft(b, [[c + t * x * k + up * y * k for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [c + e * 0.03 + t * x * k * 0.6 + up * y * k * 0.6 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], gold)
        c = e * R * 0.94 + up * (0.83 + 0.03 * hi); q = Part(f"{name}_Post{len(out['posts']) + 1}_Pedestal", pivot=c); obelisk(q, c, e, t, 0.082, 0.34 if hi else 0.2); q.finish(); out["posts"].append((q, math.radians(d)))
    # wave signs
    for d in (25, 67.5, 112.5, 157.5, -157.5, -112.5, -67.5, -25):
        k = 0.88 if abs(d) != 25 else 0.82; f = lambda x, y: er(d + math.degrees(x * k / 100 / (R * 0.94))) * (R * 0.944) + up * (0.465 - y * k / 100)
        for line in SHRINE_WAVES:
            for (x0, y0, w0), (x1, y1, w1) in zip(line, line[1:]):
                A, B = f(x0, y0), f(x1, y1); n = ((A + B) / 2); n = V((n.x, n.y, 0)).normalized(); v = (B - A).normalized(); s = n.cross(v); e = v * 0.006; h = k / 200
                quad = [A - e - s * w0 * h, B + e - s * w1 * h, B + e + s * w1 * h, A - e + s * w0 * h]; bp.hexa(g, [p - n * 0.01 for p in quad], [p + n * 0.012 for p in quad], mark)
    # pillar + trident in front (pixel coordinates x, row; row 0 = ground)
    F = -R; pil = lambda q, y0, y1, pts, m: bp.hexa(q, [V((x / 100, y1, z / 100)) for x, z in pts], [V((x / 100, y0, z / 100)) for x, z in pts], m)
    for s in (1, -1):
        for pts in (((0.2, 66), (39, 66), (39, 79), (0.2, 79)), ((0.2, 50), (36, 52), (39, 65.5), (0.2, 65.5)), ((0.2, 30), (27, 32), (35, 51.5), (0.2, 49.5)), ((0.2, 15), (34, 15), (27, 31.5), (0.2, 29.5))): pil(b, F - 0.05, F + 0.2, [(s * x, z) for x, z in pts], st2 if pts[0][1] in (66, 30) else st)
        pil(b, F - 0.16, F + 0.1, [(s * x, z) for x, z in ((0, 0), (33, 0), (33, 15), (0, 15))], st)
        T = lambda pts, y0=-0.13, y1=0.0: pil(b, F + y0, F + y1, [(s * x, z) for x, z in pts], gold)
        T(((0, 14), (11, 14), (11, 23), (0, 23)), -0.2); T(((0, 23), (5, 23), (5, 34), (0, 34))); T(((0, 54), (4.5, 54), (4.5, 76), (0, 76)))
        T(((8, 44), (9, 54), (24, 51), (21, 41))); T(((15.5, 52), (24, 51), (22, 71), (15, 70))); T(((11.5, 69), (25, 71), (18.5, 78), (15, 86))); T(((0, 74), (8.5, 74), (3, 86), (0, 95)))
        H, I = [(0, 64), (13, 45), (0, 26)], [(0, 55), (7, 45), (0, 35)]
        for i in (0, 1): pil(b, F - 0.17, F, [(s * x, z) for x, z in (H[i], H[i + 1], I[i + 1], I[i])], gold)
        for i, z in enumerate((55, 35)): bp.hexa(b, [V((0, F, z / 100)), V((s * 0.07, F, 0.45)), V((0, F, 0.45)), V((0, F, 0.452))], [V((0, F - 0.14, z / 100)), V((s * 0.07, F - 0.14, 0.45)), V((0, F - 0.2, 0.45)), V((0, F - 0.2, 0.452))], cry[(i + (s < 0)) % 3])
    # rocks, corals
    def rock(x, y, z, r, h, m): b.prism(5, r, h, (x, y, z), m, (rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(0, 72)), top_radius=r * 0.62)
    def branch(c, k, a, lean):
        q = Part(f"{name}_Coral{len(out['corals']) + 1}_Pedestal", pivot=c); u = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); f = lambda x, z: c + u * x * k + up * z * k; w = 0.05 * k; nn = up.cross(u)
        def bm(p0, p1, w0=w):
            A, B = f(*p0), f(*p1); v = (B - A).normalized(); x = v.cross(nn); r = lambda o: [o + x * i * w0 / 2 + nn * j * w0 / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(q, r(A), r(B), coral)
        bm((0, -0.02), (0.0, 0.16), w * 1.5); bm((0, 0.12), (-0.05, 0.28), w * 1.25); bm((0, 0.13), (0.06, 0.3), w * 1.2); bm((-0.01, 0.1), (-0.13, 0.17)); bm((0.01, 0.1), (0.14, 0.18))
        for x, z in ((-0.14, 0.2), (0.15, 0.21), (-0.09, 0.33), (0.02, 0.35), (0.09, 0.33)): p = f(x, z); q.box((w * 1.4, w * 1.3, w * 1.45), p, coral, (0, 12 if x > 0 else -12, a))
        bm((-0.04, 0.27), (-0.09, 0.32)); bm((-0.02, 0.25), (0.02, 0.33), w * 0.9); bm((0.06, 0.29), (0.09, 0.32)); q.finish(); out["corals"].append((q, math.atan2(c.y, c.x)))
    for sx in (1, -1):
        for sy in (1, -1):
            for x, y, r, h in ((0.46, 0.98, 0.16, 0.18), (0.62, 0.84, 0.1, 0.11), (1.07, 0.58, 0.15, 0.17), (1.18, 0.4, 0.09, 0.1), (0.98, 0.78, 0.1, 0.1)): rock(sx * x, sy * y, Z - 0.02, r, h, st2 if r > 0.14 else st)
            branch(V((sx * 0.78, sy * 0.92, Z - 0.01)), 0.92, 0, 0)
            for d, r, w, h in ((56, 1.63, 0.24, 0.3), (64, 1.6, 0.24, 0.47), (72, 1.62, 0.22, 0.36), (60, 1.8, 0.24, 0.2), (70, 1.8, 0.22, 0.24), (79, 1.73, 0.2, 0.17), (50, 1.76, 0.2, 0.15)):
                p = er(d if sy < 0 else 180 - d) * r; b.box((w, w, h), (sx * p.x, p.y, h / 2), st if w > 0.22 else st2, (0, 0, rnd.uniform(-8, 8) + sx * -sy * -d), taper=0.88)
            p = er(52 if sy < 0 else 128) * 1.83; branch(V((sx * p.x, p.y, 0.1)), 1.15, sx * -sy * 52, 0)
    # rock pile with crystals
    for i in range(11): t = 2 * math.pi * i / 11; b.box((0.17, 0.13, 0.1), (0.33 * math.cos(t), 0.33 * math.sin(t), Z + 0.04), pick(), (0, 0, math.degrees(t) + 90 + rnd.uniform(-8, 8)))
    for i in range(7): t = 2 * math.pi * i / 7 + 0.25; b.box((0.19, 0.14, 0.17), (0.2 * math.cos(t), 0.2 * math.sin(t), Z + 0.08), pick(), (0, 0, math.degrees(t) + 90 + rnd.uniform(-8, 8)))
    for i, (x, y, tx, ty, r, h) in enumerate(((0, 0, 0, 0, 0.12, 0.7), (0.15, 0.03, 0.36, 0.03, 0.085, 0.42), (-0.15, 0.03, -0.36, 0.03, 0.085, 0.42), (0.08, 0.14, 0.18, 0.2, 0.06, 0.48), (-0.08, 0.14, -0.16, 0.2, 0.06, 0.46),
                                              (0.02, 0.17, 0.02, 0.34, 0.075, 0.36), (0.1, -0.12, 0.14, -0.2, 0.055, 0.3), (-0.11, -0.12, -0.15, -0.22, 0.05, 0.25), (0.01, -0.17, 0.0, -0.34, 0.05, 0.2))):
        c = V((x, y, Z + 0.05)); q = Part(f"{name}_PoolCrystal{i + 1}_Pedestal", pivot=c); bp.gem(q, c, V((tx - x, ty - y, h)), r, h, cry + cry[:2], waist=0.62); q.finish(); out["crystals"].append(q)
    b.finish(); g.finish(); out["base"] = b
    return out

def animate_trident_shrine(pl, ctrl, frames=180, hit=106, speed=26, bubbles=12, burst=26, seed=4, free=None):
    """Calm: glow breathes, crystals hover, corals sway, bubbles rise. At `hit` the crystal rock jumps and flashes, two light rings run over the floor,
    a burst of bubbles shoots up, post crystals jump from the front to the back. Extra parts are hidden inside the drum in the rest pose. Returns the timeline."""
    import blocky_parts as bp
    nm, R, L, rnd, V = pl["name"], pl["radius"], frames, random.Random(seed), Vector; Z = 0.78; mark = bpy.data.materials[f"{nm}_PedMark"]; cry = [bpy.data.materials[f"{nm}_Ped{k}"] for k in ("Cry2", "Cry")]; tl = {}
    assert hit > 24 and hit + speed + 40 <= L, "the pulse must start and end inside the loop"
    for k in range(2):                                                          # light rings, radius 1 -> scaled
        q = bk.Part(f"{nm}_Pulse{k + 1}_Pedestal", pivot=(0, 0, 0.6), outline=False, bevel=False); e = lambda a, r, h: V((r * math.cos(a), r * math.sin(a), h))
        for i in range(40): a, b = 2 * math.pi * i / 40, 2 * math.pi * (i + 0.82) / 40; w = (0.045, 0.025)[k]; bp.hexa(q, [e(a, 1 - w, 0.57), e(b, 1 - w, 0.57), e(b, 1, 0.57), e(a, 1, 0.57)], [e(a, 1 - w, 0.6), e(b, 1 - w, 0.6), e(b, 1, 0.6), e(a, 1, 0.6)], mark)
        q.finish(); a = hit + 9 * k; U = f"min(max((frame-{a})/{speed},0),1)"; tl[q.name] = (a, a + speed)
        for ax in (0, 1): bk._drv(q.obj, "scale", ax, f"{R * 0.22:.3f}+{R * 0.6:.3f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.6+{Z - 0.6 + 0.035:.3f}*smoothstep(0,0.12,{U})*(1-smoothstep(0.85,1,{U}))", ctrl)
    free = free or [(0.42 * R, 0.5 * R), (-0.42 * R, 0.5 * R), (0.0, 0.62 * R), (0.5 * R, 0.0), (-0.5 * R, 0.0), (0.0, -0.5 * R)]
    def cube(n, c, s, m): q = bk.Part(f"{nm}_{n}_Pedestal", pivot=c, outline=True, bevel=False); q.box((s, s, s), c, m, [rnd.uniform(0, 90) for _ in range(3)]); q.finish(); return q
    for i in range(bubbles):
        x, y = free[i % len(free)]; c = V((x + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.1, 0.1), 0.55)); q = cube(f"Bubble{i + 1:02d}", c, rnd.uniform(0.045, 0.085), cry[i % 2]); U = f"fmod((frame-1)/{L / 2}+{i * 5 % bubbles / bubbles:.4f},1)"
        bk._drv(q.obj, "location", 2, f"0.55+{rnd.uniform(1.0, 1.5):.3f}*{U}", ctrl); bk._drv(q.obj, "location", 0, f"{c.x:.4f}+0.05*sin(9*{U}+{i})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"(0.5+0.6*{U})*(1-smoothstep(0.85,1,{U}))", ctrl)
    for i in range(burst):
        t = 2.39996 * i; c = V((0.2 * math.cos(t), 0.2 * math.sin(t), 0.6)); q = cube(f"Burst{i + 1:02d}", c, rnd.uniform(0.05, 0.11), cry[i % 2]); a, T, e, h = hit + rnd.uniform(0, 6), rnd.uniform(26, 40), R * rnd.uniform(0.25, 0.6), rnd.uniform(0.7, 1.3)
        U = f"min(max((frame-{a:.1f})/{T:.1f},0),1)"; E = f"(1-pow(1-{U},2))"
        for ax, v in ((0, math.cos(t)), (1, math.sin(t))): bk._drv(q.obj, "location", ax, f"{c[ax]:.4f}+{e * v:.4f}*{E}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.6+{h:.3f}*{E}", ctrl); bk._drv(q.obj, "rotation_euler", i % 3, f"4*{U}", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"1-smoothstep(0.55,1,{U})", ctrl)
    for i, q in enumerate(pl["crystals"]): bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(hit - 24, 0), (hit - 4, -0.08), (hit + 4, 0.12), (hit + 16, 0.02), (hit + 34, 0)], ctrl, idle=(0.01, 2, 0.9 * i, L))
    for i, (q, t) in enumerate(pl["posts"]):
        d = math.degrees(abs((t + math.pi) % (2 * math.pi) - math.pi)); a = hit + speed * 0.6 + d / 12; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.13), (a + 11, 0.09), (a + 26, 0)], ctrl, idle=(0.008, 2, 0.8 * i, L))
    for i, (q, t) in enumerate(pl["corals"]):
        a = hit + speed * 0.7
        for ax, v in ((0, -math.sin(t)), (1, math.cos(t))): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(a, 0), (a + 7, 0.2 * v), (a + 17, -0.09 * v), (a + 40, 0)], ctrl, idle=(0.045, 2, 0.8 * i + ax, L))
    fl = lambda a, v: [(a - 4, 0), (a + 3, v), (a + 16, v * 0.6), (a + 44, 0)]
    for m, v, u, d in (("Mark", 1.0, 0.18, 4), ("Cry2", 0.6, 0.05, 0), ("Cry", 0.6, 0.2, 0), ("Cry3", 0.45, 0.2, 0)): glow_keys(bpy.data.materials[f"{nm}_Ped{m}"], fl(hit + d, v), ctrl, u, idle=(0.12, 3, 0, L))
    ld = bpy.data.lights.new(f"{nm}_ShrineLight", 'POINT'); ld.energy = 0.0; ld.color = (0.1, 0.7, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (0, -0.3, Z + 0.75)
    bk.drive_keys(ld, "energy", None, 0.0, [(hit - 3, 0), (hit + 4, 60), (hit + 18, 35), (hit + 46, 0)], ctrl)
    return tl

# ----------------------------------------------------------------------------- theme: frost shrine (Mammut)
FROST = dict(stone="#3C4166", stone2="#4F557F", wall="#2B2F50", gold="#E9A02A", coral="#A0149A")

def frost_shrine(name, radius, colors=None, seed=9):
    """Round drum that repeats every 90 degrees: 4 gold hexagons with a snowflake, 8 small + 4 large posts with crystals, 8 wave panels, gold bands,
    stone floor with a raised disc and a glow ring, 4 crystal clusters behind the hexagons, 8 corals beside the large posts. Floor height 0.86."""
    import blocky_parts as bp
    C = dict(FROST, **(colors or {})); rnd = random.Random(seed); R, Z = radius, 0.86; V = Vector; up = V((0, 0, 1))
    mk = lambda k, c, r=0.7: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, coral, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.32), mk("Coral", C["coral"], 0.5), mk("Ink", "#0A0C20", 0.9)
    def glow(k, col, e, base=(0.0, 0.03, 0.05)):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    mark, flake = glow("Mark", (0.03, 0.78, 1.0), 1.1), glow("Flake", (0.2, 0.85, 1.0), 1.25, (0.02, 0.1, 0.14)); cry = [glow("Cry2", (0.12, 0.95, 1.0), 0.85, (0.05, 0.5, 0.6)), glow("Cry", (0.0, 0.62, 0.95), 0.6, (0.005, 0.35, 0.5)), glow("Cry3", (0.0, 0.36, 0.8), 0.55, (0.0, 0.2, 0.38))]; cry = [cry[0], cry[1], cry[2], cry[1]]
    out = dict(name=name, radius=R, mark=mark, flake=flake, snow=mk("Snow", "#EAF6FF", 0.6), posts=[], crystals=[], corals=[], floor=Z)
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); et = lambda d: V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
    def wedge(q, a, b, r0, r1, z0, z1, mat, ch=0.0):
        f = lambda d, r, h: er(d) * r + up * h
        bp.hexa(q, [f(a, r0, z0), f(b, r0, z0), f(b, r1, z0), f(a, r1, z0)], [f(a, r0, z1), f(b, r0, z1), f(b, r1 - ch, z1), f(a, r1 - ch, z1)], mat)
    b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Print_Pedestal", outline=False, bevel=False); pick = lambda: st if rnd.random() < 0.62 else st2
    b.prism(48, R * 0.93, Z - 0.05, (0, 0, 0), ink)
    for i in range(32):
        a = 11.25 * i; wedge(b, a + 0.1, a + 11.15, R * 0.86, R * 0.955, 0.2, 0.68, wall); wedge(b, a + 0.1, a + 11.15, R * 0.84, R, 0.67, 0.83, gold, 0.02); wedge(b, a + 0.1, a + 11.15, R * 0.84, R, 0.07, 0.21, gold, 0.02); wedge(b, a + 0.1, a + 11.15, R * 0.84, R * 1.02, 0.0, 0.075, st)
    # floor: tiles in rings, raised disc with glow ring
    for r0, r1, n, o, h in ((0.0, 0.2, 8, 0, 0.0), (0.2, 0.4, 14, 9, 0.0), (0.4, 0.6, 22, 3, 0.0), (0.6, 0.73, 28, 0, 0.0), (0.73, 0.89, 34, 5, -0.04)):
        for i in range(n): a = o + 360 * i / n; e = 0.25 / max(r1, 0.2); wedge(b, a + e, a + 360 / n - e, max(R * r0 + 0.004, 0.012), R * r1 - 0.004, Z - 0.12, Z + h - rnd.uniform(0, 0.006), pick(), 0.008)
    for i in range(60): wedge(g, 6 * i, 6 * i + 6, R * 0.645, R * 0.69, Z - 0.05, Z + 0.006, mark)
    def obelisk(q, c, e, t, r, h):
        hx = lambda k, z: [c + (e * math.cos(a) + t * math.sin(a)) * k + up * z for a in [math.pi * j / 3 for j in range(6)]]; bp.loft(q, [hx(r * 0.94, -0.02), hx(r, h * 0.55), hx(0.005, h)], lambda j: cry[j % 4])
    # posts
    for d in range(0, 360, 90):
        for a, k in ((d + 45, 1.0), (d + 20.5, 0.7), (d - 20.5, 0.7)):
            e, t = er(a), et(a); bx = lambda r, z, sz, m, q=b: q.box(sz, e * r + up * z, m, (0, 0, a)); big = k == 1.0; w = 0.4 if big else 0.28; rr = R * 0.975; hi = 0.12 if big else 0.02
            bx(rr, 0.4, (w * 0.84, 0.22, 0.7), st2); bx(rr, 0.76 + hi / 2, (w, 0.3, 0.16 + hi), gold); bx(rr, 0.86 + hi, (w * 0.8, 0.25, 0.06), gold); bx(rr, 0.13, (w, 0.3, 0.17), st); bx(rr + 0.02, 0.135, (w * 0.72, 0.3, 0.11), gold); bx(rr + 0.01, 0.025, (w * 1.12, 0.33, 0.05), st)
            p = e * (rr + 0.112) + up * 0.44; h = 0.14 if big else 0.13; v = [p + t * x + up * y for x, y in ((-0.026, -h), (0.026, -h), (0.026, h), (-0.026, h))]; bp.hexa(g, [x - e * 0.02 for x in v], [x + e * 0.012 for x in v], mark)
            c = e * rr + up * (0.88 + hi); q = Part(f"{name}_Post{len(out['posts']) + 1:02d}_Pedestal", pivot=c); obelisk(q, c, e, t, 0.125 if big else 0.095, 0.42 if big else 0.3); q.finish(); out["posts"].append((q, math.radians(a)))
        # hexagon emblem
        e, t = er(d), et(d); rr = R * 1.0; F = lambda x, z, o: e * (rr + o) + t * x + up * (0.49 + z); H = lambda k: [(0, 0.5 * k), (0.4 * k, 0.24 * k), (0.4 * k, -0.22 * k), (0, -0.48 * k), (-0.4 * k, -0.22 * k), (-0.4 * k, 0.24 * k)]
        for i in range(6): j = (i + 1) % 6; O, I = H(1), H(0.72); k = [O[i], O[j], I[j], I[i]]; bp.hexa(b, [F(*x, -0.12) for x in k], [F(x[0] * 0.98, x[1] * 0.98, 0.13) for x in k], gold)
        bp.loft(b, [[F(*x, -0.12) for x in H(0.73)], [F(*x, 0.05) for x in H(0.73)]], wall); bp.snowflake(g, F(0, 0.01, 0.06), t, up, e, 0.265, flake, 0.04)
        # wave panels
        for a in (d + 32.2, d - 32.2):
            f = lambda x, y: er(a + math.degrees(x / R)) * (R * 0.963) + up * (0.44 + y); s = 1 if a > d else -1
            W = [(-0.22, 0.02), (-0.16, 0.07), (-0.09, 0.07), (0.0, 0.0), (0.08, -0.06), (0.15, -0.06), (0.22, 0.0)]
            for (x0, y0), (x1, y1) in zip(W, W[1:]): A, B = f(s * x0, y0), f(s * x1, y1); n = er(a); bp.bar(g, A, B, n, 0.05, 0.03, mark)
            for x, y in ((-0.07, -0.06), (0.07, 0.07)): p = f(s * x, y); n = er(a); h = [p + et(a) * (0.024 * math.cos(i * math.pi / 3)) + up * (0.024 * math.sin(i * math.pi / 3)) for i in range(6)]; bp.loft(g, [[x - n * 0.02 for x in h], [x + n * 0.016 for x in h]], mark)
        # crystal cluster behind the emblem
        for x, o, r, h, ln in ((0, 0, 0.14, 0.52, 0), (0.18, 0.03, 0.1, 0.34, 0.05), (-0.18, 0.03, 0.1, 0.34, -0.05), (0.32, 0.05, 0.065, 0.18, 0.05), (-0.32, 0.05, 0.065, 0.18, -0.05)):
            c = e * (R * 0.8 + o) + t * x + up * (Z - 0.05); q = Part(f"{name}_PoolCrystal{len(out['crystals']) + 1:02d}_Pedestal", pivot=c); bp.gem(q, c, t * ln + up * h, r, h, cry + cry[:2], waist=0.55); q.finish(); out["crystals"].append(q)
        for x in (-0.36, -0.25, -0.1, 0.1, 0.25, 0.36): c = e * (R * 0.8 - 0.1) + t * x; b.box((0.13, 0.11, 0.09), c + up * Z, pick(), (0, 0, d + rnd.uniform(-15, 15)))
    # corals beside the large posts
    def branch(c, k, a):
        q = Part(f"{name}_Coral{len(out['corals']) + 1}_Pedestal", pivot=c); u = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); nn = up.cross(u); f = lambda x, z: c + u * x * k + up * z * k; w = 0.07 * k
        def bm(p0, p1, w0=w): A, B = f(*p0), f(*p1); v = (B - A).normalized(); x = v.cross(nn); r = lambda o: [o + x * i * w0 / 2 + nn * j * w0 / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bp.hexa(q, r(A), r(B), coral)
        bm((0, -0.03), (0, 0.4), w * 1.15); bm((0, 0.14), (-0.15, 0.14)); bm((-0.15, 0.11), (-0.15, 0.27)); bm((0, 0.19), (0.16, 0.19)); bm((0.16, 0.16), (0.16, 0.31)); bm((-0.02, 0.1), (0.0, 0.12))
        for x, z in ((0, 0.43), (-0.15, 0.28), (0.16, 0.32)): q.box((w * 1.5, w * 1.5, w * 1.5), f(x, z), coral, (0, 0, a))
        q.finish(); out["corals"].append((q, math.atan2(c.y, c.x)))
    for d in range(45, 405, 90):
        for o, k in ((-15, 0.85), (15, 1.0)): p = er(d + o) * R * 0.815; branch(V((p.x, p.y, Z - 0.05)), k, d + o)
    b.finish(); g.finish(); out["base"] = b
    return out

def snow_puff(name, key, sources, start, ctrl, mat, n=20, spread=0.6, reach=1.2, seed=1, drop=0.5, stagger=9, size=(0.07, 0.16)):
    """One-shot cloud of small snow blocks: sources = [(world point, direction)]; scale 0 outside its life, so the rest pose stays clean."""
    rnd = random.Random(seed)
    for i in range(n):
        p, d = sources[i % len(sources)]; v = (d.normalized() + Vector([rnd.uniform(-1, 1) * spread for _ in range(3)])) * reach * rnd.uniform(0.55, 1.0); s = rnd.uniform(*size)
        q = Part(f"{name}_{key}{i + 1:02d}_Pedestal", pivot=p, bevel=False); q.box((s, s, s), p, mat, [rnd.uniform(0, 90) for _ in range(3)]); q.finish()
        a, T = start + rnd.uniform(0, stagger), rnd.uniform(22, 36); U = f"min(max((frame-{a:.1f})/{T:.1f},0),1)"; E = f"(1-pow(1-{U},2))"
        for ax in range(3): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+{v[ax]:.4f}*{E}" + (f"-{drop:.2f}*{U}*{U}" if ax == 2 else ""), ctrl); bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.15,{U})*(1-smoothstep(0.5,1,{U}))", ctrl)
        bk._drv(q.obj, "rotation_euler", i % 3, f"3*{U}", ctrl)

def animate_frost_shrine(pl, ctrl, frames=180, hit=104, feet=(), speed=24, flakes=26, seed=6):
    """Calm: snow falls, glow breathes, corals sway. At `hit` (stamp) two light rings run over the floor, ice spikes shoot up from the front to the back,
    post crystals jump, snow flies up at `feet` = [(point, direction)]. Extra parts are hidden in the drum or scaled to 0. Returns the timeline."""
    import blocky_parts as bp
    nm, R, L, Z, rnd, V = pl["name"], pl["radius"], frames, pl["floor"], random.Random(seed), Vector; cry = [bpy.data.materials[f"{nm}_Ped{k}"] for k in ("Cry2", "Cry", "Cry3", "Cry")]; tl = {}
    assert hit > 24 and hit + speed + 48 <= L, "the reaction must start and end inside the loop"
    for k in range(2):
        q = Part(f"{nm}_Pulse{k + 1}_Pedestal", pivot=(0, 0, 0.6), outline=False, bevel=False); e = lambda a, r, h: V((r * math.cos(a), r * math.sin(a), h)); w = (0.05, 0.028)[k]
        for i in range(48): a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 0.85) / 48; bp.hexa(q, [e(a, 1 - w, 0.57), e(b, 1 - w, 0.57), e(b, 1, 0.57), e(a, 1, 0.57)], [e(a, 1 - w, 0.6), e(b, 1 - w, 0.6), e(b, 1, 0.6), e(a, 1, 0.6)], pl["mark"])
        q.finish(); a = hit + 9 * k; U = f"min(max((frame-{a})/{speed},0),1)"; tl[q.name] = (a, a + speed)
        for ax in (0, 1): bk._drv(q.obj, "scale", ax, f"{R * 0.2:.3f}+{R * 0.64:.3f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.6+{Z - 0.6 + 0.02:.3f}*smoothstep(0,0.1,{U})*(1-smoothstep(0.88,1,{U}))", ctrl)
    for i, d in enumerate([x + o for x in range(0, 360, 90) for o in (-29, -20.5, 20.5, 29)]):                     # ice spikes
        t = math.radians(d); e = V((math.sin(t), -math.cos(t), 0)); h = rnd.uniform(0.5, 0.68); p = e * (R * 0.8) + V((0, 0, Z - h - 0.14)); q = Part(f"{nm}_Spike{i + 1:02d}_Pedestal", pivot=p)
        bp.gem(q, p, e * 0.06 + V((0, 0, h)), 0.12, h, cry + cry[:2], waist=0.5); q.finish(); a = hit + 3 + abs((d + 180) % 360 - 180) / 9; tl[q.name] = (a, a + 46)
        bk.drive_keys(q.obj, "location", 2, p.z, [(a, 0), (a + 5, h + 0.16), (a + 10, h + 0.06), (a + 24, h + 0.06), (a + 46, 0)], ctrl)
    for i in range(flakes):                                                                                        # falling snow: flat hexagons round the figure
        t, rr = 2.39996 * i, R * rnd.uniform(0.75, 1.25); p = V((rr * math.cos(t), rr * math.sin(t), Z)); s = rnd.uniform(0.035, 0.06); q = Part(f"{nm}_Flake{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False)
        hx = lambda z: [p + V((s * math.cos(math.pi * j / 3), s * math.sin(math.pi * j / 3), z)) for j in range(6)]; bp.loft(q, [hx(-0.01), hx(0.01)], pl["snow"]); q.finish()
        U = f"fmod((frame-1)/{L / (1 + i % 2):g}+{i * 7 % flakes / flakes:.4f},1)"; n = 2 + i % 2; bk._drv(q.obj, "location", 2, f"{Z + 4.6:.3f}-4.55*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.16*sin({6.2832 * n:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl); bk._drv(q.obj, "rotation_euler", ax, f"{0.6 + ax}+{6.2832 * (1 + ax):.4f}*{U}", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.92,1,{U}))", ctrl)
    if feet: snow_puff(nm, "Puff", feet, hit - 1, ctrl, pl["snow"], n=32, spread=0.75, reach=1.25, seed=seed + 1, drop=0.35)
    for i, q in enumerate(pl["crystals"]): a = hit + 4 + (0, 6, 12, 6)[i // 5 % 4]; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.13), (a + 12, 0.04), (a + 30, 0)], ctrl, idle=(0.008, 2, 0.9 * i, L))
    for i, (q, t) in enumerate(pl["posts"]): d = math.degrees(abs((t + math.pi) % (2 * math.pi) - math.pi)); a = hit + speed * 0.5 + d / 11; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.13), (a + 11, 0.08), (a + 26, 0)], ctrl)
    for i, q in enumerate(pl["corals"]):
        for ax in (0, 1): v = (1, -1)[(i + ax) % 2]; bk.drive_keys((q[0] if isinstance(q, tuple) else q).obj, "rotation_euler", ax, 0.0, [(hit + 4, 0), (hit + 10, 0.16 * v), (hit + 20, -0.08 * v), (hit + 42, 0)], ctrl, idle=(0.035, 2, 0.8 * i + ax, L))
    fl = lambda a, v: [(a - 3, 0), (a + 3, v), (a + 16, v * 0.6), (a + 46, 0)]
    for m, v, u, d in (("Mark", 1.2, 0.15, 3), ("Flake", 1.4, 0.12, 0), ("Cry2", 0.5, 0.04, 0), ("Cry", 0.5, 0.18, 0), ("Cry3", 0.4, 0.18, 0)): glow_keys(bpy.data.materials[f"{nm}_Ped{m}"], fl(hit + d, v), ctrl, u, idle=(0.12, 3, 0, L))
    ld = bpy.data.lights.new(f"{nm}_ShrineLight", 'POINT'); ld.energy = 0.0; ld.color = (0.2, 0.75, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (0, -R * 0.85, Z + 0.6)
    bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 3, 60), (hit + 18, 30), (hit + 46, 0)], ctrl)
    return tl

# ----------------------------------------------------------------------------- theme: lava shrine (Hummerkoenig)
VOLCANO = dict(stone="#64494F", stone2="#523A42", wall="#41292F", gold="#F0A012", floor="#8E1E28", floor2="#A82833")

def lava_shrine(name, radius, colors=None, seed=12):
    """Round drum of volcanic rock that repeats every 90 degrees: 4 gold octagons with a trident, 8 lava falls between rock pillars, lava moat and
    raised disc on the floor, stepped foot with 8 small red crystals and 4 x 2 big fire crystal clusters on the diagonals. Floor height 0.80.
    radius = drum; the foot reaches radius * 1.34."""
    import blocky_parts as bp
    C = dict(VOLCANO, **(colors or {})); rnd = random.Random(seed); R, Z = radius, 0.8; V = Vector; up = V((0, 0, 1))
    mk = lambda k, c, r=0.7: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, fl, fl2, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.32), mk("Floor", C["floor"]), mk("Floor2", C["floor2"]), mk("Ink", "#12080B", 0.9)
    def glow(k, col, e, base):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    lava, hot, mark = glow("Lava", (1.0, 0.17, 0.0), 0.95, (0.08, 0.01, 0.0)), glow("Hot", (1.0, 0.43, 0.0), 1.0, (0.1, 0.03, 0.0)), glow("Mark", (1.0, 0.13, 0.0), 1.0, (0.05, 0.006, 0.0))
    cy, co, cr, gm = glow("CryY", (1.0, 0.42, 0.0), 0.7, (0.5, 0.16, 0.0)), glow("CryO", (1.0, 0.17, 0.0), 0.6, (0.5, 0.08, 0.0)), glow("CryR", (1.0, 0.045, 0.005), 0.5, (0.5, 0.03, 0.005)), glow("CryD", (0.95, 0.03, 0.012), 0.45, (0.5, 0.015, 0.008))
    out = dict(name=name, radius=R, lava=lava, hot=hot, mark=mark, cry=(cy, co, cr, gm), falls=[], crystals=[], floor=Z)
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); et = lambda d: V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0))
    def wedge(q, a, b, r0, r1, z0, z1, mat, ch=0.0, z2=None):
        f = lambda d, r, h: er(d) * r + up * h; z2 = z1 if z2 is None else z2
        bp.hexa(q, [f(a, r0, z0), f(b, r0, z0), f(b, r1, z0), f(a, r1, z0)], [f(a, r0, z1), f(b, r0, z1), f(b, r1 - ch, z2), f(a, r1 - ch, z2)], mat)
    def crystal(c, d, r, h, small=False):
        q = Part(f"{name}_PoolCrystal{len(out['crystals']) + 1:02d}_Pedestal", pivot=c); d = V(d).normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))).normalized(); u = d.cross(s)
        ring = lambda t, k: [c + d * h * t + (s * math.cos(x) + u * math.sin(x)) * r * k for x in [math.pi * (i + 0.5) / 3 for i in range(6)]]; m = (co, cr, gm, cr) if small else (cy, co, co, cr)
        bp.loft(q, [ring(-0.1, 0.72), ring(0.28, 0.9)], lambda j: m[0] if j % 3 else m[1]); bp.loft(q, [ring(0.28, 0.9), ring(0.55, 1.0)], lambda j: m[0] if j % 3 == 1 else m[1]); bp.loft(q, [ring(0.55, 1.0), ring(1.0, 0.03)], lambda j: m[2] if j % 2 else m[3]); q.finish(); out["crystals"].append(q)
    b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Print_Pedestal", outline=False, bevel=False); pick = lambda: st if rnd.random() < 0.6 else st2
    b.prism(48, R * 0.93, Z - 0.1, (0, 0, 0), ink)
    # floor: raised disc, moat, rim of big blocks with lava gaps
    for r0, r1, n, o, h, m in ((0.0, 0.13, 6, 0, 0.0, fl2), (0.13, 0.28, 12, 8, 0.0, fl), (0.28, 0.4, 16, 0, 0.0, fl2), (0.4, 0.53, 20, 6, 0.0, None)):
        for i in range(n): a = o + 360 * i / n; e = 0.28 / max(r1, 0.2); wedge(b, a + e, a + 360 / n - e, max(R * r0 + 0.004, 0.012), R * r1 - 0.004, Z - 0.14, Z + h - rnd.uniform(0, 0.006), m or pick(), 0.01)
    for i in range(48): wedge(g, 7.5 * i, 7.5 * i + 7.5, R * 0.52, R * 0.97, Z - 0.16, Z - 0.075, lava)
    for i in range(16): a = 22.5 * i + rnd.uniform(-5, 5); wedge(g, a, a + rnd.uniform(8, 14), R * 0.56, R * 0.615, Z - 0.09, Z - 0.068, hot)
    for i in range(16): a = 22.5 * i + 11.25; wedge(g, a - 1.0, a + 1.0, R * 0.4, R * 0.415, Z - 0.05, Z + 0.004, mark)
    for r in (0.275,):
        for i in range(48): wedge(g, 7.5 * i, 7.5 * i + 7.5, R * r - 0.01, R * r + 0.01, Z - 0.05, Z + 0.003, mark)
    F0 = 33.0                                                                                              # angle of the lava falls next to an emblem
    for i in range(28):
        a = 360 / 28 * i; e = 0.5; wedge(b, a + e, a + 360 / 28 - e, R * 0.645, R * 0.795, Z - 0.2, Z - rnd.uniform(0, 0.006), pick(), 0.012)
    falls = [d + s * F0 for d in (0, 90, 180, 270) for s in (1, -1)]
    edges = sorted((f % 360) for f in falls); spans = []
    for i, f in enumerate(edges): n = edges[(i + 1) % 8] + (360 if i == 7 else 0); spans.append((f + 5.2, n - 5.2))
    for a0, a1 in spans:
        n = 5 if a1 - a0 > 30 else 1; k = (a1 - a0) / n
        for i in range(n): wedge(b, a0 + k * i + 0.3, a0 + k * (i + 1) - 0.3, R * 0.8, R * (1.0 if n > 1 else 1.0) + rnd.uniform(0, 0.02), Z - 0.17, Z - rnd.uniform(0, 0.008), pick(), 0.02)
        n = max(2, round((a1 - a0) / 9)); k = (a1 - a0) / n
        for j, (z0, z1) in enumerate(((0.02, 0.36), (0.36, 0.63))):
            for i in range(n): wedge(b, a0 + k * i + 0.15, a0 + k * (i + 1) - 0.15, R * 0.84, R * 0.955, z0 + 0.004, z1 - 0.004, wall if (i + j) % 2 else st2)
    # lava falls between pillars
    for f in falls:
        q = Part(f"{name}_Fall{len(out['falls']) + 1}_Pedestal", pivot=er(f) * R + up * Z, outline=False, bevel=False); e, t = er(f), et(f); S = [(0.78, Z - 0.06, 0.135), (0.94, Z - 0.055, 0.135), (1.0, Z - 0.11, 0.13), (1.02, 0.5, 0.13), (1.035, 0.2, 0.14), (1.08, 0.06, 0.17), (1.2, 0.03, 0.2), (1.3, 0.015, 0.12)]
        row = lambda s, o=0.0, k=1.0, x=0.0: [e * (R * s[0] + o) + up * (s[1] + o * 0.6) + t * ((w + x) * s[2] * k) for w in (-1, 1)]
        for s0, s1 in zip(S, S[1:]):
            bp.hexa(q, [*row(s0, -0.05), *row(s1, -0.05)[::-1]], [*row(s0), *row(s1)[::-1]], lava)
            for x, k in ((-1.4, 0.3), (0.5, 0.34), (2.6, 0.2)): bp.hexa(q, [*row(s0, 0.0, k, x), *row(s1, 0.0, k, x)[::-1]], [*row(s0, 0.012, k, x), *row(s1, 0.012, k, x)[::-1]], hot)
        q.finish(); out["falls"].append((q, math.radians(f)))
        for s in (1, -1): c = e * R * 0.965 + t * (s * 0.205); b.box((0.12, 0.25, 0.66), c + up * 0.33, st, (0, 0, f), taper=0.95); b.box((0.155, 0.3, 0.13), c + up * 0.7, st2 if s > 0 else st, (0, 0, f + s * 3))
    # stepped foot
    for d in (0, 90, 180, 270):
        for i, (a, w) in enumerate(((-18.5, 7.5), (-9.2, 8.5), (0, 7.5), (9.2, 8.5), (18.5, 7.5))): wedge(b, d + a - w / 2 - 0.6, d + a + w / 2 + 0.6, R * 0.9, R * 1.16 + 0.02 * (i % 2), 0.0, 0.25 - 0.06 * (i == 2), pick(), 0.025)
        for a in (40.6, 49.4): wedge(b, d + a - 4.1, d + a + 4.1, R * 0.9, R * 1.34, 0.0, 0.26, pick(), 0.03)
        for a in (41.0, 49.0): wedge(b, d + a - 3.7, d + a + 3.7, R * 0.9, R * 1.15, 0.26, 0.47, pick(), 0.025)
        wedge(g, d + 38.5, d + 51.5, R * 1.1, R * 1.2, 0.2, 0.275, lava); wedge(g, d + 41, d + 47, R * 1.15, R * 1.185, 0.24, 0.285, hot)
        # crystal clusters: big one on the upper step, small one on the lower step, red ones beside the emblem
        e, t = er(d + 45), et(d + 45); K = 1.0 if d in (90, 180) else 0.8
        for x, o, r, h, lx, lo in ((0, 0, 0.1, 0.46, 0, 0.1), (0.14, 0.03, 0.08, 0.32, 0.3, 0.15), (-0.14, 0.02, 0.08, 0.34, -0.3, 0.15), (0.05, 0.11, 0.06, 0.2, 0.1, 0.5), (-0.08, 0.11, 0.05, 0.16, -0.2, 0.5)): crystal(e * (R * 1.04 + o) + t * x + up * 0.45, up + t * lx + e * lo, r * K, h * K)
        for x, o, r, h, lx in ((0.18, 0, 0.065, 0.26, 0.35), (0.1, 0.05, 0.05, 0.17, 0.0), (-0.2, 0.02, 0.055, 0.19, -0.35)): crystal(e * (R * 1.25 + o) + t * x + up * 0.25, up + t * lx + e * 0.15, r, h)
        for s in (1, -1):
            e, t = er(d + s * 19.5), et(d + s * 19.5)
            for x, o, r, h, lx in ((0, 0, 0.065, 0.27, 0), (0.095, 0.02, 0.05, 0.18, 0.4), (-0.095, 0.02, 0.05, 0.18, -0.4), (0.03, 0.07, 0.035, 0.1, 0.2)): crystal(e * (R * 1.05 + o) + t * x + up * 0.24, up + t * lx + e * 0.1, r, h, True)
            f = lambda a, z: er(d + s * a) * (R * 0.958) + up * z
            for p in (((14, 0.5), (16, 0.55), (18, 0.48), (20, 0.53)), ((21.5, 0.46), (23.5, 0.55), (25.5, 0.5))):
                for x, y in zip(p, p[1:]): bp.bar(g, f(*x), f(*y), er(d + s * (x[0] + y[0]) / 2), 0.026, 0.03, mark)
        # gold octagon with trident
        e, t = er(d), et(d); rr = R * 1.02; F = lambda x, z, o: e * (rr + o) + t * x + up * (0.43 + z); H = lambda k: [(0.37 * k / 0.924 * math.cos(math.radians(22.5 + 45 * i)), 0.37 * k / 0.924 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        for i in range(8): j = (i + 1) % 8; O, I = H(1), H(0.78); k = [O[i], O[j], I[j], I[i]]; bp.hexa(b, [F(*x, -0.15) for x in k], [F(x[0] * 0.98, x[1] * 0.98, 0.15) for x in k], gold)
        bp.loft(b, [[F(*x, -0.15) for x in H(0.79)], [F(*x, 0.1) for x in H(0.79)]], wall)
        T = lambda pts, o=0.15: bp.hexa(b, [F(x / 100, z / 100, 0.06) for x, z in pts], [F(x / 100, z / 100, o) for x, z in pts], gold)
        T(((-2.2, -17), (2.2, -17), (2.2, 10), (-2.2, 10))); T(((0, -25), (6, -17), (0, -10), (-6, -17)), 0.17); T(((-6, 9), (6, 9), (0.4, 24), (-0.4, 24)), 0.165)
        for s in (1, -1): T(((s * 1.5, -11), (s * 12, -11), (s * 17, -5), (s * 1.5, -6))); T(((s * 12.2, -10.5), (s * 17.2, -5), (s * 17, 6), (s * 12.8, 6))); T(((s * 9.5, 5), (s * 20.5, 5), (s * 15.4, 17), (s * 14.6, 17)), 0.165)
    b.finish(); g.finish(); out["base"] = b
    return out

def animate_lava_shrine(pl, ctrl, frames=180, hit=104, impacts=(), speed=24, seed=8):
    """Calm: lava blocks flow down the 8 falls, blobs bubble in the moat, embers rise. At `hit` two light rings run over the floor, lava spurts from the
    moat and at `impacts` = [(point, direction)], crystals jump from the front to the back, the fields behind the tridents light up. Returns the timeline."""
    import blocky_parts as bp
    nm, R, L, Z, rnd, V = pl["name"], pl["radius"], frames, pl["floor"], random.Random(seed), Vector; tl = {}
    assert hit > 24 and hit + speed + 48 <= L, "the reaction must start and end inside the loop"
    F = ((0.0, 0.8, Z - 0.03), (0.2, 0.99, Z - 0.07), (0.66, 1.035, 0.2), (0.82, 1.09, 0.06), (1.0, 1.27, 0.0))                              # flow path: share of the time, radius / R, height
    for f, (fall, t) in enumerate(pl["falls"]):
        e, s = V((math.sin(t), -math.cos(t), 0)), V((math.cos(t), math.sin(t), 0))
        for i in range(6):
            w = rnd.uniform(0.05, 0.09); x = (-0.085, 0.07, -0.02, 0.09, -0.06, 0.02)[i]; p = e * (R * 0.8) + s * x + V((0, 0, Z)); q = Part(f"{nm}_Flow{f + 1}{i + 1}_Pedestal", pivot=p, outline=False, bevel=False)
            q.box((w, 0.055, w * 1.5), p, pl["hot"], (0, 0, math.degrees(t))); q.finish(); U = f"fmod((frame-1)/{L / 3:g}+{(i + 0.37 * (f % 3)) / 6:.3f},1)"
            lin = lambda k, m, o: f"{F[0][k] * m + o:.3f}" + "".join(f"{(b[k] - a[k]) * m:+.3f}*min(max(({U}-{a[0]:g})/{b[0] - a[0]:.2g},0),1)" for a, b in zip(F, F[1:]) if abs((b[k] - a[k]) * m) > 0.03)
            for ax in range(3):
                ex = lin(1, R * e[ax], s[ax] * x) if ax < 2 else lin(2, 1.0, 0.0); assert len(ex) < 256, len(ex); bk._drv(q.obj, "location", ax, ex, ctrl); bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.86,1,{U}))", ctrl)
    for i in range(16):                                                                                    # bubbles in the moat
        t = math.radians(22.5 * i + rnd.uniform(-6, 6)); r = R * rnd.uniform(0.565, 0.61); w = rnd.uniform(0.07, 0.12); p = V((r * math.sin(t), -r * math.cos(t), Z - 0.13)); q = Part(f"{nm}_Blob{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False)
        q.box((w, w, 0.1), p, pl["hot"] if i % 2 else pl["lava"], (0, 0, rnd.uniform(0, 90))); q.finish(); a = hit + 2 + abs(math.degrees((t + math.pi) % (2 * math.pi) - math.pi)) / 12
        bk.drive_keys(q.obj, "location", 2, p.z, [(a - 2, 0), (a + 4, 0.16), (a + 12, 0.0)], ctrl, idle=(0.045, 2 + i % 3, 2.4 * i, L))
    for i in range(22):                                                                                    # embers
        t = 2.39996 * i; r = R * rnd.uniform(0.6, 1.2); p = V((r * math.cos(t), r * math.sin(t), 0.5)); s = rnd.uniform(0.028, 0.05); q = Part(f"{nm}_Ember{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False); q.box((s, s, s), p, pl["hot"] if i % 3 else pl["lava"], (30, 20, i * 40)); q.finish()
        U = f"fmod((frame-1)/{L / (1 + i % 2):g}+{i * 7 % 22 / 22:.4f},1)"; bk._drv(q.obj, "location", 2, f"0.55+{rnd.uniform(2.6, 3.8):.3f}*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.13*sin({6.2832 * (2 + i % 2):.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl); bk._drv(q.obj, "rotation_euler", ax, f"{6.2832 * (1 + ax):.4f}*{U}", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.1,{U})*(1-smoothstep(0.55,1,{U}))", ctrl)
    for k in range(2):                                                                                     # light rings
        q = Part(f"{nm}_Pulse{k + 1}_Pedestal", pivot=(0, 0, 0.6), outline=False, bevel=False); e = lambda a, r, h: V((r * math.cos(a), r * math.sin(a), h)); w = (0.06, 0.032)[k]
        for i in range(48): a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 0.85) / 48; bp.hexa(q, [e(a, 1 - w, 0.57), e(b, 1 - w, 0.57), e(b, 1, 0.57), e(a, 1, 0.57)], [e(a, 1 - w, 0.6), e(b, 1 - w, 0.6), e(b, 1, 0.6), e(a, 1, 0.6)], pl["hot"])
        q.finish(); a = hit + 9 * k; U = f"min(max((frame-{a})/{speed},0),1)"; tl[q.name] = (a, a + speed)
        for ax in (0, 1): bk._drv(q.obj, "scale", ax, f"{R * 0.15:.3f}+{R * 0.8:.3f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.6+{Z - 0.6 + 0.02:.3f}*smoothstep(0,0.1,{U})*(1-smoothstep(0.88,1,{U}))", ctrl)
    up = [(V((R * 0.59 * math.sin(a), -R * 0.59 * math.cos(a), Z - 0.1)), V((0.35 * math.sin(a), -0.35 * math.cos(a), 1))) for a in [math.radians(x) for x in (45, -45, 135, -135, 100, -100, 160, -160)]]
    snow_puff(nm, "SpurtA", up, hit + 2, ctrl, pl["hot"], n=32, spread=0.22, reach=1.35, seed=seed, drop=1.0, stagger=12); snow_puff(nm, "SpurtB", up, hit + 2, ctrl, pl["lava"], n=32, spread=0.3, reach=1.15, seed=seed + 1, drop=0.95, stagger=14)
    if impacts: snow_puff(nm, "ImpactA", impacts, hit - 1, ctrl, pl["hot"], n=24, spread=0.7, reach=0.95, seed=seed + 2, drop=0.5, stagger=4); snow_puff(nm, "ImpactB", impacts, hit - 1, ctrl, pl["lava"], n=18, spread=0.8, reach=0.85, seed=seed + 3, drop=0.5, stagger=5)
    for i, q in enumerate(pl["crystals"]):
        a = hit + 2 + abs(math.degrees(math.atan2(q.obj.location[0], -q.obj.location[1]))) / 9; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.12), (a + 12, 0.04), (a + 28, 0)], ctrl)
    em = bk.glow_mat(f"{nm}_PedEmblem", (1.0, 0.07, 0.0), 0.0); bk._principled(em).inputs["Base Color"].default_value = (*bk.hex2lin(VOLCANO["wall"])[:3], 1); q = Part(f"{nm}_Emblem_Pedestal", outline=False, bevel=False)
    for d in (0, 90, 180, 270):                                                                            # glowing field behind each trident
        a = math.radians(d); e, t = V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0)); O = [(0.31 * math.cos(math.radians(22.5 + 45 * i)), 0.31 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        bp.loft(q, [[e * (R * 1.02 + o) + t * x + V((0, 0, 0.43 + z)) for x, z in O] for o in (0.08, 0.106)], em)
    q.finish(); glow_keys(em, [(hit - 3, 0), (hit + 4, 0.85), (hit + 18, 0.6), (hit + 50, 0)], ctrl, 0.0)
    fl = lambda a, v: [(a - 3, 0), (a + 3, v), (a + 16, v * 0.6), (a + 46, 0)]
    for m, v, u, d in (("Mark", 1.0, 0.25, 2), ("Lava", 0.6, 0.12, 3), ("Hot", 0.5, 0.15, 3), ("CryY", 0.2, 0.15, 5), ("CryO", 0.14, 0.3, 5), ("CryR", 0.14, 0.3, 5), ("CryD", 0.14, 0.25, 5)): glow_keys(bpy.data.materials[f"{nm}_Ped{m}"], fl(hit + d, v), ctrl, u, idle=(0.07, 3, 0.5 * d, L))
    for i, (x, y) in enumerate(((0, -0.95), (0.9, 0.2), (-0.9, 0.2))):
        ld = bpy.data.lights.new(f"{nm}_ShrineLight{i + 1}", 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.35, 0.06); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (R * x, R * y, Z + 0.5)
        bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 3, 55), (hit + 18, 28), (hit + 46, 0)], ctrl)
    return tl

FOREST = dict(stone="#5A5560", stone2="#4B4751", wall="#3A3740", gold="#DF9F35", root="#75503F", root2="#5E3F33", moss="#7C9A38", moss2="#5E7A2A")

def forest_shrine(name, half, colors=None, seed=14):
    """Square stone altar with cut corners that repeats every 90 degrees: wide step, brick walls, overhanging rim, tiled floor, on every side a gold
    antler emblem with a violet gem and two forked roots, 4 x 5 violet crystals on the corners of the step, moss with drips. Floor height 0.82.
    half = half width of the rim; the step reaches half * 1.17. Returns roots, crystals, gem, cry, floor, base."""
    import blocky_parts as bp
    C = dict(FOREST, **(colors or {})); rnd = random.Random(seed); H, Z = half, 0.82; V = Vector; up = V((0, 0, 1))
    mk = lambda k, c, r=0.75: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, root, root2, ms, ms2, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.32), mk("Root", C["root"]), mk("Root2", C["root2"]), mk("Moss", C["moss"]), mk("Moss2", C["moss2"]), mk("Ink", "#100E13", 0.9)
    def glow(k, col, e, base):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    cl, cm, cd = glow("CryL", (0.56, 0.12, 1.0), 0.62, (0.5, 0.12, 0.8)), glow("CryM", (0.32, 0.03, 0.85), 0.42, (0.3, 0.04, 0.62)), glow("CryD", (0.16, 0.01, 0.5), 0.34, (0.16, 0.015, 0.36))
    gl = glow("GemL", (0.56, 0.12, 1.0), 0.7, (0.5, 0.12, 0.8)); gm = glow("GemM", (0.32, 0.03, 0.85), 0.5, (0.3, 0.04, 0.62))
    out = dict(name=name, half=H, moss=(ms, ms2), cry=(cl, cm, cd), gem=(gl, gm), crystals=[], roots=[], floor=Z)
    b = Part(f"{name}_Pedestal"); pick = lambda: st if rnd.random() < 0.62 else st2
    oct8 = lambda h, c: [V((x * h, y * (h - c), 0)) if i % 2 == 0 else V((x * (h - c), y * h, 0)) for i, (x, y) in enumerate(((1, -1), (1, -1)))]
    def poly(h, c): k = h - c; return [V(p) for p in ((-k, -h, 0), (k, -h, 0), (h, -k, 0), (h, k, 0), (k, h, 0), (-k, h, 0), (-h, k, 0), (-h, -k, 0))]
    def course(h0, h1, c0, c1, z0, z1, n, n2, mat, off=0.0, ch=0.018, h1b=None):
        """Ring of blocks between two cut squares: n blocks per long side, n2 per corner."""
        I, O = poly(h0, c0), poly(h1, c1); B = poly(h1b or h1, c1)
        for e in range(8):
            m = n if e % 2 == 0 else n2; cuts = [0.0] + [min(max((i + off * (e % 2 == 0)) / m + rnd.uniform(-0.12, 0.12) / m, 0.03), 0.97) for i in range(1, m)] + [1.0]; f = (e + 1) % 8
            for a, c in zip(cuts, cuts[1:]):
                P = lambda K, t: K[e] + (K[f] - K[e]) * t; g = (O[f] - O[e]).normalized() * 0.005; w = (O[e] + O[f]).normalized(); j = w * rnd.uniform(-0.008, 0.008); z = z1 - rnd.uniform(0, 0.008); q = [P(I, a) + g, P(I, c) - g, P(O, c) - g + j, P(O, a) + g + j]; t = [P(I, a) + g, P(I, c) - g, P(B, c) - g - w * ch + j, P(B, a) + g - w * ch + j]
                bp.hexa(b, [x + up * z0 for x in q], [x + up * z for x in t], mat())
    S = H * 1.17; bp.loft(b, [[p + up * z for p in poly(H * 0.93, 0.34)] for z in (0.02, Z - 0.05)], ink)
    course(H * 0.8, S, 0.3, 0.42, 0.0, 0.17, 7, 2, pick); course(H * 0.8, H * 0.95, 0.3, 0.36, 0.17, 0.4, 7, 2, lambda: wall if rnd.random() < 0.7 else st2, 0.0, 0.006); course(H * 0.8, H * 0.95, 0.3, 0.36, 0.4, 0.62, 6, 1, lambda: wall if rnd.random() < 0.7 else st2, 0.0, 0.006); course(H * 0.82, H, 0.3, 0.37, 0.62, Z, 8, 2, pick)
    # tiled floor, clipped to the cut corners
    R = H * 0.82; T = 9; w = 2 * R / T
    def clip(pts, n, d):
        o = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            a, c = n.dot(p) - d, n.dot(q) - d
            if a <= 0: o.append(p)
            if a * c < 0: o.append(p + (q - p) * (a / (a - c)))
        return o
    for i in range(T):
        for k in range(T):
            x, y = -R + w * i, -R + w * k; q = [V((x + 0.005, y + 0.005, 0)), V((x + w - 0.005, y + 0.005, 0)), V((x + w - 0.005, y + w - 0.005, 0)), V((x + 0.005, y + w - 0.005, 0))]
            for sx in (1, -1):
                for sy in (1, -1): q = clip(q, V((sx, sy, 0)), 2 * R - 0.3) if q else q
            if len(q) > 2: z = Z - 0.004 - rnd.uniform(0, 0.006); bp.loft(b, [[p + up * (Z - 0.12) for p in q], [p + up * z for p in q]], pick())
    tube_n = 6
    def branch(q, pts, mats):
        s = None; Rr = []
        for i, (c, r) in enumerate(pts):
            u = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); s = u.cross(V((0.3, 0.2, 1))) if s is None else s - u * s.dot(u); s = s.normalized(); v = s.cross(u); Rr.append([c + (s * math.cos(a) + v * math.sin(a)) * r for a in [2 * math.pi * (j + 0.5) / tube_n for j in range(tube_n)]])
        for i, (a, c) in enumerate(zip(Rr, Rr[1:])): bp.loft(q, [a, c], mats[i % 2])
    def crystal(c, d, r, h):
        q = Part(f"{name}_PoolCrystal{len(out['crystals']) + 1:02d}_Pedestal", pivot=c); d = V(d).normalized(); s = d.cross(V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))).normalized(); u = d.cross(s)
        ring = lambda t, k: [c + d * h * t + (s * math.cos(x) + u * math.sin(x)) * r * k for x in [math.pi * (i + 0.5) / 3 for i in range(6)]]
        bp.loft(q, [ring(-0.1, 0.72), ring(0.55, 1.0)], lambda j: (cd, cm, cm)[j % 3]); bp.loft(q, [ring(0.55, 1.0), ring(1.0, 0.03)], lambda j: (cm, cl, cl)[j % 3]); q.finish(); out["crystals"].append(q)
    for d in (0, 90, 180, 270):
        a = math.radians(d); e, t = V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0)); F = lambda x, r, z: t * x + e * r + up * z
        # centre panel + emblem (sheet pixels of the pedestal box, 0.0113 BU each)
        for x0, x1, z0, z1, m in ((-0.62, 0.0, 0.17, 0.42, st2), (0.0, 0.62, 0.17, 0.42, st2), (-0.62, 0.62, 0.425, 0.83, st2)): bp.hexa(b, [F(x0 + 0.004, H * 0.9, z0), F(x1 - 0.004, H * 0.9, z0), F(x1 - 0.004, H * 0.9, z1), F(x0 + 0.004, H * 0.9, z1)], [F(x0 + 0.004, H + 0.015, z0), F(x1 - 0.004, H + 0.015, z0), F(x1 - 0.004, H + 0.015, z1), F(x0 + 0.004, H + 0.015, z1)], m)
        K = 0.0113; E = lambda x, z, o: F(x * K, H + 0.015 + o, 0.46 + (808 - z) * K * 0.92); dm = lambda k, o, dz=0: [E(0, 808 - 27 * k + dz, o), E(20 * k, 808 + dz, o), E(0, 808 + 27 * k + dz, o), E(-20 * k, 808 + dz, o)]
        bp.hexa(b, [E(-8, 820, -0.02), E(8, 820, -0.02), E(0.5, 844, -0.02), E(-0.5, 844, -0.02)], [E(-8, 820, 0.05), E(8, 820, 0.05), E(0.5, 843, 0.03), E(-0.5, 843, 0.03)], gold)
        bp.loft(b, [dm(1, -0.02), dm(1, 0.05), dm(0.8, 0.075)], gold); g = Part(f"{name}_Gem{d // 90 + 1}_Pedestal", pivot=E(0, 808, 0.05)); bp.loft(g, [dm(0.62, 0.03), dm(0.58, 0.09), dm(0.04, 0.16)], lambda j: (gl, gm, cd, gm)[j]); g.finish()
        for s in (1, -1):
            for L in (((14, 806, 9), (30, 803, 8.5), (45, 797, 8), (51, 781, 2)), ((11, 800, 9), (26, 788, 8.5), (33, 777, 8), (27, 764, 2)), ((35, 783, 6), (40, 777, 5), (44, 769, 1.5))):
                for (x0, z0, w0), (x1, z1, w1) in zip(L, L[1:]):
                    u = V((x1 - x0, 0, z1 - z0)).normalized(); n = V((-u.z, 0, u.x)); Q = [(x0 + n.x * w0 / 2 - u.x, z0 + n.z * w0 / 2 - u.z), (x1 + n.x * w1 / 2 + u.x, z1 + n.z * w1 / 2 + u.z), (x1 - n.x * w1 / 2 + u.x, z1 - n.z * w1 / 2 + u.z), (x0 - n.x * w0 / 2 - u.x, z0 - n.z * w0 / 2 - u.z)]
                    c = (sum(x for x, _ in Q) / 4, sum(z for _, z in Q) / 4); bp.hexa(b, [E(s * x, z, -0.02) for x, z in Q], [E(s * (c[0] + (x - c[0]) * 0.86), c[1] + (z - c[1]) * 0.8, 0.055) for x, z in Q], gold)
            # roots: trunk comes out under the rim and forks onto the step
            q = Part(f"{name}_Root{len(out['roots']) + 1}_Pedestal", pivot=F(s * 0.78, H, 0.6)); X = lambda x, r, z: F(s * x, H + r, z)
            branch(q, [(X(0.74, -0.06, 0.64), 0.085), (X(0.76, 0.02, 0.5), 0.085), (X(0.88, 0.05, 0.37), 0.08), (X(1.06, 0.1, 0.3), 0.07), (X(1.2, 0.15, 0.2), 0.055), (X(1.3, 0.19, 0.16), 0.03)], (root, root2)); branch(q, [(X(0.82, 0.04, 0.42), 0.07), (X(0.72, 0.08, 0.31), 0.062), (X(0.56, 0.12, 0.25), 0.055), (X(0.42, 0.17, 0.17), 0.028)], (root2, root))
            branch(q, [(X(1.03, 0.1, 0.31), 0.055), (X(1.06, 0.15, 0.23), 0.05), (X(1.04, 0.2, 0.16), 0.028)], (root, root2)); branch(q, [(X(0.64, 0.11, 0.28), 0.045), (X(0.65, 0.17, 0.2), 0.04), (X(0.62, 0.21, 0.16), 0.022)], (root, root2)); q.finish(); out["roots"].append(q)
            # moss on the rim next to the corner + drips, moss on the step
            for x0, x1, r0, r1, h in ((0.84, 1.06, -0.28, 0.03, 0.035), (1.06, 1.29, -0.4, 0.035, 0.05)):
                bp.hexa(b, [F(s * x0, H + r0, Z - 0.03), F(s * x1, H + r0, Z - 0.03), F(s * x1, H + r1, Z - 0.03), F(s * x0, H + r1, Z - 0.03)], [F(s * x0, H + r0 + 0.02, Z + h), F(s * x1, H + r0 + 0.02, Z + h), F(s * x1, H + r1 - 0.015, Z + h), F(s * x0, H + r1 - 0.015, Z + h)], ms)
                n = 3
                for i in range(n):
                    a0, a1 = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; z = Z - rnd.choice((0.07, 0.15, 0.24, 0.36)); k = (a1 - a0) * 0.1; bp.hexa(b, [F(s * a0, H - 0.02, Z), F(s * a1, H - 0.02, Z), F(s * (a1 - k), H - 0.02, z), F(s * (a0 + k), H - 0.02, z)], [F(s * a0, H + r1 + 0.005, Z + 0.01), F(s * a1, H + r1 + 0.005, Z + 0.01), F(s * (a1 - k), H + 0.025, z), F(s * (a0 + k), H + 0.025, z)], ms if i % 2 else ms2)
            for i, (x0, x1, z) in enumerate(((0.6, 0.72, 0.07), (0.72, 0.86, 0.02), (0.86, 0.96, 0.1), (0.96, 1.06, 0.04))):
                bp.hexa(b, [F(s * x0, H + 0.03 + 0.03 * (i % 2), 0.15), F(s * x1, H + 0.03, 0.15), F(s * x1, S + 0.02, 0.15), F(s * x0, S + 0.02, 0.15)], [F(s * x0, H + 0.05 + 0.03 * (i % 2), 0.2), F(s * x1, H + 0.05, 0.2), F(s * x1, S + 0.005, 0.2), F(s * x0, S + 0.005, 0.2)], ms)
                bp.hexa(b, [F(s * x0, S - 0.03, 0.19), F(s * x1, S - 0.03, 0.19), F(s * (x1 - 0.03), S - 0.03, z), F(s * (x0 + 0.03), S - 0.03, z)], [F(s * x0, S + 0.022, 0.19), F(s * x1, S + 0.022, 0.19), F(s * (x1 - 0.03), S + 0.015, z), F(s * (x0 + 0.03), S + 0.015, z)], ms2 if i % 2 else ms)
        # corner: moss cap on the rim + 5 crystals on the step
        c, t2 = (e + t).normalized(), (t - e).normalized(); k = (H - 0.185) * math.sqrt(2); cf = lambda x, r, z: c * (k + r) + t2 * x + up * z
        bp.hexa(b, [cf(-0.27, -0.34, Z - 0.03), cf(0.27, -0.34, Z - 0.03), cf(0.27, 0.03, Z - 0.03), cf(-0.27, 0.03, Z - 0.03)], [cf(-0.25, -0.3, Z + 0.06), cf(0.25, -0.3, Z + 0.06), cf(0.26, 0.01, Z + 0.06), cf(-0.26, 0.01, Z + 0.06)], ms2)
        for i in range(5): x0 = -0.26 + 0.104 * i; z = Z - (0.1, 0.27, 0.14, 0.38, 0.2)[i]; bp.hexa(b, [cf(x0, -0.03, Z), cf(x0 + 0.104, -0.03, Z), cf(x0 + 0.094, -0.03, z), cf(x0 + 0.01, -0.03, z)], [cf(x0, 0.035, Z + 0.02), cf(x0 + 0.104, 0.035, Z + 0.02), cf(x0 + 0.094, 0.02, z), cf(x0 + 0.01, 0.02, z)], ms if i % 2 else ms2)
        for x, r, rr, h, lx, lo in ((0.1, 0.1, 0.105, 0.5, 0.1, 0.1), (-0.13, 0.09, 0.09, 0.42, -0.15, 0.1), (0.28, 0.1, 0.065, 0.26, 0.35, 0.1), (-0.3, 0.1, 0.06, 0.23, -0.35, 0.1), (-0.02, 0.21, 0.06, 0.22, 0.0, 0.3)): crystal(cf(x, r, 0.15), up + t2 * lx + c * lo, rr, h)
    b.finish(); out["base"] = b
    return out

def animate_forest_shrine(pl, ctrl, frames=180, hit=104, impacts=(), speed=24, seed=14):
    """Calm: fireflies rise, leaves drift down, gems and crystals breathe. At `hit` (stamp) two light rings run to the rim, crystal and leaf shoots grow out of the
    rim from the front to the back, a whirl of leaves spirals up round the figure, moss and sparks fly at `impacts` = [(point, direction)]. Returns the timeline."""
    import blocky_parts as bp
    nm, H, L, Z, rnd, V = pl["name"], pl["half"], frames, pl["floor"], random.Random(seed), Vector; tl = {}; (cl, cm, cd), (gl, gm), (ms, ms2) = pl["cry"], pl["gem"], pl["moss"]
    assert hit > 24 and hit + speed + 48 <= L, "the reaction must start and end inside the loop"
    fly = bk.glow_mat(f"{nm}_PedFly", (0.75, 1.0, 0.12), 1.6); bk._principled(fly).inputs['Base Color'].default_value = (0.3, 0.45, 0.04, 1); ring = bk.glow_mat(f"{nm}_PedRing", (0.6, 0.1, 1.0), 1.1); bk._principled(ring).inputs['Base Color'].default_value = (0.15, 0.02, 0.25, 1)
    out = lambda x, y: abs(math.degrees(math.atan2(x, -y)))                                                  # 0 = front, 180 = back
    lt = bk.stud_mat(f"{nm}_PedLeaf", bk.hex2lin("#A8C64A"), studs=False, rough=0.6)
    def leaf(key, p, s, m, m2):
        q = Part(f"{nm}_{key}_Pedestal", pivot=p, outline=False, bevel=False); o = [p + V(v) * s for v in ((0, -1, 0), (0.42, -0.1, 0.1), (0, 1, 0), (-0.42, -0.1, 0.1))]; a, b, c, d = o; mid = p + V((0, -0.1, -0.05)) * s; h = V((0, 0, 0.12 * s))
        bp.loft(q, [[a, b, c, mid], [x + h for x in (a, b, c, mid)]], m); bp.loft(q, [[a, mid, c, d], [x + h for x in (a, mid, c, d)]], m2); q.finish(); return q.obj
    for i in range(24):                                                                                      # fireflies
        t = 2.39996 * i; r = H * rnd.uniform(0.75, 1.3); p = V((r * math.cos(t), r * math.sin(t), Z)); s = rnd.uniform(0.028, 0.045); q = Part(f"{nm}_Fly{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False); q.box((s, s, s), p, fly if i % 3 else ring, (30, 20, i * 40)); q.finish()
        U = f"fmod((frame-1)/{L}+{i * 7 % 24 / 24:.4f},1)"; bk._drv(q.obj, "location", 2, f"0.5+{rnd.uniform(2.6, 4.2):.3f}*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.17*sin({6.2832 * (2 + i % 2):.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.12,{U})*(1-smoothstep(0.7,1,{U}))*(1+0.35*sin({6.2832 * 6:.4f}*{U}+{i}))", ctrl)
    for i in range(12):                                                                                      # falling leaves
        t = 2.39996 * i + 1; r = H * rnd.uniform(0.95, 1.3); p = V((r * math.cos(t), r * math.sin(t), Z)); o = leaf(f"Drift{i + 1:02d}", p, rnd.uniform(0.09, 0.13), lt, ms); U = f"fmod((frame-1)/{L}+{i * 5 % 12 / 12:.4f},1)"
        bk._drv(o, "location", 2, f"{Z + 4.4:.3f}-4.6*{U}", ctrl)
        for ax in (0, 1): bk._drv(o, "location", ax, f"{p[ax]:.4f}+0.24*sin({6.2832 * 2:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl); bk._drv(o, "rotation_euler", ax, f"0.7*sin({6.2832 * 3:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(o, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.92,1,{U}))", ctrl)
    for k in range(2):                                                                                       # light rings in the shape of the plate
        q = Part(f"{nm}_Pulse{k + 1}_Pedestal", pivot=(0, 0, 0.5), outline=False, bevel=False); w = (0.07, 0.04)[k]; c = 0.77; P = lambda h: [V((x * h, y * h, 0.5)) for x, y in ((-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c), (-1, -c))]; I, O = P(1 - w), P(1); up = V((0, 0, 0.02))
        for j in range(8): n = (j + 1) % 8; bp.hexa(q, [I[j], I[n], O[n], O[j]], [x + up for x in (I[j], I[n], O[n], O[j])], ring)
        q.finish(); a = hit + 9 * k; U = f"min(max((frame-{a})/{speed},0),1)"; tl[q.name] = (a, a + speed)
        for ax in (0, 1): bk._drv(q.obj, "scale", ax, f"{H * 0.15:.3f}+{H * 0.75:.3f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.5+{Z - 0.5 + 0.005:.3f}*smoothstep(0,0.1,{U})*(1-smoothstep(0.88,1,{U}))", ctrl)
    sp = [(x, -0.87) for x in (-0.44, -0.22, 0, 0.22, 0.44)] + [(s * 0.87, y) for s in (1, -1) for y in (-0.42, -0.14, 0.14, 0.42)]
    for i, (x, y) in enumerate(sp):                                                                          # shoots: crystal with two leaves
        e = V((x if abs(x) > abs(y) else 0, y if abs(y) > abs(x) else 0, 0)).normalized(); t = V((-e.y, e.x, 0)); h = (0.62, 0.46)[i % 2] * rnd.uniform(0.92, 1.1); p = V((x * H, y * H, Z - h - 0.12)); q = Part(f"{nm}_Shoot{i + 1:02d}_Pedestal", pivot=p)
        bp.gem(q, p, e * 0.1 + V((0, 0, h)), 0.085, h, [cm, cl, cd, cl, cm, cd], waist=0.6)
        for m in (1, -1):
            a, b = p + t * 0.04 * m, p + t * 0.3 * m + e * 0.08 + V((0, 0, h * 0.8)); u = (a + b) / 2 + t * 0.05 * m; bp.loft(q, [[a - e * 0.03, a + t * 0.05 * m, a + e * 0.03, a - t * 0.02 * m], [u - e * 0.11, u + t * 0.04 * m, u + e * 0.11, u - t * 0.02 * m], [b - e * 0.006, b + t * 0.004 * m, b + e * 0.006, b - t * 0.004 * m]], lambda j: (lt, ms)[j % 2])
        q.finish(); a = hit + 4 + out(x, y) / 9; tl[q.name] = (a, a + 46); bk.drive_keys(q.obj, "location", 2, p.z, [(a, 0), (a + 5, h + 0.17), (a + 10, h + 0.07), (a + 24, h + 0.07), (a + 46, 0)], ctrl)
    for i in range(30):                                                                                      # whirl
        t = 2.39996 * i; r = rnd.uniform(1.75, 2.15); p = V((r * math.cos(t), r * math.sin(t), Z)); o = leaf(f"Whirl{i + 1:02d}", p, rnd.uniform(0.13, 0.2), lt, ms); a = hit + 3 + i % 10; U = f"min(max((frame-{a})/58,0),1)"; z1 = rnd.uniform(1.5, 4.1)
        for ax, fn in ((0, "cos"), (1, "sin")): bk._drv(o, "location", ax, f"{r:.3f}*{fn}({t % 6.2832:.3f}+6.4*{U}*(2-{U}))", ctrl); bk._drv(o, "rotation_euler", ax, f"{9 + 3 * ax + i % 4}*{U}+{i}", ctrl)
        bk._drv(o, "location", 2, f"{Z + 0.1:.2f}+{z1:.3f}*{U}*(2-{U})", ctrl)
        for ax in range(3): bk._drv(o, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.7,1,{U}))", ctrl)
    if impacts: snow_puff(nm, "ImpactA", impacts, hit - 1, ctrl, ms, n=20, spread=0.75, reach=0.85, seed=seed, drop=0.5, stagger=4); snow_puff(nm, "ImpactB", impacts, hit - 1, ctrl, cm, n=12, spread=0.8, reach=1.0, seed=seed + 1, drop=0.4, stagger=5)
    for i, q in enumerate(pl["crystals"]): x, y = q.obj.location[0], q.obj.location[1]; a = hit + 4 + out(x, y) / 9; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.12), (a + 12, 0.04), (a + 28, 0)], ctrl)
    fl = lambda a, v: [(a - 3, 0), (a + 3, v), (a + 16, v * 0.6), (a + 46, 0)]
    for m, v, u, d in (("CryL", 0.3, 0.1, 5), ("CryM", 0.4, 0.1, 5), ("CryD", 0.4, 0.05, 5), ("GemL", 0.6, 0.12, 2), ("GemM", 0.7, 0.12, 2)): glow_keys(bpy.data.materials[f"{nm}_Ped{m}"], fl(hit + d, v), ctrl, u, idle=(0.06, 3, 0.5 * d, L))
    for i, (x, y) in enumerate(((0, -1.05), (1.0, 0.1), (-1.0, 0.1))):
        ld = bpy.data.lights.new(f"{nm}_ShrineLight{i + 1}", 'POINT'); ld.energy = 0.0; ld.color = (0.6, 0.2, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (H * x, H * y, Z + 0.5)
        bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 3, 45), (hit + 18, 22), (hit + 46, 0)], ctrl)
    return tl

# ----------------------------------------------------------------------------- theme: royal shrine (Pfauenkoenig)
ROYAL = dict(stone="#66627C", stone2="#57546C", wall="#372F58", gold="#DDA03A", gold2="#F0BE5C")

def royal_shrine(name, half, colors=None, seed=15):
    """Octagonal stone throne that repeats every 90 degrees: step, dark violet wall, overhanging rim, tiled floor; on the 4 main sides a gold crown with a lilac gem
    and two glowing eye ornaments, on the 4 diagonal sides a block with a large crystal in a gold holder. Floor height 0.76. half = half width of the rim.
    Returns mark (glowing ornaments), cry, gem, crystals, crowns, floor, base."""
    import blocky_parts as bp
    C = dict(ROYAL, **(colors or {})); rnd = random.Random(seed); H, Z = half, 0.76; V = Vector; up = V((0, 0, 1)); CUT = 0.36                       # share of the half width that the corner cut takes
    mk = lambda k, c, r=0.75: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, gold2, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.32), mk("Gold2", C["gold2"], 0.32), mk("Ink", "#100E13", 0.9)
    def glow(k, col, e, base):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    mark = glow("Mark", (0.5, 0.06, 1.0), 1.2, (0.1, 0.01, 0.16)); cw, cl, cc, cv = glow("CryW", (0.8, 0.65, 1.0), 0.45, (0.8, 0.65, 0.95)), glow("CryL", (0.5, 0.28, 0.95), 0.4, (0.45, 0.28, 0.85)), glow("CryC", (0.08, 0.6, 0.9), 0.45, (0.08, 0.55, 0.8)), glow("CryV", (0.26, 0.1, 0.8), 0.4, (0.24, 0.1, 0.65))
    pl, pm = glow("GemL", (0.75, 0.3, 1.0), 0.6, (0.6, 0.25, 0.85)), glow("GemM", (0.42, 0.06, 1.0), 0.5, (0.35, 0.06, 0.75)); out = dict(name=name, half=H, floor=Z, mark=mark, cry=(cw, cl, cc, cv), gem=(pl, pm), crystals=[], crowns=[])
    b = Part(f"{name}_Pedestal"); pick = lambda: st if rnd.random() < 0.62 else st2
    def poly(h): k = h * (1 - CUT); return [V(p) for p in ((-k, -h, 0), (k, -h, 0), (h, -k, 0), (h, k, 0), (k, h, 0), (-k, h, 0), (-h, k, 0), (-h, -k, 0))]
    def course(h0, h1, z0, z1, n, n2, mat, ch=0.018):
        I, O, T = poly(h0), poly(h1), poly(h1 - ch)
        for e in range(8):
            m, f = (n, n2)[e % 2], (e + 1) % 8; g = (O[f] - O[e]).normalized() * 0.005
            for i in range(m): P = lambda K, t: K[e] + (K[f] - K[e]) * t; a, c = i / m, (i + 1) / m; z = z1 - rnd.uniform(0, 0.006); q = [P(I, a) + g, P(I, c) - g, P(O, c) - g, P(O, a) + g]; t = [P(I, a) + g, P(I, c) - g, P(T, c) - g, P(T, a) + g]; bp.hexa(b, [x + up * z0 for x in q], [x + up * z for x in t], mat())
    bp.loft(b, [[p + up * z for p in poly(H * 0.9)] for z in (0.02, Z - 0.05)], ink); course(H * 0.75, H * 1.08, 0.0, 0.19, 3, 1, pick); course(H * 0.75, H * 0.95, 0.19, 0.56, 1, 1, lambda: wall, 0.004); course(H * 0.82, H, 0.56, Z, 3, 2, pick, 0.03)
    R = H * 0.82; T = 7; w = 2 * R / T
    def clip(pts, n, d):
        o = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            a, c = n.dot(p) - d, n.dot(q) - d
            if a <= 0: o.append(p)
            if a * c < 0: o.append(p + (q - p) * (a / (a - c)))
        return o
    for i in range(T):
        for k in range(T):
            x, y = -R + w * i, -R + w * k; q = [V((x + 0.006, y + 0.006, 0)), V((x + w - 0.006, y + 0.006, 0)), V((x + w - 0.006, y + w - 0.006, 0)), V((x + 0.006, y + w - 0.006, 0))]
            for sx in (1, -1):
                for sy in (1, -1): q = clip(q, V((sx, sy, 0)), R * (2 - CUT)) if q else q
            if len(q) > 2: z = Z - 0.006 - rnd.uniform(0, 0.006); bp.loft(b, [[p + up * (Z - 0.12) for p in q], [p + up * z for p in q]], pick())
    for d in (0, 90, 180, 270):
        a = math.radians(d); e, t = V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0)); F = lambda x, z, o=0.0: t * x + e * (H * 0.95 + o) + up * z
        # gold crown: band, 3 points with blocks, gem
        c = Part(f"{name}_Crown{d // 90 + 1}_Pedestal", pivot=F(0, 0.2, 0.05)); S = lambda pts, o0, o1, m, k=0.94: bp.loft(c, [[F(x, z, o0) for x, z in pts], [F(x, z, o1 - 0.02) for x, z in pts], [F(x * k, 0.4 + (z - 0.4) * k, o1) for x, z in pts]], m)
        S([(-0.31, 0.195), (0.31, 0.195), (0.33, 0.29), (-0.33, 0.29)], -0.02, 0.135, gold2, 0.97)
        for s in (1, -1): S([(s * x, z) for x, z in ((0.1, 0.26), (0.34, 0.26), (0.46, 0.58), (0.3, 0.56), (0.17, 0.4))][::s], -0.02, 0.12, gold, 0.98); S([(s * x, z) for x, z in ((0.29, 0.5), (0.4, 0.44), (0.48, 0.64), (0.3, 0.57))][::s], -0.02, 0.14, gold2, 0.97); S([(s * x, z) for x, z in ((0.0, 0.27), (0.21, 0.27), (0.2, 0.4), (0.07, 0.6), (0.0, 0.6))][::s], -0.02, 0.115, gold)
        dm = lambda k, z, rx, rz, o: [F(0, z - rz * k, o), F(rx * k, z, o), F(0, z + rz * k, o), F(-rx * k, z, o)]
        bp.loft(c, [dm(1, 0.66, 0.1, 0.11, 0.0), dm(1, 0.66, 0.1, 0.11, 0.12), dm(0.1, 0.66, 0.1, 0.11, 0.17)], lambda j: (gold, gold2)[j % 2]); bp.loft(c, [dm(1, 0.38, 0.125, 0.17, 0.02), dm(1, 0.38, 0.125, 0.17, 0.13), dm(0.04, 0.38, 0.125, 0.17, 0.21)], lambda j: (pm, pl, cw, pm)[j]); c.finish(); out["crowns"].append(c)
        # glowing eye + swirl on both sides
        m = Part(f"{name}_Mark{d // 90 + 1}_Pedestal", outline=False, bevel=False)
        for s in (1, -1):
            def line(pts, cl=False):
                for (x0, z0, w0), (x1, z1, w1) in zip(pts, pts[1:]): u = V((x1 - x0, 0, z1 - z0)).normalized(); n = V((-u.z, 0, u.x)); Q = [(x0 + n.x * w0, z0 + n.z * w0), (x1 + n.x * w1, z1 + n.z * w1), (x1 - n.x * w1, z1 - n.z * w1), (x0 - n.x * w0, z0 - n.z * w0)]; bp.hexa(m, [F(s * x, z, -0.01) for x, z in Q], [F(s * x, z, 0.012) for x, z in Q], mark)
            G = H * (1 - CUT) * 0.95; X = lambda x: 0.4 + (G - 0.42) * x
            line([(X(1.0), 0.4, 0.004), (X(0.86), 0.48, 0.012), (X(0.66), 0.505, 0.016), (X(0.44), 0.47, 0.02), (X(0.24), 0.38, 0.016), (X(0.04), 0.25, 0.003)]); line([(X(1.0), 0.4, 0.004), (X(0.88), 0.31, 0.014), (X(0.74), 0.28, 0.02), (X(0.58), 0.31, 0.018), (X(0.4), 0.39, 0.01), (X(0.22), 0.37, 0.003)])
            for cx, cz, rx, rz, n in ((0.74, 0.395, 0.042, 0.06, 8), (0.33, 0.27, 0.034, 0.034, 8)): line([(X(cx) + rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n), 0.011) for i in range(n + 1)])
        m.finish()
        # diagonal: block, gold holder, crystal
        c2, t2 = (e + t).normalized(), (t - e).normalized(); k0 = H * (2 - CUT) / math.sqrt(2); K = lambda x, r, z: c2 * (k0 + r) + t2 * x + up * z; O8 = lambda h, z, r=0.2, c_=0.3: [K(x * h, r + y * h, z) for x, y in ((-1 + c_, -1), (1 - c_, -1), (1, -1 + c_), (1, 1 - c_), (1 - c_, 1), (-1 + c_, 1), (-1, 1 - c_), (-1, -1 + c_))]
        bp.loft(b, [O8(0.32, 0.0), O8(0.32, 0.25), O8(0.3, 0.27)], st2); bp.loft(b, [O8(0.23, 0.26), O8(0.235, 0.36), O8(0.22, 0.38)], gold)
        for sx, sr in ((1, 1), (-1, 1), (1, -1), (-1, -1)): q = [(0.11, 0.235), (0.235, 0.11)]; bx = lambda o, z, k=1.0: [K(sx * x * k, 0.2 + sr * r * k, z) for x, r in ((0.1, 0.22), (0.22, 0.22), (0.22, 0.1), (0.14, 0.14))]; bp.loft(b, [bx(0, 0.33), bx(0, 0.43), [x + up * 0.0 for x in bx(0, 0.5, 1.1)]], gold2)
        p = K(0, 0.2, 0.36); q = Part(f"{name}_PoolCrystal{d // 90 + 1}_Pedestal", pivot=p); hx = lambda r, z: [p + V((r * math.cos(x), r * math.sin(x), z)) for x in [math.pi * (i + 0.5) / 3 for i in range(6)]]
        bp.loft(q, [hx(0.17, 0), hx(0.18, 0.15)], lambda j: (cc, cv, cl)[j % 3]); bp.loft(q, [hx(0.18, 0.15), hx(0.185, 0.36)], lambda j: (cl, pl, cv)[j % 3]); bp.loft(q, [hx(0.185, 0.36), hx(0.006, 0.6)], lambda j: (cw, cl, cw)[j % 3]); q.finish(); out["crystals"].append(q)
    b.finish(); out["base"] = b
    return out

def animate_royal_shrine(pl, ctrl, frames=180, hit=104, impacts=(), speed=24, seed=15):
    """Calm: violet and gold sparks rise, small feathers drift down, the crystals hover, the eye ornaments breathe. At `hit` two octagonal light rings run to the rim,
    13 peacock plumes grow out of the rim from the front to the back, the crystals rise and spin once, the gold crowns jump, a whirl of feathers spirals up. Returns the timeline."""
    import blocky_parts as bp
    nm, H, L, Z, rnd, V = pl["name"], pl["half"], frames, pl["floor"], random.Random(seed), Vector; tl = {}; up = V((0, 0, 1)); (cw, cl, cc, cv), (gl, gm), mark = pl["cry"], pl["gem"], pl["mark"]
    assert hit > 24 and hit + speed + 48 <= L, "the reaction must start and end inside the loop"
    def glow(k, col, e, base): m = bk.glow_mat(f"{nm}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    ring, spark = glow("Ring", (0.5, 0.06, 1.0), 1.2, (0.12, 0.02, 0.2)), glow("Spark", (1.0, 0.55, 0.08), 1.3, (0.4, 0.2, 0.02)); mk = lambda k, c, r=0.6: bk.stud_mat(f"{nm}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    te, te2, pu, pu2, bl, bl2, gd, gd2, nv = mk("Teal", "#36B09C"), mk("Teal2", "#1D7A6C"), mk("Purp", "#9A62CE"), mk("Purp2", "#6238A0"), mk("Blue", "#3D7DCB"), mk("Blue2", "#26559A"), mk("GoldA", "#F2BF5E", 0.3), mk("GoldB", "#DDA03A", 0.3), mk("Navy", "#3D3362")
    out = lambda x, y: abs(math.degrees(math.atan2(x, -y)))                                                  # 0 = front, 180 = back
    def feather(key, p, s, m, m2):
        q = Part(f"{nm}_{key}_Pedestal", pivot=p, outline=False, bevel=False); t = V((0, 0, 0.09 * s)); R = [(-1, 0.02, 0), (-0.4, 0.2, 0.04), (0.5, 0.3, 0.1), (1.05, 0.01, 0.28)]
        for sx, mm in ((1, m), (-1, m2)): bp.loft(q, [[p + V((0, y, z)) * s, p + V((sx * w, y, z + 0.1 * w)) * s, p + V((sx * w, y, z + 0.1 * w)) * s + t, p + V((0, y, z)) * s + t] for y, w, z in R], mm)
        q.finish(); return q.obj
    for i in range(26):                                                                                      # sparks
        t = 2.39996 * i; r = H * rnd.uniform(0.8, 1.35); p = V((r * math.cos(t), r * math.sin(t), Z)); s = rnd.uniform(0.03, 0.05); q = Part(f"{nm}_Fly{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False); q.box((s, s, s), p, ring if i % 3 else spark, (30, 20, i * 40)); q.finish()
        U = f"fmod((frame-1)/{L}+{i * 7 % 26 / 26:.4f},1)"; bk._drv(q.obj, "location", 2, f"0.5+{rnd.uniform(2.6, 4.2):.3f}*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.17*sin({6.2832 * (2 + i % 2):.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.12,{U})*(1-smoothstep(0.7,1,{U}))*(1+0.35*sin({6.2832 * 6:.4f}*{U}+{i}))", ctrl)
    cols = ((te, te2), (pu, pu2), (bl, bl2))
    for i in range(9):                                                                                       # drifting feathers
        t = 2.39996 * i + 1; r = H * rnd.uniform(1.15, 1.5); p = V((r * math.cos(t), r * math.sin(t), Z)); o = feather(f"Drift{i + 1:02d}", p, rnd.uniform(0.11, 0.15), *cols[i % 3]); U = f"fmod((frame-1)/{L}+{i * 5 % 9 / 9:.4f},1)"
        bk._drv(o, "location", 2, f"{Z + 4.2:.3f}-4.6*{U}", ctrl)
        for ax in (0, 1): bk._drv(o, "location", ax, f"{p[ax]:.4f}+0.26*sin({6.2832 * 2:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl); bk._drv(o, "rotation_euler", ax, f"0.6*sin({6.2832 * 3:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(o, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.92,1,{U}))", ctrl)
    for k in range(2):                                                                                       # light rings in the shape of the plate
        q = Part(f"{nm}_Pulse{k + 1}_Pedestal", pivot=(0, 0, 0.5), outline=False, bevel=False); w = (0.07, 0.04)[k]; c = 0.64; P = lambda h: [V((x * h, y * h, 0.5)) for x, y in ((-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c), (-1, -c))]; I, O = P(1 - w), P(1); u = V((0, 0, 0.02))
        for j in range(8): n = (j + 1) % 8; bp.hexa(q, [I[j], I[n], O[n], O[j]], [x + u for x in (I[j], I[n], O[n], O[j])], (ring, spark)[k])
        q.finish(); a = hit + 9 * k; U = f"min(max((frame-{a})/{speed},0),1)"; tl[q.name] = (a, a + speed)
        for ax in (0, 1): bk._drv(q.obj, "scale", ax, f"{H * 0.15:.3f}+{H * 0.73:.3f}*{U}", ctrl)
        bk._drv(q.obj, "location", 2, f"0.5+{Z - 0.5 + 0.008:.3f}*smoothstep(0,0.1,{U})*(1-smoothstep(0.88,1,{U}))", ctrl)
    sp = [(x, -0.9) for x in (-0.5, -0.25, 0, 0.25, 0.5)] + [(s * 0.9, y) for s in (1, -1) for y in (-0.48, -0.16, 0.16, 0.48)]
    for i, (x, y) in enumerate(sp):                                                                          # plumes: teal feather, gold tip, violet eye
        e = V((x if abs(x) > abs(y) else 0, y if abs(y) > abs(x) else 0, 0)).normalized(); t = V((-e.y, e.x, 0)); h = (0.64, 0.5)[(i if i < 5 else i + 1) % 2]; p = V((x * H, y * H, Z - h - 0.1)); q = Part(f"{nm}_Plume{i + 1:02d}_Pedestal", pivot=p); F = lambda a, b, o: p + t * a + up * (b * h) + e * o; b1, b2 = cols[i % 2]
        bp.loft(q, [[F(-w, z, -0.025), F(w, z, -0.025), F(w, z, 0.02), F(0, z, 0.035), F(-w, z, 0.02)] for z, w in ((0, 0.03), (0.45, 0.085), (0.72, 0.125), (0.98, 0.006))], lambda j: (b1 if j in (3, 4) else b2))
        for s in (1, -1): Q = [(s * 0.132, 0.7), (0, 1.04), (0, 0.88), (s * 0.085, 0.7)]; bp.hexa(q, [F(a, b, -0.04) for a, b in Q], [F(a, b, 0.045) for a, b in Q], (gd, gd2)[s > 0])
        for s in (1, -1): D = lambda k, o: [F(0, 0.62 - 0.17 * k, o * s), F(0.07 * k, 0.62, o * s), F(0, 0.62 + 0.17 * k, o * s), F(-0.07 * k, 0.62, o * s)]; bp.loft(q, [D(1, 0.01), D(1, 0.05)], gd); bp.loft(q, [D(0.7, 0.04), D(0.66, 0.06)], mark); bp.loft(q, [D(0.28, 0.05), D(0.24, 0.07)], nv)
        q.finish(); a = hit + 4 + out(x, y) / 9; tl[q.name] = (a, a + 46); bk.drive_keys(q.obj, "location", 2, p.z, [(a, 0), (a + 5, h + 0.15), (a + 10, h + 0.06), (a + 24, h + 0.06), (a + 46, 0)], ctrl)
    for i in range(30):                                                                                      # whirl
        t = 2.39996 * i; r = rnd.uniform(1.9, 2.5); p = V((r * math.cos(t), r * math.sin(t), Z)); o = feather(f"Whirl{i + 1:02d}", p, rnd.uniform(0.13, 0.2), *cols[i % 3]); a = hit + 3 + i % 10; U = f"min(max((frame-{a})/58,0),1)"; z1 = rnd.uniform(1.2, 4.0)
        for ax, fn in ((0, "cos"), (1, "sin")): bk._drv(o, "location", ax, f"{r:.3f}*{fn}({t % 6.2832:.3f}+6.4*{U}*(2-{U}))", ctrl); bk._drv(o, "rotation_euler", ax, f"{7 + 3 * ax + i % 4}*{U}+{i}", ctrl)
        bk._drv(o, "location", 2, f"{Z + 0.1:.2f}+{z1:.3f}*{U}*(2-{U})", ctrl)
        for ax in range(3): bk._drv(o, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.7,1,{U}))", ctrl)
    if impacts: snow_puff(nm, "ImpactA", impacts, hit - 1, ctrl, spark, n=9, spread=0.75, reach=0.85, seed=seed, drop=0.5, stagger=4); snow_puff(nm, "ImpactB", impacts, hit - 1, ctrl, ring, n=8, spread=0.8, reach=1.0, seed=seed + 1, drop=0.4, stagger=5)
    for i, q in enumerate(pl["crystals"]):
        o = q.obj; a = hit + 2 + out(o.location[0], o.location[1]) / 9; bk.drive_keys(o, "location", 2, o.location[2] + 0.05, [(a - 2, 0), (a + 8, 0.42), (a + 24, 0.36), (a + 44, 0)], ctrl, idle=(0.03, 2, 1.57 * i, L)); bk._drv(o, "rotation_euler", 2, f"6.283185*smoothstep({a - 2:.2f},{a + 42:.2f},frame)", ctrl)
    for q in pl["crowns"]:
        o = q.obj; a = hit + 1 + out(o.location[0], o.location[1]) / 9; e = V((o.location[0], o.location[1], 0)).normalized()
        bk.drive_keys(o, "location", 2, o.location[2], [(a - 2, 0), (a + 4, 0.13), (a + 10, -0.02), (a + 15, 0)], ctrl)
        for ax in (0, 1):
            if abs(e[ax]) > 0.5: bk.drive_keys(o, "location", ax, o.location[ax], [(a - 2, 0), (a + 3, 0.07 * e[ax]), (a + 14, 0)], ctrl)
    fl = lambda a, v: [(a - 3, 0), (a + 3, v), (a + 16, v * 0.6), (a + 46, 0)]
    for m, v, u, d in (("CryW", 0.2, 0.05, 5), ("CryL", 0.4, 0.1, 5), ("CryC", 0.4, 0.1, 5), ("CryV", 0.5, 0.05, 5), ("GemL", 0.5, 0.1, 2), ("GemM", 0.7, 0.1, 2), ("Mark", 0.6, 0.08, 0)): glow_keys(bpy.data.materials[f"{nm}_Ped{m}"], fl(hit + d, v), ctrl, u, idle=(0.25 if m == "Mark" else 0.06, 2, 0.5 * d, L))
    for i, (x, y) in enumerate(((0, -1.05), (1.0, 0.1), (-1.0, 0.1))):
        ld = bpy.data.lights.new(f"{nm}_ShrineLight{i + 1}", 'POINT'); ld.energy = 0.0; ld.color = (0.6, 0.2, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (H * x, H * y, Z + 0.5)
        bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 3, 45), (hit + 18, 22), (hit + 46, 0)], ctrl)
    return tl

# ----------------------------------------------------------------------------- theme: tide shrine (Kristallhai)
TIDE = dict(stone="#2B3060", stone2="#434A86", wall="#1B1E3C", gold="#FFC21A")

def tide_shrine(name, radius, colors=None, seed=21):
    """Low round drum: dark wall, 12 posts with a glowing T, 12 gold lamps, thick gold rim, floor of broken slabs over a dim light, border stones,
    one big crystal cluster in front (-X -Y), a rock pile with crystals behind (+X +Y). Floor height 0.42."""
    import blocky_parts as bp
    C = dict(TIDE, **(colors or {})); rnd = random.Random(seed); R, Z, V = radius, TOP_Z, Vector; up = V((0, 0, 1))
    mk = lambda k, c, r=0.7: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=r)
    st, st2, wall, gold, ink = mk("Stone", C["stone"]), mk("Stone2", C["stone2"]), mk("Wall", C["wall"]), mk("Gold", C["gold"], 0.3), mk("Ink", "#05060F", 0.9)
    def glow(k, col, e, base=(0.0, 0.03, 0.05)):
        m = bk.glow_mat(f"{name}_Ped{k}", col, e); bk._principled(m).inputs['Base Color'].default_value = (*base, 1); return m
    mark, vein, lamp = glow("Mark", (0.02, 0.8, 1.0), 1.2), glow("Vein", (0.0, 0.4, 1.0), 0.7), glow("Lamp", (1.0, 0.5, 0.02), 1.3, (0.3, 0.15, 0.0))
    cry = [glow("Cry2", (0.1, 0.85, 1.0), 0.75, (0.05, 0.45, 0.6)), glow("Cry", (0.0, 0.42, 1.0), 0.6, (0.0, 0.22, 0.5)), glow("Cry3", (0.0, 0.12, 0.85), 0.55, (0.0, 0.07, 0.4))]; cry = [cry[0], cry[1], cry[2], cry[1], cry[0], cry[2]]
    out = dict(name=name, radius=R, floor=Z, mark=mark, vein=vein, lamp=lamp, slabs=[], posts=[], crystals=[])
    er = lambda d, r, h=0.0: V((math.sin(math.radians(d)) * r, -math.cos(math.radians(d)) * r, h))
    def wedge(q, a, b, r0, r1, z0, z1, m, ch=0.0): bp.hexa(q, [er(a, r0, z0), er(b, r0, z0), er(b, r1, z0), er(a, r1, z0)], [er(a, r0, z1), er(b, r0, z1), er(b, r1 - ch, z1), er(a, r1 - ch, z1)], m)
    b = Part(f"{name}_Pedestal"); g = Part(f"{name}_Print_Pedestal", outline=False, bevel=False)
    b.prism(48, R * 0.9, 0.3, (0, 0, 0), ink); g.prism(48, R * 0.8, 0.015, (0, 0, 0.3), vein)
    for i in range(24): a = 15 * i; wedge(b, a + 0.25, a + 14.75, R * 0.8, R * 0.955, 0.0, 0.23, wall, 0.01)
    gr = lambda r, z: [er(7.5 * i, R * r, z) for i in range(48)]; bp.loft(b, [gr(0.955, 0.225), gr(0.99, 0.24), gr(0.99, 0.335), gr(0.96, 0.4), gr(0.85, 0.4), gr(0.85, 0.225), gr(0.955, 0.225)], gold, caps=False)
    for i in range(12):                                                         # posts with a T, lamps between them
        d = 30 * i; e, t = er(d, 1), V((math.cos(math.radians(d)), math.sin(math.radians(d)), 0)); c = e * (R * 0.985); q = Part(f"{name}_Post{i + 1:02d}_Pedestal", pivot=c)
        q.box((0.2, 0.12, 0.33), c + e * 0.05 + up * 0.185, wall, (0, 0, d)); q.finish(); w = Part(f"{name}_PostPrint{i + 1:02d}_Pedestal", pivot=c, parent=q, outline=False, bevel=False)
        w.box((0.115, 0.016, 0.04), c + e * 0.112 + up * 0.255, mark, (0, 0, d)); w.box((0.04, 0.016, 0.16), c + e * 0.112 + up * 0.16, mark, (0, 0, d)); w.finish(); out["posts"].append((q, math.radians(d)))
        e = er(d + 15, 1); t = V((math.cos(math.radians(d + 15)), math.sin(math.radians(d + 15)), 0)); c = e * R * 0.945
        f = lambda x, h, o: c + t * x + up * h + e * o; bp.hexa(g, [f(-0.05, 0.15, 0), f(0.05, 0.15, 0), f(0.03, 0.09, 0), f(-0.03, 0.09, 0)], [f(-0.05, 0.15, 0.035), f(0.05, 0.15, 0.035), f(0.03, 0.09, 0.035), f(-0.03, 0.09, 0.035)], lamp)
    a = 0.0; ws = [rnd.uniform(0.6, 1.4) for _ in range(30)]; k = 360 / sum(ws)                      # border stones
    for w in ws: wedge(b, a + 0.4, a + w * k - 0.4, R * 0.775, R * 0.86, 0.3, 0.43 + rnd.uniform(0, 0.035), rnd.choice((st, st2)), 0.012); a += w * k
    seeds = [(0.0, 0.05)] + [(R * r * math.cos(x), R * r * math.sin(x)) for r, n, o in ((0.34, 6, 0.2), (0.64, 11, 0.5)) for x in [2 * math.pi * (i + o + rnd.uniform(-0.16, 0.16)) / n for i in range(n)]]
    for i, poly in enumerate(broken_floor(R * 0.765, seeds, gap=0.062, sides=44)):
        poly = [p for j, p in enumerate(poly) if math.hypot(p[0] - poly[j - 1][0], p[1] - poly[j - 1][1]) > 0.012]; x, y = [sum(p[j] for p in poly) / len(poly) for j in (0, 1)]
        q = Part(f"{name}_Slab{i + 1:02d}_Pedestal", pivot=(x, y, 0.36), bevel=False); poly_prism(q, poly, 0.32, Z - 0.005 + rnd.uniform(-0.008, 0.008), st, st2, 0.018); q.finish(); out["slabs"].append((q, math.hypot(x, y), rnd.uniform(0.8, 1.2)))
    def gems(c, items):
        for x, y, tx, ty, r, h in items:
            p = V((c[0] + x, c[1] + y, Z - 0.02)); q = Part(f"{name}_PoolCrystal{len(out['crystals']) + 1:02d}_Pedestal", pivot=p); bp.gem(q, p, V((tx, ty, 1)), r, h, cry, turn=rnd.random(), waist=0.55); q.finish(); out["crystals"].append(q)
    A, B = (-0.85, -0.98), (0.86, 0.98)
    gems(A, ((0, 0, 0.0, 0.0, 0.165, 0.8), (-0.17, 0.1, -0.3, 0.16, 0.12, 0.58), (0.17, -0.12, 0.3, -0.18, 0.12, 0.58), (-0.15, -0.16, -0.22, -0.26, 0.105, 0.42), (0.14, 0.15, 0.26, 0.28, 0.1, 0.42), (-0.28, 0.0, -0.55, -0.05, 0.075, 0.3), (0.04, -0.27, 0.05, -0.5, 0.075, 0.28), (0.3, 0.02, 0.6, 0.0, 0.07, 0.26), (-0.04, 0.27, -0.1, 0.6, 0.065, 0.25)))
    gems(B, ((0.14, 0.1, 0.16, 0.1, 0.12, 0.66), (0.2, -0.14, 0.45, -0.28, 0.09, 0.42), (-0.12, 0.2, -0.35, 0.4, 0.09, 0.42), (-0.28, -0.22, -0.1, -0.1, 0.055, 0.25), (-0.35, -0.14, -0.4, 0.05, 0.045, 0.17), (-0.22, -0.3, 0.1, -0.5, 0.045, 0.17)))
    def rock(x, y, r, h, m): b.prism(6, r, h, (x, y, Z - 0.03), m, (rnd.uniform(-7, 7), rnd.uniform(-7, 7), rnd.uniform(0, 60)), top_radius=r * 0.7)
    for x, y, r, h, m in ((0, 0, 0.21, 0.34, st2), (0.02, -0.25, 0.13, 0.17, st2), (-0.2, 0.06, 0.12, 0.16, st), (0.16, -0.33, 0.09, 0.1, st), (0.28, 0.02, 0.1, 0.13, st)): rock(B[0] + x, B[1] + y, r, h, m)
    for i in range(9):
        t = 2 * math.pi * i / 9; x, y = A[0] + 0.4 * math.cos(t), A[1] + 0.4 * math.sin(t); r, h = rnd.uniform(0.07, 0.11), rnd.uniform(0.07, 0.11)
        if math.hypot(x, y) < R * 0.8: rock(x, y, r, h, cry[2] if i % 3 == 0 else st2)
    for x, y, r, h in ((-1.15, 0.6, 0.12, 0.13), (-1.0, 0.78, 0.08, 0.09), (1.22, -0.55, 0.11, 0.11), (1.12, -0.74, 0.07, 0.08)): rock(x * R / 1.78, y * R / 1.78, r, h, st2)
    b.finish(); g.finish(); out["base"] = b; return out

def animate_tide_shrine(pl, ctrl, frames=180, hit=104, speed=22, bubbles=12, seed=21, bite=None):
    """Calm: light under the slabs breathes, bubbles rise from the cracks. At `hit` a wave runs through the slabs from the centre to the rim, the light flashes,
    crystals jump and lose splinters, the posts jump one after the other. bite = point of the jaws (sparks). Everything extra is hidden in the rest pose."""
    import blocky_parts as bp
    nm, R, L, rnd, V = pl["name"], pl["radius"], frames, random.Random(seed), Vector; tl = {}; g = lambda k: bpy.data.materials[f"{nm}_Ped{k}"]; assert hit > 30 and hit + speed + 50 <= L
    for q, r, k in pl["slabs"]:
        a = hit + 1 + speed * r / R; ks = [(a - 2, 0), (a + 5, 0.11 * k), (a + 13, -0.02), (a + 26, 0)]; tl[q.name] = ks; o = q.obj; bk.drive_keys(o, "location", 2, o.location[2], ks, ctrl); x, y = o.location[0], o.location[1]
        if r > 0.1: [bk.drive_keys(o, "rotation_euler", ax, 0.0, [(a - 2, 0), (a + 4, v * 0.1 / r), (a + 12, -v * 0.05 / r), (a + 24, 0)], ctrl) for ax, v in ((0, y), (1, -x))]
    for i, q in enumerate(pl["crystals"]): a = hit + 4 + i % 4; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(hit - 24, 0), (a - 5, -0.05), (a + 4, 0.1), (a + 14, 0.02), (a + 32, 0)], ctrl, idle=(0.008, 2, 0.9 * i, L))
    for q, t in pl["posts"]: a = hit + speed * 0.8 + abs((math.degrees(t) + 180) % 360 - 180) / 14; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 3, 0), (a + 4, 0.09), (a + 11, 0.06), (a + 26, 0)], ctrl)
    for k, v, u in (("Mark", 1.0, 0.15), ("Vein", 1.6, 0.5), ("Lamp", 0.6, 0.1), ("Cry2", 0.6, 0.05), ("Cry", 0.6, 0.15), ("Cry3", 0.45, 0.15)): glow_keys(g(k), [(hit - 22, 0), (hit - 4, 0.25 * v), (hit + 6, v), (hit + 20, 0.6 * v), (hit + 48, 0)], ctrl, u, idle=(0.1, 3, 0, L))
    for i in range(bubbles):
        t = 2.39996 * i; c = V((R * rnd.uniform(0.35, 0.7) * math.cos(t), R * rnd.uniform(0.35, 0.7) * math.sin(t), 0.22)); s = rnd.uniform(0.04, 0.08); q = Part(f"{nm}_Bubble{i + 1:02d}_Pedestal", pivot=c, bevel=False); q.box((s, s, s), c, g(("Cry2", "Cry")[i % 2]), [rnd.uniform(0, 90) for _ in range(3)]); q.finish()
        U = f"fmod((frame-1)/{L / 2}+{i * 5 % bubbles / bubbles:.4f},1)"; bk._drv(q.obj, "location", 2, f"0.22+{rnd.uniform(0.75, 1.0):.3f}*{U}", ctrl); bk._drv(q.obj, "location", 0, f"{c.x:.4f}+0.04*sin(9*{U}+{i})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"(0.5+0.6*{U})*(1-smoothstep(0.8,1,{U}))", ctrl)
    out = lambda q: (q.pivot + V((0, 0, 0.25)), V((q.pivot.x, q.pivot.y, 0)).normalized() * 0.7 + V((0, 0, 1)))
    snow_puff(nm, "Splinter", [out(q) for q in pl["crystals"]], hit + 4, ctrl, g("Cry2"), n=30, spread=0.4, reach=0.75, seed=seed, drop=0.5, stagger=8, size=(0.04, 0.11))
    if bite: snow_puff(nm, "Bite", [(bite + V((s * 0.5, d, 0)), V((s, -0.7, 0.2))) for s, d in ((1, 0), (-1, 0), (0.6, -0.15), (-0.6, -0.15))], hit - 1, ctrl, g("Cry2"), n=18, spread=0.6, reach=0.8, seed=seed + 1, drop=0.3, stagger=3, size=(0.03, 0.08))
    ld = bpy.data.lights.new(f"{nm}_TideLight", 'POINT'); ld.energy = 0.0; ld.color = (0.1, 0.55, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (0, 0, 0.8)
    bk.drive_keys(ld, "energy", None, 0.0, [(hit - 2, 0), (hit + 5, 55), (hit + 18, 30), (hit + 46, 0)], ctrl); return tl

# ----------------------------------------------------------------------------- theme: temple (Kristall-Sphinx)
TEMPLE = dict(stone="#9A6C4E", stone2="#8A5E44", edge="#C79A72", floor="#B98A5C", floor2="#AE8054", floor_edge="#D8AC7C", gold="#F0A92E", gold_edge="#FFD575")
def temple_shrine(name, half, colors=None, seed=31, source=(0.0, 0.0)):
    """Octagonal sandstone temple base: outer wall with a big projecting block per side (glowing bird / sun / eye signs), chunky gold rim, floor of 10 fitted slabs
    with violet glowing joints, 2 obelisks at the sides of the front, 2 violet crystal clusters at the rear. Floor height 0.72. half = apothem of the floor.
    source = point where the light wave starts (the stamping paw).
    Returns joint (7 materials, sorted by distance from source), mark (8 sides), cry (materials), slabs [(Part, centre, polygon)], clusters, obelisks, tips, floor, base."""
    import blocky_parts as bp
    C = dict(TEMPLE, **(colors or {})); rnd = random.Random(seed); Z = 0.72; V = Vector; T8 = math.tan(math.pi / 8); up = V((0, 0, 1))
    mk = lambda k, r=0.75: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(C[k]), studs=False, rough=r)
    M = {k: mk(k, 0.35 if "gold" in k else 0.8) for k in C}; ink = bk.stud_mat(f"{name}_PedInk", bk.hex2lin("#1A0F12"), studs=False, rough=0.9)
    def glow(k, hx, e, base=0.5):
        c = bk.hex2lin(hx)[:3]; m = bk.glow_mat(f"{name}_Ped{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); return m
    joint, marks, mark = [glow(f"Joint{i}", "#B22CF4", 1.1) for i in range(7)], [glow(f"Mark{i}", "#BC3CFF", 1.2) for i in range(8)], glow("Mark", "#BC3CFF", 1.2); CR = {k: glow("Cry" + k, h, 0.6) for k, h in (("pale", "#E27CFF"), ("rim", "#C24CFF"), ("mid", "#9018F0"), ("mid2", "#A828FF"), ("deep2", "#6808CC"), ("deep", "#47079A"), ("fine", "#F4C8FF"))}
    out = dict(name=name, half=half, floor=Z, joint=joint, mark=marks, omark=mark, cry=CR, slabs=[], clusters=[], obelisks=[], tips=[], source=source, sand=M["floor_edge"], gold=M["gold"])
    b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Gold_Pedestal"); gl = Part(f"{name}_Sign_Pedestal", outline=False, bevel=False)
    oct_ = lambda h: [(h * x, h * y) for x, y in ((-T8, -1), (T8, -1), (1, -T8), (1, T8), (T8, 1), (-T8, 1), (-1, T8), (-1, -T8))]
    r0, r1, r2, r3 = half, half + 0.2, half + 0.3, half + 0.43
    poly_prism(b, oct_(r1 + 0.02), 0.0, Z - 0.1, ink, ink, 0.02)
    for k in range(8):                                                      # side k: outward n, along u (image right when you look at it)
        a = -math.pi / 2 + k * math.pi / 4; n = V((math.cos(a), math.sin(a), 0)); u = V((-n.y, n.x, 0)); P = lambda d, s, z: n * d + u * s + up * z; w = r2 * T8
        for s in (-1, 1):                                                   # low corner blocks
            e = rnd.uniform(-0.012, 0.012); m = M["stone"] if rnd.random() < 0.5 else M["stone2"]; x0, x1 = s * 0.5 * half * T8, s * w * 0.995
            bp.hexa(b, [P(r1 - 0.1, x0, 0), P(r1 - 0.1, s * (r1 - 0.1) * T8, 0), P(r2 + e, x1, 0), P(r2 + e, x0, 0)], [P(r1 - 0.1, x0, 0.58), P(r1 - 0.1, s * (r1 - 0.1) * T8, 0.58), P(r2 + e - 0.02, x1 * 0.985, 0.58 + e), P(r2 + e - 0.02, x0, 0.58 + e)], m)
        h = 0.62 * half * T8; F = lambda d, z0, hh: [P(r1 - 0.1, -hh, z0), P(r1 - 0.1, hh, z0), P(d, hh, z0), P(d, -hh, z0)]        # projecting block with a sign
        bp.hexa(b, F(r3 + 0.02, -0.0, h * 1.03), F(r3, 0.64, h), M["stone"]); c = P(r3 + 0.014, 0, 0.29); q = lambda x, y: c + u * x + up * y
        def line(pts, wd=0.034): [bp.bar(gl, q(*i), q(*j), n, wd, 0.018, marks[k]) for i, j in zip(pts, pts[1:])]
        kind = ("bird", "sun", "eye")[(0, 1, 2, 1, 0, 2, 1, 2)[k]]; S = 0.0
        if kind == "sun":
            cyc = [(0.095 * math.cos(math.pi * i / 4 + 0.39), 0.095 * math.sin(math.pi * i / 4 + 0.39)) for i in range(9)]; line(cyc)
            for i in range(8): t = math.pi * i / 4; line([(0.145 * math.cos(t), 0.145 * math.sin(t)), (0.21 * math.cos(t), 0.21 * math.sin(t))])
        elif kind == "bird":
            line([(-0.1, 0.09), (-0.03, 0.13), (-0.06, 0.19), (-0.12, 0.2), (-0.16, 0.15), (-0.1, 0.09), (-0.12, 0.02), (-0.06, -0.08), (0.04, -0.16), (0.2, -0.21), (0.13, -0.12), (0.06, 0.0), (-0.03, 0.13)]); line([(-0.16, 0.15), (-0.2, 0.12)]); line([(-0.03, -0.11), (-0.05, -0.2), (0.0, -0.2)])
        else:
            line([(-0.21, 0.15), (-0.06, 0.2), (0.1, 0.16), (0.22, 0.06)]); line([(-0.18, 0.04), (-0.06, 0.12), (0.08, 0.1), (0.2, -0.01), (0.05, -0.04), (-0.08, -0.02), (-0.18, 0.04)]); line([(-0.02, 0.07), (0.04, 0.06), (0.04, 0.01), (-0.02, 0.01), (-0.02, 0.07)]); line([(-0.06, -0.03), (-0.1, -0.12), (-0.16, -0.12), (-0.17, -0.07)]); line([(0.04, -0.05), (0.08, -0.15), (0.15, -0.2)])
        for s0, s1 in ((-1, -0.42), (-0.4, 0.4), (0.42, 1)):                # gold rim, three pieces per side
            A, B = (r0 + 0.015) * T8, r1 * T8
            bp.hexa(g, [P(r0 - 0.0, s0 * A, Z - 0.16), P(r0, s1 * A, Z - 0.16), P(r1 + 0.02, s1 * B * 1.01, Z - 0.16), P(r1 + 0.02, s0 * B * 1.01, Z - 0.16)], [P(r0 + 0.015, s0 * A, Z + 0.035), P(r0 + 0.015, s1 * A, Z + 0.035), P(r1 - 0.015, s1 * B * 0.985, Z + 0.02), P(r1 - 0.015, s0 * B * 0.985, Z + 0.02)], M["gold"])
    # floor: two hexagons in the middle + 8 slabs around them (plan of the concept sheet)
    a, c, d, e = (0.43, -0.28), (0.21, -0.62), (0.14, 0.13), (0.39, 0.42); f = (0.19, 0.7); mx = lambda p: (-p[0], p[1]); t = T8; E = 1.0
    polys = [[mx(c), c, a, d, mx(d), mx(a)], [mx(d), d, e, f, mx(f), mx(e)], [(-0.33, -E), (0.33, -E), c, mx(c)], [mx(f), f, (0.3, E), (-0.3, E)]]
    for R in ([(0.33, -E), (t, -E), (E, -t), (E, -0.28), a, c], [a, (E, -0.28), (E, t), e, d], [e, (E, t), (t, E), (0.3, E), f]): polys += [R, [mx(p) for p in R[::-1]]]
    gp = 0.016; base = Part(f"{name}_Joint_Pedestal", outline=False, bevel=False); O8 = oct_(r0 - 0.005); cs = 0.14; N = int(half / cs) + 1; far = max(math.hypot(x - source[0], y - source[1]) for x, y in O8)
    for ix in range(-N, N):                                                 # light under the joints: small cells, material = distance from the source
        for iy in range(-N, N):
            w = [(ix * cs, iy * cs), ((ix + 1) * cs, iy * cs), ((ix + 1) * cs, (iy + 1) * cs), (ix * cs, (iy + 1) * cs)]
            for i in range(8):
                (x0, y0), (x1, y1) = O8[i], O8[(i + 1) % 8]; L = math.hypot(x1 - x0, y1 - y0); w = _clip(w, (x0, y0), ((y1 - y0) / L, (x0 - x1) / L), 0.0) if len(w) > 2 else w
            if len(w) < 3: continue
            f = base.bm.faces.new([base.bm.verts.new(V((x, y, Z - 0.012))) for x, y in w]); f.material_index = base._mi(joint[min(6, int(7 * math.hypot((ix + 0.5) * cs - source[0], (iy + 0.5) * cs - source[1]) / far))])
    for i, pl in enumerate(polys):
        pl = [(x * half, y * half) for x, y in pl]; cx, cy = sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl); q = Part(f"{name}_Slab{i}_Pedestal", pivot=(cx, cy, Z - 0.06), outline=False, bevel=False); n = len(pl); w = pl
        for k in range(n):                                                  # even joints: shrink every side
            (x0, y0), (x1, y1) = pl[k], pl[(k + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); w = _clip(w, (x0, y0), ((y1 - y0) / L, (x0 - x1) / L), gp)
        poly_prism(q, w, Z - 0.09, Z, M["floor"] if i < 4 else M["floor2"], M["floor_edge"], 0.016); q.finish(); out["slabs"].append((q, V((cx, cy, Z)), w))
    # obelisks: gold foot, tapering stone, gold tip, glowing slot
    for s in (1, -1):
        c = V((s * 0.93 * (r1), -0.385 * r1, 0)); ob = Part(f"{name}_Obelisk{'L' if s > 0 else 'R'}_Pedestal", pivot=(c.x, c.y, Z)); og = Part(ob.name.replace("Obelisk", "ObeliskGold"), pivot=ob.pivot, parent=None); os_ = Part(ob.name.replace("Obelisk", "ObeliskSign"), pivot=ob.pivot, outline=False, bevel=False)
        sq = lambda h, z: [c + V((x * h, y * h, z)) for x, y in ((0, -1.414), (1.414, 0), (0, 1.414), (-1.414, 0))]
        bp.hexa(og, sq(0.2, 0.5), sq(0.2, Z + 0.1), M["gold"]); bp.hexa(og, sq(0.2, Z + 0.1), sq(0.15, Z + 0.16), M["gold"]); bp.hexa(ob, sq(0.145, Z + 0.14), sq(0.12, Z + 0.7), M["stone"]); tp = Part(f"{name}_Tip{'L' if s > 0 else 'R'}_Pedestal", pivot=(c.x, c.y, Z + 0.8)); bp.hexa(tp, sq(0.135, Z + 0.69), sq(0.14, Z + 0.73), M["gold"]); bp.hexa(tp, sq(0.14, Z + 0.73), sq(0.004, Z + 0.97), M["gold"]); bp.hexa(os_, sq(0.07, Z + 0.69), sq(0.06, Z + 0.712), mark)
        for x, y in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
            n = V((x, y, 0)).normalized(); F = lambda z: c + n * (0.145 - 0.0417 * (z - 0.14) + 0.004) + up * (Z + z); bp.bar(os_, F(0.24), F(0.54), n, 0.05, 0.02, mark); bp.bar(os_, F(0.54), F(0.6), n, 0.026, 0.02, mark)
        ob.finish(); og.finish(); os_.finish(); tp.finish(); out["tips"].append(tp); out["obelisks"].append((ob, og, os_))
    for s in (1, -1):                                                       # rear crystal clusters on the corner of the rim
        c = V((s * 0.68 * r1, 0.79 * r1, Z - 0.12)); q = Part(f"{name}_Cluster{'L' if s > 0 else 'R'}_Pedestal", pivot=c); cols = (("mid", "deep2", "deep", "deep", "deep2", "mid2"), ("mid2", "deep2", "mid", "mid", "rim", "pale"))
        for x, y, h, w, dx, dy in ((0, 0, 0.78, 0.25, 0, 0.03), (-0.14, -0.04, 0.5, 0.17, -0.18, 0), (0.15, -0.03, 0.54, 0.17, 0.17, 0.02), (0.03, -0.14, 0.34, 0.14, 0.04, -0.13), (-0.05, 0.14, 0.42, 0.15, -0.06, 0.14)): bp.cut(q, c + V((x, y, 0)), c + V((x + dx, y + dy, h)), w, (0.2 * s, -1, 0.1), CR, cols)
        q.mats.append(CR["fine"]); o = q.finish(); m = o.modifiers["BK_Bevel"]; m.width = 0.009; m.angle_limit = math.radians(13); m.material = len(q.mats) - 1; out["clusters"].append((q, c + V((0, 0, 0.5))))
    bp.finish_edges(b, (M["stone"], M["stone2"]), M["edge"], 0.014); bp.finish_edges(g, (M["gold"],), M["gold_edge"], 0.012); gl.finish(); base.finish(); out["base"] = b; return out

def animate_temple_shrine(pl, ctrl, frames=180, hit=104, feet=(), speed=26, seed=31):
    """Light wave from the stamping paw (pl["source"]): joints, slabs without a foot (feet = points), signs, then the gold tips of the obelisks rise, turn once and
    sink, the rear crystals grow, sand and gold crumbs fly."""
    L, H, nm, Z = frames, hit, pl["name"], pl["floor"]; src = Vector(pl["source"]); far = pl["half"] * 1.08 + src.length; at = lambda p: H + speed * (Vector(p[:2]) - src).length / far
    inside = lambda p, w: all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > -0.06 * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(w, w[1:] + w[:1]))
    for i, m in enumerate(pl["joint"]): a = H + speed * i / 7; glow_keys(m, [(a - 2, 0), (a + 3, 3.2 - 0.2 * i), (a + 14, 1.3), (a + 46, 0)], ctrl, 0.12, idle=(0.22, 2, -0.6 * i, L))
    for i, (q, c, w) in enumerate(pl["slabs"]):
        if any(inside(f, w) for f in feet): continue
        a = at(c); ks = [(a - 1, 0), (a + 5, 0.11), (a + 15, 0.045), (a + 34, 0)]; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], ks, ctrl); d = Vector((c.x, c.y)) - src; d = d.normalized()
        for ax, v in ((0, d.y), (1, -d.x)): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(f, -0.35 * v * k) for f, k in ks], ctrl)
    for k, m in enumerate(pl["mark"]): t = -math.pi / 2 + k * math.pi / 4; a = at((pl["half"] * math.cos(t), pl["half"] * math.sin(t))) + 3; glow_keys(m, [(a - 3, 0), (a + 3, 3.4), (a + 18, 1.5), (a + 50, 0)], ctrl, 0.14, idle=(0.3, 2, -0.8 * k, L))
    glow_keys(pl["omark"], [(H + 6, 0), (H + 16, 3.4), (H + 30, 2.0), (H + 64, 0)], ctrl, 0.14, idle=(0.3, 2, 1.0, L))
    for i, t in enumerate(pl["tips"]): a = H + 12 + 3 * i; bk.drive_keys(t.obj, "location", 2, t.obj.location[2], [(a, 0), (a + 9, 0.26), (a + 24, 0.22), (a + 42, 0)], ctrl); bk._drv(t.obj, "rotation_euler", 2, f"{'-' if i else ''}pi*smoothstep({a},{a + 40},frame)*(frame<{L + 1})", ctrl)
    for i, (q, c) in enumerate(pl["clusters"]):
        a = H + speed - 4 + 3 * i
        for ax, v in ((0, 0.12), (1, 0.12), (2, 0.5)): bk.drive_keys(q.obj, "scale", ax, 1.0, [(a, 0), (a + 5, v), (a + 10, v * 0.8), (a + 22, v * 0.8), (a + 44, 0)], ctrl)
    for k, m in pl["cry"].items(): glow_keys(m, [(H + speed - 8, 0), (H + speed, 0.45), (H + speed + 18, 0.25), (H + speed + 46, 0)], ctrl, 0.05, idle=(0.06, 2, 0, L))
    p = Vector((src.x, src.y, Z + 0.04)); snow_puff(nm, "Sand", [(p + Vector((0.42 * math.cos(t), 0.5 * math.sin(t), 0)), Vector((math.cos(t), math.sin(t), 0.55))) for t in [2 * math.pi * i / 8 for i in range(8)]], H, ctrl, pl["sand"], n=30, spread=0.35, reach=0.75, seed=seed, drop=0.3, stagger=3, size=(0.04, 0.11))
    snow_puff(nm, "Crumb", [(g.pivot + Vector((0, 0, 0.3)), Vector((g.pivot.x * 0.2, g.pivot.y * 0.2, 1))) for g, _ in pl["clusters"]] + [(t.pivot, Vector((0, 0, 1))) for t in pl["tips"]], H + 18, ctrl, pl["cry"]["mid2"], n=24, spread=0.45, reach=0.6, seed=seed + 1, drop=0.4, stagger=8, size=(0.03, 0.08))

# ----------------------------------------------------------------------------- theme: frozen throne floor (Yeti-Koenig)
FROZEN = dict(stone="#625A70", stone2="#564E63", slab="#837C92", slab2="#787187", slab_edge="#B9B5C8", edge="#8B849C", gold="#E5A12F", gold_edge="#FFE08E", snow="#FAFCFF", snow_edge="#FFFFFF")
RUNES = (((0, 0.15), (0.15, 0), (0, -0.15), (-0.15, 0), (0, 0.15)), ((-0.12, 0.12), (0.12, 0.12), (0.12, 0.0), (-0.02, 0.0), (-0.02, 0.12)), ((0.12, 0.13), (-0.12, 0.13), (-0.12, -0.13), (0.12, -0.13), (0.12, 0.02), (0.0, 0.02)),
         ((-0.1, 0.14), (0.1, -0.14)), ((-0.12, 0.14), (0.0, 0.02), (0.12, 0.14)), ((-0.11, 0.13), (0.11, 0.13), (-0.11, -0.13), (0.11, -0.13)), ((-0.12, 0.13), (0.12, 0.13)))
RUNES2 = (((-0.03, 0), (0.03, 0)), ((-0.02, 0.0), (-0.02, -0.16)), (), ((0.1, 0.14), (-0.1, -0.14)), ((0.0, 0.02), (0.0, -0.16)), (), ((0.0, 0.13), (0.0, -0.15)))
def frozen_shrine(name, radius, colors=None, seed=41, source=(0.0, 0.0)):
    """Round frozen floor: 13 straight-edged slabs with low square studs over glowing ice joints, chunky gold rim, outer ring of 20 dark blocks with ice runes,
    2 ice crystal clusters in snow at the rear, 2 broken pillars with snow caps at the front. Floor height 0.6, radius = floor. source = start of the light wave.
    Returns joint (7 materials by distance from source), mark (20), cry, slabs [(Part, centre, polygon)], clusters, pillars, blocks, snow, floor, base."""
    import blocky_parts as bp
    C = dict(FROZEN, **(colors or {})); rnd = random.Random(seed); Z = 0.6; R = radius; V = Vector; up = V((0, 0, 1)); M = {k: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=0.35 if "gold" in k else 0.75) for k, c in C.items()}; ink = bk.stud_mat(f"{name}_PedInk", bk.hex2lin("#14121C"), studs=False, rough=0.9)
    def glow(k, hx, e, base=0.4):
        c = bk.hex2lin(hx)[:3]; m = bk.glow_mat(f"{name}_Ped{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); return m
    joint, marks = [glow(f"Joint{i}", "#1FC8EE", 1.0) for i in range(7)], [glow(f"Mark{i}", "#35D6FF", 1.25) for i in range(20)]; CR = {k: glow("Cry" + k, h, 0.42) for k, h in (("pale", "#C9F4FF"), ("rim", "#86E0FF"), ("mid2", "#5FCDF8"), ("mid", "#45BDF2"), ("deep2", "#2A9BE0"), ("deep", "#1C78C0"))}
    out = dict(name=name, radius=R, floor=Z, joint=joint, mark=marks, cry=CR, slabs=[], clusters=[], pillars=[], blocks=[], source=source, snow=M["snow"], gold=M["gold"])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Gold_Pedestal"); b.prism(60, R + 0.06, Z - 0.12, (0, 0, 0), ink)
    def seg(q, a, c, r0, r1, z0, z1, m, ch=0.0, lean=0.0): f = lambda d, r, z: er(d) * r + up * z; bp.hexa(q, [f(a, r0, z0), f(c, r0, z0), f(c, r1 + lean, z0), f(a, r1 + lean, z0)], [f(a, r0, z1), f(c, r0, z1), f(c, r1 - ch, z1), f(a, r1 - ch, z1)], m)
    for i in range(20):                                                     # outer blocks with runes, gold rim above
        d = 18 * i; q = Part(f"{name}_Block{i:02d}_Pedestal", pivot=er(d) * (R + 0.2) + up * 0.24); e = rnd.uniform(-0.01, 0.012); seg(q, d - 8.4, d + 8.4, R - 0.05, R + 0.27 + e, 0.0, 0.47, M["stone" if i % 3 else "stone2"], 0.02, 0.05); bp.finish_edges(q, (M["stone"], M["stone2"]), M["edge"], 0.016)
        sg = Part(f"{name}_Rune{i:02d}_Pedestal", pivot=q.pivot, parent=q, outline=False, bevel=False); n = (er(d) + up * 0.1).normalized(); u = up.cross(n).normalized(); w = n.cross(u); c = er(d) * (R + 0.292 + e) * math.cos(math.radians(8.4)) + up * 0.235; k = i % 7
        for ln in (RUNES[k], RUNES2[k]):
            for p, o in zip(ln, ln[1:]): bp.bar(sg, c + u * p[0] + w * p[1], c + u * o[0] + w * o[1], n, 0.034, 0.03, marks[i])
        sg.finish(); out["blocks"].append((q, d)); f = lambda a, r, z: er(a) * r + up * z
        L = [d + 9 + x for x in (0.12, 6, 12, 17.88)]; bp.loft(g, [[f(a, R - 0.02, Z - 0.15), f(a, R + 0.23, Z - 0.15), f(a, R + 0.21, Z + 0.035), f(a, R + 0.02, Z + 0.05)] for a in L], M["gold"])
    # light under the joints: polar cells, material = distance from the source
    base = Part(f"{name}_Joint_Pedestal", outline=False, bevel=False); far = R + math.hypot(*source)
    for i in range(12):
        for j in range(48):
            r0, r1 = R * i / 12, R * (i + 1) / 12; a0, a1 = 7.5 * j, 7.5 * (j + 1); m = er((a0 + a1) / 2) * ((r0 + r1) / 2); vs = [er(a) * r + up * (Z - 0.014) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]; vs = vs if i else vs[1:]
            f = base.bm.faces.new([base.bm.verts.new(x) for x in vs]); f.material_index = base._mi(joint[min(6, int(7 * math.hypot(m.x - source[0], m.y - source[1]) / far))]); f.normal_update(); f.normal_flip() if f.normal.z < 0 else None
    SD = ((-0.2, 0.74), (0.24, 0.72), (-0.76, 0.22), (-0.42, 0.34), (0.0, 0.26), (0.52, 0.34), (0.84, 0.02), (-0.42, -0.2), (0.12, -0.16), (0.5, -0.26), (-0.22, -0.7), (0.34, -0.68), (-0.74, -0.36))
    for i, pl in enumerate(broken_floor(R + 0.005, [(x * R, y * R) for x, y in SD], gap=0.055, sides=60)):
        cx, cy = sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl); q = Part(f"{name}_Slab{i:02d}_Pedestal", pivot=(cx, cy, Z - 0.06), outline=False, bevel=False); poly_prism(q, pl, Z - 0.09, Z, M["slab" if i % 3 else "slab2"], M["slab_edge"], 0.018)
        for k in range(2 if i in (5, 10) else 1): x, y = SD[i][0] * R + 0.42 * k, SD[i][1] * R + 0.1 * k; t = math.radians(rnd.uniform(-8, 8)); sq = lambda h, z: [(x + h * (a * math.cos(t) - c * math.sin(t)), y + h * (a * math.sin(t) + c * math.cos(t)), z) for a, c in ((-1, -0.8), (1, -0.8), (1, 0.8), (-1, 0.8))]; bp.hexa(q, sq(0.115, Z - 0.01), sq(0.115, Z + 0.026), M["slab_edge"]); bp.hexa(q, sq(0.1, Z), sq(0.1, Z + 0.032), M["slab"])
        q.finish(); out["slabs"].append((q, V((cx, cy, Z)), pl))
    def snow(q, c, rx, ry, h, rot=0.0):
        n = 11; k = [1 + rnd.uniform(-0.16, 0.16) for _ in range(n)]; t = math.radians(rot); ring = lambda s, z: [c + V((rx * s * e * math.cos(a) * math.cos(t) - ry * s * e * math.sin(a) * math.sin(t), rx * s * e * math.cos(a) * math.sin(t) + ry * s * e * math.sin(a) * math.cos(t), z)) for e, a in zip(k, [2 * math.pi * i / n for i in range(n)])]
        bp.loft(q, [ring(0.97, -0.01), ring(1.0, h * 0.4), ring(0.82, h * 0.82), ring(0.45, h)], M["snow"])
    def col(q, a, c, w, n):                                                 # six-sided column crystal, flat facet looks to n
        u = (c - a).normalized(); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + v.y * 0.5 > 0 else -v; bp.cut(q, a, c, w, n * 0.866 - v * 0.5, CR, (("mid2", "deep2", "deep", "deep2", "deep", "rim"), ("rim", "mid", "deep2", "mid", "mid2", "pale")), waist=0.76, foot=0.9, th=0.95)
    for s in (1, -1):
        c = V((s * 0.62 * R, 0.66 * R, Z)); q = Part(f"{name}_Cluster{'L' if s > 0 else 'R'}_Pedestal", pivot=c - up * 0.05)
        for x, y, h, w, dx, dy in ((0, 0.05, 1.12, 0.36, 0.02 * s, 0.05), (0.31 * s, 0, 0.62, 0.25, 0.13 * s, 0.0), (-0.28 * s, -0.04, 0.74, 0.25, -0.09 * s, -0.02)): col(q, c + V((x, y, -0.08)), c + V((x + dx, y + dy, h)), w, V((0.3 * s, -1, 0)))
        q.mats.append(CR["pale"]); o = q.finish(); m = o.modifiers["BK_Bevel"]; m.width = 0.01; m.angle_limit = math.radians(13); m.material = len(q.mats) - 1; out["clusters"].append((q, c)); sn = Part(f"{name}_Snow{'L' if s > 0 else 'R'}_Pedestal", pivot=c)
        snow(sn, c + V((0.02 * s, -0.2, 0)), 0.52, 0.22, 0.12, 12 * s); snow(sn, c + V((0.32 * s, -0.04, 0)), 0.26, 0.24, 0.15, 40 * s); snow(sn, c + V((-0.3 * s, -0.12, 0)), 0.24, 0.16, 0.1)
        p = V((s * 0.53 * R, -0.75 * R, Z)); q = Part(f"{name}_Pillar{'L' if s > 0 else 'R'}_Pedestal", pivot=p); oc = lambda r, z, o=0.0: [p + V((r * math.cos(a) + o, r * math.sin(a), z)) for a in [math.pi / 8 + math.pi / 4 * i for i in range(8)]]; st = M["stone"]
        bp.loft(q, [oc(0.28, -0.02), oc(0.25, 0.27)], M["stone2"]); bp.loft(q, [oc(0.235, 0.26, 0.01 * s), oc(0.215, 0.57, 0.015 * s)], st); snow(sn, p + up * 0.55, 0.27, 0.26, 0.13)
        if s < 0:                                                           # broken piece beside the pillar on image left, snow drift on image right
            p2 = p + V((0.34, -0.2, 0)); bp.loft(q, [[p2 + V((r * math.cos(a), r * math.sin(a), z)) for a in [math.pi / 3 * i for i in range(6)]] for r, z in ((0.14, -0.02), (0.13, 0.13))], M["stone2"]); snow(sn, p2 + up * 0.12, 0.15, 0.14, 0.08); snow(sn, p + V((0.3, -0.27, 0)), 0.34, 0.15, 0.07)
        else: snow(sn, p + V((-0.32, -0.14, 0)), 0.36, 0.2, 0.18, -14); snow(sn, p + V((-0.1, -0.3, 0)), 0.34, 0.13, 0.1)
        bp.finish_edges(q, (M["stone"], M["stone2"]), M["edge"], 0.016); sn.finish(); out["pillars"].append((q, p))
    b.finish(); bp.finish_edges(g, (M["gold"],), M["gold_edge"], 0.014); base.finish(); out["base"] = b; return out

def animate_frozen_shrine(pl, ctrl, frames=210, hit=127, feet=(), fists=(), speed=26, flakes=26, seed=41):
    """Calm: snow falls, joints and runes breathe. At `hit` the light runs from pl["source"] through the joints, free slabs jump (feet = points that carry the figure), ice spikes
    break through the floor, rune blocks jump one after the other, the rear clusters grow, the snow caps hop, snow and ice crumbs fly at `fists` (points). Returns the timeline."""
    import blocky_parts as bp
    L, H, nm, Z, R, V, rnd = frames, hit, pl["name"], pl["floor"], pl["radius"], Vector, random.Random(seed); src = V(pl["source"]); far = R + src.length; at = lambda p: H + speed * (V(p[:2]) - src).length / far; assert H > 24 and H + speed + 50 <= L; tl = {}; up = V((0, 0, 1))
    inside = lambda p, w: all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > -0.06 * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(w, w[1:] + w[:1]))
    for i, m in enumerate(pl["joint"]): a = H + speed * i / 7; glow_keys(m, [(a - 2, 0), (a + 3, 3.6 - 0.2 * i), (a + 14, 1.5), (a + 46, 0)], ctrl, 0.06, idle=(0.22, 2, -0.6 * i, L))
    still = list(feet) + [(p.x, p.y) for _, p in pl["pillars"]] + [(c.x + dx, c.y - 0.1) for _, c in pl["clusters"] for dx in (-0.3, 0.0, 0.3)]
    for i, (q, c, w) in enumerate(pl["slabs"]):
        if any(inside(f, w) for f in still): continue
        a = at(c); ks = [(a - 1, 0), (a + 5, 0.1), (a + 15, 0.04), (a + 34, 0)]; tl[q.name] = ks; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], ks, ctrl); d = (V((c.x, c.y)) - src).normalized()
        for ax, v in ((0, d.y), (1, -d.x)): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(f, -0.4 * v * k) for f, k in ks], ctrl)
    for i, (q, d) in enumerate(pl["blocks"]):
        a = at((R * math.sin(math.radians(d)), -R * math.cos(math.radians(d)))) + 2; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], [(a - 2, 0), (a + 3, 0.0), (a + 4, -0.0), (a + 30, 0)], ctrl); o = q.pivot.normalized()
        for ax in (0, 1): bk.drive_keys(q.obj, "location", ax, q.obj.location[ax], [(a - 2, 0), (a + 4, 0.09 * o[ax]), (a + 14, 0.03 * o[ax]), (a + 30, 0)], ctrl)
        glow_keys(pl["mark"][i], [(a - 3, 0), (a + 3, 3.0), (a + 18, 1.3), (a + 48, 0)], ctrl, 0.08, idle=(0.3, 2, -0.63 * i, L))
    for i, (d, r, h) in enumerate(((0, 0.6, 0.5), (-13, 0.8, 0.62), (12, 0.84, 0.5), (68, 0.9, 0.42), (-68, 0.9, 0.42), (84, 0.9, 0.62), (-84, 0.9, 0.62), (101, 0.88, 0.5), (-101, 0.88, 0.5), (171, 0.82, 0.6), (188, 0.86, 0.48))):      # spikes: scale 0 under the slabs, shoot up
        t = math.radians(d); e = V((math.sin(t), -math.cos(t), 0)); p = e * (R * r) + up * (Z - 0.1); q = Part(f"{nm}_Spike{i + 1:02d}_Pedestal", pivot=p); C = pl["cry"]; bp.gem(q, p, e * 0.09 + up * h, 0.13, h, [C["mid"], C["rim"], C["mid2"], C["deep2"], C["pale"], C["deep2"]], waist=0.5); q.finish(); a = at(p) + 2; tl[q.name] = a
        for ax in range(3): bk.drive_keys(q.obj, "scale", ax, 0.01, [(a, 0), (a + 4, 1.45 if ax == 2 else 1.1), (a + 9, 1.2 if ax == 2 else 1.1), (a + 24, 1.2 if ax == 2 else 1.1), (a + 44, 0)], ctrl)
    for i, (q, c) in enumerate(pl["clusters"]):
        a = at(c) + 2 * i
        for ax, v in ((0, 0.1), (1, 0.1), (2, 0.42)): bk.drive_keys(q.obj, "scale", ax, 1.0, [(a, 0), (a + 5, v), (a + 10, v * 0.8), (a + 22, v * 0.8), (a + 44, 0)], ctrl)
    for k, m in pl["cry"].items(): glow_keys(m, [(H - 2, 0), (H + 6, 0.4), (H + speed + 14, 0.28), (H + speed + 44, 0)], ctrl, 0.04, idle=(0.05, 2, 0, L))
    for i in range(flakes):                                                  # falling snow: flat hexagons round the figure
        t, rr = 2.39996 * i, R * rnd.uniform(0.8, 1.2); p = V((rr * math.cos(t), rr * math.sin(t), Z)); s = rnd.uniform(0.03, 0.055); q = Part(f"{nm}_Flake{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False); hx = lambda z: [p + V((s * math.cos(math.pi * j / 3), s * math.sin(math.pi * j / 3), z)) for j in range(6)]; bp.loft(q, [hx(-0.01), hx(0.01)], pl["snow"]); q.finish()
        U = f"fmod((frame-1)/{L / (1 + i % 2):g}+{i * 7 % flakes / flakes:.4f},1)"; n = 2 + i % 2; bk._drv(q.obj, "location", 2, f"{Z + 5.2:.3f}-5.15*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.16*sin({6.2832 * n:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl); bk._drv(q.obj, "rotation_euler", ax, f"{0.6 + ax}+{6.2832 * (1 + ax):.4f}*{U}", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.08,{U})*(1-smoothstep(0.92,1,{U}))", ctrl)
    ring = lambda p, r, z: [(V((p[0] + r * math.cos(t), p[1] + r * math.sin(t), Z + 0.05)), V((math.cos(t), math.sin(t), z))) for t in [2 * math.pi * i / 7 for i in range(7)]]
    if fists:
        sn = [x for p in fists for x in ring(p, 0.5, 0.55)]; snow_puff(nm, "Puff", sn, H - 1, ctrl, pl["snow"], n=42, spread=0.4, reach=1.0, seed=seed + 1, drop=0.35, stagger=4, size=(0.06, 0.15)); snow_puff(nm, "Crumb", sn[::-1], H, ctrl, pl["cry"]["mid2"], n=22, spread=0.5, reach=1.35, seed=seed + 2, drop=0.6, stagger=4, size=(0.04, 0.09))
    ld = bpy.data.lights.new(f"{nm}_ShrineLight", 'POINT'); ld.energy = 0.0; ld.color = (0.2, 0.75, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (src.x, src.y - 0.5, Z + 0.5); bk.drive_keys(ld, "energy", None, 0.0, [(H - 1, 0), (H + 3, 70), (H + 18, 35), (H + 46, 0)], ctrl); return tl

# ----------------------------------------------------------------------------- theme: hexagon floor with dragon eggs (Kristalldrache)
DRAGON = dict(stone="#4C3B74", stone2="#423266", slab="#52427A", slab2="#4B3B70", slab_edge="#6E5C9E", stud="#6A5698", crack="#2B2146", edge="#8272B4", gold="#E5A12F", gold2="#D69227", gold_edge="#FFE08E")
DRUNES = ((((0, -0.15), (0, 0.13)), ((-0.1, 0.03), (0, 0.145), (0.1, 0.03))), (((-0.035, -0.12), (-0.11, -0.12), (-0.11, -0.02), (0, 0.14), (0.11, -0.02), (0.11, -0.12), (0.035, -0.12)),),
          (((-0.11, -0.12), (0.11, -0.12), (0.11, 0.0), (-0.11, 0.0), (-0.11, -0.12)), ((-0.07, 0.0), (-0.05, 0.12), (0.05, 0.12), (0.07, 0.0)), ((0, -0.04), (0, -0.09))), (((-0.1, -0.12), (-0.1, 0.12), (0.11, 0.12), (0.11, -0.12), (0.05, -0.12)), ((-0.01, 0.04), (0.02, 0.04))),
          (((0.11, 0.13), (-0.02, 0.0), (-0.1, -0.02)), ((-0.1, 0.13), (-0.02, 0.0)), ((0.02, -0.02), (0.1, -0.13))), (((-0.09, -0.13), (0.09, -0.13), (0.09, 0.13), (-0.09, 0.13), (-0.09, -0.13)), ((0, 0.04), (0, -0.04))), (((-0.1, 0.14), (0, 0.03), (0.1, 0.14)), ((-0.1, -0.02), (0, -0.13), (0.1, -0.02))),
          (((-0.1, 0.06), (-0.1, -0.12), (0.1, -0.12), (0.1, 0.12)), ((-0.02, 0.1), (0.01, 0.1))), (((-0.1, 0.02), (-0.1, 0.12), (0.1, 0.12), (0.1, -0.01), (0.03, -0.01)), ((0.04, -0.12), (0.07, -0.12))), (((-0.1, 0.06), (0.02, 0.06), (-0.1, -0.12), (0.11, -0.12)), ((-0.09, 0.14), (-0.06, 0.14)), ((0.04, 0.13), (0.07, 0.13))))
def dragon_shrine(name, radius, colors=None, seed=51, source=(0.0, 0.0), blocks=24):
    """Round floor of 14 big hexagon slabs with low studs and fine cracks over thin cyan joints, gold rim, outer ring of 24 blocks with cyan runes (arrow at the front),
    2 crystal dragon eggs in gold bowls on the front rim, 2 clusters of 3 cyan-tipped crystals on the rear rim. Floor height 0.6, radius = floor. source = start of the light wave.
    Returns joint (7 materials by distance from source), mark (24), cry (m* / c*), slabs [(Part, centre, polygon)], clusters, eggs [(egg Part, bowl Part, centre)], blocks, floor, base."""
    import blocky_parts as bp
    C = dict(DRAGON, **(colors or {})); rnd = random.Random(seed); Z = 0.6; R = radius; V = Vector; up = V((0, 0, 1)); M = {k: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=0.4 if "gold" in k else 0.7) for k, c in C.items()}; ink = bk.stud_mat(f"{name}_PedInk", bk.hex2lin("#100C1C"), studs=False, rough=0.9)
    def glow(k, hx, e, base=0.4):
        c = bk.hex2lin(hx)[:3]; m = bk.glow_mat(f"{name}_Ped{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); return m
    joint, marks = [glow(f"Joint{i}", "#1FD3EE", 1.25) for i in range(7)], [glow(f"Mark{i}", "#35DDFF", 1.3) for i in range(blocks)]
    CR = {k: glow("Cry" + k, h, e) for k, h, e in (("mpale", "#FF58C2", 0.36), ("mrim", "#F52EAA", 0.36), ("mmid2", "#EC1A9E", 0.35), ("mmid", "#DE0E90", 0.33), ("mdeep2", "#B01079", 0.25), ("mdeep", "#860B5E", 0.24), ("cpale", "#93F4FB", 0.5), ("crim", "#5AEBF7", 0.47), ("cmid2", "#38E2F3", 0.45), ("cmid", "#20D3EA", 0.43), ("cdeep2", "#0FB2D6", 0.4), ("cdeep", "#0A86B4", 0.38))}
    out = dict(name=name, radius=R, floor=Z, joint=joint, mark=marks, cry=CR, slabs=[], clusters=[], eggs=[], blocks=[], source=source, gold=M["gold"])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Gold_Pedestal"); b.prism(60, R + 0.06, Z - 0.12, (0, 0, 0), ink); D = 360 / blocks; P = lambda a, r, z: er(a) * r + up * z
    def face(q, co, m, inner): bp._face(q, bp._tf(q, co), m, bp._tf(q, [inner])[0])
    def edges(q, m, w, deg): q.mats.append(m); o = q.finish(); x = o.modifiers["BK_Bevel"]; x.width = w; x.angle_limit = math.radians(deg); x.material = len(q.mats) - 1; return o
    for i in range(blocks):                                                 # outer blocks with runes, gold rim above
        d = D * i; h = D / 2 - 0.55; q = Part(f"{name}_Block{i:02d}_Pedestal", pivot=er(d) * (R + 0.2) + up * 0.24); e = rnd.uniform(-0.01, 0.012); m = M["stone" if i % 3 else "stone2"]
        bp.hexa(q, [P(d - h, R - 0.05, 0), P(d + h, R - 0.05, 0), P(d + h, R + 0.33 + e, 0), P(d - h, R + 0.33 + e, 0)], [P(d - h, R - 0.05, 0.47), P(d + h, R - 0.05, 0.47), P(d + h, R + 0.26 + e, 0.47), P(d - h, R + 0.26 + e, 0.47)], m); bp.finish_edges(q, (M["stone"], M["stone2"]), M["edge"], 0.016)
        sg = Part(f"{name}_Rune{i:02d}_Pedestal", pivot=q.pivot, parent=q, outline=False, bevel=False); n = (er(d) + up * 0.15).normalized(); u = up.cross(n).normalized(); w = n.cross(u); c = er(d) * (R + 0.297 + e) * math.cos(math.radians(h)) + up * 0.235
        for ln in DRUNES[(i if i < blocks / 2 else i - blocks) % len(DRUNES)]:
            for p, o in zip(ln, ln[1:]): x = (V(o) - V(p)).normalized() * 0.012; bp.bar(sg, c + u * (p[0] - x.x) + w * (p[1] - x.y), c + u * (o[0] + x.x) + w * (o[1] + x.y), n, 0.032, 0.03, marks[i])
        sg.finish(); out["blocks"].append((q, d)); L = [d + D / 2 + x for x in (0.14, D / 3, D * 2 / 3, D - 0.14)]; bp.loft(g, [[P(a, R - 0.06, Z - 0.15), P(a, R + 0.27, Z - 0.15), P(a, R + 0.25, Z + 0.03), P(a, R - 0.02, Z + 0.055)] for a in L], M["gold" if i % 2 else "gold2"])
    base = Part(f"{name}_Joint_Pedestal", outline=False, bevel=False); far = R + math.hypot(*source)             # light under the joints: polar cells, material = distance from the source
    for i in range(12):
        for j in range(48):
            r0, r1 = R * i / 12, R * (i + 1) / 12; a0, a1 = 7.5 * j, 7.5 * (j + 1); m = er((a0 + a1) / 2) * ((r0 + r1) / 2); vs = [P(a, r, Z - 0.012) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]; vs = vs if i else vs[1:]
            f = base.bm.faces.new([base.bm.verts.new(x) for x in vs]); f.material_index = base._mi(joint[min(6, int(7 * math.hypot(m.x - source[0], m.y - source[1]) / far))]); f.normal_update(); f.normal_flip() if f.normal.z < 0 else None
    s = 0.327 * R; h = math.sqrt(3) * s; SD = [(0, y * h) for y in (-1.5, -0.5, 0.5, 1.5)] + [(x * 1.5 * s, y * h) for x in (-1, 1) for y in (-1, 0, 1)] + [(x * 3 * s, y * h) for x in (-1, 1) for y in (-0.5, 0.5)]             # flat-topped hexagon lattice
    for i, pl in enumerate(broken_floor(R + 0.005, SD, gap=0.04, sides=60)):
        cx, cy = sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl); q = Part(f"{name}_Slab{i:02d}_Pedestal", pivot=(cx, cy, Z - 0.06), outline=False, bevel=False); poly_prism(q, pl, Z - 0.09, Z, M["slab" if i % 3 else "slab2"], M["slab_edge"], 0.014)
        t0 = rnd.uniform(0, 1); ng = lambda r, z: [(cx + r * (1 + 0.12 * math.sin(2.3 * k + i)) * math.cos(t0 + math.pi / 3 * k), cy + r * (1 + 0.12 * math.sin(2.3 * k + i)) * math.sin(t0 + math.pi / 3 * k), z) for k in range(6)]
        bp.loft(q, [ng(0.15, Z - 0.01), ng(0.15, Z + 0.006)], M["crack"]); bp.loft(q, [ng(0.132, Z), ng(0.128, Z + 0.05), ng(0.105, Z + 0.062)], M["stud"])
        for k in range(3):                                                  # fine cracks from the stud towards the joints
            a = t0 + 2.1 * k + rnd.uniform(-0.4, 0.4); p = V((cx + 0.17 * math.cos(a), cy + 0.17 * math.sin(a), Z - 0.001))
            for x in range(2):
                a += rnd.uniform(-0.5, 0.5); o = p + V((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.14, 0.24); ok = all((y[0] - z[0]) * (o.y - z[1]) - (y[1] - z[1]) * (o.x - z[0]) > 0.05 * math.hypot(y[0] - z[0], y[1] - z[1]) for z, y in zip(pl, pl[1:] + pl[:1]))
                if not ok: break
                bp.bar(q, p, o, up, 0.012 - 0.004 * x, 0.005, M["crack"]); p = o
        q.finish(); out["slabs"].append((q, V((cx, cy, Z)), pl))
    T0, T1 = ("mid2", "deep2", "deep", "deep2", "mid", "rim"), ("rim", "mid", "deep2", "deep2", "mid2", "pale")
    def col(q, k, a, c, w, n):                                              # column crystal with a cyan point
        u = (c - a).normalized(); n = (n - u * n.dot(u)).normalized(); v = u.cross(n); v = v if v.x + v.y * 0.5 > 0 else -v; ring = lambda t, f: [a + (c - a) * t + (n * math.cos(x) + v * math.sin(x)) * (w / 1.732 * f) for x in [math.pi / 3 * j for j in range(6)]]; R0, R1, o = ring(0, 0.9), ring(0.74, 1), (a + c) / 2
        cut = [R0[j].lerp(R1[j], (0.7 + (0.04 if j % 2 else -0.04)) / 0.74) for j in range(6)]
        for j in range(6): i = (j + 1) % 6; face(q, [R0[j], R0[i], cut[i], cut[j]], CR["m" + T0[j]], o); face(k, [cut[j], cut[i], R1[i], R1[j]], CR["c" + T0[j]], o); face(k, [R1[j], R1[i], c], CR["c" + T1[j]], o)
    for s in (1, -1):
        e = "L" if s > 0 else "R"; c = V((s * 1.55, 2.2, Z)) * 1.0; c.x *= R / 2.75; c.y *= R / 2.75; q = Part(f"{name}_Cluster{e}_Pedestal", pivot=c - up * 0.05); k = Part(f"{name}_ClusterTip{e}_Pedestal", pivot=c - up * 0.05, parent=q)
        for x, y, hh, w, dx, dy in ((0, 0.05, 0.98, 0.32, 0.0, 0.03), (0.3, -0.06, 0.62, 0.26, 0.14, -0.02), (-0.29, 0.0, 0.7, 0.26, -0.16, 0.0)): col(q, k, c + V((x * s, y, -0.08)), c + V(((x + dx) * s, y + dy, hh)), w, V((0.3 * s, -1, 0)))
        edges(q, CR["mpale"], 0.008, 13); edges(k, CR["cpale"], 0.008, 13); out["clusters"].append((q, c))
        c = V((s * 2.05, -1.72, Z + 0.02)) * 1.0; c.x *= R / 2.75; c.y *= R / 2.75; bw = Part(f"{name}_Bowl{e}_Pedestal", pivot=c); oc = lambda r, z: [c + V((r * math.cos(a), r * math.sin(a), z)) for a in [math.pi / 5 * (j + 0.5) for j in range(10)]]
        bp.loft(bw, [oc(0.33, 0.0), oc(0.35, 0.06), oc(0.39, 0.2), oc(0.3, 0.21)], lambda j: M["gold" if j % 2 else "gold2"]); bp.finish_edges(bw, (M["gold"], M["gold2"]), M["gold_edge"], 0.012)
        q = Part(f"{name}_Egg{e}_Pedestal", pivot=c + up * 0.1); k = Part(f"{name}_EggTip{e}_Pedestal", pivot=c + up * 0.1, parent=q); n = 8; o = c + up * 0.42; pf = ((0.12, 0.08), (0.25, 0.16), (0.305, 0.28), (0.3, 0.41), (0.255, 0.53), (0.175, 0.65), (0.0, 0.8))
        pt = lambda r, i: c + V((pf[r][0] * math.cos(2 * math.pi * (i + 0.5 * (r % 2)) / n), pf[r][0] * math.sin(2 * math.pi * (i + 0.5 * (r % 2)) / n), pf[r][1])); tn = ("mmid", "mmid2", "mrim", "mmid")
        for r in range(6):                                                  # diamond scales = one triangle up + one down on the same ring edge, same colour
            for i in range(n):
                A, B = pt(r, i), pt(r, i + 1); m = CR[tn[(i * 3 + r * 2 + (i + r) // 3) % 4]]; top = pt(r + 1, i + r % 2) if r < 5 else c + up * pf[6][1]
                if r < 5: face(k if r == 4 else q, [A, B, top], CR[("cmid", "crim", "cmid2", "cpale")[i % 4]] if r == 4 else m, o)
                else: face(k, [A, B, top], CR[("cpale", "cmid", "crim", "cmid2")[i % 4]], o)
                if r: face(q if r < 5 else q, [A, B, pt(r - 1, i + (r % 2))], m, o)
        edges(q, CR["mpale"], 0.007, 24); edges(k, CR["cpale"], 0.006, 13); out["eggs"].append((q, bw, c))
    b.finish(); bp.finish_edges(g, (M["gold"], M["gold2"]), M["gold_edge"], 0.014); base.finish(); out["base"] = b; return out

def animate_dragon_shrine(pl, ctrl, frames=210, hit=108, feet=(), speed=26, motes=18, seed=51):
    """Calm: crystal motes rise, joints and runes breathe. At `hit` the light runs from pl["source"] through the hexagon joints, free slabs jump (feet = points that carry the figure),
    crystals break through the floor, rune blocks jump one after the other, the rear clusters grow; then both eggs glow from inside, hop and rock in their bowls."""
    import blocky_parts as bp
    L, H, nm, Z, R, V, rnd = frames, hit, pl["name"], pl["floor"], pl["radius"], Vector, random.Random(seed); src = V(pl["source"]); far = R + src.length; at = lambda p: H + speed * (V(p[:2]) - src).length / far; assert H > 24 and H + speed + 50 <= L; up = V((0, 0, 1)); C = pl["cry"]
    inside = lambda p, w: all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > -0.06 * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(w, w[1:] + w[:1]))
    for i, m in enumerate(pl["joint"]): a = H + speed * i / 7; glow_keys(m, [(a - 2, 0), (a + 3, 3.6 - 0.2 * i), (a + 14, 1.5), (a + 46, 0)], ctrl, 0.05, idle=(0.25, 2, -0.6 * i, L))
    for i, (q, c, w) in enumerate(pl["slabs"]):
        if any(inside(f, w) for f in feet): continue
        a = at(c); ks = [(a - 1, 0), (a + 5, 0.11), (a + 15, 0.04), (a + 34, 0)]; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], ks, ctrl); d = (V((c.x, c.y)) - src).normalized()
        for ax, v in ((0, d.y), (1, -d.x)): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(f, -0.35 * v * k) for f, k in ks], ctrl)
    for i, (q, d) in enumerate(pl["blocks"]):
        a = at((R * math.sin(math.radians(d)), -R * math.cos(math.radians(d)))) + 2; o = q.pivot.normalized()
        for ax in (0, 1): bk.drive_keys(q.obj, "location", ax, q.obj.location[ax], [(a - 2, 0), (a + 4, 0.09 * o[ax]), (a + 14, 0.03 * o[ax]), (a + 30, 0)], ctrl)
        glow_keys(pl["mark"][i], [(a - 3, 0), (a + 3, 3.0), (a + 18, 1.3), (a + 48, 0)], ctrl, 0.06, idle=(0.3, 2, -0.63 * i, L))
    G = {k: [C[k + x] for x in ("mid", "rim", "mid2", "deep2", "pale", "deep2")] for k in "mc"}
    for i, (d, r, h) in enumerate(((0, 0.8, 0.55), (-14, 0.9, 0.4), (14, 0.9, 0.42), (64, 0.88, 0.6), (-64, 0.88, 0.6), (80, 0.92, 0.42), (-80, 0.92, 0.42), (98, 0.88, 0.56), (-98, 0.88, 0.56), (168, 0.9, 0.5), (192, 0.9, 0.5))):      # crystals: scale 0 under the floor, shoot up
        t = math.radians(d); e = V((math.sin(t), -math.cos(t), 0)); p = e * (R * r) + up * (Z - 0.1); q = Part(f"{nm}_Spike{i + 1:02d}_Pedestal", pivot=p); bp.gem(q, p, e * 0.09 + up * h, 0.15, h, G["c" if i % 3 == 0 else "m"], waist=0.5); q.finish(); a = at(p) + 2
        for ax in range(3): bk.drive_keys(q.obj, "scale", ax, 0.0, [(a, 0), (a + 4, 1.45 if ax == 2 else 1.1), (a + 9, 1.2 if ax == 2 else 1.1), (a + 24, 1.2 if ax == 2 else 1.1), (a + 44, 0)], ctrl)
    for i, (q, c) in enumerate(pl["clusters"]):
        a = at(c) + 2 * i
        for ax, v in ((0, 0.1), (1, 0.1), (2, 0.42)): bk.drive_keys(q.obj, "scale", ax, 1.0, [(a, 0), (a + 5, v), (a + 10, v * 0.8), (a + 22, v * 0.8), (a + 44, 0)], ctrl)
    for k, m in C.items(): glow_keys(m, [(H - 2, 0), (H + 6, 0.35), (H + speed + 14, 0.2), (H + speed + 44, 0)], ctrl, 0.02, idle=(0.04, 2, 0, L))
    for i, (q, bw, c) in enumerate(pl["eggs"]):                              # eggs: own materials, glow pulses 3 x, rocking with a hop
        a = H + 30 + 7 * i; b = L - 16; U = f"smoothstep({a},{a + 8},frame)*(1-smoothstep({b - 18},{b},frame))"; W = f"(frame-{a})*{2 * math.pi / 15:.4f}"
        for n, o in enumerate([x for x in bpy.data.objects if x.name.startswith(f"{nm}_Egg") and ("L" if i == 0 else "R") + "_Pedestal" in x.name and x.type == 'MESH']):
            for j, m in enumerate(o.data.materials):
                if not m or m not in C.values(): continue
                m2 = m.copy(); m2.name = f"{m.name}_Egg{i}{n}"; o.data.materials[j] = m2; b_ = bk._principled(m2).inputs['Emission Strength']; b0 = b_.default_value
                if m2.node_tree.animation_data: m2.node_tree.animation_data_clear()
                b_.default_value = b0; bk._drv(b_, "default_value", None, f"{b0:.3f}+0.75*{U}*(0.6+0.4*sin({W}))", ctrl)
        for ax, v, k in ((0, 0.13, 0.0), (1, 0.2, 0.9)): bk._drv(q.obj, "rotation_euler", ax, f"{v}*{U}*sin({W}+{k})", ctrl)
        bk._drv(q.obj, "location", 2, f"{q.obj.location[2]:.4f}+0.05*{U}*abs(sin({W}))", ctrl)
    for i in range(motes):                                                  # crystal motes rise round the figure
        t, rr = 2.39996 * i, R * rnd.uniform(0.72, 1.08); p = V((rr * math.cos(t), rr * math.sin(t), Z)); s = rnd.uniform(0.035, 0.06); q = Part(f"{nm}_Mote{i + 1:02d}_Pedestal", pivot=p, outline=False, bevel=False); bp.gem(q, p - up * s * 1.6, up * s * 3.2, s * 1.5, s * 3.2, G["c" if i % 2 else "m"], waist=0.5); q.finish()
        U = f"fmod((frame-1)/{L / (1 + i % 2):g}+{i * 7 % motes / motes:.4f},1)"; bk._drv(q.obj, "location", 2, f"{Z + 0.1:.3f}+{rnd.uniform(2.2, 4.0):.2f}*{U}", ctrl); bk._drv(q.obj, "rotation_euler", 2, f"{6.2832 * 2:.4f}*{U}", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.12*sin({6.2832 * 2:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.12,{U})*(1-smoothstep(0.7,1,{U}))", ctrl)
    ld = bpy.data.lights.new(f"{nm}_ShrineLight", 'POINT'); ld.energy = 0.0; ld.color = (0.2, 0.8, 1.0); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (src.x, src.y - 0.7, Z + 0.4); bk.drive_keys(ld, "energy", None, 0.0, [(H - 1, 0), (H + 3, 60), (H + 18, 28), (H + 46, 0)], ctrl)

# ----------------------------------------------------------------------------- theme: graveyard floor with skull piles (Knochendrache)
GRAVE = dict(stone="#71626F", stone2="#675965", slab="#80707F", slab2="#766775", slab_edge="#A696A4", crack="#4A3E49", edge="#AC9CAB", iron="#655864", iron2="#5B4F5A", iron_edge="#A393A2", rivet="#978795", bone="#E0C9AC", bone2="#C2A88D", bone3="#ECD8BD", bone_edge="#FBEFDB", rock="#5A4D58")
GRUNES = ((((0, -0.13), (0, 0.12)), ((-0.1, 0.03), (0, 0.14), (0.1, 0.03))), (((-0.1, 0.13), (0, 0.0), (0, -0.13)), ((0.1, 0.13), (0, 0.0))), (((0.02, 0.06), (-0.06, 0.12), (-0.11, 0.04), (-0.07, -0.07), (0, -0.13), (0.08, -0.06), (0.1, 0.05), (0.04, 0.12)), ((-0.01, 0.04), (0.04, -0.01))),
          (((-0.1, 0.13), (0.1, -0.13)), ((0.11, 0.1), (-0.11, -0.1))), (((-0.09, 0.13), (-0.09, -0.13)), ((-0.09, 0.12), (0.08, 0.09), (0.0, 0.0), (0.1, -0.13)), ((-0.09, -0.01), (0.0, 0.0))), (((-0.1, 0.13), (-0.04, 0.02), (0.06, 0.02), (0.09, 0.13)), ((-0.04, 0.02), (-0.09, -0.13)), ((0.06, 0.02), (0.1, -0.13))),
          (((0, 0.13), (0, -0.13)), ((-0.1, 0.08), (0.1, -0.06)), ((0.1, 0.08), (-0.1, -0.06))), (((-0.1, -0.13), (0.0, 0.13), (0.1, -0.13)), ((-0.06, -0.03), (0.06, -0.03))), (((-0.1, -0.12), (-0.1, 0.12), (0.1, 0.12)), ((-0.1, 0.02), (0.06, 0.02), (0.08, -0.12), (-0.04, -0.12))),
          (((-0.07, 0.0), (-0.08, 0.12), (0.07, 0.12), (0.08, 0.0), (0.08, -0.12), (-0.08, -0.12), (-0.07, 0.0), (0.08, 0.0)),), (((-0.08, -0.13), (-0.08, 0.13), (0.07, 0.07), (-0.08, 0.0), (0.09, -0.07), (-0.08, -0.13)),), (((-0.08, -0.13), (-0.08, 0.12), (0.08, 0.12), (0.08, 0.02), (-0.08, 0.02)), ((0.0, 0.02), (0.1, -0.13))),
          (((-0.1, 0.0), (0, 0.13), (0.1, 0.0), (0, -0.13), (-0.1, 0.0)), ((-0.03, -0.01), (0.03, 0.01))), (((0.1, 0.12), (-0.09, 0.12), (-0.09, -0.12), (0.1, -0.12), (0.1, 0.0), (-0.02, 0.0)),))

def skull_stone(q, ink, c, yaw, s, M):
    """Little block skull standing on c: round cranium, dark sockets and nose, cheeks, four teeth. yaw in degrees (0 = looks to -Y), s = width."""
    import blocky_parts as bp
    V = Vector; a = math.radians(yaw); fw, rt, up = V((math.sin(a), -math.cos(a), 0)), V((math.cos(a), math.sin(a), 0)), V((0, 0, 1)); f = lambda x, y, z: c + (rt * x + fw * y + up * z) * s
    ring = lambda z, rx, ry, yc: [f(rx * math.sin(t), yc + ry * math.cos(t), z) for t in [math.pi / 4 * (j + 0.5) for j in range(8)]]; T = ("bone", "bone2", "bone2", "bone2", "bone", "bone", "bone3", "bone3")
    bp.loft(q, [ring(0.2, 0.36, 0.4, -0.04), ring(0.4, 0.5, 0.52, -0.02), ring(0.68, 0.49, 0.5, -0.03), ring(0.86, 0.36, 0.38, -0.04), ring(0.93, 0.18, 0.2, -0.05)], lambda j: M[T[j]])
    box = lambda x0, x1, y0, y1, z0, z1, m, k=0.9: bp.hexa(q, [f(x, y, z0) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [f((x0 + x1) / 2 + (x - (x0 + x1) / 2) * k, y, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], M[m])
    box(-0.23, 0.23, 0.0, 0.47, 0.1, 0.36, "bone", 1.25)
    for x in (-0.17, -0.057, 0.057, 0.17): box(x - 0.048, x + 0.048, 0.2, 0.46 - abs(x) * 0.2, 0.0, 0.16, "bone3", 1.0)
    for g in (1, -1):
        n = (fw + rt * g * 0.42).normalized(); u = up.cross(n).normalized() * g; u = u if u.dot(rt) * g > 0 else -u; o = f(g * 0.235, 0.452, 0.47); P = [o + (u * x + up * z) * s for x, z in ((-0.13, 0.07), (-0.14, -0.07), (0.0, -0.15), (0.14, -0.08), (0.14, 0.07), (0.02, 0.13))]; bp.loft(ink, [[p - n * 0.06 * s for p in P], [p + n * 0.016 * s for p in P]], M["ink"])
        box(*sorted((g * 0.2, g * 0.4)), 0.12, 0.42, 0.24, 0.36, "bone2", 0.85)
    P = [f(x, 0.0, z) for x, z in ((0, 0.4), (-0.07, 0.25), (0, 0.28), (0.07, 0.25))]; bp.loft(ink, [[p + fw * 0.4 * s for p in P], [p + fw * 0.495 * s for p in P]], M["ink"])

def grave_shrine(name, radius, colors=None, seed=23, source=(0.0, 0.0), blocks=28):
    """Round graveyard floor: 18 broken slabs with fine cracks, only some joints glow green (they fade into the dark), iron rim with one rivet per piece, outer ring of 28 rune blocks (arrow at the front),
    2 piles of 3 skulls front left / right, 2 clusters of 4 green crystals rear left / right. Floor height 0.6, radius = floor. source = start of the light wave.
    Returns joint (7 materials by distance from source), mark (one per block), cry, slabs [(Part, centre, polygon)], clusters [(Part, centre)], skulls [(Part, centre)], blocks [(Part, angle)], base."""
    import blocky_parts as bp
    C = dict(GRAVE, **(colors or {})); rnd = random.Random(seed); Z = 0.6; R = radius; V = Vector; up = V((0, 0, 1)); M = {k: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=0.72) for k, c in C.items()}; ink = M["ink"] = bk.stud_mat(f"{name}_PedInk", bk.hex2lin("#120E14"), studs=False, rough=0.9)
    for k in C: bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.15
    def glow(k, hx, e, base=0.4):
        c = bk.hex2lin(hx)[:3]; m = bk.glow_mat(f"{name}_Ped{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); return m
    joint, marks = [glow(f"Joint{i}", "#7BE02A", 1.1) for i in range(7)], [glow(f"Mark{i}", "#7BE02A", 0.9) for i in range(blocks)]; CR = {k: glow("Cry" + k, h, e) for k, h, e in (("pale", "#C6FF62", 0.5), ("rim", "#9DF53A", 0.46), ("mid2", "#83E82C", 0.44), ("mid", "#6BD620", 0.42), ("deep2", "#4CB017", 0.36), ("deep", "#348A12", 0.32))}
    out = dict(name=name, radius=R, floor=Z, joint=joint, mark=marks, cry=CR, slabs=[], clusters=[], skulls=[], skull_yaw=[], blocks=[], source=source, bone=M["bone"])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); P = lambda a, r, z: er(a) * r + up * z; D = 360 / blocks; b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Rim_Pedestal"); b.prism(60, R + 0.06, Z - 0.12, (0, 0, 0), ink)
    for i in range(blocks):                                                 # outer blocks with runes, iron rim above
        d = D * i; h = D / 2 - 0.5; q = Part(f"{name}_Block{i:02d}_Pedestal", pivot=er(d) * (R + 0.2) + up * 0.22); e = rnd.uniform(-0.012, 0.014); m = M["stone" if i % 3 else "stone2"]; t = 0.5
        bp.hexa(q, [P(d - h, R - 0.05, 0), P(d + h, R - 0.05, 0), P(d + h, R + 0.31 + e, 0), P(d - h, R + 0.31 + e, 0)], [P(d - h, R - 0.05, t), P(d + h, R - 0.05, t), P(d + h, R + 0.23 + e, t), P(d - h, R + 0.23 + e, t)], m); bp.finish_edges(q, (M["stone"], M["stone2"]), M["edge"], 0.014)
        sg = Part(f"{name}_Rune{i:02d}_Pedestal", pivot=q.pivot, parent=q, outline=False, bevel=False); n = (er(d) + up * 0.186).normalized(); u = up.cross(n).normalized(); w = n.cross(u); c = er(d) * (R + 0.2735 + e) * math.cos(math.radians(h)) + up * 0.235
        for ln in GRUNES[(-i if i <= blocks / 2 else blocks - i) % len(GRUNES)]:
            for p, o in zip(ln, ln[1:]): x = (V(o) - V(p)).normalized() * 0.01; bp.bar(sg, c + u * (p[0] - x.x) + w * (p[1] - x.y), c + u * (o[0] + x.x) + w * (o[1] + x.y), n, 0.03, 0.03, marks[i])
        sg.finish(); out["blocks"].append((q, d)); o = rnd.uniform(-0.012, 0.012); L = [d + x for x in (0.35 - D / 2, 0, D / 2 - 0.35)]; bp.loft(g, [[P(a, R - 0.07, Z - 0.13), P(a, R + 0.3 + o, Z - 0.13), P(a, R + 0.27 + o, Z + 0.07 + o), P(a, R - 0.02, Z + 0.09 + o)] for a in L], M["iron" if i % 2 else "iron2"])
        rr = lambda r, z: [P(d, R + 0.12, Z + z) + V((r * math.cos(x), r * math.sin(x), 0)) for x in [math.pi / 3 * j for j in range(6)]]; bp.loft(g, [rr(0.045, 0.05), rr(0.042, 0.11), rr(0.022, 0.13)], M["rivet"])
    base = Part(f"{name}_Joint_Pedestal", outline=False, bevel=False); far = R + math.hypot(*source)             # light under the joints: polar cells, glowing only in patches
    for i in range(16):
        for j in range(72):
            r0, r1 = R * i / 16, R * (i + 1) / 16; a0, a1 = 5 * j, 5 * (j + 1); m = er((a0 + a1) / 2) * ((r0 + r1) / 2); vs = [P(a, r, Z - 0.014) for a, r in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))]; vs = vs if i else vs[1:]; x, y = m.x * 2.5 / R, m.y * 2.5 / R
            lit = math.sin(1.9 * x + 0.8 * y + seed) + math.sin(2.3 * y - 1.1 * x + 1.7 * seed) + 0.5 * math.sin(4.1 * x + 3.3 * y) > 0.12; f = base.bm.faces.new([base.bm.verts.new(x) for x in vs]); f.material_index = base._mi(joint[min(6, int(7 * math.hypot(m.x - source[0], m.y - source[1]) / far))] if lit else ink); f.normal_update(); f.normal_flip() if f.normal.z < 0 else None
    SD = [(0.05, -0.1)] + [((1.08 + rnd.uniform(-0.12, 0.12)) * math.sin(t), (1.08 + rnd.uniform(-0.12, 0.12)) * math.cos(t)) for t in [math.pi / 3 * k + rnd.uniform(-0.16, 0.16) for k in range(6)]] + [((2.0 + rnd.uniform(-0.12, 0.12)) * math.sin(t), (2.0 + rnd.uniform(-0.12, 0.12)) * math.cos(t)) for t in [math.pi / 5.5 * k + 0.25 + rnd.uniform(-0.13, 0.13) for k in range(11)]]
    for i, pl in enumerate(broken_floor(R + 0.005, [(x * R / 2.5, y * R / 2.5) for x, y in SD], gap=0.06, sides=60)):
        cx, cy = sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl); q = Part(f"{name}_Slab{i:02d}_Pedestal", pivot=(cx, cy, Z - 0.06), outline=False, bevel=False); dz = 0.0; poly_prism(q, pl, Z - 0.09, Z + dz, M["slab" if i % 3 else "slab2"], M["slab_edge"], 0.016)
        for k in range(3):                                                  # fine cracks from the edge into the slab
            e = rnd.randrange(len(pl)); p0, p1 = V(pl[e]), V(pl[(e + 1) % len(pl)]); p = p0.lerp(p1, rnd.uniform(0.3, 0.7)); w = (V((cx, cy)) - p); a = math.atan2(w.y, w.x) + rnd.uniform(-0.5, 0.5); p = V((p.x, p.y, Z - 0.001)) + V((math.cos(a), math.sin(a), 0)) * 0.03
            for x in range(3): a += rnd.uniform(-0.6, 0.6); o = p + V((math.cos(a), math.sin(a), 0)) * min(0.2, w.length * 0.32); bp.bar(q, p, o, up, 0.014 - 0.004 * x, 0.005, M["crack"]); p = o
        q.finish(); out["slabs"].append((q, V((cx, cy, Z)), pl))
    cols = (("mid2", "deep2", "deep", "deep2", "mid", "rim"), ("rim", "mid", "deep2", "deep2", "mid2", "pale"))
    for s in (1, -1):
        e = "L" if s > 0 else "R"; k = R / 2.5; c = V((s * 1.5 * k, 1.78 * k, Z)); q = Part(f"{name}_Cluster{e}_Pedestal", pivot=c - up * 0.05); st = Part(f"{name}_Rock{e}_Pedestal", pivot=c)
        for x, y, hh, w, dx, dy in ((0, 0.06, 0.98, 0.36, 0.0, 0.02), (0.31, -0.04, 0.56, 0.27, 0.14, -0.02), (-0.3, 0.0, 0.66, 0.25, -0.11, 0.0), (0.03, -0.2, 0.28, 0.19, 0.0, -0.05)):
            A, T = c + V((x * s, y, -0.06)), c + V(((x + dx) * s, y + dy, hh)); bp.cut(q, A, T, w, V((0.2 * s, -1, 0)), CR, cols, waist=0.6, foot=0.7, th=0.95); rk = lambda r, z: [V((A.x + r * math.cos(t), A.y + r * math.sin(t), Z + z)) for t in [math.pi / 3 * j + x * 3 for j in range(6)]]; bp.loft(st, [rk(w * 0.62, -0.02), rk(w * 0.55, 0.05)], M["rock"])
        st.finish(); q.mats.append(CR["pale"]); o = q.finish(); x = o.modifiers["BK_Bevel"]; x.width = 0.008; x.angle_limit = math.radians(13); x.material = len(q.mats) - 1; out["clusters"].append((q, c))
        for i, (x, y, z, yaw) in enumerate(((-0.17, -0.14, 0.0, -10), (0.17, 0.12, 0.0, 22), (-0.02, 0.0, 0.32, 4))):
            c = V((s * (1.83 * k + x), -1.18 * k + y, Z + z)); q = Part(f"{name}_Skull{e}{i}_Pedestal", pivot=c); iq = Part(f"{name}_SkullInk{e}{i}_Pedestal", pivot=c, parent=q, outline=False, bevel=False); skull_stone(q, iq, c, s * yaw + s * 8, 0.4, M); bp.finish_edges(q, (M["bone"], M["bone2"], M["bone3"]), M["bone_edge"], 0.007); iq.finish(); out["skulls"].append((q, c)); out["skull_yaw"].append(s * yaw + s * 8)
    b.finish(); bp.finish_edges(g, (M["iron"], M["iron2"], M["rivet"]), M["iron_edge"], 0.012); base.finish(); out["base"] = b; return out

def animate_grave_shrine(pl, ctrl, frames=210, hit=108, feet=(), speed=26, wisps=16, seed=61):
    """Calm: little soul flames rise, joints and runes breathe. At `hit` the light runs from pl["source"] through the joints, free slabs jump (feet = points that carry the figure), rune blocks jump one after the other,
    soul flames shoot out of the floor, crystals grow; the skull piles clatter: the top skull is thrown up, all rock and hop, green eyes light up in their sockets."""
    import blocky_parts as bp
    L, H, nm, Z, R, V, rnd = frames, hit, pl["name"], pl["floor"], pl["radius"], Vector, random.Random(seed); src = V(pl["source"]); far = R + src.length; at = lambda p: H + speed * (V(p[:2]) - src).length / far; assert H > 24 and H + speed + 64 <= L; up = V((0, 0, 1)); C = pl["cry"]
    inside = lambda p, w: all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > -0.06 * math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(w, w[1:] + w[:1])); inpoly = lambda p, w: inside(p, w) or inside(p, w[::-1])
    carry = [tuple(f) for f in feet] + [tuple(c.xy) for _, c in pl["skulls"] + pl["clusters"]]                                  # slabs under feet, skulls and crystals stay
    for i, m in enumerate(pl["joint"]): a = H + speed * i / 7; glow_keys(m, [(a - 2, 0), (a + 3, 3.0 - 0.2 * i), (a + 14, 1.3), (a + 46, 0)], ctrl, 0.03, idle=(0.25, 2, -0.6 * i, L))
    for i, (q, c, w) in enumerate(pl["slabs"]):
        if any(inpoly(f, w) for f in carry): continue
        a = at(c); ks = [(a - 1, 0), (a + 5, 0.11), (a + 15, 0.04), (a + 34, 0)]; bk.drive_keys(q.obj, "location", 2, q.obj.location[2], ks, ctrl); d = (V((c.x, c.y)) - src).normalized()
        for ax, v in ((0, d.y), (1, -d.x)): bk.drive_keys(q.obj, "rotation_euler", ax, 0.0, [(f, -0.35 * v * k) for f, k in ks], ctrl)
    for i, (q, d) in enumerate(pl["blocks"]):
        a = at((R * math.sin(math.radians(d)), -R * math.cos(math.radians(d)))) + 2; o = q.pivot.normalized()
        for ax in (0, 1): bk.drive_keys(q.obj, "location", ax, q.obj.location[ax], [(a - 2, 0), (a + 4, 0.09 * o[ax]), (a + 14, 0.03 * o[ax]), (a + 30, 0)], ctrl)
        glow_keys(pl["mark"][i], [(a - 3, 0), (a + 3, 2.6), (a + 18, 1.1), (a + 48, 0)], ctrl, 0.03, idle=(0.3, 2, -0.63 * i, L))
    cols = (("mid", "deep2", "deep2", "mid", "rim", "mid2"), ("mid2", "mid", "deep2", "mid", "pale", "rim"))
    def flame(q, p, s, h):                                                  # three curled pieces round a core, like a candle flame cut from blocks
        bp.cut(q, p - up * 0.02, p + V((0.1 * s, 0, h)), s, V((0.2, -1, 0)), C, cols, waist=0.32, foot=0.55, th=0.9)
        for x, y, k in ((0.42, -0.1, 0.62), (-0.4, 0.1, 0.5)): bp.cut(q, p + V((x * s, y * s, -0.02)), p + V((x * 1.5 * s, y * s, h * k)), s * 0.62, V((x, -1, 0)), C, cols, waist=0.32, foot=0.6, th=0.9)
    for i, (d, r, h) in enumerate(((0, 0.82, 0.62), (-13, 0.93, 0.4), (14, 0.92, 0.44), (80, 0.9, 0.62), (-80, 0.9, 0.62), (97, 0.93, 0.44), (-97, 0.93, 0.44), (112, 0.88, 0.56), (-112, 0.88, 0.56), (168, 0.9, 0.5), (192, 0.9, 0.5))):      # soul flames shoot out of the floor
        t = math.radians(d); p = V((math.sin(t), -math.cos(t), 0)) * (R * r) + up * (Z - 0.02); q = Part(f"{nm}_Flame{i + 1:02d}_Pedestal", pivot=p); flame(q, p, 0.24, h); q.finish(); a = at(p) + 2; U = f"smoothstep({a:.1f},{a + 5:.1f},frame)*(1-smoothstep({a + 24:.1f},{a + 42:.1f},frame))"
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"{U}*(1+{0.22 if ax == 2 else -0.1}*sin({2 * math.pi / 9:.4f}*frame+{i}))", ctrl)
        bk._drv(q.obj, "rotation_euler", 1, f"0.14*sin({2 * math.pi / 13:.4f}*frame+{1.7 * i:.1f})*{U}", ctrl)
    for i, (q, c) in enumerate(pl["clusters"]):
        a = at(c) + 2 * i
        for ax, v in ((0, 0.1), (1, 0.1), (2, 0.42)): bk.drive_keys(q.obj, "scale", ax, 1.0, [(a, 0), (a + 5, v), (a + 10, v * 0.8), (a + 22, v * 0.8), (a + 44, 0)], ctrl)
    for k, m in C.items(): glow_keys(m, [(H - 2, 0), (H + 6, 0.35), (H + speed + 14, 0.2), (H + speed + 44, 0)], ctrl, 0.02, idle=(0.04, 2, 0, L))
    eye = C["pale"].copy(); eye.name = f"{nm}_PedSkullEye"; eye.node_tree.animation_data_clear(); s_ = bk._principled(eye).inputs; s_["Emission Color"].default_value = (*bk.hex2lin("#8BF02A")[:3], 1); s_["Emission Strength"].default_value = 1.5
    for i, (q, c) in enumerate(pl["skulls"]):                               # skulls: hop + rock, the top one is thrown up and lands again
        top = i % 3 == 2; a = at(c) + 1.5 * (i % 3); b = a + 62; U = f"smoothstep({a:.1f},{a + 5:.1f},frame)*(1-smoothstep({b - 26:.1f},{b:.1f},frame))"; w = 2 * math.pi / (11 + i % 3); W = f"(frame-{a:.1f})*{w:.4f}"
        for ax, v, k in ((0, 0.10, 0.0), (1, 0.15, 0.9), (2, 0.12, 2.0)): bk._drv(q.obj, "rotation_euler", ax, f"{v}*{U}*sin({W}+{k + i})", ctrl)
        T = f"min(max((frame-{a:.1f})/20,0),1)"; bk._drv(q.obj, "location", 2, f"{q.obj.location[2]:.4f}+{0.07 if top else 0.035}*{U}*abs(sin({W}))" + (f"+2.0*{T}*(1-{T})" if top else ""), ctrl)
        if top: bk._drv(q.obj, "rotation_euler", 2, f"6.28319*smoothstep(0,1,{T})*(frame<{L - 2})+0.1*{U}*sin({W})", ctrl)          # spins once in the air
        y = math.radians(pl["skull_yaw"][i]); fw, rt = V((math.sin(y), -math.cos(y), 0)), V((math.cos(y), math.sin(y), 0)); S = 0.4
        for g in (1, -1):
            n = (fw + rt * g * 0.42).normalized(); o = c + (rt * g * 0.235 + fw * 0.47 + up * 0.47) * S; e = Part(f"{nm}_SkullEye{i}{'LR'[g < 0]}_Pedestal", pivot=o, parent=q, outline=False, bevel=False); u = up.cross(n).normalized(); bp.loft(e, [[o + (u * x + up * z) * S * k + n * t * S for x, z in ((-0.085, 0), (0, -0.1), (0.085, 0), (0, 0.1))] for k, t in ((1, -0.02), (0.8, 0.04))], eye); e.finish()
            for ax in range(3): bk.drive_keys(e.obj, "scale", ax, 0.0, [(a, 0), (a + 5, 1.15), (a + 12, 1.0), (b - 14, 1.0), (b, 0)], ctrl)
    for i in range(wisps):                                                  # soul flames rise round the figure
        t, rr = 2.39996 * i, R * rnd.uniform(0.72, 1.06); p = V((rr * math.cos(t), rr * math.sin(t), Z)); s = rnd.uniform(0.07, 0.11); q = Part(f"{nm}_Wisp{i + 1:02d}_Pedestal", pivot=p, bevel=False); flame(q, p, s, s * 2.1); q.finish()
        U = f"fmod((frame-1)/{L / (1 + i % 2):g}+{i * 7 % wisps / wisps:.4f},1)"; bk._drv(q.obj, "location", 2, f"{Z + 0.1:.3f}+{rnd.uniform(1.8, 3.4):.2f}*{U}", ctrl); bk._drv(q.obj, "rotation_euler", 1, f"0.3*sin({6.2832 * 3:.4f}*{U}+{i})", ctrl)
        for ax in (0, 1): bk._drv(q.obj, "location", ax, f"{p[ax]:.4f}+0.14*sin({6.2832 * 2:.4f}*{U}+{i + 1.6 * ax:.2f})", ctrl)
        for ax in range(3): bk._drv(q.obj, "scale", ax, f"smoothstep(0,0.12,{U})*(1-smoothstep(0.6,1,{U}))", ctrl)
    ld = bpy.data.lights.new(f"{nm}_ShrineLight", 'POINT'); ld.energy = 0.0; ld.color = (0.3, 1.0, 0.1); ld.shadow_soft_size = 0.3; lo = bpy.data.objects.new(ld.name, ld); bk._MODEL.objects.link(lo); lo.location = (src.x, src.y - 0.7, Z + 0.4); bk.drive_keys(ld, "energy", None, 0.0, [(H - 1, 0), (H + 3, 45), (H + 18, 22), (H + 46, 0)], ctrl)

# ----------------------------------------------------------------------------- theme: cherry-blossom courtyard (Kirschdrache)
BLOSSOM = dict(stone="#A98393", stone2="#987483", slab="#BC97A5", slab2="#AD8897", slab_edge="#D7B6C2", crack="#6E4C5A", edge="#DABAC6", gold="#F2B33D", gold2="#D9982A", gold_edge="#FFD983",
               red="#B8142F", red2="#96102A", red_edge="#E0485F", petal="#F49AC1", petal2="#E57DAE", petal_in="#FBD3E2", petal_edge="#FFC6DC", heart="#F2B33D", wine="#5E0E1F", wine2="#4A0A18", wine_edge="#8C2A40")
PETAL = ((0.14, 0.0), (0.3, -0.26), (0.62, -0.4), (0.92, -0.3), (1.0, -0.1), (0.9, 0.0), (1.0, 0.1), (0.92, 0.3), (0.62, 0.4), (0.3, 0.26))

def blossom(q, c, n, r, M, cup=18, turn=0.0, th=0.1, inner=True):
    """Cherry blossom of blocks: 5 notched petals (slightly cupped, light inner patch), gold centre with a ring of stamens. c = centre, n = the way it looks, r = radius.
    M needs petal, petal2, petal_in, gold (keys of materials)."""
    import blocky_parts as bp
    V = Vector; n = V(n).normalized(); a = V((0, 0, 1)) if abs(n.z) < 0.9 else V((1, 0, 0)); u0 = (a - n * a.dot(n)).normalized(); v0 = n.cross(u0)
    for i in range(5):
        t = turn + 2 * math.pi * i / 5; u = u0 * math.cos(t) + v0 * math.sin(t); v = n.cross(u); k = math.radians(cup); uu = u * math.cos(k) + n * math.sin(k); nn = n * math.cos(k) - u * math.sin(k)
        P = lambda x, y, h: c + (uu * x + v * y) * r + nn * h * r
        bp.loft(q, [[P(x, y, -th) for x, y in PETAL], [P(x, y, 0) for x, y in PETAL]], M["petal" if i % 2 else "petal2"])
        if inner: bp.loft(q, [[P(0.14 + (x - 0.14) * 0.5, y * 0.55, 0.0) for x, y in PETAL], [P(0.14 + (x - 0.14) * 0.5, y * 0.55, th * 0.35) for x, y in PETAL]], M["petal_in"])
    ring = lambda rr, h: [c + (u0 * math.cos(t) + v0 * math.sin(t)) * rr * r + n * h * r for t in [math.pi / 4 * j + 0.39 for j in range(8)]]
    bp.loft(q, [ring(0.24, -0.05), ring(0.24, th * 1.3), ring(0.14, th * 1.9)], M["gold"])
    for i in range(5):
        t = turn + 2 * math.pi * (i + 0.5) / 5; d = u0 * math.cos(t) + v0 * math.sin(t); p = c + d * 0.3 * r + n * th * 0.8 * r; bp.bar(q, c + n * th * 0.5 * r, p, n, 0.045 * r, 0.045 * r, M["gold2"])

def blossom_court(name, radius, colors=None, seed=37, source=(0.0, 0.0), blocks=26, lantern=(-2.2, -1.05), tree=(1.85, 1.62), flowers=((0.0, -2.2, 0.3), (1.2, -2.25, 0.28), (-1.95, 0.6, 0.3), (2.05, -0.15, 0.32), (0.05, 2.3, 0.28), (-1.05, 0.25, 0.22)), ls=1.5, ts=1.55):
    """Round cherry-blossom courtyard: 17 cracked mauve slabs, gold rim band, outer ring of stone blocks each with a glowing pink blossom mark,
    a red standing lantern (front left), a cherry sapling with 4 blossoms (rear right), 6 blossoms lying on the floor. Floor height 0.6, radius = floor.
    Returns mark (one per block), glow (lantern window materials), slabs [(Part, centre, polygon)], blocks [(Part, angle)], flowers [(Part, centre)], lantern, tree, base."""
    import blocky_parts as bp
    C = dict(BLOSSOM, **(colors or {})); rnd = random.Random(seed); Z = 0.6; R = radius; V = Vector; up = V((0, 0, 1))
    M = {k: bk.stud_mat(f"{name}_Ped{k}", bk.hex2lin(c), studs=False, rough=0.4 if "gold" in k else 0.7) for k, c in C.items()}; ink = M["ink"] = bk.stud_mat(f"{name}_PedInk", bk.hex2lin("#2A1820"), studs=False, rough=0.9)
    for k in C: bk._principled(M[k]).inputs["Specular IOR Level"].default_value = 0.15
    def glow(k, hx, e, base=0.45):
        c = bk.hex2lin(hx)[:3]; m = bk.glow_mat(f"{name}_Ped{k}", c, e); bk._principled(m).inputs['Base Color'].default_value = (*[x * base for x in c], 1); return m
    marks = [glow(f"Mark{i}", "#FF6FB0", 0.9) for i in range(blocks)]; mark_in = glow("MarkIn", "#FFE38A", 0.8); win = [glow("Window", "#FF7DB8", 1.1), glow("Window2", "#FFC15A", 1.0)]
    out = dict(name=name, radius=R, floor=Z, mark=marks, glow=win, slabs=[], blocks=[], flowers=[], source=source, gold=M["gold"])
    er = lambda d: V((math.sin(math.radians(d)), -math.cos(math.radians(d)), 0)); P = lambda a, r, z: er(a) * r + up * z; D = 360 / blocks
    b, g = Part(f"{name}_Pedestal"), Part(f"{name}_Rim_Pedestal"); b.prism(60, R + 0.06, Z - 0.12, (0, 0, 0), ink)
    for i in range(blocks):                                                 # outer blocks with a blossom mark, gold rim band above
        d = D * i; h = D / 2 - 0.6; q = Part(f"{name}_Block{i:02d}_Pedestal", pivot=er(d) * (R + 0.2) + up * 0.22); e = rnd.uniform(-0.01, 0.012); m = M["stone" if i % 3 else "stone2"]; t = 0.5
        bp.hexa(q, [P(d - h, R - 0.05, 0), P(d + h, R - 0.05, 0), P(d + h, R + 0.3 + e, 0), P(d - h, R + 0.3 + e, 0)], [P(d - h, R - 0.05, t), P(d + h, R - 0.05, t), P(d + h, R + 0.24 + e, t), P(d - h, R + 0.24 + e, t)], m); bp.finish_edges(q, (M["stone"], M["stone2"]), M["edge"], 0.014)
        sg = Part(f"{name}_Mark{i:02d}_Pedestal", pivot=q.pivot, parent=q, outline=False, bevel=False); n = (er(d) + up * 0.12).normalized(); c = er(d) * (R + 0.272 + e) * math.cos(math.radians(h)) + up * 0.25
        blossom(sg, c, n, 0.12, dict(petal=marks[i], petal2=marks[i], petal_in=marks[i], gold=mark_in, gold2=mark_in), cup=0, th=0.12, inner=False); sg.finish(); out["blocks"].append((q, d))
        L = [d + x for x in (0.3 - D / 2, 0, D / 2 - 0.3)]; bp.loft(g, [[P(a, R - 0.1, Z - 0.13), P(a, R + 0.29, Z - 0.13), P(a, R + 0.27, Z + 0.05), P(a, R - 0.08, Z + 0.07)] for a in L], M["gold" if i % 2 else "gold2"])
    SD = [(0.0, 0.05)] + [((1.05 + rnd.uniform(-0.12, 0.12)) * math.sin(t), (1.05 + rnd.uniform(-0.12, 0.12)) * math.cos(t)) for t in [math.pi / 3 * k + rnd.uniform(-0.2, 0.2) for k in range(6)]] + [((1.95 + rnd.uniform(-0.12, 0.12)) * math.sin(t), (1.95 + rnd.uniform(-0.12, 0.12)) * math.cos(t)) for t in [math.pi / 5 * k + 0.3 + rnd.uniform(-0.13, 0.13) for k in range(10)]]
    for i, pl in enumerate(broken_floor(R - 0.08, [(x * R / 2.5, y * R / 2.5) for x, y in SD], gap=0.05, sides=60)):
        cx, cy = sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl); q = Part(f"{name}_Slab{i:02d}_Pedestal", pivot=(cx, cy, Z - 0.06), outline=False, bevel=False); poly_prism(q, pl, Z - 0.09, Z, M["slab" if i % 3 else "slab2"], M["slab_edge"], 0.016)
        for k in range(2):                                                  # fine cracks from the edge into the slab
            e = rnd.randrange(len(pl)); p0, p1 = V(pl[e]), V(pl[(e + 1) % len(pl)]); p = p0.lerp(p1, rnd.uniform(0.3, 0.7)); w = (V((cx, cy)) - p); a = math.atan2(w.y, w.x) + rnd.uniform(-0.5, 0.5); p = V((p.x, p.y, Z - 0.001)) + V((math.cos(a), math.sin(a), 0)) * 0.03
            for x in range(3): a += rnd.uniform(-0.6, 0.6); o = p + V((math.cos(a), math.sin(a), 0)) * min(0.18, w.length * 0.3); bp.bar(q, p, o, up, 0.013 - 0.003 * x, 0.005, M["crack"]); p = o
        q.finish(); out["slabs"].append((q, V((cx, cy, Z)), pl))
    for i, (x, y, r) in enumerate(flowers):      # blossoms on the floor (absolute positions, keep them free of the feet)
        t = 0.7 * i; c = V((x, y, Z + 0.02)); q = Part(f"{name}_Flower{i}_Pedestal", pivot=c); blossom(q, c, (0, 0, 1), r, M, cup=12, turn=t); bp.finish_edges(q, (M["petal"], M["petal2"]), M["petal_edge"], 0.006); out["flowers"].append((q, c))
    c = V((lantern[0], lantern[1], Z)); q = Part(f"{name}_Lantern_Pedestal", pivot=c); w = Part(f"{name}_LanternWin_Pedestal", pivot=c, parent=q, outline=False, bevel=False)             # standing lantern
    oc = lambda r, z, rot=22.5: [c + V((ls * r * math.cos(math.radians(rot + 45 * j)), ls * r * math.sin(math.radians(rot + 45 * j)), ls * z)) for j in range(8)]
    bp.loft(q, [oc(0.2, 0), oc(0.2, 0.07), oc(0.15, 0.1)], M["red2"]); bp.loft(q, [oc(0.1, 0.09), oc(0.1, 0.2)], M["gold2"]); bp.loft(q, [oc(0.15, 0.19), oc(0.16, 0.25)], M["gold"])
    bp.loft(q, [oc(0.15, 0.25), oc(0.22, 0.36), oc(0.22, 0.56), oc(0.15, 0.67)], M["red"]); bp.loft(q, [oc(0.14, 0.66), oc(0.15, 0.73), oc(0.1, 0.76)], M["gold"]); bp.loft(q, [oc(0.07, 0.75), oc(0.07, 0.82)], M["gold2"])
    for j in range(8):                                                      # glowing windows on the eight sides
        a0, a1 = math.radians(22.5 + 45 * j + 9), math.radians(22.5 + 45 * (j + 1) - 9); e = lambda a, r, z: c + V((ls * r * math.cos(a), ls * r * math.sin(a), ls * z))
        bp.hexa(w, [e(a0, 0.215, 0.37), e(a1, 0.215, 0.37), e(a1, 0.215, 0.55), e(a0, 0.215, 0.55)], [e(a0, 0.228, 0.38), e(a1, 0.228, 0.38), e(a1, 0.228, 0.54), e(a0, 0.228, 0.54)], win[j % 2])
    q.finish(); w.finish(); out["lantern"] = q
    c = V((tree[0], tree[1], Z)); q = Part(f"{name}_Tree_Pedestal", pivot=c); f = Part(f"{name}_TreeFlowers_Pedestal", pivot=c, parent=q)            # cherry sapling
    br = lambda pts, w0, w1: [bp.chunk(q, c + V(a) * ts, c + V(b2) * ts, V((0, -1, 0)), ts * (w0 - (w0 - w1) * j / len(pts)), ts * (w0 - (w0 - w1) * j / len(pts)), ts * (w0 - (w0 - w1) * (j + 1) / len(pts)), ts * (w0 - (w0 - w1) * (j + 1) / len(pts)), M["wine" if j % 2 else "wine2"], ch=0.2) for j, (a, b2) in enumerate(zip(pts, pts[1:]))]
    bp.loft(q, [[c + V((0.2 * ts * math.cos(t), 0.2 * ts * math.sin(t), z)) for t in [math.pi / 3 * j for j in range(6)]] for z in (-0.02, 0.05)], M["wine2"])
    br([(0, 0, 0), (0.02, 0, 0.32), (-0.08, 0.02, 0.62), (-0.24, 0.0, 0.84)], 0.13, 0.06); br([(-0.04, 0.01, 0.55), (0.12, 0.0, 0.8), (0.16, 0.02, 1.02)], 0.08, 0.05); br([(0.01, 0, 0.35), (0.22, -0.02, 0.5), (0.36, 0.0, 0.58)], 0.07, 0.045)
    for p, r, t in (((-0.26, -0.02, 0.9), 0.17, 0.3), ((0.16, 0.0, 1.08), 0.17, 1.0), ((0.4, -0.02, 0.62), 0.15, 0.5), ((-0.05, -0.06, 0.72), 0.12, 1.4)): blossom(f, c + V(p) * ts, (0, -0.85, 0.5), r * ts, M, cup=14, turn=t)
    bp.finish_edges(q, (M["wine"], M["wine2"]), M["wine_edge"], 0.008); bp.finish_edges(f, (M["petal"], M["petal2"]), M["petal_edge"], 0.006); out["tree"] = q
    b.finish(); bp.finish_edges(g, (M["gold"], M["gold2"]), M["gold_edge"], 0.012); out["base"] = b; return out
