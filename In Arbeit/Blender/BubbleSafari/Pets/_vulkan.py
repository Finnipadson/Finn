"""Bausteine der Vulkan-Pets (Welt 7): Flammenkristalle, Lavaplatten, Zehen, Krallen. Aufbau auf _tier/_petkit, Koordinaten = px der Vorlage."""
import math, random
import _petkit as pk
from _petkit import p3, V, M, part
from _tier import *
from _tier import _gr
from mathutils.bvhtree import BVHTree
FARBEN = dict(du="#4C3B52", du_l="#66536C", du_d="#372A3F", du_h="#7C6884", ro="#7E2C38", ro_l="#9C3A40", ro_d="#5E2030", rt="#F0401C", rt_d="#C82A18", og="#F56A1A", og_l="#FF8A22", og_d="#CC4C16", ge="#FFC21A", ge_l="#FFE22E", ge_d="#F7981A",
              la="#FF5E0E", la_l="#FF7E16", la_r="#EE3A0C", lv="#FF9A14", lv_l="#FFD028", rimm="#2A1626", kn="#FFF0CF", kn_d="#E2C48E", eye="#5A1410", dot="#FFFFFF", mund="#8A1420", mund_d="#4E0E1C", zu="#F0607C")
GLUT = {"la": .8, "la_l": 1.6, "la_r": .8, "lv": .9, "lv_l": 1.8}
def gluehen(keys=("la", "la_l", "la_r", "lv", "lv_l"), basis=.12):
    """Leuchtfarben satt halten: Grundfarbe fast schwarz, die Farbe kommt aus der Leuchtkraft (sonst werden sie lachsfarben)."""
    for k in keys:
        bs = next(n for n in M[k].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = bs.inputs["Base Color"].default_value; bs.inputs["Base Color"].default_value = (c[0] * basis, c[1] * basis, c[2] * basis, 1); bs.inputs["Specular IOR Level"].default_value = .1
def schal(q, rings, mat):
    """Geschlossene Schale durch Ringe, Farbe je (Ring, Feld)."""
    r = [pk.bp._tf(q, x) for x in rings]; n = len(r[0]); mid = [sum(x, V()) / n for x in r]
    for i in range(len(r) - 1):
        for j in range(n): k = (j + 1) % n; pk.bp._face(q, [r[i][j], r[i][k], r[i + 1][k], r[i + 1][j]], M[mat(i, j)], (mid[i] + mid[i + 1]) / 2)
    c = sum(mid, V()) / len(mid); pk.bp._face(q, r[0], M[mat(0, 0)], c); pk.bp._face(q, r[-1], M[mat(len(r) - 2, 0)], c)
schal_haut = pk._als_haut(schal)                                                 # Schale, die bei der Passform weich mitgeht (Kuppel)
FLA = (("rt", "rt_d"), ("og", "rt"), ("ge_l", "og_l"), ("ge_l", "ge_d"))                      # unten -> Spitze: (helle, dunkle) Facette
@_gr
def flamme(q, a, b, w, d=None, ref=(1, 0, 0), waist=.36, keys=FLA, bow=0.0, voll=.66):
    """Flammenkristall a -> b (px): vier Grate, breit bei `waist`; w halbe Breite entlang ref, d halbe Breite quer dazu; bow = Bauch quer (px)."""
    A, B = V(a), V(b); u = B - A; L = u.length; u.normalize(); s = V(ref); s = (s - u * s.dot(u)).normalized(); n = u.cross(s); d = d or w; R = []
    for t, k in ((-.05, .42), (waist * .45, .84), (waist, 1), (waist + (1 - waist) * .5, voll), (1, .03)):
        c = A + u * (L * t) + n * (bow * math.sin(math.pi * max(t, 0))); R.append([p3(*(c + s * (x * w * k) + n * (y * d * k))) for x, y in ((1, 0), (.28, .62), (0, 1), (-.62, .28), (-1, 0), (-.28, -.62), (0, -1), (.62, -.28))])
    schal(q, R, lambda i, j: keys[min(i, len(keys) - 1)][((j // 2) + (j % 2 if i > 1 else 0)) % 2])
class Haut:
    """Schnappschuss der gebauten Flaeche: Treffer liegen immer auf der Haut, nie auf spaeter gesetzten Platten."""
    def __init__(self, q, R=None, k=1.03):
        """R = Ringe von ybody/zbody/tube: glatte Huelle statt der Fugen und Reliefs der Bloecke."""
        self.q = q; q.bm.normal_update()
        if R is None: self.t = BVHTree.FromBMesh(q.bm); self.o = q.pivot; return
        n = len(R[0]); P_ = []; F = []; self.o = V((0, 0, 0))
        for r in R: c = sum(r, V()) / n; P_ += [c + (x - c) * k for x in r]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R) - 1) for j in range(n)] + [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]
        self.t = BVHTree.FromPolygons(P_, F)
    def __call__(self, view, u, z):
        p, d = pk.VIEW[view](u, z); d = V(d); r = self.t.ray_cast(p3(*p) - self.o, d)
        if r[0] is None: return None
        n = r[1] if r[1].dot(d) < 0 else -r[1]; return (r[0] + self.o) * 100, V(n)
@_gr
def panzer(q, H, view, P_, h, key, inset=.84, tief=3, rand=None, spiegel=1):
    """Dicke Platte mit Fase auf der Haut H: Ecken P_ = [(u, z)] in der Ansicht; h = Dicke px."""
    F = lambda u, z: H(view, u * spiegel if view in ("front", "back", "top") else u, z); cu, cz = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_)
    Q = []                                                                       # Kanten halbieren: die Platte schmiegt sich an die Woelbung
    for a, b in zip(P_, P_[1:] + P_[:1]): Q += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)] if math.dist(a, b) > 14 else [a]
    c = F(cu, cz)
    if not c: return
    K = []
    for u, z in Q:
        L = [None] * 3
        for i, k in enumerate((1, inset, .4)): L[i] = F(cu + (u - cu) * k, cz + (z - cz) * k)
        if not all(L): continue
        K.append([L[0][0] - L[0][1] * tief, L[0][0] + (L[0][1] * .5 + c[1] * .5) * h * .66, L[1][0] + L[1][1] * h, L[2][0] + L[2][1] * h])
    if len(K) < 3: return
    rk = rand or key; schal(q, [[p3(*k[i]) for k in K] for i in range(4)], lambda i, j: rk if i == 0 else key)
@pk._als_haut
def bahn(q, H, view, P_, w, h, key, spiegel=1):
    """Leuchtbahn [(u, z[, breite])] flach auf der Haut."""
    out = []
    for a, b in zip(P_, P_[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / 8)); wa, wb = a[2] if len(a) > 2 else w, b[2] if len(b) > 2 else w; out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, wa + (wb - wa) * k / n) for k in range(n)]
    e = P_[-1]; out.append((e[0], e[1], e[2] if len(e) > 2 else w)); R = [(H(view, u * spiegel if view in ("front", "back", "top") else u, z), ww) for u, z, ww in out]; R = [r for r in R if r[0]]
    if len(R) < 2: return
    K = []
    for i, ((p, n), ww) in enumerate(R):
        t = R[min(i + 1, len(R) - 1)][0][0] - R[max(i - 1, 0)][0][0]; sd = t.cross(n)
        if sd.length < 1e-4: continue
        sd = sd.normalized() * ww / 2; K.append([p3(*(p + sd - n * 2)), p3(*(p + sd * .9 + n * h)), p3(*(p - sd * .9 + n * h)), p3(*(p - sd - n * 2))])
    if len(K) > 1: pk.bp.loft(q, K, M[key])
def riss(q, H, view, P_, w=3.4, spiegel=1, hof=True):
    """Gluehender Riss: oranger Hof + heller Kern."""
    if hof: bahn(q, H, view, P_, w * 1.9, .7, "la_l", spiegel)
    bahn(q, H, view, P_, w, 1.5, "lv_l", spiegel)
@_gr
def zehe(q, p, fwd, w, L, h, key, key2=None):
    """Klobige Zehe mit runder Nase: p = hinten Mitte unten, Richtung fwd."""
    f = V(fwd).normalized(); sd = f.cross(V((0, 0, 1))).normalized(); P0 = V(p); R = []
    for t, b, z0, z1 in ((0, .92, 0, .96), (.45, 1, 0, 1), (.8, .92, 0, .74), (1, .7, .04, .34)):
        c = P0 + f * (L * t); R.append([p3(*(c + sd * (x * w * b) + V((0, 0, h * (z0 + (z1 - z0) * z))))) for x, z in ((-1, 0), (1, 0), (1, .72), (.55, 1), (-.55, 1), (-1, .72))])
    schal(q, R, lambda i, j: key2 if key2 and j in (1, 5) and i < 2 else key)
@_gr
def horn(q, P_, keys, n=6, up=(0, 0, 1), flat=1.0):
    """Gebogenes Horn / Kralle entlang [(x, y, z, r)]; keys = Farbe je Abschnitt als (hell, dunkel)."""
    C = [V(p[:3]) for p in P_]; R = []; s0 = None
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s = V(up).cross(t) if s0 is None else s0 - t * s0.dot(t); s = s.normalized() if s.length > 1e-3 else V((1, 0, 0)); s0 = s; u = t.cross(s); r = P_[i][3]
        R.append([p3(*(c + s * (math.cos(a) * r * flat) + u * (math.sin(a) * r))) for a in [2 * math.pi * (k + .5) / n for k in range(n)]])
    schal(q, R, lambda i, j: keys[min(i, len(keys) - 1)][0 if j < n / 2 else 1])
@_gr
def klotz(q, P_, y0, y1, key, k=.9):
    """Vieleck-Block: Umriss P_ = [(x, z)], von y0 (vorne) bis y1; vordere Kante gefast."""
    cx, cz = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_); F = lambda y, f: [p3(cx + (a - cx) * f, y, cz + (b - cz) * f) for a, b in P_]
    e = min(4, abs(y1 - y0) * .3) * (1 if y1 > y0 else -1); schal(q, [F(y0, k), F(y0 + e, 1), F(y1, 1)], lambda i, j: key)
@_gr
def balken(q, a, b, n, w, th, key, w1=None, th1=None):
    """Kantiger Balken a -> b, Breite w, Dicke th in Richtung n (px)."""
    A, B = V(a), V(b); u = (B - A).normalized(); nn = V(n); nn = (nn - u * nn.dot(u)).normalized(); s = u.cross(nn); w1 = w1 or w; th1 = th1 or th; R = []
    for t, k in ((0, .84), (.1, 1), (.9, 1), (1, .84)):
        c = A.lerp(B, t); W, T = (w + (w1 - w) * t) / 2 * k, (th + (th1 - th) * t) * k; R.append([p3(*(c + s * (x * W) + nn * (y * T))) for x, y in ((-1, 0), (1, 0), (1, .6), (.7, 1), (-.7, 1), (-1, .6))])
    schal(q, R, lambda i, j: key)
@_gr
def splitter(q, p, n, w, h, up=(0, 0, 1), keys=("sp_l", "sp", "sp_d", "sp"), th=6, turn=0.0):
    """Rauten-Splitter (vierseitige flache Pyramide) auf Punkt p mit Normale n; w/h halbe Masse."""
    N, u, sd = pk.frame(n, V(up)); a = math.radians(turn); sd, u = sd * math.cos(a) + u * math.sin(a), u * math.cos(a) - sd * math.sin(a); C = V(p); E = [(0, h), (w, 0), (0, -h), (-w, 0)]
    schal(q, [[p3(*(C + sd * (x * k) + u * (z * k) + N * e)) for x, z in E] for k, e in ((.95, -4), (1, 1.5), (.08, th))], lambda i, j: keys[j])
def auf_splitter(q, H, view, u, z, w, h, turn=0.0, th=6, up=(0, 0, 1), spiegel=1):
    r = H(view, u * spiegel if view in ("front", "back", "top") else u, z)
    if r: splitter(q, tuple(r[0]), tuple(r[1]), w, h, up, th=th, turn=turn)
@_gr
def reisszahn(q, a, b, r, key=("kn", "kn_d"), vor=0.0):
    """Reisszahn a -> b (px), leicht gebogen (vor = Bauch nach vorne)."""
    A, B = V(a), V(b); u = (B - A).normalized(); s = V((1, 0, 0)); n = u.cross(s).normalized(); R = []
    for t, k in ((0, .8), (.2, 1), (.6, .68), (1, .06)): c = A.lerp(B, t) + V((0, -vor * math.sin(math.pi * t), 0)); R.append([p3(*(c + s * (x * r * k) + n * (y * r * k))) for x, y in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))])
    schal(q, R, lambda i, j: key[0] if j in (0, 1, 4, 5) else key[1])
@_gr
def facette(q, P_, x0, x1, keys, k=.72, ab=(0, 0), s=1, kipp=0.0, achse="x"):
    """Grosse Panzerplatte seitlich am Koerper: Umriss P_ = [(y, z)], von Tiefe x0 bis x1, aussen verjuengt (k) und um ab = (dy, dz) versetzt; jede Seitenfacette eigener Ton."""
    cy, cz = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_)
    zm = min(p[1] for p in P_)
    F = lambda x, f, d: [p3(s * (x - kipp * (b - zm)), cy + (a - cy) * f + ab[0] * d, cz + (b - cz) * f + ab[1] * d) if achse == "x" else p3(cy + (a - cy) * f + ab[0] * d, x, cz + (b - cz) * f + ab[1] * d) for a, b in P_]
    n = len(P_); schal(q, [F(x0, 1, 0), F(x0 + (x1 - x0) * .45, 1, 0), F(x1, k, 1)], lambda i, j: keys[0] if i == 0 else keys[1] if (P_[j][1] + P_[(j + 1) % n][1]) / 2 > cz else keys[2])
ROT = (("rt_d", "ro_l"), ("rt_d", "rt"), ("rt", "rt_d"), ("rt", "rt_d")); ORA = (("rt", "og_d"), ("og", "rt"), ("og_l", "og"), ("og_l", "og")); GEL = (("og", "rt"), ("ge_d", "og"), ("ge_l", "ge"), ("ge_l", "ge")); GOL = (("rt", "rt_d"), ("og", "rt"), ("ge", "og_l"), ("ge_l", "ge"))
def beinkette(q, P_, keys, up=(0, 1, 0), spalt=.5):
    """Bein aus einzelnen klobigen Bloecken entlang [(x, y, z, rx, ry)]; jeder Block eigener Ton und vorne/aussen eine Platte."""
    for i, (a, b) in enumerate(zip(P_, P_[1:])):
        A, B = V(a[:3]), V(b[:3]); u = (B - A).normalized(); g = min(4, (B - A).length * .2); f = lambda t: A.lerp(B, t); L = (B - A).length; t0, t1 = g / L, 1 - g / L; m = lambda t, k: (*f(t), (a[3] + (b[3] - a[3]) * t) * k, (a[4] + (b[4] - a[4]) * t) * k)
        pk._limb0(q, [m(-.04, .9), m(t0, 1), m(t1, 1), m(1.04, .9)], M[keys[i % len(keys)]], .24, up)
@_gr
def band(q, P_, n, w, th, key):
    """Durchgehendes Zickzack-Band durch die Punkte P_ (px) mit Gehrung an den Knicken; Dicke th in Richtung n."""
    C = [V(p) for p in P_]; N = V(n).normalized(); R = []
    for i, c in enumerate(C):
        a = (C[i] - C[i - 1]).normalized() if i else None; b = (C[i + 1] - C[i]).normalized() if i < len(C) - 1 else None; t = ((a or b) + (b or a)).normalized(); s = t.cross(N).normalized(); k = 1 / max(.6, t.dot(a or b)); e = .35 if i in (0, len(C) - 1) else 1
        R.append([p3(*(c + s * (x * w / 2 * k * e) + N * z)) for x, z in ((-1, -th), (-1, 0), (-.7, th * .4), (.7, th * .4), (1, 0), (1, -th))])
    schal(q, R, lambda i, j: key)
def naht(q, H, view, P_, w, n, th=3.5, hoch=.8):
    """Glutnaht ueber Platten hinweg: folgt der Flaeche in kurzen Schritten (Hoehe geglaettet), dadurch nie halb verdeckt."""
    N = V(n).normalized(); S = []
    for a, b in zip(P_, P_[1:]): k = max(1, round(math.dist(a, b) / 9)); S += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    D = []
    for u, z in S + [P_[-1]]:
        c = H(view, u, z)
        if not c: continue
        T = [H(view, u + du, z + dz) for du in (-3, 0, 3) for dz in (-3, 0, 3)]; D.append((c[0], max(t[0].dot(N) for t in T if t)))
    if len(D) < 2: return
    h = [d[1] for d in D]; h = [max(h[i], (h[max(i - 1, 0)] + h[min(i + 1, len(h) - 1)]) / 2) for i in range(len(h))]; D = [c + N * (e - c.dot(N) + hoch) for (c, _), e in zip(D, h)]
    band(q, D, N, w * 1.8, th, "la_l"); band(q, [d + N * 1.2 for d in D], N, w, th, "lv_l")
