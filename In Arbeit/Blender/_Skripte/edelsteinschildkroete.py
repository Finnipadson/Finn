# Edelstein-Schildkroete (Bubble Safari, Kristallhoehle, Ungewoehnlich) nach Konzept
#   BubbleSafari/Konzepte/detailblatt-edelsteinschildkroete.webp
# Hoher Panzer mit grossen Platten und Kristallen, Adlerschnabel mit offenem Maul, Kristallkrone, dicke Plattenbeine.
# Front -Y, oben +Z. Headless: blender -b --factory-startup --python edelsteinschildkroete.py -- <Ordner> [kopf]
import os, math
TIERNAME = "edelsteinschildkroete"; PREFIX = "KES"; SEED = 41
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

PZ = V((0, 0.15, 1.2))      # Panzermitte
MITTE = [V((0, -2.1, 1.05)), V((0, -1.55, 1.2)), V((0, -1.0, 1.1)), V((0, 0.15, 1.3)), V((0, 1.4, 0.85)), V((0, 1.95, 0.6))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.9, -0.75, 0.85)), V((sx * 1.05, -0.9, 0.45)), V((sx * 1.1, -1.0, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.9, 0.95, 0.85)), V((sx * 1.05, 1.1, 0.45)), V((sx * 1.1, 1.2, 0.1))]
fluss = ketten_fluss([MITTE] + list(BEINE.values()))


def im_maul(p, rand=0.0):
    return False


mb = MB(res=0.045)
mb.ell((0, 0.15, 1.2), (1.35, 1.05, 0.8), axis=(0, 1, 0))          # Panzer
mb.ell((0, 0.15, 0.85), (1.25, 0.95, 0.38), axis=(0, 1, 0))        # Bauchpanzer
mb.cap((0, -0.95, 1.05), (0, -1.55, 1.25), 0.42)                     # Hals
mb.kbox((0, -1.7, 1.35), 0.4, 0.5, 0.45, 0, typ='ELLIPSOID')        # Kopf
mb.kbox((0, -1.9, 1.02), 0.2, 0.22, 0.08, -5, 0.04)                 # Unterkiefer (Ansatz)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.36); mb.cap(P[1], P[2] + V((0, 0, 0.08)), 0.32)
    mb.ell(P[2] + V((0, -0.05, 0.02)), (0.32, 0.32, 0.14), axis=(0, 1, 0))
mb.cap((0, 1.35, 0.85), (0, 1.95, 0.62), 0.22)


def faerben(p):
    c = p.center
    if im_maul(c, 0.015): return 1, uv_g("rachen", 0.2)
    if c.z < 0.78 and abs(c.x) < 1.0 and -0.9 < c.y < 1.2: return 0, uv_s(rnd.choice(("p3", "p4")))  # Bauchpanzer hell
    return None


body = mb.mesh(6500, faerben)
OF = Oberflaeche(body)
SCH = Geo("KES_Schuppen"); KRI = Geo("KES_Kristalle"); ZAHN = Geo("KES_Zaehne")

AUGEN = [auge(KRI, SCH, OF, (sx * 0.3, -1.95, 1.5), (sx * 0.9, -3.3, 1.6), (sx, 0.3, 0), gr=0.15) for sx in (-1, 1)]


def im_panzer(p):
    d = p - PZ
    return (d.x / 1.05) ** 2 + (d.y / 1.35) ** 2 + (d.z / 0.8) ** 2 < 1.15 and p.z > 1.0


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.18: return True
    if p.y < -1.95 and p.z < 1.4: return True
    if p.z < 0.75 and abs(p.x) < 1.0 and -0.9 < p.y < 1.2: return True
    return im_maul(p, 0.04)


def groesse(p):
    if im_panzer(p): return 0.8
    d, fl, ki = fluss(p)
    if p.y < -1.3: return max(0.12, min(0.24, d * 0.5))
    return max(0.2, min(0.4, d * 1.0))


for p, n, L in streuen(OF, 24000, groesse, gesperrt, abstand=0.52, zelle=0.1):
    d, fl, ki = fluss(p)
    if im_panzer(p):   # grosse Panzerplatten, zeigen vom Scheitel weg
        weg = p - V((0, 0.15, 2.0)); weg.z = 0
        schuppe(SCH, p, n, weg if weg.length > 0.01 else fl, L, L * 0.9, 0.06, rnd.choice((0, 1, 1, 2)))
    else:
        schuppe(SCH, p, n, fl, L, L * 0.8, L * 0.1, rnd.choice((0, 0, 1, 2)))

# Panzerrand: helle Randplatten rundherum
for k in range(26):
    w = k / 26 * 2 * math.pi
    aus = V((math.cos(w), math.sin(w) * 1.25, 0)).normalized()
    if aus.y < -0.8 or aus.y > 0.85 and abs(aus.x) < 0.3: continue
    q, n = OF.punkt(V((0, 0.15, 0.92)), aus)
    if q is not None: schuppe(SCH, q + n * 0.03, n, V((0, 0, -1)) + aus * 0.3, 0.4, 0.36, 0.05, 2)

# Panzer-Kristalle: Kamm + zwei Ringe
rueckenreihe(KRI, OF, [V((0, -0.9, 1.4)), V((0, 0.15, 1.5)), V((0, 1.1, 1.3))],
             lambda rel: 0.9 + 0.5 * math.sin(rel * math.pi), schritt=0.85, lean=0.1, gradfolge=("kcyan", "kmag"), dick=0.24)
for elev, L, nn in ((50, 1.0, 7), (24, 0.8, 9)):
    e = math.radians(elev)
    for k in range(nn):
        w = (k + (0.5 if elev < 40 else 0)) / nn * 2 * math.pi
        d = V((math.cos(w) * math.cos(e), math.sin(w) * math.cos(e) * 1.25, math.sin(e)))
        if d.y < -0.75: continue
        q, n = OF.punkt(PZ, d)
        if q is not None: buendel(KRI, q, (n + V((0, 0, 0.5))).normalized(), L * rnd.uniform(0.85, 1.1), L * 0.24, ("kmag", "kcyan", "kmix")[k % 3])

# Kopf: Krone, Wangen, Augen, Zaehne
KM = V((0, -1.65, 1.4))
krone(KRI, OF, KM, [((0, -0.2, 1), 0.95, "kcyan"), ((0, 0.5, 1), 0.7, "kmag")] +
      [((sx * a, b, c), L, g) for sx in (-1, 1) for a, b, c, L, g in ((0.45, 0.1, 1, 0.55, "kmag"), (0.85, 0.3, 0.6, 0.48, "kcyan"),
                                                                     (1, 0.2, 0.15, 0.42, "kmag"), (0.8, 0.6, 0.6, 0.4, "kmix"))], dick=0.17)
for sx in (-1, 1):
    for innen, d, L, g in (((sx * 0.2, -1.75, 1.2), (sx * 1, 0.1, -0.3), 0.36, "kcyan"), ((sx * 0.2, -1.55, 1.1), (sx * 0.8, 0.4, -0.7), 0.3, "kmag")):
        q, n = OF.punkt(V(innen), V(d))
        if q is not None: kristall(KRI, q, V(d), L, L * 0.18, g)
# Hakenschnabel (hell, facettiert) + offenes Maul (magenta) + Zaehne
def schnabel(pfad, radien, uvn, n=5):
    for i in range(len(pfad) - 1):
        prisma(ZAHN, V(pfad[i]), V(pfad[i + 1]), radien[i], radien[i + 1], uv_s(uvn), n=n)
schnabel([(0, -1.88, 1.32), (0, -2.12, 1.28), (0, -2.32, 1.15), (0, -2.38, 0.98), (0, -2.33, 0.85)], [0.24, 0.2, 0.14, 0.08, 0.02], "p4", n=6)
schnabel([(0, -1.9, 1.0), (0, -2.12, 0.88), (0, -2.26, 0.78)], [0.2, 0.13, 0.04], "p3", n=6)
for a, b, c in (((-0.15, -1.9, 1.2), (0.15, -1.9, 1.2), (0, -2.2, 1.1)), ((-0.15, -1.9, 1.2), (0, -2.15, 0.92), (0.15, -1.9, 1.2)),
                ((-0.15, -1.9, 1.2), (-0.13, -1.92, 1.02), (0, -2.15, 0.92)), ((0.15, -1.9, 1.2), (0, -2.15, 0.92), (0.13, -1.92, 1.02))):
    KRI.face([V(a), V(b), V(c)], uv_g("rachen", 0.25), 1)
    KRI.face([V(c), V(b), V(a)], uv_g("rachen", 0.25), 1)
for sx in (-1, 1):
    for y in (-2.12, -2.02, -1.94):
        zahn(ZAHN, V((sx * 0.07, y, 1.12 - (y + 1.94) * 0.4)), (0, 0.1, -1), 0.07, 0.018)
        zahn(ZAHN, V((sx * 0.07, y, 0.93 + (y + 1.94) * 0.35)), (0, 0.1, 1), 0.06, 0.016)

# Krallen + Schwanzspitzen
for (art, sx), P in BEINE.items():
    krallen(KRI, P[2] + V((0, -0.24, 0.0)), (0, -1, 0), n=4, spreiz=0.14, L=0.3, r=0.07, grad="kmag")
for i, (p, d, L) in enumerate(((V((0, 1.6, 0.86)), V((0, 0.6, 1)), 0.35), (V((0, 1.8, 0.75)), V((0, 0.8, 0.8)), 0.3), (V((0, 1.98, 0.62)), V((0, 1, 0.2)), 0.32))):
    q, n = OF.punkt(p - V((0, 0, 0.2)), d)
    if q is not None: kristall(KRI, q, d, L, L * 0.2, "kmag" if i % 2 else "kcyan")

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.95, 1.3), 0.8), TIERNAME + ".blend", "kes", nur=ARGS[1] if len(ARGS) > 1 else None)
