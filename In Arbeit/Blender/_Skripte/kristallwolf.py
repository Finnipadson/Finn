# Kristallwolf (Bubble Safari, Kristallhoehle, Episch) nach Konzept BubbleSafari/Konzepte/detailblatt-kristallwolf.webp
# Hohe Haltung, riesige Maehne aus farbigen Kristallsplittern, Kristall-Fell auf Ruecken und Schwanz, knurrendes Maul,
# Cyan-Augen, Kristalle an den Vorderbeinen. Front -Y, oben +Z.
import os, math
TIERNAME = "kristallwolf"; PREFIX = "KWO"; SEED = 61
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

SPINE = [V(p) for p in [(0, -2.6, 2.05), (0, -2.0, 2.3), (0, -1.55, 2.1), (0, -0.95, 1.9), (0, 0.0, 1.78), (0, 0.85, 1.78)]]
SCHWANZ = [V(p) for p in [(0, 1.1, 1.8), (0, 1.7, 1.72), (0, 2.3, 1.7), (0, 2.8, 1.85), (0, 3.1, 2.05)]]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.38, -0.85, 1.45)), V((sx * 0.42, -0.82, 0.8)), V((sx * 0.42, -0.92, 0.1))]
    BEINE[("h", sx)] = [V((sx * 0.4, 0.8, 1.45)), V((sx * 0.44, 0.55, 0.85)), V((sx * 0.44, 0.95, 0.42)), V((sx * 0.44, 0.85, 0.1))]
fluss = ketten_fluss([SPINE + SCHWANZ] + list(BEINE.values()))


def z_unten(y): return 1.9 + (y + 2.32) * 0.53


def im_maul(p, rand=0.0):
    return p.y < -2.15 and abs(p.x) < 0.12 + rand and z_unten(p.y) - 0.03 - rand < p.z < 2.03 + rand


mb = MB(res=0.04)
mb.ell((0, -0.8, 1.6), (0.6, 0.6, 0.66), axis=(0, 1, 0))
mb.ell((0, 0.1, 1.62), (0.72, 0.52, 0.52), axis=(0, 1, 0))
mb.ell((0, 0.8, 1.64), (0.5, 0.55, 0.56), axis=(0, 1, 0))
mb.cap(SPINE[2], SPINE[3], 0.45); mb.cap(SPINE[1], SPINE[2], 0.36)
mb.kbox((0, -1.95, 2.25), 0.38, 0.42, 0.36, 0, typ='ELLIPSOID')
mb.kbox((0, -2.4, 2.1), 0.3, 0.2, 0.13, 10, 0.06)
mb.kbox((0, -2.68, 2.08), 0.07, 0.1, 0.07, 10, 0.03)
mb.kbox((0, -2.32, 1.82), 0.28, 0.16, 0.05, 28, 0.04)
mb.kbox((0, -2.45, 1.97), 0.3, 0.11, 0.05, 18, 0.03, neg=True)
for (art, sx), P in BEINE.items():
    for i in range(len(P) - 1):
        mb.cap(P[i], P[i + 1] + (V((0, 0, 0.06)) if i == len(P) - 2 else V()), (0.3, 0.24, 0.21)[min(i, 2)])
    mb.ell(P[-1] + V((0, -0.08, 0)), (0.26, 0.22, 0.12), axis=(0, 1, 0))
    if art == "h": mb.ell((sx * 0.36, 0.75, 1.3), (0.4, 0.26, 0.42), axis=(0, 1, -0.3))
for i in range(len(SCHWANZ) - 1): mb.cap(SCHWANZ[i], SCHWANZ[i + 1], 0.18 - i * 0.03)


def faerben(p):
    c = p.center
    if im_maul(c, 0.015): return 1, uv_g("rachen", 0.15 + 0.3 * max(0, min(1, (-2.15 - c.y) / 0.45)))
    return None


body = mb.mesh(6500, faerben)
OF = Oberflaeche(body)
SCH = Geo("KWO_Schuppen"); KRI = Geo("KWO_Kristalle"); ZAHN = Geo("KWO_Zaehne")
AUGEN = [auge(KRI, SCH, OF, (sx * 0.22, -2.22, 2.34), (sx * 0.8, -3.6, 2.45), (sx, 0.4, 0), gr=0.12) for sx in (-1, 1)]


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.15: return True
    if p.y < -2.25 and p.z < 2.15: return True
    return im_maul(p, 0.04)


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -1.7: return max(0.09, min(0.18, d * 0.5))
    return max(0.12, min(0.28, d * 0.75))


for p, n, L in streuen(OF, 24000, groesse, gesperrt, abstand=0.52, zelle=0.08):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, (n + fl * 0.2).normalized(), fl, L * 1.1, L * 0.65, L * 0.12, rnd.choice((0, 0, 1, 1, 2)))

# Maehne: viele grosse farbige Splitter um Hals, Schultern und Hinterkopf (Gesicht frei)
richt = []
for k in range(95):
    w = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(-0.6, 1.0)
    d = V((math.cos(w) * math.cos(e), math.sin(w) * math.cos(e), math.sin(e)))
    if d.y < -0.35 and d.z > -0.2: continue
    richt.append(((d + V((0, 0.55, 0.15))).normalized(), rnd.uniform(0.75, 1.2)))
splitterfell(KRI, OF, V((0, -1.45, 2.0)), richt, 1.0, dick=0.24, flach=0.35)
for k in range(30):
    w = rnd.uniform(0, 2 * math.pi); e = rnd.uniform(0.1, 1.0)
    d = V((math.cos(w) * math.cos(e), math.sin(w) * math.cos(e) * 0.6 + 0.4, math.sin(e)))
    if d.y < 0: continue
    q, n = OF.punkt(V((0, -1.95, 2.3)), d)
    if q is not None: kristall(KRI, q, (d + V((0, 0.6, 0.2))).normalized(), rnd.uniform(0.6, 0.95), 0.17, rnd.choice(("kcyan", "kmag", "kmix")), flach=0.35)
# Ohren (Kristallspitzen)
for sx in (-1, 1):
    q, n = OF.punkt(V((sx * 0.2, -1.9, 2.4)), V((sx * 0.35, 0.15, 1)))
    if q is not None:
        kristall(KRI, q, V((sx * 0.3, 0.2, 1)), 0.62, 0.15, "kmix", flach=0.5, n=6)
# Ruecken + Schwanz: Splitter nach hinten
rueckenreihe(KRI, OF, SPINE[3:], lambda rel: 0.9, schritt=0.26, lean=0.9, seiten=0.85, seiten_winkel=60, gradfolge=("kmag", "kcyan", "kmix"), dick=0.24)
for i in range(1, 12):
    p, t = pfad_punkt(SCHWANZ, pfad_laenge(SCHWANZ) * i / 12)
    for k in range(8):
        w = k / 8 * 2 * math.pi + i
        d = (V((math.cos(w), 0, math.sin(w))) + t * 1.2).normalized()
        q, n = OF.punkt(p, V((math.cos(w), 0, math.sin(w))))
        if q is not None: kristall(KRI, q, d, 0.75 + i * 0.05, 0.18, ("kcyan", "kmag", "kmix")[k % 3], flach=0.35)
# Vorderbein-Kristalle, Krallen, Zaehne
for (art, sx), P in BEINE.items():
    krallen(KRI, P[-1] + V((0, -0.17, 0)), (0, -1, 0), n=4, spreiz=0.08, L=0.2, r=0.05, grad="kmag")
    if art == "v":
        for t, L in ((0.35, 0.45), (0.65, 0.38)):
            c = P[0] + (P[1] - P[0]) * t
            q, n = OF.punkt(c, V((sx, -0.4, 0)))
            if q is not None: buendel(KRI, q, V((sx * 0.6, -0.2, 0.8)), L, L * 0.2, "kmag")
zahnreihe(ZAHN, OF, [V((sx * (0.07 + k * 0.01), -2.65 + k * 0.07, (2.03 + z_unten(-2.65 + k * 0.07)) / 2)) for sx in (-1, 1) for k in range(6)],
          lambda k: 0.14 if k % 6 < 1 else 0.08, lambda k: 0.12 if k % 6 < 1 else 0.07, r=0.022, max_abst=0.22)

OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj()
szene_rendern(ansichten_auto(OBJS, (0, -2.1, 2.2), 0.8), TIERNAME + ".blend", "kwo", nur=ARGS[1] if len(ARGS) > 1 else None)
