# Kristallmaus (Bubble Safari, Kristallhoehle, Gewoehnlich) nach Konzept BubbleSafari/Konzepte/detailblatt-kristallmaus.webp
# Grosse facettierte Ohren (Cyan-Rand, Magenta innen), stachliges Kristallfell, Saebelzaehne, 3 Rueckenkristalle,
# duenner Gliederschwanz mit Kristallspitze. Front -Y, oben +Z.
# Headless: blender -b --factory-startup --python kristallmaus.py -- <Ordner Kristallmaus> [kopf]
import os, math
TIERNAME = "kristallmaus"; PREFIX = "KMS"; SEED = 31
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

RUMPF = [V((0, -1.6, 0.9)), V((0, -1.0, 1.0)), V((0, -0.5, 0.82)), V((0, 0.05, 0.72)), V((0, 0.55, 0.65))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.34, -0.45, 0.7)), V((sx * 0.4, -0.58, 0.36)), V((sx * 0.42, -0.66, 0.08))]
    BEINE[("h", sx)] = [V((sx * 0.38, 0.38, 0.62)), V((sx * 0.44, 0.5, 0.34)), V((sx * 0.44, 0.34, 0.08))]
fluss = ketten_fluss([RUMPF] + list(BEINE.values()))


def z_unten(y): return 0.71 + (y + 1.28) * 0.36


def im_maul(p, rand=0.0):
    return p.y < -1.2 and abs(p.x) < 0.1 + rand and z_unten(p.y) - 0.02 - rand < p.z < 0.78 + rand


mb = MB(res=0.03)
mb.ell((0, 0.0, 0.78), (0.6, 0.55, 0.45), axis=(0, 1, 0))
mb.ell((0, -0.42, 0.85), (0.48, 0.52, 0.5), axis=(0, 1, 0))
mb.ell((0, 0.42, 0.74), (0.42, 0.5, 0.44), axis=(0, 1, 0))
mb.kbox((0, -0.98, 1.0), 0.48, 0.6, 0.5, 0, typ='ELLIPSOID')
mb.kbox((0, -1.33, 0.85), 0.22, 0.22, 0.15, 15, 0.06)
mb.kbox((0, -1.52, 0.82), 0.07, 0.09, 0.07, 15, 0.03)
mb.kbox((0, -1.28, 0.66), 0.17, 0.17, 0.05, 20, 0.04)
mb.kbox((0, -1.38, 0.74), 0.18, 0.11, 0.04, 15, 0.03, neg=True)
mb.cap((0, -0.55, 0.8), (0, -0.85, 0.92), 0.4)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.17); mb.cap(P[1], P[2] + V((0, 0, 0.05)), 0.14)
    mb.ell(P[2] + V((0, -0.06, -0.01)), (0.16, 0.14, 0.08), axis=(0, 1, 0))
    if art == "h": mb.ell((sx * 0.32, 0.38, 0.62), (0.3, 0.24, 0.32), axis=(0, 1, 0))


def faerben(p):
    c = p.center
    if im_maul(c, 0.015): return 1, uv_g("rachen", 0.15)
    return None


body = mb.mesh(5500, faerben)
OF = Oberflaeche(body)
SCH = Geo("KMS_Schuppen"); KRI = Geo("KMS_Kristalle"); ZAHN = Geo("KMS_Zaehne")

AUGEN = [auge(KRI, SCH, OF, (sx * 0.24, -1.3, 1.04), (sx * 0.55, -2.7, 1.1), (sx, 0, 0), gr=0.15) for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.16: return True
    if p.y < -1.3 and p.z < 0.9: return True
    return im_maul(p, 0.04)


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -0.7 and p.z > 0.7: return max(0.1, min(0.2, d * 0.5))
    return max(0.16, min(0.36, d * 0.9))


# stachliges Fell: schmale, hoeher stehende Platten
for p, n, L in streuen(OF, 26000, groesse, gesperrt, abstand=0.5, zelle=0.07):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, (n + fl * 0.2).normalized(), fl, L * 1.1, L * 0.7, L * 0.1, rnd.choice((0, 0, 1, 1, 2)))

# Wangenfell um den Kopf (Seiten/hinten)
for z, L, nn in ((1.05, 0.4, 14), (0.9, 0.46, 16), (0.75, 0.42, 14)):
    fellring(SCH, OF, (0, -0.98), z, nn, L, aus_filter=lambda a: -0.55 < a.y < 0.5 and abs(a.x) > 0.6, flow=V((0, 0.3, -0.2)), lift=1.0, breite=0.4)

# Ohren: facettiertes Blatt, Cyan-Rand, Magenta innen
OHR = [(-0.22, 0.0), (0.22, 0.0), (0.42, 0.25), (0.5, 0.55), (0.42, 0.85), (0.18, 1.05), (0.0, 1.12), (-0.2, 1.0), (-0.38, 0.75), (-0.4, 0.4)]
OHR = [(-0.22, 0.0), (0.22, 0.0), (0.45, 0.25), (0.56, 0.6), (0.5, 0.95), (0.3, 1.25), (0.05, 1.4), (-0.22, 1.25), (-0.42, 0.95), (-0.45, 0.45)]
OHR = [(a * 0.82, b * 0.82) for a, b in OHR]
for sx in (-1, 1):
    U = V((sx * 0.65, 0.2, 1)).normalized(); S = U.cross(V((sx * 0.6, -0.8, 0)).normalized()).normalized()
    B = V((sx * 0.3, -0.85, 1.3))
    blatt(KRI, B, U, S, OHR, [(1.0, ("p2", 0), 0), (0.86, ("kmag", 0.3), 2), (0.66, ("kmag", 0.55), 2), (0.44, ("kmag", 0.75), 1), (0.22, ("kmag", 0.9), 1)],
          rueck_uv=uv_s("p1"), dicke=0.035, woelbung=-0.09,
          rand_kristalle=lambda k, pt: (0.32 if pt[1] > 0.9 else 0.22, "kcyan") if pt[1] > 0.55 else (0.12, "kmix"))

# Stirnkristall, Rueckenkristalle, Saebelzaehne, kleine Zaehne
q, nq = OF.punkt(V((0, -1.1, 1.1)), V((0, -0.35, 1)))
if q is not None: kristall(KRI, q, V((0, -0.2, 1)), 0.36, 0.1, "kmix", flach=0.5, n=6)
rueckenreihe(KRI, OF, [V((0, -0.6, 1.05)), V((0, 0.1, 1.0)), V((0, 0.6, 0.9))],
             lambda rel: 0.62 if 0.15 < rel < 0.7 else 0, schritt=0.36, lean=0.4, gradfolge=("kmag",), dick=0.22)
for sx in (-1, 1):
    kristall(KRI, V((sx * 0.08, -1.44, 0.78)), V((0, -0.2, -1)), 0.42, 0.06, "kmag", versenkt=0.2)
zahnreihe(ZAHN, OF, [V((sx * 0.06, y, (0.78 + z_unten(y)) / 2)) for sx in (-1, 1) for y in (-1.36, -1.3, -1.24)],
          lambda k: 0.05, lambda k: 0.05, r=0.015, max_abst=0.15)

# Krallen + Schwanz
for (art, sx), P in BEINE.items():
    krallen(KRI, P[2] + V((0, -0.14, -0.02)), (0, -1, 0), n=3, spreiz=0.08, L=0.18, r=0.04, grad="kmag")
T = [V((0, 0.95, 0.6)), V((0, 1.35, 0.55)), V((0, 1.75, 0.65)), V((0, 2.05, 0.95)), V((0, 2.2, 1.35)), V((0, 2.25, 1.65))]
for i in range(len(T) - 1):
    for j in range(3):
        a = T[i] + (T[i + 1] - T[i]) * (j / 3); b = T[i] + (T[i + 1] - T[i]) * ((j + 0.8) / 3)
        r = 0.1 - (i * 3 + j) * 0.0035
        prisma(SCH, a, b, r, r * 0.85, uv_s("p2" if (i + j) % 2 else "p0"), n=6)
kristall(KRI, T[-1] - V((0, 0, 0.05)), V((0, 0.1, 1)), 0.5, 0.14, "kmag", flach=0.55, versenkt=0.1, n=6)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.0, 1.05), 0.6), TIERNAME + ".blend", "kms", nur=ARGS[1] if len(ARGS) > 1 else None)
