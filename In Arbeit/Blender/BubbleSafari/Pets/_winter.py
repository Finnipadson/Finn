"""Bausteine der Winterkugel-Pets auf _gewitter/_grusel/_vulkan/_tier/_petkit: Zuckerguss, Stiche, Ohrmuscheln, Baender. Koordinaten = px der Vorlage, Kopf zeigt nach -y."""
from _gewitter import *
from _tier import _gr
from mathutils import Matrix
@pk._als_haut
def guss(q, P_, w, th, key="gu", unten="gu_d"):
    """Runder Zuckerguss-Strang durch P_ = [(Punkt px, Normale)], Breite w, Dicke th; geht mit der Passform mit."""
    C = [V(p) for p, n in P_]; R = []
    for i, (c, (_, n)) in enumerate(zip(C, P_)):
        n = V(n).normalized(); a = (C[i] - C[i - 1]).normalized() if i else None; b = (C[i + 1] - C[i]).normalized() if i < len(C) - 1 else None; t = ((a or b) + (b or a)).normalized(); s = t.cross(n).normalized(); k = 1 / max(.62, abs(t.dot(a or b))); e = .72 if i in (0, len(C) - 1) else 1
        R.append([p3(*(c + s * (x * w / 2 * k * e) + n * (z * (th if z > 0 else 1)))) for x, z in ((-1, -2.5), (-1, .35), (-.62, .9 * e), (.62, .9 * e), (1, .35), (1, -2.5))])
    schal(q, R, lambda i, j: unten if j in (0, 4, 5) else key)
def fein_linie(P_, d=7):
    out = []
    for a, b in zip(P_, P_[1:]): k = max(1, round(math.dist(a, b) / d)); out += [tuple(p + (r - p) * i / k for p, r in zip(a, b)) for i in range(k)]
    return out + [tuple(P_[-1])]
def zickring(q, F, n, z, amp, w, th, a0=0, a1=360, d=7, keys=("gu", "gu_d")):
    """Zickzack-Guss rund um einen Koerper: F(winkel, hoehe) -> (Punkt, Normale); n Zacken von a0 bis a1."""
    K = [(a0 + (a1 - a0) * i / (2 * n), z + (amp if i % 2 else -amp)) for i in range(2 * n + 1)]; S = []
    for a, b in zip(K, K[1:]): k = 3; S += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    if a1 - a0 >= 360: S.append(S[1] if False else K[-1])
    else: S.append(K[-1])
    guss(q, [F(*p) for p in S], w, th, *keys)
def beinring(A, ex=.75):
    """F(winkel, z) auf einem Bein aus beinkette-Punkten A = [(x, y, z, rx, ry)]."""
    def F(a, z):
        p = next((tuple(u + (v - u) * (z - b_[2]) / (c_[2] - b_[2]) for u, v in zip(b_, c_)) for b_, c_ in zip(A, A[1:]) if min(b_[2], c_[2]) <= z <= max(b_[2], c_[2])), A[-1])
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); g = lambda v: math.copysign(abs(v) ** ex, v); return (p[0] + g(c) * p[3], p[1] + g(s) * p[4], z), (c, s, .1)
    return F
def stich(q, H, view, a, b, w=7, th=6, keys=("gu", "gu_d")):
    """Gerader Naht-Strich a -> b [(u, z)] auf der Haut."""
    N = V(pk.VIEW[view](0, 0)[1]) * -1; R = [H(view, *p) for p in fein_linie([a, b], 6)]; R = [r for r in R if r]
    h = sorted(r[0].dot(N) for r in R); R = [r for r in R if abs(r[0].dot(N) - h[len(h) // 2]) < 12]
    if len(R) < 2: return
    h = [r[0].dot(N) for r in R]; g = [h[0] + (h[-1] - h[0]) * i / (len(h) - 1) for i in range(len(h))]; m = max(0, max(x - y for x, y in zip(h, g))); g = [max(x, y + m * .6) for x, y in zip(h, g)]
    guss(q, [(r[0] + N * (y - r[0].dot(N)), N + r[1] * .3) for r, y in zip(R, g)], w, th, *keys)
@_gr
def ohrmuschel(q, o, a, n, P_, rand, d, keys):
    """Schalen-Ohr: Vieleck P_ = [(u, z)] in der Ebene (a, senkrecht) ab Punkt o, Rand `rand` breit, Dicke d; keys = (rand, rand hell, rand dunkel, innen)."""
    O, A, N = V(o), V(a).normalized(), V(n).normalized(); cu, cz = sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_); r = max(math.dist(p, (cu, cz)) for p in P_); k = 1 - rand / r
    F = lambda f, e: [p3(*(O + A * (cu + (u - cu) * f) + V((0, 0, cz + (z - cz) * f - O.z)) + N * e)) for u, z in P_]
    schal(q, [F(.8, -d), F(1, -d * .4), F(1, d * .3), F(.93, d * .6), F(k * 1.02, d * .6), F(k * .94, -d * .1), F(.06, -d * .25)], lambda i, j: (keys[2], keys[0], keys[1], keys[1] if j % 2 else keys[0], keys[2], keys[3])[min(i, 5)])
@pk._als_haut
def tuch(q, P_, d, keys, kante=None):
    """Band/Schleife: P_ = [(Mitte px, Breitenvektor px (halb), Normale)], Dicke d; keys = (aussen, innen, Kante) je Abschnitt abwechselnd hell."""
    R = []
    for t_ in P_:
        c, b, n = t_[:3]; d_ = d; d = t_[3] if len(t_) > 3 else d; c, b, n = V(c), V(b), V(n).normalized(); R.append([p3(*(c + b * x + n * (z * d))) for x, z in ((-1, 0), (-.92, .5), (0, .62), (.92, .5), (1, 0), (.92, -.5), (0, -.5), (-.92, -.5))]); d = d_
    schal(q, R, lambda i, j: keys[0][i % len(keys[0])] if j in (1, 2) else keys[1] if j in (5, 6) else keys[2])
def riss_dunkel(q, H, view, P_, w=2.2, key="riss", sp=1):
    bahn(q, H, view, P_, w, .5, key, sp)
def knopf(q, c, r, n, key="gu", loch="gu_n"):
    N, u, s = pk.frame(n); C = V(c)
    with grp(q): pk.disc(q, c, n, r, 6, M[key], k=12)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): kissen(q, tuple(C + s * (a * r * .27) + u * (b * r * .27) + V(n).normalized() * 3.6), (1.5, 1.2, 1.5), loch, n)
@pk._als_haut
def rohr(q, P_, keys, up=(1, 0, 0), ex=.6, n=12, fuge=.94, spitze=None):
    """Durchgehendes Glieder-Rohr entlang P_ = [(x, y, z, r entlang up, r quer)]: Abschnitte stossen auf der Winkelhalbierenden zusammen (keine Luecken), kleine Fuge dazwischen. keys = Farbe je Abschnitt: Name oder (hell, dunkel) oder Funktion(i, j)."""
    C = [V(p[:3]) for p in P_]; U = V(up).normalized(); s0 = None; R = []
    for i, c in enumerate(C):
        a = (C[i] - C[i - 1]).normalized() if i else None; b = (C[i + 1] - C[i]).normalized() if i < len(C) - 1 else None; t = ((a or b) + (b or a)).normalized(); s0 = (U if s0 is None else s0); s0 = (s0 - t * s0.dot(t)).normalized(); w = t.cross(s0); k = 1 / max(.6, t.dot(a or b)); f = lambda v: math.copysign(abs(v) ** ex, v)
        R.append((c, [s0 * (f(math.cos(x)) * P_[i][3]) + w * (f(math.sin(x)) * P_[i][4] * k) for x in [2 * math.pi * (j + .5) / n for j in range(n)]]))
    for i, ((c0, r0), (c1, r1)) in enumerate(zip(R, R[1:])):
        L = (c1 - c0).length; g = min(.3, 3 / max(L, 1)); G = lambda t, m: [p3(*(c0.lerp(c1, t) + a.lerp(b, t) * m)) for a, b in zip(r0, r1)]; k = keys[i % len(keys)] if not callable(keys) else None
        schal(q, [G(0, fuge), G(g, 1), G(1 - g, 1), G(1, fuge)], (lambda _, j, i=i: keys(i, j)) if k is None else (lambda _, j, k=k: k if isinstance(k, str) else k[0 if j < n / 2 else 1]))
def hand(q, s, x, y, hw, tief, h, n, keys, hinten=None, luecke=.42, spitz=.7):
    """Pfote mit klar getrennten, dicken Fingern: x Mitte aussen, y vorderste Kante; keys = (mittel, hell, dunkel)."""
    k, kl, kd = keys; w = 2 * hw / n; f = tief * .5; pk._limb0(q, [(s * x, y + f * .75 + (tief - f * .75) / 2, 0, hw * .97, (tief - f * .75) / 2), (s * x, y + f * .75 + (tief - f * .75) / 2, h * .6, hw * .97, (tief - f * .75) / 2), (s * x, y + f + (tief - f) / 2, h, hw * .8, (tief - f) / 2 * .8)], M[kd], .2, (0, 1, 0))
    for t in (-.5, .5): kissen(q, (s * x + t * hw, y + tief + 1, h * .42), (hw * .46, 3, h * .38), k, (0, 1, 0))
    kissen(q, (s * (x + hw), y + f + (tief - f) * .5, h * .4), ((tief - f) * .42, 3, h * .36), k, (s, 0, 0)); kissen(q, (s * x, y + f + (tief - f) * .42, h * 1.0), (hw * .74, (tief - f) * .34, 3), kl, (0, 0, 1), (0, 1, 0))
    for i in range(n):
        t = i - (n - 1) / 2; X = s * x + t * w; a = w * luecke; v = abs(t) * 1.6
        with grp(q): schal(q, [[p3(X + e * a * b + t * dx, yy, z0 + (z1 - z0) * g) for e, g in ((-1, 0), (1, 0), (1, .7), (.62, 1), (-.62, 1), (-1, .7))] for b, yy, z0, z1, dx in ((.9, y + f + 8, 0, h * .96, 0), (1, y + f * .55, 0, h, 0), (1, y + 5 + v, 0, h * .86, .4), (.86, y + v, 1, h * .62, .5))], lambda i_, j, i=i: (kl, kd, k, kl, kl, kl, k)[(j + 1) % 6 + (0 if j else 0)] if False else (kd if j == 0 else kl if j in (2, 3, 4) else k))
def glatt(HP, n=2):
    """Catmull-Rom durch Tupel: n Zwischenschritte je Abschnitt."""
    Q = []
    for i in range(len(HP) - 1):
        a, b = HP[max(i - 1, 0)], HP[i]; c, e = HP[i + 1], HP[min(i + 2, len(HP) - 1)]
        for k in range(n): t = k / n; Q.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - u) * t * t + (3 * q - p - 3 * r + u) * t ** 3) for p, q, r, u in zip(a, b, c, e)))
    return Q + [tuple(HP[-1])]
def glied(q, a, b, n, w, th, key):
    """Kettenglied (kantiger Ring) von a nach b, flache Seite zeigt nach n."""
    A, B = V(a), V(b); u = (B - A).normalized(); N = V(n); N = (N - u * N.dot(u)).normalized(); s = u.cross(N); L = (B - A).length / 2; M_ = (A + B) / 2; h = w / 2; c = min(h, L) * .55
    O = [(L, h - c), (L - c, h), (-L + c, h), (-L, h - c), (-L, -h + c), (-L + c, -h), (L - c, -h), (L, -h + c)]; k = lambda x, y: (x * (1 - 2 * th / 2 / L), y * (1 - 2 * th / 2 / h)); R = []
    for x, y in O + O[:1]: i_ = (math.copysign(max(abs(x) - th, 0), x), math.copysign(max(abs(y) - th, 0), y)); R.append([p3(*(M_ + u * p + s * r + N * e)) for (p, r), e in (((x, y), -th / 2), ((x, y), th / 2), (i_, th / 2), (i_, -th / 2))])
    with grp(q): schal(q, R, lambda i, j: key[0] if j == 1 else key[1] if j == 0 else key[2])
def zuckerstange(q, P_, keys=("ro", "cr_l"), n=12, dreh=26, je=3):
    """Gedrehte Zuckerstange entlang P_ = [(x, y, z, r)]: die Ringe drehen sich mit, dadurch laufen die Streifen als saubere Spirale."""
    Q = glatt(P_, 3); C = [V(p[:3]) for p in Q]; s0 = V((1, 0, 0)); R = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); s0 = (s0 - t * s0.dot(t)).normalized(); w = t.cross(s0); a0 = math.radians(dreh * i); R.append([p3(*(c + s0 * (math.cos(a) * Q[i][3]) + w * (math.sin(a) * Q[i][3]))) for a in [a0 + 2 * math.pi * k / n for k in range(n)]])
    with grp(q): schal(q, R, lambda i, j: keys[(j // je) % 2])
def streifen(q, H, view, P_, key, h=2.2):
    """Fellstreifen: glatte Bahn [(u, z, breite)] auf der Huelle H."""
    bahn(q, H, view, glatt(P_, 2), 16, h, key)
def zucker_kristall(q, a, b, w, d, ref=(1, 0, 0), keys=(("ro_d", "ro"), ("ro", "ro_l"), ("ro_l", "pi"), ("pi", "we"))):
    flamme(q, a, b, w, d, ref=ref, waist=.5, voll=.72, keys=keys)
@pk._als_haut
def fellstreif(q, T, s, P_, key, h=3.2, ex=.74, bis=None):
    """Fellstreifen auf einem ybody (Tabelle T): P_ = [(y, z, breite)] an der Flanke s; bis = y-Wert, bei dem der Streifen oben ueber den Ruecken laeuft."""
    def w_(y, z): zb, zt = pk.lerp(T, y)[:2]; v = max(-.999, min(.999, (z - (zb + zt) / 2) / ((zt - zb) / 2))); return math.degrees(math.asin(math.copysign(abs(v) ** (1 / ex), v)))
    Q = [(y, w_(y, z), w) for y, z, w in P_]
    if bis is not None: Q = [(bis, 90, P_[0][2])] + Q
    Q = glatt(Q, 4); R = []
    pt = lambda y, a, e: V((lambda A: (s * A[0], A[1], A[2]))(pk.ysurf(T, max(T[0][0], min(T[-1][0], y)), max(-88, min(92, a)), e, ex)[0]))
    for i, (y, a, w) in enumerate(Q):
        c = pt(y, a, 0); t = (pt(*Q[min(i + 1, len(Q) - 1)][:2], 0) - pt(*Q[max(i - 1, 0)][:2], 0)); dy, dn = t.y, math.hypot(t.x, t.z); L = max(math.hypot(dy, dn), 1e-4); cy, cn = dn / L, -dy / L     # Querrichtung in (y, Umfang)
        um = max((pt(y, a + 2, 0) - pt(y, a - 2, 0)).length / 4, .2); sg = 1 if a < 90 else 1; k = lambda f, e: p3(*pt(y + cy * w / 2 * f, a + (cn * w / 2 * f) / um * (-1 if pt(y, a + 2, 0).z < pt(y, a - 2, 0).z else 1) * (1 if (pt(*Q[min(i + 1, len(Q) - 1)][:2], 0) - pt(*Q[max(i - 1, 0)][:2], 0)).z <= 0 else 1) * -1, e))
        R.append([k(-1, -3), k(-.97, h * .7), k(-.5, h), k(.5, h), k(.97, h * .7), k(1, -3)])
    schal(q, R, lambda i, j: key[1] if j in (0, 4) else key[0])
