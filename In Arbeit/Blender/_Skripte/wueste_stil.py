# Wuestenoase-Stil fuer die Kristall-Bausteine (Bubble Safari): Sand/Braun/Gold, Bernstein + Tuerkis statt Magenta/Cyan.
# ZWEIMAL laden: einmal VOR kristall_basis.py (setzt Farb-Overrides), danach stehen die Funktionen bereit.
#   exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
#   exec(basis); exec(tiere_hilfen)
# Die gleichen Verlaufsnamen bleiben, damit alle Helfer funktionieren: kcyan = Tuerkis, kmag = Bernstein, kmix = Gold-Bernstein.
SOLID_OVERRIDE = {"k0": "#4a2e18", "k1": "#5c3a20", "p0": "#d6b98c", "p1": "#7a5030", "p2": "#e3a514", "p3": "#ffc21f",
                  "p4": "#ffe066", "knochen": "#6b4528", "zahn": "#fff8e8", "kralle": "#ffc21f"}
SOLID_OVERRIDE["schwarz"] = "#1c140e"; SOLID_OVERRIDE["tuerkis"] = "#16b3a3"
SOLID_OVERRIDE["sand2"] = "#b8925f"; SOLID_OVERRIDE["braun2"] = "#5c3a22"
GRAD_OVERRIDE = {"kcyan": ["#0a5e58", "#12a596", "#3fe0cf", "#c0fff6"],
                 "kmag": ["#8a3a05", "#e8780c", "#ffb020", "#ffeaa8"],
                 "kmix": ["#7a4a0a", "#d99a1a", "#ffcc33", "#fff3b8"],
                 "haut": ["#6b4528", "#b48a5a", "#dcc08f", "#f6e7c6"],
                 "auge": ["#0fbfae", "#5ff0e0", "#d8fffa", "#ffffff"],
                 "rachen": ["#4a140c", "#9c3a30", "#cf6a60", "#f0b0a0"]}
EXTRA_GRAD = {"auge_a": ["#e06a00", "#ffa62a", "#ffe08a", "#ffffff"], "gold": ["#7a5a10", "#c9a227", "#f2cf4a", "#fff2a8"]}

GOLD_NAMEN = ("p2", "p3", "p4")
PLATTE_HELL = ("p0", "sand2", "sand2")       # Fell hell: Sand, Schattenseite, ohne Gold
PLATTE_DUNKEL = ("p1", "braun2", "braun2")   # Fell dunkel: Braun
PLATTE_GOLD = ("p3", "p2", "p4")


def band(G, a, b, t, r, breite=0.06, farbe="p3", n=8):
    """Goldring um ein Glied (Achse a-b) bei Parameter t."""
    a, b = V(a), V(b); d = (b - a).normalized(); c = a + (b - a) * t
    prisma(G, c - d * breite, c + d * breite, r, r, uv_s(farbe), n=n)


def fassung(G, p, n, gr=0.1, farbe="p3", grad="kcyan", L=None):
    """Edelstein (Raute) in Goldfassung, flach auf der Oberflaeche."""
    n = V(n).normalized(); hilf = V((0, 0, 1)) if abs(n.z) < 0.9 else V((0, 1, 0))
    u = (hilf - n * hilf.dot(n)).normalized(); s = n.cross(u)
    ecken = [p + u * gr * 1.3, p + s * gr, p - u * gr * 1.3, p - s * gr]
    for i in range(4): prisma(G, ecken[i] + n * 0.01, ecken[(i + 1) % 4] + n * 0.01, gr * 0.16, gr * 0.16, uv_s(farbe), n=4)
    kristall(G, p - n * gr * 0.15, n, L or gr * 0.9, gr * 0.75, grad, flach=0.55, versenkt=0.3, n=4)


def quaste(G, p, L=0.22, farbe="p3"):
    p = V(p)
    prisma(G, p, p - V((0, 0, L * 0.35)), L * 0.07, L * 0.07, uv_s(farbe), n=6)
    prisma(G, p - V((0, 0, L * 0.35)), p - V((0, 0, L)), L * 0.12, L * 0.2, uv_s(farbe), n=6)


def ring(G, mitte, achse, r, dicke=0.03, n=10, farbe="p3"):
    a = V(achse).normalized(); hilf = V((0, 0, 1)) if abs(a.z) < 0.9 else V((1, 0, 0))
    u = a.cross(hilf).normalized(); v = a.cross(u)
    pts = [V(mitte) + (u * math.cos(k / n * 2 * math.pi) + v * math.sin(k / n * 2 * math.pi)) * r for k in range(n)]
    for k in range(n): prisma(G, pts[k], pts[(k + 1) % n], dicke, dicke, uv_s(farbe), n=5)
    return pts


def ohrring(G, p, r=0.08, L=0.2):
    pts = ring(G, V(p) - V((0, 0, r)), (0, 1, 0), r, dicke=r * 0.18)
    quaste(G, V(p) - V((0, 0, r * 2)), L)


def ankh(G, mitte, gr=0.3, normal=(0, -1, 0), stein="kcyan"):
    """Goldenes Anch-Kreuz in der Ebene senkrecht zu 'normal' (oben = +Z)."""
    m = V(mitte); n = V(normal).normalized(); up = V((0, 0, 1)); s = up.cross(n).normalized()
    schleife = [m + up * (gr * 0.55 + math.sin(k / 10 * 2 * math.pi) * gr * 0.32) + s * math.cos(k / 10 * 2 * math.pi) * gr * 0.24 for k in range(10)]
    for k in range(10): prisma(G, schleife[k], schleife[(k + 1) % 10], gr * 0.07, gr * 0.07, uv_s("p3"), n=5)
    prisma(G, m + up * gr * 0.23 - s * gr * 0.42, m + up * gr * 0.23 + s * gr * 0.42, gr * 0.09, gr * 0.09, uv_s("p3"), n=4)
    prisma(G, m + up * gr * 0.25, m - up * gr * 0.65, gr * 0.09, gr * 0.12, uv_s("p3"), n=4)
    kristall(G, m + up * gr * 0.23 - n * 0.01, -n, gr * 0.25, gr * 0.12, stein, flach=0.6, versenkt=0.3, n=4)


def kragen(G, mitte, achse, r, n=14, breite=0.12, farben=("p3", "tuerkis"), steine=True):
    """Breiter aegyptischer Halskragen: Ring aus abwechselnd goldenen/tuerkisen Plaettchen."""
    a = V(achse).normalized(); hilf = V((0, 0, 1)) if abs(a.z) < 0.9 else V((1, 0, 0))
    u = a.cross(hilf).normalized(); v = a.cross(u)
    for k in range(n):
        w0 = k / n * 2 * math.pi; w1 = (k + 1) / n * 2 * math.pi
        p0 = V(mitte) + (u * math.cos(w0) + v * math.sin(w0)) * r; p1 = V(mitte) + (u * math.cos(w1) + v * math.sin(w1)) * r
        prisma(G, p0, p1, breite, breite * 0.8, uv_s(farben[k % 2]), n=4)


def streifenfaecher(G, B, U, S, radius, w_von, w_bis, n=9, dicke=0.03, farben=("tuerkis", "p3"), innen_r=0.05):
    """Faecher (z. B. Pharao-Kamm) aus abwechselnd farbigen Strahlen in der Ebene (U, S), Ursprung B."""
    B, U, S = V(B), V(U).normalized(), V(S).normalized(); N = S.cross(U).normalized()
    for k in range(n):
        a0 = math.radians(w_von + (w_bis - w_von) * k / n); a1 = math.radians(w_von + (w_bis - w_von) * (k + 1) / n)
        d0 = U * math.cos(a0) + S * math.sin(a0); d1 = U * math.cos(a1) + S * math.sin(a1)
        pts = [B + d0 * innen_r, B + d0 * radius, B + d1 * radius, B + d1 * innen_r]
        uv = uv_s(farben[k % 2])
        G.face([q + N * dicke for q in pts], uv, 0, innen=B - N)
        G.face([q - N * dicke for q in reversed(pts)], uv, 0, innen=B + N)
        G.face([pts[1] - N * dicke, pts[2] - N * dicke, pts[2] + N * dicke, pts[1] + N * dicke], uv_s("p3"), 0, innen=B)
    # goldener Rand
    for k in range(n):
        a0 = math.radians(w_von + (w_bis - w_von) * k / n); a1 = math.radians(w_von + (w_bis - w_von) * (k + 1) / n)
        prisma(G, B + (U * math.cos(a0) + S * math.sin(a0)) * radius, B + (U * math.cos(a1) + S * math.sin(a1)) * radius, dicke * 1.8, dicke * 1.8, uv_s("p3"), n=4)


def stufenpyramide(G, mitte, hx, hy, h, stufen=4, schrumpf=0.2):
    """Stufenpyramide (Sand) mit Goldkante je Stufe; liefert die Spitze."""
    m = V(mitte); z = m.z
    for k in range(stufen):
        sx_, sy_ = hx - k * schrumpf * hx / 1.0 * 0.9, hy - k * schrumpf * hy * 0.9
        z0, z1 = z + k * h, z + (k + 1) * h
        e0 = [V((m.x + a * sx_, m.y + b * sy_, z0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = 0.82
        e1 = [V((m.x + a * sx_ * f, m.y + b * sy_ * f, z1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            G.face([e0[i], e0[(i + 1) % 4], e1[(i + 1) % 4], e1[i]], uv_s("p0" if (i + k) % 2 else "sand2"), 0, innen=V((m.x, m.y, z0)))
        G.face(list(reversed(e1)), uv_s("p0"), 0, innen=V((m.x, m.y, z0)))
        for i in range(4): prisma(G, e0[i], e0[(i + 1) % 4], 0.08, 0.08, uv_s("p3"), n=4)
        for i in range(4): prisma(G, e1[i], e1[(i + 1) % 4], 0.035, 0.035, uv_s("p2"), n=4)
    return V((m.x, m.y, z + stufen * h))


def federfluegel(G, sx, W0, W1, W2, reihen=((1.0, 9), (0.7, 8), (0.45, 7)), laenge=1.0, spitzen="kcyan"):
    """Feder-Fluegel: goldener Arm, darunter Reihen flacher Federn (Sand-Verlauf) mit Tuerkis-Spitze."""
    prisma(G, W0, W1, 0.1, 0.09, uv_s("p3"), n=6); prisma(G, W1, W2, 0.09, 0.06, uv_s("p3"), n=6)
    arm = [W0, W1, W2]
    for ri, (lf, nn) in enumerate(reihen):
        for k in range(nn):
            t = (k + 0.5) / nn
            p, tang = pfad_punkt(arm, pfad_laenge(arm) * (0.15 + 0.85 * t))
            unten = V((sx * (0.25 + 0.75 * t), 0.35, -1.0 + 0.55 * t)).normalized()
            L = laenge * lf * (0.55 + 0.6 * t) * rnd.uniform(0.92, 1.08)
            basis = p + unten * (0.05 + ri * L * 0.25) + V((0, 0.03 * ri, 0))
            feder(G, basis, unten, L, L * 0.22, V((0, -1, 0.1)), ri)
            if ri == 0:
                kristall(G, basis + unten * L * 0.92, unten, L * 0.28, L * 0.07, spitzen, flach=0.4, versenkt=0.3, n=4)


def ruestung(G, OF, mitte, aus, L, lagen=2, flow=(0, 0, -1), stein="kcyan", stein_gr=None):
    """Goldgefasste Ruestungsplatten (Schulter/Huefte) in Lagen, oben ein gefasster Edelstein."""
    erste = None
    for j in range(lagen):
        q, n = OF.punkt(V(mitte) + V((0, 0, -j * L * 0.38)), V(aus))
        if q is None: continue
        schuppe(G, q + n * (0.04 - j * 0.01), n, V(flow), L * (1 - j * 0.15), L * 0.95, L * 0.1, 0, farben=("p1", "braun2", "p3"))
        if erste is None: erste = (q, n)
    if erste and stein:
        q, n = erste
        fassung(G, q + n * (0.04 + L * 0.12), n, gr=stein_gr or L * 0.2, grad=stein)


def feder(G, basis, richtung, L, B, normal, reihe=0):
    """Flache Feder (Raute) in der Fluegelebene, doppelseitig, Verlauf Sand->hell zur Spitze, Mittelkiel."""
    d = V(richtung).normalized(); n = V(normal).normalized(); s = n.cross(d).normalized(); n = d.cross(s).normalized()
    b = V(basis); off = n * (0.012 + reihe * 0.02)
    P = [b, b + d * L * 0.3 + s * B, b + d * L, b + d * L * 0.3 - s * B]
    U = [uv_g("haut", 0.15), uv_g("haut", 0.55), uv_g("haut", 0.95), uv_g("haut", 0.4)]
    G.face([q + off for q in P], U, 2, innen=b - n)
    G.face([q + off * 0.4 for q in reversed(P)], list(reversed(U)), 2, innen=b + n * 2)
    prisma(G, b + off * 1.2, b + d * L * 0.85 + off * 1.2, B * 0.08, B * 0.03, uv_s("p2"), n=3)
