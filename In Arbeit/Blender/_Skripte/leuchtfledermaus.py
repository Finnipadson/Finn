# Leucht-Fledermaus (Bubble Safari, Kristallhoehle, Gewoehnlich) nach Konzept BubbleSafari/Konzepte/detailblatt-leuchtfledermaus.webp
# Schwebend, grosse Hautfluegel (Kristalle auf der Oberkante), grosse Ohren (Magenta innen), Kristallkrone, magenta Augen,
# Fangzaehne, haengende Krallenbeine. Front -Y, oben +Z.
import os, math
TIERNAME = "leuchtfledermaus"; PREFIX = "KFM"; SEED = 71
EXTRA_GRAD = {"auge_m": ["#b0108a", "#ff30d0", "#ff70e8", "#ffb8f4"]}
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

KETTE = [V((0, -0.95, 1.65)), V((0, -0.55, 1.78)), V((0, -0.2, 1.6)), V((0, 0.1, 1.3)), V((0, 0.3, 0.95))]
BEINE = {}
for sx in (-1, 1):
    BEINE[sx] = [V((sx * 0.32, 0.35, 1.05)), V((sx * 0.42, 0.3, 0.62)), V((sx * 0.4, 0.15, 0.3))]
    BEINE[sx * 2] = [V((sx * 0.3, -0.35, 1.25)), V((sx * 0.42, -0.5, 0.85)), V((sx * 0.38, -0.55, 0.5))]
fluss = None


def z_unten(y): return 1.58 + (y + 0.82) * 0.58


def im_maul(p, rand=0.0):
    return p.y < -0.75 and abs(p.x) < 0.09 + rand and z_unten(p.y) - 0.02 - rand < p.z < 1.66 + rand


mb = MB(res=0.03)
mb.ell((0, 0.05, 1.3), (0.7, 0.55, 0.55), axis=(0, 0.5, -1))
mb.ell((0, -0.15, 1.55), (0.48, 0.52, 0.48), axis=(0, 1, 0))
mb.kbox((0, -0.55, 1.8), 0.38, 0.46, 0.38, 0, typ='ELLIPSOID')
mb.kbox((0, -0.84, 1.68), 0.14, 0.16, 0.1, 15, 0.05)
mb.kbox((0, -0.82, 1.53), 0.12, 0.12, 0.04, 30, 0.03)
mb.kbox((0, -0.9, 1.6), 0.14, 0.085, 0.035, 20, 0.02, neg=True)
for sx, P in BEINE.items():
    mb.cap(P[0], P[1], 0.16); mb.cap(P[1], P[2], 0.12)
SCHW = [V((0, 0.45, 0.95)), V((0, 0.75, 0.75)), V((0, 1.0, 0.65)), V((0, 1.25, 0.62))]
for i in range(3): mb.cap(SCHW[i], SCHW[i + 1], 0.13 - i * 0.03)


def faerben(p):
    if im_maul(p.center, 0.015): return 1, uv_g("rachen", 0.2)
    return None


fluss = ketten_fluss([KETTE, SCHW] + list(BEINE.values()))
body = mb.mesh(5500, faerben)
OF = Oberflaeche(body)
SCH = Geo("KFM_Schuppen"); KRI = Geo("KFM_Kristalle"); ZAHN = Geo("KFM_Zaehne"); FL = Geo("KFM_Fluegel")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.17, -0.8, 1.8), (sx * 0.5, -2.1, 1.88), (sx, 0, 0), gr=0.11, grad="auge_m") for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.14: return True
    if p.y < -0.82 and p.z < 1.72: return True
    return im_maul(p, 0.03)


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -0.3 and p.z > 1.5: return max(0.07, min(0.13, d * 0.45))
    return max(0.09, min(0.2, d * 0.65))


for p, n, L in streuen(OF, 20000, groesse, gesperrt, abstand=0.5, zelle=0.06):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, (n + fl * 0.2).normalized(), fl, L * 1.1, L * 0.65, L * 0.12, rnd.choice((0, 0, 1, 1, 2)))
for z, L, nn in ((1.6, 0.28, 14), (1.45, 0.3, 14)):
    fellring(SCH, OF, (0, -0.4), z, nn, L, aus_filter=lambda a: a.y > -0.4, flow=V((0, 0.4, -0.6)), lift=0.8, breite=0.45)

# Ohren
OHR = [(-0.2, 0.0), (0.2, 0.0), (0.36, 0.35), (0.32, 0.75), (0.12, 1.1), (0.0, 1.22), (-0.12, 0.95), (-0.26, 0.5)]
OHR = [(a * 0.72, b * 0.72) for a, b in OHR]
for sx in (-1, 1):
    U = V((sx * 0.55, 0.1, 1)).normalized(); S = U.cross(V((sx * 0.5, -0.85, 0)).normalized()).normalized()
    blatt(KRI, V((sx * 0.22, -0.48, 1.95)), U, S, OHR,
          [(1.0, ("p1", 0), 0), (0.82, ("kmag", 0.35), 2), (0.55, ("kmag", 0.6), 2), (0.3, ("kmag", 0.82), 1)],
          rueck_uv=uv_s("p1"), dicke=0.025, woelbung=-0.05, rand_kristalle=lambda k, pt: (0.1, "kcyan") if pt[1] > 0.5 else (0, None))
# Krone zwischen den Ohren, Ruecken-Kristalle, Fangzaehne
krone(KRI, OF, V((0, -0.5, 1.8)), [((0, -0.1, 1), 0.5, "kcyan"), ((0, 0.5, 1), 0.42, "kmag"), ((0.3, 0.2, 1), 0.38, "kmix"),
                                   ((-0.3, 0.2, 1), 0.38, "kmix"), ((0.15, 0.7, 0.8), 0.32, "kcyan"), ((-0.15, 0.7, 0.8), 0.32, "kcyan")], dick=0.17)
rueckenreihe(KRI, OF, KETTE[2:], lambda rel: 0.32 if rel < 0.8 else 0, schritt=0.2, lean=0.6, seiten=0.6, gradfolge=("kcyan", "kmag"), dick=0.2)
for sx in (-1, 1):
    kristall(KRI, V((sx * 0.06, -0.92, 1.6)), V((0, -0.1, -1)), 0.16, 0.028, "kmag", versenkt=0.25)
zahnreihe(ZAHN, OF, [V((sx * 0.05, y, (1.66 + z_unten(y)) / 2)) for sx in (-1, 1) for y in (-0.88, -0.82)], lambda k: 0.04, lambda k: 0.04, r=0.012, max_abst=0.12)
for sx, P in BEINE.items():
    krallen(KRI, P[2], (0, -0.5, -1), n=3, spreiz=0.06, L=0.2, r=0.045, grad="kmag")
rueckenreihe(KRI, OF, SCHW, lambda rel: 0.22, schritt=0.15, lean=0.7, gradfolge=("kcyan", "kmag"), dick=0.2)

# Fluegel
for sx in (-1, 1):
    W0, W1, W2 = V((sx * 0.4, -0.05, 1.7)), V((sx * 1.15, 0.1, 2.2)), V((sx * 1.95, 0.25, 2.3))
    F = [V((sx * 2.7, 0.35, 1.85)), V((sx * 2.65, 0.42, 1.15)), V((sx * 2.15, 0.46, 0.75)), V((sx * 1.45, 0.45, 0.85))]
    fledermausfluegel(FL, sx, W0, W1, W2, F, V((sx * 0.5, 0.3, 1.1)), kristall_arm=8, arm_L=(0.32, 0.55), finger_L=0.4, arm_r=(0.13, 0.11, 0.07))

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj() + FL.obj()
szene_rendern(ansichten_auto(OBJS, (0, -0.55, 1.85), 0.55), TIERNAME + ".blend", "kfm", nur=ARGS[1] if len(ARGS) > 1 else None)
