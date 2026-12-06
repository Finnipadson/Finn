f = "C:/Users/finns/OneDrive/Desktop/Claude/Games/In Arbeit/Blender/BubbleSafari/Pets/_petkit.py"
s = open(f, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
# 1.1 materials: matte whites, light crystal facets glow less (facets stay visible)
rep('''    c = dict(BASE_COL); c.update(col)
    M.update({k: (bk.glow_mat(f"{NAME}_{k}", bk.hex2lin(v), GLOW[k]) if k in GLOW else
                  bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(v), studs=False, rough=0.25 if k in ("eye", "shine", "nose", "gold", "gold2") else 0.6)) for k, v in c.items()})''',
'''    c = dict(BASE_COL); c.update(col)
    for k, v in c.items():
        if k in GLOW: M[k] = bk.glow_mat(f"{NAME}_{k}", bk.hex2lin(v), GLOW[k] * (LIGHT_GLOW if k.endswith("_l") else 1.0)); continue
        white = min(int(v[i:i + 2], 16) for i in (1, 3, 5)) > 205 and k not in ("shine", "edge")
        M[k] = bk.stud_mat(f"{NAME}_{k}", bk.hex2lin(v), studs=False, rough=0.25 if k in ("eye", "shine", "nose", "gold", "gold2") else 0.9 if white else 0.6)
        if white:                                              # matte whites: no grey sheen (wool, snow, bellies)
            bs = next(n for n in M[k].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            try: bs.inputs["Specular IOR Level"].default_value = 0.08
            except KeyError: pass''')
rep('GLOW = {}\n', 'GLOW = {}\nLIGHT_GLOW = 0.5          # light crystal facet ("cy_l") glows half as strong - keeps the facets readable\nEXPOSURE = 0.45           # renders were ~25 % darker than the concept sheets (pet_farben.py)\nEDGE_MIX = 0.5            # edge highlight = halfway between the main fur colour and "edge" (no white grout lines)\n')
# colour tones: random per plate (no diagonal pattern), 4 tones possible
rep('''def mix(main, light, dark):
    """Plate colours: mostly main, every 7th darker, light ones on top (lit=True)."""
    def f(i, j, lit=False):
        k = (i * 3 + j * 5) % 7
        return M[dark] if k == 0 else M[light] if (k == 3 or lit and k in (1, 5)) else M[main]
    return f''',
'''def mix(main, light, dark, extra=None):
    """Plate colours: mostly main, ~14 % darker, ~18 % lighter (more on top with lit=True), optional 4th tone `extra` ~8 %.
    Random per plate (hash of i, j) - no diagonal or checkerboard pattern."""
    def f(i, j, lit=False):
        r = random.Random(i * 7919 + j * 104729 + 17).random()
        if r < 0.14: return M[dark]
        if extra and r > 0.92: return M[extra]
        return M[light] if r < (0.46 if lit else 0.32) else M[main]
    return f''')
# 1.2 plate relief: every plate a bit raised and tilted
rep('''def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, seed=1, jit=0.026, wide=(1,)):
    """Masonry of separate chunky plates over closed rings of points (world) + dark core. mat(i, j)."""
    rnd = random.Random(seed); c = [sum(r, V()) / len(r) for r in R]; n = len(R[0])''',
'''RELIEF, TILT = 1.6, 0.07   # px outward offset per plate (random 0..RELIEF), tilt (tan, ~4 deg) - concept blocks are not one smooth shell
def skin(q, R, mat, ki=0.8, g=0.006, core=0.82, seed=1, jit=0.026, wide=(1,), relief=None):
    """Masonry of separate chunky plates over closed rings of points (world) + dark core. mat(i, j).
    relief: px each plate sticks out (random) + small tilt; None = RELIEF."""
    rnd = random.Random(seed); c = [sum(r, V()) / len(r) for r in R]; n = len(R[0]); rl = (RELIEF if relief is None else relief) / 100''')
rep('''            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]''',
'''            o = [a + (m - a).normalized() * min(g, (m - a).length * 0.3) for a in o]; lo, hi = [x + (a - x) * ki for a, x in zip(o, cc)], [x + (a - x) * f for a, x in zip(o, cc)]
            if rl:
                mc = sum(cc, V()) / len(cc); nn = (m - mc).normalized(); h = rnd.uniform(0, rl); tv = V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * TILT
                hi = [a + nn * max(0.0, h + (a - m).dot(tv)) for a in hi]''')
# edges: thinner, close to the fur colour
rep('''        bp.finish_edges(P[k], tuple(M[f] for f in fur), M["edge"], 0.006)''',
'''        bp.finish_edges(P[k], tuple(M[f] for f in fur), M["_edge"], 0.0045)''')
rep('''    bk.begin(NAME); [x.clear() for x in (M, P, D)]; materials(col)''',
'''    bk.begin(NAME); [x.clear() for x in (M, P, D)]; materials(col)
    cc = dict(BASE_COL); cc.update(col); a, b = cc[fur[0]], cc["edge"]
    e = "#" + "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - EDGE_MIX) + int(b[i:i + 2], 16) * EDGE_MIX) for i in (1, 3, 5))
    M["_edge"] = bk.stud_mat(f"{NAME}__edge", bk.hex2lin(e), studs=False, rough=0.6)''')
rep('''    bpy.context.scene.eevee.taa_render_samples = 128''', '''    bpy.context.scene.eevee.taa_render_samples = 128; bpy.context.scene.view_settings.exposure = EXPOSURE''')
open(f, "w", encoding="utf-8").write(s); print("ok")
