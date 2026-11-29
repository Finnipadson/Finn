# Fennek (Bubble Safari, Wuestenoase, Gewoehnlich) nach Konzept BubbleSafari/Konzepte/detailblatt-fennek.webp
# Riesige Ohren (Goldrand, Tuerkis, Bernstein-Glut), Ohrringe mit Quasten, Stirnstein, Kragen mit Anch, Goldbaender an den Beinen,
# buschiger Schwanz mit Bernstein-Kristall. Front -Y, oben +Z.
import os, math
TIERNAME = "fennek"; PREFIX = "WFE"; SEED = 101
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

RUMPF = [V((0, -1.22, 1.32)), V((0, -0.7, 1.45)), V((0, -0.45, 1.1)), V((0, 0.05, 0.9)), V((0, 0.45, 0.85))]
SCHWANZ = [V((0, 0.6, 0.88)), V((0, 1.0, 0.95)), V((0, 1.35, 1.12)), V((0, 1.6, 1.38))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.25, -0.4, 0.78)), V((sx * 0.28, -0.45, 0.42)), V((sx * 0.3, -0.5, 0.08))]
    BEINE[("h", sx)] = [V((sx * 0.27, 0.4, 0.75)), V((sx * 0.3, 0.52, 0.42)), V((sx * 0.3, 0.42, 0.08))]
fluss = ketten_fluss([RUMPF + SCHWANZ] + list(BEINE.values()))


def im_maul(p, rand=0.0):
    return p.y < -0.95 and abs(p.x) < 0.08 + rand and 1.17 - rand < p.z < 1.25 + rand


mb = MB(res=0.03)
mb.ell((0, 0.05, 0.88), (0.55, 0.42, 0.42), axis=(0, 1, 0))
mb.ell((0, -0.35, 0.98), (0.4, 0.42, 0.46), axis=(0, 1, 0))
mb.ell((0, 0.4, 0.86), (0.38, 0.42, 0.4), axis=(0, 1, 0))
mb.cap((0, -0.4, 1.05), (0, -0.62, 1.32), 0.3)
mb.kbox((0, -0.72, 1.5), 0.44, 0.58, 0.5, 0, typ='ELLIPSOID')
mb.kbox((0, -1.08, 1.36), 0.2, 0.17, 0.12, 18, 0.05)
mb.kbox((0, -1.26, 1.33), 0.06, 0.07, 0.06, 18, 0.03)
mb.kbox((0, -0.98, 1.18), 0.14, 0.12, 0.04, 25, 0.03)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.14); mb.cap(P[1], P[2] + V((0, 0, 0.05)), 0.12)
    mb.ell(P[2] + V((0, -0.06, -0.01)), (0.13, 0.12, 0.07), axis=(0, 1, 0))
    if art == "h": mb.ell((sx * 0.25, 0.4, 0.68), (0.25, 0.18, 0.26), axis=(0, 1, 0))
for i in range(3): mb.cap(SCHWANZ[i], SCHWANZ[i + 1], (0.2, 0.26, 0.24)[i])


def faerben(p):
    c = p.center
    if c.y < -0.95 and c.z > 1.15: return 0, uv_s("p0")
    return 0, uv_s("p1" if rnd.random() < 0.5 else "k1")


body = mb.mesh(5500, faerben)
OF = Oberflaeche(body)
SCH = Geo("WFE_Schuppen"); KRI = Geo("WFE_Kristalle"); ZAHN = Geo("WFE_Zaehne")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.22, -1.05, 1.55), (sx * 0.5, -2.4, 1.62), (sx, 0, 0), gr=0.14) for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.14: return True
    return p.y < -1.0 and p.z < 1.42


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -0.5 and p.z > 1.15: return max(0.12, min(0.2, d * 0.55))
    return max(0.22, min(0.42, d * 1.3))


for p, n, L in streuen(OF, 20000, groesse, gesperrt, abstand=0.5, zelle=0.06):
    d, fl, ki = fluss(p)
    hell = p.z > 0.55 and (n.z > 0.1 or p.y < -0.3)
    schuppe(SCH, p, (n + fl * 0.25).normalized(), fl, L * 1.15, L * 0.75, L * 0.13, 0, farben=PLATTE_HELL if hell else PLATTE_DUNKEL)
for z, L, nn in ((1.35, 0.32, 14), (1.2, 0.36, 16)):
    fellring(SCH, OF, (0, -0.7), z, nn, L, aus_filter=lambda a: -0.6 < a.y < 0.6 and abs(a.x) > 0.55, flow=V((0, 0.3, -0.3)), lift=1.0, breite=0.45, basen=(0,))

# Ohren: Goldrand, Tuerkis-Band, Bernstein-Glut
OHR = [(-0.3, 0.0), (0.3, 0.0), (0.45, 0.4), (0.42, 0.85), (0.25, 1.3), (0.05, 1.6), (-0.15, 1.35), (-0.35, 0.85), (-0.42, 0.4)]
OHR = [(a * 1.3, b * 0.82) for a, b in OHR]
for sx in (-1, 1):
    U = V((sx * 0.7, 0.12, 1)).normalized(); S = U.cross(V((sx * 0.45, -0.9, 0)).normalized()).normalized()
    blatt(KRI, V((sx * 0.3, -0.62, 1.82)), U, S, OHR,
          [(1.0, ("p3", 0), 0), (0.86, ("kcyan", 0.55), 1), (0.72, ("kmag", 0.45), 1), (0.48, ("kmag", 0.7), 1), (0.24, ("kmag", 0.92), 1)],
          rueck_uv=uv_s("p1"), dicke=0.03, woelbung=-0.07)
    ohrring(KRI, V((sx * 0.6, -0.72, 1.66)), r=0.08, L=0.24)

# Stirnstein, Kragen mit Anch, Zaehne
q, n = OF.punkt(V((0, -0.85, 1.6)), V((0, -0.6, 0.8)))
if q is not None: fassung(KRI, q, n, gr=0.09, grad="kmag")
kragen(KRI, V((0, -0.5, 1.08)), V((0, -0.6, 0.8)), 0.33, n=14, breite=0.05)
q, n = OF.punkt(V((0, -0.5, 0.98)), V((0, -1, -0.2)))
if q is not None:
    fassung(KRI, q, n, gr=0.06, grad="kcyan")
    ankh(KRI, q + V((0, -0.06, -0.2)), gr=0.26)
for sx in (-1, 1): zahn(ZAHN, V((sx * 0.06, -1.1, 1.22)), (0, -0.1, -1), 0.09, 0.02)

for sx in (-1, 1):
    ruestung(KRI, OF, V((sx * 0.25, -0.35, 0.95)), V((sx, -0.2, 0.3)), 0.34, lagen=1)
    ruestung(KRI, OF, V((sx * 0.25, 0.4, 0.85)), V((sx, 0.2, 0.3)), 0.32, lagen=1, stein="kmag")
# Beine: Goldbaender, Bernstein-Steine vorne, Krallen
for (art, sx), P in BEINE.items():
    band(KRI, P[1], P[2], 0.45, 0.135, breite=0.05)
    band(KRI, P[0], P[1], 0.55, 0.155, breite=0.04)
    if art == "v":
        q, n = OF.punkt(P[1] + (P[2] - P[1]) * 0.25, V((0, -1, 0)))
        if q is not None: fassung(KRI, q, n, gr=0.06, grad="kmag")
    krallen(KRI, P[2] + V((0, -0.13, -0.02)), (0, -1, 0), n=4, spreiz=0.06, L=0.14, r=0.035, grad="kmag")
# Ruecken: goldgefasste Chevron-Platten, Schwanz: Tuerkis-Stein + Bernstein-Spitze
for k in range(5):
    p, t = pfad_punkt(RUMPF[2:], pfad_laenge(RUMPF[2:]) * (k + 0.5) / 5)
    q, n = OF.punkt(p, V((0, 0, 1)))
    if q is not None: schuppe(SCH, q + n * 0.02, n, t, 0.32, 0.36, 0.05, 0, farben=("p1", "p0", "p3"))
q, n = OF.punkt(SCHWANZ[1], V((0, -0.2, 1)))
if q is not None: fassung(KRI, q, n, gr=0.08, grad="kcyan")
te = (SCHWANZ[-1] - SCHWANZ[-2]).normalized()
kristall(KRI, SCHWANZ[-1] - te * 0.05, te, 0.6, 0.18, "kmag", flach=0.6, versenkt=0.1, n=6)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -0.8, 1.5), 0.6), TIERNAME + ".blend", "wfe", nur=ARGS[1] if len(ARGS) > 1 else None)
