# Kamel (Bubble Safari, Wuestenoase, Gewoehnlich) nach Konzept BubbleSafari/Konzepte/detailblatt-kamel.webp
# Zwei Hoecker mit Bernstein-Kristallbuendeln, Satteldecke (Tuerkis/Gold) mit Quasten, Nasenring, Goldbaender + Tuerkis an
# den Beinen, Schwanz mit Tuerkis-Stein. Front -Y, oben +Z.
import os, math
TIERNAME = "kamel"; PREFIX = "WKM"; SEED = 121
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

HALS = [V(p) for p in [(0, -2.3, 3.4), (0, -1.8, 3.55), (0, -1.55, 3.3), (0, -1.45, 2.85), (0, -1.0, 2.45)]]
RUMPF = [V((0, -0.8, 2.4)), V((0, 0.1, 2.35)), V((0, 0.95, 2.3)), V((0, 1.15, 2.1)), V((0, 1.3, 1.6))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.38, -0.75, 2.05)), V((sx * 0.38, -0.8, 1.1)), V((sx * 0.38, -0.75, 0.12))]
    BEINE[("h", sx)] = [V((sx * 0.38, 0.85, 2.05)), V((sx * 0.4, 1.0, 1.1)), V((sx * 0.38, 0.9, 0.12))]
fluss = ketten_fluss([HALS + RUMPF] + list(BEINE.values()))

mb = MB(res=0.045)
mb.ell((0, 0.1, 2.3), (1.0, 0.55, 0.52), axis=(0, 1, 0))
mb.ell((0, -0.7, 2.28), (0.5, 0.55, 0.55), axis=(0, 1, 0))
for y in (-0.35, 0.55): mb.ell((0, y, 2.82), (0.34, 0.42, 0.42), axis=(0, 1, 0))
mb.cap(HALS[4], HALS[3], 0.32); mb.cap(HALS[3], HALS[2], 0.26); mb.cap(HALS[2], HALS[1], 0.24)
mb.kbox((0, -1.8, 3.55), 0.3, 0.27, 0.27, 0, typ='ELLIPSOID')
mb.kbox((0, -2.12, 3.45), 0.24, 0.21, 0.17, 25, 0.06)
mb.kbox((0, -2.3, 3.33), 0.08, 0.17, 0.12, 30, 0.04)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.17); mb.cap(P[1], P[2] + V((0, 0, 0.08)), 0.14)
    mb.ell(P[1], (0.18, 0.19, 0.2))
    mb.ell(P[2] + V((0, -0.05, 0)), (0.22, 0.2, 0.1), axis=(0, 1, 0))
mb.cap((0, 1.05, 2.25), (0, 1.25, 1.75), 0.07)

body = mb.mesh(6500, lambda p: (0, uv_s("p0" if p.center.y < -2.05 and p.center.z > 3.2 else ("p1" if rnd.random() < 0.5 else "k1"))))
OF = Oberflaeche(body)
SCH = Geo("WKM_Schuppen"); KRI = Geo("WKM_Kristalle"); ZAHN = Geo("WKM_Zaehne")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.2, -2.0, 3.65), (sx * 0.9, -3.0, 3.75), (sx, 0.3, 0), gr=0.1, grad="auge_a") for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.13: return True
    if abs(p.x) > 0.4 and -0.6 < p.y < 0.75 and 1.85 < p.z < 2.6: return True     # Satteldecke
    return p.y < -2.2 and p.z < 3.45


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.6 and p.z > 3.1: return max(0.1, min(0.18, d * 0.5))
    return max(0.2, min(0.42, d * 1.1))


for p, n, L in streuen(OF, 22000, groesse, gesperrt, abstand=0.5, zelle=0.08):
    d, fl, ki = fluss(p)
    hell = p.z > 1.5 or p.y < -1.4
    schuppe(SCH, p, (n + fl * 0.15).normalized(), fl, L * 1.1, L * 0.85, L * 0.1, 0, farben=PLATTE_HELL if hell else PLATTE_DUNKEL)

# Hoecker: Goldrand + Bernstein-Kristallbuendel
for y in (-0.35, 0.55):
    for k in range(10):
        w = k / 10 * 2 * math.pi
        q, n = OF.punkt(V((0, y, 2.7)), V((math.cos(w), math.sin(w), 0.15)))
        if q is not None: prisma(KRI, q, q + V((math.cos(w + 1.57) * 0.12, math.sin(w + 1.57) * 0.12, 0)), 0.04, 0.04, uv_s("p3"), n=4)
    q, n = OF.punkt(V((0, y, 2.8)), V((0, 0, 1)))
    for k in range(5):
        d = (V((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), 1))).normalized()
        q2, n2 = OF.punkt(V((0, y, 2.8)) + V((d.x * 0.2, d.y * 0.2, 0)), d)
        if q2 is not None: buendel(KRI, q2, d, rnd.uniform(0.45, 0.7), 0.12, ("kmag", "kmix")[k % 2])

# Satteldecke je Seite (Gold-/Tuerkis-Baender) + Quasten am Saum
DECKE = [(-0.55, 0.3), (0.55, 0.3), (0.62, -0.2), (0.45, -0.38), (0.0, -0.28), (-0.45, -0.38), (-0.62, -0.2)]
for sx in (-1, 1):
    q, n = OF.punkt(V((0, 0.1, 2.25)), V((sx, 0, 0)))
    if q is None: continue
    N = V((sx, 0, 0)); U = V((0, 0, 1)); S = U.cross(N).normalized()
    blatt(KRI, q + N * 0.06 + V((0, 0.1, 0)), U, S, DECKE, [(1.0, ("p3", 0), 0), (0.85, ("tuerkis", 0), 0), (0.6, ("p0", 0), 0), (0.35, ("tuerkis", 0), 0)],
          rueck_uv=uv_s("p1"), dicke=0.03, woelbung=-0.02)
    for k in range(7):
        y = 0.1 + (-0.55 + k * 0.18) * (1 if sx > 0 else -1)
        quaste(KRI, V((sx * 0.6, y, 1.8 - abs(y - 0.1) * 0.1)), L=0.22)

# Kopf: Stirnstein, Nasenring, Ohrquasten; Hals-Ringe
q, n = OF.punkt(V((0, -1.85, 3.7)), V((0, -0.6, 0.8)))
if q is not None: fassung(KRI, q, n, gr=0.09, grad="kcyan")
ring(KRI, V((0, -2.36, 3.22)), (1, 0, 0), 0.09, dicke=0.02)
for sx in (-1, 1):
    q, n = OF.punkt(V((sx * 0.1, -1.7, 3.6)), V((sx, 0.2, 0.3)))
    if q is not None:
        kristall(SCH, q, V((sx * 0.6, 0.4, 0.8)), 0.22, 0.07, "haut", flach=0.5)
        ohrring(KRI, q + V((sx * 0.05, 0.05, -0.05)), r=0.06, L=0.2)
for t in (0.25, 0.6):
    p, tg = pfad_punkt(HALS[2:], pfad_laenge(HALS[2:]) * t)
    prisma(KRI, p - tg * 0.04, p + tg * 0.04, 0.31 - t * 0.05, 0.31 - t * 0.05, uv_s("p3"), n=8)
q, n = OF.punkt(V((0, -1.25, 2.3)), V((0, -1, -0.2)))
if q is not None: ankh(KRI, q + V((0, -0.08, -0.2)), gr=0.3)

for sx in (-1, 1):
    ruestung(KRI, OF, V((sx * 0.3, -0.75, 2.2)), V((sx, -0.3, 0.2)), 0.5)
    ruestung(KRI, OF, V((sx * 0.3, 0.85, 2.2)), V((sx, 0.3, 0.2)), 0.5, stein="kmag")
# Beine: Goldbaender mit Tuerkis-Stein, dunkle Hufe; Schwanzstein
for (art, sx), P in BEINE.items():
    band(KRI, P[1], P[2], 0.05, 0.2, breite=0.08)
    band(KRI, P[1], P[2], 0.85, 0.17, breite=0.05)
    q, n = OF.punkt(P[1] + V((0, 0, 0.25)), V((0, -1, 0)))
    if q is not None: fassung(KRI, q, n, gr=0.07, grad="kcyan")
kristall(KRI, V((0, 1.27, 1.7)), V((0, 0.2, -1)), 0.3, 0.09, "kcyan", flach=0.6, versenkt=0.1, n=4)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.95, 3.5), 0.75), TIERNAME + ".blend", "wkm", nur=ARGS[1] if len(ARGS) > 1 else None)
