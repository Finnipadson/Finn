# Sphinx-Katze (Bubble Safari, Wuestenoase, Mythisch) nach Konzept BubbleSafari/Konzepte/detailblatt-sphinxkatze.webp
# Loewenkoerper, gestreiftes Pharao-Kopftuch (Tuerkis/Gold), Federfluegel mit Tuerkis-Spitzen, breiter Goldkragen,
# Goldbaender mit Bernstein, gestreifter Schwanz mit Anch. Front -Y, oben +Z.
import os, math
TIERNAME = "sphinxkatze"; PREFIX = "WSK"; SEED = 161
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

SPINE = [V(p) for p in [(0, -2.3, 2.15), (0, -1.85, 2.35), (0, -1.45, 2.05), (0, -0.9, 1.85), (0, 0.0, 1.7), (0, 0.85, 1.72)]]
SCHWANZ = [V(p) for p in [(0, 1.0, 1.65), (0, 1.55, 1.35), (0, 2.0, 1.5), (0, 2.2, 1.95)]]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.42, -0.85, 1.4)), V((sx * 0.46, -0.85, 0.75)), V((sx * 0.46, -0.95, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.44, 0.78, 1.4)), V((sx * 0.48, 0.5, 0.82)), V((sx * 0.48, 0.92, 0.42)), V((sx * 0.48, 0.82, 0.1))]
fluss = ketten_fluss([SPINE + SCHWANZ] + list(BEINE.values()))
HAUBE = V((0, -1.72, 2.4))


def in_haube(c):
    """Kopftuch: ganzer Oberkopf + Hinterkopf, nur das Gesicht vorne bleibt frei."""
    if not (c.z > 2.2 and -2.2 < c.y < -1.15): return False
    gesicht = c.y < -1.98 and abs(c.x) < 0.3 and c.z < 2.62
    return not gesicht


def faerben(p):
    c = p.center
    if (in_haube(c) and not (c.y < -1.95 and abs(c.x) < 0.28 and c.z < 2.55)) or (abs(c.x) > 0.25 and -1.95 < c.y < -1.4 and 1.75 < c.z < 2.3):
        return 0, uv_s("tuerkis" if int((c.z + 5) * 7) % 2 else "p3")
    if c.y < -2.0: return 0, uv_s("p0")
    return 0, uv_s("p1" if rnd.random() < 0.5 else "k1")


mb = MB(res=0.04)
mb.ell((0, -0.75, 1.55), (0.6, 0.58, 0.64), axis=(0, 1, 0))
mb.ell((0, 0.1, 1.52), (0.72, 0.5, 0.52), axis=(0, 1, 0))
mb.ell((0, 0.75, 1.55), (0.5, 0.52, 0.54), axis=(0, 1, 0))
mb.cap(SPINE[2], SPINE[3], 0.46); mb.cap(SPINE[1], SPINE[2], 0.38)
mb.kbox((0, -1.88, 2.3), 0.36, 0.42, 0.38, 0, typ='ELLIPSOID')
mb.kbox((0, -2.2, 2.18), 0.2, 0.22, 0.14, 12, 0.06)
mb.kbox((0, -2.37, 2.15), 0.06, 0.1, 0.07, 12, 0.03)
mb.kbox((0, -1.72, 2.45), 0.48, 0.58, 0.46, -10, typ='ELLIPSOID')       # Kopftuch (Haube)
for sx in (-1, 1):
    mb.cap(V((sx * 0.4, -1.85, 2.25)), V((sx * 0.42, -1.78, 1.75)), 0.16)  # Laschen vorne
    for i, P in ((0, BEINE[("v", sx)]), (1, BEINE[("h", sx)])):
        for j in range(len(P) - 1):
            mb.cap(P[j], P[j + 1] + (V((0, 0, 0.06)) if j == len(P) - 2 else V()), (0.28, 0.22, 0.2)[min(j, 2)])
        mb.ell(P[-1] + V((0, -0.08, 0)), (0.24, 0.2, 0.11), axis=(0, 1, 0))
    mb.ell((sx * 0.4, 0.72, 1.25), (0.42, 0.28, 0.44), axis=(0, 1, -0.3))
for i in range(3): mb.cap(SCHWANZ[i], SCHWANZ[i + 1], 0.12)
body = mb.mesh(7000, faerben)
OF = Oberflaeche(body)
SCH = Geo("WSK_Schuppen"); KRI = Geo("WSK_Kristalle"); FL = Geo("WSK_Fluegel")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.2, -2.15, 2.37), (sx * 0.7, -3.5, 2.45), (sx, 0.3, 0), gr=0.11) for sx in (-1, 1)]
for a in AUGEN:
    if a: p, n = a; prisma(SCH, p + V((0, 0.02, -0.07)), p + V((0, 0.2, -0.22)), 0.018, 0.008, uv_s("schwarz"), n=4)


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.14: return True
    if in_haube(p) or (abs(p.x) > 0.25 and -1.95 < p.y < -1.4 and 1.75 < p.z < 2.3): return True
    return p.y < -2.15 and p.z < 2.3


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.6: return max(0.1, min(0.18, d * 0.5))
    return max(0.2, min(0.4, d * 1.1))


for p, n, L in streuen(OF, 22000, groesse, gesperrt, abstand=0.5, zelle=0.08):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, (n + fl * 0.2).normalized(), fl, L * 1.1, L * 0.8, L * 0.12, 0, farben=PLATTE_HELL if n.z > -0.2 else PLATTE_DUNKEL)

# Kopftuch: Stirnband + Bernstein-Stein, Ohren, Laschen-Quasten, Streifen am Hinterkopf als Goldkante
q, n = OF.punkt(V((0, -2.0, 2.55)), V((0, -0.6, 0.8)))
if q is not None: fassung(KRI, q, n, gr=0.11, grad="kmag")
for sx in (-1, 1):
    q, n = OF.punkt(V((sx * 0.2, -1.85, 2.6)), V((sx * 0.4, 0.1, 1)))
    if q is not None: kristall(SCH, q, V((sx * 0.35, 0.1, 1)), 0.4, 0.13, "haut", flach=0.45, n=4)
    quaste(KRI, V((sx * 0.42, -1.82, 1.62)), L=0.2)
# Breiter Goldkragen (Wesech) mit Steinen + Anch am Schwanz
kragen(KRI, V((0, -1.35, 1.95)), V((0, -0.75, 0.6)), 0.55, n=16, breite=0.09)
kragen(KRI, V((0, -1.3, 1.85)), V((0, -0.75, 0.6)), 0.62, n=18, breite=0.06, farben=("tuerkis", "p3"))
q, n = OF.punkt(V((0, -1.3, 1.75)), V((0, -1, -0.2)))
if q is not None: fassung(KRI, q + n * 0.08, n, gr=0.13, grad="kmag")
for i in range(3):
    prisma(KRI, SCHWANZ[i] + (SCHWANZ[i + 1] - SCHWANZ[i]) * 0.3, SCHWANZ[i] + (SCHWANZ[i + 1] - SCHWANZ[i]) * 0.45, 0.13, 0.13, uv_s("p3"), n=6)
ankh(KRI, SCHWANZ[-1] + V((0, 0, 0.32)), gr=0.5, normal=(1, 0, 0))
# Beine: Goldbaender mit Bernstein, Goldkrallen
for (art, sx), P in BEINE.items():
    band(KRI, P[-2], P[-1], 0.45, 0.215, breite=0.07)
    band(KRI, P[-2], P[-1], 0.6, 0.21, breite=0.03, farbe="tuerkis")
    q, n = OF.punkt(P[-2] + (P[-1] - P[-2]) * 0.45, V((sx * 0.3, -1, 0)))
    if q is not None: fassung(KRI, q + n * 0.04, n, gr=0.07, grad="kmag")
    krallen(KRI, P[-1] + V((0, -0.18, 0)), (0, -1, 0), n=4, spreiz=0.08, L=0.22, r=0.05, grad="kmix")
# Federfluegel
for sx in (-1, 1):
    W0, W1, W2 = V((sx * 0.4, -0.6, 2.05)), V((sx * 1.1, -0.45, 3.05)), V((sx * 2.1, -0.25, 3.55))
    federfluegel(FL, sx, W0, W1, W2, reihen=((1.0, 14), (0.75, 12), (0.52, 11), (0.32, 9)), laenge=1.45)

OBJS = [body] + SCH.obj() + KRI.obj() + FL.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.95, 2.35), 0.8), TIERNAME + ".blend", "wsk", nur=ARGS[1] if len(ARGS) > 1 else None)
