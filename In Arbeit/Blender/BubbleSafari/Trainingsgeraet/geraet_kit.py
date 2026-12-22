# Baukasten fuer das Trainingsgeraet: kantige Teile mit Fase, alle Farben aus EINER Palette (geraet_palette.png).
# Masse in Studs. x = Bild rechts, -y = vorne, z = oben (Roblox: X = x, Y = z, Z = -y).
import bpy, bmesh, math, os
from mathutils import Vector as V, Matrix as M

FARBEN = {}   # name -> Zelle (Grundton); +1 = helle Kante, +2 = dunkler Ton
HEX = dict(
    holz="D9983F", holz2="C98632", seil="E3BC6A", dunkelholz="7A4A30", dunkelholz2="68402B", kupfer="E88A5C",
    creme="EBDCC0", creme2="DCCBAB", moos="79B32B", pilz="DB2A2F", punkt="FFF3DF",
    eis="4DB2F2", eis2="7CCBF8", schnee="F1F8FF", blau="1F4FE0", blau2="1A43C4", gold="FFC21A", gold2="F0A90E",
    navy="1B2857", basalt="3B3B4B", basalt2="454557", rot="A81F2E", lila="4B2C7A", lila2="573588", stahl="363B55", stahl2="424866",
    nacht="3E2184", nacht2="4A2A98", marmor="EEF0F8", marmor2="DDE1EE", ader="BFC5D8", orange="FF7A1A", rachen="A8410E",
    gewicht="2A2D3A", weiss="F7F9FF", zeiger="E02B2B", fuss="B9C4E8", cyan="35D3F0", pink="FF6FCB", violett="A884FF", glasrand="BFE3FF", grau="5A6078")
ZEL = 16      # 16 x 16 Zellen


def _hex(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def palette(pfad):
    from array import array
    px = 8; n = ZEL * px; buf = array("f", [1.0]) * (n * n * 4)
    for k, (name, h) in enumerate(HEX.items()):
        c = _hex(h)
        for j, col in enumerate((c, tuple(min(1, v * .72 + .34) for v in c), tuple(v * .72 for v in c))):
            i = k * 3 + j
            if j == 0: FARBEN[name] = i
            zx, zy = i % ZEL, i // ZEL
            for y in range(zy * px, zy * px + px):
                for x in range(zx * px, zx * px + px):
                    o = (y * n + x) * 4; buf[o:o + 3] = array("f", col)
    img = bpy.data.images.new("palette", n, n); img.pixels.foreach_set(buf); img.filepath_raw = pfad; img.file_format = "PNG"; img.save()
    return img


class Teil:
    """Ein Mesh (ein beweglicher Teil). glow = Farbname -> eigenes Leucht-Mesh in Roblox (Neon)."""
    def __init__(s, name, pivot=(0, 0, 0), glow=None):
        s.name, s.pivot, s.glow, s.bm = name, V(pivot), glow, bmesh.new(); s.uv = s.bm.loops.layers.uv.new("UVMap")

    def _faerben(s, faces, mat, stufe=0):
        i = FARBEN[mat] + stufe; u = ((i % ZEL) + .5) / ZEL, ((i // ZEL) + .5) / ZEL
        for f in faces:
            for l in f.loops: l[s.uv].uv = u

    def _huelle(s, ringe, mat, kappen=True, mtx=None, kanten=(), zu=False):
        """Schale aus Punktringen; kanten = Indizes der Ringabschnitte mit heller Kante."""
        mtx = mtx or M()
        rs = [[s.bm.verts.new(mtx @ V(p)) for p in r] for r in ringe]; fs = []; hell = []
        paare = list(zip(rs, rs[1:])) + ([(rs[-1], rs[0])] if zu else [])
        for k, (a, b) in enumerate(paare):
            for i in range(len(a)):
                j = (i + 1) % len(a); q = [a[i], a[j], b[j], b[i]]
                f = s.bm.faces.new(q); (hell if k in kanten else fs).append(f)
        if kappen and not zu: fs += [s.bm.faces.new(rs[0][::-1]), s.bm.faces.new(rs[-1])]
        bmesh.ops.recalc_face_normals(s.bm, faces=fs + hell)
        s._faerben(fs, mat); s._faerben(hell, mat, 1)
        return fs + hell

    def kasten(s, c, g, mat, fase=.09, rot=(0, 0, 0), oben=None):
        """Quader mit Fase an allen Kanten, Mitte c, Groesse g; oben = (fx, fy) Verjuengung."""
        w, d, h = (v / 2 for v in g); b = min(fase, w * .6, d * .6, h * .6); ox, oy = oben or (1, 1)
        R = M.Translation(V(c)) @ (M.Rotation(math.radians(rot[2]), 4, "Z") @ M.Rotation(math.radians(rot[1]), 4, "Y") @ M.Rotation(math.radians(rot[0]), 4, "X"))
        def ring(z, e, t):
            fx, fy = 1 + (ox - 1) * t, 1 + (oy - 1) * t; W, D = w * fx - e, d * fy - e
            return [(-W + b, -D, z), (W - b, -D, z), (W, -D + b, z), (W, D - b, z), (W - b, D, z), (-W + b, D, z), (-W, D - b, z), (-W, -D + b, z)]
        fs = s._huelle([ring(-h, b, 0), ring(-h + b, 0, 0), ring(h - b, 0, 1), ring(h, b, 1)], mat, mtx=R, kanten=(0, 2))
        for f in fs[:]:
            if f.calc_area() > 0 and len(f.verts) == 4:   # senkrechte Fasen hell
                k = [e.calc_length() for e in f.edges]
                if min(k) <= b * 1.5 and max(k) > b * 3: s._faerben([f], mat, 1)

    def prisma(s, c, r, h, mat, n=8, r2=None, fase=.08, achse="Z", flach=1, dreh=None):
        r2 = r if r2 is None else r2; b = min(fase, h * .3, r * .4); dreh = math.pi / n if dreh is None else dreh
        A = {"Z": M(), "X": M.Rotation(math.pi / 2, 4, "Y"), "Y": M.Rotation(math.pi / 2, 4, "X")}[achse]
        ri = lambda z, q: [(q * math.cos(dreh + i * math.tau / n), q * flach * math.sin(dreh + i * math.tau / n), z) for i in range(n)]
        s._huelle([ri(-h / 2, r - b), ri(-h / 2 + b, r), ri(h / 2 - b, r2), ri(h / 2, max(.01, r2 - b))], mat, mtx=M.Translation(V(c)) @ A, kanten=(0, 2))

    def dreh(s, c, profil, mat, n=12, achse="Z", kanten=(), um=0, mats=None):
        """Drehkoerper aus (r, z)-Profil."""
        A = {"Z": M(), "X": M.Rotation(math.pi / 2, 4, "Y"), "-X": M.Rotation(-math.pi / 2, 4, "Y"), "Y": M.Rotation(math.pi / 2, 4, "X")}[achse]
        ringe = [[(max(r, .005) * math.cos(math.pi / n + i * math.tau / n), max(r, .005) * math.sin(math.pi / n + i * math.tau / n), z) for i in range(n)] for r, z in profil]
        mt = M.Translation(V(c)) @ M.Rotation(um, 4, "Y") @ A
        fs = s._huelle(ringe, mat, mtx=mt, kanten=kanten)
        if mats:   # mats = {Abschnitt: Farbe}, Abschnitt i liegt zwischen Profilpunkt i und i+1
            S = len(profil) - 1; K = [k for k in range(S) if k not in kanten] + sorted(kanten); 
            for i, f in enumerate(fs):
                q = i if i < n * (S - len(kanten)) else i - 2
                if i in (n * (S - len(kanten)), n * (S - len(kanten)) + 1): continue   # Deckel
                k = K[q // n]
                if k in mats: s._faerben([f], *mats[k])
        return fs

    def rohr(s, pts, r, mat, n=8, zu=False, baender=None, flansch=0):
        """Rohr mit echten Gehrungen entlang der Punkte."""
        P = [V(p) for p in pts]; N = len(P); T = []
        for i in range(N):
            a = (P[i] - P[i - 1]).normalized() if (i or zu) else None; b = (P[(i + 1) % N] - P[i]).normalized() if (i < N - 1 or zu) else None
            T.append(((a or b) + (b or a)).normalized())
        up = V((0, 0, 1)) if abs(T[0].z) < .9 else V((0, 1, 0)); X = T[0].cross(up).normalized(); ringe = []
        for i in range(N):
            t = T[i]; X = (X - t * X.dot(t)).normalized(); Y = t.cross(X)
            nb = (P[(i + 1) % N] - P[i]).normalized() if (i < N - 1 or zu) else t
            f = 1 / max(.5, nb.dot(t)); q = P[(i + 1) % N] - P[i - 1] if (0 < i < N - 1 or zu) else None
            knick = None
            if q is not None and f > 1.001:
                knick = (nb - t * nb.dot(t)).normalized()
            ring = []
            for k in range(n):
                w = math.pi / n + k * math.tau / n; o = X * math.cos(w) * r + Y * math.sin(w) * r
                if knick: o += knick * o.dot(knick) * (f - 1)
                ring.append(P[i] + o)
            ringe.append(ring)
        s._huelle(ringe, mat, kappen=not zu, zu=zu)
        if flansch:
            for a, b in ((P[0], P[1]), (P[-1], P[-2])):
                d = (b - a).normalized(); s.stab(a, a + d * flansch, r * 1.32, mat)

    def stab(s, a, b, r, mat, n=8, r2=None, fase=.05):
        a, b = V(a), V(b); d = b - a; h = d.length; r2 = r if r2 is None else r2
        mt = M.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); e = min(fase, h * .3)
        ri = lambda z, q: [(q * math.cos(math.pi / n + i * math.tau / n), q * math.sin(math.pi / n + i * math.tau / n), z) for i in range(n)]
        s._huelle([ri(-h / 2, r - e), ri(-h / 2 + e, r), ri(h / 2 - e, r2), ri(h / 2, max(.01, r2 - e))], mat, mtx=mt, kanten=(0, 2))

    def balken(s, a, b, w, d, mat, fase=.08):
        """Vierkant-Balken von a nach b (Breite w im Bild, Tiefe d)."""
        a, b = V(a), V(b); t = b - a; L = t.length; um = math.degrees(math.atan2(t.x, t.z))
        s.kasten((a + b) / 2, (w, d, L), mat, fase, rot=(0, um, 0))

    def platte(s, pts, y, dicke, mat, fase=.05, mtx=None, hell=True):
        """2D-Umriss (x, z) nach vorne extrudiert; Vorderkante mit Fase. y = Mitte."""
        n = len(pts); P = [V((x, 0, z)) for x, z in pts]
        A = sum(P[i].x * P[(i + 1) % n].z - P[(i + 1) % n].x * P[i].z for i in range(n))
        if A < 0: P.reverse()
        def innen(e):
            o = []
            for i in range(n):
                a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = (b - a).normalized(), (c - b).normalized()
                n1, n2 = V((-u.z, 0, u.x)), V((-v.z, 0, v.x)); m = (n1 + n2)
                m = n1 if m.length < .01 else m.normalized(); o.append(b + m * e / max(.35, m.dot(n1)))
            return o
        yy = lambda r, y0: [V((p.x, y0, p.z)) for p in r]
        s._huelle([yy(innen(fase), y - dicke / 2), yy(P, y - dicke / 2 + fase), yy(P, y + dicke / 2 - fase), yy(innen(fase), y + dicke / 2)], mat, mtx=mtx, kanten=(0, 2) if hell else ())

    def gem(s, c, r, h, mat, spitz=.35, n=6, rot=(0, 0, 0)):
        R = M.Translation(V(c)) @ M.Rotation(math.radians(rot[1]), 4, "Y") @ M.Rotation(math.radians(rot[0]), 4, "X")
        ri = lambda z, q: [(q * math.cos(i * math.tau / n + .26), q * math.sin(i * math.tau / n + .26), z) for i in range(n)]
        fs = s._huelle([ri(0, r * .72), ri(h * .22, r), ri(h * (1 - spitz), r * .92), ri(h, .012)], mat, mtx=R)
        for i, f in enumerate(fs):   # Facetten abwechselnd hell / dunkel
            s._faerben([f], mat, (0, 1, 0, 2, 1, 0)[i % 6] if i // 6 != 2 else (1, 0, 1, 0, 1, 2)[i % 6])

    def streifen(s, pts, b, y, mat, dicke=.06, mtx=None):
        """Zackenlinie (Riss, Ader) auf einer Vorderflaeche; Breite faellt zur Spitze ab."""
        P = [V((x, z)) for x, z in pts]; n = len(P); li, re = [], []
        for i, p in enumerate(P):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); q = V((-t.y, t.x)); w = b * (1 - .55 * i / (n - 1)) / 2
            li.append(p + q * w); re.append(p - q * w)
        for i in range(n - 1):
            r = lambda yy: [(li[i].x, yy, li[i].y), (li[i + 1].x, yy, li[i + 1].y), (re[i + 1].x, yy, re[i + 1].y), (re[i].x, yy, re[i].y)]
            s._huelle([r(y - dicke / 2), r(y + dicke / 2)], mat, mtx=mtx)

    def fertig(s, col, mat):
        me = bpy.data.meshes.new(s.name); bmesh.ops.triangulate(s.bm, faces=s.bm.faces[:])
        bmesh.ops.translate(s.bm, vec=-s.pivot, verts=s.bm.verts[:]); s.bm.to_mesh(me); s.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(s.name, me); o.location = s.pivot; col.objects.link(o); return o
