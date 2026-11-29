# Panzer-Skorpion (Bubble Safari, Wuestenoase, Legendaer) nach Konzept BubbleSafari/Konzepte/detailblatt-panzerskorpion.webp
# Segmentierter Bronze-/Sandkoerper mit Goldkanten, Scheren mit Bernstein-Zackenklingen, 8 Beine mit Goldspitzen,
# hoch gebogener Schwanz mit Tuerkis-Steinen und Bernstein-Stachel, Tuerkis-Augen. Front -Y, oben +Z.
import os, math
TIERNAME = "panzerskorpion"; PREFIX = "WPS"; SEED = 151
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

SCHWANZ = [V(p) for p in [(0, 1.1, 0.8), (0, 1.5, 1.15), (0, 1.65, 1.7), (0, 1.5, 2.25), (0, 1.12, 2.55), (0, 0.72, 2.5)]]
KOERPER = [V((0, -1.05, 0.75)), V((0, -0.55, 0.78)), V((0, 0.2, 0.8)), V((0, 1.0, 0.8))]
BEINE = {}
for sx in (-1, 1):
    for i, y in enumerate((-0.45, -0.1, 0.25, 0.6)):
        BEINE[(i, sx)] = [V((sx * 0.45, y, 0.72)), V((sx * 1.0, y - 0.15, 1.05)), V((sx * 1.4, y - 0.3, 0.05))]
    BEINE[("s", sx)] = [V((sx * 0.4, -0.95, 0.72)), V((sx * 1.0, -1.35, 0.8)), V((sx * 0.9, -1.95, 0.76))]
fluss = ketten_fluss([KOERPER + SCHWANZ] + list(BEINE.values()))

mb = MB(res=0.04)
mb.ell((0, -0.55, 0.78), (0.6, 0.62, 0.34), axis=(0, 1, 0))
for y, w in ((0.0, 0.6), (0.33, 0.56), (0.65, 0.5), (0.95, 0.42)):
    mb.ell((0, y, 0.8), (0.2, w, 0.32), axis=(0, 1, 0))
for i in range(len(SCHWANZ) - 1):
    a, b = SCHWANZ[i], SCHWANZ[i + 1]; r = 0.27 - i * 0.02
    mb.cap(a, b, r * 0.8); mb.ell((a + b) / 2, ((b - a).length * 0.42, r, r), axis=(b - a))
for key, P in BEINE.items():
    r = 0.22 if key[0] == "s" else 0.1
    mb.cap(P[0], P[1], r); mb.cap(P[1], P[2], r * (1.0 if key[0] == "s" else 0.7))
for sx in (-1, 1):
    mb.ell(V((sx * 0.85, -2.25, 0.76)), (0.42, 0.34, 0.28), axis=(0, 1, 0))      # Scherenhand
body = mb.mesh(6500, lambda p: (0, uv_s("p1" if rnd.random() < 0.5 else "k1")))
OF = Oberflaeche(body)
SCH = Geo("WPS_Schuppen"); KRI = Geo("WPS_Kristalle")


def groesse(p):
    d, fl, ki = fluss(p)
    if ki > 0: return max(0.1, min(0.2, d * 0.8))
    return max(0.2, min(0.42, d * 1.1))


for p, n, L in streuen(OF, 20000, groesse, None, abstand=0.5, zelle=0.08):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, n, fl, L, L * 0.95, L * 0.1, 0, farben=("p0", "sand2", "p3") if (n.z > 0.3 and ki == 0) else PLATTE_DUNKEL)

# Augen (Tuerkis-Gruppe vorn), Kopfstein, Kieferklauen
for sx in (-1, 1):
    for k, (x, z) in enumerate(((0.12, 0.92), (0.24, 0.9), (0.18, 0.82))):
        auge(KRI, SCH, OF, (sx * x, -1.15, z), (sx * x * 2, -2.5, z + 0.05), (sx, 0, 0), gr=0.055, braue=False, boese=False)
    kristall(KRI, V((sx * 0.12, -1.2, 0.62)), V((sx * 0.2, -1, -0.5)), 0.28, 0.06, "kmix", versenkt=0.3)
q, n = OF.punkt(V((0, -0.7, 0.9)), V((0, -0.3, 1)))
if q is not None: fassung(KRI, q, n, gr=0.14, grad="kcyan")
# Segment-Kanten: Goldband quer + Tuerkis-Steine auf dem Schwanz
for y in (-0.15, 0.18, 0.5, 0.82):
    q, n = OF.punkt(V((0, y, 0.75)), V((0, 0, 1)))
    if q is not None: prisma(KRI, q + V((-0.55, 0, -0.05)), q + V((0.55, 0, -0.05)), 0.04, 0.04, uv_s("p3"), n=4)
for i in range(len(SCHWANZ) - 1):
    a, b = SCHWANZ[i], SCHWANZ[i + 1]; m = (a + b) / 2; t = (b - a).normalized()
    up = V((0, -t.z, t.y)); up = up if up.y > 0 or up.z > 0 else -up
    q, n = OF.punkt(m, up)
    if q is not None and i < 4: fassung(KRI, q, n, gr=0.11, grad="kcyan")
    r = 0.27 - i * 0.02
    if i < 3: prisma(KRI, a + t * 0.02, a + t * 0.07, r * 1.05, r * 1.05, uv_s("p3"), n=8)
ts = (SCHWANZ[-1] - SCHWANZ[-2]).normalized()
kristall(KRI, SCHWANZ[-1] + ts * 0.05, (ts + V((0, 0, -0.9))).normalized(), 0.75, 0.17, "kmag", flach=0.6, versenkt=0.2, n=6)
# Scheren: zwei Bernstein-Zackenklingen je Hand
for sx in (-1, 1):
    h = V((sx * 0.85, -2.3, 0.76))
    for d, L in (((sx * -0.35, -1, 0.2), 1.0), ((sx * 0.25, -1, -0.15), 0.8)):
        dd = V(d).normalized()
        kristall(KRI, h + dd * 0.2, dd, L, 0.2, "kmag", flach=0.35, versenkt=0.15, n=5)
        for k in range(3):
            kristall(KRI, h + dd * (0.3 + k * 0.13), V((-sx * 0.6, -0.3, -d[2] * 2)), 0.1, 0.03, "kmix", versenkt=0.3)
    q, n = OF.punkt(h, V((sx, 0, 0.5)))
    if q is not None: fassung(KRI, q, n, gr=0.09, grad="kcyan")
# Beine: Goldspitzen + Goldring am Knie
for key, P in BEINE.items():
    if key[0] == "s": continue
    sx = key[1]
    d = (P[2] - P[1]).normalized()
    kristall(KRI, P[2] - d * 0.05, d, 0.22, 0.05, "kmix", versenkt=0.3)
    band(KRI, P[0], P[1], 0.95, 0.1, breite=0.03)

OBJS = [body] + SCH.obj() + KRI.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.2, 0.85), 0.75), TIERNAME + ".blend", "wps", nur=ARGS[1] if len(ARGS) > 1 else None)
