# Kristall-Echse (Bubble Safari, Kristallhoehle, Selten) nach Konzept BubbleSafari/Konzepte/detailblatt-kristallechse.webp
# Lang und flach, gespreizte Beine, grosse Kristallreihe auf Ruecken/Schwanz, Krone nach hinten, offenes Maul, magenta Augen,
# heller Bauch, Kristallklinge am Schwanz. Front -Y, oben +Z.
import os, math
TIERNAME = "kristallechse"; PREFIX = "KEC"; SEED = 53
EXTRA_GRAD = {"auge_m": ["#b0108a", "#ff30d0", "#ff70e8", "#ffb8f4"]}
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

SPINE = [V(p) for p in [(0, -2.5, 0.76), (0, -2.0, 0.86), (0, -1.65, 0.92), (0, -1.25, 0.82), (0, -0.8, 0.74), (0, 0.0, 0.72),
                        (0, 0.8, 0.74), (0, 1.4, 0.66), (0, 1.95, 0.55), (0, 2.45, 0.47), (0, 2.9, 0.45)]]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.45, -0.85, 0.66)), V((sx * 1.0, -0.95, 0.62)), V((sx * 1.1, -1.05, 0.26)), V((sx * 1.15, -1.2, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.45, 0.75, 0.64)), V((sx * 1.0, 0.75, 0.6)), V((sx * 1.1, 0.9, 0.26)), V((sx * 1.15, 1.05, 0.1))]
fluss = ketten_fluss([SPINE] + list(BEINE.values()))


def z_unten(y): return 0.6 + (y + 2.12) * 0.4


def im_maul(p, rand=0.0):
    return p.y < -1.95 and abs(p.x) < 0.2 + rand and z_unten(p.y) - 0.03 - rand < p.z < 0.72 + rand


mb = MB(res=0.04)
mb.ell((0, -0.6, 0.78), (0.78, 0.68, 0.55), axis=(0, 1, 0))
mb.ell((0, 0.35, 0.76), (0.72, 0.64, 0.52), axis=(0, 1, 0))
mb.cap(SPINE[3], SPINE[4], 0.4); mb.cap(SPINE[2], SPINE[3], 0.36)
mb.kbox((0, -1.75, 0.95), 0.42, 0.52, 0.4, 0, typ='ELLIPSOID')
mb.kbox((0, -2.2, 0.82), 0.38, 0.3, 0.12, 6, 0.08)
mb.kbox((0, -2.56, 0.77), 0.1, 0.16, 0.08, 10, 0.05)
mb.kbox((0, -2.12, 0.52), 0.36, 0.26, 0.07, 22, 0.05)
mb.kbox((0, -2.25, 0.66), 0.42, 0.2, 0.07, 12, 0.04, neg=True)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.32); mb.cap(P[1], P[2], 0.27); mb.cap(P[2], P[3] + V((0, 0, 0.06)), 0.22)
    mb.ell(P[3] + V((0, -0.08, 0)), (0.24, 0.2, 0.1), axis=(0, 1, 0))
mb.cap(SPINE[6], SPINE[7], 0.46)
rad = [0.42, 0.34, 0.25, 0.16, 0.1]
for i in range(7, 10): mb.cap(SPINE[i], SPINE[i + 1], rad[i - 7])


def faerben(p):
    c = p.center
    if im_maul(c, 0.015): return 1, uv_g("rachen", 0.1 + 0.3 * max(0, min(1, (-1.95 - c.y) / 0.5)))
    if c.z < 0.42 and -1.6 < c.y < 2.4 and abs(c.x) < 0.5: return 0, uv_s(rnd.choice(("p3", "p4")))
    if c.y < -2.0 and c.z > 0.5: return 0, uv_s(rnd.choice(("p0", "p1", "p2")))
    return None


body = mb.mesh(6500, faerben)
OF = Oberflaeche(body)
SCH = Geo("KEC_Schuppen"); KRI = Geo("KEC_Kristalle"); ZAHN = Geo("KEC_Zaehne")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.3, -2.0, 1.0), (sx * 1.0, -3.2, 1.1), (0, 1, 0.15), gr=0.13, grad="auge_m") for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.17: return True
    if p.y < -2.05 and p.z < 0.85: return True
    if p.z < 0.4 and -1.6 < p.y < 2.4 and abs(p.x) < 0.5: return True
    return im_maul(p, 0.04)


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.4: return max(0.1, min(0.2, d * 0.5))
    return max(0.12, min(0.3, d * 0.75))


for p, n, L in streuen(OF, 26000, groesse, gesperrt, abstand=0.52, zelle=0.08):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, n, fl, L, L * 0.82, L * 0.09, rnd.choice((0, 0, 1, 1, 2)))

# Bauchplatten
for k in range(26):
    y = -1.4 + k * 0.15
    if y > 2.3: break
    q, n = OF.punkt(V((0, y, 0.6)), V((0, 0, -1)))
    if q is not None: schuppe(SCH, q, n, V((0, 1, 0)), 0.17, 0.55 if y < 1.0 else 0.35, 0.025, 2)

# grosse Ruecken-/Schwanzreihe + Seitenreihen, Schwanzklinge
rueckenreihe(KRI, OF, SPINE[3:], lambda rel: (0.8 + rel * 2.5) if rel < 0.2 else (1.3 - (rel - 0.2) * 1.0),
             schritt=0.3, lean=0.45, seiten=0.5, gradfolge=("kcyan", "kmag", "kmix"), dick=0.24)
pe, te = SPINE[-1], (SPINE[-1] - SPINE[-2]).normalized()
kristall(KRI, pe - te * 0.08, te + Z * 0.15, 1.2, 0.28, "kmix", flach=0.45, versenkt=0.1, n=6)
for sx in (-1, 1): kristall(KRI, pe - te * 0.25, te + V((sx * 0.6, 0, 0.3)), 0.45, 0.1, "kmag", flach=0.5)

# Kopf: Krone, Wangen, Zaehne
HC = V((0, -1.75, 0.95))
krone(KRI, OF, HC, [((0, 0.7, 1), 0.85, "kcyan"), ((0, 1, 0.4), 0.7, "kmag")] +
      [((sx * a, b, c), L, g) for sx in (-1, 1) for a, b, c, L, g in ((0.4, 0.6, 1, 0.75, "kmag"), (0.8, 0.7, 0.6, 0.62, "kcyan"),
                                                                     (1, 0.6, 0.15, 0.5, "kmag"), (0.25, 0.1, 1, 0.42, "kcyan"),
                                                                     (0.6, 0.9, 0.4, 0.55, "kmix"))], dick=0.16)
for sx in (-1, 1):
    for innen, d, L, g in (((sx * 0.1, -1.9, 0.75), (sx * 1, 0.4, -0.2), 0.36, "kcyan"), ((sx * 0.1, -1.75, 0.62), (sx * 0.9, 0.5, -0.6), 0.32, "kmag")):
        q, n = OF.punkt(V(innen), V(d))
        if q is not None: kristall(KRI, q, V(d), L, L * 0.17, g)
zahnreihe(ZAHN, OF, [V((sx * (0.1 + k * 0.012), -2.55 + k * 0.07, (0.72 + z_unten(-2.55 + k * 0.07)) / 2)) for sx in (-1, 1) for k in range(8)],
          lambda k: 0.15 if k % 8 < 1 else 0.1, lambda k: 0.12 if k % 8 < 1 else 0.08, r=0.025, max_abst=0.25)

# Beine: Krallen + Kristalle oben
for (art, sx), P in BEINE.items():
    krallen(KRI, P[3] + V((0, -0.18, 0)), (sx * 0.2, -1, 0), n=4, spreiz=0.1, L=0.26, r=0.06, grad="kmag")
    q, n = OF.punkt(P[1], V((sx, 0, 1)))
    if q is not None: buendel(KRI, q, V((sx * 0.6, 0.2, 1)), 0.4, 0.08, "kcyan")

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -2.0, 0.85), 0.75), TIERNAME + ".blend", "kec", nur=ARGS[1] if len(ARGS) > 1 else None)
