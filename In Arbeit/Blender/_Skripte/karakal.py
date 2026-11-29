# Karakal (Bubble Safari, Wuestenoase, Episch) nach Konzept BubbleSafari/Konzepte/detailblatt-karakal.webp
# Spitze Ohren mit schwarzen Pinseln + Tuerkis-Ohrsteinen, Goldkragen mit Tuerkis, Bernstein-Stacheln auf dem Ruecken,
# fauchendes Maul, Bernstein-Augen mit Lidstrich, Goldbaender an den Beinen. Front -Y, oben +Z.
import os, math
TIERNAME = "karakal"; PREFIX = "WKA"; SEED = 111
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

SPINE = [V(p) for p in [(0, -2.35, 1.85), (0, -1.85, 2.05), (0, -1.45, 1.85), (0, -0.9, 1.7), (0, 0.0, 1.6), (0, 0.8, 1.62)]]
SCHWANZ = [V(p) for p in [(0, 1.0, 1.65), (0, 1.45, 1.5), (0, 1.85, 1.45), (0, 2.15, 1.55)]]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.4, -0.85, 1.35)), V((sx * 0.45, -0.85, 0.75)), V((sx * 0.45, -0.95, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.42, 0.75, 1.35)), V((sx * 0.46, 0.5, 0.8)), V((sx * 0.46, 0.9, 0.42)), V((sx * 0.46, 0.8, 0.1))]
fluss = ketten_fluss([SPINE + SCHWANZ] + list(BEINE.values()))


def z_unten(y): return 1.72 + (y + 2.15) * 0.6


def im_maul(p, rand=0.0):
    return p.y < -1.95 and abs(p.x) < 0.13 + rand and z_unten(p.y) - 0.03 - rand < p.z < 1.87 + rand


mb = MB(res=0.04)
mb.ell((0, -0.75, 1.5), (0.6, 0.55, 0.62), axis=(0, 1, 0))
mb.ell((0, 0.1, 1.48), (0.72, 0.48, 0.5), axis=(0, 1, 0))
mb.ell((0, 0.75, 1.5), (0.48, 0.5, 0.52), axis=(0, 1, 0))
mb.cap(SPINE[2], SPINE[3], 0.44); mb.cap(SPINE[1], SPINE[2], 0.36)
mb.kbox((0, -1.85, 2.05), 0.38, 0.46, 0.4, 0, typ='ELLIPSOID')
mb.kbox((0, -2.22, 1.92), 0.22, 0.24, 0.13, 12, 0.06)
mb.kbox((0, -2.4, 1.9), 0.06, 0.1, 0.07, 12, 0.03)
mb.kbox((0, -2.15, 1.65), 0.2, 0.18, 0.05, 30, 0.04)
mb.kbox((0, -2.25, 1.8), 0.24, 0.13, 0.05, 20, 0.03, neg=True)
for (art, sx), P in BEINE.items():
    for i in range(len(P) - 1):
        mb.cap(P[i], P[i + 1] + (V((0, 0, 0.06)) if i == len(P) - 2 else V()), (0.28, 0.22, 0.2)[min(i, 2)])
    mb.ell(P[-1] + V((0, -0.08, 0)), (0.24, 0.2, 0.11), axis=(0, 1, 0))
    if art == "h": mb.ell((sx * 0.38, 0.7, 1.2), (0.4, 0.26, 0.42), axis=(0, 1, -0.3))
for i in range(3): mb.cap(SCHWANZ[i], SCHWANZ[i + 1], 0.17 - i * 0.03)


def faerben(p):
    c = p.center
    if im_maul(c, 0.015): return 1, uv_g("rachen", 0.25)
    if c.y < -2.1 and c.z > 1.75: return 0, uv_s("p0")
    return 0, uv_s("p1" if rnd.random() < 0.5 else "k1")


body = mb.mesh(6500, faerben)
OF = Oberflaeche(body)
SCH = Geo("WKA_Schuppen"); KRI = Geo("WKA_Kristalle"); ZAHN = Geo("WKA_Zaehne")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.24, -2.12, 2.12), (sx * 0.8, -3.5, 2.22), (sx, 0.4, 0), gr=0.12, grad="auge_a") for sx in (-1, 1)]
for a in AUGEN:   # dunkler Lidstrich unter dem Auge
    if a:
        p, n = a; prisma(SCH, p + V((0, 0.02, -0.08)), p + V((0, 0.2, -0.28)), 0.02, 0.01, uv_s("schwarz"), n=4)


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.15: return True
    if p.y < -2.15 and p.z < 1.98: return True
    return im_maul(p, 0.04)


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.6: return max(0.12, min(0.2, d * 0.5))
    return max(0.2, min(0.4, d * 1.1))


for p, n, L in streuen(OF, 22000, groesse, gesperrt, abstand=0.5, zelle=0.08):
    d, fl, ki = fluss(p)
    hell = n.z > -0.1 and not (ki > 0 and p.z < 0.7)
    schuppe(SCH, p, (n + fl * 0.25).normalized(), fl, L * 1.15, L * 0.75, L * 0.13, 0, farben=PLATTE_HELL if hell else PLATTE_DUNKEL)
for z, L, nn in ((2.0, 0.36, 12), (1.85, 0.4, 14)):
    fellring(SCH, OF, (0, -1.85), z, nn, L, aus_filter=lambda a: -0.5 < a.y < 0.6 and abs(a.x) > 0.6, flow=V((0, 0.4, -0.3)), lift=1.0, breite=0.45, basen=(0,))

# Ohren: spitz, dunkel, schwarze Pinsel, Ohrstein in Tuerkis
for sx in (-1, 1):
    U = V((sx * 0.3, 0.1, 1)).normalized(); S = U.cross(V((sx * 0.3, -0.95, 0)).normalized()).normalized()
    OHR = [(-0.22, 0.0), (0.22, 0.0), (0.2, 0.4), (0.08, 0.78), (0.0, 0.88), (-0.1, 0.7), (-0.2, 0.35)]
    blatt(KRI, V((sx * 0.25, -1.75, 2.32)), U, S, OHR, [(1.0, ("p1", 0), 0), (0.7, ("rachen", 0.85), 0), (0.4, ("rachen", 0.95), 0)],
          rueck_uv=uv_s("braun2"), dicke=0.04, woelbung=-0.04)
    spitze = V((sx * 0.25, -1.75, 2.32)) + U * 0.88
    for k in range(5):
        d = (U + V((sx * rnd.uniform(-0.3, 0.5), rnd.uniform(-0.2, 0.3), rnd.uniform(0, 0.4)))).normalized()
        prisma(KRI, spitze, spitze + d * rnd.uniform(0.3, 0.45), 0.03, 0.005, uv_s("schwarz"), n=4)
    ring(KRI, spitze - U * 0.05, U, 0.05, dicke=0.02)
    kristall(KRI, spitze + V((sx * 0.12, 0, -0.08)), V((0, 0, -1)), 0.28, 0.07, "kcyan", flach=0.6, versenkt=0.05, n=4)

# Stirnstein, Kragen, Ruecken-Bernstein, Zaehne
q, n = OF.punkt(V((0, -2.0, 2.22)), V((0, -0.7, 0.7)))
if q is not None: fassung(KRI, q, n, gr=0.08, grad="kmag")
kragen(KRI, V((0, -1.4, 1.84)), V((0, -0.7, 0.55)), 0.56, n=16, breite=0.09)
for sx in (-1, 1):
    ruestung(KRI, OF, V((sx * 0.3, -0.75, 1.75)), V((sx, -0.1, 0.4)), 0.55)
    ruestung(KRI, OF, V((sx * 0.3, 0.7, 1.7)), V((sx, 0.1, 0.4)), 0.5, stein="kmag")
q, n = OF.punkt(V((0, -1.4, 1.65)), V((0, -1, -0.3)))
if q is not None: fassung(KRI, q, n, gr=0.1, grad="kcyan")
rueckenreihe(KRI, OF, SPINE[2:] + SCHWANZ[:2], lambda rel: 0.42, schritt=0.28, lean=0.7, gradfolge=("kmag", "kmix"), dick=0.26, mit_buendel=False)
for sx in (-1, 1):
    zahn(ZAHN, V((sx * 0.1, -2.33, 1.82)), (0, -0.1, -1), 0.16, 0.035)
    zahn(ZAHN, V((sx * 0.09, -2.28, 1.66)), (0, -0.1, 1), 0.12, 0.03)

# Beine: Goldbaender mit Tuerkis, Krallen; Schwanzspitze
for (art, sx), P in BEINE.items():
    band(KRI, P[-2], P[-1], 0.5, 0.215, breite=0.06)
    band(KRI, P[-2], P[-1], 0.62, 0.21, breite=0.025, farbe="tuerkis")
    krallen(KRI, P[-1] + V((0, -0.18, 0)), (0, -1, 0), n=4, spreiz=0.08, L=0.2, r=0.05, grad="kmix")
te = (SCHWANZ[-1] - SCHWANZ[-2]).normalized()
band(KRI, SCHWANZ[-2], SCHWANZ[-1], 0.8, 0.12, breite=0.06)
kristall(KRI, SCHWANZ[-1], te, 0.4, 0.12, "kcyan", flach=0.6, versenkt=0.1, n=4)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.95, 2.05), 0.8), TIERNAME + ".blend", "wka", nur=ARGS[1] if len(ARGS) > 1 else None)
