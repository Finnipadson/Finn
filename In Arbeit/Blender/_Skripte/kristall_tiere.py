# Bubble Safari: Kristallhoehlen-Tiere im "gefaehrlichen" Kristall-Ruestungs-Stil
# Vorlagen: BubbleSafari/Konzepte/tiere-v3-kristall.webp (alle 7), turnaround-kristalldrache.webp (Drache, 4 Ansichten).
# Facettierte Segmente (6-eckig, flach schattiert), dunkle Ruestung, leuchtende Kristalle in Cyan und Magenta.
# Je Tier: <Id>_Koerper (Palette), <Id>_GlowCyan, <Id>_GlowMagenta (in Roblox Neon).
# Front -Y, oben +Z, Boden z=0. Headless: blender -b --python kristall_tiere.py -- <ausgabeordner> [tier]
import os, math, sys
NAME = "kristall_tiere"
PAL = {
    "dunkel0": "#2b1f4e", "dunkel1": "#36275f", "dunkel2": "#221840", "platte": "#47337f", "kante": "#5d43a6",
    "haut0": "#4a22b8", "haut1": "#7a2ed8", "haut2": "#d23ee2", "knochen": "#2b1f4e",
    "zahn": "#f2eeff", "maul": "#c2307e", "glow": "#40e0ff",
}
def farbe(lab, k, n): return lab
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
from mathutils import Vector as Vec

ARGS2 = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NUR = ARGS2[1] if len(ARGS2) > 1 else None

class Bau:
    """Sammelt Flaechen je Ziel-Mesh: 'k' = Koerper (Palette), 'c' = Glow cyan, 'm' = Glow magenta."""
    def __init__(self): self.flaechen = {"k": [], "c": [], "m": []}; self.kr = 1.0; self.kl = 1.0
    def flaeche(self, ziel, punkte, farbe="dunkel0", innen=None):
        P = [Vec(p) for p in punkte]
        if innen is not None and len(P) >= 3:  # Normale vom Innenpunkt weg
            n = (P[1] - P[0]).cross(P[2] - P[0])
            mitte = sum(P, Vec((0, 0, 0))) / len(P)
            if n.dot(mitte - Vec(innen)) < 0: P = list(reversed(P))
        self.flaechen[ziel].append((P, farbe))

    def rahmen(self, a, b, oben=None):
        f = (b - a).normalized()
        up0 = Vec(oben) if oben else Vec((0, 0, 1))
        if abs(f.dot(up0)) > 0.95: up0 = Vec((0, -1, 0))
        r = f.cross(up0).normalized(); u = r.cross(f).normalized()
        return f, r, u

    def seg(self, a, b, rw0, rh0, rw1, rh1, farbe="dunkel0", n=6, ziel="k", oben=None, deckel=True, dreh=0.0):
        """Facettiertes Prisma (n Ecken, elliptischer Querschnitt) von a nach b."""
        a, b = Vec(a), Vec(b)
        f, r, u = self.rahmen(a, b, oben)
        def ring(c, rw, rh):
            return [c + r * (math.cos(k / n * 2 * math.pi + dreh) * rw) + u * (math.sin(k / n * 2 * math.pi + dreh) * rh) for k in range(n)]
        A, B = ring(a, rw0, rh0), ring(b, rw1, rh1)
        m = (a + b) / 2
        for k in range(n):
            k2 = (k + 1) % n
            self.flaeche(ziel, [A[k], A[k2], B[k2], B[k]], farbe, innen=m)
        if deckel:
            self.flaeche(ziel, A, farbe, innen=m); self.flaeche(ziel, B, farbe, innen=m)
        return a, b

    def kette(self, punkte, radien, farbe="dunkel0", hoehe=1.0, n=6):
        for i in range(len(punkte) - 1):
            self.seg(punkte[i], punkte[i + 1], radien[i], radien[i] * hoehe, radien[i + 1], radien[i + 1] * hoehe, farbe, n)

    def kegel(self, c, achse, r0, laenge, seiten, farbe, ziel="k"):
        achse = Vec(achse).normalized(); c = Vec(c)
        hilf = Vec((1, 0, 0)) if abs(achse.x) < 0.9 else Vec((0, 1, 0))
        x = achse.cross(hilf).normalized(); y = achse.cross(x)
        top = c + achse * laenge; mitte = c + achse * (laenge / 3)
        A = [c + (x * math.cos(k / seiten * 2 * math.pi) + y * math.sin(k / seiten * 2 * math.pi)) * r0 for k in range(seiten)]
        for k in range(seiten): self.flaeche(ziel, [A[k], A[(k + 1) % seiten], top], farbe, innen=mitte)
        self.flaeche(ziel, A, farbe, innen=mitte)

    def kristall(self, basis, richtung, laenge, r, ziel="c"):
        """Kristall: 6-eckiger Schaft + lange Spitze (leuchtend)."""
        richtung = Vec(richtung).normalized(); basis = Vec(basis)
        r *= self.kr; laenge *= self.kl
        top = basis + richtung * laenge * 0.55
        self.seg(basis, top, r, r, r * 0.9, r * 0.9, "glow", 6, ziel)
        self.kegel(top, richtung, r * 0.9, laenge * 0.45, 6, "glow", ziel)

    # ---------- Details: Glied mit Panzerringen, Schuppen, Kristallen, Leuchtrissen ----------
    def flaechenpunkt(self, a, b, rw0, rh0, rw1, rh1, t, w, aussen=1.0):
        a, b = Vec(a), Vec(b)
        f, r, u = self.rahmen(a, b)
        c = a + (b - a) * t
        rw, rh = rw0 + (rw1 - rw0) * t, rh0 + (rh1 - rh0) * t
        p = c + r * (math.cos(w) * rw * aussen) + u * (math.sin(w) * rh * aussen)
        n = (r * (math.cos(w) / max(rw, 1e-3)) + u * (math.sin(w) / max(rh, 1e-3))).normalized()
        return p, n, f

    def glied(self, a, b, rw0, rh0, rw1, rh1, farbe="dunkel1", ringe=0, schuppen=0, kristalle=0, risse=0, kgross=1.0,
              oben_nur=True, n=8, seed=1, kfarben=("c", "m")):
        import random
        rnd = random.Random(seed)
        a, b = Vec(a), Vec(b)
        self.seg(a, b, rw0, rh0, rw1, rh1, farbe, n, dreh=math.pi / n)
        f, r, u = self.rahmen(a, b)
        L = (b - a).length
        for i in range(1, ringe + 1):
            t = i / (ringe + 1)
            c = a + (b - a) * t
            rw, rh = rw0 + (rw1 - rw0) * t, rh0 + (rh1 - rh0) * t
            d = min(0.09, L * 0.04)
            self.seg(c - f * d, c + f * d, rw * 1.08, rh * 1.08, rw * 1.05, rh * 1.05, "kante" if i % 2 else "platte", n, dreh=math.pi / n)
        def winkel():
            return rnd.uniform(0.15 * math.pi, 0.85 * math.pi) if oben_nur else rnd.uniform(0, 2 * math.pi)
        for _ in range(schuppen):
            t = rnd.uniform(0.08, 0.92); w = winkel()
            p, nn, _f = self.flaechenpunkt(a, b, rw0, rh0, rw1, rh1, t, w, 1.0)
            gr = rnd.uniform(0.16, 0.26) * max(0.6, min(1.4, (rw0 + rw1) / 1.4))
            self.seg(p - _f * gr * 0.2 + nn * 0.02, p + _f * gr * 1.4 + nn * 0.05, gr, gr * 0.22, gr * 0.5, gr * 0.12, "platte", 4, oben=nn)
        for i in range(kristalle):
            t = rnd.uniform(0.1, 0.9); w = winkel()
            p, nn, _f = self.flaechenpunkt(a, b, rw0, rh0, rw1, rh1, t, w, 0.92)
            richtung = nn * 0.75 + Vec((0, 0, 0.45)) + _f * 0.25
            lg = rnd.uniform(0.35, 0.75) * kgross
            self.kristall(p, richtung, lg, lg * 0.13, kfarben[i % len(kfarben)])
        for _ in range(risse):
            t = rnd.uniform(0.1, 0.8); w = rnd.uniform(0, 2 * math.pi)
            alt = None
            for k in range(4):
                p, nn, _f = self.flaechenpunkt(a, b, rw0, rh0, rw1, rh1, min(0.95, t + k * 0.06), w + rnd.uniform(-0.25, 0.25), 1.015)
                if alt is not None: self.seg(alt, p, 0.03, 0.03, 0.03, 0.03, "glow", 4, ziel="m")
                alt = p

    def platte(self, punkte, dicke, farbe, ziel="k"):
        P = [Vec(p) for p in punkte]
        n = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
        V0 = [p + n * dicke / 2 for p in P]; V1 = [p - n * dicke / 2 for p in P]
        m = sum(P, Vec((0, 0, 0))) / len(P)
        self.flaeche(ziel, V0, farbe, innen=m); self.flaeche(ziel, V1, farbe, innen=m)
        for i in range(len(P)):
            j = (i + 1) % len(P)
            self.flaeche(ziel, [V1[i], V1[j], V0[j], V0[i]], farbe, innen=m)

    def mesh(self, name, ziel, mat):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        for punkte, fb in self.flaechen[ziel]:
            vs = [bm.verts.new(p) for p in punkte]
            try: f = bm.faces.new(vs)
            except ValueError: continue
            fi = IDX[fb]; u, v = ((fi % N_PIX) + 0.5) / N_PIX, ((fi // N_PIX) + 0.5) / N_PIX
            for lp in f.loops: lp[uvl].uv = (u, v)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        me = D.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        me.materials.append(mat)
        ob = D.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        print(f"MESH {name} dreiecke={len(me.polygons)}")
        return ob

def gl(i): return "c" if i % 2 == 0 else "m"

# ---------------- Kristalldrache (turnaround-kristalldrache.webp) ----------------
def drache(b):
    D0, D1, D2 = "dunkel0", "dunkel1", "dunkel2"
    b.kr, b.kl = 1.4, 1.25   # Vorlage: viele grosse Kristalle
    # ---- Rumpf: breite Brust, gepanzert, Schuppen, viele Kristalle, Leuchtrisse ----
    b.glied((0, 2.4, 3.5), (0, -1.3, 4.05), 1.35, 1.1, 1.85, 1.5, D1, ringe=4, schuppen=40, kristalle=10, risse=7, seed=11)
    b.glied((0, -1.3, 4.05), (0, -2.1, 3.6), 1.85, 1.5, 1.3, 1.15, D1, ringe=1, schuppen=6, risse=2, seed=12)
    b.seg((0, 2.0, 2.7), (0, -1.3, 2.8), 0.8, 0.38, 1.0, 0.42, D2, 8, dreh=math.pi / 8)
    for k in range(6):                                                    # Brustpanzer (Chevrons)
        zc = 4.7 - k * 0.45
        for sx in (-1, 1):
            b.seg((0, -2.15 + k * 0.025, zc - 0.25), (sx * 1.05, -1.88 + k * 0.025, zc + 0.3), 0.22, 0.07, 0.17, 0.05, "platte" if k % 2 else "kante", 4)
    for k in range(5):                                                    # Bauchplatten
        b.seg((-0.75, -1.0 + k * 0.65, 2.42), (0.75, -1.0 + k * 0.65, 2.42), 0.26, 0.08, 0.26, 0.08, "platte", 4)
    # ---- Hals: S-Kurve, Panzerringe, Kristalle an der Seite ----
    hals = [(0, -1.8, 4.6), (0, -2.35, 5.5), (0, -2.45, 6.35), (0, -2.85, 7.05)]
    hr = [0.9, 0.76, 0.68, 0.62]
    for i in range(3):
        b.glied(hals[i], hals[i + 1], hr[i], hr[i] * 0.95, hr[i + 1], hr[i + 1] * 0.95, D0, ringe=2, schuppen=6, kristalle=3, risse=1, kgross=0.8, seed=20 + i)
    # ---- Kopf ----
    b.glied((0, -2.55, 7.35), (0, -3.75, 7.45), 0.85, 0.68, 0.7, 0.55, D0, ringe=1, schuppen=8, seed=30)
    b.glied((0, -3.7, 7.42), (0, -4.8, 7.15), 0.62, 0.43, 0.38, 0.28, D0, schuppen=5, seed=31)
    b.seg((0, -3.1, 6.86), (0, -4.55, 6.5), 0.54, 0.21, 0.32, 0.15, D2, 8, dreh=math.pi / 8)
    b.seg((0, -3.3, 7.02), (0, -4.45, 6.85), 0.42, 0.11, 0.26, 0.08, "maul", 6, ziel="m")
    for sx in (-1, 1):
        b.seg((sx * 0.45, -3.2, 7.85), (sx * 0.55, -3.85, 7.72), 0.2, 0.12, 0.15, 0.09, "kante", 4)
        b.seg((sx * 0.55, -3.4, 7.6), (sx * 0.47, -3.82, 7.55), 0.05, 0.11, 0.04, 0.08, "glow", 4, ziel="c")
        for i, y in enumerate((-3.6, -3.82, -4.04, -4.26, -4.48, -4.66)):
            b.kegel((sx * (0.34 - i * 0.035), y, 7.02), (0, 0, -1), 0.05, 0.24, 4, "zahn")
            b.kegel((sx * (0.28 - i * 0.035), y + 0.05, 6.72), (0, 0, 1), 0.045, 0.2, 4, "zahn")
        b.kristall((sx * 0.42, -2.9, 7.8), (sx * 0.45, 0.9, 0.55), 1.5, 0.13, "c")
        b.kristall((sx * 0.6, -2.7, 7.6), (sx * 0.8, 0.8, 0.3), 1.0, 0.1, "m")
        for k, z in enumerate((7.25, 7.0, 6.75)):
            b.kristall((sx * 0.62, -3.05 + k * 0.12, z), (sx * 1.0, 0.45, 0.1 - k * 0.15), 0.6 - k * 0.1, 0.07, "m" if k % 2 == 0 else "c")
        for k in range(3):
            b.kristall((sx * 0.2, -4.2 + k * 0.3, 7.35), (sx * 0.3, 0.4, 1), 0.3, 0.05, "c")
    for i in range(10):
        w = (i / 9 - 0.5) * 1.6
        b.kristall((math.sin(w) * 0.55, -2.7 + abs(math.sin(w)) * 0.2, 7.85), (math.sin(w) * 0.9, 0.55, 1), 1.2 - abs(w) * 0.35, 0.11, gl(i))
    # ---- Rueckenkamm + Seitenreihen ----
    kamm = [((0, -2.6, 6.85), 0.6), ((0, -2.3, 6.1), 0.8), ((0, -2.1, 5.3), 1.0), ((0, -1.5, 5.15), 1.5), ((0, -0.8, 5.1), 1.7),
            ((0, -0.05, 5.0), 1.55), ((0, 0.7, 4.85), 1.35), ((0, 1.45, 4.6), 1.15), ((0, 2.2, 4.3), 1.0),
            ((0, 3.2, 3.85), 0.9), ((0, 4.2, 3.35), 0.8), ((0, 5.2, 2.95), 0.7), ((0, 6.1, 2.75), 0.6), ((0, 6.9, 2.8), 0.5)]
    for i, (p, l) in enumerate(kamm):
        b.kristall(p, (0, 0.35, 1), l, 0.12 + l * 0.06, gl(i))
        if 2 < i < 10:
            for sx in (-1, 1): b.kristall((sx * 0.45, p[1] + 0.2, p[2] - 0.25), (sx * 0.5, 0.35, 1), l * 0.55, 0.08, gl(i + 1))
    for sx in (-1, 1):
        for i, y in enumerate((-1.4, -0.8, -0.2, 0.4)):
            b.kristall((sx * 1.15, y, 4.6), (sx * 0.8, 0.3, 1), 0.85, 0.1, gl(i + 1))
    # ---- Vorderbeine ----
    def vorne(sx):
        b.glied((sx * 1.3, -1.0, 4.1), (sx * 1.55, -1.25, 2.5), 1.0, 1.05, 0.78, 0.8, D1, ringe=1, schuppen=10, kristalle=4, risse=2, oben_nur=False, seed=40 + sx)
        b.glied((sx * 1.55, -1.25, 2.5), (sx * 1.6, -1.35, 0.75), 0.74, 0.76, 0.62, 0.64, D0, ringe=3, schuppen=6, kristalle=3, risse=1, oben_nur=False, kgross=0.8, seed=42 + sx)
        b.seg((sx * 1.6, -1.15, 0.45), (sx * 1.6, -2.2, 0.28), 0.8, 0.38, 0.74, 0.3, D2, 8, dreh=math.pi / 8)
        b.seg((sx * 1.95, -1.0, 4.35), (sx * 2.2, -1.2, 3.15), 0.6, 0.95, 0.48, 0.78, "platte", 6)
        for k in range(4): b.kristall((sx * 2.3, -1.3 + k * 0.25, 4.3 - k * 0.2), (sx * 1, 0.3, 0.7), 0.9 - k * 0.12, 0.11, gl(k))
        for k in (-1.5, -0.5, 0.5, 1.5):
            zx = sx * 1.6 + k * 0.27
            b.seg((zx, -1.95, 0.3), (zx, -2.35, 0.2), 0.12, 0.12, 0.1, 0.09, D2, 6)
            b.kristall((zx, -2.32, 0.18), (k * 0.1, -1, -0.35), 0.5, 0.07, "m" if abs(k) < 1 else "c")
    # ---- Hinterbeine ----
    def hinten(sx):
        b.glied((sx * 1.3, 2.1, 3.6), (sx * 1.6, 1.55, 2.0), 1.15, 1.2, 0.82, 0.85, D1, ringe=1, schuppen=12, kristalle=4, risse=2, oben_nur=False, seed=50 + sx)
        b.glied((sx * 1.6, 1.55, 2.0), (sx * 1.6, 2.25, 0.85), 0.68, 0.68, 0.55, 0.55, D0, ringe=2, schuppen=4, kristalle=2, oben_nur=False, kgross=0.8, seed=52 + sx)
        b.seg((sx * 1.6, 2.25, 0.85), (sx * 1.6, 1.85, 0.35), 0.55, 0.55, 0.6, 0.48, D0, 8, dreh=math.pi / 8)
        b.seg((sx * 1.6, 2.05, 0.3), (sx * 1.6, 1.05, 0.22), 0.74, 0.36, 0.7, 0.28, D2, 8, dreh=math.pi / 8)
        b.seg((sx * 2.2, 2.35, 3.65), (sx * 2.35, 1.9, 2.35), 0.5, 1.05, 0.42, 0.82, "platte", 6)
        for k in range(3): b.kristall((sx * 2.4, 2.5 - k * 0.35, 3.5 - k * 0.3), (sx * 1, 0.4, 0.6), 0.85 - k * 0.12, 0.1, gl(k + 1))
        for k in (-1.5, -0.5, 0.5, 1.5):
            zx = sx * 1.6 + k * 0.27
            b.seg((zx, 1.3, 0.22), (zx, 0.95, 0.16), 0.11, 0.11, 0.09, 0.08, D2, 6)
            b.kristall((zx, 0.95, 0.14), (k * 0.1, -1, -0.35), 0.45, 0.065, "m" if abs(k) < 1 else "c")
    for sx in (-1, 1):
        vorne(sx); hinten(sx)
    # ---- Schwanz ----
    pts = [(0, 2.2, 3.5), (0, 3.5, 3.0), (0, 4.7, 2.5), (0, 5.8, 2.2), (0, 6.8, 2.25), (0, 7.6, 2.55)]
    rs = [0.92, 0.76, 0.6, 0.46, 0.34, 0.25]
    for i in range(len(pts) - 1):
        b.glied(pts[i], pts[i + 1], rs[i], rs[i] * 0.9, rs[i + 1], rs[i + 1] * 0.9, D0, ringe=2, schuppen=5, risse=1 if i < 3 else 0, seed=60 + i)
        for sx in (-1, 1):
            m = Vec(pts[i]) * 0.5 + Vec(pts[i + 1]) * 0.5
            b.kristall(m + Vec((sx * rs[i] * 0.8, 0, 0)), (sx * 1, 0.6, 0.3), 0.6 - i * 0.07, 0.07, gl(i + (1 if sx > 0 else 0)))
    b.kristall((0, 7.5, 2.55), (0, 1, 0.35), 1.7, 0.3, "m")
    for sx in (-1, 1):
        b.kristall((sx * 0.15, 7.3, 2.5), (sx * 0.9, 0.7, 0.3), 0.9, 0.14, "c")
        b.kristall((sx * 0.1, 7.1, 2.65), (sx * 0.4, 0.7, 0.8), 0.7, 0.11, "m")
    # ---- Fluegel ----
    def fluegel(sx):
        S = Vec((sx * 1.2, -0.5, 4.8)); E = Vec((sx * 2.8, 0.1, 6.75)); W = Vec((sx * 3.7, 0.05, 8.65))
        F = [Vec((sx * 5.8, 0.2, 8.35)), Vec((sx * 6.3, 0.55, 6.2)), Vec((sx * 5.5, 0.85, 4.25)), Vec((sx * 4.0, 1.0, 3.55))]
        R = Vec((sx * 1.4, 1.3, 4.3))
        b.glied(S, E, 0.32, 0.32, 0.25, 0.25, "knochen", ringe=2, n=6, seed=70)
        b.glied(E, W, 0.25, 0.25, 0.18, 0.18, "knochen", ringe=2, n=6, seed=71)
        for fp in F: b.seg(W, fp, 0.15, 0.15, 0.07, 0.07, "knochen", 6)
        def zw(p, t): return W + (p - W) * t
        def bucht(p, q): return W + ((p + q) / 2 - W) * 0.8
        ecken = [F[0], bucht(F[0], F[1]), F[1], bucht(F[1], F[2]), F[2], bucht(F[2], F[3]), F[3]]
        def pl(pts, fb):
            b.platte(pts if sx > 0 else list(reversed(pts)), 0.06, fb)
        for i in range(len(ecken) - 1):
            p, q = ecken[i], ecken[i + 1]
            p1, q1, p2, q2 = zw(p, 0.45), zw(q, 0.45), zw(p, 0.75), zw(q, 0.75)
            pl([W, p1, q1], "haut0"); pl([p1, p2, q2, q1], "haut1"); pl([p2, p, q, q2], "haut2")
            b.seg(p, q, 0.035, 0.035, 0.035, 0.035, "glow", 4, ziel="m")
            mitte = (p + q) / 2
            b.seg(W, zw(mitte, 0.85), 0.05, 0.03, 0.03, 0.02, "knochen", 4)
        pl([S, E, W, F[3], R], "haut0")
        for k in range(8):
            p = S + (E - S) * ((k + 0.5) / 4) if k < 4 else E + (W - E) * ((k - 4 + 0.5) / 4)
            b.kristall(p + Vec((0, -0.05, 0.12)), (sx * 0.35, -0.15, 1), 0.65 - (k % 2) * 0.2, 0.08, gl(k))
        b.kristall(W, (sx * 0.2, -0.1, 1), 1.0, 0.13, "c")
        for i, fp in enumerate(F):
            b.kristall(fp, fp - W, 0.7, 0.09, gl(i))
            for t in (0.4, 0.7):
                p = W + (fp - W) * t
                b.kristall(p, (fp - W).normalized() * 0.5 + Vec((0, -0.3, 0.6)), 0.35, 0.05, gl(i + 1))
    for sx in (-1, 1): fluegel(sx)

TIERE = [("Kristalldrache", drache)]

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = []
    for name, fn in TIERE:
        if NUR and name != NUR: continue
        b = Bau(); fn(b)
        for ziel, suffix in (("k", "Koerper"), ("c", "GlowCyan"), ("m", "GlowMagenta")):
            if b.flaechen[ziel]: teile.append(b.mesh(f"{name}_{suffix}", ziel, mat))
    for o in teile:  # Vorschau: Glow leuchtet (in Roblox Neon)
        if "Glow" in o.name:
            m = D.materials.new(o.name); m.use_nodes = True
            bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            col = (*lin("#30c8ff" if "Cyan" in o.name else "#e040f0"), 1)
            bs.inputs["Base Color"].default_value = col
            bs.inputs["Emission Color"].default_value = col; bs.inputs["Emission Strength"].default_value = 2.5
            o.data.materials.clear(); o.data.materials.append(m)
    fertig_machen(teile, [((0, -17, 6), (0, 0.5, 4.5), "kdrache_vorne.png"), ((-17, 1, 5), (0, 1.5, 4.2), "kdrache_seite.png"),
                          ((0, 18, 6), (0, 1, 4.5), "kdrache_hinten.png"), ((-11, -12, 7), (0, 1, 4.2), "kdrache_schraeg.png")])
