"""Bausteine der Void-Pets (Welt 12) auf _ruinen/_tiefsee/...: gewoelbte Panzerplatten, Leuchtrisse, Kristalldorne, Leuchtaugen, grosse helle Krallen.
Koordinaten = px der Vorlage (Scan .7), Kopf zeigt nach -y."""
from _ruinen import *
from _vulkan import _gr
from _ruinen import platten as _pl
VOID = dict(vi="#452F78", vi_l="#5E4299", vi_d="#33245E", vi_n="#221A40", ak="#B038F6", ak_l="#E26CFF", ak_d="#7220C6", ex="#CDB8F5", ex_l="#E9DEFF", ex_d="#A48CD8", ba="#8D78C2", ba_l="#A693DA", ba_d="#6E5BA2",
            gl="#FF52EE", gl_l="#FFC4FB", gl_d="#C92AD6", rimm="#1B1236", eye="#2A0E3A", dot="#FFFFFF", tooth="#F1E8FF", zahn_d="#C4B2E4", nase="#1E1738", mund="#7A1C70", mund_d="#3A0F42", zu="#C8429E")
TV = dict(LEU, gl=1.1, gl_l=1.5, gl_d=.75)
VI = ("vi", "vi_l", "vi_d"); KRI = (("ak_d", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak"), ("ak_l", "ak")); BLA = (("ak_d", "ak_d"), ("ak", "ak_d"), ("ak_l", "ak"), ("ak_l", "ak"), ("ak_l", "ak")); EXK = ("ex", "ex_l", "ex_d")
def platten(q, view, L, th=4, s=1, ch=.26, taper=.72, haftung=1.0):
    """Wie _ruinen.platten, aber staerker geschliffen (breite Fase)."""
    _pl(q, view, L, th * 1.12, s, ch, taper, haftung)
def vt(a=5, b=3, c=2): return pk.ton(("vi", a), ("vi_l", b), ("vi_d", c))
def panzerung(q, T, ys, W, h=5, keys=("vi", "vi_l", "vi", "vi_l", "vi_d"), ex=.68, versatz=.5, luecke=1.1, seed=1, spiegel=True, tief=6, k=.76, lg=1.4):
    """Gewoelbte Platten auf einem ybody (Tabelle T): Laengskanten ys, Winkelkanten W (0 = Seite, 90 = Ruecken, -90 = Bauch); jede zweite Reihe um `versatz` Felder verschoben. spiegel = beide Seiten gleich."""
    rnd = random.Random(seed)
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        v = versatz if i % 2 else 0; E = [w + v * ((W[min(j + 1, len(W) - 1)] - w)) for j, w in enumerate(W)]
        if v: E = [W[0]] + E[:-1] + [W[-1]]
        E = [e for j, e in enumerate(E) if j == 0 or e - E[j - 1] > 4]
        for a, b in zip(E, E[1:]):
            c = keys[rnd.randrange(len(keys))]; e = h * rnd.uniform(.8, 1.25); m = max(1, round((b - a) / 26))
            mitte = spiegel and b >= 89.5
            if mitte: spange(q, T, y0 + lg, y1 - lg, a + luecke, 180 - a - luecke, e, c, m * 2, ex, tief, 0, k); continue
            for g in ((1, -1) if spiegel else (1,)):
                A, B = (a + luecke, b - luecke) if g > 0 else (180 - b + luecke, 180 - a - luecke); spange(q, T, y0 + lg, y1 - lg, A, B, e, c, m, ex, tief, 0, k)
def glut(q, view, P_, w=4.2, th=3.4, hoch=.6, H=None, hof=True, n=None):
    """Leuchtriss ueber Platten hinweg [(u, z)]: dunkler Hof + heller Kern, Hoehe folgt der hoechsten Stelle."""
    H = H or Haut(q); N = V(n).normalized() if n else V(pk.VIEW[view](0, 0)[1]) * -1; S = []
    for a, b in zip(P_, P_[1:]): k = max(1, round(math.dist(a, b) / 8)); S += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    D = []
    for u, z in S + [P_[-1]]:
        c = H(view, u, z)
        if not c: continue
        T = [H(view, u + du, z + dz) for du in (-3, 0, 3) for dz in (-3, 0, 3)]; D.append((c[0], max(t[0].dot(N) for t in T if t)))
    if len(D) < 2: return
    h = [d[1] for d in D]; h = [max(h[i], (h[max(i - 1, 0)] + h[min(i + 1, len(h) - 1)]) / 2) for i in range(len(h))]; h = [max(h[max(0, i - 2):i + 3]) * .5 + sum(h[max(0, i - 2):i + 3]) / len(h[max(0, i - 2):i + 3]) * .5 for i in range(len(h))]; D = [c + N * (e - c.dot(N) + hoch) for (c, _), e in zip(D, h)]
    E = [D[0]]                                                                     # kurze Stuecke: jedes geht beim Passform-Schritt mit seiner Platte mit
    for i in range(1, len(D) - 1):
        if (D[i] - E[-1]).length > 9: E.append(D[i])
    E.append(D[-1])
    for a, b in zip(E, E[1:]):
        t = (b - a).normalized() * w * .4; P2 = [a - t, a, b, b + t]
        if hof: band(q, P2, N, w * 1.55, 4.5, "gl_d")
        band(q, [d + N * 1.2 for d in P2], N, w, 4, "gl_l")
def dorn(q, P_, ref=(0, 1, 0), d=.5, keys=BLA): klinge(q, P_, d, ref, keys)
def leuchtauge(q, c, n, r, sockel=1.42, sq=1.0, kern=.5, up=(0, 0, 1)):
    """Rundes Leuchtauge: dunkler Sockel, dunkler Leuchtring, Iris, heller Kern."""
    N = V(n).normalized(); C = V(c)
    with grp(q):
        for f, e, h, k in ((sockel, -3, 9, "vi_n"), (1.0, 1.6, 6, "gl_d"), (.84, 3.2, 5, "gl"), (kern, 4.6, 5, "gl_l")): pk.disc(q, tuple(C + N * e), tuple(N), r * f, h, M[k], up, 16, sq)
@_gr
def vollkralle(q, x, y, w, L, h, keys=EXK, hinten=.55, n=(0, -1)):
    """Grosse helle Zehenkralle: x Mitte, y vorderste Kante, w halbe Breite; sitzt vorne auf der Pfote bis zum Boden."""
    R = lambda z, k, v, b: [p3(x + a * w * k, y + v + (L - v) * t, z) for a, t in ((-.82, 1), (-1, .5), (-.42, 0), (.42, 0), (1, .5), (.82, 1))]
    schal(q, [R(0, .78, 3, 0), R(h * .3, 1, 0, 0), R(h * .68, .92, 3, 0), R(h * .92, .62, 9, 0), R(h, .3, L * .7, 0)], lambda i, j: (keys[2], keys[0], keys[1], keys[0], keys[2], keys[2])[j])
def tatze(q, s, x, y, hw, tief, h, n, keys=VI, kl=(.84, 27, .76)):
    """Klobige Void-Tatze: Block mit Zehenruecken, vorne n grosse helle Krallen. kl = (Breite, Tiefe, Hoehe relativ)."""
    k, kl2, kd = keys; m = y + 20 + (tief - 20) / 2; b = (tief - 20) / 2
    pk._limb0(q, [(s * x, m, 0, hw, b), (s * x, m, h * .6, hw, b), (s * x, m + 4, h * .96, hw * .84, b * .78)], M[kd], .2, (0, 1, 0)); w = 2 * hw / n
    for i in range(n):
        t = i - (n - 1) / 2; X = s * x + t * w * .98; dy = abs(t) * 2.2; kissen(q, (X, y + 26 + dy, h * .76), (w * .47, 12, h * .28), kl2 if i % 2 else k, (0, -.55, 1), (0, 1, .4), .22, .8); vollkralle(q, X, y + dy, w * .5 * kl[0], kl[1], h * kl[2])
    for t in (-.5, .5): kissen(q, (s * x + t * hw, y + tief + 1, h * .42), (hw * .46, 3, h * .38), kl2 if t > 0 else k, (0, 1, 0))
    for g in (1, -1): kissen(q, (s * x + g * (hw + .5), m + 4, h * .42), (b * .74, 3, h * .37), kl2 if g * s > 0 else k, (g, 0, 0))
def kristallfuss(q, a, b, r, keys=KRI, ref=(1, 0, 0)): flamme(q, a, b, r, r * .9, ref=ref, waist=.26, voll=.6, keys=keys)
def sitz(q, c, n, rx, rz, raus=0.0, p=.75):
    """Punkt c entlang n auf die Oberflaeche legen (hoch genug, dass eine Scheibe rx/rz nicht versinkt)."""
    N, u, sd = pk.frame(n); C = V(c); L = []
    for a in (-.8, -.4, 0, .4, .8):
        for b in (-.7, 0, .7):
            r = pk.hit(q, tuple(C + sd * a * rx + u * b * rz + N * 60), tuple(-N))
            if r: L.append((V(r[0]) - C).dot(N))
    L = sorted(l for l in L if abs(l) < 45); return tuple(C + N * ((L[min(len(L) - 1, int(p * len(L)))] if L else 0) + raus))
def zorn(q, s, c, n, rx, rz, lid=(.12, .52), keys=("rimm", "gl", "eye"), kern="gl_l", rand=1.26, raus=1.0, p=.75, **k):
    """Boeses Leuchtauge, immer sichtbar auf der Haut."""
    n = (s * n[0], n[1], n[2]); zornauge(q, s, sitz(q, (s * c[0], c[1], c[2]), n, rx, rz, raus, p), n, rx, rz, lid, None, keys, rand, 4, kern, **k)
@pk._als_haut
def ringstueck(q, c0, c1, r0, r1, key, up=(1, 0, 0), n=12, ex=.7, prof=((-.04, .86), (.03, 1.03), (.3, 1.05), (.8, .97), (1.02, .84))):
    """Dicker Panzerring c0 -> c1; r = (Halbmesser entlang up, quer); key(j Winkel in Grad ab up) -> Farbe."""
    A, B = V(c0), V(c1); u = (B - A).normalized(); s = V(up); s = (s - u * s.dot(u)).normalized(); w = u.cross(s); g = lambda v: math.copysign(abs(v) ** ex, v); R = []
    for t, k in prof: c = A.lerp(B, t); a_, b_ = [r0[i] + (r1[i] - r0[i]) * t for i in (0, 1)]; R.append([p3(*(c + s * (g(math.cos(x)) * a_ * k) + w * (g(math.sin(x)) * b_ * k))) for x in [2 * math.pi * (j + .5) / n for j in range(n)]])
    schal(q, R, lambda i, j: key(360 * (j + 1) / n % 360, i) if callable(key) else key)
@pk._als_haut
def bauchplatte(q, w, zt, zb, yt, ym, yb, keys=("ex", "ex_l", "ex_d"), v=9, rund=16, tief=26, zm=None):
    """Helle Brustplatte mit V-Unterkante: w halbe Breite, yt/ym/yb Vorderkante oben/am dicksten/unten."""
    R = []; zm = zm if zm is not None else zb + (zt - zb) * .28
    for x in (-1, -.72, -.3, 0, .3, .72, 1): a = abs(x); d = a ** 2.2 * rund; o = v * a; R.append([p3(x * w, y + d, z) for y, z in ((yt + 3, zt + o * .8), (yt, zt - 4 + o * .8), (ym, zm + o), (yb, zb + o), (yb + tief, zb + o), (yt + tief, zt + o * .8))])
    schal(q, R, lambda i, j: keys[2] if j in (3, 4, 5) else keys[1] if j == 0 or (j == 1 and i in (1, 2, 3)) else keys[0])
def flammchen(q, P_, d=.75, ref=(1, 0, 0), keys=(("gl_d", "gl_d"), ("gl", "gl_d"), ("gl_l", "gl"), ("gl_l", "gl"), ("gl_l", "gl"))): klinge(q, P_, d, ref, keys)
@pk._als_haut
def rillenbauch(q, T, m=9, keys=("ex", "ex_l", "ex_d"), rille=.12, tief=3.2, ex=.92):
    """Heller Bauch mit Laengsrillen: T = [(y, z unten, z oben, halbe Breite)], oben offen-flach (steckt im Koerper)."""
    def P(t, a, e): y, zb, zt, rx = t; c, s = math.cos(a), math.sin(a); g = lambda v: math.copysign(abs(v) ** ex, v); return p3(g(c) * (rx + e), y, zt + g(s) * (zt - zb + e))
    R = []
    for t in T:
        r = [p3(t[3] * .96, t[0], t[2] + 5), p3(-t[3] * .96, t[0], t[2] + 5)]
        for k in range(m): a0, a1 = [math.pi + math.pi * (k + e) / m for e in (rille / 2, 1 - rille / 2)]; r += [P(t, a0 - math.pi * rille / 2 / m * .9, -tief), P(t, a0 + math.pi * rille / m, 0), P(t, a1 - math.pi * rille / m, 0)]
        r.append(P(t, 2 * math.pi - .001, -tief)); R.append(r)
    schal(q, R, lambda i, j: keys[2] if j < 2 or (j - 2) % 3 != 1 else keys[((j - 2) // 3) % 2])
def wuerfel(q, H, view, L, r=5.2, keys=("ey_d", "ey_l"), spiegel=1):
    """Leuchtquadrate auf der Haut: L = [(u, z)]."""
    for u, z in L:
        t = H(view, u, z)
        if t:
            with grp(q): pk._pillow0(q, tuple(t[0] + t[1] * 3), (r * 1.3, 5, r * 1.3), M[keys[0]], tuple(t[1]), (0, 0, 1), .08, .95); pk._pillow0(q, tuple(t[0] + t[1] * 6.5), (r, 2.6, r), M[keys[1]], tuple(t[1]), (0, 0, 1), .08, .92)
@_gr
def spalthuf(q, s, x, y, hw, L, h, keys=("ak", "ak_l", "ak_d")):
    """Gespaltener Kristallhuf: zwei Zehen, unten breit, oben schmal; x Mitte, y vorderste Kante."""
    for g in (1, -1):
        X = s * x + g * hw * .5; w = hw * .49; R = lambda z, k, v, b: [p3(X + g * w * .18 * (1 - k) * -1 + a * w * k, y + v + (L - v - b) * t, z) for a, t in ((-.8, 1), (-1, .5), (-.45, .06), (.45, .06), (1, .5), (.8, 1))]
        schal(q, [R(0, .94, 1, 0), R(h * .22, 1, 0, 0), R(h * .62, .8, L * .16, L * .02), R(h, .4, L * .36, L * .12)], lambda i, j: (keys[2], keys[0], keys[1], keys[0], keys[2], keys[2])[j])
