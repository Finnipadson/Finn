# Bubble Safari: Tiere im Noppen-Stil (Vorlage: Kristall-Konzept des Users, 29.11.2026)
# Kantige, verjuengte Segmente (flach schattiert) + kleine Noppen auf den grossen Flaechen + Kristalle.
# Je Tier 3 Meshes: <Id>_Koerper (Paletten-Textur), <Id>_GlowCyan, <Id>_GlowViolett (in Roblox Neon).
# Front -Y, oben +Z, Boden z=0. Headless: blender -b --python noppen_tiere.py -- <ausgabeordner> [tier]
import os, math, sys
NAME = "noppen_tiere"
PAL = {
    "drache0": "#6a37b8", "drache1": "#7d45cc", "drache2": "#5a2ea0", "bauch": "#9a6ad8", "fluegel": "#8048d8",
    "knochen": "#552a96", "zahn": "#f4f0ff", "maul": "#2a1240", "weiss": "#ffffff", "glow": "#40e0ff",
}
def farbe(lab, k, n): return lab
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
from mathutils import Vector as Vec, Matrix

ARGS2 = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NUR = ARGS2[1] if len(ARGS2) > 1 else None

class Bau:
    """Sammelt Dreiecke/Vierecke je Ziel-Mesh: 'k' = Koerper (Palette), 'c' = Glow cyan, 'v' = Glow violett."""
    def __init__(self): self.flaechen = {"k": [], "c": [], "v": []}
    def flaeche(self, ziel, punkte, farbe="drache0", innen=None):
        P = [Vec(p) for p in punkte]
        if innen is not None and len(P) >= 3:  # Flaeche so drehen, dass die Normale vom Innenpunkt weg zeigt
            n = (P[1] - P[0]).cross(P[2] - P[0])
            mitte = sum(P, Vec((0, 0, 0))) / len(P)
            if n.dot(mitte - Vec(innen)) < 0: P = list(reversed(P))
        self.flaechen[ziel].append((P, farbe))

    def segment(self, a, b, w0, h0, w1, h1, farbe="drache0", noppen=True, ziel="k", oben=None, seiten_farbe=None):
        """Verjuengter Quader von a nach b (Querschnitt w x h). oben = Richtung fuer 'Hoehe' (Standard Welt-Z)."""
        a, b = Vec(a), Vec(b)
        f = (b - a).normalized()
        up0 = Vec(oben) if oben else Vec((0, 0, 1))
        if abs(f.dot(up0)) > 0.95: up0 = Vec((0, -1, 0)) if abs(f.z) > 0.95 else Vec((0, 0, 1))
        r = f.cross(up0).normalized(); u = r.cross(f).normalized()
        def ecken(c, w, h): return [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]
        A, B = ecken(a, w0, h0), ecken(b, w1, h1)
        quads = [[A[0], A[1], B[1], B[0]], [A[1], A[2], B[2], B[1]], [A[2], A[3], B[3], B[2]], [A[3], A[0], B[0], B[3]],
                 [A[3], A[2], A[1], A[0]], [B[0], B[1], B[2], B[3]]]
        for i, q in enumerate(quads):
            fb = farbe if (i != 0 or not seiten_farbe) else seiten_farbe
            self.flaeche(ziel, q, fb, innen=(a + b) / 2)
            if noppen and ziel == "k": self.noppen_auf(q, fb, (a + b) / 2)
        return a, b

    def noppen_auf(self, q, fb, innen, abstand=0.46, r=0.135, h=0.09):
        """Kleine 6-eckige Noppen im Raster auf ein Viereck setzen (nur wenn gross genug)."""
        p0, p1, p2, p3 = q
        e1, e2 = p1 - p0, p3 - p0
        n = e1.cross(e2)
        if n.length < 1e-6: return
        n.normalize()
        mitte = (p0 + p1 + p2 + p3) / 4
        if n.dot(mitte - innen) < 0: n = -n
        L1, L2 = e1.length, e2.length
        n1, n2 = int(L1 / abstand), int(L2 / abstand)
        if n1 < 1 or n2 < 1: return
        for i in range(n1):
            for j in range(n2):
                s, t = (i + 0.5) / n1, (j + 0.5) / n2
                # bilineare Position (Flaeche kann verjuengt sein)
                c = p0 * ((1 - s) * (1 - t)) + p1 * (s * (1 - t)) + p2 * (s * t) + p3 * ((1 - s) * t)
                self.zylinder(c, n, r, r * 0.95, h, 8, fb, boden=False)

    def zylinder(self, c, achse, r0, r1, laenge, seiten, farbe, ziel="k", boden=True):
        achse = Vec(achse).normalized()
        hilf = Vec((1, 0, 0)) if abs(achse.x) < 0.9 else Vec((0, 1, 0))
        x = achse.cross(hilf).normalized(); y = achse.cross(x)
        top = c + achse * laenge
        mitte = c + achse * (laenge / 2)
        A = [c + (x * math.cos(k / seiten * 2 * math.pi) + y * math.sin(k / seiten * 2 * math.pi)) * r0 for k in range(seiten)]
        B = [top + (x * math.cos(k / seiten * 2 * math.pi) + y * math.sin(k / seiten * 2 * math.pi)) * r1 for k in range(seiten)]
        for k in range(seiten):
            k2 = (k + 1) % seiten
            if r1 > 1e-4: self.flaeche(ziel, [A[k], A[k2], B[k2], B[k]], farbe, innen=mitte)
            else: self.flaeche(ziel, [A[k], A[k2], top], farbe, innen=mitte)
        if r1 > 1e-4: self.flaeche(ziel, B, farbe, innen=mitte)
        if boden: self.flaeche(ziel, A, farbe, innen=mitte)
        return top

    def kristall(self, basis, richtung, laenge, r, ziel="c"):
        """Kristall: 6-eckiger Schaft + Spitze, leuchtend (eigenes Glow-Mesh)."""
        richtung = Vec(richtung).normalized()
        top = self.zylinder(Vec(basis), richtung, r, r * 0.92, laenge * 0.68, 6, "glow", ziel)
        self.zylinder(top, richtung, r * 0.92, 0, laenge * 0.32, 6, "glow", ziel, boden=False)

    def platte(self, punkte, dicke, farbe, ziel="k"):
        """Flaches Vieleck (Flughaut) mit Dicke, von beiden Seiten sichtbar."""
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

def spiegel(fn):
    for sx in (-1, 1): fn(sx)

# ---------------- Kristalldrache ----------------
def drache(b):
    P, PD, BA = "drache1", "drache2", "bauch"
    # Rumpf: hinten schmaler, Brust breit und hoch
    b.segment((0, 2.5, 3.35), (0, -1.5, 3.55), 1.8, 1.8, 2.3, 2.3, P)
    b.segment((0, -1.5, 3.55), (0, -2.3, 3.3), 2.3, 2.3, 1.5, 1.7, P)            # Brust nach vorne abgeschraegt
    b.segment((0, 2.0, 2.5), (0, -1.4, 2.55), 1.3, 0.5, 1.6, 0.6, BA, noppen=False)   # Bauchplatte
    # Hals (3 Glieder, nach vorne oben)
    b.segment((0, -1.9, 4.2), (0, -2.5, 5.3), 1.45, 1.4, 1.15, 1.15, P)
    b.segment((0, -2.5, 5.3), (0, -2.85, 6.35), 1.15, 1.15, 1.0, 1.0, P)
    # Kopf: Schaedel, lange Schnauze, Unterkiefer (leicht offen)
    b.segment((0, -2.65, 6.7), (0, -3.75, 6.75), 1.3, 1.15, 1.1, 0.95, P)
    b.segment((0, -3.75, 6.72), (0, -4.95, 6.5), 1.05, 0.8, 0.72, 0.5, P)
    b.segment((0, -3.3, 6.12), (0, -4.75, 5.98), 0.92, 0.32, 0.6, 0.26, PD, noppen=False)
    b.segment((0, -3.6, 6.3), (0, -4.75, 6.2), 0.8, 0.12, 0.55, 0.1, "maul", noppen=False)
    for sx in (-1, 1):
        for i, y in enumerate((-4.05, -4.4, -4.7)):                      # Zaehne oben
            b.zylinder(Vec((sx * (0.36 - i * 0.05), y, 6.27)), (0, 0, -1), 0.06, 0, 0.2, 4, "zahn", boden=False)
        b.segment((sx * 0.56, -3.45, 6.88), (sx * 0.56, -3.85, 6.86), 0.06, 0.2, 0.06, 0.14, "glow", noppen=False, ziel="c")  # Auge
        b.kristall((sx * 0.42, -3.1, 7.15), (sx * 0.35, 0.75, 0.9), 1.25, 0.15)   # Hoerner
    for i, w in enumerate((-30, -15, 0, 15, 30)):                         # Kristall-Krone hinten am Kopf
        r = math.radians(w)
        b.kristall((math.sin(r) * 0.3, -2.6, 7.1), (math.sin(r) * 0.6, 0.8, 0.9), 1.0 + (2 - abs(i - 2)) * 0.25, 0.16, "c" if i % 2 == 0 else "v")
    # Rueckenkamm: Kristalle vom Hals bis zum Schwanz, nach hinten geneigt, Groesse nimmt ab
    for i, (y, z) in enumerate(((-2.4, 5.8), (-2.1, 4.95), (-1.6, 4.55), (-0.9, 4.5), (-0.2, 4.45), (0.5, 4.4), (1.2, 4.3), (1.9, 4.2), (2.6, 4.05))):
        l = 1.55 - i * 0.1
        b.kristall((0, y, z), (0, 0.45, 1), l, 0.2 - i * 0.008, "c" if i % 2 == 0 else "v")
    # Vorderbeine
    def vorne(sx):
        b.segment((sx * 1.0, -1.2, 3.3), (sx * 1.08, -1.45, 1.85), 0.95, 1.0, 0.75, 0.78, P)
        b.segment((sx * 1.08, -1.45, 1.85), (sx * 1.08, -1.55, 0.5), 0.72, 0.75, 0.62, 0.62, P)
        b.segment((sx * 1.08, -1.4, 0.32), (sx * 1.08, -2.15, 0.22), 0.85, 0.5, 0.8, 0.36, PD)
        for k in (-1, 0, 1): b.kristall((sx * 1.08 + k * 0.27, -2.1, 0.12), (0, -1, -0.35), 0.45, 0.09)
    spiegel(vorne)
    # Hinterbeine (Oberschenkel kraeftig, Unterschenkel nach hinten)
    def hinten(sx):
        b.segment((sx * 1.15, 2.0, 3.35), (sx * 1.22, 1.55, 1.95), 1.25, 1.35, 0.95, 0.95, P)
        b.segment((sx * 1.22, 1.55, 1.95), (sx * 1.22, 2.25, 0.75), 0.8, 0.8, 0.62, 0.62, P)
        b.segment((sx * 1.22, 2.25, 0.75), (sx * 1.22, 1.75, 0.3), 0.6, 0.6, 0.66, 0.5, P)
        b.segment((sx * 1.22, 1.9, 0.25), (sx * 1.22, 1.15, 0.2), 0.85, 0.5, 0.8, 0.36, PD)
        for k in (-1, 0, 1): b.kristall((sx * 1.22 + k * 0.27, 1.15, 0.12), (0, -1, -0.35), 0.45, 0.09)
    spiegel(hinten)
    # Schwanz: geschwungen nach hinten und oben, Kristallspitze + kleine Kristalle
    pts = [(0, 2.4, 3.45), (0, 3.5, 3.05), (0, 4.5, 2.85), (0, 5.35, 3.15), (0, 5.95, 3.9), (0, 6.2, 4.7)]
    ws = [1.15, 0.85, 0.65, 0.5, 0.38, 0.28]
    for i in range(len(pts) - 1):
        b.segment(pts[i], pts[i + 1], ws[i], ws[i] * 0.95, ws[i + 1], ws[i + 1] * 0.95, P)
        if i >= 1: b.kristall((0, pts[i][1], pts[i][2] + ws[i] * 0.45), (0, 0.4, 1), 0.7 - i * 0.07, 0.12, "v" if i % 2 else "c")
    b.kristall(pts[-1], (0, 0.2, 1), 1.1, 0.22, "c")
    b.kristall((0.12, 6.1, 4.6), (0.6, 0.6, 0.8), 0.7, 0.14, "v"); b.kristall((-0.12, 6.1, 4.6), (-0.6, 0.6, 0.8), 0.7, 0.14, "v")
    # Fluegel: Arm, Unterarm, 4 Finger, Flughaut dazwischen, Leuchtkante oben, Kristall an der Spitze
    def fluegel(sx):
        S = Vec((sx * 1.0, -0.55, 4.35)); E = Vec((sx * 2.5, -0.15, 5.8)); W = Vec((sx * 3.7, 0.35, 7.5))
        F = [Vec((sx * 4.8, 0.05, 8.7)), Vec((sx * 5.6, 1.2, 6.6)), Vec((sx * 4.9, 2.2, 4.8)), Vec((sx * 3.3, 2.5, 3.9))]
        b.segment(S, E, 0.42, 0.42, 0.34, 0.34, "knochen")
        b.segment(E, W, 0.34, 0.34, 0.26, 0.26, "knochen")
        n_haut = (F[1] - W).cross(F[2] - W).normalized() * (1 if sx > 0 else -1)
        for i, fp in enumerate(F):  # Fingerknochen vor und hinter der Flughaut sichtbar
            b.segment(W, fp, 0.24, 0.24, 0.12, 0.12, "knochen", noppen=False)
        kante = Vec((0, 0.04, 0.12))
        b.segment(S + kante, E + kante, 0.12, 0.12, 0.12, 0.12, "glow", noppen=False, ziel="c")
        b.segment(E + kante, W + kante, 0.12, 0.12, 0.1, 0.1, "glow", noppen=False, ziel="c")
        b.segment(W + kante, F[0] + kante, 0.1, 0.1, 0.06, 0.06, "glow", noppen=False, ziel="c")
        def bucht(p, q): return W + ((p + q) / 2 - W) * 0.72   # geschwungener Hinterrand zwischen den Fingern
        haut = [S, E, W, F[0], bucht(F[0], F[1]), F[1], bucht(F[1], F[2]), F[2], bucht(F[2], F[3]), F[3], Vec((sx * 1.4, 1.8, 4.1))]
        for i in range(1, len(haut) - 1):                                   # als Faecher aus Dreiecken
            b.platte([haut[0], haut[i], haut[i + 1]] if sx > 0 else [haut[0], haut[i + 1], haut[i]], 0.08, "fluegel")
        # Noppen auf der Flughaut (lockeres Raster zwischen den Fingern)
        for (p, q) in ((F[0], F[1]), (F[1], F[2]), (F[2], F[3])):
            for t in (0.3, 0.55, 0.8):
                for sfac in (0.35, 0.6):
                    c = W + ((p + (q - p) * sfac) - W) * t
                    n = (F[1] - W).cross(F[2] - W).normalized()
                    b.zylinder(c + n * 0.04, n, 0.11, 0.11, 0.06, 6, "fluegel", boden=False)
                    b.zylinder(c - n * 0.04, -n, 0.11, 0.11, 0.06, 6, "fluegel", boden=False)
        b.kristall(F[0], (sx * 0.4, -0.1, 1), 0.9, 0.16, "c")
    spiegel(fluegel)

TIERE = [("Kristalldrache", drache)]

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = []
    for i, (name, fn) in enumerate(TIERE):
        if NUR and name != NUR: continue
        b = Bau(); fn(b)
        for ziel, suffix in (("k", "Koerper"), ("c", "GlowCyan"), ("v", "GlowViolett")):
            if b.flaechen[ziel]:
                o = b.mesh(f"{name}_{suffix}", ziel, mat)
                teile.append(o)
    # Glow in der Vorschau leuchten lassen (in Roblox: Neon)
    for o in teile:
        if "Glow" in o.name:
            m = D.materials.new(o.name); m.use_nodes = True
            bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            col = (*lin("#40e0ff" if "Cyan" in o.name else "#b060ff"), 1)
            bs.inputs["Base Color"].default_value = col
            bs.inputs["Emission Color"].default_value = col; bs.inputs["Emission Strength"].default_value = 2.0
            o.data.materials.clear(); o.data.materials.append(m)
    fertig_machen(teile, [((-9, -13, 7), (0, 0.5, 4), "drache_vorne.png"), ((-15, 1, 5), (0, 1, 3.8), "drache_seite.png")])
