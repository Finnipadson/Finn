# Zusaetzliche Bausteine fuer die Kristallhoehlen-Tiere (nach kristall_basis.py per exec laden).
#   exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kristall_tiere_hilfen.py"), encoding="utf-8").read())
# Erwartet: V, Z, rnd, math, Geo, kristall, buendel, schuppe, prisma, rahmen, uv_s, uv_g, OUT (aus kristall_basis.py).


def pfad_punkt(P, s):
    """Punkt + Tangente auf einer Polylinie P bei Bogenlaenge s."""
    for i in range(len(P) - 1):
        l = (P[i + 1] - P[i]).length
        if s <= l or i == len(P) - 2:
            t = min(1.0, s / l) if l > 0 else 0
            return P[i] + (P[i + 1] - P[i]) * t, (P[i + 1] - P[i]).normalized()
        s -= l
    return P[-1], (P[-1] - P[-2]).normalized()


def pfad_laenge(P):
    return sum((P[i + 1] - P[i]).length for i in range(len(P) - 1))


def oben_von(t):
    """Senkrechte zur Tangente t in der y-z-Ebene, nach oben zeigend."""
    up = V((0, -t.z, t.y))
    if up.length < 1e-4: up = V((0, 0, 1))
    return (up if up.z >= 0 else -up).normalized()


def rueckenreihe(G, OF, P, profil, schritt=0.28, lean=0.25, seiten=0.0, seiten_winkel=50, gradfolge=("kmag", "kcyan"),
                 dick=0.18, mit_buendel=True, von=0.0, bis=1.0):
    """Kristallreihe entlang des Rueckens. profil(rel) -> Laenge (0 = keiner). seiten>0: Seitenreihen mit Faktor."""
    L_ges = pfad_laenge(P); s = L_ges * von; i = 0
    while s < L_ges * bis:
        p, t = pfad_punkt(P, s); up = oben_von(t); rel = s / L_ges
        L = profil(rel)
        if L and L > 0.02:
            q, n = OF.punkt(p, up)
            if q is not None:
                gr = gradfolge[i % len(gradfolge)]
                (buendel if mit_buendel else kristall)(G, q, up + t * lean, L, L * dick, gr)
            if seiten > 0:
                for sx in (-1, 1):
                    w = math.radians(seiten_winkel)
                    side = (up * math.cos(w) + V((sx, 0, 0)) * math.sin(w)).normalized()
                    q2, n2 = OF.punkt(p + t * schritt * 0.5, side)
                    if q2 is not None:
                        kristall(G, q2, side * 0.8 + t * 0.5, L * seiten, L * seiten * 0.17, "kmix" if i % 2 else "kcyan")
        s += schritt; i += 1


def krone(G, OF, mitte, liste, dick=0.15):
    """liste: [(richtung, laenge, grad)] Kristalle radial aus 'mitte' (Oberflaeche per Raycast)."""
    for d, L, gr in liste:
        q, n = OF.punkt(mitte, d)
        if q is not None: kristall(G, q, V(d), L, L * dick, gr)


def auge(G, SCH, OF, ziel, von, lang, gr=0.12, grad="auge", braue=True, boese=True, form="mandel"):
    """Leuchtendes Auge auf der Oberflaeche. lang = Richtung vom inneren zum aeusseren Augenwinkel."""
    p, n = OF.treffer(von, V(ziel) - V(von))
    if p is None:
        print("AUGE fehlt", ziel); return None
    o = V(lang); o = (o - n * o.dot(n)).normalized(); u = n.cross(o).normalized()
    if u.z < 0: u = -u
    p = p + n * 0.02 * gr / 0.12
    k = gr / 0.12; hoch = 0.06 * k if boese else 0.0
    um = [p - o * 0.13 * k - u * 0.02 * k, p + u * 0.085 * k + o * 0.01 * k, p + o * 0.15 * k + u * 0.02 * k + u * hoch,
          p + o * 0.05 * k - u * 0.07 * k, p - u * 0.08 * k - o * 0.06 * k]
    top = p + n * 0.06 * k
    for i in range(len(um)):
        G.face([um[i], um[(i + 1) % len(um)], top], [uv_g(grad, 0.1), uv_g(grad, 0.1), uv_g(grad, 0.95)], 3, innen=p - n * 0.3)
    if braue:
        prisma(SCH, p - o * 0.15 * k + u * 0.1 * k - n * 0.01, p + o * 0.18 * k + u * 0.17 * k - n * 0.01, 0.045 * k, 0.035 * k, uv_s("p3"), n=4)
    return p, n


def zahn(G, basis, richtung, L, r, uv=None, n=3):
    d = V(richtung).normalized(); b = V(basis) - d * r * 0.6; sp = V(basis) + d * L
    d0, x0, y0 = rahmen(d)
    ring = [b + (x0 * math.cos(j * 2 * math.pi / n) + y0 * math.sin(j * 2 * math.pi / n)) * r for j in range(n)]
    for j in range(n): G.face([ring[j], ring[(j + 1) % n], sp], uv or uv_s("zahn"), 0, innen=b)


def zahnreihe(G, OF, pts_innen, nach_oben_L, nach_unten_L, r=0.025, max_abst=0.3):
    """pts_innen: Punkte im Maulspalt; je Punkt Raycast nach oben (Zahn zeigt runter) und unten (Zahn zeigt hoch)."""
    for k, p in enumerate(pts_innen):
        for richtung, L in ((1, nach_oben_L(k)), (-1, nach_unten_L(k))):
            if not L: continue
            q, nq = OF.treffer(p, (0, 0, richtung))
            if q is None or abs(q.z - p.z) > max_abst: continue
            zahn(G, q, (0, 0.12, -richtung), L, r * (1.3 if k < 2 else 1.0))


def krallen(G, fuss, vorne, n=3, spreiz=0.12, L=0.25, r=0.05, grad="kmag", seite=V((1, 0, 0))):
    vorne = V(vorne).normalized()
    for k in range(n):
        off = (k - (n - 1) / 2)
        d = (vorne + V(seite) * off * 0.25 + V((0, 0, -0.45))).normalized()
        kristall(G, V(fuss) + V(seite) * off * spreiz + vorne * 0.02, d, L, r, grad if k != (n - 1) // 2 else "kmix", versenkt=0.35)


def fellring(SCH, OF, mitte, z, n, L, aus_filter=None, flow=V((0, 0, -1)), lift=0.6, basen=(0, 1, 1, 2), breite=0.5):
    """Ring spitzer Fellbueschel um 'mitte' auf Hoehe z (zeigen nach aussen + flow)."""
    for k in range(n):
        w = k / n * 2 * math.pi + rnd.uniform(-0.1, 0.1)
        aus = V((math.cos(w), math.sin(w), 0.05))
        if aus_filter and not aus_filter(aus): continue
        q, nq = OF.punkt(V((mitte[0], mitte[1], z)), aus)
        if q is None: continue
        LL = L * rnd.uniform(0.85, 1.15)
        schuppe(SCH, q + nq * 0.03, (nq + aus * lift).normalized(), V(flow) + aus * 0.9, LL, LL * breite, 0.06 * LL / 0.4, rnd.choice(basen))


def splitterfell(G, OF, mitte, richtungen, L, dick=0.16, flach=0.45, grade=("kcyan", "kmag", "kmix", "kmag")):
    """Grosse farbige Kristall-Fellsplitter (Wolf-Maehne, Schwanz)."""
    for i, (d, lf) in enumerate(richtungen):
        q, n = OF.punkt(mitte, d)
        if q is not None:
            kristall(G, q, V(d), L * lf, L * lf * dick, grade[i % len(grade)], flach=flach, versenkt=0.3)


def blatt(G, B, U, S, umriss, baender, rueck_uv=None, dicke=0.02, rand_kristalle=None, woelbung=-0.01):
    """Facettiertes, flaches Blatt (Ohr, Fluegel): Ursprung B, Achsen U (hoch) und S (seitlich).
    umriss: [(s, u)] in Blatt-Koordinaten; Mitte = Schwerpunkt. baender: [(skalierung, (grad, t), mat)] von aussen nach innen.
    Vorderseite (Normale = S x U) bunt, Rueckseite dunkel."""
    B, U, S = V(B), V(U).normalized(), V(S).normalized()
    N = S.cross(U).normalized()
    cs = sum(a for a, b in umriss) / len(umriss); cu = sum(b for a, b in umriss) / len(umriss)
    def P(s_, u_, d=0.0): return B + S * s_ + U * u_ + N * d
    ringe = []
    for sk, _, _ in baender:
        ringe.append([P(cs + (a - cs) * sk, cu + (b - cu) * sk, -woelbung * (1 - sk)) for a, b in umriss])
    mitte = P(cs, cu, -woelbung * 1.1)
    nn = len(umriss)
    for ri, (sk, (gname, tt), mat) in enumerate(baender):
        for k in range(nn):
            k2 = (k + 1) % nn; o = -0.06 if k % 2 else 0.03
            uvv = uv_g(gname, tt + o) if gname in GN else uv_s(gname)
            A_, B_ = ringe[ri][k], ringe[ri][k2]
            if ri + 1 < len(baender):
                pts = [A_ + N * dicke, B_ + N * dicke, ringe[ri + 1][k2] + N * dicke, ringe[ri + 1][k] + N * dicke]
            else:
                pts = [A_ + N * dicke, B_ + N * dicke, mitte + N * dicke]
            G.face(pts, [uvv] * len(pts), mat, innen=mitte - N)
    ruv = rueck_uv or uv_s("p0")
    G.face([q - N * dicke for q in reversed(ringe[0])], ruv, 0, innen=mitte + N)
    for k in range(nn):     # Rand
        k2 = (k + 1) % nn
        G.face([ringe[0][k] - N * dicke, ringe[0][k2] - N * dicke, ringe[0][k2] + N * dicke, ringe[0][k] + N * dicke], ruv, 0, innen=mitte)
    if rand_kristalle:
        for k in range(nn):
            L, gr = rand_kristalle(k, umriss[k])
            if not L: continue
            p = ringe[0][k]; aus = (p - mitte); aus = aus - N * aus.dot(N)
            kristall(G, p, aus.normalized() + N * 0.1, L, L * 0.2, gr, flach=0.35, versenkt=0.35)
    return N


def fledermausfluegel(G, sx, W0, W1, W2, F, B, kristall_arm=6, arm_L=(0.35, 0.6), finger_L=0.55, haut="haut", arm_r=(0.14, 0.11, 0.08)):
    """Hautfluegel wie beim Drachen: Arm W0-W1-W2, Finger F (Liste), Koerperanschluss B."""
    prisma(G, W0, W1, arm_r[0], arm_r[1], uv_s("knochen"), n=6); prisma(G, W1, W2, arm_r[1], arm_r[2], uv_s("knochen"), n=6)
    for f in F: prisma(G, W2, f, arm_r[2] * 0.75, 0.025, uv_s("knochen"))

    def haut_(a, b, c, ta, tb, tc):
        for flip in (False, True):
            nn = (b - a).cross(c - a)
            nn = nn.normalized() * (0.01 if not flip else -0.01) if nn.length > 1e-9 else V((0, 0.01, 0))
            P = [a + nn, b + nn, c + nn]; U = [uv_g(haut, ta), uv_g(haut, tb), uv_g(haut, tc)]
            if flip: P.reverse(); U.reverse()
            G.face(P, U, 2)
    kette = F + [B]
    for k in range(len(kette) - 1):
        a, b = kette[k], kette[k + 1]
        bucht = W2 + ((a + b) / 2 - W2) * 0.7
        mitte = W2 + ((a + b) / 2 - W2) * 0.45 + V((0, 0.08, 0))
        tb = 0.98 if k < len(kette) - 2 else 0.55
        haut_(W2, a, mitte, 0.08, 0.98, 0.45); haut_(a, bucht, mitte, 0.98, 0.8, 0.45)
        haut_(bucht, b, mitte, 0.8, tb, 0.45); haut_(b, W2, mitte, tb, 0.08, 0.45)
        prisma(G, W2 + (mitte - W2) * 0.15, bucht + (W2 - bucht) * 0.08, 0.016, 0.008, uv_s("knochen"), n=4)
    haut_(W1, W2, B, 0.1, 0.08, 0.5); haut_(W0, W1, B, 0.1, 0.1, 0.45)
    for a, b in ((W0, W1), (W1, W2)):
        for j in range(kristall_arm):
            t = (j + 0.5) / kristall_arm; p = a + (b - a) * t
            d = (b - a).normalized(); out = (V((0, -0.3, 1)) + V((sx * 0.3, 0, 0))).normalized()
            kristall(G, p + out * arm_r[1] * 0.8, out + d * 0.45, rnd.uniform(*arm_L), arm_L[1] * 0.15, rnd.choice(("kcyan", "kmag", "kmix")))
    for k, f in enumerate(F):
        d = (f - W2).normalized()
        kristall(G, f - d * 0.03, d, finger_L, finger_L * 0.13, "kmix" if k % 2 else "kmag", versenkt=0.15)


def ansichten_auto(objs, kopf_mitte, kopf_gr, extra=()):
    """Kameras aus der Bounding-Box: vorne/seite/hinten/schraeg + Kopfansichten."""
    pts = []
    for o in objs:
        pts += [o.matrix_world @ V(c) for c in o.bound_box]
    lo = V((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = V((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    m = (lo + hi) / 2; g = max(hi - lo); d = g * 1.75
    km = V(kopf_mitte); kd = kopf_gr * 3.2
    return [("vorne", m + V((0, -d, g * 0.12)), m), ("seite", m + V((d, 0, g * 0.1)), m), ("hinten", m + V((0, d, g * 0.15)), m),
            ("schraeg", m + V((d * 0.66, -d * 0.74, g * 0.3)), m),
            ("kopf_vorne", km + V((0, -kd, kd * 0.08)), km), ("kopf_seite", km + V((kd, 0, kd * 0.06)), km),
            ("kopf", km + V((kd * 0.4, -kd * 0.9, kd * 0.25)), km)] + list(extra)
