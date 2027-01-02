# Modelle der DIVINE BREATH "Baum aus Licht" nach Konzepte/blasen-divine-baum: Stamm (stapelbar, 1 Umdrehung), Spitze, Fuss, Krone + Laub, Ast der Figur + Laub, Zweig, Bluete, Knospe, Blatt.
# Aufruf: blender -b --python szene_lichtbaum.py -- <ausgabe-ordner UI/lichtbaum>      Farben kommen je Flaeche aus dem Atlas (UI/lichtbaum_bauen.py)
import bpy, sys, math, json, numpy as np
O = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); G = np.random.default_rng(5); P2 = 2 * math.pi; V = lambda *a: np.array(a, float)
n1 = lambda v: v / max(1e-9, np.linalg.norm(v)); LICHT = n1(V(.55, -.6, .6)); DATEN = {}
class Netz:
    def __init__(s): s.v, s.f, s.u = [], [], []
    def dreieck(s, p, uv): i = len(s.v); s.v += list(p); s.f.append((i, i + 1, i + 2)); s.u += list(uv)
    def holz(s, p, warm=0., hell=0.):
        for q in ((p,) if len(p) == 3 else ((p[0], p[1], p[2]), (p[0], p[2], p[3]))):
            n = np.cross(q[1] - q[0], q[2] - q[0]); 
            if np.linalg.norm(n) < 1e-9: continue
            n = n1(n); u = .5 + .4 * n @ LICHT + hell + G.uniform(-.035, .035); w = warm + .42 * max(0, -n[2]) + .12 * max(0, n[0]) + G.uniform(0, .1); c = ((4 + 248 * np.clip(u, .02, .98)) / 1024, 1 - (516 + 248 * np.clip(w, .02, .98)) / 1024); s.dreieck(q, [c] * 3)
    def gold(s, p, a, b, c, d): # u a..b, Hoehe c..d in der Goldader
        e = lambda x, y: ((260 + 248 * x) / 1024, 1 - (1020 - 504 * y) / 1024); uv = (e(a, c), e(b, c), e(b, d), e(a, d)); s.dreieck(p[:3], uv[:3]); s.dreieck((p[0], p[2], p[3]), (uv[0], uv[2], uv[3]))
    def rohr(s, pts, rad, seiten=6, warm=0., phase=0., platt=None, oben=None, zu=(True, True)): # kantiger Ast
        pts = [np.asarray(p, float) for p in pts]; R = []; a = None
        for i, p in enumerate(pts):
            t = n1(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); ref = a if a is not None else (V(0, 0, 1) if abs(t[2]) < .9 else V(1, 0, 0)); a = n1(ref - t * (ref @ t)); b = np.cross(t, a); k = []
            for j in range(seiten): w = phase + j / seiten * P2; r = rad[i] * (1 if i in (0, len(pts) - 1) or seiten < 5 else G.uniform(.93, 1.07)); k.append(p + a * math.cos(w) * r * (platt or 1) + b * math.sin(w) * r)
            R.append(k)
        for i in range(len(R) - 1):
            for j in range(seiten): q = (j + 1) % seiten; s.holz((R[i][j], R[i][q], R[i + 1][q], R[i + 1][j]), warm)
        for e, k, um in ((zu[0], R[0], 1), (zu[1], R[-1], 0)):
            if e and rad[0 if um else -1] > .001:
                for j in range(1, seiten - 1): s.holz((k[0], k[j + 1], k[j]) if um else (k[0], k[j], k[j + 1]), warm, .1)
    def bild(s, ort, x, y, z, gr, form, feld, fern=False): # Bluete oder Blatt: form = Dreiecke in Bildpunkten -1..1 mit Tiefe; feld = Ausschnitt im Atlas
        x0, y0, b, h = feld
        for d in form:
            p = [ort + (x * q[0] + y * q[1] + z * q[2]) * gr for q in d]; uv = [((x0 + (q[3] * .5 + .5) * b) / 1024, 1 - (y0 + (.5 - q[4] * .5) * h) / 1024) for q in d]
            s.dreieck(p, uv); z2 = -.012 * z * gr; s.dreieck([p[0] + z2, p[2] + z2, p[1] + z2], [uv[0], uv[2], uv[1]])
    def fertig(s, name):
        m = bpy.data.meshes.new(name); v = np.array(s.v); m.from_pydata([tuple(map(float, p)) for p in v], [], s.f); l = m.uv_layers.new(); l.data.foreach_set("uv", np.array(s.u, np.float32).ravel())
        o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); a, b = v.min(0), v.max(0); c = (a + b) / 2; DATEN[name] = dict(mitte=[round(float(q), 4) for q in (c[0], c[2], -c[1])], kasten=[round(float(q), 4) for q in (b - a)[[0, 2, 1]]]); print(name, len(s.f), np.round(b - a, 2)); return o
# ---- Formen ----
def blumenform(einfach=False):
    F = []
    for k in range(6):
        w = k / 6 * P2 + P2 / 4; c, s = math.cos(w), math.sin(w)
        def p(r, b, z): X, Y = r * c - b * s, r * s + b * c; return (X, Y, z, X * .985, Y * .985)
        if einfach: F += [(p(.1, 0, 0), p(.56, -.24, .06), p(1, 0, .2)), (p(.1, 0, 0), p(1, 0, .2), p(.56, .24, .06))]; continue
        rand = [(.14, .05, .02), (.36, .17, .07), (.56, .25, .12), (.78, .17, .17)]; mitte = [(.14, .0), (.45, .0), (.72, .08), (1, .24)]
        for q in (1, -1):
            A = [p(r, q * b, z) for r, b, z in rand]; M = [p(r, 0, z) for r, z in mitte]; T = [(M[0], A[0], A[1]), (M[0], A[1], M[1]), (M[1], A[1], A[2]), (M[1], A[2], M[2]), (M[2], A[2], A[3]), (M[2], A[3], M[3])]
            F += [t if q < 0 else (t[0], t[2], t[1]) for t in T]
    if not einfach:
        K = lambda a, h: (.19 * math.cos(h) * math.cos(a), .19 * math.cos(h) * math.sin(a), .03 + .17 * math.sin(h), .17 * math.cos(h) * math.cos(a), .17 * math.cos(h) * math.sin(a))
        for i in range(10):
            a, b = i / 10 * P2, (i + 1) / 10 * P2
            for h0, h1 in ((-.2, .5), (.5, 1.05)): F += [(K(a, h0), K(b, h0), K(b, h1)), (K(a, h0), K(b, h1), K(a, h1))]
            F.append((K(a, 1.05), K(b, 1.05), K(a, P2 / 4)))
    return F
def blattform(grob=False):
    L = [(-.98, .07), (-.62, .1), (-.3, .36), (.05, .46), (.42, .33), (1, 0)] if not grob else [(-.98, .05), (0, .46), (1, 0)]; F = []
    for q in (1, -1):
        for (y0, b0), (y1, b1) in zip(L, L[1:]):
            e = lambda y, b: (q * b, y, .16 * b + .1 * y * y * -1, q * b * 2 * .985, y * .985); m0, m1, r0, r1 = e(y0, 0), e(y1, 0), e(y0, b0), e(y1, b1)
            for t in ((m0, r0, r1), (m0, r1, m1)) if b1 > 0 else ((m0, r0, m1),): F.append(t if q > 0 else (t[0], t[2], t[1]))
    return F
BLU, BLUF, BLA, BLAF = blumenform(), blumenform(True), blattform(), blattform(True); FB, FL = (0, 0, 512, 512), (512, 0, 256, 512)
def rahmen(z, y=None): z = n1(z); y = G.normal(size=3) if y is None else np.asarray(y, float); y = n1(y - z * (y @ z)); return np.cross(y, z), y, z
# ---- Stamm: 5 gedrehte Straenge um einen Kern aus Gold ----
PITCH = 5.5
def strang(N, k, z0, z1, n, rf=lambda z: .66, br=lambda z: .2, di=lambda z: .3, zu=(False, False), kippen=lambda z: 0.):
    R = []
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n; w = k / 5 * P2 + z / PITCH * P2 + kippen(z); r = rf(z); er, et = V(math.cos(w), math.sin(w), 0), V(-math.sin(w), math.cos(w), 0); t = n1(et * r * P2 / PITCH + V(0, 0, 1)); q = np.cross(er, t); q = -q if q @ et < 0 else q; c = er * r + V(0, 0, z); a, b = di(z), br(z)
        R.append([c + er * a * x + q * b * y for x, y in ((1, -.5), (.9, .55), (.2, 1), (-.8, .7), (-.8, -.7), (.3, -1))]); WARM = (0, .05, .4, 1, 1, .35)
    for i in range(n):
        for j in range(6): q = (j + 1) % 6; N.holz((R[i][j], R[i][q], R[i + 1][q], R[i + 1][j]), max(WARM[j], WARM[q]) * .8)
    return R
def kern(N, z0, z1, n, r0, r1=None):
    r1 = r0 if r1 is None else r1; m = 10
    for i in range(n):
        za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        for j in range(m): a, b = j / m * P2, (j + 1) / m * P2; d = .5; N.gold((V(ra * math.cos(a + d * za), ra * math.sin(a + d * za), za), V(ra * math.cos(b + d * za), ra * math.sin(b + d * za), za), V(rb * math.cos(b + d * zb), rb * math.sin(b + d * zb), zb), V(rb * math.cos(a + d * zb), rb * math.sin(a + d * zb), zb)), j % 5 / 5, (j % 5 + 1) / 5, i % 4 / 4, (i % 4 + 1) / 4)
N = Netz()
for k in range(5): strang(N, k, 0, PITCH, 14)
kern(N, 0, PITCH, 8, .71); N.fertig("Stamm")
N = Netz()
for k in range(5):
    e = (5.6, 4.1, 4.9, 3.7, 4.5)[k]; s_ = lambda z, e=e: max(0., 1 - (z / e) ** 2.2)
    R = strang(N, k, 0, e, 13, lambda z: .66 + .12 * math.sin(min(1, z / e) * 2.4) - .16 * (z / e) ** 3, lambda z: .2 * s_(z) + .004, lambda z: .3 * s_(z) + .004)
kern(N, 0, 3.3, 6, .7, .05); N.fertig("Spitze")
# Fuss: Straenge laufen in Wurzeln aus, die sich verzweigen
N = Netz(); kern(N, 1.2, 2.75, 3, 1.0, .66); kern(N, 0, 1.2, 2, 2.1, 1.0)
for k in range(5):
    strang(N, k, 1.1, 2.75, 4, lambda z: .66 + .34 * ((2.75 - z) / 1.65) ** 2, lambda z: .2 + .3 * (2.75 - z) / 1.65, lambda z: .3 + .14 * (2.75 - z) / 1.65)
    w = k / 5 * P2 + 1.1 / PITCH * P2; p0 = V(math.cos(w), math.sin(w), 1.15)
    for j, (dw, l, r) in enumerate(((-.25, 4.4, .52), (.28, 5.2, .44), (-.68, 3.4, .32))):
        a = w - .25 + dw; P = [p0 + V(0, 0, .12)]; 
        for i, (q, h) in enumerate(((1.75, .62), (2.5, .26), (3.3, .16), (4.3, .02), (5.2, -.16))):
            if q > l: break
            a += G.uniform(-.2, .2); P.append(V(q * math.cos(a), q * math.sin(a), h))
        m = len(P); N.rohr(P, [r * (1 - .93 * i / (m - 1)) for i in range(m)], 6, .12, .5)
        for i in range(2, m - 1):
            for s_ in (-1, 1): d = n1(P[i] - P[i - 1]); d2 = V(d[0] - s_ * d[1] * .8, d[1] + s_ * d[0] * .8, 0); x = r * (1 - .8 * i / m); N.rohr([P[i], P[i] + d2 * .55 - V(0, 0, .08), P[i] + d2 * 1.1 + V(d[0], d[1], 0) * .2 - V(0, 0, .25)], [x * .7, x * .45, .01], 5, .1)
N.fertig("Fuss")
# ---- Krone (1 = Radius des Stamms; +X = Blick der Figur, -Y = Kamera) ----
N, L = Netz(), Netz(); kern(N, -4.2, .9, 6, .71, .5); STELLEN = []
for k in range(5): strang(N, k, -4.2, 1.0, 13, lambda z: .66 + .1 * max(0, z), lambda z: .2 + .16 * max(0, z), lambda z: .3)
def laub(p, d, n, gr): # Blaetter um einen Punkt
    for _ in range(n): y = n1(d * .7 + G.normal(size=3) * .75 + V(0, -.25, .1)); z = n1(V(0, -1, -.25) + G.normal(size=3) * .6); x, y, z = rahmen(z, y); g = gr * G.uniform(.7, 1.3); L.bild(p + y * g * .9, x, y, z, g, BLAF, FL)
def zweig(p, d, l, r, tiefe):
    n = 2 if tiefe else 3; P = [p]; 
    for i in range(n): d = n1(d + G.normal(size=3) * V(.3, .3, .15)); P.append(P[-1] + d * l / n)
    N.rohr(P, [r * (1 - .85 * i / n) for i in range(n + 1)], 4 if r > .1 else 3, .1, 0)
    for i in range(1, n + 1):
        if tiefe < 1 and l > .9:
            for s_ in (-1, 1): e = V(d[0] * .7 - s_ * d[1] * .75, d[1] * .7 + s_ * d[0] * .75, d[2] * .5 + G.uniform(-.2, .2)); zweig(P[i], n1(e), l * G.uniform(.4, .6), r * .5, tiefe + 1)
        laub(P[i], d, 1, .3); STELLEN.append((P[i], d, i == n))
LIMB = 15
for k in range(LIMB):
    w = k / LIMB * P2 + G.uniform(-.1, .1); hoch = (0, 1.5, .6)[k % 3]; lang = (11, 8, 9.6)[k % 3] * G.uniform(.94, 1.04); P = []; r0 = (.5, .36, .42)[k % 3]
    for q, h in ((.05, .2), (.14, 1.1), (.27, 1.75), (.42, 2.3), (.58, 2.75), (.75, 2.85), (.9, 2.6), (1, 2.3)): w += G.uniform(-.07, .07); P.append(V(math.cos(w) * lang * q, math.sin(w) * lang * q, h + hoch * math.sin(min(1, q * 1.4) * 1.57) + G.uniform(-.16, .16)))
    n = len(P); R = [r0 * (1 - .9 * (i / (n - 1)) ** .8) for i in range(n)]; N.rohr(P, R, 6, .12, .5)
    for i in range(2, n):
        d = n1(P[i] - P[i - 1])
        for s_ in (-1, 1) if i % 2 == 0 or k % 2 == 0 else ((-1) ** k,): e = V(d[0] * .75 - s_ * d[1] * .8, d[1] * .75 + s_ * d[0] * .8, G.uniform(-.12, .25)); zweig(P[i], n1(e), G.uniform(1.5, 2.5) * (1.1 - .05 * i), max(.045, R[i] * .5), 0 if i % 2 == 0 else 1)
S = np.array([s[0] for s in STELLEN]); G.shuffle(STELLEN); nah, fern = [], []
for p, d, ende in STELLEN:
    a = all(np.linalg.norm(p - q) > .95 for q in nah)
    if a and len(nah) < 96 and p[1] < 3.5 and np.hypot(p[0], p[1]) > 1.6: nah.append(p)
    elif len(fern) < 330 and all(np.linalg.norm(p - q) > .4 for q in nah + fern): fern.append(p)
for p in fern: x, y, z = rahmen(V(0, -1, -.15) + G.normal(size=3) * .35); L.bild(p + z * .12, x, y, z, G.uniform(.26, .44), BLUF, FB)
DATEN["bluten"] = [[round(float(q), 2) for q in (p[0], p[2] - .1, -p[1] + .15)] for p in nah]; N.fertig("Krone"); H = Netz(); n = len(L.f) // 2; H.v, H.f, H.u = L.v[n * 3:], [(a - n * 3, b - n * 3, c - n * 3) for a, b, c in L.f[n:]], L.u[n * 3:]; L.v, L.f, L.u = L.v[:n * 3], L.f[:n], L.u[:n * 3]; L.fertig("KroneLaub"); H.fertig("KroneLaub2")
# ---- Ast der Figur (in Studs): Oberseite liegt am Ort der Figur auf 0, +X = Spitze ----
N, L = Netz(), Netz(); P = [V(-27, 0, -9), V(-21, .6, -6.6), V(-15, -.5, -4.4), V(-9, .4, -2.9), V(-4, -.1, -1.95), V(0, 0, -1.62), V(4, .1, -1.15), V(8, 0, -.7), V(13.5, .1, .15)]; R = [4.6, 4, 3.4, 2.7, 2.1, 1.8, 1.32, .8, .02]; N.rohr(P, R, 8, .06, P2 / 16, .97)
def spross(p, d, l, r, bl): # Seitenzweig mit grossen Blaettern und Bluete
    Q = [p]; 
    for i in range(3): d = n1(d + G.normal(size=3) * .22); Q.append(Q[-1] + d * l / 3)
    N.rohr(Q, [r, r * .7, r * .45, .04], 5, .1)
    for i in (1, 2, 3):
        for s_ in (-1, 1): y = n1(d + n1(np.cross(d, V(0, 1, .2))) * s_ * .8 + G.normal(size=3) * .2); x, y, z = rahmen(V(.1, -1, .25) + G.normal(size=3) * .3, y); g = bl * G.uniform(.75, 1.1) * (1.15 if i == 3 else .85); L.bild(Q[i] + y * g * .95, x, y, z, g, BLA, FL)
    return Q[-1]
B = []
for p, d, l, r, bl in ((V(-17, -3, -5), V(.5, -.7, -.3), 7, .8, 1.7), (V(-10.5, -2.2, -2.6), V(.3, -.75, .45), 4.4, .5, 1.3), (V(-5, -1.6, -2.8), V(.75, -.5, -.5), 6.5, .55, 1.6), (V(1, -.9, -2.2), V(.8, -.3, -.55), 4.6, .36, 1.15), (V(-13, 2.6, -2.4), V(.4, .8, .4), 6, .7, 1.6), (V(-3.5, 1.8, -2), V(.7, .7, -.1), 5, .45, 1.3), (V(-21, -3.4, -5), V(.2, -.6, .7), 6, .7, 1.7)): B.append((spross(p, d, l, r, bl), d))
for (p, d), g in zip(B, (2.5, 1.7, 1.9, 1.15, 2, 1.5, 2.2)): x, y, z = rahmen(V(.12, -1, .2)); L.bild(p + V(0, -.5, 0), x, y, z, g, BLU, FB)
N.fertig("Ast"); L.fertig("AstLaub")
# ---- Zweig am Stamm: waechst nach +X ----
N = Netz(); L = N; P = [V(0, 0, 0), V(3.5, .3, .5), V(7, -.5, .6), V(10.5, .4, 1.8), V(14, 0, 2.3)]; N.rohr(P, [1.1, .85, .62, .4, .05], 6, .1)
for p, d, l in ((P[1], V(.5, -.8, .3), 4.5), (P[2], V(.5, .8, .3), 4.5), (P[3], V(.6, -.7, .4), 3.6), (P[3], V(.6, .6, .5), 3.2)): q = spross(p, d, l, .32, 1.9)
for i in (1, 2, 3, 4): x, y, z = rahmen(V(-.1, .1, 1) + G.normal(size=3) * .25, V(.6, (-1) ** i, .2)); N.bild(P[i] + y * 2.2, x, y, z, 2.3, BLA, FL)
x, y, z = rahmen(V(-.1, 0, 1)); N.bild(P[2] + V(0, 0, 1), x, y, z, 1.7, BLU, FB); N.fertig("Zweig")
# ---- Einzelteile: Bluete und Blatt schauen nach +Z ----
E = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)]
N = Netz(); N.bild(V(0, 0, 0), *E, 1, BLU, FB); N.fertig("Bluete"); N = Netz(); N.bild(V(0, 0, 0), *E, 1, BLA, FL); N.fertig("Blatt")
N = Netz(); ring = ((-.1, .1), (.25, .34), (.65, .4), (1.05, .25), (1.45, .0)); FK = (768, 0, 256, 400)
for (z0, r0), (z1, r1) in zip(ring, ring[1:]):
    for j in range(7):
        a, b = j / 7 * P2, (j + 1) / 7 * P2; e = lambda r, w, z: (V(r * math.cos(w), r * math.sin(w), z), ((768 + 256 * (.52 + .36 * r * math.cos(w) * 1.6)) / 1024, 1 - 400 * (.66 - .36 * z / 1.45) / 1024)); q = [e(r0, a, z0), e(r0, b, z0), e(r1, b, z1), e(r1, a, z1)]
        N.dreieck([q[0][0], q[1][0], q[2][0]], [q[0][1], q[1][1], q[2][1]]); 
        if r1 > 0: N.dreieck([q[0][0], q[2][0], q[3][0]], [q[0][1], q[2][1], q[3][1]])
N.fertig("Knospe"); json.dump(DATEN, open(O + "/modelle.json", "w"))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=O + "/lichtbaum.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", bake_anim=False)
# ---- Vorschau (Rueckseiten unsichtbar wie in Roblox) ----
m = bpy.data.materials.new("a"); m.use_nodes = True; m.use_backface_culling = True; n = m.node_tree; n.nodes.clear(); t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(O + "/atlas.png"); e = n.nodes.new("ShaderNodeEmission"); tr = n.nodes.new("ShaderNodeBsdfTransparent"); ge = n.nodes.new("ShaderNodeNewGeometry"); mi = n.nodes.new("ShaderNodeMixShader"); a = n.nodes.new("ShaderNodeOutputMaterial")
n.links.new(t.outputs[0], e.inputs[0]); n.links.new(ge.outputs["Backfacing"], mi.inputs[0]); n.links.new(e.outputs[0], mi.inputs[1]); n.links.new(tr.outputs[0], mi.inputs[2]); n.links.new(mi.outputs[0], a.inputs[0])
D = bpy.data.objects
for o in D: o.data.materials.append(m)
s = bpy.context.scene; c = D.new("c", bpy.data.cameras.new("c")); bpy.context.collection.objects.link(c); s.camera = c; c.data.clip_end = 2000; s.view_settings.view_transform = "Standard"; s.render.resolution_x, s.render.resolution_y = 960, 540; s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes["Background"].inputs[0].default_value = (.02, .04, .12, 1)
from mathutils import Vector
def blick(name, von, nach, teile, oeff=.9):
    for o in D:
        if o.type == "MESH": o.hide_render = o.name not in teile
    c.location = von; c.rotation_euler = (Vector(nach) - Vector(von)).to_track_quat("-Z", "Y").to_euler(); c.data.angle = oeff; s.render.filepath = f"{O}/_{name}.png"; bpy.ops.render.render(write_still=True)
blick("fuss", (4, -13, 5), (0, 0, 2.5), ("Fuss", "Stamm2", "Spitze2")) if False else None
D["Stamm"].location.z = 2.75; D["Spitze"].location.z = 8.25; blick("stamm", (6, -22, 7), (0, 0, 6), ("Fuss", "Stamm", "Spitze"))
blick("krone", (0, -24, 1), (0, 0, 2), ("Krone", "KroneLaub", "KroneLaub2"))
for k in ("Krone", "KroneLaub", "KroneLaub2"): D[k].scale = [6] * 3; D[k].location = (-27, 0, 3)
blick("szene", (0, -38, 2), (2, 0, 6), ("Krone", "KroneLaub", "KroneLaub2", "Ast", "AstLaub"), 1.4)
D["Zweig"].location = (0, 0, 0); D["Bluete"].location = (-4, -4, 0); D["Blatt"].location = (-1, -5, 0); D["Knospe"].location = (2, -5, 0); blick("teile", (3, -12, 20), (4, -1, 0), ("Zweig", "Bluete", "Blatt", "Knospe"))
