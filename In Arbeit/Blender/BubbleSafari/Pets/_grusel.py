"""Bausteine der Gruselwald-Pets (Welt 8) auf _vulkan/_tier/_petkit. Koordinaten = px der Vorlage, Kopf zeigt nach -y. Vorlage mit Gitter: _Skripte/pet_grid.py."""
from _vulkan import *
from _vulkan import _gr
LEU = {"gl": .9, "gl_l": 1.8, "gl_d": .55}
def leuchten(): gluehen(("gl", "gl_l", "gl_d"))
@_gr
def kachel(q, F, xs, zo, zu, e0, e1, key):
    """Streifen auf der Flaeche F(x, z, e) -> px: Oberkante zo(x), Unterkante zu(x), von Tiefe e0 bis e1."""
    R = [[p3(*F(x, z, e)) for z, e in ((zo(x), e0), (zu(x), e0), (zu(x), e1), (zo(x), e1))] for x in xs]; pk.bp.loft(q, R, M[key])
def linie(P_):
    """Stueckweise lineare Funktion durch [(x, z)]."""
    P_ = sorted(P_)
    def f(x):
        if x <= P_[0][0]: return P_[0][1]
        for a, b in zip(P_, P_[1:]):
            if x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / max(b[0] - a[0], 1e-6)
        return P_[-1][1]
    return f
def weg(P_, t):
    """Punkt bei Anteil t (0..1) auf einem Linienzug."""
    P_ = [V(p[:3]) for p in P_]; L = [(b - a).length for a, b in zip(P_, P_[1:])]; s = t * sum(L)
    for a, b, l in zip(P_, P_[1:], L):
        if s <= l: return a.lerp(b, s / l)
        s -= l
    return P_[-1]
def flughaut(q, A, B, tief, rows, cols, farben, dick=1.5, ende=.97, start=.04, bauch=3):
    """Haut zwischen zwei Fingerlinien A und B (px), Unterkante bogenfoermig um `tief` hochgezogen; farben oben -> unten."""
    def F(u, v): e = ende - tief * math.sin(math.pi * v) ** .8; t = start + (e - start) * u; return weg(A, t).lerp(weg(B, t), v) + V((0, bauch * math.sin(math.pi * v), 0))
    rnd = random.Random(rows * 7 + cols)
    for i in range(rows):
        for j in range(cols):
            u1 = min(1, (i + 1.12) / rows); c = [F(i / rows, j / cols), F(i / rows, (j + 1) / cols), F(u1, (j + 1) / cols), F(u1, j / cols)]; n = (c[2] - c[0]).cross(c[3] - c[1])
            if n.length < 1e-3: continue
            n = n.normalized() * (dick + rnd.uniform(0, .5)); k = farben[max(0, min(len(farben) - 1, int((i + .5) / rows * len(farben)) + rnd.choice((0, 0, 0, 1, -1))))]
            pk.bp.hexa(q, [p3(*(p - n)) for p in c], [p3(*(p + n)) for p in c], M[k])
@_gr
def drehteil(q, c, rz, keys, n=8, turn=.5):
    """Achteckiges Drehteil um die senkrechte Achse c = (x, y): rz = [(z, r)], keys je Abschnitt."""
    schal(q, [[p3(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, z) for a in [2 * math.pi * (k + turn) / n for k in range(n)]] for z, r in rz], lambda i, j: keys[min(i, len(keys) - 1)])
@_gr
def tafel(q, P_, F, e0, e1, key, k=.93):
    """Vieleck-Platte (konvex) P_ = [(a, b)] auf der Flaeche F(a, b, e) -> px, von Tiefe e0 bis e1 mit Fase."""
    ca, cb = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_); R = lambda f, e: [p3(*F(ca + (a - ca) * f, cb + (b - cb) * f, e)) for a, b in P_]
    schal(q, [R(1, e0), R(1, e0 + (e1 - e0) * .6), R(k, e1)], lambda i, j: key)
def krallen(q, x, y, n, w, L, r, h, keys, fan=.06, dy=0):
    """n gebogene Krallen vor der Pfote: x Mitte, y Ansatz (vorne an der Pfote), w Abstand."""
    for k in range(n):
        t = k - (n - 1) / 2; X = x + t * w; f = t * fan; horn(q, [(X, y + 5, h * .72, r * .8), (X + f * L * .3, y - L * .3, h * .78, r), (X + f * L * .7, y - L * .72 + dy, h * .45, r * .8), (X + f * L, y - L, 1.5, 1.4)], keys, 6)
@_gr
def klinge(q, P_, d, ref, keys, roh=False):
    """Geschwungene Feder/Flamme/Klinge entlang [(x, y, z, halbe Breite)] mit Mittelgrat; ref = Breitenrichtung, d = Dicke relativ zur Breite."""
    C = [V(p[:3]) for p in P_]; R = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s = V(ref); s = (s - t * s.dot(t)).normalized(); n = t.cross(s); w = P_[i][3]
        R.append([p3(*(c + s * (x * w) + n * (y * w * d))) for x, y in ((1, 0), (.3, .7), (0, 1), (-.3, .7), (-1, 0), (-.3, -.7), (0, -1), (.3, -.7))])
    schal(q, R, lambda i, j: keys[min(i, len(keys) - 1)][0 if j in (0, 1, 6, 7) else 1])
def schuppe(q, T, z0, z1, a, w, d, keys, e0=-1, e1=6, da=0, form=((0, .62), (.3, .92), (.62, 1), (.82, .72), (1, .04))):
    """Feder/Fellschuppe auf einem zbody (Tabelle T) von Hoehe z0 bis z1 bei Winkel a (0 links, 90 hinten, 270 vorne); keys = [(linke, rechte Haelfte)] je Abschnitt."""
    P_ = []; r = math.radians(a)
    for t, k in form: z = z0 + (z1 - z0) * t; A, _ = pk.zsurf(T, max(T[0][0], min(T[-1][0], z)), a + da * t, e0 + (e1 - e0) * t); P_.append((A[0], A[1], z, w * k))
    klinge(q, P_, d / w, (-math.sin(r), math.cos(r), 0), keys)
def schuppenring(q, T, z0, z1, n, a0, a1, w, d, keys, seed=0, **k):
    """Ring aus n Schuppen zwischen Winkel a0 und a1; keys = Liste von Farbsaetzen."""
    for i in range(n): schuppe(q, T, z0, z1 + (i * 5 + seed) % 3 - 1, a0 + (a1 - a0) * i / max(n - 1, 1), w, d, keys[(i + seed) % len(keys)], **k)
