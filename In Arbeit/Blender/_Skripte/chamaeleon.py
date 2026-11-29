# Chamaeleon (Bubble Safari, Wuestenoase, Ungewoehnlich) nach Konzept BubbleSafari/Konzepte/detailblatt-chamaeleon.webp
# Auf einem Sandstein-Ast, Pharao-Kamm (Tuerkis/Gold-Streifen), grosse Kugelaugen (Bernstein), Bernstein-Stacheln auf dem
# Ruecken, eingerollter Schwanz mit Tuerkis-Stein, Goldkrallen. Front -Y, oben +Z.
import os, math
TIERNAME = "chamaeleon"; PREFIX = "WCH"; SEED = 131
_D = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_D, "wueste_stil.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_basis.py"), encoding="utf-8").read())
exec(open(os.path.join(_D, "kristall_tiere_hilfen.py"), encoding="utf-8").read())

RUMPF = [V((0, -1.4, 1.1)), V((0, -0.95, 1.2)), V((0, -0.55, 1.1)), V((0, 0.0, 1.05)), V((0, 0.6, 1.0))]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.32, -0.5, 0.92)), V((sx * 0.48, -0.55, 0.62)), V((sx * 0.2, -0.65, 0.42))]
    BEINE[("h", sx)] = [V((sx * 0.32, 0.45, 0.9)), V((sx * 0.48, 0.5, 0.62)), V((sx * 0.2, 0.62, 0.42))]
# eingerollter Schwanz (Spirale in der y-z-Ebene hinter dem Koerper)
SCHWANZ = [V((0, 0.75, 1.0))]
for k in range(1, 26):
    w = k / 25 * 2.1 * math.pi; r = 0.62 * (1 - k / 25 * 0.72)
    SCHWANZ.append(V((0, 1.2 + r * math.sin(w), 0.95 + r * (1 - math.cos(w)) - 0.5 * (k / 25))))
fluss = ketten_fluss([RUMPF] + list(BEINE.values()))

mb = MB(res=0.035)
mb.ell((0, 0.0, 1.05), (0.75, 0.42, 0.48), axis=(0, 1, 0))
mb.kbox((0, -0.95, 1.2), 0.36, 0.38, 0.36, 0, typ='ELLIPSOID')
mb.kbox((0, -1.3, 1.1), 0.18, 0.2, 0.15, 20, 0.05)
mb.cap((0, -0.55, 1.12), (0, -0.85, 1.18), 0.32)
for sx in (-1, 1):
    mb.ell((sx * 0.3, -1.02, 1.25), (0.17, 0.17, 0.17))           # Kugelauge (Haut)
for (art, sx), P in BEINE.items():
    mb.cap(P[0], P[1], 0.11); mb.cap(P[1], P[2], 0.09)
mb.cap(V((0, 0.6, 1.0)), SCHWANZ[0], 0.24)

body = mb.mesh(5000, lambda p: (0, uv_s("p0" if p.center.z > 1.1 and p.center.y < -0.7 else ("p1" if rnd.random() < 0.5 else "k1"))))
OF = Oberflaeche(body)
SCH = Geo("WCH_Schuppen"); KRI = Geo("WCH_Kristalle"); AST = Geo("WCH_Ast")

# Augen: Bernstein-Scheibe auf der Kugel + dunkler Schlitz
AUGEN = []
for sx in (-1, 1):
    a = auge(KRI, SCH, OF, (sx * 0.3, -1.08, 1.27), (sx * 1.3, -1.5, 1.35), (0, -1, 0.2), gr=0.13, grad="auge_a", braue=False, boese=False)
    AUGEN.append(a)
    if a:
        p, n = a; prisma(KRI, p + n * 0.08 + V((0, 0, 0.07)), p + n * 0.08 - V((0, 0, 0.07)), 0.018, 0.018, uv_s("schwarz"), n=4)
        ring(KRI, p - n * 0.01, n, 0.17, dicke=0.03, farbe="p2")


def gesperrt(p, n):
    for a in AUGEN:
        if a and (p - a[0]).length < 0.22: return True
    return p.y < -1.3 and p.z < 1.05


def groesse(p):
    d, fl, ki = fluss(p)
    if p.y < -0.6: return max(0.08, min(0.15, d * 0.45))
    return max(0.12, min(0.26, d * 0.75))


for p, n, L in streuen(OF, 20000, groesse, gesperrt, abstand=0.5, zelle=0.06):
    d, fl, ki = fluss(p)
    schuppe(SCH, p, n, fl, L, L * 0.85, L * 0.09, 0, farben=PLATTE_HELL if (n.z > 0.2 and ki == 0) else PLATTE_DUNKEL)

# Schwanz: Glieder (Sand/Braun) mit Tuerkis-Ringen, Stein in der Mitte
for i in range(len(SCHWANZ) - 1):
    r = 0.2 * (1 - i / len(SCHWANZ) * 0.75)
    prisma(SCH, SCHWANZ[i], SCHWANZ[i + 1], r, r * 0.97, uv_s(("p0", "p1", "p1", "tuerkis")[i % 4] if i % 6 else "p3"), n=6)
fassung(KRI, SCHWANZ[-1] + V((0.0, 0, 0)), V((1, 0, 0)), gr=0.1, grad="kcyan")
fassung(KRI, SCHWANZ[-1], V((-1, 0, 0)), gr=0.1, grad="kcyan")

# Pharao-Kamm (Faecher nach hinten/oben) + Stirnstein + Kehl-Anhaenger
streifenfaecher(KRI, V((0, -0.85, 1.42)), V((0, 0.35, 1)), V((0, 1, -0.35)), 0.6, -95, 95, n=11, dicke=0.03)
for sx in (-1, 1):
    streifenfaecher(KRI, V((sx * 0.18, -0.85, 1.38)), V((sx * 0.35, 0.3, 1)), V((0, 1, -0.3)), 0.48, -80, 60, n=7, dicke=0.02)
q, n = OF.punkt(V((0, -1.1, 1.35)), V((0, -0.7, 0.7)))
if q is not None: fassung(KRI, q, n, gr=0.08, grad="kmag")
kristall(KRI, V((0, -1.25, 0.92)), V((0, 0, -1)), 0.18, 0.05, "kcyan", flach=0.6, versenkt=0.1, n=4)
ring(KRI, V((0, -1.25, 0.95)), (0, 1, 0), 0.04, dicke=0.012)
# Ruecken-Stacheln (Bernstein) + Seitenpanele (Tuerkis/Gold)
rueckenreihe(KRI, OF, RUMPF[2:], lambda rel: 0.28 + 0.12 * math.sin(rel * math.pi), schritt=0.16, lean=0.25, gradfolge=("kmag", "kmix"), dick=0.22, mit_buendel=False)
for sx in (-1, 1):
    q, n = OF.punkt(V((0, -0.05, 1.05)), V((sx, 0, 0)))
    if q is not None:
        N = V((sx, 0, 0)); U = V((0, 0, 1)); S = U.cross(N).normalized()
        blatt(KRI, q + N * 0.05, U, S, [(-0.3, 0.2), (0.0, -0.18), (0.3, 0.2)], [(1.0, ("p3", 0), 0), (0.6, ("tuerkis", 0), 0)], dicke=0.02, woelbung=0.0)
# Beine: Goldbaender + Goldkrallen (umgreifen den Ast)
for (art, sx), P in BEINE.items():
    band(KRI, P[1], P[2], 0.4, 0.1, breite=0.04, farbe="tuerkis")
    krallen(KRI, P[2], V((-sx * 0.6, 0, -0.8)), n=3, spreiz=0.05, L=0.16, r=0.04, grad="kmix", seite=V((0, 1, 0)))

# Sandstein-Ast
A = [V((0.1, -1.7, 0.2)), V((0.0, -0.6, 0.3)), V((0.05, 0.4, 0.28)), V((-0.05, 1.5, 0.22))]
for i in range(3):
    prisma(AST, A[i], A[i + 1], 0.15, 0.14, uv_s("sand2" if i % 2 else "p0"), n=7)

OBJS = [body] + SCH.obj() + KRI.obj() + AST.obj()
szene_rendern(ansichten_auto(OBJS, (0, -1.0, 1.3), 0.55), TIERNAME + ".blend", "wch", nur=ARGS[1] if len(ARGS) > 1 else None)
