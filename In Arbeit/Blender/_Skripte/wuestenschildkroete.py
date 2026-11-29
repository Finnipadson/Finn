# Wuestenschildkroete (Bubble Safari, Wuestenoase, Selten) nach Konzept BubbleSafari/Konzepte/detailblatt-wuestenschildkroete.webp
# Panzer als Stufenpyramide mit Goldkanten, Bernstein-Spitze, Tuerkis-Steine; Adlerschnabel, Kopftuch-Laschen, dicke Beine
# mit Tuerkis-Baendern und Goldkrallen, kurzer Stachelschwanz. Front -Y, oben +Z.
import os, math
TIERNAME = "wuestenschildkroete"; PREFIX = "WWS"; SEED = 141
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

MITTE = [V((0, -2.2, 1.1)), V((0, -1.7, 1.25)), V((0, -1.1, 1.05)), V((0, 0.1, 0.9)), V((0, 1.3, 0.75)), V((0, 1.85, 0.55))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.95, -0.75, 0.75)), V((sx * 1.05, -0.9, 0.4)), V((sx * 1.1, -1.0, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.95, 0.95, 0.75)), V((sx * 1.05, 1.1, 0.4)), V((sx * 1.1, 1.2, 0.1))]
fluss = ketten_fluss([MITTE] + list(BEINE.values()))

mb = MB(res=0.045)
mb.ell((0, 0.1, 0.72), (1.25, 1.0, 0.38), axis=(0, 1, 0))
mb.cap((0, -0.9, 0.9), (0, -1.6, 1.45), 0.38)
mb.kbox((0, -1.78, 1.55), 0.4, 0.48, 0.42, 0, typ='ELLIPSOID')
mb.kbox((0, -1.9, 1.02), 0.2, 0.22, 0.08, -5, 0.04)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.36); mb.cap(P[1], P[2] + V((0, 0, 0.08)), 0.32)
    mb.ell(P[2] + V((0, -0.05, 0.02)), (0.32, 0.32, 0.14), axis=(0, 1, 0))
mb.cap((0, 1.2, 0.75), (0, 1.85, 0.55), 0.2)
body = mb.mesh(6000, lambda p: (0, uv_s("p1" if rnd.random() < 0.5 else "k1")))
OF = Oberflaeche(body)
SCH = Geo("WWS_Schuppen"); KRI = Geo("WWS_Kristalle"); ZAHN = Geo("WWS_Zaehne"); PAN = Geo("WWS_Panzer")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.3, -1.98, 1.52), (sx * 0.9, -3.3, 1.62), (sx, 0.3, 0), gr=0.14, grad="auge_a") for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.17: return True
    return p.y < -1.95 and p.z < 1.4


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.3: return max(0.12, min(0.22, d * 0.5))
    return max(0.2, min(0.4, d * 1.0))


for p, n, L in streuen(OF, 20000, groesse, gesperrt, abstand=0.5, zelle=0.1):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, n, fl, L, L * 0.85, L * 0.1, 0, farben=PLATTE_DUNKEL if (ki > 0 or p.z < 0.6) else PLATTE_HELL)

# Stufenpyramiden-Panzer, Bernstein-Spitze, Tuerkis-Steine an den Seiten
spitze = stufenpyramide(PAN, V((0, 0.1, 0.85)), 1.2, 1.45, 0.3, stufen=4, schrumpf=0.2)
kristall(KRI, spitze - V((0, 0, 0.05)), V((0, 0, 1)), 0.55, 0.22, "kmag", flach=1.0, versenkt=0.2, n=4)
for d, p in (((0, -1, 0), V((0, -1.02, 1.3))), ((0, 1, 0), V((0, 1.22, 1.3))), ((1, 0, 0), V((0.85, 0.1, 1.3))), ((-1, 0, 0), V((-0.85, 0.1, 1.3)))):
    fassung(KRI, p + V(d) * 0.08, V(d) + V((0, 0, 0.55)), gr=0.24, grad="kcyan")
# Panzerrand: goldene Kante unten
ecken = [V((a * 1.25, 0.1 + b * 1.5, 0.85)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for i in range(4): prisma(PAN, ecken[i], ecken[(i + 1) % 4], 0.07, 0.07, uv_s("p3"), n=4)

# Kopf: Hakenschnabel (hell), Maul, Stirnstein, Kopftuch-Laschen (Tuerkis/Gold-Streifen)
def schnabel(pfad, radien, uvn, n=6):
    for i in range(len(pfad) - 1):
        prisma(ZAHN, V(pfad[i]), V(pfad[i + 1]), radien[i], radien[i + 1], uv_s(uvn), n=n)
schnabel([(0, -1.9, 1.38), (0, -2.12, 1.33), (0, -2.3, 1.2), (0, -2.36, 1.03), (0, -2.3, 0.9)], [0.24, 0.2, 0.14, 0.08, 0.02], "p0")
schnabel([(0, -1.92, 1.05), (0, -2.12, 0.95), (0, -2.24, 0.86)], [0.2, 0.13, 0.04], "sand2")
for a, b, c in (((-0.14, -1.95, 1.25), (0.14, -1.95, 1.25), (0, -2.18, 1.0)),):
    KRI.face([V(a), V(b), V(c)], uv_g("rachen", 0.3), 1); KRI.face([V(c), V(b), V(a)], uv_g("rachen", 0.3), 1)
q, n = OF.punkt(V((0, -1.8, 1.55)), V((0, -0.5, 1)))
if q is not None: fassung(KRI, q, n, gr=0.1, grad="kcyan")
for sx in (-1, 1):
    for k in range(5):
        z = 1.42 - k * 0.12
        prisma(KRI, V((sx * 0.42, -1.75, z)), V((sx * 0.44, -1.6, z)), 0.06, 0.06, uv_s("tuerkis" if k % 2 else "p3"), n=4)
    quaste(KRI, V((sx * 0.44, -1.68, 0.84)), L=0.18)
# Beine: Tuerkis-/Goldbaender, Goldkrallen; Schwanz-Stacheln
for (art, sx), P in BEINE.items():
    band(KRI, P[1], P[2], 0.35, 0.34, breite=0.05, farbe="tuerkis")
    band(KRI, P[1], P[2], 0.5, 0.34, breite=0.03)
    krallen(KRI, P[2] + V((0, -0.25, 0)), (0, -1, 0), n=4, spreiz=0.14, L=0.3, r=0.07, grad="kmix")
for i, (p, d) in enumerate(((V((0, 1.5, 0.82)), V((0, 0.4, 1))), (V((0, 1.7, 0.7)), V((0, 0.6, 0.8))), (V((0, 1.88, 0.58)), V((0, 1, 0.3))))):
    q, n = OF.punkt(p - V((0, 0, 0.15)), d)
    if q is not None: kristall(KRI, q, d, 0.28, 0.07, "kmix")

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj() + PAN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.95, 1.3), 0.8), TIERNAME + ".blend", "wws", nur=ARGS[1] if len(ARGS) > 1 else None)
