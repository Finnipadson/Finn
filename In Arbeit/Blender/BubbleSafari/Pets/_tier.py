"""Tierbau: kurze Bausteine fuer die Welt-Pets (Hase ... Echse) auf Basis von _petkit. Koordinaten = px der Vorlage, Kopf zeigt nach -y."""
import math, random
import _petkit as pk
from _petkit import p3, V, M, part
import contextlib, itertools
_G = [0]
@contextlib.contextmanager
def grp(q):
    """Alles, was im Block gebaut wird, bleibt bei der Passform als Ganzes zusammen (Auge, Ohr, Blume, Glocke, Schnauze)."""
    bm = q.bm; bm.verts.layers.int.get("gruppe") or bm.verts.layers.int.new("gruppe"); n = len(bm.verts); _G[0] += 1; g = _G[0]
    yield
    L = bm.verts.layers.int.get("gruppe"); h = bm.verts.layers.int.get("haut")
    for v in itertools.islice(bm.verts, n, None):
        v[L] = g
        if h: v[h] = 0
def _gr(f):
    import functools
    @functools.wraps(f)
    def w(q, *a, **k):
        with grp(q): return f(q, *a, **k)
    return w
def haft(q, p, n, lim=28):
    """Punkt auf die gebaute Oberflaeche ziehen (Strahl von aussen entlang -n)."""
    N = V(n).normalized(); h = pk.hit(q, tuple(V(p) + N * 60), tuple(-N)); return V(h[0]) if h and (V(h[0]) - V(p)).length < lim else V(p)
def LR(s): return "L" if s > 0 else "R"
def y_side(u, x=0, az=70): return (u - x * math.cos(math.radians(az))) / math.sin(math.radians(az))
def bein(s, vorn, P_, mat, fuss, eltern="Body", piv=None, ex=.68, top=None, kissen=None):
    """Bein aus Reihen P_ = [(z, y, x, ry, rx), ...] von unten nach oben; fuss = (n, w, L, h, zehenfarben, kralle, kl)."""
    a, z0 = P_[-1], P_[0]; q, d = part(f"Leg{'F' if vorn else 'B'}{LR(s)}", piv or (s * a[2], a[1], a[0] - 4), eltern)
    pk.zbody(q, tuple((z, y - ry, y + ry, rx, s * x) for z, y, x, ry, rx in P_), mat, n=12, ex=ex, seed=3 + s + 2 * vorn, top=top)
    with grp(q): _fuss(q, s, (P_[0][2], P_[0][1], P_[0][3]), fuss, kissen)
    return q, d
def _fuss(q, s, xy, fuss, kissen):
    n, w, L, h, keys, kr, kl = (tuple(fuss) + (None, 6))[:7] if len(fuss) < 7 else fuss; x, y, ry = xy; W = n * w * .56
    pk._pillow0(q, (s * x, y, h / 2), (W, ry + 1, h / 2), M[kissen or keys[-1]], ch=.2, taper=.94); pk.zehen(q, s * x, y - ry + 5, h / 2 + .5, n, w, L, h, keys, kr, kl, .06)
def blick(q, s, x, z, w, h, sl=3.0, seit=.55, cols=("rimm", "yel", "eye", "shine"), braue="brow", bt=7, bd=6, pup=(-.74, .16), hoch=0, glanz=True, y=None, rand=1.6, nz=0.05, yel2=None, offen=1.0, vor=0.0):
    """Strenges Auge auf der Kopfkante: Trapez, innen tiefer als aussen, Pupille zur Nase hin, Braue als schraeger Block darueber.
    x, z Mitte (Front), w/h halbe Masse, sl = Schraege, seit = Drehung zur Seite."""
    n = V((s * seit, -1, nz)).normalized(); r = pk.auf(q, "front", s * x, z); Y = y if y is not None else r[0][1]; C = V((s * x, Y, z)) + n * vor; a_ = V((s, 0, 0)); a_ = (a_ - n * a_.dot(n)).normalized(); u = n.cross(a_); u = u if u.z > 0 else -u
    E = lambda a, b, e: p3(*(C + a_ * a + u * b + n * e))
    def pl(P_, e0, e1, key, k=.94): c = V((sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_), 0)); pk.bp.loft(q, [[E(a, b, e0) for a, b in P_], [E(c.x + (a - c.x) * k, c.y + (b - c.y) * k, e1) for a, b in P_]], M[key])
    R = rand; top = lambda a: h * offen + sl * a / w
    ec = w * .3; F = lambda g: [(-w - g, -h + ec), (-w + ec, -h - g), (w - ec, -h - g), (w + g, -h + ec), (w + g, top(w) + g), (-w - g, top(-w) + g)]
    pl(F(R), -6, 1, cols[0], 1); pl(F(0), 0, 2.4, cols[1])
    if yel2: pl([(-w, -h), (w, -h), (w, -h * .45), (-w, -h * .45)], 0, 2.7, yel2)
    if pup: a0, a1 = pup[0] * w, pup[1] * w; g = (a1 - a0) * .26; b0, b1, t0, t1 = -h * .9, -h * .9, top(a0) - .5, top(a1) - .5; pl([(a0, b0 + g), (a0 + g, b0), (a1 - g, b1), (a1, b1 + g), (a1, t1 - g), (a1 - g, t1), (a0 + g, t0), (a0, t0 - g)], 0, 3.8, cols[2], .97)
    if glanz and pup: a0 = (pup[0] + pup[1]) / 2 * w; g = max(1.2, w * .16); pl([(a0 - g - .5, h * .18), (a0 + g - .5, h * .18), (a0 + g - .5, h * .18 + 2 * g), (a0 - g - .5, h * .18 + 2 * g)], 0, 5, cols[3])
    if braue:
        A = (-w * 1.35, top(-w) + .3 + hoch); B = (w * 1.3, top(w) + 1.2 + hoch); k = [(A[0], A[1]), (B[0], B[1]), (B[0] - 1, B[1] + bt * .75), (A[0] + 1, A[1] + bt)]
        pk.bp.loft(q, [[E(a, b, -5) for a, b in k], [E(a, b, bd) for a, b in k], [E(a * .97, b + .6, bd + 1.4) for a, b in k]], M[braue])
    return E
def kulleraugen(q, s, x, z, w, h, seit=.3, weiss=True, lid=None, wimper=True, y=None):
    """Suesses, hohes dunkles Auge: weisse Aussenkante, brauner Unterrand, 2 Glanzpunkte, Lidstrich/Wimpern."""
    n = V((s * seit, -1, .02)).normalized(); r = pk.auf(q, "front", s * x, z); Y = y if y is not None else r[0][1]; C = V((s * x, Y, z)); a_ = (V((s, 0, 0)) - n * (n.x * s)).normalized(); u = n.cross(a_); u = u if u.z > 0 else -u
    E = lambda a, b, e: p3(*(C + a_ * a + u * b + n * e)); c = .4
    def pl(cx, cz, ax, az, e0, e1, key): O = [(-1 + c, -1), (1 - c, -1), (1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c), (-1, -1 + c)]; pk.bp.loft(q, [[E(cx + i * ax, cz + j * az, e0) for i, j in O], [E(cx + i * ax * .96, cz + j * az * .96, e1) for i, j in O]], M[key])
    pl(0, 0, w + 1.1, h + 1.1, -5, 1, "wim"); 
    if weiss: pl(w * .15, -h * .05, w * .92, h * .9, 0, 1.6, "eyew")
    pl(-w * .16, 0, w * .8, h * .98, 0, 2.6, "eye"); pl(-w * .12, -h * .62, w * .6, h * .26, 0, 3.0, "iris"); g = -1 if s > 0 else 1; m = -w * .12
    pl(m + g * w * .3, h * .42, w * .26, h * .2, 0, 4.2, "shine"); pl(m - g * w * .3, h * .3, w * .11, h * .09, 0, 4.0, "shine"); pl(m + g * w * .28, -h * .5, w * .1, h * .08, 0, 4.0, "shine")
    if wimper:
        for a, b, a1, b1, t in ((-w * .9, h * .95, w * .5, h * 1.12, 2.0), (w * .5, h * 1.12, w * 1.15, h * .8, 2.0), (w * .9, h, w * 1.6, h * 1.18, 1.5), (w * 1.1, h * .7, w * 1.65, h * .8, 1.3)): pk._limb0(q, [(*(E(a, b, 2) * 100), t), (*(E(a1, b1, 2.5) * 100), t * .7)], M["wim"], .25, tuple(n))
    if lid:
        k = [(-w * 1.15, h * 1.12), (w * 1.05, h * 1.2), (w * 1.05, h * 1.2 + 7), (-w * 1.15, h * 1.12 + 7)]; pk.bp.loft(q, [[E(a, b, -4) for a, b in k], [E(a, b, 4) for a, b in k]], M[lid])
def backen(q, s, P_, keys, L=22, w=13, d=(.4, .75, -.3), n=(1, -.5, .1), th=6, tip=.12):
    """Fellspitzen seitlich am Kopf: P_ = [(x, y, z), ...]."""
    for k, (x, y, z) in enumerate(P_): a = V((s * x, y, z)); f = V((s * d[0], d[1], d[2] + (k % 3 - 1) * .08)).normalized(); pk.feder(q, a, a + f * L * (.88 + .12 * (k * 7 % 3)), (s * n[0], n[1], n[2]), w, (keys[k % len(keys)],), th, tip)
def rundohr(s, c, n, rx, rz, th, rand, innen, up=(0, 0, 1), rb=.24, spitze=None, eltern="Head", piv=None, m=16, verlauf=False):
    """Rundes Ohr: Ring aus einzelnen Bloecken + Innenflaeche aus Bloecken; spitze = Farben fuer die oberen Randbloecke (Kristall)."""
    q, d = part(f"Ear{LR(s)}", piv or (c[0], c[1], c[2] - rz * .9), eltern); nn, u, sd = pk.frame(n, up); C = p3(*c); rnd = random.Random(5); Q = lambda a, b, e: C + sd * (a / 100) + u * (b / 100) + nn * (e / 100)
    for k in range(m):
        t0, t1 = [2 * math.pi * (k + e) / m for e in (.03, .97)]; ri = 1 - rb; f = lambda t, r: (math.cos(t) * rx * r, math.sin(t) * rz * r); j = rnd.uniform(.97, 1.05); O = [f(t0, ri), f(t1, ri), f(t1, j), f(t0, j)]; tm = math.sin((t0 + t1) / 2)
        key = (spitze if spitze and tm > .55 else rand)[rnd.randrange(len(spitze if spitze and tm > .55 else rand))]; pk.bp.hexa(q, [Q(a, b, -th / 2) for a, b in O], [Q(a * .985, b * .985, th / 2 + rnd.uniform(0, 1.5)) for a, b in O], pk.nuance(M[key], rnd.random()))
    g = 10; N = lambda a, b: (a / (rx * (1 - rb))) ** 2 + (b / (rz * (1 - rb))) ** 2
    pk.disc(q, tuple(C * 100 - nn * 1), tuple(nn), rx * (1 - rb) * 1.06, th * .7, M[innen[0]], up, 16, rz / rx)
    pk.disc(q, tuple(C * 100 - nn * th * .42), tuple(nn), rx * (1 - rb) * 1.08, th * .5, M[rand[0]], up, 16, rz / rx)
    for i in range(-6, 7):
        for k in range(-7, 8):
            a, b = (i + .5 * (k % 2)) * g, k * g
            if N(abs(a) + g * .4, abs(b) + g * .4) < 1.12: kk = (innen[2] if b < -rz * .22 + (i % 3) * 3 else innen[1]) if verlauf else (innen[1] if N(a, b) > .45 else innen[2]); pk.box(q, Q(a, b, th * .3), sd, u, nn, g * .485 / 100, g * .485 / 100, rnd.uniform(1.6, 2.3) / 100, M[kk])
    return q, d
def kri(q, p, d, h, r, keys=("cy_l", "cy", "cy_d", "cy"), w=.42): pk.bp.gem(q, p3(*p), V(d), r / 100, h / 100, [M[k] for k in keys], waist=w)
CY = ("cy_l", "cy", "cy_d", "cy"); PU = ("pu_l", "pu", "pu_d", "pu"); PI = ("pi_l", "pi", "pi_d", "pi"); EIS = ("ice_l", "ice", "ice_d", "ice")
def moos(q, P_, seed=1):
    """Mooswuerfel: P_ = [(view, u, z, w, h[, dicke])]."""
    for k, t in enumerate(P_): v, u, z, w, h = t[:5]; pk.fleck(q, v, u, z, w, h, ("mo", "mo_l", "mo_d")[(k * 7 + seed) % 3], t[5] if len(t) > 5 else 5, ch=.1)
def spross(q, x, y, z, h=16, r=9, key=("mo", "mo_l")):
    """Kleiner Sproessling: Stiel + zwei Blattbloecke (Sumpf-Tiere)."""
    pk._limb0(q, [(x, y, z, 2.6), (x + 1, y, z + h, 2.4)], M[key[0]], .1); pk.quader(q, x - r * .95, x + r * .6, y - 5, y + 5, z + h - 2, z + h + 5, key[1]); pk.quader(q, x - r * .2, x + r * 1.2, y - 4, y + 4, z + h + 3, z + h + 9, key[0])
def pilz(q, p, n, h, r, seed=1, dots=6): pk.toadstool(q, p, n, h, r, seed, dots=dots)
def efeu(q, P_, r=11, seed=1, mats=None):
    """Efeublaetter: P_ = [(punkt, normale, richtung)] - je 3 kurze Zacken, breit und stumpf (Pilzwald)."""
    rnd = random.Random(seed); mm = mats or pk.LF
    for p, n, d in P_:
        n, d = V(n).normalized(), V(d).normalized(); d = d - n * d.dot(n); d = d.normalized() if d.length > .01 else V((0, 0, -1)); s = d.cross(n); k = mm[rnd.randrange(len(mm))]; R = r * rnd.uniform(.85, 1.2); a = V(p) + n * rnd.uniform(1, 3.5)
        for e, l in ((0, 1.25), (.95, .85), (-.95, .85)): dd = (d + s * e + n * .22).normalized(); pk.leaf(q, p3(*(a - dd * R * .2)), p3(*(a + dd * R * l)), n, R * .95, k, 3.6, 2.2, .45, .75, .12)
def efeufeld(q, view, us, zs, seed=1, r=11, flow=(0, .3, -1), skip=None, jit=3, mats=None, tgt=None):
    rnd = random.Random(seed); P_ = []
    for i, z in enumerate(zs):
        for u in us:
            uu, zz = u + rnd.uniform(-jit, jit) + (3 if i % 2 else -3), z + rnd.uniform(-jit, jit)
            if skip and skip(uu, zz): continue
            h = pk.auf(q, view, uu, zz)
            if h: P_.append((h[0], h[1], V(flow) + V((h[1][0] * .6, h[1][1] * .4, 0))))
    efeu(tgt or q, P_, r, seed, mats)
def blume(q, p, n, r, kind="pink", seed=0, blatt=2):
    N = V(n).normalized(); _, u, sd = pk.frame(N); r *= 1.22; p = haft(q, p, n) + N * 1.5; pk.flower(q, tuple(V(p) + N * 2), tuple(N), r, kind, seed)
    for k in range(blatt): a = seed * 1.7 + k * 6.28 / max(blatt, 1) + .5; d = sd * math.cos(a) + u * math.sin(a); pk.laub(q, [(tuple(V(p) + d * r * .55), tuple(N), tuple(d))], (r * .9, r * 1.15), (r * .6, r * .75), k + int(r))
def ranke(q, pts, blumen=(), seed=1, r=(10, 14), w=(7, 9), step=9, breit=6):
    """Blattranke entlang einer Linie [(p, n)]: abwechselnd links/rechts; blumen = [(index_anteil, art, r)]."""
    P_ = []; rnd = random.Random(seed)
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        m = max(1, round(math.dist(a, b) / step)); P_ += [(V(a).lerp(V(b), k / m), V(na).lerp(V(nb), k / m).normalized(), (V(b) - V(a)).normalized()) for k in range(m)]
    P_.append((V(pts[-1][0]), V(pts[-1][1]).normalized(), P_[-1][2]))
    P_ = [(haft(q, p, n), n, t) for p, n, t in P_]
    for k, (p, n, t) in enumerate(P_):
        sd = t.cross(n) * (1 if k % 2 else -1); pk.laub(q, [(tuple(p + sd * rnd.uniform(0, breit)), tuple(n), tuple(sd * .9 + t * rnd.uniform(-.8, .8)))], [v * 1.18 for v in r], [v * 1.18 for v in w], seed + k)
    for f, art, rr in blumen: p, n, _ = P_[min(len(P_) - 1, round(f * (len(P_) - 1)))]; _blu(q, tuple(p + n * 4), tuple(n), rr * 1.22, art, f * 9)
def _blu(q, *a): 
    with grp(q): pk.flower(q, *a)
def ring(cx, cy, z, rx, ry, a0=0, a1=360, m=16, dz=None, ny=0.2):
    """Kranzlinie um Hals/Kopf: [(p, n)]; a = 0 links, 90 hinten, 270 vorne; dz(a) Hoehenaenderung."""
    return [((cx + math.cos(t) * rx, cy + math.sin(t) * ry, z + (dz(math.degrees(t)) if dz else 0)), (math.cos(t), math.sin(t), ny)) for t in [math.radians(a0 + (a1 - a0) * k / m) for k in range(m + 1)]]
def wolle(q, view, us, zs, r=(8, 11), keys=("wool", "wool_l", "wool_d"), seed=1, jit=2.5, skip=None, raus=2.5):
    """Wollbloecke auf der Oberflaeche (Lamm, Puschelschwanz)."""
    rnd = random.Random(seed); H = []
    for i, z in enumerate(zs):
        for u in us:
            uu, zz = u + rnd.uniform(-jit, jit) + (3 if i % 2 else -3), z + rnd.uniform(-jit, jit)
            if skip and skip(uu, zz): continue
            h = pk.auf(q, view, uu, zz)
            if h: H.append(h)
    for p, n in H: k = keys[rnd.randrange(len(keys))]; R = rnd.uniform(*r); pk._pillow0(q, tuple(V(p) + V(n) * rnd.uniform(0, raus)), (R, R * .55, R * rnd.uniform(.85, 1.1)), M[k], n, (0, 0, 1) if abs(n[2]) < .85 else (0, 1, 0), .22, .86)
def saum(q, view, P_, w, keys, L=16, d=(0, 0, -1), th=5, tip=.3):
    """Fellzacken an festen Punkten [(u, z)] der Oberflaeche, Richtung d."""
    for k, (u, z) in enumerate(P_):
        h = pk.auf(q, view, u, z)
        if h: a = V(h[0]) + V(h[1]) * 1.5; dd = V(d); dd = dd - V(h[1]) * dd.dot(V(h[1])); pk.feder(q, tuple(a), tuple(a + dd.normalized() * L * (.85 + .3 * (k * 5 % 3) / 2)), h[1], w, (keys[k % len(keys)],), th, tip)
def start(name): pk.fein(dichte=12)

blick, kulleraugen, blume, spross, pilz = [_gr(f) for f in (blick, kulleraugen, blume, spross, pilz)]; ohr = _gr(pk.ohr)
def kt(q, a, b, r, keys=CY, w=.42): kri(q, a, V(b) - V(a), (V(b) - V(a)).length, r, keys, w)
def feld(q, A, B0, B1, tief, reihen, spalten, farben, dick=1.6):
    """Flughaut: Platten zwischen zwei Strahlen A->B0 und A->B1, Unterkante um `tief` nach oben gebogen; farben innen -> aussen."""
    A, B0, B1 = V(A), V(B0), V(B1)
    def F(u, v): e = B0.lerp(B1, v); e = e.lerp(A, tief * math.sin(math.pi * v)); return A.lerp(e, .06 + .94 * u) + V((0, 3 * math.sin(math.pi * v), 0))
    for i in range(reihen):
        for j in range(spalten):
            u0, u1, v0, v1 = i / reihen, (i + .975) / reihen, (j + .012) / spalten, (j + .988) / spalten; c = [F(u0, v0), F(u0, v1), F(u1, v1), F(u1, v0)]; n = (c[2] - c[0]).cross(c[3] - c[1]); n = n.normalized() * (dick + ((i * 3 + j * 5) % 3) * .7)
            pk.bp.hexa(q, [p3(*(p - n)) for p in c], [p3(*(p + n)) for p in c], M[farben[min(len(farben) - 1, max(0, i + (j * 7 + i * 3) % 3 - 1))]])
def strahl(q, P_, r0, r1, keys, step=15, spitze=None):
    """Fluegelknochen: Kette einzelner Bloecke entlang P_; spitze = Farbe der letzten Bloecke."""
    L = [math.dist(a, b) for a, b in zip(P_, P_[1:])]; T_ = sum(L); g = 0
    for (a, b, l) in zip(P_, P_[1:], L):
        m = max(1, round(l / step))
        for k in range(m):
            p, e = V(a).lerp(V(b), k / m), V(a).lerp(V(b), (k + .95) / m); t = (g + l * k / m) / T_; r = r0 + (r1 - r0) * t; pk._limb0(q, [(*p, r), (*e, r * .95)], M[spitze if spitze and t > .84 else keys[k % len(keys)]], .22, (0, 1, .1))
        g += l
def platte(q, P_, y, th, key, inset=.86, dy=0):
    """Vieleck-Platte (x, z) auf der Flaeche y(x, z), beidseitig mit Facettenrand."""
    cx, cz = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_); S_ = lambda f, e: [p3(cx + (a - cx) * f, y(cx + (a - cx) * f, cz + (b - cz) * f) + e + dy, cz + (b - cz) * f) for a, b in P_]
    pk.bp.loft(q, [S_(inset, -th), S_(.985, -th * .45), S_(.985, th * .45), S_(inset, th)], M[key])
def klarauge(q, s, x, z, w, h, seit=.3, y=None, lid=None):
    """Grosses freundliches Auge mit farbiger Iris: Wimpernrand, Weiss, Iris hell/dunkel, Pupille, 2 Glanzpunkte."""
    n = V((s * seit, -1, .02)).normalized(); r = pk.auf(q, "front", s * x, z); C = V((s * x, y if y is not None else r[0][1], z)); a_ = (V((s, 0, 0)) - n * (n.x * s)).normalized(); u = n.cross(a_); u = u if u.z > 0 else -u
    E = lambda a, b, e: p3(*(C + a_ * a + u * b + n * e)); c = .4; O = [(-1 + c, -1), (1 - c, -1), (1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c), (-1, -1 + c)]
    pl = lambda cx, cz, ax, az, e0, e1, key: pk.bp.loft(q, [[E(cx + i * ax, cz + j * az, e0) for i, j in O], [E(cx + i * ax * .96, cz + j * az * .96, e1) for i, j in O]], M[key])
    pl(0, h * .1, w + 1.4, h + 1.2, -5, 1, "wim"); pl(0, -h * .04, w * .98, h * .94, 0, 1.6, "eyew"); m = -w * .16; pl(m, -h * .02, w * .72, h * .9, 0, 2.4, "iris_d"); pl(m, -h * .32, w * .6, h * .5, 0, 2.9, "iris"); pl(m, h * .08, w * .38, h * .52, 0, 3.4, "eye"); g = -1 if s > 0 else 1
    pl(m + g * w * .2, h * .42, w * .22, h * .2, 0, 4.4, "shine"); pl(m - g * w * .28, -h * .45, w * .11, h * .1, 0, 4.2, "shine")
    for a, b, a1, b1, t in ((-w * .9, h * 1.05, w * .6, h * 1.25, 2.2), (w * .5, h * 1.2, w * 1.2, h * .9, 2.2), (w * .9, h * 1.1, w * 1.65, h * 1.3, 1.6)): pk._limb0(q, [(*(E(a, b, 2) * 100), t), (*(E(a1, b1, 2.5) * 100), t * .7)], M["wim"], .25, tuple(n))
    if lid: k = [(-w * 1.15, h * 1.3), (w * 1.1, h * 1.4), (w * 1.1, h * 1.4 + 7), (-w * 1.15, h * 1.3 + 7)]; pk.bp.loft(q, [[E(a, b, -4) for a, b in k], [E(a, b, 4) for a, b in k]], M[lid])
def rose(q, c, n, r, seed=0.0, blatt=((-1, -.5), (1, -.5))):
    """Kantige Rose: Kelch, 5 Aussenblaetter, 2 gedrehte Lagen, Knospe (Farben pink, pink2, pink_l, pink_d)."""
    N, u, sd = pk.frame(n); C = V(c); R = r
    with grp(q):
        pk.disc(q, tuple(C), tuple(N), R * .7, R * .5, M["pink_d"], (0, 0, 1), 10)
        for lage, (cnt, rr, hh, el, w, key) in enumerate(((5, .62, .22, .55, .42, ("pink", "pink2")), (5, .36, .5, .8, .3, ("pink_l", "pink")), (3, .16, .72, .92, .2, ("pink2", "pink_l")))):
            for i in range(cnt):
                a = seed + lage * .6 + 6.283 * i / cnt; ps = sd * math.cos(a) + u * math.sin(a); pu = u * math.cos(a) - sd * math.sin(a); pn = (N * el + ps * (1 - el * .6)).normalized(); up_ = (ps - pn * pn.dot(ps)).normalized(); pk.box(q, p3(*(C + ps * R * rr + N * R * hh)), pu, up_, pn, R * w / 100, R * (.34 - lage * .06) / 100, R * .11 / 100, M[key[i % 2]], .78)
        pk.disc(q, tuple(C + N * R * .8), tuple(N), R * .16, R * .3, M["pink_d"], (0, 0, 1), 6)
    for k, (a, b) in enumerate(blatt): d = (sd * a + u * b).normalized(); pk.laub(q, [(tuple(C + d * R * .7 - N * 1), tuple(N), tuple(d))], (R * .95, R * 1.1), (R * .62, R * .7), k + int(r))
def raute(q, p, n, w, h, gem=("tk_l", "tk", "tk_d", "tk"), rim=("gold", "gold2"), up=(0, 0, 1), rand=.3, th=4, haften=True):
    """Gefasster Rauten-Edelstein (halbe Breite w, halbe Hoehe h): Goldrahmen aus 4 Balken + vierseitiger Stein."""
    N, u, sd = pk.frame(n, V(up)); C = haft(q, p, n) if haften else V(p); E = [(0, h), (w, 0), (0, -h), (-w, 0)]; Q = lambda a, b, e: p3(*(C + sd * a + u * b + N * e)); f = 1 - rand
    with grp(q):
        pk.bp.loft(q, [[Q(a * .97, b * .97, -th * 1.6) for a, b in E], [Q(a * .97, b * .97, th * .3) for a, b in E]], M["rahm"])
        for k in range(4):
            (a, b), (c, d) = E[k], E[(k + 1) % 4]; pk.bp.hexa(q, [Q(a, b, -th), Q(c, d, -th), Q(c * f, d * f, -th), Q(a * f, b * f, -th)], [Q(a * .96, b * .96, th), Q(c * .96, d * .96, th), Q(c * f * 1.08, d * f * 1.08, th * 1.15), Q(a * f * 1.08, b * f * 1.08, th * 1.15)], M[rim[k % 2]])
        g = f * .92; S_ = Q(0, 0, th * 2.1)
        for k in range(4): (a, b), (c, d) = E[k], E[(k + 1) % 4]; e = S_ - Q(0, 0, 0); pk.bp.hexa(q, [Q(a * g, b * g, th * .3), Q(c * g, d * g, th * .3), Q(c * g * .5, d * g * .5, -1), Q(a * g * .5, b * g * .5, -1)], [Q(a * .06, b * .06, th * 2.1), Q(c * .06, d * .06, th * 2.1), Q(0, 0, th * 1.4), Q(0, 0, th * 1.4)], M[gem[k]])
def reif(q, f, axis, m, lagen, a0=0, a1=360):
    """Reif aus Bloecken: f(a) -> Punkt, axis = Breitenrichtung; lagen = [(versatz, halbe Breite, halbe Dicke, farben)]."""
    X = V(axis).normalized()
    with grp(q):
        for k in range(m):
            t0, t1 = [a0 + (a1 - a0) * (k + e) / m for e in (0, 1)]; A, B, Mi = V(f(t0)), V(f(t1)), V(f((t0 + t1) / 2)); T_ = (B - A); L = T_.length / 2; T_ = T_.normalized(); N = T_.cross(X).normalized(); c = V(f(0)).lerp(V(f(180)), .5); N = N if N.dot(Mi - c) > 0 else -N; ax = N.cross(T_)
            ax = ax if ax.dot(X) > 0 else -ax
            for off, hb, hd, keys in lagen: pk.box(q, p3(*(Mi + ax * off)), T_, ax, N, L * 1.03 / 100, hb / 100, hd / 100, M[keys[k % len(keys)]], .96)
def pranke(q, s, x, y, n, w, z=15, L=30, r=8, key="gold"):
    """Grosse gebogene Krallen vor den Zehen (y = Zehenspitze)."""
    for k in range(n):
        t = k - (n - 1) / 2; X = s * x + t * w * 1.14
        with grp(q): pk.bp.loft(q, [[p3(X + a * e, yy, zz + b * e) for a, b in ((0, 1), (.9, 0), (0, -1), (-.9, 0))] for yy, zz, e in ((y + L * .35, z + 3, r * .8), (y, z + 2, r), (y - L * .3, z - 3, r * .8), (y - L * .62, 2, .8))], M[key if k % 2 else key + "2"])
def spitz(q, a, b, n, w, cols, th=6, tip=None, breit=.42, tv=.74):
    """Spitze Fell-/Federplatte mit Mittelgrat: linke Haelfte cols[0], rechte cols[1] (leicht dunkler), Spitze optional in Farbe(n) tip."""
    A, B = p3(*a), p3(*b); u = B - A; n = V(n); n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n * (th / 100)
    W = lambda x: .68 + .32 * x / breit if x < breit else 1 - .97 * (x - breit) / (1 - breit); X = [0, breit] + ([tv] if tip else []) + [1]
    for sd in (1, -1):
        R = [[A + u * x + s * sd * W(x) - t * .5, A + u * x + s * sd * W(x) + t * .12, A + u * x + t * (.6 if x < 1 else .2), A + u * x - t * .5][::sd] for x in X]; c = cols[0 if sd > 0 else -1]
        for i, (r0, r1) in enumerate(zip(R, R[1:])): pk.bp.hexa(q, r0, r1, M[(tip[0 if sd > 0 else -1] if tip and i == len(X) - 2 else c)])
def fell(q, view, P_, w, keys, L=26, d=(0, -1), th=6):
    """Reihe spitzer Fellplatten auf der Oberflaeche: P_ = [(u, z)], d = Richtung in der Ansicht; die Spitze folgt der Flaeche. keys = [(hell, dunkel)]."""
    e = V((d[0], d[1], 0)).normalized()
    for k, (u, z) in enumerate(P_):
        h = pk.auf(q, view, u, z)
        if not h: continue
        l = L * (.88 + .24 * (k * 5 % 3) / 2); n = V(h[1]); a = V(h[0]) + n * 1; g = pk.auf(q, view, u + e.x * l, z + e.y * l); b = V(g[0]) + V(g[1]) * th * .7 if g else None
        if b is None or (b - a).length > l * 1.7: dd = {"front": V((e.x, 0, e.y)), "back": V((e.x, 0, e.y)), "top": V((e.x, e.y, 0))}.get(view, V((0, e.x, e.y))); dd = (dd - n * dd.dot(n)).normalized(); b = a + dd * l + n * 2
        spitz(q, tuple(a), tuple(b), tuple(n), w, keys[k % len(keys)], th)
def pranke(q, s, x, y, n, w, z=15, L=30, r=8, key="gold"):
    """Grosse gebogene Krallen, die die Zehen vorne ganz bedecken (y = Zehenspitze)."""
    for k in range(n):
        t = k - (n - 1) / 2; X = s * x + t * w * 1.14
        with grp(q): pk.bp.loft(q, [[p3(X + a * e, yy + b * e * bz, zz + b * e * (1 - .5 * bz)) for a, b in ((0, 1), (.95, .1), (.5, -.8), (-.5, -.8), (-.95, .1))] for yy, zz, e, bz in ((y + L * .4, z + 9, r * .7, 0), (y + 1, z + 6, r * 1.05, -.4), (y - L * .27, z - 4, r * .85, -.9), (y - L * .4, 1.5, .7, -1))], lambda i: M[(key, key + "2", key + "3", key, key + "2")[i % 5]])
def mandel(q, s, x, y, z, rx, rz, dr, n=(.35, -1, .1), cols=("rimm", "glow", "hell"), rand=1.35, kern=.42):
    """Leuchtendes Mandelauge (spitz innen und aussen), dr = Schraege; dunkler Rand, Leuchtflaeche, heller Kern."""
    n = V((s * n[0], n[1], n[2])).normalized(); ax = V((s, 0, dr)); ax = (ax - n * ax.dot(n)).normalized(); u = n.cross(ax); u = u if u.z > 0 else -u
    with grp(q):
        for g, gz, e0, e1, key in ((rand, rand + .25, -4, 1.5, cols[0]), (1, 1, 0, 3.6, cols[1]), (kern, kern, 3, 4.8, cols[2])): pk.bp.loft(q, [[p3(*(V((s * x, y, z)) + ax * a * rx * g * k + u * b * rz * gz * k + n * e)) for a, b in ((-1, -.25), (-.3, -1), (.45, -.75), (1, .35), (.35, .95), (-.45, .7))] for e, k in ((e0, 1), (e1, .9))], M[key])
def katzenohr(q, a, b, n, w, d, aus, innen, form=((0, .78), (.3, 1), (1, .05)), rand=.24):
    """Spitzes Ohr aus klaren Flaechen: Rueckseite mit Grat, vorne Rahmen und eingelassene Innenflaeche in zwei Toenen."""
    A, B = p3(*a), p3(*b); u = B - A; n = V(n); n = (n - u * (n.dot(u) / u.dot(u))).normalized(); s = u.normalized().cross(n) * (w / 200); t = n / 100; X = [form[0]]
    for f0, f1 in zip(form, form[1:]): m = max(1, round((f1[0] - f0[0]) / .24)); X += [(f0[0] + (f1[0] - f0[0]) * i / m, f0[1] + (f1[1] - f0[1]) * i / m) for i in range(1, m + 1)]
    with grp(q):
        for sd in (1, -1):
            for i, ((x0, w0), (x1, w1)) in enumerate(zip(X, X[1:])):
                Q = lambda x, k, e: A + u * x + s * sd * k + t * e; k = max(0, 1 - rand / max(w0, .3)); k1 = max(0, 1 - rand / max(w1, .24)); D = lambda x: d * (1 - .75 * x)
                pk.bp.hexa(q, [Q(x0, 0, -D(x0)), Q(x0, w0, -2), Q(x0, w0 * .9, 1), Q(x0, 0, -1)][::sd], [Q(x1, 0, -D(x1)), Q(x1, w1, -2), Q(x1, w1 * .9, 1), Q(x1, 0, -1)][::sd], M[aus[(i + (sd > 0)) % 2]])
                pk.bp.hexa(q, [Q(x0, w0 * k, -1), Q(x0, w0 * 1.02, -1), Q(x0, w0 * .98, 4), Q(x0, w0 * k, 4)][::sd], [Q(x1, w1 * k1, -1), Q(x1, w1 * 1.02, -1), Q(x1, w1 * .98, 4), Q(x1, w1 * k1, 4)][::sd], M[aus[2 + (sd > 0)]])
                if x0 < .86: pk.bp.hexa(q, [Q(x0, 0, -3), Q(x0, w0 * k, -3), Q(x0, w0 * k, 1.5), Q(x0, 0, -.2)][::sd], [Q(x1, 0, -3), Q(x1, w1 * k1, -3), Q(x1, w1 * k1, 1.5), Q(x1, 0, -.2)][::sd], M[innen[(i + (sd > 0)) % len(innen)]])
