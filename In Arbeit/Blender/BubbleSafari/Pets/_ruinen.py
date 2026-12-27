"""Bausteine der Ruinen-Pets (Welt 11) auf _tiefsee/_winter/_gewitter/_grusel/_vulkan/_tier/_petkit: Steinplatten, Gold-Runen, Baender, Moos, Ketten.
Koordinaten = px der Vorlage (Scan .7), Kopf zeigt nach -y."""
from _tiefsee import *
from _vulkan import _gr
GOLD = dict(go="#EDB235", go_l="#FFD65C", go_d="#B97B1C", go_n="#7C4C10", rimm="#1E1A18", eye="#2A1A08", dot="#FFFFFF", tooth="#F6E8CC", zahn_d="#CDB88E", nase="#26211E",
            mo="#5E7A22", mo_l="#7A9630", mo_d="#43591A", gl="#FFBE1E", gl_l="#FFE25A", gl_d="#E08A10")
GOK = ("go", "go_l", "go_d")
def los(): start(); pk.fein(outline=.009, dichte=26)
def platten(q, view, L, th=4, s=1, ch=.16, taper=.86, haftung=1.0):
    """Steinbloecke auf der Haut: L = [(u, z, halbe Breite, halbe Hoehe, farbe[, drehung])]; erst alle Treffer sammeln, dann bauen."""
    H = Haut(q); B = []
    for t in L:
        for g in ((1, -1) if s == 2 else (s,)):
            r = H(view, t[0] * g if view in ("front", "back", "top") else t[0], t[1])
            if r: B.append((r, t, g))
    dv = V(pk.VIEW[view](0, 0)[1]) * -1
    for (p, n), t, g in B:
        up = V((0, 0, 1)) if view != "top" else V((0, 1, 0)); up = Matrix.Rotation(math.radians(t[5] * g) if len(t) > 5 else 0, 3, dv) @ up
        kissen(q, tuple(p), (t[2], th, t[3]), t[4], tuple(n * haftung + dv * (1 - haftung) if haftung < 1 else n), tuple(up), ch, taper)
def muffe(q, a, b, t0, t1, d, keys=GOK, up=(0, 1, 0), ch=.24, kipp=0, kq=0):
    """Band rund um ein Bein-Stueck a -> b [(x, y, z, rx, ry)] von Anteil t0 bis t1, d px dick; kipp/kq = Schraege quer/laengs (px)."""
    A, B = V(a[:3]), V(b[:3]); L = (B - A).length; u = (B - A) / L; U = V(up) if abs(u.dot(V(up))) < .9 else V((1, 0, 0)); _, w, s = pk.frame(u, U); dt = min(.25 * (t1 - t0), 2.5 / L)
    def ring(t, e):
        c = A.lerp(B, t); rx, ry = [a[i] + (b[i] - a[i]) * t + e for i in (3, 4)]
        return [p3(*(c + s * (x * rx) + w * (z * ry) + u * (kipp * x + kq * z))) for x, z in ((-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch), (-1, -1 + ch))]
    with grp(q): schal(q, [ring(t0, -4), ring(t0, d * .6), ring(t0 + dt, d), ring(t1 - dt, d), ring(t1, d * .6), ring(t1, -4)], lambda i, j: keys[1] if i in (1, 3) else keys[j % 2] if i == 2 else keys[2])
def eckband(q, P_, n, w, th, keys=GOK, zu=False, tief=1.0):
    """Kantige Leiste mit Gehrung durch P_ (px), Normale n (Vektor oder Liste je Punkt); keys = (oben, Fase, Seite)."""
    C = [V(p) for p in P_]; m = len(C); R = []
    for i, c in enumerate(C):
        N = V(n[i] if isinstance(n, list) else n).normalized(); a = (c - C[i - 1]) if i or zu else None; b = (C[(i + 1) % m] - c) if i < m - 1 or zu else None
        a = a.normalized() if a else None; b = b.normalized() if b else None; t = ((a or b) + (b or a)).normalized(); s = t.cross(N).normalized(); k = 1 / max(.55, t.dot(a or b))
        R.append([p3(*(c + s * (x * w / 2 * k) + N * (z * th))) for x, z in ((-1, -tief), (-1, .6), (-.72, 1), (.72, 1), (1, .6), (1, -tief))])
    if zu: R.append(R[0])
    schal(q, R, lambda i, j: keys[0] if j == 2 else keys[1] if j in (1, 3) else keys[2])
QUAD = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
SPIR = [(-1, .42), (-1, 1), (1, 1), (1, -1), (-1, -1), (-1, -.2), (-.3, -.2), (.33, -.2), (.33, .33), (-.3, .33)]
def rune(q, c, n, up, w, h, art="spirale", th=5, sp=1, dicke=.27, grund="go_n", keys=GOK, kern=None, ecken=None, tief=8, rand=1.0, scher=0.0, k=1.0, auf=True):
    """Gold-Runenplatte (halbe Masse w, h): dunkler Grund, darauf Rahmen/Spirale. art = spirale | ring | vieleck (ecken = Umriss [-1..1]); sp = -1 spiegelt; kern = Farbe des Mittelblocks."""
    N = V(n).normalized(); _, u, sd = pk.frame(N, V(up)); C = V(c); bw = dicke * 2 * min(w, h) * .62; F = lambda a, b, e: C + sd * ((a * w + scher * b * h) * sp) + u * (b * h) + N * e; E = ecken or QUAD
    if auf:                                                                        # Platte liegt auf der hoechsten Stelle der Haut darunter, nie versenkt
        L = [(V(r[0]) - C).dot(N) for a in (-.85, 0, .85) for b in (-.85, 0, .85) for r in [pk.hit(q, tuple(F(a, b, 45)), tuple(-N))] if r]
        if L: L.sort(); C = C + N * (max(-14, min(26, L[-1])) - .5); tief = max(tief, L[-1] - L[0] + 4 if L[-1] - L[0] < 26 else 26)
    with grp(q):
        ca, cb = sum(p[0] for p in E) / len(E), sum(p[1] for p in E) / len(E); R = lambda f, e: [p3(*F(ca + (a - ca) * f, cb + (b - cb) * f, e)) for a, b in E]
        schal(q, [R(1, -tief), R(1, 0), R(.96, 1.2)], lambda i, j: keys[2] if i == 0 else grund); f = 1 - bw / 2 / min(w, h) * .96
        if art == "ring": eckband(q, [F(a * f, b * f, 1) for a, b in E], N, bw, th, keys, True)
        elif art == "vieleck":                                                     # Rahmen + Spirale, die der Vieleckform folgt
            eckband(q, [F(ca + (a - ca) * f, cb + (b - cb) * f, 1) for a, b in E], N, bw, th, keys, True); m = len(E); S = []
            for i in range(m + 2): a, b = E[i % m]; g = f * (.56 - .085 * i); S.append(F(ca + (a - ca) * g, cb + (b - cb) * g, 1))
            eckband(q, S, N, bw * .8, th * .85, keys)
        else: eckband(q, [F(a * (f if abs(a) == 1 else 1) * k, b * (f if abs(b) == 1 else 1) * k, 1) for a, b in SPIR], N, bw, th, keys)
    if kern: kissen(q, tuple(F(ca, cb, 2)), (w * .3, th * .8, h * .3), kern, tuple(N), tuple(u), .12, .8)
def moosig(q, P_, r=(7, 10), seed=1, keys=("mo", "mo_l", "mo_d"), n=None, hoch=.7):
    """Moospolster: unregelmaessige, ueberlappende Klumpen an festen Punkten [(p[, normale])]."""
    rnd = random.Random(seed)
    for i, t in enumerate([t for t in P_ for _ in (0, 1)]):
        p, nn = (t if len(t) == 2 else (t, n or (0, 0, 1))); R = rnd.uniform(*r); N = V(nn).normalized(); up = (0, 0, 1) if abs(N.z) < .85 else (0, 1, 0)
        kissen(q, tuple(V(p) + N * rnd.uniform(-1, 3) + V([rnd.uniform(-.55, .55) * r[1] for _ in range(3)])), (R, R * hoch, R * rnd.uniform(.72, .95)), keys[(i + rnd.randrange(3)) % 3], tuple(N + V([rnd.uniform(-.2, .2) for _ in range(3)])), up, .4, .66)
def zug(P_, d):
    """Punkte im Abstand ~d auf einem Linienzug."""
    L = sum(math.dist(a, b) for a, b in zip(P_, P_[1:])); n = max(1, round(L / d)); return [tuple(weg(P_, i / n)) for i in range(n + 1)]
def mooszug(q, P_, n, d=9, r=(6.5, 9.5), seed=1, **k): moosig(q, [(p, n) for p in zug(P_, d)], r, seed, **k)
def goldkette(q, P_, n, L=17, w=12, th=4.4, keys=("go_l", "go", "go_d")):
    """Kette aus kantigen Gliedern entlang P_; jedes zweite Glied hochkant. n = Normale oder Liste je Punkt von P_."""
    S = sum(math.dist(a, b) for a, b in zip(P_, P_[1:])); m = max(2, round(S / (L - th * 1.15))); D = [weg(P_, i / m) for i in range(m + 1)]; o = th * .58
    for i, (a, b) in enumerate(zip(D, D[1:])):
        u = (b - a).normalized(); N = V(n[min(len(n) - 1, round(i / m * (len(n) - 1)))] if isinstance(n, list) else n); N = (N - u * N.dot(u)).normalized(); N = N if i % 2 == 0 else (N * .55 + u.cross(N) * .85); glied(q, tuple(a - u * o), tuple(b + u * o), tuple(N), w, th, keys)
@_gr
def spitzohr(q, a, b, n, w, d, unten, oben, innen, t0=.5, form=((0, .8), (.2, 1), (.5, .82), (.5, .92), (.86, .42), (1, .2)), rand=.3, tip=1.0):
    """Hohes Ohr: unten Koerperfarbe, ab t0 goldene Spitze, vorne eingelassene Innenflaeche. unten/oben = (hell, mittel, dunkel)."""
    A, B = V(a), V(b); u = (B - A); L = u.length; u.normalize(); N = V(n); N = (N - u * N.dot(u)).normalized(); s = u.cross(N); R = []
    for t, k in tuple(form) + ((form[-1][0] + .012, .02),):
        c = A + u * (L * t); W = w / 2 * k; D = d * (.45 + .55 * k); i = max(.0, W - rand * w / 2); f = 1 if t < .93 else .2
        R.append([p3(*(c + s * x + N * y)) for x, y in ((-W, D * .1), (-W * .5, -D), (W * .5, -D), (W, D * .1), (W * .86, D), (i, D), (i * .9, D * (1 - .8 * f)), (-i * .9, D * (1 - .8 * f)), (-i, D), (-W * .86, D))])
    def key(i, j):
        if j == 6: return innen
        K = oben if form[min(i, len(form) - 1)][0] >= t0 else unten; return K[2] if j in (1, 5, 7) else K[1] if j in (0, 2) else K[0]
    schal(q, R, key)
def blockbein(q, A, s, keys, p1, p2):
    """Steinbein: Bloecke + Deckplatten; A ohne Vorzeichen."""
    B = [(s * a[0], *a[1:]) for a in A]; saeule(q, B, pk.ton((keys[0], 5), (p1, 3), (keys[-1], 2)), keys[-1]); return B
def saeule(q, B, mat, unten, n=10, ex=.62, h=21):
    """Bein/Arm aus sauberen Steinlagen: B = [(x, y, z, rx, ry)] mit Vorzeichen, z monoton."""
    T = sorted((b[2], b[1] - b[4], b[1] + b[4], b[3], b[0]) for b in B); D = [T[0]]
    for a, b in zip(T, T[1:]):
        m = max(1, round((b[0] - a[0]) / h)); D += [tuple(u + (v - u) * i / m for u, v in zip(a, b)) for i in range(1, m + 1)]
    pk.zbody(q, D, mat, n=n, ex=ex, wide=(1, 1, 2), top=unten, bottom=unten); o = D[-1]; kissen(q, (o[4], (o[1] + o[2]) / 2, o[0]), (o[3] * .84, 5, (o[2] - o[1]) / 2 * .84), unten, (0, 0, 1), (0, 1, 0), .3, .8)
def streifenband(q, F, P_, w, h, key):
    """Band [(a, b)] auf Flaeche F(a, b, e) -> px, w = halbe Breite in a."""
    pk.bp.loft(q, [[p3(*F(a + x * w, b, e)) for x, e in ((-1, -4), (1, -4), (1, h * .6), (.7, h), (-.7, h), (-1, h * .6))] for a, b in P_], M[key])
def hautfest(F_): return pk._als_haut(F_)
