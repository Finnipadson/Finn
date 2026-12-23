"""Bausteine der Gewitterberge-Pets (Welt 9) auf _grusel/_vulkan/_tier/_petkit. Koordinaten = px der Vorlage, Kopf zeigt nach -y."""
from _grusel import *
from _vulkan import _gr
GOLDF = dict(gl_d="#E09A10", go="#F7B416", go_l="#FFD43A", go_d="#D08A10", go_h="#FFE98A", nase="#17181F", tooth="#FFFDF6", zahn_d="#D8DAE4", mund="#8E2A56", mund_d="#3E1430", zu="#D2588E", dot="#FFFFFF", rimm="#141A38")
G1 = (("go", "go_d"), ("go_l", "go"), ("go_l", "go"), ("go_h", "go_l")); G2 = (("go_d", "go_d"), ("go", "go_d"), ("go_l", "go"), ("go_l", "go"))
BLITZ = ((0, 0), (.649, .171), (.647, .019), (1, 0), (.49, -.228), (.515, -.08))
@_gr
def blitz(q, a, b, ref, dick=8, br=1.0, keys=("go_d", "go", "go_l", "go_h", "go", "go_l"), sp=1, form=BLITZ, rand=.35, kante="go_d"):
    """Massiver Blitz-Zacken a -> b (px), Breite in Richtung ref, beidseitig zur Mitte gewoelbt; sp = -1 spiegelt."""
    A, B = V(a), V(b); u = B - A; L = u.length; u = u.normalized(); s = V(ref); s = (s - u * s.dot(u)).normalized(); n = u.cross(s); c = (.57, -.02)
    P = lambda k, e: [p3(*(A + u * (L * (c[0] + (x - c[0]) * k)) + s * (L * br * sp * (c[1] + (y - c[1]) * k)) + n * e)) for x, y in form]
    schal(q, [P(.04, -dick), P(1, -dick * rand), P(1, dick * rand), P(.04, dick)], lambda i, j: keys[j] if i != 1 else kante)
def zacken(q, P_, n, w, th, key, key2=None):
    """Leuchtendes Zickzack durch P_ (px), Dicke beidseitig der Flaeche mit Normale n."""
    N = V(n).normalized()
    for g in (1, -1): band(q, [V(p) + N * (g * th) for p in (P_ if g > 0 else P_[::-1])], N * g, w, 4.5, key)
def f(q, a, b, w, d, k, ref=(1, 0, 0), s=1, waist=.5, voll=.78, **kw):
    """Flammen-/Fellplatte, mit s = -1 gespiegelt."""
    flamme(q, (s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), w, d, ref=(s * ref[0], ref[1], ref[2]), waist=waist, voll=voll, keys=k, **kw)
def kissen(q, c, r, key, n, up=(0, 0, 1), ch=.18, taper=.88): pk._pillow0(q, c, r, M[key], n, up, ch, taper)
def beinplatten(q, A, s, keys, aus=(1,), dick=3.6):
    """Deckplatten rund um ein Bein aus beinkette-Punkten A = [(x, y, z, rx, ry)] (x ohne Vorzeichen)."""
    for i, (a, b) in enumerate(zip(A, A[1:])):
        m = [(p + r) / 2 for p, r in zip(a, b)]; h = abs(a[2] - b[2]) / 2 * .84; k, o = keys[i % len(keys)], keys[(i + 1) % len(keys)]; kp = (b[1] - a[1]) / max(1, abs(a[2] - b[2]))
        for t in (-.5, .5): kissen(q, (s * (m[0] + m[3] * .97), m[1] + t * m[4] * .92, m[2]), (m[4] * .44, dick, h), k if t < 0 else o, (s, 0, .05), (0, -kp, 1))
        for t in (-.5, .5): kissen(q, (s * (m[0] + t * m[3] * .92), m[1] - m[4] * .97, m[2]), (m[3] * .44, dick, h), o if t < 0 else k, (0, -1, .1), (0, -kp, 1))
        kissen(q, (s * m[0], m[1] + m[4] * .97, m[2]), (m[3] * .82, dick, h), k, (0, 1, .1), (0, -kp, 1))
def seitenplatten(q, P_, s):
    """Rumpfplatten: P_ = [(y, z, halbe Breite, halbe Hoehe, farbe)] auf der gebauten Flanke."""
    for y, z, a, h, k in P_:
        r = pk.auf(q, "left" if s > 0 else "right", y, z)
        if r: kissen(q, r[0], (a, 3.4, h), k, (s, r[1][1] * .6, r[1][2] * .8))
def pfote(q, s, x, y, hw, tief, h, n, keys, kr, kl=18, kr_r=None, hinten=20, hoch=1.0):
    """Klobige Tatze: Block, n runde Zehen, n gebogene Krallen. x aussen (ohne Vorzeichen), y = vordere Kante der Zehen."""
    k, kl2, kd = keys; m = y + tief / 2
    pk._limb0(q, [(s * x, m + 2, 0, hw, tief / 2), (s * x, m + 2, h * .62, hw, tief / 2), (s * x, m + 5, h * .95, hw * .82, tief / 2 * .74)], M[k], .2, (0, 1, 0)); w = 2 * hw / n
    for i in range(n): t = i - (n - 1) / 2; zehe(q, (s * x + t * w, y + 16, 0), (t * .03, -1, 0), w * .47, 16, h * (.98 - abs(t) * .03), kl2 if i % 2 else k, kd)
    for t in (-.5, .5): kissen(q, (s * x + t * hw, y + tief + 1, h * .42), (hw * .46, 3, h * .38), kl2 if t > 0 else k, (0, 1, 0))
    kissen(q, (s * (x + hw), m + 6, h * .4), (tief * .32, 3, h * .34), kl2, (s, 0, 0))
    if kr: krallen(q, s * x, y + 3, n, w, kl, kr_r or w * .4, h * .74, kr, .05)
def fellkopf(q, T, keys, n=16, ex=.66, front=None, back=None): return pk.ybody(q, T, keys, n=n, ex=ex, front=front, back=back)
def keil(q, R, key):
    """Loft aus Querschnitten R = [(y, halbe Breite, z0, z1)], oben leicht verjuengt."""
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (1.05, z0 + (z1 - z0) * .5), (.76, z1), (-.76, z1), (-1.05, z0 + (z1 - z0) * .5))] for y, w, z0, z1 in R], M[key])
def platte_y(q, R, key, rund=.8, h=6):
    """Streifen oben auf einem Koerper: R = [(y, halbe Breite, z)]."""
    pk.bp.loft(q, [[p3(x * w, y, z) for x, z in ((-1, z0), (1, z0), (rund, z0 + h), (-rund, z0 + h))] for y, w, z0 in R], M[key])
def kiefer(name, K, key, piv, zunge=None, zaehne=(), eltern="Head", dunkel="mund_d", z="zu", x0=0):
    """Offener Unterkiefer als eigenes Teil: K = [(y, z0, z1, halbe Breite)]; zaehne = [(x, y, z, z_spitze, r)]."""
    j, _ = part(name, piv, eltern)
    pk.bp.loft(j, [[p3(x0 + x * w, y, zz) for x, zz in ((-.75, z0), (.75, z0), (1, (z0 + z1) / 2), (1, z1), (-1, z1), (-1, (z0 + z1) / 2))] for y, z0, z1, w in K], M[key])
    pk.bp.loft(j, [[p3(x0 + x * w * .82, y, z1 + e) for x, e in ((-1, -3), (1, -3), (1, 1.5), (-1, 1.5))] for y, z0, z1, w in K], M[dunkel])
    if zunge: pk.bp.loft(j, [[p3(x0 + x * w, y, zz + g) for x, g in ((-1, 0), (1, 0), (.8, 4), (-.8, 4))] for y, zz, w in zunge], M[z])
    for x, y, z0, z1, r in zaehne:
        for s in (1, -1): reisszahn(j, (x0 + s * x, y, z0), (x0 + s * x * 1.03, y - 1, z1), r, ("tooth", "zahn_d"))
    return j
def start(q=None): pk.fein(outline=.009, dichte=20)
def haupt(ordner, id_, COL, FUR, STEPS, here, AZ, keep, shots, glow, mix=.5, light=1.5, runden=3, **kw):
    import os
    STEPS = [t for t in STEPS if t[0] != os.environ.get("OHNE")]
    pk.main(ordner, id_, 0, COL, FUR, STEPS, here, light=light, glow=glow, side_az=int(os.environ.get("SAZ", AZ)), passform=dict(paare=True, keep=keep, mix=float(os.environ.get("MIX", mix)), sigmas=(46, 34, 26, 20), runden=int(os.environ.get("RU", runden)), **kw), shots=shots)
def huf(q, s, hx, hy, rx, ry, h, keys, n=3):
    """Klobiger Huf mit einzelnen Platten: hx, hy Mitte, rx/ry halbe Masse, keys = (mittel, hell, dunkel)."""
    k, kl, kd = keys; R = lambda z, a, b, dy=0: [p3(s * hx + x * a, hy + dy + y * b, z) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]
    schal(q, [R(0, rx, ry), R(h * .5, rx * .97, ry * .94, 1), R(h, rx * .84, ry * .78, 3)], lambda i, j: kd); w = 2 * rx / n
    for i in range(n): t = i - (n - 1) / 2; kissen(q, (s * hx + t * w, hy - ry * .95 + abs(t) * 2, h * .47), (w * .46, 3.6, h * .47), kl if i % 2 else k, (0, -1, .22), (0, .22, 1), .16, .86)
    for t in (-.55, .1, .7): kissen(q, (s * (hx + rx * .95), hy + t * ry, h * .47), (ry * .3, 3.4, h * .46), kl if t == .1 else k, (s, 0, .14), (0, 0, 1), .16, .86)
    for t in (-.45, .45): kissen(q, (s * hx + t * rx, hy + ry * .92, h * .46), (rx * .42, 3.2, h * .44), kl if t > 0 else k, (0, 1, .16), (0, 0, 1), .16, .86)
def rumpfschuppe(q, T, y, a0, a1, w, d, keys, s=1, dy=8, e0=-2, e1=7, ex=.68, form=((0, .7), (.3, .95), (.68, 1), (.86, .8), (1, .1))):
    """Fell-/Wollplatte auf einem ybody (Tabelle T): von Winkel a0 bis a1 (0 = Seite, 90 = Ruecken), Laengsversatz dy."""
    P_ = []
    for t, k in form:
        yy = max(T[0][0], min(T[-1][0], y + dy * t)); A = pk.ysurf(T, yy, a0 + (a1 - a0) * t, e0 + (e1 - e0) * t ** .6, ex)[0]; P_.append((s * A[0], A[1], A[2], w * k))
    klinge(q, P_, d / w, (0, 1, 0), keys)
def _membran(q, LIN, tief, rows, cols, dick, farbe, ende=.98, start=.03, bauch=3):
    """Flughaut als EIN geschlossenes Stueck ueber alle Fingerlinien LIN (px): gemeinsame Punkte, darum keine Luecken nach der Passform. tief = Bogen der Unterkante je Feld."""
    nv = cols * (len(LIN) - 1)
    def F(i, j):
        k = min(j // cols, len(LIN) - 2); v = j / cols - k; b = math.sin(math.pi * v) if 0 < v < 1 else 0; t = start + (ende - tief[k] * b ** .8 - start) * i / rows
        return weg(LIN[k], t).lerp(weg(LIN[k + 1], t), v) + V((0, bauch * b * i / rows, 0))
    P = [[F(i, j) for j in range(nv + 1)] for i in range(rows + 1)]; N = []
    for i in range(rows + 1):
        N.append([])
        for j in range(nv + 1): a, b = P[min(i + 1, rows)][j] - P[max(i - 1, 0)][j], P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]; n = a.cross(b); N[-1].append(n.normalized() if n.length > 1e-6 else V((0, 1, 0)))
    ob, un = [[[p3(*(p + n * dick * s)) for p, n in zip(a, b)] for a, b in zip(P, N)] for s in (1, -1)]; T = lambda *c: pk.bp._tf(q, c)
    for i in range(rows):
        for j in range(nv):
            for tri in (((i, j), (i, j + 1), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i + 1, j))):
                A, B = T(*(ob[a][b] for a, b in tri)), T(*(un[a][b] for a, b in tri)); m = sum(A + B, V()) / 6
                for S in (A, B): pk.bp._face(q, list(S), M[farbe(i, j)], m)
    m = T(p3(*(sum((p for r in P for p in r), V()) / ((rows + 1) * (nv + 1)))))[0]
    rand = [(0, j) for j in range(nv + 1)] + [(i, nv) for i in range(1, rows + 1)] + [(rows, j) for j in range(nv - 1, -1, -1)] + [(i, 0) for i in range(rows - 1, -1, -1)]
    for a, b in zip(rand, rand[1:]): pk.bp._face(q, T(ob[a[0]][a[1]], ob[b[0]][b[1]], un[b[0]][b[1]], un[a[0]][a[1]]), M[farbe(min(a[0], rows - 1), min(a[1], nv - 1))], m)
membran = pk._als_haut(_membran); horn_haut = pk._als_haut(horn); beinkette_haut = pk._als_haut(beinkette)   # alles Haut: Finger und Flughaut verformen sich gemeinsam
