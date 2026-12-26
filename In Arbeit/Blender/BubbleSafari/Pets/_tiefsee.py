"""Bausteine der Tiefsee-Pets (Welt 10) auf _winter/_gewitter/_grusel/_vulkan/_tier/_petkit. Koordinaten = px der Vorlage (Scan .7), Kopf zeigt nach -y."""
from _winter import *
from _vulkan import _gr
LICHT = dict(nase="#1A2030", gl="#46E6FF", gl_l="#A8F8FF", gl_d="#1FA6D8", rimm="#0E1434", eye="#0A1030", dot="#FFFFFF", tooth="#FFF6E6", zahn_d="#DCC9A8", mund="#7A1E44", mund_d="#3A0E28", zu="#B03060", iris="#FFB52E")
TL = dict(LEU, gl=1.25, gl_l=1.9, gl_d=.6)
@_gr
def kegel(q, a, b, r, keys, n=6, sockel=None, turn=.5):
    """Facetten-Stachel a -> b (px), Radius r: Sockelring in Koerperfarbe, dann hell/dunkel nach Lichtseite. keys = (hell, mittel, dunkel)."""
    A, B = V(a), V(b); u = (B - A).normalized(); s = u.cross(V((0, 0, 1)) if abs(u.z) < .9 else V((0, -1, 0))).normalized(); w = u.cross(s); L = (B - A).length
    R = [[p3(*(A + u * (L * t) + (s * math.cos(x) + w * math.sin(x)) * (r * k))) for x in [2 * math.pi * (i + turn) / n for i in range(n)]] for t, k in ((-.1, .96), (.2, 1), (.27, .92), (.96, .12), (1, .03))]
    F = [(s * math.cos(x) + w * math.sin(x)).dot(V((.35, -.5, .8))) for x in [2 * math.pi * (i + .5 + turn) / n for i in range(n)]]
    schal(q, R, lambda i, j: (sockel or keys[2]) if i == 0 else keys[0] if F[j] > .35 else keys[1] if F[j] > -.3 else keys[2])
def lappen(q, a, b, w, d, ref, keys, form=((0, .4), (.45, .8), (.78, 1), (1, .5)), bow=0, bn=(0, 0, 1)):
    """Flossenlappen a -> b mit Mittelgrat, Ende stumpf; w = halbe Breite entlang ref, d = halbe Dicke px."""
    A, B = V(a), V(b); klinge(q, [(*(A.lerp(B, t) + V(bn) * bow * math.sin(math.pi * t)), w * k) for t, k in form], d / w, ref, keys)
@_gr
def flosse(q, P_, F, d, keys, k=.55, rand=.35, mitte=None):
    """Flossenplatte: Umriss P_ = [(a, b)] auf F(a, b, e) -> px, zur Mitte hin dicker (d = halbe Dicke); keys je Randabschnitt abwechselnd."""
    ca, cb = mitte or (sum(p[0] for p in P_) / len(P_), sum(p[1] for p in P_) / len(P_)); R = lambda f, e: [p3(*F(ca + (a - ca) * f, cb + (b - cb) * f, e)) for a, b in P_]
    schal(q, [R(k, -d), R(1, -d * rand), R(1, d * rand), R(k, d)], lambda i, j: keys[-1] if i == 1 else keys[j % (len(keys) - 1)])
def rundauge(q, s, c, n, r, sq=1.0, pup=(-.3, .12, .5), th=4, keys=("rimm", "gl", "eye"), rand=1.28):
    """Rundes Leuchtauge: dunkler Ring, Iris, Pupille zur Nase hin. c Mitte px, n nach aussen; pup = (seitlich, hoch, Radius) relativ."""
    N, u, sd = pk.frame(n); C = V(c); g = 1 if sd.x * s > 0 else -1
    with grp(q):
        for k, (a, b, f, e0, e1) in enumerate(((0, 0, rand, -th * 1.6, th * .5), (0, 0, 1, 0, th * .95), (pup[0], pup[1], pup[2], 0, th * 1.35))):
            M_ = C + sd * (a * r * g) + u * (b * r * sq); R = lambda e, x: [p3(*(M_ + sd * (math.cos(t) * r * f * x) + u * (math.sin(t) * r * f * sq * x) + N * e)) for t in [2 * math.pi * (i + .5) / 14 for i in range(14)]]
            schal(q, [R(e0, 1), R(e1 - .8, 1), R(e1, .93)], lambda i, j: keys[k])
def punkt(q, H, view, u, z, r, key="gl", h=1.6, hof="gl_d", sq=1.0):
    """Leuchtpunkt flach auf der Haut."""
    t = H(view, u, z)
    if t:
        with grp(q):
            if hof: pk.disc(q, tuple(t[0]), tuple(t[1]), r * 1.35, h, M[hof], k=10, sq=sq)
            pk.disc(q, tuple(t[0] + t[1] * h * .7), tuple(t[1]), r, h * 1.4, M[key], k=10, sq=sq)
def leuchten3(): gluehen(("gl", "gl_l", "gl_d"))
def ypunkt(T, y, a, e=0, ex=.68):
    """Punkt auf einem ybody (Tabelle T (y, zb, zt, rx[, cx])) bei Winkel a (0 = Seite links, 90 = Ruecken, 180 = rechts), e px darueber."""
    zb, zt, rx, *c = pk.lerp(T, y); w = math.radians(a); g = lambda v: math.copysign(abs(v) ** ex, v)
    return V(((c[0] if c else 0) + (rx + e) * g(math.cos(w)), y, (zb + zt) / 2 + ((zt - zb) / 2 + e) * g(math.sin(w))))
@_gr
def spange(q, T, y0, y1, a0, a1, h, key, n=3, ex=.68, tief=5, kipp=0, k=.84):
    """Gewoelbte Panzerplatte auf einem ybody von y0 bis y1 und Winkel a0 bis a1, h px dick mit Fase; kipp = Versatz in y am Ende a1."""
    Y = lambda y, u: max(T[0][0], min(T[-1][0], y + kipp * u)); m, d = (y0 + y1) / 2, (y1 - y0) / 2
    schal(q, [[p3(*ypunkt(T, Y(m + d * f, i / n), a0 + (a1 - a0) * i / n, e, ex)) for f, e in ((-1, -tief), (-1, h * .55), (-k, h), (k, h), (1, h * .55), (1, -tief))] for i in range(n + 1)], lambda i, j: key(i, j) if callable(key) else key)
def niete(q, p, n, r=6, keys=("me", "me_l"), h=4):
    N = V(n).normalized(); P = V(p)
    with grp(q): pk.disc(q, tuple(P), tuple(N), r, h * 1.2, M[keys[0]], k=8); pk.disc(q, tuple(P + N * h * .7), tuple(N), r * .66, h, M[keys[1]], k=8)
@_gr
def knolle(q, c, r, keys, n=6, hoch=1.05):
    """Kantige Kugel (Korallenspitze): keys = (hell, mittel, dunkel)."""
    C = V(c); R = [[p3(*(C + V((math.cos(a) * r * k, math.sin(a) * r * k, z * r * hoch)))) for a in [2 * math.pi * (i + .5) / n for i in range(n)]] for z, k in ((-1, .3), (-.5, .92), (.35, 1), (.85, .58), (1.02, .1))]
    schal(q, R, lambda i, j: keys[2] if i == 0 else keys[1] if i == 1 else keys[0])
@_gr
def ast(q, a, b, ra, rb, keys, spitze, r):
    """Korallenast a -> b mit kantiger Kugelspitze."""
    pk._limb0(q, [(*a, ra, ra), (*b, rb, rb)], M[keys], .3); knolle(q, b, r, spitze)
def zornauge(q, s, c, n, rx, rz, lid=(.25, .55), pup=(-.3, .05, .3, .5), keys=("rimm", "gl", "eye"), rand=1.3, th=4, kern=None, unten=1.0):
    """Boeses Auge: Ellipse, oben von einer schraegen Lidkante geschnitten (lid = (Hoehe, Steigung nach aussen)); pup = (seitlich, hoch, rx, rz) relativ oder None; kern = Farbe eines hellen Innenfelds."""
    N, u, sd = pk.frame(n); C = V(c); g = 1 if sd.x * s > 0 else -1; m = 16
    def ell(cx, cz, ax, az, clip):
        P_ = []
        for i in range(m):
            t = 2 * math.pi * (i + .5) / m; a, b = cx + math.cos(t) * ax, cz + math.sin(t) * az * (unten if math.sin(t) < 0 else 1); P_.append((a, min(b, lid[0] + lid[1] * a + clip)))
        return P_
    R = lambda P_, e, k=1: [p3(*(C + sd * (a * rx * g * k) + u * (b * rz * k) + N * e)) for a, b in P_]
    with grp(q):
        O = ell(0, 0, rand, rand, .22); schal(q, [R(O, -th * 1.8), R(O, th * .4), R(O, th * .5, .96)], lambda i, j: keys[0]); I = ell(0, 0, 1, 1, 0); schal(q, [R(I, 0), R(I, th * .8), R(I, th, .95)], lambda i, j: keys[1])
        if kern: K = ell(.05, -.12, .62, .6, -.2); schal(q, [R(K, 0), R(K, th * 1.2), R(K, th * 1.3, .95)], lambda i, j: kern)
        if pup: Q = ell(*pup, -.04); schal(q, [R(Q, 0), R(Q, th * 1.4), R(Q, th * 1.6, .96)], lambda i, j: keys[2])
def catmull(P_, n):
    """Glatte Kurve durch Tupel beliebiger Laenge, n Schritte je Abschnitt."""
    out = []
    for i in range(len(P_) - 1):
        p0, p1, p2, p3_ = P_[max(0, i - 1)], P_[i], P_[i + 1], P_[min(len(P_) - 1, i + 2)]
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3_)))
    return out + [tuple(P_[-1])]
def rahmen(P_, innen):
    """Je Punkt (Mitte, Tangente, Innenrichtung, Seite); innen = Punkt (Kringelmitte) oder Funktion(i, Punkt, Tangente) -> Richtung."""
    out = []; n = len(P_)
    for i, p in enumerate(P_):
        c = V(p[:3]); t = (V(P_[min(n - 1, i + 1)][:3]) - V(P_[max(0, i - 1)][:3])).normalized(); d = innen(i, c, t) if callable(innen) else V(innen) - c; d = V(d); d -= t * d.dot(t); d.normalize(); out.append((c, t, d, t.cross(d)))
    return out
def schlauch(q, P_, innen, key, n=12, stufe=2, wulst=.05, ex=.86, ende=.3):
    """Gegliederter Schlauch (Tentakel, Aal, Spiralschwanz) entlang P_ = [(x, y, z, r_innen_aussen[, r_quer])]; key(abschnitt, winkel 0 innen .. 180 aussen, j) -> Farbe; stufe = Punkte je Glied."""
    F = rahmen(P_, innen); g = lambda v: math.copysign(abs(v) ** ex, v); R = []; S = []
    for i, (p, (c, t, d, s)) in enumerate(zip(P_, F)):
        ru, rq = p[3], p[4] if len(p) > 4 else p[3]; A = [2 * math.pi * (j + .5) / n for j in range(n)]; mk = lambda k: [p3(*(c + d * (g(math.cos(a)) * ru * k) + s * (g(math.sin(a)) * rq * k))) for a in A]
        fuge = i % stufe == 0; R.append(mk(1 - wulst if fuge else 1 + wulst * .4)); S.append(i // stufe)
    c, t, d, s = F[-1]; r = P_[-1][3]; R.append([p3(*(c + t * (r * ende * 2) + (d * math.cos(a) + s * math.sin(a)) * (r * .35))) for a in A]); S.append(S[-1])
    W = [abs((math.degrees(2 * math.pi * (j + 1) / n) + 180) % 360 - 180) for j in range(n)]
    n_ = len(R)                                                                   # jedes Glied ein eigenes geschlossenes Stueck: sonst bleibt der Schlauch bei der Passform steif
    for a in range(0, n_ - 1, stufe):
        b = min(n_ - 1, a + stufe); b = n_ - 1 if n_ - 1 - b < 2 else b; schal_haut(q, R[a:b + 1], lambda i, j, a=a: key(S[min(a + i, len(S) - 1)], W[j], j))
        if b == n_ - 1: break
    return F
def naepfe(q, P_, F, i0, i1, k=.42, keys=("gl_d", "gl_l"), schritt=1, h=3):
    """Leuchtende Saugnaepfe auf der Innenseite."""
    for i in range(i0, min(i1, len(P_)), schritt):
        c, t, d, s = F[i]; r = P_[i][3]; p = c + d * (r * .96)
        with grp(q): pk.disc(q, tuple(p), tuple(d), r * k * 1.3, h, M[keys[0]], k=8); pk.disc(q, tuple(p + d * h * .6), tuple(d), r * k * .9, h * 1.2, M[keys[1]], k=8)
@_gr
def stulpe(q, P_, F, i, b, dick, key, n=10):
    """Breites Band um einen Schlauch bei Punkt i, b = halbe Breite px."""
    c, t, d, s = F[i]; r, rq = P_[i][3], P_[i][4] if len(P_[i]) > 4 else P_[i][3]; A = [2 * math.pi * (j + .5) / n for j in range(n)]
    schal(q, [[p3(*(c + t * o + d * (math.cos(a) * (r + e)) + s * (math.sin(a) * (rq + e)))) for a in A] for o, e in ((-b, -2), (-b, dick * .7), (-b * .7, dick), (b * .7, dick), (b, dick * .7), (b, -2))], lambda i_, j: key(i_, j) if callable(key) else key)
@_gr
def brustplatte(q, T, zo, zu, u, v, keys, e0=1, e1=8, m=6, mitte=270, ex=.72):
    """V-foermige Brustplatte auf einem zbody (Tabelle T): Oberkante zo, Unterkante zu, Winkel +-u um die Mitte, v = V-Tiefe px."""
    R = []
    for k in range(m + 1):
        w = -1 + 2 * k / m; a = mitte + w * u; dz = -v * (1 - abs(w)); L = lambda z, e: p3(*pk.zsurf(T, z, a, e, ex)[0]); r = 1 - .25 * abs(w) ** 3
        R.append([L(zo + dz * .9, -4), L(zo + dz * .9, e0), L(zu + dz + 4, e1 * r), L(zu + dz, e1 * .75 * r), L(zu + dz, -4)])
    schal(q, R, lambda i, j: keys[0] if j == 1 and i < m / 2 else keys[1] if j == 1 else keys[2])
def first(q, P_, w, h, keys, luecke=.04, ref=(1, 0, 0)):
    """Kielplatten-Reihe entlang P_ = [(x, y, z, nx, ny, nz)]: je Abschnitt eine Dachplatte mit Mittelgrat."""
    r = V(ref)
    for i, (a, b) in enumerate(zip(P_, P_[1:])):
        A, B = V(a[:3]), V(b[:3]); na, nb = V(a[3:6]).normalized(), V(b[3:6]).normalized(); wa, wb = (w(i / (len(P_) - 1)), w((i + 1) / (len(P_) - 1))) if callable(w) else (w, w); a_, b_ = A.lerp(B, luecke), B.lerp(A, luecke)
        S = lambda p, n, ww, k: [p3(*(p + r * x * ww + n * e * k)) for x, e in ((-1, -5), (-1, h * .35), (0, h), (1, h * .35), (1, -5))]
        schal(q, [S(a_, na, wa, .8), S(a_.lerp(b_, .12), na, wa, 1.05), S(b_, nb, wb, 1.05)], lambda _, j, i=i: (keys[0], keys[1])[i % 2] if j in (1, 2) else keys[2])
def kristall(q, a, b, w, d=None, ref=(1, 0, 0), waist=.38, voll=.72, keys=None):
    """Facettierter Kristallzacken a -> b: unten dunkel, oben hell."""
    K = keys or (("ck_d", "ck_d"), ("ck", "ck_d"), ("ck_l", "ck"), ("ck_l", "ck")); flamme(q, a, b, w, d or w * .7, ref=ref, waist=waist, voll=voll, keys=K)
def zickband(q, P_, F, a, b, s, amp=16, w=2.6, h=3, key="gl_l", ex=.86, dreh=0, schritt=1):
    """Leuchtendes Zickzack flach auf der Flanke eines schlauchs von Punkt a bis b (Seite s = +-1); verformt sich mit dem Koerper."""
    g = lambda v: math.copysign(abs(v) ** ex, v)
    def F_(i, w_, e): c, t, d, sd = F[i]; ru, rq = P_[i][3], P_[i][4] if len(P_[i]) > 4 else P_[i][3]; x = math.radians(w_); return c + d * (g(math.cos(x)) * (ru + e)) + sd * (s * g(math.sin(x)) * (rq + e))
    I = list(range(a, b + 1, schritt)); W = [90 + dreh + amp * (1 if k % 2 else -1) for k in range(len(I))]
    for i, j, u, v in zip(I, I[1:], W, W[1:]):
        dw = math.degrees(w / P_[i][3]); schal_haut(q, [[p3(*F_(i_, x + y, e)) for y, e in ((-dw, -3), (dw, -3), (dw, h), (-dw, h))] for i_, x in ((i, u), (j, v))], lambda *_: key)
