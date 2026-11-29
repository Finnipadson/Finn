# Kristallmotte (Bubble Safari, Kristallhoehle, Legendaer) nach Konzept:
#   BubbleSafari/Konzepte/turnaround-kristallmotte.webp + detailblatt-kristallmotte.webp
# Schwebend, Koerper senkrecht: kantiger Kopf mit Maul + magenta Augen, Pelzkragen, Brust mit Chevrons, 3 Beinpaare mit
# Kristallkrallen, segmentierter Hinterleib mit Kristallstachel, Fuehler mit Kristallspitze, 4 Kristallfluegel mit Augenmuster.
# Front -Y, oben +Z. Headless: blender -b --factory-startup --python kristallmotte.py -- <Ordner Kristallmotte> [kopf]
import os, math
TIERNAME = "kristallmotte"; PREFIX = "KM"; SEED = 23
EXTRA_GRAD = {"flg": ["#140e3c", "#2a207c", "#5a2fd0", "#e03ee6", "#ff9cf5", "#c4f8ff"],
              "auge_m": ["#b0108a", "#ff30d0", "#ff70e8", "#ffb8f4"]}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kristall_basis.py"), encoding="utf-8").read())

# ---------------------------------------------------------------- Skelett / Form
KOPF = [V((0, -0.88, 3.22)), V((0, -0.5, 3.36)), V((0, -0.1, 3.42))]
RUMPF = [V((0, -0.05, 3.1)), V((0, 0.0, 2.75)), V((0, 0.05, 2.3)), V((0, 0.12, 1.95)), V((0, 0.2, 1.55)),
         V((0, 0.27, 1.18)), V((0, 0.31, 0.85)), V((0, 0.33, 0.6))]
BEINE = {}
for sx in (-1, 1):
    BEINE[(0, sx)] = [V((sx * 0.35, -0.25, 2.75)), V((sx * 0.85, -0.55, 2.5)), V((sx * 0.78, -0.88, 2.1))]
    BEINE[(1, sx)] = [V((sx * 0.4, -0.15, 2.45)), V((sx * 0.95, -0.35, 2.05)), V((sx * 0.86, -0.52, 1.5))]
    BEINE[(2, sx)] = [V((sx * 0.35, 0.0, 2.2)), V((sx * 0.85, 0.05, 1.7)), V((sx * 0.72, 0.0, 1.1))]
fluss = ketten_fluss([KOPF + RUMPF] + list(BEINE.values()))


def z_unten(y):          # Oberkante Unterkiefer (Maul offen)
    return 3.06 + (y + 0.58) * 0.3


def im_maul(p, rand=0.0):
    return p.y < -0.55 and abs(p.x) < 0.13 + rand and z_unten(p.y) - 0.03 - rand < p.z < 3.2 + rand


mb = MB(res=0.035)
# Kopf: kantig, Schnauze leicht nach unten, Maul offen
mb.kbox((0, -0.32, 3.45), 0.34, 0.55, 0.38, 0, typ='ELLIPSOID')       # Kopf (breit)
mb.kbox((0, -0.55, 3.58), 0.18, 0.3, 0.08, 30, 0.06)                   # Stirnplatte (V)
mb.kbox((0, -0.66, 3.27), 0.2, 0.2, 0.12, 45, 0.05)                    # Schnabel oben
mb.kbox((0, -0.79, 3.1), 0.08, 0.08, 0.07, 55, 0.03)                   # Schnabelspitze
mb.kbox((0, -0.58, 3.0), 0.17, 0.15, 0.05, 15, 0.04)                   # Unterkiefer
mb.kbox((0, -0.68, 3.1), 0.2, 0.09, 0.045, 35, 0.03, neg=True)         # Maul
mb.cap((0, -0.15, 3.28), (0, 0.0, 2.9), 0.3)
# Brust + Hinterleib
mb.ell((0, 0.0, 2.6), (0.62, 0.62, 0.72), axis=(0, 0, 1))
for c, r in (((0, 0.1, 1.95), 0.45), ((0, 0.18, 1.55), 0.42), ((0, 0.25, 1.18), 0.34), ((0, 0.3, 0.86), 0.25), ((0, 0.32, 0.62), 0.16)):
    mb.ell(c, (0.26, r * 1.1, r * 1.15), axis=(0, 0, 1))
mb.cap((0, 0.02, 2.4), (0, 0.32, 0.62), 0.16)
# Beine
for (i, sx), P in BEINE.items():
    r0 = (0.15, 0.13, 0.12)[i]
    mb.cap(P[0], P[1], r0); mb.cap(P[1], P[2], r0 * 0.75)


def faerben(p):
    c = p.center
    if im_maul(c, 0.015):
        return 1, uv_g("rachen", 0.1 + 0.3 * max(0.0, min(1.0, (-0.55 - c.y) / 0.35)))
    if c.y < -0.55 and c.z > 2.95:
        return 0, uv_s(rnd.choice(("p0", "p1", "p1", "p2")))
    return None


body = mb.mesh(6500, faerben)
OF = Oberflaeche(body)

# ---------------------------------------------------------------- Augen
AUGEN = {}
for sx in (-1, 1):
    ziel = V((sx * 0.22, -0.6, 3.42)); von = V((sx * 0.45, -2.2, 3.5))
    AUGEN[sx] = OF.treffer(von, ziel - von)


def gesperrt(p, n):
    for sx, (q, nq) in AUGEN.items():
        if q is not None and (p - q).length < 0.22: return True
    if p.y < -0.62 and p.z < 3.28: return True       # keine Platten auf den Kiefern
    return im_maul(p, 0.04)


# ---------------------------------------------------------------- Platten + kleine Kristalle
SCH = Geo("KM_Schuppen"); KRI = Geo("KM_Kristalle"); FL = Geo("KM_Fluegel"); ZAHN = Geo("KM_Zaehne")


def groesse(p):
    d, fl, ki = fluss(p)
    if p.z > 3.0 and p.y < -0.1: return max(0.08, min(0.16, d * 0.5))       # Kopf
    if ki > 0: return max(0.08, min(0.18, d * 0.9))                         # Beine
    return max(0.1, min(0.26, d * 0.62))


for p, n, L in streuen(OF, 30000, groesse, gesperrt, abstand=0.5, zelle=0.08):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, n, fl, L, L * 0.82, L * 0.08, rnd.choice((0, 0, 1, 1, 2)))
    if n.z > -0.3 and ki == 0 and p.z < 2.4 and abs(n.x) > 0.45 and rnd.random() < 0.18:
        kristall(KRI, p, n * 0.8 + fl * 0.4, L * rnd.uniform(1.0, 1.5), L * 0.22, rnd.choice(("kcyan", "kmix")), flach=0.6)

# Brust-Chevrons
for k in range(5):
    t = k / 4
    innen = V((0, 0.0, 2.95 - 0.55 * t))
    for sx in (-1, 1):
        q, n = OF.punkt(innen + V((sx * 0.08, 0, 0)), V((sx * 0.45, -1, 0)))
        if q is not None: schuppe(SCH, q + n * 0.02, n, V((-sx * 0.7, 0, -1)), 0.32 - t * 0.05, 0.26, 0.05, 2)

# Hinterleib: Ringplatten je Segment (heller Rand) + Cyan-Kristallplaettchen an den Seiten
for zc, r in ((1.95, 0.45), (1.55, 0.42), (1.18, 0.34), (0.86, 0.25)):
    for k in range(12):
        w = k / 12 * 2 * math.pi
        q, n = OF.punkt(V((0, 0.2, zc - 0.12)), V((math.cos(w), math.sin(w), -0.15)))
        if q is not None: schuppe(SCH, q + n * 0.02, n, V((0, 0, -1)), r * 0.55, r * 0.5, 0.035, 2 if k % 2 else 1)
    for sx in (-1, 1):
        for dy in (-0.35, 0.35):
            q, n = OF.punkt(V((0, 0.2, zc)), V((sx, dy, -0.1)))
            if q is not None: kristall(KRI, q, n + V((0, 0, -0.6)), r * 0.7, r * 0.18, "kcyan" if dy < 0 else "kmag", flach=0.45)
# Stachel
kristall(KRI, V((0, 0.33, 0.62)), V((0, 0.08, -1)), 0.85, 0.15, "kmag", flach=0.7, versenkt=0.25, n=6)
for sx in (-1, 1):
    kristall(KRI, V((sx * 0.08, 0.33, 0.68)), V((sx * 0.5, 0.05, -1)), 0.4, 0.07, "kmix", flach=0.6)

# Pelzkragen: lange, spitze Fellbueschel in Ringen um den Hals und den Hinterkopf (zeigen nach unten/aussen)
for zr, rad_L, n_ in ((3.5, 0.42, 18), (3.32, 0.5, 22), (3.15, 0.56, 24), (2.98, 0.55, 24), (2.82, 0.46, 20), (3.62, 0.36, 14)):
    for k in range(n_):
        w = (k + (0.5 if zr in (3.12, 2.82) else 0)) / n_ * 2 * math.pi
        aus = V((math.cos(w), math.sin(w), 0.1))
        if zr > 3.55 and aus.y < 0.15: continue        # Oberkopf nur hinten
        if zr > 3.1 and aus.y < -0.15: continue         # Gesicht frei lassen (Augen, Schnabel)
        if aus.y < -0.75: continue                      # vorne unterm Kinn frei
        q, n = OF.punkt(V((0, -0.08, zr)), aus)
        if q is None: continue
        L = rad_L * rnd.uniform(0.85, 1.15)
        schuppe(SCH, q + n * 0.04, (n + aus * 0.6).normalized(), V((0, 0, -1)) + aus * 0.9, L, L * 0.5, 0.07, rnd.choice((0, 1, 1, 2)))

# Augen + Brauen
for sx, (p, n) in AUGEN.items():
    if p is None: print("AUGE fehlt", sx); continue
    o = V((sx, 0, 0)); o = (o - n * o.dot(n)).normalized(); u = n.cross(o).normalized()
    if u.z < 0: u = -u
    um = [p - o * 0.2 - u * 0.03, p + u * 0.16 + o * 0.03, p + o * 0.26 + u * 0.13, p + o * 0.1 - u * 0.1, p - u * 0.13 - o * 0.07]
    p = p + n * 0.035
    top = p + n * 0.09
    for k in range(5):
        KRI.face([um[k], um[(k + 1) % 5], top], [uv_g("auge_m", 0.1), uv_g("auge_m", 0.1), uv_g("auge_m", 0.95)], 3, innen=p - n * 0.2)
    prisma(SCH, p - o * 0.18 + u * 0.15 - n * 0.01, p + o * 0.24 + u * 0.27 - n * 0.01, 0.045, 0.035, uv_s("p3"), n=4)
    for innen, d, L, gr in (((sx * 0.2, -0.45, 3.3), (sx * 1, -0.2, -0.35), 0.32, "kcyan"), ((sx * 0.2, -0.4, 3.2), (sx * 0.8, -0.1, -0.8), 0.26, "kmag"),
                            ((sx * 0.2, -0.35, 3.5), (sx * 1, 0.1, 0.45), 0.34, "kmix")):
        q, nq = OF.punkt(V(innen), V(d))
        if q is not None: kristall(KRI, q, V(d), L, L * 0.2, gr, flach=0.6)

# Stirnkristall
q, nq = OF.punkt(V((0, -0.45, 3.6)), V((0, -0.4, 1)))
if q is not None: kristall(KRI, q, V((0, -0.1, 1)), 0.3, 0.07, "kcyan", flach=0.6)

# Zaehne
for sx in (-1, 1):
    for k in range(5):
        y = -0.82 + k * 0.06; xr = 0.05 + k * 0.012; zmid = (3.17 + z_unten(y)) / 2
        for richtung in (1, -1):
            q, n = OF.treffer((sx * xr, y, zmid), (0, 0, richtung))
            if q is None or abs(q.z - zmid) > 0.15: continue
            L = (0.13 if k < 1 else 0.09) * (1 if richtung == 1 else 0.8)
            d = V((0, 0.1, -richtung)).normalized(); b = q - d * 0.015; sp = q + d * L
            d0, x0, y0 = rahmen(d)
            ring = [b + (x0 * math.cos(j * 2 * math.pi / 3) + y0 * math.sin(j * 2 * math.pi / 3)) * 0.022 for j in range(3)]
            for j in range(3): ZAHN.face([ring[j], ring[(j + 1) % 3], sp], uv_s("zahn"), 0, innen=b)

# Fuehler: Perlen-Glieder, Kristallfeder an der Spitze
for sx in (-1, 1):
    P = [V((sx * 0.12, -0.42, 3.72)), V((sx * 0.22, -0.48, 3.92)), V((sx * 0.34, -0.48, 4.12)), V((sx * 0.46, -0.44, 4.3))]
    for i in range(len(P) - 1):
        for j in range(2):
            a = P[i] + (P[i + 1] - P[i]) * (j / 2); b = P[i] + (P[i + 1] - P[i]) * ((j + 1) / 2)
            prisma(SCH, a, b, 0.065, 0.05, uv_s("p1" if (i + j) % 2 else "p0"), n=6)
    d = (P[-1] - P[-2]).normalized()
    kristall(KRI, P[-1], d, 0.65, 0.17, "kmag", flach=0.45, versenkt=0.1, n=6)
    for s2 in (-1, 1):
        kristall(KRI, P[-1] - d * 0.05, d + V((s2 * 0.6, 0, -0.1)), 0.22, 0.05, "kmix", flach=0.5)

# Beine: Platten + Kristallkrallen + Ellbogenspitze
for (i, sx), P in BEINE.items():
    for a, b in ((P[0], P[1]), (P[1], P[2])):
        for t in (0.3, 0.7):
            c = a + (b - a) * t
            for w in (0.0, 2.1, 4.2):
                d0, x0, y0 = rahmen(b - a); aus = x0 * math.cos(w) + y0 * math.sin(w)
                q, n = OF.punkt(c, aus)
                if q is not None: schuppe(SCH, q + n * 0.01, n, b - a, 0.16, 0.13, 0.025, 1 + (i % 2))
    d = (P[2] - P[1]).normalized()
    for k in (-1, 0, 1):
        dd = (d + V((sx * 0.25 * k, -0.35, -0.2))).normalized()
        kristall(KRI, P[2] + dd * 0.04, dd, 0.26, 0.045, "kmag" if k == 0 else "kmix", versenkt=0.3)
    q, n = OF.punkt(P[1], V((sx, 0.2, 0.4)))
    if q is not None: kristall(KRI, q, n + V((0, 0.3, 0.3)), 0.22, 0.05, "kcyan")

# ---------------------------------------------------------------- Fluegel (4, Kristall-Facetten mit Augenmuster)
OBEN = dict(achse=(38, 1.55, 0.8), umriss=[(0.3, 3.0), (0.7, 3.7), (1.3, 4.3), (2.1, 4.8), (3.0, 5.15), (3.0, 4.5), (3.1, 3.9),
                    (2.8, 3.3), (2.2, 2.85), (1.5, 2.65), (0.8, 2.72)], mitte=(1.85, 3.85))
UNTEN = dict(achse=(-4, 1.15, 0.5), umriss=[(0.35, 2.62), (1.0, 2.78), (1.8, 2.88), (2.5, 2.78), (2.98, 2.4), (2.62, 2.0), (2.0, 1.75),
                     (1.4, 1.7), (0.8, 1.95), (0.4, 2.3)], mitte=(1.68, 2.36))
def drehen(fd, grad, streck, wurzel=(0.3, 3.0)):
    """Fluegel um die Wurzel drehen (in der Vorderebene) und entlang der Achse strecken."""
    a = math.radians(grad); ca, sa = math.cos(a), math.sin(a)
    def t(x, z):
        dx, dz = (x - wurzel[0]) * streck, (z - wurzel[1]) * streck
        return (wurzel[0] + dx * ca - dz * sa, wurzel[1] + dx * sa + dz * ca)
    fd["umriss"] = [t(x, z) for x, z in fd["umriss"]]; fd["mitte"] = t(*fd["mitte"])
    w, A_, B_ = fd["achse"]; fd["achse"] = (w + grad, A_ * streck, B_ * streck)


drehen(OBEN, 12, 1.1)
RINGE = [(1.0, 0.04, 0), (0.8, 0.3, 2), (0.64, 0.6, 2), (0.5, 0.42, 2), (0.36, 0.78, 2), (0.2, 1.0, 1)]


def wpunkt(sx, x, z, versatz=0.0):
    return V((sx * x, 0.2 + 0.42 * x + versatz, z))


for sx in (-1, 1):
    for fl_def in (OBEN, UNTEN):
        U = fl_def["umriss"]; cx, cz = fl_def["mitte"]; n_ = len(U)
        ringe = []
        for ri, (s, t, _m) in enumerate(RINGE):
            ring = []
            wa, A_, B_ = fl_def["achse"]; ax = (math.cos(math.radians(wa)), math.sin(math.radians(wa)))
            mischen = max(0.0, min(1.0, (0.86 - s) / 0.2))
            for k, (x, z) in enumerate(U):
                xx, zz = cx + (x - cx) * s, cz + (z - cz) * s
                dx, dz = x - cx, z - cz
                lu = dx * ax[0] + dz * ax[1]; lv = -dx * ax[1] + dz * ax[0]
                ln = math.hypot(lu, lv) or 1.0
                r = 1.0 / (abs(lu / ln) / A_ + abs(lv / ln) / B_)
                ru, rv = lu / ln * r * s, lv / ln * r * s
                rx, rz = cx + ru * ax[0] - rv * ax[1], cz + ru * ax[1] + rv * ax[0]
                xx, zz = xx + (rx - xx) * mischen, zz + (rz - zz) * mischen
                ring.append(wpunkt(sx, xx, zz, (0.03 if (k + ri) % 2 else -0.02) if ri > 0 else 0.0))
            ringe.append(ring)
        mitte = wpunkt(sx, cx, cz, -0.04)

        def wface(P, U_, mat):
            nn = (P[1] - P[0]).cross(P[2] - P[0])
            nn = nn.normalized() * 0.012 if nn.length > 1e-9 else V((0, 0.012, 0))
            FL.face([q + nn for q in P], U_, mat)
            FL.face([q - nn for q in reversed(P)], list(reversed(U_)), mat)
        for ri in range(len(RINGE)):
            t0, mat = RINGE[ri][1], RINGE[ri][2]
            for k in range(n_):
                k2 = (k + 1) % n_; o = (-0.05 if k % 2 else 0.03) if ri else 0.0     # Facetten hell/dunkel
                A, B = ringe[ri][k], ringe[ri][k2]
                uv = uv_g("flg", t0 + o)
                if ri + 1 < len(RINGE):
                    wface([A, B, ringe[ri + 1][k2], ringe[ri + 1][k]], [uv] * 4, mat)
                else:
                    wface([A, B, mitte], [uv, uv, uv_g("flg", 1.0)], mat)
        # dunkle Linien zwischen allen Baendern + Strahlen von der Wurzel
        for ri in range(1, len(RINGE)):
            r1 = ringe[ri]
            for k in range(n_):
                prisma(FL, r1[k], r1[(k + 1) % n_], 0.024 if ri == 1 else 0.016, 0.024 if ri == 1 else 0.016, uv_s("k1"), n=4)
        # blaue Kristallfacetten im zweiten Band, flach nach aussen zeigend
        for k in range(1, n_):
            a = ringe[2][k]; b = ringe[1][k]
            aus = b - a
            if aus.length < 1e-4: continue
            kristall(FL, a + (b - a) * 0.15, aus, aus.length * 1.25, 0.07, rnd.choice(("kcyan", "kcyan", "kmix")), flach=0.3, versenkt=0.05)
        wurzel = ringe[0][0]
        for k in range(2, n_ - 1, 2):
            prisma(FL, wurzel, ringe[0][k], 0.03, 0.012, uv_s("knochen"), n=4)
        # Kristallsplitter am Rand (oben cyan, unten magenta), zwischen den Ecken kleinere
        for k in range(1, n_):
            p = ringe[0][k]; c = mitte
            aus = (p - c); aus.y = 0; aus.normalize()
            oben = (U[k][1] - cz) > 0
            L = rnd.uniform(0.6, 0.95) * (1.0 if fl_def is OBEN else 0.85)
            kristall(FL, p, aus + V((0, -0.1, 0)), L, 0.17, "kcyan" if oben else rnd.choice(("kmag", "kmix")), flach=0.25, versenkt=0.45)
            q = (ringe[0][k] + ringe[0][(k + 1) % n_]) / 2
            if (k + 1) % n_ != 0:
                aus2 = (q - c); aus2.y = 0; aus2.normalize()
                kristall(FL, q, aus2 + V((0, -0.1, 0)), L * 0.75, 0.15, "kcyan" if oben else "kmag", flach=0.25, versenkt=0.45)
                for tt in (0.25, 0.75):
                    q2 = ringe[0][k] + (ringe[0][(k + 1) % n_] - ringe[0][k]) * tt
                    a3 = (q2 - c); a3.y = 0; a3.normalize()
                    kristall(FL, q2, a3 + V((0, -0.1, 0)), L * 0.5, 0.11, "kmix" if oben else "kcyan", flach=0.25, versenkt=0.45)
    # lange Kristallklingen zwischen oberem und unterem Fluegel (zeigen nach aussen/unten)
    for wdeg, L, gr in ((-30, 1.9, "kcyan"), (-42, 1.7, "kmix"), (-54, 1.45, "kcyan"), (-66, 1.15, "kmag"), (-78, 0.9, "kmix")):
        a = math.radians(wdeg)
        kristall(FL, wpunkt(sx, 0.45, 2.05), V((sx * math.cos(a), 0.45, math.sin(a))), L, 0.16, gr, flach=0.28, versenkt=0.1)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj() + FL.obj()
ANSICHTEN = [("vorne", (0, -11.5, 2.8), (0, 0.3, 2.5)), ("seite", (11.5, 0.3, 2.8), (0, 0.3, 2.5)),
             ("hinten", (0, 12.0, 2.9), (0, 0.3, 2.5)), ("schraeg", (7.2, -8.2, 3.6), (0, 0.3, 2.5)),
             ("kopf", (1.5, -3.4, 3.7), (0, -0.4, 3.3)), ("kopf_vorne", (0, -4.0, 3.45), (0, -0.4, 3.3)),
             ("kopf_seite", (3.4, -0.45, 3.45), (0, -0.45, 3.3))]
szene_rendern(ANSICHTEN, "kristallmotte.blend", "km", nur=ARGS[1] if len(ARGS) > 1 else None)
