# Trainingsgeraet in 10 Stufen nach Konzept/*.webp. Ein Skript baut alles neu:
#   blender -b --factory-startup --python trainingsgeraet_build.py -- [1,5,10|alle] [bilder] [export]
# bilder -> Renders/stufeNN_{front,side,back,top,hero}.png; export -> roblox/trainingsgeraet.fbx + geraet_daten.json
# Groessen (Studs): Hoehe H je Stufe aus der Uebersicht; Platte und Horn sind ueberall gleich hoch (Spieler ist immer gleich gross).
import bpy, sys, os, math, json, random
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import geraet_kit as gk
from geraet_kit import Teil, V, M
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["alle", "bilder"]
STUFEN = range(1, 11) if args[0] == "alle" else [int(x) for x in args[0].split(",")]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
os.makedirs(HIER + "/roblox", exist_ok=True); os.makedirs(HIER + "/Renders", exist_ok=True)
IMG = gk.palette(HIER + "/roblox/geraet_palette.png")

def material(name, glow=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = IMG; t.interpolation = "Closest"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55
    if glow: nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .9
    return m
MAT, MATG = material("Geraet"), material("GeraetGlow", True)
GLOW = dict(orange="FF9A2E", lava="FF7A1E", gelb="FFE27A", cyan="35D3F0", gold="FFD64A")
SEG = ["8A3FE8", "2F6BFF", "22C9E8", "35D94A", "FFE01F", "FF9A1F", "FF4FC0"]   # Anzeige von unten nach oben
PZ, HORNZ = .62, 4.65       # Plattenhoehe, Hornmitte
PADW, PADT = 5.4, 4.2

class G:
    """Ein Geraet: sammelt Teile und Punkte fuer Roblox."""
    def __init__(s, n):
        s.n = n; s.k = Teil("Koerper"); s.teile = [s.k]; s.gl = {}; s.d = {"n": n}
    def teil(s, name, pivot): t = Teil(name, pivot); s.teile.append(t); return t
    def glow(s, farbe):
        if farbe not in s.gl: s.gl[farbe] = Teil("Glow_" + farbe, glow=farbe); s.teile.append(s.gl[farbe])
        return s.gl[farbe]

GM = {"orange": "orange", "lava": "orange", "gelb": "gold", "cyan": "cyan", "gold": "gold"}

def platte(g, rahmen, flaeche, vorn):
    """Trittplatte: flache Rampe vor dem Sockel (vorn = y der Sockelfront)."""
    k = g.k; y0, y1 = vorn - PADT, vorn + .3; w = PADW / 2
    def keil(w, y0, y1, z0, z1, mat, b, tief=0):
        r = lambda e, dz: [(-w + e, y0 + e, z0 + dz), (w - e, y0 + e, z0 + dz), (w - e, y1 - e, z1 + dz), (-w + e, y1 - e, z1 + dz)]
        u = [(-w, y0, tief), (w, y0, tief), (w, y1, tief), (-w, y1, tief)]
        k._huelle([u, r(0, -b), r(b, 0)], mat, kanten=(1,))
    keil(w, y0, y1, .5, .82, rahmen, .1)
    keil(w - .55, y0 + .5, y1 - .55, .57, .85, flaeche, .05, .3)
    ym = (y0 + y1) / 2
    for s in (-1, 1):   # Fussabdruecke
        for dy, rx, ry in ((.42, .36, .5), (-.45, .3, .36)):
            a = [(s * .72 + rx * math.cos(t), ym + dy + ry * math.sin(t)) for t in [math.pi / 8 + i * math.tau / 8 for i in range(8)]]
            z = lambda y: .57 + (.85 - .57) * (y - y0 - .5) / (y1 - y0 - 1.05)
            k._huelle([[(x, y, z(y) - .02) for x, y in a], [(x, y, z(y) + .035) for x, y in a]], "fuss")
    g.d["platte"] = [0, ym, .72]; g.d["platteG"] = [PADW, y1 - y0]

def horn(g, pfosten, fuss, bogen="gold", schlauch=None, dick=.32, ziel=None, weit=1.2):
    y = g.d["platte"][1]; k = g.k; xm = -PADW / 2 + .05; xe = xm - 2.35
    k.kasten((xe - .35, y, .28), (1.25, 1.25, .56), fuss, .1); k.stab((xe - .35, y, .5), (xe - .35, y, HORNZ - .55), dick, pfosten)
    k.rohr([(xe - .35, y, HORNZ - .75), (xe - .35, y, HORNZ - .28), (xe - .08, y, HORNZ), (xe + .35, y, HORNZ)], .4, bogen)
    h = g.teil("Horn", (xe + .3, y, HORNZ)); r = weit
    h.dreh((xe + .25, y, HORNZ), [(.4, 0), (.5, .12), (.56, .5), (.95 * r, 1.75), (1.08 * r, 1.9), (1.08 * r, 2.05), (.9 * r, 2.06), (.8 * r, 1.7), (.3, .5), (.02, .46)], "orange", 8, "X", kanten=(4, 6), mats={7: ("rachen", 0), 8: ("rachen", 2), 9: ("rachen", 2)})
    if schlauch and ziel: k.rohr([(xe - .35, y, .95), (xe - .35, y + 1.0, .95), (xe + .1, y + 1.7, .95), ziel], .27, schlauch)
    import bmesh
    c = V((xe + .3, y, HORNZ)); bmesh.ops.rotate(h.bm, cent=c, matrix=M.Rotation(math.radians(-20), 3, "Z"), verts=h.bm.verts[:])
    g.d["horn"] = [round(c.x + 1.95 * math.cos(math.radians(20)), 3), round(y - 1.95 * math.sin(math.radians(20)), 3), HORNZ]

def roehre(g, z0, z1, r, y, ring="gold", hoch=.6, unten=True):
    """Glasroehre (Glas + Blase kommen in Roblox als glatte Teile), Stange, Gewichte mit Haken."""
    k = g.k
    if unten:
        for z, h in ((z0 + hoch / 2, hoch), (z1 - hoch * .4, hoch * .8)): k.prisma((0, y, z), r + .22, h, ring, 8)
        gz0, gz1 = z0 + hoch, z1 - hoch * .8
    else: gz0, gz1 = z0, z1; k.prisma((0, y, z0 + .1), r + .05, .2, ring, 8)
    k.stab((0, y, gz0), (0, y, gz1 + .1), .075, "gold", 6)
    L = gz1 - gz0; hg = L * .082; w = g.teil("Gewichte", (0, y, gz0)); z = gz0 + .16
    for i in range(4): w.prisma((0, y, z + hg / 2), r * .7, hg * .94, "gewicht", 10, fase=.09); z += hg
    rr = r * .17; w.rohr([(rr * math.cos(a), y - .02, z + rr * 1.1 + rr * math.sin(a)) for a in [i * math.tau / 8 for i in range(8)]], r * .06, "gold", 6, zu=True)
    w.stab((0, y, z + rr * 2.1), (0, y, z + rr * 2.1 + L * .06), .1, "gold", 6)
    g.d["glas"] = [0, y, (gz0 + gz1) / 2, r, L]; g.d["gewichtOben"] = z + rr * 2.1 + L * .06 - gz0; g.d["gz"] = [gz0, gz1]

def glocke(g, z, gr, y, mat="gold"):
    """z = Aufhaengung oben, gr = Durchmesser unten."""
    t = g.teil("Glocke", (0, y, z)); r = gr / 2; h = gr * .7
    t.dreh((0, y, z - h - .12), [(.02, h * .5), (r * .5, h * .4), (r * .84, .04), (r, .0), (r, .02 + h * .1), (r * .8, h * .22), (r * .62, h * .5), (r * .55, h * .78), (r * .34, h * .93), (r * .1, h * .97)], mat, 12, kanten=(3,), mats={0: ("gold2", 2), 1: ("gold2", 2)})
    t.prisma((0, y, z), r * .26, r * .3, mat, 8); t.dreh((0, y, z - h - .3), [(.02, 0), (r * .2, r * .12), (r * .2, r * .28), (.02, r * .4)], "gold2", 8)
    g.d["glocke"] = [0, y, z, gr]

def anzeige(g, x, y, z0, z1, w):
    """Regenbogen-Anzeige: Rahmen + Vertiefung hier, die 7 Felder als leuchtende Teile in Roblox."""
    k = g.k; e = w * .24; ach = lambda a, b0, b1, e: [(x - a + e, b0), (x + a - e, b0), (x + a, b0 + e), (x + a, b1 - e), (x + a - e, b1), (x - a + e, b1), (x - a, b1 - e), (x - a, b0 + e)]
    k.platte(ach(w / 2, z0, z1, e), y + .12, .5, "gold", .07); k.platte(ach(w / 2 - .24, z0 + .24, z1 - .24, e * .7), y - .13, .06, "navy", .01, hell=False)
    a, b = z0 + .3, z1 - .3; h = (b - a) / 7
    g.d["anzeige"] = [[x, y - .2, a + h * (i + .5)] for i in range(7)]; g.d["feld"] = [w - .62, .22, h * .88]

def uhr(g, x, y, z, r):
    k = g.k; k.prisma((x, y + .1, z), r, .5, "gold", 8, achse="Y"); k.prisma((x, y - .16, z), r * .76, .06, "weiss", 8, achse="Y", fase=.01)
    t = g.teil("Zeiger", (x, y - .24, z)); t.platte([(x - r * .11, z - r * .28), (x + r * .11, z - r * .28), (x + r * .07, z + r * .6), (x - r * .07, z + r * .6)], y - .24, .07, "zeiger", .015)
    t.prisma((x, y - .27, z), r * .17, .12, "zeiger", 8, achse="Y", fase=.02); g.d["uhr"] = [x, y - .24, z]

def kappe(g, x, y, z, r, mat, stufen=3, h=.36, f=.74, n=4, krone=None):
    q = r
    for i in range(stufen):
        if n == 4: g.k.kasten((x, y, z + h / 2), (q * 2, q * 2, h), mat, .08)
        else: g.k.prisma((x, y, z + h / 2), q, h, mat, n)
        z += h; q *= f
    if krone: g.k.dreh((x, y, z - .05), [(.05, 0), (.22, .06), (.34, .28), (.34, .42), (.18, .64), (.02, .7)], krone, 8)

def bogen(g, x, z0, z1, y, mat, d=.38, vier=False, rund=False):
    """Bogen von Saeule zu Saeule."""
    h = z1 - z0; f = [(1, 0), (.93, .42), (.62, .88), (.3, 1)] if not rund else [(1, 0), (.95, .4), (.78, .72), (.5, .93), (.2, 1)]
    P = [(-x * a, y, z0 + h * b) for a, b in f] + [(x * a, y, z0 + h * b) for a, b in f[::-1]]
    g.k.rohr(P, d, mat, 4 if vier else 8); g.k.kasten((0, y, z1), (d * 2.6, d * 2.7, d * 2.5), mat, .1)

def banner(g, x, y, z0, z1, w, stoff, rand="gold", v=-1):
    s = lambda w, a, b, k: [(x - w, b), (x - w, a), (x, a + k), (x + w, a), (x + w, b)]
    g.k.platte(s(w / 2, z0, z1, w * .36), y, .14, rand, .03); g.k.platte(s(w / 2 - .13, z0 + .26, z1, w * .36), y + v * .06, .1, stoff, .02)
    c = w * .27; z = (z0 + z1) / 2 + .12   # Krone
    g.k.platte([(x - c, z - c * .7), (x + c, z - c * .7), (x + c * 1.15, z + c * .6), (x + c * .5, z), (x, z + c * .9), (x - c * .5, z), (x - c * 1.15, z + c * .6)], y + v * .13, .07, rand, .015)

def kamin(g, x, y, z0, z1, mast, stoff, b0, r=.42, rohrz=None, grund=1.3, kugel=False):
    s = 1 if x > 0 else -1; k = g.k; k.stab((x, y, z0), (x, y, z1), r, mast)
    k.prisma((x, y, z1 + .2), .92, .5, "gold", 8); k.prisma((x, y, z1 + .62), .66, .34, "gold", 8); (k.prisma((x, y, z1 + .93), .4, .28, "gold", 8) if not kugel else kappe(g, x, y, z1 + .75, .3, "gold", 1, .1, krone="gold"))
    g.d.setdefault("kamine", []).append([x, y, z1 + 1.1])
    banner(g, x, y - .72, b0, z1 + .02, 1.6, stoff); k.kasten((x, y, z1 - .08), (1.7, 1.5, .16), "gold", .05)
    banner(g, x, y + .72, b0, z1 + .02, 1.6, stoff, v=1)

def rohrpaar(g, x0, x1, y, z, zg, mat="gold", r=.36):
    for s in (-1, 1): g.k.rohr([(s * x0, y, z), (s * (x1 - .5), y, z), (s * x1, y, z - .5), (s * x1, y, zg)], r, mat, flansch=.3)

def fenster(g, y, z, farbe="gelb", w=.68, ab=1.12, rahmen="gold"):
    for i in (-1, 0, 1):
        if rahmen: g.k.kasten((i * ab, y + .02, z), (w + .24, .16, w * .86 + .22), rahmen, .04)
        g.glow(farbe).kasten((i * ab, y - .07, z), (w, .12, w * .8), GM[farbe], .04)

def bretter(k, c, g, mats, n, achse="z", fase=.06):
    """Flaeche aus n Brettern/Steinen, Farben im Wechsel."""
    for i in range(n):
        cc, gg = list(c), list(g); a = "xyz".index(achse); gg[a] = g[a] / n - .03; cc[a] = c[a] - g[a] / 2 + g[a] / n * (i + .5); k.kasten(cc, gg, mats[i % len(mats)], fase)

def steine(k, c, g, mats, lagen, n, fase=.07, rnd=None):
    """Mauer-Quader: versetzte Steine auf einem Kern."""
    R = random.Random(int(abs(c[0]) * 7 + g[0] * 13 + lagen)); h = g[2] / lagen; w = g[0]
    for l in range(lagen):
        z = c[2] - g[2] / 2 + h * (l + .5); xs = [i / n for i in range(n + 1)] if l % 2 == 0 else [0] + [(i + .5) / n for i in range(n)] + [1]
        for a, b in zip(xs, xs[1:]): k.kasten((c[0] - w / 2 + w * (a + b) / 2, c[1], z), (w * (b - a) - .025, g[1] - R.random() * .05, h - .025), mats[R.randrange(len(mats))], fase)

def tropfen(k, x0, x1, y, z, d, h, mat, saat, dicke=.35, achse="x"):
    """Moos-/Schnee-Saum mit eckigen Tropfen."""
    R = random.Random(saat); n = max(3, int((x1 - x0) / .55)); P = [(x0, z)]; w = (x1 - x0) / n
    for i in range(n):
        t = h * (.35 + .65 * R.random()) if i % 2 else h * .3; a = x0 + i * w
        P += [(a + w * .15, z - t), (a + w * .85, z - t)]
    P += [(x1, z), (x1, z + dicke), (x0, z + dicke)]
    if achse == "x": k.platte(P, y, d, mat, .07)
    else: k.platte(P, 0, d, mat, .07, mtx=M.Translation((y, 0, 0)) @ M.Rotation(math.pi / 2, 4, "Z"))

# ---------------------------------------------------------------- Stufen
def stufe1(g):
    k = g.k; D = 4.4; f = -D / 2; H = 8.2; bretter(k, (0, 0, .48), (10.6, D, .92), ("holz", "holz2"), 4, "y"); bretter(k, (0, .25, 1.28), (8.2, D - 1.1, .68), ("holz2", "holz"), 3, "y")
    platte(g, "holz", "dunkelholz2", f); horn(g, "holz2", "holz", dick=.4)
    yh = g.d["platte"][1]; xh = g.d["horn"][0] - 2.7
    X, y = 2.2, .35; zt = 6.55
    for s in (-1, 1):
        k.prisma((s * X, y, 4.1), .5, 5.0, "holz" if s < 0 else "holz2", 8)
        k.kasten((s * X, y, zt + .45), (1.15, 1.15, .8), "holz", .16)
        k.balken((s * (X + .1), y, zt + .62), (s * .12, y, H - .42), .72, .8, "holz2" if s < 0 else "holz", .1)
        for z in (1.78, 2.05, zt - .3, zt - .03): k.prisma((s * X, y, z), .72, .3, "seil", 10, fase=.12)
    for x in (-.24, 0, .24): k.prisma((x, y, H - .42), .66, .28, "seil", 10, achse="X", fase=.12)
    for z in (.95, 1.2): k.prisma((xh, yh, z - .2), .56, .27, "seil", 10, fase=.11)
    roehre(g, 1.62, 5.9, 1.12, y - .1, unten=False); glocke(g, H - .85, 1.75, y - .1); g.d["H"] = H

def stufe2(g):
    k = g.k; D = 4.6; f = -D / 2; H = 9.2
    bretter(k, (0, 0, .5), (10.6, D, .92), ("dunkelholz", "dunkelholz2"), 4, "y"); bretter(k, (0, .25, 1.32), (8.4, D - 1.1, .7), ("dunkelholz2", "dunkelholz"), 3, "y")
    platte(g, "kupfer", "dunkelholz2", f); horn(g, "dunkelholz", "kupfer", dick=.42)
    niet = lambda x, yy, z, a="Y": k.prisma((x, yy, z), .17, .16, "kupfer", 8, achse=a, fase=.06)
    for sx in (-1, 1):
        for sy in (-1, 1): k.kasten((sx * 4.85, sy * (D / 2 - .5), .52), (1.2, 1.2, 1.08), "kupfer", .13); niet(sx * 4.85, sy * (D / 2 + .1), .52); niet(sx * 5.47, sy * (D / 2 - .5), .52, "X")
    X, y = 2.35, .35; zt = 7.5
    for s in (-1, 1):
        k.kasten((s * X, y, 4.5), (1.1, 1.1, 5.4), "dunkelholz" if s < 0 else "dunkelholz2", .1)
        for z, h in ((2.1, .8), (zt - .35, .95)):
            k.kasten((s * X, y, z), (1.55, 1.55, h), "kupfer", .12)
            for d in (-.38, .38): niet(s * X + d, y - .8, z); niet(s * X + d, y + .8, z)
        k.kasten((s * X, y, zt + .3), (1.15, 1.2, .42), "kupfer", .1)
    bogen(g, X, zt + .35, H - .4, y, "kupfer", .42, vier=True, rund=True)
    roehre(g, 1.68, 6.75, 1.22, y - .1, unten=False); glocke(g, H - .85, 1.95, y - .1); g.d["H"] = H

def pfeiler(g, X, y, z0, z1, w, mats, lagen, sockel=True):
    for s in (-1, 1):
        h = (z1 - z0) / lagen
        for i in range(lagen): g.k.kasten((s * X, y, z0 + h * (i + .5)), (w, w, h - .02), mats[(i + (s > 0)) % len(mats)], .09)

def stufe3(g):
    k = g.k; D = 5.2; f = -D / 2; H = 10.3; steine(k, (0, 0, .52), (10.8, D, 1.04), ("creme", "creme2"), 1, 6); steine(k, (0, .2, 1.4), (9.2, D - 1.3, .72), ("creme2", "creme"), 1, 5)
    platte(g, "creme", "dunkelholz2", f); horn(g, "creme2", "creme", dick=.42)
    R = random.Random(3)
    for a, b in ((-5.45, -2.9), (2.9, 5.45)): tropfen(k, a, b, f + .14, 1.02, .5, .62, "moos", int(a * 9)); k.kasten(((a + b) / 2, -.2, 1.22), (b - a, D - .3, .34), "moos", .12)
    tropfen(k, -5.45, 5.45, D / 2 - .14, 1.02, .5, .62, "moos", 5)
    for s in (-1, 1): tropfen(k, -D / 2 + .1, D / 2 - .1, s * 5.3, 1.02, .5, .55, "moos", 8 + s, achse="y"); k.kasten((s * 3.8, .2, 1.86), (1.9, 3.2, .26), "moos", .1)
    X, y = 2.75, .45; zt = 7.9
    for s in (-1, 1):
        k.kasten((s * X, y, 2.05), (1.9, 1.9, .6), "creme", .13)
        for i in range(4): k.prisma((s * X, y, 2.3 + 1.4 * (i + .5)), .82, 1.38, ("creme", "creme2")[i % 2], 8)
        k.prisma((s * X, y, zt + .1), .7, .7, "creme", 8)
        k.prisma((s * X, y, zt - .55), 1.02, .62, "moos", 8, fase=.14)   # Mooskragen mit Tropfen
        for i in range(8):
            w = i * math.tau / 8; k.kasten((s * X + .84 * math.cos(w), y + .84 * math.sin(w), zt - .95 - .25 * R.random()), (.42, .42, .5 + .35 * R.random()), "moos", .12, rot=(0, 0, math.degrees(w)))
        prof = [(.68, .02), (1.42, 0), (1.62, .2), (1.55, .55), (1.22, 1.1), (.72, 1.48), (.1, 1.62)]
        k.dreh((s * X, y, zt + .25), prof[:2], "creme2", 10, kanten=()); k.dreh((s * X, y, zt + .25), prof[1:], "pilz", 10)
        for w, i, r in ((-90, 3, .3), (-35, 3, .24), (30, 3, .28), (95, 3, .3), (150, 3, .24), (205, 3, .28), (-62, 5, .2), (60, 5, .22), (178, 5, .2)):
            a, b = prof[i], prof[i + 1] if i < 5 else prof[i - 1]; t = .25; rr, zz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; w = math.radians(w)
            nr, nz = (b[1] - a[1]), -(b[0] - a[0]); L = math.hypot(nr, nz) * (1 if nr > 0 or nz > 0 else -1); n = V((nr / L * math.cos(w), nr / L * math.sin(w), nz / L)); p = V((s * X + rr * .965 * math.cos(w), y + rr * .965 * math.sin(w), zt + .25 + zz))
            k.stab(p - n * .06, p + n * .1, r, "punkt", 8, fase=.05)
        k.prisma((s * X, y, zt + 1.86), .3, .12, "punkt", 8, fase=.04)
    bogen(g, X - .5, zt + .9, H - .45, y, "gold", .3); roehre(g, 1.72, 7.75, 1.32, y - .15, hoch=.42); glocke(g, H - .75, 1.95, y - .15); anzeige(g, X, y - 1.2, 2.55, 7.0, 1.5); g.d["H"] = H

def stufe4(g):
    k = g.k; D = 5.4; f = -D / 2; H = 11.4; steine(k, (0, 0, .55), (11.4, D, 1.1), ("eis", "eis2", "eis"), 1, 6); steine(k, (0, .2, 1.55), (9.4, D - 1.3, .9), ("eis2", "eis"), 1, 4)
    platte(g, "eis2", "navy", f); horn(g, "eis", "eis2", dick=.42)
    def haufen(x, y, z, w, d, h): k.kasten((x, y, z + h * .35), (w, d, h * .7), "schnee", .2, oben=(.86, .86)); k.kasten((x + w * .06, y, z + h * .75), (w * .62, d * .64, h * .5), "schnee", .18, oben=(.8, .8))
    for x, y, z, w, d, h in ((-4.6, -1.7, 1.08, 2, 1.6, .55), (4.6, -1.7, 1.08, 1.9, 1.6, .5), (-4.6, 1.9, 1.08, 2, 1.5, .55), (4.6, 1.9, 1.08, 2, 1.5, .55), (-3, .4, 1.98, 2.5, 2.5, .62), (3, .4, 1.98, 2.5, 2.5, .55), (0, 1.8, 1.98, 2.8, .9, .45)): haufen(x, y, z, w, d, h)
    X, y = 2.95, .5; zt = 8.9; pfeiler(g, X, y, 1.9, zt, 1.6, ("eis", "eis2"), 5)
    P = [(-X, y, zt), (-X + .1, y, zt + .85), (-1.5, y, H - .62), (1.5, y, H - .62), (X - .1, y, zt + .85), (X, y, zt)]
    k.rohr(P, .62, "eis", 4); Q = [(-X - .1, y, zt + .85), (-1.62, y, H - .42), (1.62, y, H - .42), (X + .1, y, zt + .85)]
    for a, b in zip(Q, Q[1:]): k.balken(a, b, .72, 1.45, "schnee", .2)
    for q in Q[1:3]: k.kasten((q[0], y, q[2]), (.95, 1.5, .8), "schnee", .24)
    for s in (-1, 1):
        haufen(s * (X + .1), y, zt - .15, 2.7, 2.5, 1.3); k.kasten((s * (X + .1), y, zt - .05), (2.5, 2.3, .5), "schnee", .2)
        for dx, dy, l, r in ((1.05, -.8, 1.9, .27), (.55, -1.05, 1.0, .22), (.1, -1.1, .7, .19), (-.95, -.85, 1.15, .22), (1.1, 0, 1.3, .24), (1.05, .85, 1.7, .26), (.3, 1.05, 1.0, .22), (-.7, 1.0, 1.4, .23)):
            k.stab((s * (X + .1 + dx), y + dy, zt), (s * (X + .1 + dx), y + dy, zt - l), r, "eis2", 6, r2=.02, fase=.03)
    for x, l in ((-1.2, .5), (1.25, .55), (-.75, .35)): k.stab((x, y - .3, H - .9), (x, y - .3, H - .9 - l), .17, "eis2", 6, r2=.02, fase=.02)
    roehre(g, 1.98, 8.45, 1.42, y - .2, hoch=.4); glocke(g, H - 1.0, 2.15, y - .2); anzeige(g, X, y - 1.12, 4.55, 8.5, 1.5); uhr(g, X, y - 1.14, 3.55, .86); g.d["H"] = H

def gross(g, H, B, haupt, haupt2, stoff, mast, plattenfl="navy", X=3.05, sockelband="gold", kegel=False, pf=True, kamine=True, stein=False, b2=8.9, kaprohr=True, D=6.0, stufen3=False, kugel=False):
    """Gemeinsamer Aufbau der Stufen 5 bis 10."""
    k = g.k; f = -D / 2; zb = 1.35; zs = 2.85; y = .75
    if stein:
        steine(k, (0, 0, zb / 2), (B, D, zb), (haupt, haupt2, haupt), 1, 6)
        steine(k, (0, .15, zb + .4), (B - 1.9, D - 1.0, .8), (haupt2, haupt), 1, 5); steine(k, (0, .3, zb + 1.13), (b2, D - 1.9, .74), (haupt, haupt2), 1, 4)
    else:
        k.kasten((0, 0, .36), (B, D, .72), sockelband, .12); k.kasten((0, 0, 1.02), (B - .12, D - .12, .66), haupt, .1); k.kasten((0, .25, (zb + zs) / 2), (b2, D - 1.6, zs - zb), haupt, .12)
        for s in (-1, 1): k.kasten((s * (b2 / 2 + .35), .25, zb + .22), (.9, D - 2.0, .44), haupt2, .08)
    platte(g, "gold", plattenfl, f); horn(g, mast, haupt, dick=.36, schlauch="gold", ziel=(-B / 2 + 1.2, f + .15, .95), weit=1.3 if g.n >= 6 else 1.22)
    zt = H - 2.65
    roehre(g, zs, zt - .4, 1.62, y - .55, hoch=.62)
    fy = f + .95 if not stein else f + .85
    k.kasten((0, fy + .12, 2.15), (3.9, .5, 1.25), haupt, .1); fenster(g, fy - .16, 2.12)
    g.X, g.y, g.zs, g.zt, g.f, g.B, g.D, g.fy = X, y, zs, zt, f, B, D, fy
    if pf:
        w = 2.3 if stein else 1.95
        for s in (-1, 1): k.kasten((s * X, y, (zs + zt) / 2), (w, w, zt - zs), haupt, .13) if not kegel else k.kasten((s * X, y, (zs + zt) / 2), (w + .75, w + .55, zt - zs), haupt, .13, oben=(.7, .75))
    if kamine:
        for s in (-1, 1): kamin(g, s * 5.55, y + .55, zb, zt - .95 - (H - 12.6) * .1, mast, stoff, zt - 4.0 - (H - 12.6) * .1, kugel=kugel)
        rohrpaar(g, b2 / 2 - .2, 6.45 if B > 14.4 else 6.2, y - .35, 2.05, zb)
    za = zt - .5; anzeige(g, X, y - 1.32 - (.12 if kegel or stein else 0), za - 4.35 - (H - 12.6) * .28, za, 1.72); uhr(g, X, y - 1.34 - (.22 if kegel else .14 if stein else 0), za - 5.35 - (H - 12.6) * .28, 1.0)
    glocke(g, H - .72, 2.3 + (H - 12.6) * .09, y - .55); g.d["H"] = H

def lueftung(g, c="gold", fl="navy", schl="gewicht"):
    k = g.k; y = g.D / 2 + .02; a = lambda w, h, e: [(-w + e, 1.5 - h), (w - e, 1.5 - h), (w, 1.5 - h + e), (w, 1.5 + h - e), (w - e, 1.5 + h), (-w + e, 1.5 + h), (-w, 1.5 + h - e), (-w, 1.5 - h + e)]
    k.kasten((0, y - .7, 1.5), (4.6, 1.5, 2.4), g.haupt, .1); k.platte(a(2.15, 1.05, .4), y + .1, .3, c, .07); k.platte(a(1.85, .76, .3), y + .22, .14, g.haupt, .02)
    for i in (-1, 0, 1): k.kasten((0, y + .3, 1.5 + i * .44), (2.9, .1, .22), fl, .03)

def baender(g, mats, zs, w=2.25, seiten=(-1, 1), kegel=False):
    for s in seiten:
        for z, h in zs:
            t = (z - g.zs) / (g.zt - g.zs); ww = w if not kegel else (2.7 + .22) * (1 - .3 * t)
            g.k.kasten((s * g.X, g.y, z), (ww, ww if not kegel else ww * .95, h), mats, .1)

def stufe5(g):
    g.haupt = "blau"; gross(g, 12.6, 14.4, "blau", "blau2", "blau", "blau2"); zt = g.zt; X = g.X
    baender(g, "gold", ((5.0, .6), (7.4, .6)), seiten=(-1,)); baender(g, "gold", ((zt + .02, .62),), 2.4)
    for z in (5.0, 7.4): g.k.kasten((X, g.y + .35, z), (2.2, 1.5, .55), "gold", .09)
    for s in (-1, 1): kappe(g, s * X, g.y, zt + .33, .98, "blau", 3, .36)
    bogen(g, X - .75, zt + .75, 12.6 - .42, g.y - .1, "gold", .36); lueftung(g)

def risse(g, y, mtx=None, listen=()):
    for P, b in listen: g.glow("lava").streifen(P, b, y, "orange", .1, mtx); g.glow("gelb").streifen(P, b * .42, y - .05, "gold", .08, mtx)

def stufe6(g):
    g.haupt = "basalt"; gross(g, 13.4, 14.6, "basalt", "basalt2", "rot", "basalt2", stein=True); k = g.k; X, y, zt = g.X, g.y, g.zt
    for s in (-1, 1): k.kasten((s * X, y, zt + .1), (2.5, 2.5, .75), "basalt2", .13); kappe(g, s * X, y, zt + .45, 1.05, "basalt", 3, .36)
    bogen(g, X - .8, zt + .6, 13.4 - .42, y - .1, "gold", .34)
    z0, z1 = g.zs, zt; h = z1 - z0; F = y - 1.16
    risse(g, F, listen=[([(-X + .5, z1 - .3), (-X + .25, z1 - h * .14), (-X - .3, z1 - h * .3), (-X + .45, z1 - h * .5), (-X - .15, z1 - h * .68), (-X + .3, z1 - h * .82), (-X, z0 + .05)], .34)])
    f = g.f
    risse(g, f + .5, listen=[([(-2.3, 2.05), (-3.1, 1.95), (-4.0, 1.5), (-4.8, 1.55)], .3), ([(2.4, 2.05), (3.2, 1.6), (4.3, 1.75), (5.0, 1.5)], .3)])
    risse(g, f, listen=[([(-3.6, 1.3), (-4.4, .95), (-4.9, .6), (-5.8, .08)], .34), ([(4.3, 1.3), (4.0, .8), (4.6, .5), (4.3, .08)], .32)])
    R = M.Rotation(math.pi, 4, "Z")   # hinten: geschlossene Wand mit Rissen
    k.kasten((0, y + 1.4, (z0 + z1) / 2), (4.9, .6, h - .1), "basalt2", .1)
    risse(g, -(y + 1.72), R, [([(-1.4, z1 - .4), (-.9, z1 - h * .3), (-1.5, z1 - h * .55), (-.7, z1 - h * .8), (-1.1, z0 + .1)], .4), ([(1.0, z1 - h * .32), (.55, z1 - h * .5), (1.2, z1 - h * .72), (.8, z0 + .1)], .34)])
    risse(g, -g.D / 2, R, [([(-1.6, 1.3), (-2.3, .8), (-2.2, .5), (-3.2, .05)], .4), ([(1.8, 1.3), (2.6, .7), (3.4, .4), (4.2, .05)], .38)])
    for s in (-1, 1): risse(g, -g.B / 2, M.Rotation(s * math.pi / 2, 4, "Z"), [([(-.4, 1.3), (.3, .85), (.1, .5), (.9, .05)], .34)]); risse(g, -X - 1.16, M.Rotation(s * math.pi / 2, 4, "Z"), [([(s * y - .3, z1 - .8), (s * y + .3, z1 - h * .4), (s * y - .1, z1 - h * .6), (s * y + .4, z1 - h * .85)], .32)])

def cluster(g, x, y, z, mats, gr=1.0, sockel=True):
    if sockel: g.k.kasten((x, y, z + .26), (2.1 * gr, 1.7 * gr, .52), "gold", .12); z += .4
    for i, (dx, dy, r, h, a, b) in enumerate(((0, 0, .5, 2.1, 0, 0), (-.5, -.1, .34, 1.35, 0, -22), (.5, -.1, .34, 1.45, 0, 22), (-.15, -.4, .27, .95, 20, -8), (.3, .35, .3, 1.1, -20, 12))):
        g.k.gem((x + dx * gr, y + dy * gr, z), r * gr, h * gr, mats[i % len(mats)], rot=(a, b, 0))

def stufe7(g):
    g.haupt = "lila"; gross(g, 14.2, 14.8, "lila", "lila2", "rot", "lila2", stein=True, plattenfl="navy"); X, y, zt = g.X, g.y, g.zt
    baender(g, "gold", ((zt * .56, .5),), 2.5, (-1,)); baender(g, "gold", ((zt + .1, .8),), 2.6)
    for s, c in ((-1, "cyan"), (1, "pink")):
        g.k.gem((s * X, y, zt + .4), .98, 3.0, c, .45, 6); g.k.prisma((s * X, y, zt + .56), 1.12, .26, "gold", 8)
        cluster(g, s * 5.35, g.f + .7, 1.3, (c,), 1.25); cluster(g, s * 5.6, g.D / 2 - .7, 1.3, (c,), .75)
    bogen(g, X - .85, zt + .55, 14.2 - .42, y - .1, "gold", .36)

def stufe8(g):
    g.haupt = "stahl"; gross(g, 15.1, 15.0, "stahl", "stahl2", "blau", "stahl2", stein=True); k = g.k; X, y, zt = g.X, g.y, g.zt; gl = g.glow("cyan")
    baender(g, "gold", ((zt - .75, .5), (zt + .1, .55)), 2.35)
    for s in (-1, 1):   # Energiespulen
        for i in range(3): gl.prisma((s * X, y, zt + .58 + i * .46), 1.0, .36, "cyan", 12, fase=.12); k.prisma((s * X, y, zt + .8 + i * .46), .8, .14, "stahl", 12, fase=.03)
        k.prisma((s * X, y, zt + 1.95), .98, .36, "stahl", 10); k.prisma((s * X, y, zt + 2.2), .62, .2, "gold", 8)
        b = [(-.1, 0), (.75, 1.25), (.22, 1.2), (.85, 2.3), (-.35, 2.3), (-.8, .95), (-.25, 1.0)]; z = zt + 2.2
        t = g.teil("Blitz" + ("L" if s < 0 else "R"), (s * X, y, z)); t.platte([(s * X + a * .92, z + q) for a, q in b], y, .5, "gold", .08)
        cluster(g, s * 5.35, g.f + .7, 1.3, ("cyan",), 1.1); cluster(g, s * 5.6, g.D / 2 - .7, 1.3, ("cyan",), .65)
        gl.kasten((s * 5.0, g.f + .02, .42), (3.6, .1, .2), "cyan", .03); gl.kasten((s * (g.B / 2 - .0), 0, .42), (.1, 4.2, .2), "cyan", .03)
    gl.kasten((0, g.D / 2 - .0, .42), (12, .1, .2), "cyan", .03); bogen(g, X - .85, zt + .5, 15.1 - 1.0, y - .1, "gold", .36)

def stufe9(g):
    g.haupt = "nacht"; gross(g, 16.0, 15.2, "nacht", "nacht2", "navy", "nacht2", kegel=True, sockelband="nacht", kugel=True); k = g.k; X, y, zt = g.X, g.y, g.zt; gl = g.glow("gold")
    k.kasten((0, 0, .78), (g.B + .14, g.D + .14, .3), "gold", .06)
    for s in (-1, 1): k.kasten((s * X, y, zt + .12), (2.2, 2.2, .62), "gold", .12); kappe(g, s * X, y, zt + .4, .8, "gold", 1, .35, krone="gold")
    bogen(g, X - .7, zt + .45, 16 - .45, y - .1, "gold", .36, rund=True); R = random.Random(9)
    F = lambda z: (1.35 * (1 - .3 * (z - g.zs) / (zt - g.zs)), 1.25 * (1 - .25 * (z - g.zs) / (zt - g.zs)))
    for s in (-1, 1):   # Sterne auf allen freien Seiten
        z = g.zs + .6
        while z < zt - .4:
            w, d = F(z); q = R.choice((.2, .28, .34)); x = R.uniform(-.65, .65) * w
            if s < 0: gl.kasten((s * X + x, y - d, z), (q, .1, q), "gold", .02)
            gl.kasten((s * X - x, y + d, z + .2), (q, .1, q), "gold", .02); gl.kasten((s * (X + w), y + x * .8, z + .1), (.1, q, q), "gold", .02); z += .62
        for a, q in ((3.6, .38), (4.9, .26), (6.1, .34)): gl.kasten((s * a, g.f - .02, 1.12), (q, .1, q), "gold", .02); gl.kasten((s * (a - 1), g.D / 2, 1.12), (q, .1, q), "gold", .02)
    lueftung(g)
    for name, r, z, nei, dreh, stei in (("RingA", 6.9, 10.5, 13, 20, (("pink", 200),)), ("RingB", 6.6, 8.5, -11, -15, (("cyan", 330), ("violett", 255)))):
        t = g.teil(name, (0, .2, z)); A = M.Translation((0, .2, z)) @ M.Rotation(math.radians(dreh), 4, "Z") @ M.Rotation(math.radians(nei), 4, "Y")
        t.rohr([A @ V((r * math.cos(w), r * math.sin(w), 0)) for w in [i * math.tau / 28 for i in range(28)]], .19, "gold", 6, zu=True)
        for c, w in stei:
            w = math.radians(w); p = A @ V((r * math.cos(w), r * math.sin(w), 0)); t.kasten(p, (1.05, 1.05, 1.05), c, .16, rot=(35, 35, 0))
        g.d[name] = [nei, dreh]

def stufe10(g):
    g.haupt = "marmor"; gross(g, 16.6, 15.4, "marmor", "marmor2", "navy", "marmor2", kegel=True, kugel=True); k = g.k; X, y, zt = g.X, g.y, g.zt
    for s in (-1, 1):
        k.kasten((s * X, y, zt + .12), (2.2, 2.2, .62), "gold", .12); kappe(g, s * X, y, zt + .4, .85, "marmor", 1, .3); kappe(g, s * X, y, zt + .66, .8, "gold", 2, .3, krone="gold")
        k.kasten((s * X, y, g.zs + .2), (3.0, 2.8, .4), "gold", .1)
        for yy, r in ((y - 1.12, 0), (y + 1.12, 180)):   # Raute im Goldrahmen
            if s > 0 and r == 0: continue
            q = lambda e: [(s * X, 8.2 - e * 1.25), (s * X + e, 8.2), (s * X, 8.2 + e * 1.25), (s * X - e, 8.2)]
            k.platte(q(.72), yy, .2, "gold", .05); k.platte(q(.5), yy + (-.08 if r == 0 else .08), .2, "cyan", .08)
        for a, b in (((s * X - .7, 11.4), (s * X - .2, 10.4)), ((s * X + .5, 6.4), (s * X - .3, 5.2))):
            if s < 0: k.streifen([a, ((a[0] + b[0]) / 2 + .2, (a[1] + b[1]) / 2), b], .12, y - 1.08, "ader", .3)
        for x0 in (4.0, 6.2): k.streifen([(s * x0, 1.3), (s * (x0 + .3), 1.0), (s * (x0 + .15), .75)], .1, g.f + .04, "ader", .08)
        # Fluegel: gestufte weisse Federn mit Goldrand, dreht am Pfeiler
        t = g.teil("Fluegel" + ("L" if s < 0 else "R"), (s * 3.7, y + 1.35, 7.5))
        A = [(3.5, 10.2), (4.6, 10.9), (8.25, 13.2), (8.25, 11.5), (7.85, 11.25), (7.85, 10.1), (7.3, 9.85), (7.3, 8.75), (6.6, 8.5), (6.6, 7.5), (5.8, 7.2), (5.8, 6.4), (4.7, 6.1), (3.5, 5.9)]
        t.platte([(s * a, z) for a, z in A], y + 1.35, .4, "gold", .07)
        # vier Federlagen, jede liegt vor der naechsten (von beiden Seiten)
        for i, (P, mat) in enumerate((([(3.7, 9.98), (4.65, 10.62), (8.03, 12.75), (8.03, 11.66), (4.6, 9.2), (3.7, 8.95)], "marmor"), ([(3.7, 8.85), (4.6, 9.1), (7.63, 11.2), (7.63, 10.24), (4.6, 8.1), (3.7, 7.95)], "marmor2"),
                ([(3.7, 7.85), (4.6, 8.0), (7.08, 9.7), (7.08, 8.9), (4.6, 7.15), (3.7, 7.05)], "marmor"), ([(3.7, 6.95), (4.6, 7.05), (6.38, 8.35), (6.38, 7.65), (5.6, 7.35), (5.6, 6.55), (4.65, 6.3), (3.7, 6.1)], "marmor2"))):
            for v in (-1, 1): t.platte([(s * a, z) for a, z in P], y + 1.35 + v * (.24 - i * .02), .2, mat, .05)
    bogen(g, X - .7, zt + .45, 16.6 - 1.05, y - .1, "gold", .36, rund=True); lueftung(g)
    k.kasten((0, .1, 1.62), (g.B - 1.9, g.D - 1.0, .56), "marmor2", .1); k.kasten((0, .1, 1.36), (g.B - 1.6, g.D - .75, .16), "gold", .05)
    h = g.teil("Heiligenschein", (0, y - .3, 16.6)); h.rohr([(2.5 * math.cos(w), y - .3 + 1.7 * math.sin(w), 16.6) for w in [i * math.tau / 20 for i in range(20)]], .2, "gold", 8, zu=True)
    k.kasten((0, g.fy + .2, 2.15), (4.3, .4, 1.4), "gold", .1)

# ---------------------------------------------------------------- bauen
DATEN = {}
def baue(n):
    g = G(n); globals()[f"stufe{n}"](g); col = bpy.data.collections.new(f"Stufe{n:02d}"); bpy.context.scene.collection.children.link(col); obs = []
    for t in g.teile:
        t.name = f"S{n:02d}_{t.name}"; o = t.fertig(col, MATG if t.glow else MAT); obs.append(o)
    g.d["teile"] = {o.name[4:]: dict(piv=[round(v, 4) for v in o.location], mitte=[round(o.location[i] + (min(v.co[i] for v in o.data.vertices) + max(v.co[i] for v in o.data.vertices)) / 2, 4) for i in range(3)],
        gr=[round(max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices), 4) for i in range(3)], tri=len(o.data.polygons)) for o in obs}
    g.d["glow"] = {f: GLOW[f] for f in g.gl}; DATEN[n] = g.d; print("STUFE", n, "Dreiecke", sum(len(o.data.polygons) for o in obs), "Teile", len(obs), "Breite", round(g.d["teile"]["Koerper"]["gr"][0], 1)); return g, col

def vorschau(g, col):
    """Glas, Blase und Anzeige-Felder nur fuer die Bilder (in Roblox eigene glatte Teile)."""
    x, y, z, r, L = g.d["glas"]; gz0, gz1 = g.d["gz"]
    def m(name, c, al=1, em=0):
        q = bpy.data.materials.new(name); q.use_nodes = True; b = next(n for n in q.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = tuple(((v + .055) / 1.055) ** 2.4 for v in gk._hex(c)) + (1,); b.inputs["Base Color"].default_value = c; b.inputs["Alpha"].default_value = al
        b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = em; b.inputs["Roughness"].default_value = .1 if al < 1 else .5; return q
    def add(o, mt): o.data.materials.append(mt); [c.objects.unlink(o) for c in o.users_collection]; col.objects.link(o); o["nurbild"] = 1
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=L, location=(x, y, z)); add(bpy.context.object, m("Glas", "BFE3FF", .22)); bpy.ops.object.shade_smooth()
    hub = L * .1; w = next(o for o in col.objects if o.name.endswith("_Gewichte")); w.location.z += hub; rb = r * .7
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=rb, location=(x, y, gz0 + g.d["gewichtOben"] + hub + rb * .9)); add(bpy.context.object, m("Blase", "C9A8FF", .75, .25)); bpy.ops.object.shade_smooth()
    if "anzeige" in g.d:
        for p, c in zip(g.d["anzeige"], SEG): bpy.ops.mesh.primitive_cube_add(size=1, location=p); o = bpy.context.object; o.scale = g.d["feld"]; add(o, m("Seg", c, 1, .5))
    if "uhr" in g.d: next(o for o in col.objects if o.name.endswith("_Zeiger")).rotation_euler.y = math.radians(45)
    return lambda: setattr(w.location, "z", w.location.z - hub)

def szene():
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.8, .83, .9, 1); bg.inputs[1].default_value = .75
    for e, st in (((50, 0, 25), 2.2), ((60, 0, 200), 1.2)): l = bpy.data.lights.new("s", "SUN"); l.energy = st; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(v) for v in e]; s.collection.objects.link(o)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o; s.render.resolution_x = s.render.resolution_y = 640; s.eevee.taa_render_samples = 16; return s, o

if "bilder" in args: S, CAM = szene()
cols = []
for n in STUFEN:
    g, col = baue(n); cols.append(col)
    if "bilder" not in args: continue
    zurueck = vorschau(g, col)
    for c in cols: c.hide_render = c is not col
    for name, az, el, orth in (("front", 0, 0, 1), ("side", 90, 0, 1), ("back", 180, 0, 1), ("top", 0, 90, 1), ("hero", 24, 14, 0)):
        d = 60 if orth else 40; a, e = math.radians(az), math.radians(el); z = g.d["H"] / 2 + .4 if el < 80 else 0; CAM.data.type = "ORTHO" if orth else "PERSP"; CAM.data.ortho_scale = 19; CAM.data.lens = 72
        p = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; CAM.location = p + V((0, -1.5 if el < 80 else -1, z)); CAM.rotation_euler = (-p).to_track_quat("-Z", "Y").to_euler() if el < 80 else (0, 0, 0)
        S.render.filepath = f"{HIER}/Renders/stufe{n:02d}_{name}.png"; bpy.ops.render.render(write_still=True)
    for o in [o for o in col.objects if o.get("nurbild")]: bpy.data.objects.remove(o, do_unlink=True)
    next(o for o in col.objects if o.name.endswith("_Gewichte")).location.z = g.d["teile"]["Gewichte"]["piv"][2]
    for o in col.objects: o.rotation_euler = (0, 0, 0)
if "export" in args:
    bpy.ops.object.select_all(action="DESELECT")
    for c in cols:
        c.hide_render = False
        for o in c.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=HIER + "/roblox/trainingsgeraet.fbx", use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE", bake_anim=False, path_mode="STRIP")
    json.dump(DATEN, open(HIER + "/roblox/geraet_daten.json", "w"), indent=0); bpy.ops.wm.save_as_mainfile(filepath=HIER + "/trainingsgeraet.blend", compress=True)
if args[0] == "alle" and "export" in args:   # Datentabelle fuer Roblox (TrainingsDaten.lua)
    R = lambda p: "Vector3.new(%g, %g, %g)" % (round(-p[0], 3) + 0, round(p[2], 3), round(p[1] - YP, 3))   # Ursprung = Plattenmitte, -Z = vorne
    G3 = lambda q: "Vector3.new(%g, %g, %g)" % (round(q[0], 3), round(q[2], 3), round(q[1], 3)); z = []
    for n, d in DATEN.items():
        YP = d["platte"][1]; Z = ["\t[%d] = { hoehe = %g, tiefe = %g, plattenGr = Vector2.new(%g, %g), horn = %s," % (n, d["H"], round(-2 * (YP + PADT / 2 - .15), 2), *d["platteG"], R(d["horn"]))]
        Z.append("\t\tglas = { pos = %s, r = %g, l = %g }, gewichtOben = %g," % (R(d["glas"][:3]), d["glas"][3], round(d["glas"][4], 3), round(d["gewichtOben"], 3)))
        if "anzeige" in d: Z.append("\t\tfelder = { %s }, feldGr = %s," % (", ".join(map(R, d["anzeige"])), G3((d["feld"][0], d["feld"][1], d["feld"][2]))))
        if "kamine" in d: Z.append("\t\tkamine = { %s }," % ", ".join(map(R, d["kamine"])))
        if "RingA" in d: Z.append("\t\tringe = { RingA = { %g, %g }, RingB = { %g, %g } }," % (*d["RingA"], *d["RingB"]))
        if d["glow"]: Z.append("\t\tglow = { %s }," % ", ".join('%s = Color3.fromHex("%s")' % i for i in d["glow"].items()))
        Z.append("\t\tteile = {\n" + "\n".join('\t\t\t%s = { pos = %s, gr = %s, piv = %s },' % (k, R(v["mitte"]), G3(v["gr"]), R(v["piv"])) for k, v in d["teile"].items()) + "\n\t\t} },"); z += Z
    open(HIER + "/../../../BubbleSafari/Scripts/ReplicatedStorage/TrainingsDaten.lua", "w", encoding="utf8", newline="\n").write("-- Bubble Safari: Masse der 10 Trainingsgeraete (ModuleScript). ERZEUGT von Blender/BubbleSafari/Trainingsgeraet/trainingsgeraet_build.py - nicht von Hand aendern.\n-- Ursprung = Mitte der Trittplatte am Boden, -Z = vorne (zum Weg). glas/gewichtOben: Weg der Gewichte; piv = Drehpunkt.\nreturn {\n" + "\n".join(z) + "\n}\n")
print("FERTIG")
