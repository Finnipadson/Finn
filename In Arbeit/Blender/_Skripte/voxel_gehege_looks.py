# Gehege-Looks Stein / Silber / Gold (Vorlagen: BubbleSafari/Konzepte/gehege/{stein,silber,gold}.webp)
# Je Look 4 Meshes: <Look>_Tor, <Look>_PfostenA (Laterne/Edelstein/Stern), <Look>_PfostenB, <Look>_Feld (8 Studs lang, wird gestreckt).
# Front = -Y, Boden z=0, Mitte x=y=0. blender -b --factory-startup --python voxel_gehege_looks.py -- <ausgabeordner>
import os, math
NAME = "gehegelooks"
PAL = {
    "stein0": "#6f6d80", "stein1": "#7f7d90", "stein2": "#8d8b9e", "stein3": "#9c9aac", "stein4": "#aeacbc", "stein5": "#c3c1d0",
    "moos0": "#5d8a2c", "moos1": "#74a035",
    "blatt0": "#2c8526", "blatt1": "#3a9c2e", "blatt2": "#4fb33c", "blatt3": "#6cc64e",
    "holz0": "#3f2416", "holz1": "#54301b", "holz2": "#683d23", "holz3": "#7b4c2c",
    "brett0": "#a4662c", "brett1": "#b67633", "brett2": "#c4863d", "rahmen": "#3a1f1c",
    "rosa0": "#ee7fb8", "rosa1": "#f79fcd", "lila": "#bb98f0", "weiss": "#f0eef5", "gelb": "#ffce45",
    "dunkel0": "#24222d", "dunkel1": "#34323f", "licht0": "#f7b731", "licht1": "#ffe79a",
    "silber0": "#8c97ac", "silber1": "#a3adc0", "silber2": "#b5bece", "silber3": "#c7cfdc", "silber4": "#dbe1ea",
    "stahl0": "#3f485c", "stahl1": "#4b566c", "stahl2": "#5a657c",
    "blau0": "#1743ad", "blau1": "#1c4fc4", "blau2": "#255dd6",
    "gem0": "#0d6fd6", "gem1": "#1c8df0", "gem2": "#2495f5", "gem3": "#38a4fb", "gem4": "#62bcff",
    "gold0": "#b87408", "gold1": "#d68f10", "gold2": "#e9a318", "gold3": "#f4b422", "gold4": "#fbc83c",
    "perl0": "#c9c5dc", "perl1": "#dad7e8", "perl2": "#e8e6f1", "perl3": "#f4f3f9",
    "nacht0": "#15207a", "nacht1": "#1b2990", "nacht2": "#2334a6",
    "cyan0": "#22c4ea", "cyan1": "#7df0ff", "rubin0": "#d3126e", "rubin1": "#f74b9a", "smaragd": "#1c9c4a",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
V = 0.4

# ---------- Farben ----------
def farbe(lab, k, n):
    x, y, z = k; u = y if n[0] else x; r = hsh(x, y, z, 1)
    if lab in PAL: return lab
    if n[2]: b = hsh(x // 3, y // 3, z, 7)
    else:
        reihe = z // 2; b = hsh((u + int(hsh(reihe, 5, n[0] * 2 + n[1], 3) * 3)) // 3, reihe, n[0] * 3 + n[1], 11)
    if lab in ("stein", "moosstein"):
        if lab == "moosstein" and b > 0.8 and z < 12 and not n[2]: return "moos1" if r > .5 else "moos0"
        return ["stein3", "stein4"][int(b * 2)] if n[2] > 0 else ["stein0", "stein1", "stein2", "stein3"][int(b * 4)]
    if lab == "stein_d": return "stein3" if n[2] > 0 else ["stein0", "stein1"][int(b * 2)]
    if lab == "blatt": return ["blatt0", "blatt1", "blatt2", "blatt3"][min(3, int(r * 3) + (1 if n[2] > 0 else 0))]
    if lab == "holz": return ["holz1", "holz2", "holz3"][int(hsh((u + (z % 2) * 2) // 4, z, 0, 5) * 3)]
    if lab == "holz_d": return ["holz0", "holz1"][int(b * 2)]
    if lab == "brett": return ["brett0", "brett1", "brett2"][int(hsh((u + (z % 3) * 3) // 7, z, 0, 6) * 3)]
    if lab == "silber": return ["silber3", "silber4"][int(b * 2)] if n[2] > 0 else ["silber1", "silber2", "silber3"][int(b * 3)]
    if lab == "silber_h": return "silber4" if n[2] > 0 or b > .4 else "silber3"
    if lab == "silber_d": return ["silber0", "silber1"][int(b * 2)]
    if lab == "stahl": return ["stahl0", "stahl1", "stahl2"][min(2, int(b * 2) + (1 if n[2] > 0 else 0))]
    if lab == "blau": return ["blau0", "blau1", "blau2"][int(b * 3)]
    if lab == "nacht": return ["nacht0", "nacht1", "nacht2"][int(b * 3)]
    if lab == "gold": return ["gold3", "gold4"][int(b * 2)] if n[2] > 0 else ["gold1", "gold2", "gold3"][int(b * 3)]
    if lab == "gold_h": return "gold4" if n[2] > 0 or b > .5 else "gold3"
    if lab == "gold_d": return ["gold0", "gold1"][int(b * 2)]
    if lab == "perl": return "perl3" if n[2] > 0 else ["perl1", "perl2", "perl3"][int(b * 3)]
    if lab == "perl_d": return "perl0" if b < .5 else "perl1"
    if lab == "schach": return "licht1" if (u + z) % 2 else "licht0"
    raise KeyError(lab)

# ---------- Bauteil: mehrere Voxel-Schichten (eigene Voxelgroesse) + freie Flaechen ----------
class Teil:
    def __init__(s, name): s.name, s.lagen, s.fl = name, [], []
    def lage(s, v=V, off=(0, 0, 0)): Z = {}; s.lagen.append((Z, v, off)); return Z
    def quad(s, pts, col, aussen):
        s.fl.append(([Vector(p) for p in pts], col, Vector(aussen)))
    def kiste(s, m, g, col, rz=0, ry=0, hell=None):
        """Kiste mit Mitte m, Groesse g, um Y (Vorderansicht) gedreht."""
        M = Vector(m); c, si = math.cos(ry), math.sin(ry)
        def P(a, b, d): x, y, z = a * g[0] / 2, b * g[1] / 2, d * g[2] / 2; return M + Vector((x * c + z * si, y, -x * si + z * c))
        for n in NB:
            t = [k for k in range(3) if n[k]][0]; a = [k for k in range(3) if k != t]; e = []
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                w = [0, 0, 0]; w[t] = n[t]; w[a[0]] = p; w[a[1]] = q; e.append(P(*w))
            s.quad(e, hell if (hell and n[2] > 0) else col, P(*n) - M)
    def stein8(s, m, r, h, cols, tief=None, seiten=8):
        """geschliffener Edelstein (Achse z), cols dunkel -> hell; tief = Tiefe in y"""
        ty = (tief or r) / r; M = Vector(m)
        ringe = [(r * .78, 0), (r, h * .3), (r * .95, h * .58), (r * .55, h)]
        def P(i, w): q, z = ringe[i]; a = (w + .5) / seiten * 2 * math.pi; return M + Vector((math.cos(a) * q, math.sin(a) * q * ty, z))
        for i in range(3):
            for w in range(seiten):
                a = (w + 1) / seiten * 2 * math.pi; hell = .38 - .35 * math.cos(a - math.radians(20)) * 1 + (i - 1) * .28 + hsh(i, w, 3) * .25
                s.quad([P(i, w), P(i, w + 1), P(i + 1, w + 1), P(i + 1, w)], cols[max(0, min(len(cols) - 1, int(hell * len(cols))))], (math.cos(a), math.sin(a), .4 * (i - 1)))
        s.fl.append(([P(3, w) for w in range(seiten)], cols[-1], Vector((0, 0, 1))))
    def pyramide(s, m, a, h, cols):
        M = Vector(m); e = [M + Vector((p * a, q * a, 0)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; sp = M + Vector((0, 0, h))
        for i, au in enumerate(((0, -1, .5), (1, 0, .5), (0, 1, .5), (-1, 0, .5))): s.fl.append(([e[i], e[(i + 1) % 4], sp], cols[i % len(cols)], Vector(au)))
    def raute(s, m, r, d, cols, rich):
        """flacher Diamant auf einer Seite; rich = Aussenrichtung (x, y)"""
        M = Vector(m); q = Vector((-rich[1], rich[0], 0)); a = Vector((rich[0], rich[1], 0)); sp = M + a * d
        e = [M + q * r, M + Vector((0, 0, r)), M - q * r, M - Vector((0, 0, r))]
        for i in range(4): s.fl.append(([e[i], e[(i + 1) % 4], sp], cols[(0, 2, 1, 0)[i] % len(cols)] if len(cols) > 2 else cols[i % len(cols)], a))
    def bauen(s, mat):
        bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
        def faerben(f, col):
            i = IDX[col]
            for lp in f.loops: lp[uv].uv = ((i % N_PIX + .5) / N_PIX, (i // N_PIX + .5) / N_PIX)
        for Z, v, off in s.lagen:
            vm = {}
            def vert(k):
                if k not in vm: vm[k] = bm.verts.new(((k[0] - .5) * v + off[0], (k[1] - .5) * v + off[1], k[2] * v + off[2]))
                return vm[k]
            for k, lab in Z.items():
                for n in NB:
                    if (k[0] + n[0], k[1] + n[1], k[2] + n[2]) in Z or (n[2] < 0 and k[2] == 0 and off[2] == 0): continue
                    f = bm.faces.new([vert((k[0] + a, k[1] + b, k[2] + c)) for a, b, c in FACES[n]]); f.normal_update()
                    if f.normal.dot(Vector(n)) < 0: f.normal_flip()
                    faerben(f, farbe(lab, k, n))
        bmesh.ops.dissolve_limit(bm, angle_limit=.01, use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={'UV'})
        for pts, col, au in s.fl:
            f = bm.faces.new([bm.verts.new(p) for p in pts]); f.normal_update()
            if f.normal.dot(au) < 0: f.normal_flip()
            faerben(f, col)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = D.meshes.new(s.name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        ob = D.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob)
        lo = [min(q.co[i] for q in me.vertices) for i in range(3)]; hi = [max(q.co[i] for q in me.vertices) for i in range(3)]
        m = [(a + b) / 2 for a, b in zip(lo, hi)]
        # Roblox: (x, y, z) -> (-x, z, y); Mitte des MeshParts relativ zum Fusspunkt
        print(f"TEIL {s.name} dreiecke={len(me.polygons)} mitte={{{-m[0]:.3f}, {m[2]:.3f}, {m[1]:.3f}}} groesse={hi[0]-lo[0]:.2f}x{hi[2]-lo[2]:.2f}x{hi[1]-lo[1]:.2f}")
        return ob

def q(Z, w, d, z0, z1, lab, cx=0, cy=0):
    """zentrierter Quader: Breite w, Tiefe d (ungerade), Hoehe z0..z1 (z1 ausgeschlossen)"""
    box(Z, cx - w // 2, cx + w // 2 + 1, cy - d // 2, cy + d // 2 + 1, z0, z1, lab)
def bild(Z, zeilen, cx, zu, y0, y1, legende):
    """Pixelbild in der Vorderansicht; zeilen von oben nach unten, zu = unterste Zeile"""
    for i, zl in enumerate(reversed(zeilen)):
        for j, c in enumerate(zl):
            if c in legende: box(Z, cx - len(zl) // 2 + j, cx - len(zl) // 2 + j + 1, y0, y1, zu + i, zu + i + 1, legende[c])
def blume(T, x, z, y, col, s=.36, r=-1):
    """Bluete aus 5 Kistchen, Blick nach -Y (r=-1) oder +Y"""
    for dx, dz in ((s, 0), (-s, 0), (0, s), (0, -s)): T.kiste((x + dx, y + r * .1, z + dz), (s, .24, s), col)
    T.kiste((x, y + r * .14, z), (s, .34, s), "gelb" if col != "gelb" else "gold1")
def blumeseite(T, x, y, z, col, r, s=.36):
    for dy, dz in ((s, 0), (-s, 0), (0, s), (0, -s)): T.kiste((x + r * .1, y + dy, z + dz), (.24, s, s), col)
    T.kiste((x + r * .14, y, z), (.34, s, s), "gelb" if col != "gelb" else "gold1")
def laterne(T, x, y, z, s=1.0):
    """Mitte unten z; Schachbrett-Licht als feine Voxel"""
    T.kiste((x, y, z + .12 * s), (.8 * s, .8 * s, .24 * s), "dunkel0"); T.kiste((x, y, z + .36 * s), (1.5 * s, 1.5 * s, .24 * s), "dunkel1")
    L = T.lage(.36 * s, (x, y, z + .48 * s)); q(L, 3, 3, 0, 3, "schach")
    for a in (-1, 1):
        for b in (-1, 1): T.kiste((x + a * .57 * s, y + b * .57 * s, z + 1.02 * s), (.2 * s, .2 * s, 1.08 * s), "dunkel0")
    T.kiste((x, y, z + 1.68 * s), (1.6 * s, 1.6 * s, .24 * s), "dunkel1"); T.kiste((x, y, z + 1.92 * s), (1.0 * s, 1.0 * s, .24 * s), "dunkel0"); T.kiste((x, y, z + 2.2 * s), (.36 * s, .36 * s, .32 * s), "dunkel1")
def platten(T, w, d, z0, z1, n, seed, cx=0):
    """einzelne vorstehende Steine auf Vorder- und Rueckseite + Seiten (Voxel-Masse w, d)"""
    for i in range(n):
        s = i % 4; br, ho = .8 + .4 * int(hsh(i, seed, 1) * 2), .4 + .4 * int(hsh(i, seed, 2) * 2)
        z = (z0 + hsh(i, seed, 3) * (z1 - z0)) * V; col = ["stein2", "stein3", "stein4", "stein1"][int(hsh(i, seed, 4) * 4)]
        if s < 2: x = (hsh(i, seed, 5) - .5) * (w * V - br); T.kiste((cx * V + x, (d / 2 * V + .05) * (-1 if s == 0 else 1), z), (br, .2, ho), col, hell="stein4")
        else: y = (hsh(i, seed, 5) - .5) * (d * V - min(br, d * V - .2)); T.kiste((cx * V + (w / 2 * V + .05) * (-1 if s == 2 else 1), y, z), (.2, min(br, d * V - .2), ho), col, hell="stein4")

PFOTE = ["....###.###....", "....###.###....", "....###.###....", "###.###.###.###", "###.........###", "###..#####..###", "###.#######.###", "...#########...", "..###########..", "..###########..", "..###########..", "...###...###..."]
def pfote(T, z, y, v, lab):
    """Pfoten-Relief vorne und hinten, y = Abstand der Wand zur Mitte"""
    for r in (-1, 1): bild(T.lage(v, (0, r * (y + v / 2 - .08), z)), PFOTE, 0, 0, 0, 1, {"#": lab})

# ---------- STEIN ----------
def stein_pfosten(name, lampe):
    T = Teil(name); Z = T.lage()
    q(Z, 7, 7, 0, 2, "moosstein"); q(Z, 5, 5, 2, 12, "moosstein"); q(Z, 7, 7, 12, 14, "stein"); q(Z, 5, 5, 14, 15, "stein"); q(Z, 3, 3, 15, 16, "stein")
    for e in ((-2, -2, 6), (2, 2, 8), (2, -2, 3), (-2, 2, 10), (-3, -3, 1), (3, 3, 1), (3, -3, 13), (-3, 3, 13)): Z.pop(e, None)
    platten(T, 5, 5, 3, 11, 9 if lampe else 10, 3 if lampe else 8)
    if lampe:
        T.kiste((0, -1.4, 4.5), (.36, .9, .36), "dunkel1"); T.kiste((0, -1.85, 4.2), (.3, .3, .5), "dunkel0"); laterne(T, 0, -1.9, 1.95, .95)
        for k in ((-2, -3, 3), (-1, -3, 3), (-1, -3, 2), (0, -3, 2), (1, -3, 3), (1, -3, 4), (2, -3, 5), (-2, 3, 5), (-1, 3, 4), (0, 3, 4), (1, 3, 3), (1, 3, 2)): Z[k] = "blatt"
        blume(T, .55, 1.65, -1.4, "rosa0"); blume(T, -.45, 1.75, 1.4, "rosa1", r=1)
    else:
        for k in ((3, -1, 9), (3, 0, 8), (3, 0, 9), (-3, 1, 5), (-3, 0, 4), (-3, 1, 4)): Z[k] = "blatt"
    return T
def stein_feld(name):
    T = Teil(name); Z = T.lage()
    box(Z, -10, 10, -1, 2, 0, 4, "moosstein")
    for x in range(-10, 10):
        h = hsh(x // 2, 4, 2)
        if h > .45: box(Z, x, x + 1, -1, 2, 4, 5, "stein")
    for i, (x, z, b, h) in enumerate(((-2.6, .9, 1.4, .8), (.5, 1.1, 1.6, .9), (2.6, .7, 1.2, .7), (-.9, .45, 1.1, .5))):
        for r in (-1, 1): T.kiste((x * -r, r * .66, z), (b, .22, h), ["stein3", "stein4", "stein2", "stein3"][i], hell="stein4")
    box(Z, -10, 10, 0, 1, 6, 8, "holz"); box(Z, -10, 10, 0, 1, 9, 11, "holz")
    for x in (-7, 6): box(Z, x, x + 1, 0, 1, 5, 9, "holz_d")
    for r in (-1, 1):
        y = -2 if r < 0 else 2
        for x, z in ((-8, 0), (-7, 0), (-7, 1), (-6, 0), (-1, 3), (0, 3), (0, 4), (1, 4), (2, 4), (5, 0), (6, 0), (6, 1), (7, 1), (7, 2), (4, 0), (-3, 0)): Z[(x * -r - (1 if r > 0 else 0), y, z)] = "blatt"
        yy = -1 if r < 0 else 1
        for x, z in ((-8, 11), (-7, 10), (-8, 10), (-8, 9), (7, 11), (6, 10), (7, 10), (7, 9)): Z[(x, yy, z)] = "blatt"
        blume(T, -2.7 * -r, .62, r * .98, "rosa0", r=r); blume(T, 2.5 * -r, .95, r * .98, "weiss" if r < 0 else "lila", r=r)
    return T
def stein_tor(name):
    T = Teil(name); Z = T.lage()
    for s in (-1, 1):
        c = s * 21
        for w, d, a, b in ((15, 13, 0, 2), (13, 11, 2, 4), (11, 9, 4, 6), (9, 7, 6, 27), (11, 9, 27, 29), (13, 11, 29, 31), (11, 9, 31, 32)): q(Z, w, d, a, b, "moosstein" if b < 28 else "stein", c)
        for i in range(26): # abgeschlagene Kanten
            z = 6 + int(hsh(i, s, 1) * 21); x = c + (4 if hsh(i, s, 2) > .5 else -4); y = 3 if hsh(i, s, 3) > .5 else -3; Z.pop((x, y, z), None)
        platten(T, 9, 7, 7, 26, 24, 20 + s, c)
        T.kiste((c * V, -1.9, 10.2), (.5, 1.3, .5), "dunkel1"); T.kiste((c * V, -2.35, 9.7), (.4, .4, .8), "dunkel0"); laterne(T, c * V, -2.45, 6.1, 1.45)
        for i in range(4): box(Z, s * (16 - i) - (1 if s > 0 else 0), s * (16 - i) + (0 if s > 0 else 1), -1, 2, 24 + i, 28, "holz_d") # Knagge
        # Ranken aussen + oben
        for z in range(9, 34):
            for y in (-3, -2, -1, 0, 1, 2, 3):
                if hsh(z, y, s, 4) > .42 + (.25 if z < 18 else 0): Z.setdefault((c + s * (5 if z < 27 else 6 if z < 29 else 7), y, z), "blatt")
                if z > 22 and hsh(z, y, s, 9) > .6: Z.setdefault((c + s * (6 if z < 27 else 7 if z < 29 else 8), y, z), "blatt")
        for x in range(c - 7, c + 8):
            for y in range(-5, 6):
                r = hsh(x, y, 32, s)
                if r > .25: Z.setdefault((x, y, 31), "blatt"); Z.setdefault((x, y, 32), "blatt")
                if r > .55 and abs(x - c) < 7: Z.setdefault((x, y, 33), "blatt")
                if r > .8 and abs(x - c) < 5: Z.setdefault((x, y, 34), "blatt")
            for yy in (-6, 6):
                for z in range(28, 33):
                    if hsh(x, z, yy, 2) > .35 + (32 - z) * .13: Z.setdefault((x, yy, z), "blatt")
        for zm, ym in ((21, -1), (13, 2)):
            for dz in range(-2, 3):
                for dy in range(-1, 2): Z[(c + s * 5, ym + dy, zm + dz)] = "blatt"
        for dz in range(-2, 3): Z.pop((c + s * 6, -1, 21 + dz), None); Z.pop((c + s * 6, -2, 21 + dz), None); Z.pop((c + s * 6, 0, 21 + dz), None)
        # Blumen am Fuss
        for x in range(c - 7, c + 8):
            for z in range(0, 5):
                y = -7 + z // 2
                if hsh(x, z, s, 6) > .35 + z * .11 and (x - c) * s > -5: Z.setdefault((x, y, z), "blatt")
        for i, (dx, z, col) in enumerate(((-1.6, .9, "rosa0"), (0, 1.5, "gelb" if s > 0 else "rosa1"), (1.3, 1.0, "weiss"), (2.4, .7, "lila"))): blume(T, c * V + s * dx * .9 + s * .4, z, -2.75 + (.35 if z > 1.2 else 0), col, .42)
        for dx, z, col in ((-1.9, 13.1, "weiss"), (-.6, 14.1, "rosa0"), (.9, 13.7, "rosa1"), (2.2, 13.2, "gelb"), (0, 12.6, "lila")):
            for r in (-1, 1): blume(T, c * V + s * dx, z, r * 2.6, col, .44, r)
        blumeseite(T, (c + s * 5.6) * V, -.4, 8.6, "rosa1", s, .44); blumeseite(T, (c + s * 5.6) * V, .8, 5.2, "rosa0", s, .44)
    box(Z, -16, 17, -2, 3, 28, 32, "holz")
    for x in range(-14, 15): # Laub auf dem Balken
        for y in range(-3, 4):
            if abs(x) > 8 and hsh(x, y, 5) > .3: Z.setdefault((x, y, 32), "blatt"); 
            if abs(x) > 9 and hsh(x, y, 6) > .55: Z.setdefault((x, y, 33), "blatt")
            if abs(x) > 8 and abs(y) == 3 and hsh(x, y, 7) > .45: Z.setdefault((x, y, 31), "blatt"); 
    for x, col in ((-4.6, "gelb"), (4.7, "weiss")):
        for r in (-1, 1): blume(T, x, 13.1, r * 1.45, col, .44, r)
    # Pfoten-Stein
    for w, a, b in ((19, 32, 35), (17, 35, 38), (15, 38, 41), (11, 41, 43)): q(Z, w, 3, a, b, "stein_d")
    pfote(T, 13.05, .6, .33, "stein5")
    # haengendes Schild (Text kommt in Roblox), vorne
    q(Z, 27, 1, 18, 26, "rahmen", 0, -4); q(Z, 25, 1, 17, 27, "rahmen", 0, -4); q(Z, 23, 1, 19, 25, "brett", 0, -5)
    for x in range(-13, 14):
        for z in range(17, 27):
            if (abs(x) == 13 and 18 <= z < 26) or (z in (18, 25) and abs(x) <= 13) or (abs(x) == 12 and 18 <= z < 26): Z[(x, -5, z)] = "rahmen"
    for x in (-9, 9):
        T.kiste((x * V, -1.6, 11.4), (.36, .3, .9), "dunkel1"); T.kiste((x * V, -1.6, 10.95), (.7, .36, .3), "dunkel0"); T.kiste((x * V, -1.6, 12), (.8, 1.5, .24), "dunkel0")
    return T

# ---------- SILBER ----------
GEM = ["gem0", "gem1", "gem2", "gem3", "gem4"]
def tafel(T, m, b, h, rich, cols, dicke=.12):
    """schmale Zierplatte auf einer Seite: cols = [Rahmen, Flaeche]"""
    x, y, z = m; ax = abs(rich[0]) > 0
    for i, c in enumerate(cols):
        bb, hh, dd = b - i * .32, h - i * .32, dicke * (1 + i * .5)
        T.kiste((x + rich[0] * dd / 2, y + rich[1] * dd / 2, z), ((dd, bb, hh) if ax else (bb, dd, hh)), c)
RUND = ((0, -1), (0, 1), (1, 0), (-1, 0))
def silber_pfosten(name, stein):
    T = Teil(name); Z = T.lage()
    q(Z, 7, 7, 0, 2, "stahl"); q(Z, 5, 5, 2, 13, "silber"); q(Z, 7, 7, 13, 15, "silber_h"); q(Z, 5, 5, 15, 16, "silber")
    T.kiste((0, 0, 1.0), (2.4, 2.4, .4), "silber3", hell="silber4"); T.kiste((0, 0, 4.98), (2.4, 2.4, .42), "silber1")
    for r in RUND: tafel(T, (r[0] * 1.0, r[1] * 1.0, 3.0), 1.1, 3.0, r, ["silber4", "silber0"])
    if stein:
        for a in (-1, 1):
            for b in (-1, 1): T.kiste((a * .75, b * .75, 6.6), (.5, .5, .5), "silber4")
        T.stein8((0, 0, 6.35), 1.08, 1.5, GEM)
    else: T.pyramide((0, 0, 6.4), .85, .95, ["silber2", "silber3", "silber1", "silber4"])
    return T
def silber_feld(name):
    T = Teil(name); Z = T.lage()
    box(Z, -10, 10, -1, 2, 0, 2, "stahl"); box(Z, -10, 10, -1, 2, 2, 3, "silber_h"); box(Z, -10, 10, 0, 1, 3, 4, "silber"); box(Z, -10, 10, -1, 2, 12, 13, "silber_h"); box(Z, -10, 10, 0, 1, 11, 12, "silber_d")
    for i in range(5):
        x = (i - 2) * 1.36
        T.kiste((x, 0, 3.0), (.42, .42, 2.8), ["silber1", "silber2", "silber0", "silber2", "silber1"][i])
    T.kiste((0, 0, 3.05), (1.15, .56, 1.15), "silber4", ry=math.pi / 4); T.kiste((0, 0, 3.05), (.76, .72, .76), "blau1", ry=math.pi / 4)
    for r in (-1, 1): T.raute((0, r * .36, 3.05), .5, .16, ["blau1", "blau2", "gem1"], (0, r))
    return T
def silber_tor(name):
    T = Teil(name); Z = T.lage()
    for s in (-1, 1):
        c = s * 21
        for w, d, a, b, l in ((15, 13, 0, 2, "stahl"), (13, 11, 2, 4, "stahl"), (11, 9, 4, 6, "silber_h"), (9, 7, 6, 23, "silber"), (11, 9, 23, 24, "silber_d"), (13, 11, 24, 25, "silber"), (15, 13, 25, 27, "silber_h"), (11, 11, 27, 29, "silber")): q(Z, w, d, a, b, l, c)
        for r in (-1, 1):
            tafel(T, (c * V, r * 1.4, 5.8), 2.3, 6.2, (0, r), ["silber4", "silber1", "blau1"])
            for i in range(5): T.kiste((c * V + (.28 if i % 2 else -.28), r * 1.64, 3.75 + i * 1.02), (.5, .06, .9), ["blau0", "blau2"][i % 2])
        tafel(T, ((c + s * 4.5) * V, 0, 5.8), 1.7, 6.2, (s, 0), ["silber4", "silber1", "blau1"])
        for a in (-1, 1):
            for b in (-1, 1): T.kiste((c * V + a * 1.75, b * 1.75, 11.9), (.8, .8, .8), "silber4")
        T.stein8((c * V, 0, 11.5), 1.95, 2.4, GEM)
        for i in range(5): # Knagge
            x = s * (16 - i); box(Z, min(x, x), x + 1, -1, 2, 18 + i, 24, "silber_d")
        box(Z, *( (-16, -12) if s < 0 else (13, 17)), -2, 3, 22, 24, "silber")
    # Bogen: dunkler Stufenkoerper mit silbernem Schild
    q(Z, 33, 3, 24, 31, "stahl"); q(Z, 27, 3, 31, 33, "stahl"); q(Z, 23, 3, 33, 35, "stahl"); q(Z, 19, 3, 35, 39, "stahl"); q(Z, 15, 3, 39, 41, "stahl"); q(Z, 9, 3, 41, 42, "stahl")
    for r in (-1, 1):
        y = -3 if r < 0 else 3
        def zeile(w, a, b, lab, yy): q(Z, w, 1, a, b, lab, 0, yy)
        for w, a, b in ((27, 21, 22), (31, 22, 23), (33, 23, 30), (31, 30, 31), (27, 31, 32)): zeile(w, a, b, "silber_h", r * 2); zeile(w, a, b, "silber_h", y)
        for w, a, b in ((25, 23, 24), (27, 24, 29), (25, 29, 30)): zeile(w, a, b, "blau", y)
        for w, a, b in ((27, 21, 22), (29, 22, 23)): zeile(w, a, b, "silber_h", r * 4)
        for w, a, b in ((29, 30, 31), (25, 31, 32)): zeile(w, a, b, "silber_h", r * 4)
        for x in (-15, 15): box(Z, x, x + 1, r * 4, r * 4 + 1, 23, 30, "silber_h")
    pfote(T, 13.0, .6, .31, "silber_h")
    return T


# ---------- GOLD ----------
STERN = [".....#.....", ".....#.....", "....###....", "....###....", "###########", ".#########.", "..#######..", "..#######..", ".####.####.", ".###...###.", ".#.......#."]
KRONE = ["............#............", "...........###...........", "###........###........###", "###.......#####.......###", ".###..#...#####...#..###.", ".####.##.#######.##.####.", ".#######################.", "..#####################..", "..#####################..", "..#####################..", "...###################...", "...###################..."]
def gold_tafel(T, m, b, h, rich):
    tafel(T, m, b, h, rich, ["gold2", "nacht1"]); x, y, z = m
    d = .2
    for a in (-1, 1): # abgestufte Ecken
        for e in (-1, 1):
            p = (b / 2 - .24) * a
            T.kiste(((x + rich[0] * .1, y + p, z + e * (h / 2 - .24)) if rich[0] else (x + p, y + rich[1] * .1, z + e * (h / 2 - .24))), ((.2, .3, .3) if rich[0] else (.3, .2, .3)), "gold3")
    T.raute((x + rich[0] * d, y + rich[1] * d, z), b * .3, .2, ["cyan0", "cyan1", "cyan1"], rich)
def gold_pfosten(name, stern):
    T = Teil(name); Z = T.lage()
    q(Z, 7, 7, 0, 2, "gold"); q(Z, 5, 5, 2, 13, "perl"); q(Z, 7, 7, 13, 15, "gold_h"); q(Z, 5, 5, 15, 16, "gold")
    T.kiste((0, 0, 1.0), (2.4, 2.4, .4), "gold3", hell="gold4"); T.kiste((0, 0, 4.98), (2.4, 2.4, .42), "gold1")
    for r in RUND: gold_tafel(T, (r[0] * 1.0, r[1] * 1.0, 3.0), 1.3, 3.1, r)
    if stern:
        L = T.lage(.27, (0, 0, 6.4)); bild(L, STERN, 0, 0, -1, 2, {"#": "gold_h"})
    else: T.pyramide((0, 0, 6.4), .9, 1.0, ["gold2", "gold3", "gold1", "gold4"])
    return T
def gold_feld(name):
    T = Teil(name); Z = T.lage()
    box(Z, -10, 10, -2, 3, 0, 1, "perl_d"); box(Z, -10, 10, -1, 2, 1, 3, "perl"); box(Z, -10, 10, -1, 2, 3, 4, "gold_h"); box(Z, -10, 10, -1, 2, 12, 13, "gold_h"); box(Z, -10, 10, 0, 1, 11, 12, "gold_d")
    for i in range(5):
        x = (i - 2) * 1.36; T.kiste((x, 0, 3.0), (.44, .44, 2.8), "perl2" if i % 2 else "perl3"); T.kiste((x, 0, 3.05), (.5, .7, .5), "gold3", ry=math.pi / 4)
    return T
def gold_tor(name):
    T = Teil(name); Z = T.lage()
    for s in (-1, 1):
        c = s * 21
        for w, d, a, b, l in ((15, 13, 0, 2, "gold"), (13, 11, 2, 4, "gold_h"), (11, 9, 4, 6, "gold"), (9, 7, 6, 24, "perl"), (11, 9, 24, 25, "gold_d"), (13, 11, 25, 27, "gold"), (15, 13, 27, 28, "gold_h"), (9, 9, 28, 30, "gold")): q(Z, w, d, a, b, l, c)
        for r in (-1, 1): gold_tafel(T, (c * V, r * 1.4, 6), 2.5, 6.2, (0, r))
        gold_tafel(T, ((c + s * 4.5) * V, 0, 6), 1.9, 6.2, (s, 0))
        L = T.lage(.42, (c * V, 0, 12)); bild(L, STERN, 0, 0, -1, 2, {"#": "gold_h"})
        for i in range(5): x = s * (16 - i); box(Z, x, x + 1, -1, 2, 19 + i, 24, "gold_d")
    q(Z, 33, 3, 23, 33, "gold"); q(Z, 27, 3, 33, 35, "gold")
    for r in (-1, 1):
        for y in (2, 3):
            for w, a, b in ((29, 22, 23), (33, 23, 33), (29, 33, 34)): q(Z, w, 1, a, b, "gold", 0, r * y)
        for w, a, b in ((27, 24, 25), (29, 25, 31), (27, 31, 32)): q(Z, w, 1, a, b, "nacht", 0, r * 3)
        for w, a, b in ((29, 23, 24), (31, 24, 25), (31, 31, 32), (29, 32, 33)): q(Z, w, 1, a, b, "gold_h", 0, r * 4)
        for w, a, b in ((27, 24, 25), (27, 31, 32)):
            for x in range(-13, 14): Z.pop((x, r * 4, a), None)
        for x in (-15, 15): box(Z, x, x + 1, r * 4, r * 4 + 1, 25, 31, "gold_h")
    L = T.lage(.36, (0, 0, 14)); bild(L, KRONE, 0, 0, -2, 3, {"#": "gold_h"})
    for r in (-1, 1):
        for x, R, cols in ((0, .72, ["rubin0", "rubin0", "rubin1"]), (-1.55, .42, ["cyan0", "cyan0", "cyan1"]), (1.55, .42, ["cyan0", "cyan0", "cyan1"]), (-2.85, .42, ["smaragd", "smaragd", "blatt3"]), (2.85, .42, ["smaragd", "smaragd", "blatt3"])):
            z = 15.35 if x == 0 else 15.0; y = r * .9 # flacher Achteck-Stein nach vorne/hinten
            M = Vector((x, y, z)); e = [M + Vector((math.cos((i + .5) * math.pi / 4) * R, 0, math.sin((i + .5) * math.pi / 4) * R * 1.2)) for i in range(8)]; f = [M + (p - M) * .55 + Vector((0, r * .22, 0)) for p in e]
            for i in range(8): T.fl.append(([e[i], e[(i + 1) % 8], f[(i + 1) % 8], f[i]], cols[0] if i > 3 else cols[2], Vector((0, r, 0)) + (e[i] - M) * .1))
            T.fl.append((f, cols[1] if x == 0 else cols[2], Vector((0, r, 0))))
    return T

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material(); alle = {}
    for look, (tor, pf, fe) in {"Stein": (stein_tor, stein_pfosten, stein_feld), "Silber": (silber_tor, silber_pfosten, silber_feld), "Gold": (gold_tor, gold_pfosten, gold_feld)}.items():
        alle[look] = [tor(look + "_Tor").bauen(mat), pf(look + "_PfostenA", True).bauen(mat), pf(look + "_PfostenB", False).bauen(mat), fe(look + "_Feld").bauen(mat)]
    teile = [o for l in alle.values() for o in l]
    for i, o in enumerate(teile): o.location = (i * 30, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in teile: o.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"{NAME}.fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True)
    # Bilder wie auf der Vorlage: Tor, Zaun vorne, Tor schraeg, Ecke
    sc = bpy.context.scene; C = sc.collection.objects
    for o in teile: o.location = (0, 0, -500)
    def setz(o, x, y=0, rot=0):
        n = o.copy(); n.location = (x, y, 0); n.rotation_euler = (0, 0, rot); C.link(n); return n
    sonne = D.lights.new("S", "SUN"); sonne.energy = 2.0; so = D.objects.new("S", sonne); C.link(so); so.rotation_euler = (math.radians(48), math.radians(8), math.radians(-28))
    w = D.worlds.new("H"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (.8, .82, .88, 1); bg.inputs["Strength"].default_value = .6
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError: sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    cam = D.cameras.new("K"); co = D.objects.new("K", cam); C.link(co); sc.camera = co
    def foto(datei, pos, ziel, ortho, bx, by):
        cam.type = "ORTHO"; cam.ortho_scale = ortho; co.location = pos; co.rotation_euler = (Vector(ziel) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = bx, by; sc.render.filepath = os.path.join(OUT, "Renders", datei); bpy.ops.render.render(write_still=True)
    for i, (look, (tor, a, b, f)) in enumerate(alle.items()):
        X = i * 200; L = look.lower()
        setz(tor, X)
        for k in range(3): setz(a if k == 1 else b, X + 20 + k * 8)
        for k in range(2): setz(f, X + 24 + k * 8)
        foto(f"gehege_{L}_vorne.png", (X + 13, -100, 8.4), (X + 13, 0, 8.4), 52, 1600, 640)
        E = X + 80; setz(tor, E); ex = E + 26; setz(a, ex)
        setz(f, ex + 4); setz(b, ex + 8); setz(f, ex, -4, -math.pi / 2); setz(b, ex, -8, -math.pi / 2) ; setz(f, ex, 4, -math.pi / 2)
        foto(f"gehege_{L}_schraeg.png", (E + 13 - 50, -80, 52), (E + 13, 0, 5.5), 46, 1600, 800)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{NAME}.blend"))
    print("FERTIG")
